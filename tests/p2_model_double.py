"""A model double that reads only what a live model is sent (``docs/p2_agents_redesign.md`` §7.1).

The agent arm's tests have so far driven the roles with scripted responders that are handed
the harness's own request (``tests/test_p2_agents_harness.py``, ``Script``) or that build
findings from code (``agents.OfflineModel``). Neither can show what a live model could do:
a live model sees only the request the provider receives. The dry run of 2026-11-13 passed
while every live ``emit_finding`` was refused, because the offline model never read the
schema it was sent.

:class:`WireDouble` is a :class:`tools.llm.ModelClient`. The gateway calls
``create(params)`` exactly as it calls the live client. The double then:

1. translates ``params`` with :func:`tools.llm.to_responses_request`, as the OpenAI client
   does, and keeps **only that payload**, the request as it goes on the wire, re-read from
   JSON so it holds no reference to any harness object;
2. hands that payload, as a read-only :class:`Wire`, to its policy: the role is named by the
   system prompt's first sentence, the brief is the first user message, the tools and their
   parameters are the ones sent, and the results are the ``function_call_output`` items;
3. checks every call against the sent tool list and every argument and finding against the
   sent parameters (the required fields, the patterns and the enumerations), so a schema
   the provider would not let a model satisfy fails here too;
4. answers as the provider does, a raw Responses API output translated back with
   :func:`tools.llm.from_responses_output`.

The policy runs under a call profile (:func:`guarded`). Each of these raises :class:`WireLeak`:
- a call into the repository's code (the harness, the registry, the simulator) or
  ``tests/p2_support.py``;
- a frame walk;
- an ``inspect`` call;
- a ``gc`` scan. A source check (:func:`source_leaks`) refuses imports beyond the standard
library and :mod:`tools.llm`, and any name of the harness (``Workspace``, ``base``, ``rec``
and so on). ``tests/test_p2_agents_double.py`` tests both guards with negative controls.

Never a network call: the double is the client.
"""

from __future__ import annotations

import ast
import json
import re
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from tools.llm import from_responses_output, to_responses_request

REPO = Path(__file__).resolve().parents[1]
THIS = Path(__file__).resolve()

ROLE_OF_TITLE = {
    "data-quality analyst": "data_quality",
    "influent analyst": "influent",
    "identifiability analyst": "identifiability",
    "calibration analyst": "calibration",
    "experimental-design analyst": "design",
    "verifier": "verification",
}
"""The role a system prompt names in its first sentence ("You are the ... of a team")."""

ALLOWED_IMPORTS = frozenset(
    {
        "__future__",
        "ast",
        "collections.abc",
        "contextlib",
        "dataclasses",
        "json",
        "pathlib",
        "re",
        "sys",
        "typing",
        "tools.llm",
    }
)
"""What this module may import: the standard library it uses, and the wire translation."""

HARNESS_NAMES = frozenset(
    {
        "Workspace",
        "AgentRun",
        "RoleAgent",
        "Recorder",
        "Coordinator",
        "OfflineModel",
        "Workflow",
        "base",
        "rec",
        "ws",
        "signatures",
        "produced",
        "truth_store",
        "agents",
        "procedural",
        "evidence",
    }
)
"""Names a double that reads only the wire never needs: the harness's objects and modules."""

FORBIDDEN_C_CALLS = frozenset(
    {"get_objects", "get_referrers", "get_referents", "_getframe", "currentframe"}
)
"""Built-ins that reach objects the wire does not carry: a gc scan, a frame walk."""


class WireLeak(AssertionError):
    """The double reached past the request it was sent."""


class WireError(AssertionError):
    """The double's own act does not fit the request it was sent (a tool or field not sent)."""


# ------------------------------------------------------------------ the guards


def source_leaks(source: str) -> list[str]:
    """Every import or harness name in ``source`` a wire-only double would not use."""
    tree = ast.parse(source)
    leaks: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            leaks += [f"import {a.name}" for a in node.names if a.name not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "") not in ALLOWED_IMPORTS:
                leaks.append(f"from {node.module} import ...")
        elif isinstance(node, ast.Name) and node.id in HARNESS_NAMES:
            leaks.append(f"name {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr in HARNESS_NAMES:
            leaks.append(f"attribute .{node.attr}")
    return leaks


HARNESS_TREES = ("workflows", "tools", "sim", "state", "scenarios", "eval", "anchor", "scripts")
"""The repository's code packages: a wire-only policy never calls into any of them."""
HARNESS_FILES = ("tests/p2_support.py",)
"""Test support that stands in for the registry (``FakeTools``): never called from a policy."""


def _harness_file(filename: str) -> bool:
    try:
        path = Path(filename).resolve()
    except (OSError, ValueError):
        return False
    if path == THIS or REPO not in path.parents:
        return False
    rel = path.relative_to(REPO).as_posix()
    return rel.split("/", 1)[0] in HARNESS_TREES or rel in HARNESS_FILES


@contextmanager
def guarded() -> Iterator[list[str]]:
    """Profile every call made inside the block; raise :class:`WireLeak` on a reach past the wire.

    A Python call into the repository's code (:data:`HARNESS_TREES`, :data:`HARNESS_FILES`),
    into the standard library's ``inspect``, or a C call that scans objects or walks frames
    (:data:`FORBIDDEN_C_CALLS`) is a leak. A policy may be defined in a test module; what it
    calls is what is checked. The previous profiler is restored on exit.

    A profile sees calls, not attribute reads. A policy holding a captured harness object
    could still read its attributes without a call. :func:`source_leaks` covers this module.
    The end-to-end test goes further: there the harness runs in the jail's own process, so
    the double, on the privileged side, holds no harness object at all.
    """
    seen: list[str] = []

    def profile(frame: Any, event: str, arg: Any) -> None:
        if event == "call":
            name = frame.f_code.co_filename
            if _harness_file(name) or Path(name).name == "inspect.py":
                seen.append(f"{name}:{frame.f_code.co_name}")
        elif event == "c_call" and getattr(arg, "__name__", "") in FORBIDDEN_C_CALLS:
            seen.append(f"builtin {getattr(arg, '__module__', '?')}.{arg.__name__}")

    previous = sys.getprofile()
    sys.setprofile(profile)
    try:
        yield seen
    except BaseException as exc:
        # a reach past the wire is reported even when what it reached then failed
        if seen:
            raise WireLeak(f"the double reached past the wire: {seen[:5]}") from exc
        raise
    finally:
        sys.setprofile(previous)
    if seen:
        raise WireLeak(f"the double reached past the wire: {seen[:5]}")


# ------------------------------------------------------------------ the wire, read-only


@dataclass(frozen=True)
class Wire:
    """The request as the provider receives it, and what a model can read from it."""

    payload: dict[str, Any]

    @property
    def instructions(self) -> str:
        """The system prompt, as sent."""
        return str(self.payload.get("instructions", ""))

    @property
    def role(self) -> str:
        """The role the prompt's first sentence names.

        Raises:
            WireError: The prompt names no known role.
        """
        m = re.match(r"\s*You are the ([a-z-]+(?: analyst)?|verifier)\b", self.instructions)
        if m is None or m.group(1) not in ROLE_OF_TITLE:
            raise WireError(f"the prompt names no role: {self.instructions[:80]!r}")
        return ROLE_OF_TITLE[m.group(1)]

    @property
    def items(self) -> list[dict[str, Any]]:
        """The input items, as sent."""
        return list(self.payload.get("input") or [])

    @property
    def brief(self) -> dict[str, Any]:
        """The role's brief: the first user message, parsed as the JSON it is sent as."""
        first = self.items[0]
        text = first["content"] if isinstance(first.get("content"), str) else ""
        if not text:
            parts = first.get("content") or []
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return json.loads(text)

    @property
    def tools(self) -> dict[str, dict[str, Any]]:
        """Tool name -> its ``parameters``, as sent."""
        return {t["name"]: t["parameters"] for t in self.payload.get("tools") or []}

    @property
    def turn(self) -> int:
        """How many turns this role has had: the function calls it has made so far."""
        return sum(1 for i in self.items if i.get("type") == "function_call")

    def results(self) -> list[dict[str, Any]]:
        """Every tool result sent back, in order: ``call_id``, ``error`` and the parsed output."""
        out = []
        for item in self.items:
            if item.get("type") != "function_call_output":
                continue
            text = str(item.get("output", ""))
            error = text.startswith("ERROR: ")
            body = text[len("ERROR: ") :] if error else text
            try:
                parsed: Any = json.loads(body)
            except ValueError:
                parsed = body
            out.append({"call_id": item.get("call_id"), "error": error, "output": parsed})
        return out

    def call_indices(self) -> list[int]:
        """The registry call indices the successful results named, in order."""
        return [
            int(r["output"]["call_index"])
            for r in self.results()
            if not r["error"] and isinstance(r["output"], dict) and "call_index" in r["output"]
        ]

    def finding_schema(self) -> tuple[dict[str, Any], dict[str, Any]]:
        """``emit_finding``'s finding schema and the root its references resolve against."""
        params = self.tools["emit_finding"]
        return params["properties"]["finding"], params


# ------------------------------------------------------------------ checks against the wire


def _resolve(schema: dict[str, Any], root: dict[str, Any]) -> dict[str, Any]:
    while "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            raise WireError(f"a reference outside the parameters: {ref}")
        node: Any = root
        for part in ref[2:].split("/"):
            if not isinstance(node, dict) or part not in node:
                raise WireError(f"a reference that does not resolve as sent: {ref}")
            node = node[part]
        schema = node
    return schema


def _choices(schema: dict[str, Any], root: dict[str, Any]) -> set[Any] | None:
    schema = _resolve(schema, root)
    if "enum" in schema:
        return set(schema["enum"])
    m = re.fullmatch(r"\^\(([A-Za-z0-9_|]+)\)\$", str(schema.get("pattern", "")))
    if m is not None:
        return set(m.group(1).split("|"))
    for option in schema.get("anyOf", []):
        found = _choices(option, root)
        if found is not None:
            return found
    return None


def check_against(value: dict[str, Any], schema: dict[str, Any], root: dict[str, Any]) -> None:
    """Refuse a payload the sent schema does not allow.

    That is a missing required field, an unknown field where extra fields are closed, or a
    choice the field's pattern or enumeration does not offer.

    Raises:
        WireError: Naming the field.
    """
    schema = _resolve(schema, root)
    props = schema.get("properties", {})
    missing = [k for k in schema.get("required", []) if k not in value]
    if missing:
        raise WireError(f"required by the sent schema and not given: {missing}")
    if schema.get("additionalProperties") is False:
        extra = sorted(set(value) - set(props))
        if extra:
            raise WireError(f"not in the sent schema: {extra}")
    for key, given in value.items():
        if key not in props:
            continue
        options = _choices(props[key], root)
        if options is not None and isinstance(given, str) and given not in options:
            raise WireError(f"{key} = {given!r} is not one the sent schema offers ({options})")


# ------------------------------------------------------------------ the double

Act = dict[str, Any]
"""One act: ``{"call": tool, "input": {...}}`` or ``{"emit": finding}``."""
Policy = Callable[[Wire], Act]
"""What a role does next, from the wire alone."""


@dataclass
class WireDouble:
    """A :class:`tools.llm.ModelClient` whose policies read only the request as sent."""

    policies: dict[str, Policy]
    name: str = "wire-double"
    seen: list[dict[str, Any]] = field(default_factory=list)
    """Every wire payload this double was sent, in order (the test reads them back)."""

    def create(self, params: dict[str, Any]) -> dict[str, Any]:
        """One turn: translate, decide from the wire alone, answer as the provider does."""
        kwargs = to_responses_request(params)
        payload = json.loads(json.dumps(kwargs))  # the wire, holding no harness object
        self.seen.append(payload)
        wire = Wire(payload)
        role = wire.role
        policy = self.policies.get(role, emit_minimal)
        with guarded():
            act = policy(wire)
        output = self._item(wire, act, len(self.seen))
        raw = {
            "model": payload.get("model"),
            "output": [output],
            "usage": {
                "input_tokens": len(json.dumps(payload)) // 4,
                "output_tokens": len(json.dumps(output)) // 4,
                "input_tokens_details": {"cached_tokens": 0},
                "output_tokens_details": {"reasoning_tokens": 0},
            },
        }
        return from_responses_output(raw, kwargs)

    def _item(self, wire: Wire, act: Act, n: int) -> dict[str, Any]:
        sent = wire.tools
        if "emit" in act:
            schema, root = wire.finding_schema()
            check_against(act["emit"], schema, root)
            name, arguments = "emit_finding", {"finding": act["emit"]}
        else:
            name, arguments = act["call"], dict(act.get("input") or {})
            if name not in sent:
                raise WireError(f"{wire.role}: {name!r} is not a tool it was sent ({sorted(sent)})")
            check_against(arguments, sent[name], sent[name])
        return {
            "type": "function_call",
            "call_id": f"double-{n}",
            "name": name,
            "arguments": json.dumps(arguments, sort_keys=True),
        }


# ------------------------------------------------------------------ policies


def _modest(wire: Wire, field_name: str, prefer: tuple[str, ...]) -> str:
    schema, root = wire.finding_schema()
    options = _choices(schema["properties"][field_name], root) or set()
    for choice in prefer:
        if choice in options:
            return choice
    raise WireError(f"{wire.role}: none of {prefer} is offered for {field_name} ({options})")


def minimal_finding(wire: Wire) -> dict[str, Any]:
    """The role's smallest finding the sent schema allows, claiming nothing.

    Required fields only, each from the choices the sent schema offers: ``no_claim`` at
    ``low`` confidence for a claiming role; the identifiability role's no-update; the
    verifier's ``abstain`` in the round the brief names.
    """
    schema, _ = wire.finding_schema()
    required = set(schema.get("required", []))
    out: dict[str, Any] = {}
    if "claim" in required:
        out["claim"] = _modest(wire, "claim", ("no_claim",))
    if "confidence" in required:
        out["confidence"] = _modest(wire, "confidence", ("low",))
    if "kinetic_update_allowed" in required:
        out["kinetic_update_allowed"] = False
    if "verdict" in required:
        out["verdict"] = _modest(wire, "verdict", ("abstain",))
    if "round" in required:
        out["round"] = int(wire.brief["round"])
    return out


def emit_minimal(wire: Wire) -> Act:
    """Emit the minimal finding at once."""
    return {"emit": minimal_finding(wire)}


def verdict(choice: str) -> Policy:
    """The verifier's policy: one verdict, ``choice``, in the round the brief names."""

    def policy(wire: Wire) -> Act:
        finding = minimal_finding(wire)
        finding["verdict"] = _modest(wire, "verdict", (choice,))
        return {"emit": finding}

    return policy


def first_call_then(tool: str, then: Policy = emit_minimal) -> Policy:
    """Call ``tool`` with no arguments on the first turn, then act by ``then``."""

    def policy(wire: Wire) -> Act:
        if wire.turn == 0:
            return {"call": tool, "input": {}}
        return then(wire)

    return policy
