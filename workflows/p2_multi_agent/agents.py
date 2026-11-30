"""The agent P2's harness (``docs/p2_agents_design.md`` §3 to §5): the roles on P1's loop.

Package code, staged into the jail beside the entry (the lead's option A, 2026-10-26); the
entry ``workflow.py`` dispatches here when its configuration carries an ``agents`` block
(``configs/workflows/p2_agents.yaml``).

**Copied from P1** (``workflows/p1_single_agent/agent.py`` at ``main`` ``8f78881``, the
revision frozen on 2026-09-30, revision 2): the jail stages only this package, so P1 cannot
be imported. What is copied, with the changes named: ``compact``, ``check``,
``estimate_evaluations``, the tool specifications of the registry tools (the same
descriptions and schemas, so the roles see the tools as P1 did), the handlers of those
tools (over the procedural arm's series objects, with the values each call produces kept
with their registry units), the cited-value check, and the loop (``RoleAgent.run``: ask,
execute, answer; no duration guard, since P2 has no wall clock; a grant of evaluations and
assays instead of P1's whole budget; the role's turn budget; the role ends with its one
typed finding instead of ``conclude``).

**What is the agent arm's own.** The procedural arm's code steps run first (QC, the
reference fit, the null table, the signatures: ``docs/p2_agents_design.md`` §2, "kept as
code"), with every decision point at its offline fallback, and are the shared evidence
every role is shown. Then:

* each role's view admits the §3.1 allow-list and nothing else (a call outside it is
  refused in the view and recorded); ``set_sensor_status`` never returns a QC-flagged
  sensor to ``ok`` or the objective (no QC bypass, §5);
* the **projected action log** (§4, step 2): every logged call's index, tool, version,
  typed arguments with every free-text field redacted, outcome, and a compact output cut
  to the configured points; ``stored`` fetches a full output by call index;
* a role ends with one **typed finding** (``messages.py``), checked by code: a claim
  allowed in the round, every evidence item citing calls that returned, every value one a
  cited call produced, with the unit the registry gave it (rule 6; §5 "no fabricated
  values");
* the **coordinator is code** (§3.3, Q7): QC first; then the specialists whose null case
  failed, or all of them when the null stands; the design role when two findings
  conflict; then the verifier. It is the only writer of routing entries;
* **the verifier's own budget** (Q9): its calls and its named separating test are tagged
  for the registry's reserve (``agents.verifier_budget``, set by the launcher on top of
  the cell's envelope: the lead's ruling B) and refused past it; the proposers keep the
  whole envelope, exactly P1's; the report gives each side's spend;
* **round 2** (§4, steps 3 and 5): a round-1 ``fail`` runs the named test as code through
  the owning role's view on the verifier's reserve, sends the alternative back to the
  leading proposer and its claimant roles, and the verifier judges again; a test no list
  holds, invalid, or beyond the reserve counts as ``abstain``;
* **code concludes** (§4, step 6): the verifier's last verdict is final; a ``pass``
  concludes the leading admitted claim (``none`` on a standing null, else abstain), a
  last-round ``fail`` concludes ``none`` for the alternative ``none`` and abstains
  otherwise, an ``abstain`` abstains, and a round the verifier left without a verdict
  abstains. With the verifier off (an ablation) the leading admitted claim concludes,
  ``none`` on a standing null, else abstain. The admission is the evidence module's
  amended rule (``admit_agent``).

No model free text reaches ``state.json`` (§3.3): statements are templated by code, a
sensor's note is templated from its typed status, annotations are code-written; a role's
assessment (its last text) goes to ``messages.jsonl`` only.

Offline (``decider: offline``, the default) the roles are driven by :class:`OfflineModel`,
a scripted responder in this package: one tool use and one typed ``none``/``no_claim``
finding per role, so the arm runs end to end with no model and its floor is a record.
Live, each turn goes through ``tools.llm`` to the privileged gateway, which checks the
role's frozen prompt and tools and the caps.

Rule 1: nothing here reads the truth store; the hold-out is the verifier's only, through
``validate`` (its output is hidden from every proposer's projection and ``stored``, §4
step 8). Rule 4: every stochastic call is seeded with the arm's declared base
(``agents.seeds.base``) plus its call index.
"""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
from pydantic import TypeAdapter, ValidationError

import tools
from workflows.p2_multi_agent import evidence, messages
from workflows.p2_multi_agent import workflow as procedural

MODEL = procedural.MODEL
STATE_FILE = procedural.STATE_FILE
REPORT_FILE = procedural.REPORT_FILE
MESSAGES_FILE = procedural.MESSAGES_FILE
DECISIONS_FILE = procedural.DECISIONS_FILE
ABSTAIN_LABEL = procedural.ABSTAIN_LABEL
RULE = "agents"
"""The rule name the agent arm's classification carries."""

SPECIALISTS: tuple[str, ...] = (
    "data_quality",
    "influent",
    "identifiability",
    "calibration",
    "design",
)
"""The specialist roles, in the order the round-2 responders are taken and the owner of a
separating test is found (the first that holds the tool); round 1 routes by
:data:`QC_FIRST`, :data:`ROUND_ONE_ORDER`, :data:`NULL_CASE_ROUTES` and
:data:`DESIGN_ON_CONFLICT`, not by this order."""
VERIFIER = "verification"
COORDINATOR = "coordination"
ROLES: tuple[str, ...] = (*SPECIALISTS, VERIFIER)
HARNESS_ACTIONS: tuple[str, ...] = ("stored", "emit_finding")
"""The two actions every role holds beside its registry tools (§3.1)."""
HIDDEN_FROM_PROPOSERS: tuple[str, ...] = ("validate",)
"""Tools whose outputs no proposer's projection or ``stored`` carries: the hold-out stays
visible to the verifier only (§4, step 8; the review of PR #41, J7). What travels is the
verifier's typed ``Verdict``."""

REDACTED: dict[str, frozenset[str]] = {
    "set_sensor_status": frozenset({"reason"}),
    "fit_lsq": frozenset({"bounds_justification"}),
    "fit_de": frozenset({"bounds_justification"}),
    "fit_cmaes": frozenset({"bounds_justification"}),
    "bayes_mcmc": frozenset({"bounds_justification"}),
}
"""The free-text arguments the projection always redacts (§4, step 2); any other string
that is not a token is redacted as well."""
REDACTED_MARK = "<redacted>"

CLAIMS_FOR_LABEL: dict[str, tuple[str, ...]] = {
    "sensor": ("data_quality",),
    "influent": ("influent",),
    "initial_state": ("calibration",),
    "parameter": ("calibration",),
    "structural": ("calibration",),
}
"""Which role may claim each label (§3.2)."""

QC_FIRST = "data_quality"
"""The role routed first, before any specialist: data quality's QC (§4, step 1)."""

ROUND_ONE_ORDER: tuple[str, ...] = ("influent", "identifiability", "calibration")
"""The round-1 specialists in routing order, all of them when the null stands (§4, step 2)."""

NULL_CASE_ROUTES: tuple[tuple[tuple[str, ...], str, tuple[str, ...]], ...] = (
    (("NB",), "influent", ("influent",)),
    (("NM", "NS"), "calibration", ("identifiability", "calibration")),
)
"""Round 1 over a failed null: ``(null cases, gate role, roles)`` in order. When any of the
cases failed and the gate role is on, the roles that are on are routed (identifiability joins
an NM/NS stage only beside calibration, its gate)."""

DESIGN_ON_CONFLICT = "design"
"""The role routed when two findings claim different causes (§4, step 2)."""

CONFLICT_MIN_DISTINCT_CLAIMS = 2
"""How many distinct claimed labels make a conflict (the two smallest, sorted, are reported)."""

NOT_RESPONDERS: frozenset[str] = frozenset({"design"})
"""Roles never routed to answer a round-1 ``fail`` (§4, step 5)."""

ASSAY_HOLDER = "design"
"""The role that holds the stage's assay units and is shown the assay catalogue."""

OPERATOR_NOTES_ROLES: tuple[str, ...] = ("data_quality", "influent")
"""The roles whose brief carries the operator notes and the feed log's extent."""

NOT_A_SEPARATING_TEST: frozenset[str] = frozenset({"set_sensor_status"})
"""Tools a verdict may never name as its separating test: a judgement, not a test."""

LABEL_TIE_BREAK: tuple[str, ...] = (*procedural.P0_ORDER, "none")
"""The leading claim's second key, by the label vocabulary's keys: P0's label order, then
``none``, so at equal confidence a label claim leads a ``none`` claim (a test pins the head
to ``P0_ORDER``)."""

CONFIDENCE_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}
"""The leading claim's first key: a finding's stated confidence, highest first; the label's
place in P0's order breaks a tie (:meth:`AgentRun.leading`). Frozen with the other rule
tables (the lead's "yes to the rule tables", 2026-11-01)."""

_TOKEN = TypeAdapter(messages.Token)
_NAME = TypeAdapter(messages.Name)


class ActionError(Exception):
    """The harness refused an action (reported to the model, never a crash)."""


# ------------------------------------------------------------------ copied from P1


def _f(x: Any) -> float | None:
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else None


def _nan(values: list[Any]) -> np.ndarray:
    return np.array([np.nan if v is None else float(v) for v in values], dtype=float)


def _round(x: float) -> float | None:
    v = _f(x)
    return None if v is None else float(f"{v:.5g}")


def compact(value: Any, preview: int) -> Any:
    """A tool output made readable: long arrays summarised, floats to five digits (P1's)."""
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, dict):
        return {str(k): compact(v, preview) for k, v in value.items()}
    if isinstance(value, list | tuple):
        flat = all(isinstance(v, int | float) or v is None for v in value)
        if flat and len(value) > preview:
            arr = _nan(list(value))
            finite = arr[np.isfinite(arr)]
            head = [_round(v) if v is not None else None for v in value[: preview // 2]]
            tail = [_round(v) if v is not None else None for v in value[-(preview // 2) :]]
            return {
                "n": len(value),
                "n_missing": int(arr.size - finite.size),
                "min": _round(finite.min()) if finite.size else None,
                "max": _round(finite.max()) if finite.size else None,
                "mean": _round(finite.mean()) if finite.size else None,
                "first": head,
                "last": tail,
            }
        return [compact(v, preview) for v in value]
    if isinstance(value, bool) or value is None or isinstance(value, str | int):
        return value
    if isinstance(value, float):
        return _round(value)
    return value


def check(value: Any, schema: dict[str, Any], where: str = "input") -> None:
    """Validate a tool input against the JSON-schema subset the tool specs use (P1's).

    Raises:
        ActionError: On the first mismatch, naming where it is.
    """
    kinds = schema.get("type")
    if isinstance(kinds, str):
        kinds = [kinds]
    if kinds:
        ok = False
        for kind in kinds:
            if (
                (kind == "null" and value is None)
                or (kind == "object" and isinstance(value, dict))
                or (kind == "array" and isinstance(value, list))
                or (kind == "string" and isinstance(value, str))
                or (kind == "boolean" and isinstance(value, bool))
                or (kind == "integer" and isinstance(value, int) and not isinstance(value, bool))
                or (
                    kind == "number"
                    and isinstance(value, int | float)
                    and not isinstance(value, bool)
                    and math.isfinite(float(value))
                )
            ):
                ok = True
        if not ok:
            raise ActionError(f"{where}: expected {' or '.join(kinds)}, got {value!r:.80}")
    if "enum" in schema and value not in schema["enum"]:
        raise ActionError(f"{where}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                raise ActionError(f"{where}: missing required field {key!r}")
        if schema.get("additionalProperties") is False:
            extra = sorted(set(value) - set(props))
            if extra:
                raise ActionError(f"{where}: unknown field(s) {extra}")
        extra_schema = schema.get("additionalProperties")
        for key, item in value.items():
            if key in props:
                check(item, props[key], f"{where}.{key}")
            elif isinstance(extra_schema, dict):
                check(item, extra_schema, f"{where}.{key}")
    if isinstance(value, list):
        if len(value) < int(schema.get("minItems", 0)):
            raise ActionError(f"{where}: needs at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(value) > int(schema["maxItems"]):
            raise ActionError(f"{where}: at most {schema['maxItems']} item(s)")
        if "items" in schema:
            for i, item in enumerate(value):
                check(item, schema["items"], f"{where}[{i}]")


def _ceiling(value: Any, limit: int, name: str) -> int:
    if value is None:
        return int(limit)
    if int(value) > int(limit):
        raise ActionError(f"{name} = {value} exceeds the registry's ceiling of {limit}")
    return int(value)


def estimate_evaluations(name: str, inp: dict[str, Any], ceilings: dict[str, Any]) -> int:
    """The registry's evaluation bound for a sized call, as its cost functions compute it (P1's)."""
    c = ceilings.get(name, {})
    k = len(inp.get("parameters") or [])
    if name == "gsa_morris":
        return _ceiling(inp.get("n_trajectories"), c["n_trajectories"], "n_trajectories") * (k + 1)
    if name == "gsa_sobol":
        n = _ceiling(inp.get("n_samples"), c["n_samples"], "n_samples")
        return n * (2 * k + 2) if inp.get("second_order", True) else n * (k + 2)
    if name == "fisher_info":
        return 2 * k + 1
    if name == "profile_likelihood":
        grid = _ceiling(inp.get("n_grid"), c["n_grid"], "n_grid")
        starts = _ceiling(inp.get("n_starts"), c["n_starts"], "n_starts")
        return grid * starts * int(c["max_nfev_per_start"])
    if name == "fit_lsq":
        return _ceiling(inp.get("n_starts"), c["n_starts"], "n_starts") * _ceiling(
            inp.get("max_nfev_per_start"), c["max_nfev_per_start"], "max_nfev_per_start"
        )
    if name == "fit_de":
        pop = _ceiling(inp.get("popsize"), c["popsize"], "popsize")
        gens = _ceiling(inp.get("max_generations"), c["max_generations"], "max_generations")
        return pop * max(k, 1) * (gens + 1)
    if name == "fit_cmaes":
        return _ceiling(inp.get("max_evaluations"), c["max_evaluations"], "max_evaluations")
    if name == "bayes_mcmc":
        walkers = _ceiling(inp.get("n_walkers"), c["n_walkers"], "n_walkers")
        steps = _ceiling(inp.get("n_steps"), c["n_steps"], "n_steps")
        return walkers * (steps + 1)
    if name == "voi_assay":
        return _ceiling(inp.get("n_outer"), c["n_outer"], "n_outer")
    return 1 if name == "simulate" else 0


def _dump(out: Any) -> Any:
    """A tool output as JSON values (a registry model; a test double offers the same method)."""
    return out.model_dump(mode="json")


def _claim_of(finding: Any) -> str | None:
    """A finding's claim, for the messages that carry one."""
    if isinstance(finding, messages.SensorFinding | messages.InfluentFinding | messages.CalFinding):
        return str(finding.claim)
    return None


# ------------------------------------------------------------------ the record


class Recorder:
    """Every tool call, by role, with the outputs and the values each call produced.

    ``produced[index][key]`` holds ``(value, unit, sensor)`` triples: what an evidence
    item may cite under ``key`` from that call, with the unit the registry gave the value
    (rule 6) and the sensor it concerns (``None`` for a value no single sensor owns).
    """

    def __init__(self) -> None:
        """Start empty."""
        self.actions: list[dict[str, Any]] = []
        self.failures: list[dict[str, Any]] = []
        self.refusals: list[dict[str, str]] = []
        self.by_role: dict[str, dict[str, float]] = {}
        self.outputs: dict[int, Any] = {}
        self.produced: dict[int, dict[str, list[tuple[Any, str, str | None]]]] = {}
        self.origins: dict[int, str] = {}
        """Each stored output's origin: ``"agent"`` (a role's call) or ``"code"`` (a code
        step's, copied in by :meth:`Workspace.import_code_outputs`; B8)."""
        self.not_citable: dict[int, list[str]] = {}
        """Per stored output, the shown keys it carries that no evidence item may cite (B7)."""
        self.evals_charged = 0
        self.tags: list[dict[str, Any]] = []
        """Each call's reserve tag beside its step (``call_index``, ``step``,
        ``charged_to``): the report carries it, so the privileged count by tag
        (``spend.json``) can be cross-checked against the workflow's steps (M4)."""

    @staticmethod
    def next_index() -> int:
        """The registry's call count: the index the next call will carry."""
        return int(tools.remaining().n_calls)

    def call(
        self, role: str, step: str, name: str, charge_to: str | None = None, **args: Any
    ) -> tuple[Any, int]:
        """Call a tool, record it under the role, and re-raise its error after recording.

        The call is tagged for the registry's reserves with ``charge_to`` (default: the
        role): the verifier's calls, and the separating test it names, draw on its own
        reserve (Q9) whichever role's view runs them; the spend is booked under the
        charged role, the step keeps the role whose view ran it. A call charged to a
        reserve is booked from that reserve's drop, since the reserve is on top of the
        envelope (the lead's ruling B) and the envelope does not move for it; every other
        call from the envelope's.
        """
        charged = charge_to or role
        before = tools.remaining()
        held_before = tools.reserves().get(charged)
        index = int(before.n_calls)
        record: dict[str, Any] = {
            "step": f"{role}.{step}",
            "name": name,
            "version": "",
            "args_hash": "",
            "seq": None,
            "call_index": index,
            "outcome": "ok",
            "detail": "",
        }
        try:
            out = tools.call(name, _role=charged, **args)
        except tools.BudgetExceededError as exc:
            record["outcome"], record["detail"] = "budget_exceeded", str(exc)[:300]
            raise
        except tools.ToolError as exc:
            record["outcome"], record["detail"] = "error", str(exc)[:300]
            raise
        finally:
            logged = tools.last_call() or {}
            record["version"] = str(logged.get("version", ""))
            record["args_hash"] = str(logged.get("args_hash", ""))
            record["seq"] = logged.get("seq")
            self.actions.append(record)
            self.origins[index] = "agent"
            self.tags.append(
                {
                    "call_index": index,
                    "seq": record["seq"],
                    "step": record["step"],
                    "charged_to": charged,
                }
            )
            after = tools.remaining()
            use = self.by_role.setdefault(
                charged, {"evaluations": 0, "wall_clock_s": 0.0, "assay_units": 0, "calls": 0}
            )
            if held_before is not None:  # the reserve paid: its drop is the spend
                held_after = tools.reserves().get(charged, held_before)
                spent = int(held_before["simulator_evals"]) - int(held_after["simulator_evals"])
                assays = int(held_before["assay_units"]) - int(held_after["assay_units"])
            else:
                spent = int(before.simulator_evals) - int(after.simulator_evals)
                assays = int(before.assay_units) - int(after.assay_units)
            use["evaluations"] += spent
            use["wall_clock_s"] += 60.0 * (
                float(before.wall_clock_min) - float(after.wall_clock_min)
            )
            use["assay_units"] += assays
            use["calls"] += 1
            self.evals_charged += spent
        return out, index

    def failure(
        self,
        role: str,
        step: str,
        name: str,
        kind: str,
        message: str,
        fallback: str,
        index: int | None,
    ) -> None:
        """Record a tool that did not deliver, or an action the harness refused."""
        self.failures.append(
            {
                "step": f"{role}.{step}",
                "name": name,
                "call_index": index,
                "kind": kind,
                "message": message[:300],
                "fallback": fallback,
            }
        )

    def ok_index(self, index: int) -> dict[str, Any] | None:
        """The action record of a call that returned, by call index; None otherwise."""
        for a in self.actions:
            if a["call_index"] == index and a["outcome"] == "ok":
                return a
        return None

    def produce(
        self, index: int, key: str, value: Any, unit: str, sensor: str | None = None
    ) -> None:
        """Record a value a call produced under ``key``, with its unit and its sensor."""
        if value is None or (isinstance(value, float) and not math.isfinite(value)):
            return
        self.produced.setdefault(index, {}).setdefault(key, []).append((value, unit, sensor))

    def citable(self, index: int) -> list[str]:
        """The keys an evidence item may cite from call ``index``, sorted."""
        return sorted(self.produced.get(index, {}))

    def store(
        self, index: int, result: Any, shown: Any, origin: str, names: frozenset[str]
    ) -> None:
        """Keep a call's result with its origin, and list the shown keys it cannot cite.

        ``shown`` is the result as the role reads it, ``names`` the run's identifiers (see
        :func:`shown_keys`). Every number, flag and array shown is either citable (a key
        :meth:`produce` recorded for ``index``) or listed in ``not_citable`` (B7).
        """
        self.outputs[index] = result
        self.origins[index] = origin
        self.not_citable[index] = sorted(shown_keys(shown, names) - set(self.citable(index)))


class CodeRecorder(procedural.Recorder):
    """The procedural recorder of the agent arm's code steps, keeping what each call returned.

    The procedural ``Recorder`` keeps the actions and failures only. The agent arm's code
    steps run on this subclass instead, so their outputs can be copied into the workspace
    under their own call indices (B8). The procedural arm, and its frozen record, never
    use it: ``workflows/p2_multi_agent/workflow.py`` is unchanged.
    """

    def __init__(self) -> None:
        """Start empty."""
        super().__init__()
        self.outputs: dict[int, Any] = {}

    def call(self, role: str, step: str, name: str, **args: Any) -> Any:
        """The procedural call, keeping its output under its call index when it returns."""
        index = int(tools.remaining().n_calls)  # the index the procedural record gives it
        out = super().call(role, step, name, **args)
        self.outputs[index] = out
        return out

    @classmethod
    def install(cls, base: Any) -> CodeRecorder:
        """Put a fresh one in place of ``base``'s recorder and of every view's."""
        rec = cls()
        base.rec = rec
        for view in base.views.values():
            view.rec = rec
        return rec


CITATION_NOTE = (
    "An evidence item cites call indices and, under `values`, keys those calls list as "
    "`citable`, with the values they show. Every other number a call shows is listed as "
    "`not_citable`. The code steps' calls are in `projected_log` with origin `code`: "
    "`stored` fetches any of them, and they are cited like your own. `null_table`, "
    "`placement` and `signatures` are not calls: cite the calls they rest on."
)
"""What every brief says about citing (B7, B8)."""

CITED_KEYS_SHOWN = 20
"""At most this many valid keys are named in a refusal of an unknown key (B7)."""

_SUMMARY_KEYS = frozenset({"n", "n_missing", "min", "max", "mean", "first", "last"})
"""The keys :func:`compact` gives a long array's summary: the array, not its own values."""


def shown_keys(
    value: Any, names: frozenset[str] = frozenset(), name: str | None = None
) -> set[str]:
    """The field names of every number, flag and array in a shown result.

    A value is named by its nearest field name. A list, or a key in ``names`` (the run's
    parameters, sensors, channels and feeds: keys that index a value rather than name
    it), passes the name above it down, so ``mu_star`` names every value
    of ``by_output.ph.mu_star.k_m_ac``. A long array's summary (:func:`compact`) is the
    array, named once. Strings are labels, not values.
    """
    if isinstance(value, dict):
        if name is not None and set(value) == _SUMMARY_KEYS:
            return {name}
        out: set[str] = set()
        for k, v in value.items():
            k = str(k)
            out |= shown_keys(v, names, name if k in names else k)
        return out
    if isinstance(value, list | tuple):
        out = set()
        for v in value:
            out |= shown_keys(v, names, name)
        return out
    if isinstance(value, bool | int | float) and name is not None:
        return {name}
    return set()


class RoleView:
    """One role's view of the registry: its allow-list (§3.1), then the registry."""

    def __init__(
        self, role: str, allowed: list[str], rec: Recorder, charge_to: str | None = None
    ) -> None:
        """Set up; ``charge_to`` tags the view's calls for another role's reserve."""
        self.role = role
        self.allowed = frozenset(allowed)
        self.rec = rec
        self.charge_to = charge_to

    def call(self, step: str, name: str, **args: Any) -> tuple[Any, int]:
        """Call ``name`` if the role holds it; refuse and record otherwise.

        Raises:
            ActionError: The tool is not on the role's list (nothing was called).
        """
        if name not in self.allowed:
            self.rec.refusals.append({"role": self.role, "step": step, "name": name})
            self.rec.failure(
                self.role,
                step,
                f"p2.{self.role}.refused",
                "error",
                f"{name} is not on the {self.role} role's list",
                "not called",
                None,
            )
            raise ActionError(f"{name} is not on the {self.role} role's list")
        return self.rec.call(self.role, step, name, charge_to=self.charge_to, **args)


# ------------------------------------------------------------------ the projection


def is_token(value: Any) -> bool:
    """Whether a string is a token (an identifier or a number as text), never prose."""
    try:
        _TOKEN.validate_python(value)
    except ValidationError:
        return False
    return isinstance(value, str)


def redact(name: str, args: Any) -> Any:
    """The typed arguments of a call with every free-text field redacted (§4, step 2).

    The declared free-text fields of ``name`` (:data:`REDACTED`) are always redacted; any
    other string that is not a token is redacted too, at any depth. Numbers, booleans,
    tokens and identifiers pass.
    """
    declared = REDACTED.get(name, frozenset())

    def walk(x: Any, key: str | None) -> Any:
        if key is not None and key in declared:
            return REDACTED_MARK
        if isinstance(x, str):
            return x if is_token(x) else REDACTED_MARK
        if isinstance(x, dict):
            return {str(k): walk(v, str(k)) for k, v in x.items()}
        if isinstance(x, list | tuple):
            return [walk(v, None) for v in x]
        return x

    return walk(args, None)


def cut_points(value: Any, max_points: int) -> Any:
    """An output with every flat numeric array cut to at most ``max_points`` points."""
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, dict):
        return {str(k): cut_points(v, max_points) for k, v in value.items()}
    if isinstance(value, list | tuple):
        flat = all(isinstance(v, int | float) or v is None for v in value)
        if flat and len(value) > max_points:
            stride = max(1, math.ceil(len(value) / max_points))
            return [compact(v, max_points) for v in list(value)[::stride]]
        return [cut_points(v, max_points) for v in value]
    return value


def spent_in_all(rem: Any, held: dict[str, dict[str, Any]]) -> tuple[int, int]:
    """What the meter charged in all: the envelope's spend plus every reserve's.

    ``rem`` is the registry's ``remaining()`` (the envelope's remainder, the reserves
    apart: the lead's Q9 ruling B) and ``held`` its ``reserves()``; a reserve's spend is
    its total less what is left of it. With no reserve this is the envelope's spend alone,
    so the procedural arm's self-report is unchanged. Evaluations, then assay units.
    """
    evals = int(rem.simulator_evals_total) - int(rem.simulator_evals)
    assays = int(rem.assay_units_total) - int(rem.assay_units)
    for r in held.values():
        evals += int(r["simulator_evals_total"]) - int(r["simulator_evals"])
        assays += int(r["assay_units_total"]) - int(r["assay_units"])
    return evals, assays


def project(
    rec: Recorder,
    args_by_index: dict[int, dict[str, Any]],
    max_points: int,
    preview: int,
    *,
    hidden: tuple[str, ...] = (),
) -> list[dict[str, Any]]:
    """The projected action log: what a role is shown of the calls.

    A call of a tool in ``hidden`` keeps its index, tool, arguments and outcome and loses
    its output (``hidden: true``): a proposer's projection hides ``validate`` (§4, step 8).
    """
    out = []
    for a in rec.actions:
        index = int(a["call_index"])
        entry = {
            "call_index": index,
            "role": a["step"].split(".", 1)[0],
            "tool": a["name"],
            "version": a["version"],
            "args": redact(a["name"], args_by_index.get(index, {})),
            "outcome": a["outcome"],
            "origin": rec.origins.get(index, "agent"),
        }
        if a["name"] in hidden:
            entry["hidden"] = True
        elif index in rec.outputs:
            # a code step's output is listed with its citable keys and fetched with
            # `stored`: copied into every brief it would multiply each turn's size (B8)
            entry["citable"] = rec.citable(index)
            if entry["origin"] != "code":
                entry["output"] = compact(cut_points(rec.outputs[index], max_points), preview)
                entry["not_citable"] = rec.not_citable.get(index, [])
        out.append(entry)
    return out


# ------------------------------------------------------------------ tool specifications

_NUM = {"type": "number"}
_INT = {"type": "integer"}
_STR = {"type": "string"}
_BOOL = {"type": "boolean"}
_STRS = {"type": "array", "items": _STR}
_MULT = {"type": "object", "additionalProperties": _NUM}
_WINDOWS = {
    "type": "array",
    "items": {"type": "array", "items": _NUM, "minItems": 2, "maxItems": 2},
}
_STATUSES = ("ok", "quarantined", "excluded", "flagged")


def _obj(desc: str, props: dict[str, Any], required: tuple[str, ...] = ()) -> dict[str, Any]:
    return {
        "type": "object",
        "description": desc,
        "properties": props,
        "required": list(required),
        "additionalProperties": False,
    }


def _d(schema: dict[str, Any], desc: str) -> dict[str, Any]:
    return {**schema, "description": desc}


_PARAMS = _d(_STRS, "Calibratable parameter names")
_RAW = _d(
    _BOOL,
    "true: read the observed record, without any quarantine (recorded as such); default "
    "false: as fits and the objective read it",
)
_SENSORS = _d(_STRS, "Sensor names whose calibration data to use (default: the objective)")


def registry_tool_specs() -> dict[str, dict[str, Any]]:
    """The registry tools as P1 specifies them, by name (the same text, the same schemas)."""
    fit_common = {
        "parameters": _PARAMS,
        "sensors": _SENSORS,
        "start": _d(_MULT, "Start point, parameter -> multiplier (default: the defaults)"),
        "bounds": _d(
            {"type": "object", "additionalProperties": {"type": "array", "items": _NUM}},
            "Parameter -> [lower, upper] inside the declared bounds; needs bounds_justification",
        ),
        "bounds_justification": _d(_STR, "Why the declared bounds are narrowed"),
    }
    specs = [
        (
            "inspect_record",
            "Read part of the calibration window's record: one sensor's samples, the feed "
            "log, or the feed assays. No registry call and no budget.",
            {
                "what": {"type": "string", "enum": ["sensor", "feed_log", "feed_assays"]},
                "name": _d(_STR, "Sensor name (what = sensor) or feed name (optional filter)"),
                "start_d": _NUM,
                "end_d": _NUM,
                "max_points": _INT,
                "raw": _RAW,
            },
            ("what",),
        ),
        (
            "describe_model",
            "The fitted model's interface: parameters with defaults, bounds and units; "
            "output channels with units. No evaluation.",
            {},
            (),
        ),
        (
            "feed_loads",
            "The daily COD, TKN, TAN and charge loads the feed log implies through the "
            "declared catalogue. No evaluation.",
            {},
            (),
        ),
        (
            "data_qc",
            "Rule-based quality checks per sensor over the calibration window: unit and "
            "timestamp checks, flatlines, spikes, drift, and missingness during high-load "
            "event windows. No evaluation.",
            {
                "sensors": _d(_STRS, "Sensor names (default: every sensor)"),
                "event_load_quantile": _d(
                    {"type": ["number", "null"]},
                    "Days above this quantile of the declared COD load are the event "
                    "windows (default from the configuration; null for none)",
                ),
                "raw": _RAW,
            },
            (),
        ),
        (
            "mass_balance",
            "COD and N closure over consecutive windows of the calibration window, and the "
            "consistency of the implied charge balance. No evaluation.",
            {"window_d": _d(_NUM, "Window width, d (default from the configuration)")},
            (),
        ),
        (
            "simulate",
            "One evaluation of the fitted model over the whole record at the given "
            "multipliers (default 1.0). Returns a summary per observed sensor on the "
            "calibration window; its call index names the prediction for residual_diag, "
            "validate and request_assay.",
            {
                "parameters": _d(_MULT, "Parameter -> multiplier; others stay at 1.0"),
                "biomass_scale": _d(_NUM, "Multiplier on every initial biomass state"),
            },
            (),
        ),
        (
            "gsa_morris",
            "Morris elementary-effects screening on the calibration window. Cost "
            "n_trajectories x (k + 1) evaluations.",
            {
                "parameters": _PARAMS,
                "outputs": _d(_STRS, "Model output channels (default: the objective's)"),
                "summary": {"type": "string", "enum": ["mean", "final", "max", "min"]},
                "n_trajectories": _INT,
            },
            ("parameters",),
        ),
        (
            "gsa_sobol",
            "Variance-based Sobol indices (first, total and optionally second order) on "
            "the calibration window. Cost n_samples x (2k + 2) evaluations with second "
            "order; n_samples a power of two.",
            {
                "parameters": _PARAMS,
                "outputs": _d(_STRS, "Model output channels (default: the objective's)"),
                "summary": {"type": "string", "enum": ["mean", "final", "max", "min"]},
                "n_samples": _INT,
                "second_order": _BOOL,
            },
            ("parameters",),
        ),
        (
            "fisher_info",
            "Fisher information of the named sensors' calibration data about the "
            "parameters at a point: conditioning, correlations, null directions and "
            "Cramer-Rao bounds. Costs about 2k + 1 evaluations.",
            {"parameters": _PARAMS, "sensors": _SENSORS, "at": _d(_MULT, "Point (default 1.0)")},
            ("parameters",),
        ),
        (
            "profile_likelihood",
            "Profile likelihood of one parameter with the others refitted: practical "
            "identifiability. Cost up to n_grid x n_starts x the fitter's evaluations.",
            {
                "parameters": _PARAMS,
                "profile": _d(_STR, "The profiled parameter (one of parameters)"),
                "sensors": _SENSORS,
                "center": _d(_MULT, "Centre of the grid (default 1.0)"),
                "n_grid": _INT,
                "n_starts": _INT,
            },
            ("parameters", "profile"),
        ),
        (
            "fit_lsq",
            "Constrained multistart least squares on the calibration window. Cost at most "
            "n_starts x max_nfev_per_start evaluations.",
            {**fit_common, "n_starts": _INT, "max_nfev_per_start": _INT},
            ("parameters",),
        ),
        (
            "fit_de",
            "Differential evolution on the calibration window. Cost about popsize x k x "
            "(max_generations + 1) evaluations.",
            {**fit_common, "popsize": _INT, "max_generations": _INT},
            ("parameters",),
        ),
        (
            "fit_cmaes",
            "CMA-ES on the calibration window. Cost at most max_evaluations.",
            {**fit_common, "max_evaluations": _INT},
            ("parameters",),
        ),
        (
            "bayes_mcmc",
            "Reduced-parameter MCMC on the calibration window (uniform prior on the bounds). "
            "Cost n_walkers x n_steps evaluations. Report its intervals only if converged.",
            {
                **fit_common,
                "from_fit": _d(_INT, "Call index of a fit whose optimum is the start"),
                "likelihood": {"type": "string", "enum": ["gaussian", "ar1", "heteroscedastic"]},
                "n_walkers": _INT,
                "n_steps": _INT,
            },
            ("parameters",),
        ),
        (
            "residual_diag",
            "Residual structure of one sensor against a prediction on the calibration "
            "window: bias, serial structure, trend, and structure by load, time, feed batch, "
            "feed fraction and temperature. The result adds the standardised summary "
            "(bias_z, rmse_z, step_z, step_day, early_bias_z, late_bias_z). No evaluation.",
            {
                "sensor": _STR,
                "prediction": _d(_INT, "Call index of a simulate"),
                "n_bins": _INT,
                "raw": _RAW,
            },
            ("sensor", "prediction"),
        ),
        (
            "request_assay",
            "Request a laboratory assay on a day inside the calibration window, at its "
            "declared cost in assay units and its turnaround. With a prediction, the result "
            "adds the predicted value and the disagreement in sd units (disagreement_z).",
            {
                "assay": _STR,
                "day": _NUM,
                "prediction": _d(_INT, "Call index of a simulate to compare with"),
            },
            ("assay", "day"),
        ),
        (
            "voi_assay",
            "Expected information gain of each requestable assay on a day, from the draws "
            "of a sampler call. Costs evaluations (n_outer).",
            {
                "posterior": _d(_INT, "Call index of a bayes_mcmc"),
                "day": _NUM,
                "assays": _STRS,
                "n_outer": _INT,
                "n_inner": _INT,
            },
            ("posterior", "day"),
        ),
        (
            "set_sensor_status",
            "Record your judgement of one sensor: status, whether it enters the objective, "
            "and windows to quarantine. A quarantine is a mask: fits, the objective and "
            "the diagnostics read through it, a diagnostic may read the record with raw, "
            "and the series itself is never edited. A quarantine must leave the sensor at "
            "least 4 samples in the calibration window (drop a whole sensor with status "
            "excluded), and one objective sensor with a hold-out sample must stay in the "
            "objective. reset lifts the sensor's earlier quarantine (logged as a reversal). "
            "A flagged or excluded sensor never enters the objective, and a sensor the "
            "quality checks flagged is never set ok.",
            {
                "sensor": _STR,
                "status": {"type": "string", "enum": list(_STATUSES)},
                "in_objective": _BOOL,
                "quarantine": _d(_WINDOWS, "[[start_d, end_d], ...]"),
                "reset": _d(_BOOL, "true: lift this sensor's earlier quarantine first"),
                "reason": _STR,
            },
            ("sensor", "status", "in_objective", "reason"),
        ),
        (
            "declared_background",
            "The plant's declared background at this tier: the published envelope of the "
            "reference calibration's statistics on clean records, with its procedure. No "
            "evaluation.",
            {},
            (),
        ),
        (
            "validate",
            "The one test of a stored prediction on the frozen hold-out window: metrics "
            "per objective channel. The verifier's tool only; the result's call index is "
            "what a verdict's holdout field cites.",
            {"prediction": _d(_INT, "Call index of a simulate")},
            ("prediction",),
        ),
    ]
    return {
        name: {"name": name, "description": desc, "input_schema": _obj(desc, props, req)}
        for name, desc, props, req in specs
    }


def role_tool_specs(role: str, allowed: list[str]) -> list[dict[str, Any]]:
    """The tools a role is offered: its registry tools, ``stored`` and its ``emit_finding``.

    ``emit_finding``'s schema is the role's typed message (``messages.FINDINGS``), so the
    model is shown exactly the fields code will check. The message's ``$defs`` are hoisted
    to the root of the tool's ``input_schema``: Pydantic's references are root-relative
    (``#/$defs/EvidenceRef``), and the client sends ``input_schema`` itself as the tool's
    parameters, so nested ``$defs`` would leave every reference dangling and the model blind
    to the shape of an evidence item, a hold-out or a separating test (the live pilot of
    2026-11-13; the lead's "stop, and yes to the fix", 2026-11-17).
    """
    registry = registry_tool_specs()
    unknown = sorted(set(allowed) - set(registry))
    if unknown:
        raise ValueError(f"{role}: no specification for {unknown}")
    specs = [registry[name] for name in registry if name in allowed]
    specs.append(
        {
            "name": "stored",
            "description": "Fetch the full stored output of an earlier call by call index.",
            "input_schema": _obj("stored", {"call_index": _INT}, ("call_index",)),
        }
    )
    model = messages.FINDINGS[role]
    schema = model.model_json_schema()
    defs = schema.pop("$defs", None)
    input_schema: dict[str, Any] = {
        "type": "object",
        "description": f"{model.__name__}",
        "properties": {"finding": schema},
        "required": ["finding"],
        "additionalProperties": False,
    }
    if defs:
        input_schema["$defs"] = defs  # where "#/$defs/..." resolves: the sent root
    specs.append(
        {
            "name": "emit_finding",
            "description": (
                f"Your one typed finding ({model.__name__}); it ends your turns. Every "
                "evidence item cites call indices of this run and carries numbers those "
                "calls returned, with their unit symbols."
            ),
            "input_schema": input_schema,
        }
    )
    return specs


# ------------------------------------------------------------------ the workspace


def _mask(s: Any, window: tuple[float, float]) -> np.ndarray:
    """Samples of a procedural series inside ``[start, end)`` (the hold-out's first instant out)."""
    return (s.t >= window[0]) & (s.t < window[1])


QUARANTINE_FLOOR = 4
"""The fewest calibration samples a role's quarantine may leave a sensor: ``residual_diag``'s
own minimum, so a quarantined sensor stays diagnosable (B9). A whole sensor is dropped by
``status: excluded``, never by quarantining the whole window."""


class Workspace:
    """The run as the roles work on it, over the procedural arm's state.

    Holds the procedural ``Workflow`` (its series, model interface, reference fit, null
    table and signatures), the stored results of the roles' calls, and the handlers of
    the tools the roles may call. Every handler returns what the model reads: a compact
    result, the call index, and the budget left.
    """

    def __init__(self, base: Any, cfg: dict[str, Any], rec: Recorder) -> None:
        """Set up over the procedural state."""
        self.base = base
        self.cfg = cfg
        self.rec = rec
        self.agents_cfg = cfg["agents"]
        self.preview = int(self.agents_cfg["projection"]["preview"])
        self.max_points = int(self.agents_cfg["projection"]["max_points"])
        self.lab: dict[str, str] = dict(base.lab)
        self.labels = sorted(set(self.lab.values()))
        self.series = base.series
        self.cal, self.holdout = base.cal, base.holdout
        self.manifest = base.manifest
        self.params: list[str] = list(base.model.get("parameters", []))
        self.lower: dict[str, float] = dict(base.model.get("lower", {}))
        self.upper: dict[str, float] = dict(base.model.get("upper", {}))
        self.units: dict[str, str] = dict(base.model.get("units", {}))
        self.outputs: list[str] = sorted(
            set(base.baseline.outputs) if base.baseline is not None else set()
        )
        self.feed_log = base.feed_log
        self.names: frozenset[str] = frozenset(
            {*self.params, *self.series, *self.outputs, *self.feed_log}
            | {s.channel for s in self.series.values()}
        )
        """Keys that index a shown value rather than name it (:func:`shown_keys`)."""
        self.feed_assays = tools.run.feed_assays()
        self.notes = tools.run.operator_notes()
        self.sims: dict[int, Any] = {}
        self.sim_params: dict[int, dict[str, float]] = {}
        self.fits: dict[int, Any] = {}
        self.fit_bounds: dict[int, dict[str, tuple[float, float]]] = {}
        self.posteriors: dict[int, Any] = {}
        self.fishers: dict[int, Any] = {}
        self.profiles: dict[int, Any] = {}
        self.args_by_index: dict[int, dict[str, Any]] = {}
        self.validation: dict[str, Any] | None = None
        self.assay_checks: list[dict[str, Any]] = []
        self.bounds_narrowed: dict[str, tuple[float, float]] = {}
        self.sensor_reason_lengths: dict[str, int] = {}
        self.masks: dict[str, list[tuple[float, float]]] = {}
        """The roles' quarantines, sensor -> ``[start, end)`` windows: a mask the fits, the
        objective and the diagnostics read through, never a write to the series (B9)."""
        self.reversals: list[dict[str, Any]] = []
        """Each lifted quarantine: the sensor, the windows lifted and the role (B9)."""
        if base.baseline is not None and base.baseline_index is not None:
            self.sims[int(base.baseline_index)] = base.baseline
            self.sim_params[int(base.baseline_index)] = {}
        if base.reference_prediction is not None and base.prediction_index is not None:
            self.sims[int(base.prediction_index)] = base.reference_prediction
            self.sim_params[int(base.prediction_index)] = dict(base.reference_optimum)

    # -- data ----------------------------------------------------------------------------
    def sensor(self, name: Any) -> Any:
        """A sensor by name.

        Raises:
            ActionError: If the tier carries no such sensor.
        """
        if not isinstance(name, str) or name not in self.series:
            raise ActionError(f"no sensor {name!r} at this tier; sensors: {sorted(self.series)}")
        return self.series[name]

    def objective(self) -> list[Any]:
        """The sensors currently in the calibration objective."""
        return [s for s in self.series.values() if s.in_objective]

    def covered(self, s: Any, windows: Any = None) -> np.ndarray:
        """Samples of ``s`` the roles' quarantine covers (``windows``: instead of its mask)."""
        hit = np.zeros(s.t.shape, dtype=bool)
        for a, b in self.masks.get(s.name, []) if windows is None else windows:
            hit |= (s.t >= a) & (s.t < b)  # [start, end), as every window here (J13)
        return hit

    def values(self, s: Any, *, raw: bool = False) -> np.ndarray:
        """A sensor's values as a tool reads them (B9).

        Through the roles' quarantine mask by default: the series the code steps left, with
        the masked samples missing. With ``raw`` the observed record itself, as the
        procedural arm's diagnostics read it (``Series.observed(raw=True)``). Neither writes
        the series.
        """
        if raw:
            return s.raw
        return np.where(self.covered(s), np.nan, s.value)

    def n_observed(self, s: Any, window: tuple[float, float], windows: Any = None) -> int:
        """Samples with a value inside ``window``, through the mask (or ``windows``)."""
        live = np.isfinite(s.value) & ~self.covered(s, windows)
        return int(np.sum(live & _mask(s, window)))

    def observed(self, s: Any, window: tuple[float, float]) -> dict[str, Any]:
        """An ``ObservedSeries`` payload on ``[start, end)``, read through the mask."""
        keep = _mask(s, window)
        return {
            "output": s.channel,
            "t": s.t[keep],
            "value": self.values(s)[keep],
            "sd": s.sd[keep],
            "unit": s.unit,
        }

    def quarantined_windows(self, s: Any) -> list[list[float]]:
        """The code steps' quarantine of ``s`` and the roles' mask over it, as windows."""
        return [list(w) for w in s.quarantined] + [list(w) for w in self.masks.get(s.name, [])]

    def data(self, names: list[str] | None) -> list[dict[str, Any]]:
        """Observed series (calibration window) of the named sensors, or of the objective.

        Raises:
            ActionError: If a named sensor is unknown, flagged or excluded, or none has data.
        """
        chosen = self.objective() if not names else [self.sensor(n) for n in names]
        for s in chosen:
            if s.status in ("flagged", "excluded"):
                raise ActionError(
                    f"{s.name} is {s.status}; a flagged or excluded sensor is not fitted"
                )
            if s.channel not in self.outputs:
                raise ActionError(f"{s.name} observes {s.channel}, which the model does not output")
        out = [self.observed(s, self.cal) for s in chosen if self.n_observed(s, self.cal) >= 2]
        if not out:
            raise ActionError("no sensor with observed samples in the calibration window")
        return out

    def check_parameters(self, names: list[str]) -> None:
        """Every name is a calibratable parameter.

        Raises:
            ActionError: Otherwise.
        """
        unknown = [n for n in names if n not in self.params]
        if unknown:
            raise ActionError(f"unknown parameter(s) {unknown}; see describe_model")

    def seed(self) -> int:
        """Rule 4: the arm's declared base (``agents.seeds.base``) plus the next call's index.

        P0's seeds table is per procedural step (``p0.yaml`` ``seeds``: morris, sobol, ...),
        not a base; the arm declares its own, bound by the configuration digest (the review
        of PR #41, J0).
        """
        return int(self.agents_cfg["seeds"]["base"]) + Recorder.next_index()

    def stored_result(self, table: dict[int, Any], index: Any, what: str) -> Any:
        """A stored result by call index.

        Raises:
            ActionError: If no successful call of that kind has that index.
        """
        if not isinstance(index, int) or index not in table:
            raise ActionError(f"no {what} result with call_index {index!r}; have {sorted(table)}")
        return table[index]

    @staticmethod
    def reserves() -> dict[str, dict[str, int]]:
        """The registry's reserves and what is left of them (the verifier's, Q9)."""
        return tools.reserves()

    def budget(self) -> dict[str, Any]:
        """What is left of the registry's envelope, and of the reserves on top of it."""
        rem = tools.remaining()
        held = self.reserves()
        return {
            "simulator_evals_left": int(rem.simulator_evals),
            "assay_units_left": int(rem.assay_units),
            "reserves": {
                role: {
                    "simulator_evals": int(r["simulator_evals"]),
                    "assay_units": int(r["assay_units"]),
                }
                for role, r in held.items()
            },
        }

    def unit_of_sensor(self, name: str) -> str:
        """The registry's unit of a sensor's observed quantity."""
        return str(self.series[name].unit)

    # -- the handlers --------------------------------------------------------------------
    def handlers(self) -> dict[str, Any]:
        """Tool name -> handler."""
        return {
            "inspect_record": self.t_inspect,
            "describe_model": self.t_describe,
            "feed_loads": self.t_feed_loads,
            "data_qc": self.t_qc,
            "mass_balance": self.t_balance,
            "simulate": self.t_simulate,
            "gsa_morris": self.t_morris,
            "gsa_sobol": self.t_sobol,
            "fisher_info": self.t_fisher,
            "profile_likelihood": self.t_profile,
            "fit_lsq": self.t_fit,
            "fit_de": self.t_fit,
            "fit_cmaes": self.t_fit,
            "bayes_mcmc": self.t_mcmc,
            "residual_diag": self.t_residual,
            "request_assay": self.t_assay,
            "voi_assay": self.t_voi,
            "set_sensor_status": self.t_status,
            "declared_background": self.t_background,
            "validate": self.t_validate,
        }

    def _out(self, index: int | None, result: Any) -> dict[str, Any]:
        """What the role reads of a call: its index, the compact result, what it may cite.

        ``citable`` lists the keys an evidence item may cite from this call and
        ``not_citable`` every other number, flag or array the result shows (B7).
        """
        shown = compact(result, self.preview)
        out: dict[str, Any] = {}
        if index is not None:
            self.rec.store(index, result, shown, "agent", self.names)
            out["call_index"] = index
        out["result"] = shown
        if index is not None:
            out["citable"] = self.rec.citable(index)
            out["not_citable"] = self.rec.not_citable[index]
        out["budget"] = self.budget()
        return out

    def _call(self, view: RoleView, name: str, inp: dict[str, Any], **args: Any) -> tuple[Any, int]:
        out, index = view.call(name, name, **args)
        self.args_by_index[index] = dict(inp)
        return out, index

    def t_inspect(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Part of the calibration window's record (no registry call)."""
        start = max(float(inp.get("start_d", self.cal[0])), self.cal[0])
        end = min(float(inp.get("end_d", self.cal[1])), self.cal[1])
        limit = max(min(int(inp.get("max_points", 60)), self.max_points), 1)
        what = inp["what"]
        if what == "sensor":
            s = self.sensor(inp.get("name"))
            keep = _mask(s, (start, end))
            raw = bool(inp.get("raw", False))
            t, v = s.t[keep], self.values(s, raw=raw)[keep]
            stride = max(1, math.ceil(t.size / limit))
            return {
                "sensor": s.name,
                "unit": s.unit,
                "raw": raw,
                "window": [start, end],
                "stride": stride,
                "t": [_round(x) for x in t[::stride]],
                "value": [_round(x) for x in v[::stride]],
            }
        if what == "feed_log":
            names = [inp["name"]] if inp.get("name") else sorted(self.feed_log)
            out = {}
            for n in names:
                if n not in self.feed_log:
                    raise ActionError(f"no feed {n!r}; feeds: {sorted(self.feed_log)}")
                x = np.asarray(self.feed_log[n], dtype=float)
                days = np.arange(x.size, dtype=float)
                keep = (days >= start) & (days < end)
                stride = max(1, math.ceil(int(keep.sum()) / limit))
                out[n] = {
                    "day": [int(d) for d in days[keep][::stride]],
                    "kg_wet_d": [_round(v) for v in x[keep][::stride]],
                }
            return {"window": [start, end], "feeds": out}
        rows = [
            a
            for a in self.feed_assays
            if start <= float(a.get("sample_day_d", 0)) < end
            and (not inp.get("name") or a.get("feed_id") == inp.get("name"))
        ]
        stride = max(1, math.ceil(len(rows) / limit))
        return {"window": [start, end], "n": len(rows), "stride": stride, "rows": rows[::stride]}

    def t_describe(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The model interface (a registry call)."""
        out, index = self._call(view, "describe_model", inp, model=MODEL)
        params = {
            n: {
                "default": _round(d),
                "lower": _round(lo),
                "upper": _round(hi),
                "unit": out.parameter_units.get(n, ""),
            }
            for n, d, lo, hi in zip(
                out.parameter_names, out.defaults, out.lower, out.upper, strict=True
            )
        }
        return self._out(index, {"parameters": params, "outputs": dict(out.output_units)})

    def t_feed_loads(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The declared loads (a registry call)."""
        out, index = self._call(view, "feed_loads", inp, model=MODEL)
        return self._out(index, _dump(out))

    def event_windows(self, quantile: float | None) -> list[dict[str, float]]:
        """Runs of days whose declared COD load exceeds its ``quantile``."""
        if quantile is None:
            return []
        if not 0.0 < float(quantile) < 1.0:
            raise ActionError("event_load_quantile must lie in (0, 1)")
        loads = self.base.loads
        t_all = np.asarray(loads.t, dtype=float)
        keep = t_all < self.cal[1]
        load = np.asarray(loads.cod_kg_d, dtype=float)[keep]
        t = t_all[keep]
        if not load.size:
            return []
        high = load > np.quantile(load, float(quantile))
        windows, i = [], 0
        while i < high.size:
            if high[i]:
                j = i
                while j + 1 < high.size and high[j + 1]:
                    j += 1
                end = min(float(t[j]) + 1.0, self.cal[1])
                if end > float(t[i]):
                    windows.append({"start": float(t[i]), "end": end})
                i = j + 1
            else:
                i += 1
        return windows

    def t_qc(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Quality checks on the calibration window (the hold-out is not the roles' to read)."""
        names = inp.get("sensors") or sorted(self.series)
        chosen = [self.sensor(n) for n in names]
        q = inp.get("event_load_quantile", self.cfg["p0"]["qc"].get("event_load_quantile"))
        windows = self.event_windows(q)
        raw = bool(inp.get("raw", False))
        payload = []
        for s in chosen:
            m = _mask(s, self.cal)
            v = self.values(s, raw=raw)[m]
            payload.append({"name": s.name, "t": s.t[m], "value": v, "unit": s.unit})
        out, index = self._call(view, "data_qc", inp, series=payload, event_windows=windows)
        return self._out(index, {**self.qc_result(index, out), "raw": raw})

    def qc_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``data_qc`` output as shown, each sensor's declared drift bound beside it.

        Citable under the shown field names (B7): ``drift_slope_per_d``,
        ``drift_signal_to_noise``, ``event_missing_ratio``, ``declared_bound`` and a
        flatline's ``start`` and ``end``.
        """
        result = _dump(out)
        for r, row in zip(out.results, result["results"], strict=True):
            unit = self.unit_of_sensor(r.name) if r.name in self.series else "-"
            if r.name in self.series:
                bound = self.series[r.name].drift_bound
                row["declared_bound"] = bound
                self.rec.produce(index, "declared_bound", bound, unit, r.name)
            self.rec.produce(index, "drift_slope_per_d", _f(r.drift_slope_per_d), "-", r.name)
            self.rec.produce(
                index, "drift_signal_to_noise", _f(r.drift_signal_to_noise), "-", r.name
            )
            self.rec.produce(index, "drift_flag", bool(r.drift_flag), "-", r.name)
            self.rec.produce(
                index, "informative_missingness", bool(r.informative_missingness), "-", r.name
            )
            self.rec.produce(index, "event_missing_ratio", _f(r.event_missing_ratio), "-", r.name)
            self.rec.produce(index, "missing_fraction", _f(r.missing_fraction), "-", r.name)
            for seg in r.flatlines:
                self.rec.produce(index, "start", float(seg.start), "d", r.name)
                self.rec.produce(index, "end", float(seg.end), "d", r.name)
        return result

    def t_balance(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """COD, N and charge closure over the calibration window."""
        end_d = self.cal[1]
        default = min(float(self.cfg["p0"]["mass_balance"]["window_d"]), end_d - self.cal[0])
        width = float(inp.get("window_d", default))
        if not 1.0 <= width <= end_d:
            raise ActionError(f"window_d must lie in [1, {end_d:g}] d (the calibration window)")
        windows, start = [], self.cal[0]
        while start + width <= end_d + 1e-9:
            windows.append({"start": start, "end": start + width})
            start += width
        loads = self.base.loads
        geometry = self.cfg["plant_geometry"][str(self.manifest["plant"])]
        temp = self.series.get("temperature")
        t_op = float(geometry["T_op_K"])
        if temp is not None and np.isfinite(self.values(temp)[_mask(temp, self.cal)]).any():
            t_op = float(np.nanmean(self.values(temp)[_mask(temp, self.cal)]))
        lt = np.asarray(loads.t, dtype=float)
        lk = lt < end_d

        def obs(name: str) -> dict[str, Any] | None:
            s = self.series.get(name)
            return None if s is None else self.observed(s, self.cal)

        out, index = self._call(
            view,
            "mass_balance",
            inp,
            windows=windows,
            t=lt[lk],
            q_in_m3_d=np.asarray(loads.q_m3_d)[lk],
            cod_in_kg_d=np.asarray(loads.cod_kg_d)[lk],
            tkn_in_kg_n_d=np.asarray(loads.tkn_kg_n_d)[lk],
            charge_in_keq_d=np.asarray(loads.charge_keq_d)[lk],
            gas_flow=obs("gas_flow"),
            ch4_fraction=obs("ch4_fraction"),
            cod_out=obs("cod_total"),
            tan_out=obs("tan"),
            ph=obs("ph"),
            alkalinity=obs("alkalinity"),
            vfa=obs("vfa_total"),
            V_liq_m3=float(geometry["V_liq_m3"]),
            T_op_K=t_op,
        )
        return self._out(index, self.balance_result(index, out))

    def balance_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``mass_balance`` output as shown, with its summary; citable as shown."""
        cod = [w.cod_closure for w in out.windows if w.cod_closure is not None]
        n_inadmissible = sum(1 for w in out.windows if w.cod_admissible is False)
        closure_mean = _f(np.mean(cod)) if cod else None
        self.rec.produce(index, "n_inadmissible", n_inadmissible, "-")
        self.rec.produce(index, "cod_closure_mean", closure_mean, "-")
        self.rec.produce(index, "charge_drift", _f(out.charge_drift), "-")
        for w in out.windows:
            self.rec.produce(index, "cod_closure", _f(w.cod_closure), "-")
            if w.cod_admissible is not None:
                self.rec.produce(index, "cod_admissible", bool(w.cod_admissible), "-")
        self.rec.produce(index, "admissible", bool(out.admissible), "-")
        result = _dump(out)
        result["summary"] = {
            "n_inadmissible": n_inadmissible,
            "cod_closure_mean": closure_mean,
            "charge_drift": _f(out.charge_drift),
        }
        return result

    def _multipliers(self, value: Any, what: str) -> dict[str, float]:
        mult = dict(value or {})
        self.check_parameters(list(mult))
        for n, v in mult.items():
            if not self.lower[n] <= float(v) <= self.upper[n]:
                raise ActionError(
                    f"{what}: {n}={v} lies outside its bounds [{self.lower[n]}, {self.upper[n]}]"
                )
        return {n: float(v) for n, v in mult.items()}

    def sim_summary(self, sim: Any, index: int) -> dict[str, Any]:
        """Per observed sensor on the calibration window: the standardised misfit."""
        t_model = np.asarray(sim.t, dtype=float)
        out: dict[str, Any] = {}
        for s in self.series.values():
            if s.channel not in sim.outputs:
                continue
            v = self.values(s)
            m = _mask(s, self.cal) & np.isfinite(v)
            if m.sum() < 1:
                continue
            pred = np.interp(s.t[m], t_model, np.asarray(sim.outputs[s.channel], dtype=float))
            z = (v[m] - pred) / s.sd[m]
            out[s.name] = {
                "n": int(m.sum()),
                "mean_predicted": _round(pred.mean()),
                "mean_observed": _round(v[m].mean()),
                "mean_z": _round(z.mean()),
                "rms_z": _round(math.sqrt(float(np.mean(z**2)))),
            }
            self.rec.produce(index, "mean_z", _f(z.mean()), "-", s.name)
            self.rec.produce(index, "rms_z", _f(math.sqrt(float(np.mean(z**2)))), "-", s.name)
            self.rec.produce(index, "mean_predicted", _f(pred.mean()), s.unit, s.name)
            self.rec.produce(index, "mean_observed", _f(v[m].mean()), s.unit, s.name)
        return out

    def t_simulate(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """One evaluation; stored under its call index."""
        args: dict[str, Any] = {
            "model": MODEL,
            "parameters": self._multipliers(inp.get("parameters"), "parameters"),
        }
        if inp.get("biomass_scale") is not None:
            if float(inp["biomass_scale"]) <= 0:
                raise ActionError("biomass_scale must be positive")
            args["biomass_scale"] = float(inp["biomass_scale"])
        out, index = self._call(view, "simulate", inp, **args)
        return self._out(index, self.sim_result(index, out, dict(args["parameters"])))

    def sim_result(self, index: int, out: Any, parameters: dict[str, float]) -> dict[str, Any]:
        """A ``simulate`` output as shown, stored as a prediction ``residual_diag`` may use."""
        self.sims[index] = out
        self.sim_params[index] = dict(parameters)
        return {
            "success": out.success,
            "message": out.message,
            "n_evaluations": out.n_evaluations,
            "by_sensor": self.sim_summary(out, index),
        }

    def _outputs(self, value: Any) -> list[str]:
        outs = list(value or [s.channel for s in self.objective()])
        bad = [o for o in outs if o not in self.outputs]
        if bad or not outs:
            raise ActionError(f"unknown output channel(s) {bad}; outputs: {self.outputs}")
        return outs

    def t_morris(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Morris screening on the calibration window."""
        self.check_parameters(inp["parameters"])
        args: dict[str, Any] = {
            "model": MODEL,
            "parameters": list(inp["parameters"]),
            "outputs": self._outputs(inp.get("outputs")),
            "window": {"start": self.cal[0], "end": self.cal[1]},
            "seed": self.seed(),
        }
        for key in ("summary", "n_trajectories"):
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, "gsa_morris", inp, **args)
        return self._out(index, self.morris_result(index, out))

    def morris_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``gsa_morris`` output as shown; ``mu_star`` and ``sigma`` citable."""
        result = {
            "by_output": {
                r.output: {
                    "ranking": list(r.ranking),
                    "mu_star": dict(zip(out.parameters, r.mu_star, strict=True)),
                    "sigma": dict(zip(out.parameters, r.sigma, strict=True)),
                }
                for r in out.results
            },
            "n_evaluations": out.n_evaluations,
        }
        for r in out.results:
            for v in r.mu_star:
                self.rec.produce(index, "mu_star", _f(v), "-", None)
            for v in r.sigma:
                self.rec.produce(index, "sigma", _f(v), "-", None)
        return result

    def t_sobol(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Sobol indices on the calibration window."""
        self.check_parameters(inp["parameters"])
        args: dict[str, Any] = {
            "model": MODEL,
            "parameters": list(inp["parameters"]),
            "outputs": self._outputs(inp.get("outputs")),
            "window": {"start": self.cal[0], "end": self.cal[1]},
            "seed": self.seed(),
        }
        for key in ("summary", "n_samples", "second_order"):
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, "gsa_sobol", inp, **args)
        return self._out(index, self.sobol_result(index, out))

    def sobol_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``gsa_sobol`` output as shown; ``S1``, ``ST`` and ``ST_conf`` citable."""
        names = list(out.parameters)
        by_output: dict[str, Any] = {}
        for r in out.results:
            entry: dict[str, Any] = {
                "ranking": list(r.ranking),
                "S1": dict(zip(names, r.S1, strict=True)),
                "ST": dict(zip(names, r.ST, strict=True)),
                "ST_conf": dict(zip(names, r.ST_conf, strict=True)),
            }
            by_output[r.output] = entry
            for key, values in (("S1", r.S1), ("ST", r.ST), ("ST_conf", r.ST_conf)):
                for v in values:
                    self.rec.produce(index, key, _f(v), "-", None)
        return {"by_output": by_output, "n_evaluations": out.n_evaluations}

    def fisher_interval(self, name: str, estimate: float, sd: Any) -> list[float] | None:
        """``estimate +/- z sd`` clipped to the bounds; None for a non-finite sd."""
        sd_f = _f(sd)
        if sd_f is None or name not in self.lower:
            return None
        z = float(self.cfg["p0"]["uncertainty"]["z"])
        return [
            max(self.lower[name], estimate - z * sd_f),
            min(self.upper[name], estimate + z * sd_f),
        ]

    def t_fisher(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Fisher information on the calibration data."""
        self.check_parameters(inp["parameters"])
        at = self._multipliers(inp.get("at"), "at")
        out, index = self._call(
            view,
            "fisher_info",
            inp,
            model=MODEL,
            data=self.data(inp.get("sensors")),
            parameters=list(inp["parameters"]),
            at=at,
        )
        return self._out(index, self.fisher_result(index, out, at))

    def fisher_result(self, index: int, out: Any, at: dict[str, float]) -> dict[str, Any]:
        """A ``fisher_info`` output as shown (the matrix left out), its sd citable."""
        self.fishers[index] = out
        rel: dict[str, float | None] = {}
        for n, sd in zip(out.parameters, out.crlb_sd, strict=True):
            width = self.upper[n] - self.lower[n]
            rel[n] = _f(float(sd) / width) if width > 0 else None
            self.rec.produce(index, "crlb_sd", _f(sd), self.units.get(n, "-"), None)
            self.rec.produce(index, "crlb_sd_over_bound_width", rel[n], "-", None)
        result = _dump(out)
        result.pop("fim", None)
        result["crlb_sd"] = dict(zip(out.parameters, out.crlb_sd, strict=True))
        result["crlb_sd_over_bound_width"] = rel
        result["interval_90_at_point"] = {
            n: self.fisher_interval(n, at.get(n, 1.0), sd)
            for n, sd in zip(out.parameters, out.crlb_sd, strict=True)
        }
        self.rec.produce(index, "condition_number", _f(out.condition_number), "-", None)
        self.rec.produce(index, "rank", int(out.rank), "-", None)
        self.rec.produce(index, "ill_conditioned", bool(out.ill_conditioned), "-", None)
        return result

    def t_profile(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """A profile likelihood."""
        self.check_parameters(inp["parameters"])
        args: dict[str, Any] = {
            "model": MODEL,
            "data": self.data(inp.get("sensors")),
            "parameters": list(inp["parameters"]),
            "profile": inp["profile"],
            "center": self._multipliers(inp.get("center"), "center"),
            "seed": self.seed(),
        }
        for key in ("n_grid", "n_starts"):
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, "profile_likelihood", inp, **args)
        return self._out(index, self.profile_result(index, out))

    def profile_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``profile_likelihood`` output as shown, its interval's ends shown as citable."""
        self.profiles[index] = out
        lo, hi = out.interval
        unit = self.units.get(out.parameter, "-")
        self.rec.produce(index, "profile_lower", _f(lo), unit)
        self.rec.produce(index, "profile_upper", _f(hi), unit)
        self.rec.produce(index, "identifiable", bool(out.identifiable), "-")
        self.rec.produce(index, "flat", bool(out.flat), "-")
        result = _dump(out)
        # the shown names of the cited ends: the dump's `interval` is a pair (B7)
        result["profile_lower"], result["profile_upper"] = _f(lo), _f(hi)
        return result

    def _fit_args(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        self.check_parameters(inp["parameters"])
        args: dict[str, Any] = {
            "model": MODEL,
            "data": self.data(inp.get("sensors")),
            "parameters": list(inp["parameters"]),
            "start": self._multipliers(inp.get("start"), "start"),
            "seed": self.seed(),
        }
        if inp.get("bounds"):
            if not str(inp.get("bounds_justification") or "").strip():
                raise ActionError("a bounds change needs a bounds_justification")
            bounds = {}
            for n, pair in dict(inp["bounds"]).items():
                self.check_parameters([n])
                lo, hi = (float(pair[0]), float(pair[1])) if len(pair) == 2 else (0.0, 0.0)
                # narrowed only, inside the declared box and inside any earlier narrowing
                # of this run (Q10: never widened)
                p_lo, p_hi = self.bounds_narrowed.get(n, (self.lower[n], self.upper[n]))
                if not p_lo <= lo < hi <= p_hi:
                    raise ActionError(
                        f"bounds of {n} must be [lower, upper] inside [{p_lo}, {p_hi}]"
                    )
                bounds[n] = (lo, hi)
            args["bounds"] = bounds
        return args

    def commit_bounds(self, view: RoleView, inp: dict[str, Any], bounds: dict[str, Any]) -> None:
        """Record a fit's narrowing once the fit has run (K4: a refused fit narrows nothing).

        The justification is free text: the role's own message in ``messages.jsonl``,
        redacted in the projection, never in ``state.json`` (§3.1; J6).
        """
        if not bounds:
            return
        self.bounds_narrowed.update(bounds)
        self.base.log.send(
            "proposal",
            view.role,
            COORDINATOR,
            "bounds_justification",
            {
                "bounds": {n: [lo, hi] for n, (lo, hi) in bounds.items()},
                "justification": str(inp.get("bounds_justification")),
            },
        )

    def fit_result(self, index: int, out: Any, bounds: dict[str, Any]) -> dict[str, Any]:
        """A fitter's output as shown, by parameter, stored for ``bayes_mcmc``'s ``from_fit``.

        Citable as shown (B7): ``theta``, ``chi2``, and each Fisher interval's ends as
        ``interval_lower`` and ``interval_upper``, shown beside the interval pair.
        """
        self.fits[index] = out
        self.fit_bounds[index] = dict(bounds)
        names = list(out.parameters)
        sd = list(out.sd) if out.sd is not None else [None] * len(names)
        intervals = {
            n: self.fisher_interval(n, float(t), d)
            for n, t, d in zip(names, out.theta, sd, strict=True)
        }
        for n, t in zip(names, out.theta, strict=True):
            unit = self.units.get(n, "-")
            self.rec.produce(index, "theta", _f(t), unit, None)
            if intervals[n] is not None:
                self.rec.produce(index, "interval_lower", intervals[n][0], unit, None)
                self.rec.produce(index, "interval_upper", intervals[n][1], unit, None)
        self.rec.produce(index, "chi2", _f(out.chi2), "-", None)
        self.rec.produce(index, "converged", bool(out.converged), "-", None)
        return {
            "fisher_interval_90": intervals,
            "interval_lower": {n: iv[0] for n, iv in intervals.items() if iv is not None},
            "interval_upper": {n: iv[1] for n, iv in intervals.items() if iv is not None},
            "method": out.method,
            "theta": dict(zip(names, out.theta, strict=True)),
            "sd": dict(zip(names, sd, strict=True)),
            "at_bound": list(out.at_bound),
            "chi2": out.chi2,
            "n_data": out.n_data,
            "converged": out.converged,
            "message": out.message,
            "n_evaluations": out.n_evaluations,
        }

    def t_fit(self, view: RoleView, inp: dict[str, Any], name: str = "fit_lsq") -> dict[str, Any]:
        """Run the named fitter on the calibration data."""
        args = self._fit_args(view, inp)
        sizes = {
            "fit_lsq": ("n_starts", "max_nfev_per_start"),
            "fit_de": ("popsize", "max_generations"),
            "fit_cmaes": ("max_evaluations",),
        }[name]
        for key in sizes:
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, name, inp, **args)
        result = self.fit_result(index, out, dict(args.get("bounds") or {}))
        self.commit_bounds(view, inp, dict(args.get("bounds") or {}))
        return self._out(index, result)

    def t_mcmc(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The sampler; stored under its call index."""
        inp = dict(inp)
        if inp.get("from_fit") is not None:
            fit = self.stored_result(self.fits, inp.pop("from_fit"), "fit")
            start = {n: float(v) for n, v in zip(fit.parameters, fit.theta, strict=True)}
            start.update(inp.get("start") or {})
            inp["start"] = {n: v for n, v in start.items() if n in inp["parameters"]}
        args = self._fit_args(view, inp)
        for key in ("likelihood", "n_walkers", "n_steps"):
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, "bayes_mcmc", inp, **args)
        result = self.mcmc_result(index, out)
        self.commit_bounds(view, inp, dict(args.get("bounds") or {}))
        return self._out(index, result)

    def mcmc_result(self, index: int, out: Any) -> dict[str, Any]:
        """A ``bayes_mcmc`` output as shown, stored for ``voi_assay``; citable as shown."""
        self.posteriors[index] = out
        names = list(out.parameters)
        q = {k: list(v) for k, v in dict(out.quantiles).items()}
        for i, n in enumerate(names):
            unit = self.units.get(n, "-")
            self.rec.produce(index, "mean", _f(list(out.mean)[i]), unit, None)
            for key, values in q.items():
                self.rec.produce(index, key, _f(values[i]), unit, None)
            self.rec.produce(index, "rhat", _f(list(out.rhat)[i]), "-", None)
        self.rec.produce(index, "converged", bool(out.converged), "-", None)
        return {
            "converged": out.converged,
            "mean": dict(zip(names, out.mean, strict=True)),
            "sd": dict(zip(names, out.sd, strict=True)),
            "quantiles": {k: dict(zip(names, v, strict=True)) for k, v in q.items()},
            "rhat": dict(zip(names, out.rhat, strict=True)),
            "ess": dict(zip(names, out.ess, strict=True)),
            "acceptance_fraction": out.acceptance_fraction,
            "n_walkers": out.n_walkers,
            "n_steps": out.n_steps,
            "n_evaluations": out.n_evaluations,
            "warning": out.warning,
        }

    def covariates(self) -> list[dict[str, Any]]:
        """Load, time, feed batch, feed fractions and temperature, as residual covariates."""
        loads = self.base.loads
        t_all = np.asarray(loads.t, dtype=float)
        keep = t_all < self.cal[1]
        t = t_all[keep]
        feeds = sorted(self.feed_log)
        cov: list[dict[str, Any]] = [
            {"name": "load", "t": t, "value": np.asarray(loads.cod_kg_d, dtype=float)[keep]},
            {"name": "time", "t": t, "value": t},
        ]
        if feeds:
            masses = np.stack([np.asarray(self.feed_log[f], dtype=float) for f in feeds], axis=1)
            n = min(masses.shape[0], t_all.size)
            masses, tt = masses[:n][keep[:n]], t_all[:n][keep[:n]]
            total = masses.sum(axis=1)
            dominant = np.argmax(masses, axis=1).astype(float)
            cov.append({"name": "feed_batch", "t": tt, "value": dominant, "categorical": True})
            for i, f in enumerate(feeds):
                frac = np.where(total > 0, masses[:, i] / np.where(total > 0, total, 1.0), 0.0)
                cov.append({"name": f"feed_{f}", "t": tt, "value": frac})
        temp = self.series.get("temperature")
        if temp is not None and (np.isfinite(temp.value) & _mask(temp, self.cal)).sum() >= 4:
            m = np.isfinite(temp.value) & _mask(temp, self.cal)
            cov.append({"name": "temperature", "t": temp.t[m], "value": temp.value[m]})
        return cov

    def standardised(self, t: np.ndarray, z: np.ndarray) -> dict[str, Any]:
        """Bias, RMS, the best step in time and the early/late bias of standardised residuals."""
        n = int(z.size)
        spread = float(z.std(ddof=1)) if n > 1 else 0.0
        se = spread / math.sqrt(n) if spread > 0 else 1.0 / math.sqrt(max(n, 1))
        best_z, best_day = 0.0, None
        for cut in range(4, n - 4):
            a, b = z[:cut], z[cut:]
            pooled = math.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)
            if pooled > 0:
                dz = abs(float(a.mean() - b.mean())) / pooled
                if dz > best_z:
                    best_z, best_day = dz, float(t[cut])
        split = self.cal[0] + float(self.cfg["p0"]["attribution"]["transient_d"])

        def bias(x: np.ndarray) -> float | None:
            if x.size < 3:
                return None
            s_e = float(x.std(ddof=1)) / math.sqrt(x.size)
            return _f(float(x.mean()) / s_e) if s_e > 0 else None

        return {
            "n": n,
            "bias_z": _f(float(z.mean()) / se),
            "rmse_z": _f(math.sqrt(float(np.mean(z**2)))),
            "step_z": _f(best_z) if best_day is not None else None,
            "step_day": best_day,
            "early_bias_z": bias(z[t <= split]),
            "late_bias_z": bias(z[t > split]),
        }

    def t_residual(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Residual structure of one sensor against a stored prediction."""
        s = self.sensor(inp["sensor"])
        sim = self.stored_result(self.sims, inp["prediction"], "simulate")
        if s.channel not in sim.outputs:
            raise ActionError(f"{s.name} observes {s.channel}, which the model does not output")
        # through the roles' quarantine mask, or the observed record with `raw` (B9)
        raw = bool(inp.get("raw", False))
        v = self.values(s, raw=raw)
        m = _mask(s, self.cal) & np.isfinite(v)
        if m.sum() < QUARANTINE_FLOOR:
            raise ActionError(
                f"{s.name} has fewer than {QUARANTINE_FLOOR} samples in the calibration window"
            )
        t = s.t[m]
        pred = np.interp(
            t, np.asarray(sim.t, dtype=float), np.asarray(sim.outputs[s.channel], dtype=float)
        )
        r = v[m] - pred
        stats = self.standardised(t, r / s.sd[m])
        args: dict[str, Any] = {"t": t, "residual": r, "covariates": self.covariates()}
        if "n_bins" in inp:
            args["n_bins"] = inp["n_bins"]
        out, index = self._call(view, "residual_diag", inp, **args)
        stats = {**stats, "prediction_call_index": int(inp["prediction"])}
        return self._out(index, {**self.residual_result(index, out, s.name, stats), "raw": raw})

    def residual_result(
        self, index: int, out: Any, sensor: str | None, stats: dict[str, Any] | None
    ) -> dict[str, Any]:
        """A ``residual_diag`` output as shown, the standardised statistics beside it.

        Citable as shown (B7): the dimensionless statistics of the tool's output
        (``lag1_autocorrelation``, ``durbin_watson``, ``runs_p_value``, ``trend_p_value``,
        ``serially_structured``, and each covariate's ``eta_squared``, ``p_value`` and
        ``structured``), and the standardised ``bias_z``, ``rmse_z``, ``step_z``,
        ``early_bias_z``, ``late_bias_z`` and ``step_day``. The residual's own ``mean``,
        ``sd`` and ``trend_slope_per_d`` carry the sensor's unit, which the tool does not
        return: shown, not citable.
        """
        result = _dump(out)
        for key in ("lag1_autocorrelation", "durbin_watson", "runs_p_value", "trend_p_value"):
            self.rec.produce(index, key, _f(result.get(key)), "-", sensor)
        if result.get("serially_structured") is not None:
            self.rec.produce(
                index, "serially_structured", bool(result["serially_structured"]), "-", sensor
            )
        for c in result.get("covariates") or ():
            self.rec.produce(index, "eta_squared", _f(c.get("eta_squared")), "-", sensor)
            self.rec.produce(index, "p_value", _f(c.get("p_value")), "-", sensor)
            if c.get("structured") is not None:
                self.rec.produce(index, "structured", bool(c["structured"]), "-", sensor)
        if stats is not None:
            for key in ("bias_z", "rmse_z", "step_z", "early_bias_z", "late_bias_z"):
                self.rec.produce(index, key, stats.get(key), "-", sensor)
            self.rec.produce(index, "step_day", stats.get("step_day"), "d", sensor)
            result["standardised"] = dict(stats)
        return result

    def t_assay(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """A requested assay (never on a hold-out day)."""
        day = float(inp["day"])
        if not self.cal[0] <= day < self.cal[1]:
            raise ActionError(f"an assay day must lie in the calibration window {list(self.cal)}")
        sim = None
        if inp.get("prediction") is not None:
            sim = self.stored_result(self.sims, inp["prediction"], "simulate")
        out, index = self._call(view, "request_assay", inp, assay=inp["assay"], day=day)
        result = _dump(out)
        for res, row in zip(out.results, result["results"], strict=True):
            pred = z = None
            if sim is not None and res.channel in sim.outputs:
                pred = float(
                    np.interp(
                        day,
                        np.asarray(sim.t, dtype=float),
                        np.asarray(sim.outputs[res.channel], dtype=float),
                    )
                )
                z = (float(res.value) - pred) / float(res.sd) if float(res.sd) > 0 else None
            row["predicted"] = _f(pred)
            row["disagreement_z"] = _f(z)
            self.rec.produce(index, "value", float(res.value), str(res.unit), None)
            self.rec.produce(index, "disagreement_z", _f(z), "-", None)
            self.assay_checks.append(
                {
                    "assay": out.assay,
                    "channel": res.channel,
                    "sample_day": day,
                    "report_day": float(out.report_day),
                    "value": float(res.value),
                    "unit": res.unit,
                    "sd": float(res.sd),
                    "predicted": _f(pred),
                    "z": _f(z),
                }
            )
        return self._out(index, result)

    def t_voi(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """Expected information gain of the assays, from a stored posterior."""
        post = self.stored_result(self.posteriors, inp["posterior"], "bayes_mcmc")
        day = float(inp["day"])
        if not self.cal[0] <= day < self.cal[1]:
            raise ActionError(f"an assay day must lie in the calibration window {list(self.cal)}")
        args: dict[str, Any] = {
            "model": MODEL,
            "samples": np.asarray(post.samples, dtype=float),
            "parameters": list(post.parameters),
            "day": day,
            "seed": self.seed(),
        }
        for key in ("assays", "n_outer", "n_inner"):
            if key in inp:
                args[key] = inp[key]
        out, index = self._call(view, "voi_assay", inp, **args)
        for r in out.results:
            self.rec.produce(index, "eig_per_unit", _f(r.eig_per_unit), "-", None)
            self.rec.produce(index, "eig_nats", _f(r.eig_nats), "-", None)
        return self._out(index, _dump(out))

    def t_status(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The data-quality role's judgement of one sensor: no QC bypass (§5)."""
        s = self.sensor(inp["sensor"])
        status = inp["status"]
        in_obj = bool(inp["in_objective"])
        if status in ("flagged", "excluded") and in_obj:
            raise ActionError(f"a {status} sensor never enters the objective")
        if s.flags and (status == "ok" or in_obj):
            raise ActionError(
                f"{s.name} failed a quality check ({sorted(s.flags)}): it is never set ok and "
                "never enters the objective"
            )
        if in_obj and s.channel not in self.outputs:
            raise ActionError(f"{s.name} observes nothing the model outputs")
        windows = [(float(a), float(b)) for a, b in inp.get("quarantine") or []]
        for start, end in windows:
            if end < start:
                raise ActionError(f"quarantine window [{start}, {end}] is reversed")
            if end > self.cal[1]:
                raise ActionError(
                    f"quarantine window [{start}, {end}] reaches into the hold-out "
                    f"window (after {self.cal[1]:g} d), which is not yours to edit"
                )
        # B9: a quarantine is a mask the fits, the objective and the diagnostics read
        # through, never a write to the series; `reset` lifts this sensor's mask first
        reset = bool(inp.get("reset", False))
        kept = [] if reset else list(self.masks.get(s.name, []))
        mask = kept + windows
        left = self.n_observed(s, self.cal, mask)
        if windows and left < min(QUARANTINE_FLOOR, self.n_observed(s, self.cal, kept)):
            raise ActionError(
                f"the quarantine would leave {s.name} {left} sample(s) in the calibration "
                f"window, fewer than {QUARANTINE_FLOOR} (residual_diag's minimum); to drop "
                "a whole sensor, set its status to excluded"
            )
        # the objective floor: validate needs an objective sensor with a hold-out sample
        if self.holdout_objective() and not self.holdout_objective(s.name, in_obj):
            raise ActionError(
                f"setting {s.name} out of the objective would leave no objective sensor with "
                "a hold-out sample, and validate could not run; keep one in"
            )
        lifted = list(self.masks.pop(s.name, [])) if reset else []
        if mask:
            self.masks[s.name] = mask
        if reset:
            self.reversals.append(
                {"sensor": s.name, "lifted": [list(w) for w in lifted], "role": view.role}
            )
            self.base.log.send(
                "proposal",
                view.role,
                COORDINATOR,
                "set_sensor_status.reversal",
                {"sensor": s.name, "lifted": [list(w) for w in lifted]},
            )
        s.status, s.in_objective = status, in_obj
        # the reason is free text: it goes to messages.jsonl as the role's own message and
        # is redacted in the projection; it never reaches state.json, whose note carries
        # its length (§3.3; the review of PR #41, J6)
        reason = str(inp.get("reason", ""))
        self.sensor_reason_lengths[s.name] = len(reason)
        self.base.log.send(
            "proposal",
            view.role,
            COORDINATOR,
            "set_sensor_status.reason",
            {"sensor": s.name, "status": status, "in_objective": in_obj, "reason": reason},
        )
        out: dict[str, Any] = {
            "sensor": s.name,
            "status": s.status,
            "in_objective": s.in_objective,
            "quarantined_windows": self.quarantined_windows(s),
            "calibration_samples_left": self.n_observed(s, self.cal),
            "objective_now": [x.name for x in self.objective()],
        }
        if reset:
            out["lifted"] = [list(w) for w in lifted]
        return out

    def holdout_objective(
        self, name: str | None = None, in_objective: bool | None = None
    ) -> list[str]:
        """The objective sensors ``validate`` can test: a model output with a hold-out sample.

        With ``name``, as if that sensor's ``in_objective`` were ``in_objective``.
        """
        out = []
        for s in self.series.values():
            inside = in_objective if s.name == name else s.in_objective
            if not inside or s.channel not in self.outputs:
                continue
            if int(np.sum(np.isfinite(s.raw) & (s.t >= self.holdout[0]))) >= 1:
                out.append(s.name)
        return out

    def t_background(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The declared background band (a registry call)."""
        out, index = self._call(
            view,
            "declared_background",
            inp,
            plant=str(self.manifest["plant"]),
            tier=str(self.manifest["tier"]),
        )
        return self._out(index, _dump(out))

    def t_validate(self, view: RoleView, inp: dict[str, Any]) -> dict[str, Any]:
        """The hold-out test of a stored prediction (the verifier's tool only, §3.1)."""
        sim = self.stored_result(self.sims, inp["prediction"], "simulate")
        observed = [
            {"output": s.channel, "t": s.t, "value": s.raw, "sd": s.sd, "unit": s.unit}
            for s in self.objective()
            if s.channel in sim.outputs
            and int(np.sum(np.isfinite(s.raw) & (s.t >= self.holdout[0]))) >= 1
        ]
        if not observed:
            raise ActionError("no objective sensor has a hold-out sample")
        t_model = np.asarray(sim.t, dtype=float)
        predicted = {
            o["output"]: np.asarray(sim.outputs[o["output"]], dtype=float) for o in observed
        }
        out, index = self._call(
            view,
            "validate",
            inp,
            observed=observed,
            t=t_model,
            predicted=predicted,
            holdout={"start": self.holdout[0], "end": self.holdout[1]},
        )
        names = {s.channel: s.name for s in self.objective()}
        band = (self.base.band or {}).get("channels", {})
        failed = 0
        metrics: dict[str, Any] = {}
        for m in out.results:
            name = names.get(m.output)
            metrics[m.output] = {
                "n": float(m.n),
                "mae": _f(m.mae),
                "rmse": _f(m.rmse),
                "nrmse": _f(m.nrmse),
                "bias": _f(m.bias),
                "coverage_50": _f(m.coverage.get("50")),
                "coverage_90": _f(m.coverage.get("90")),
                "interval_score_90": _f(m.interval_score.get("90")),
                "crps": _f(m.crps),
            }
            self.rec.produce(
                index, "rmse", _f(m.rmse), self.unit_of_sensor(name) if name else "-", name
            )
            self.rec.produce(
                index, "bias", _f(m.bias), self.unit_of_sensor(name) if name else "-", name
            )
            limit = (band.get(name) or {}).get("after_fit", {}).get("rms_z", {}).get("max")
            rms_z = None
            if name is not None and _f(m.rmse) is not None:
                s = self.series[name]
                sd = float(np.nanmedian(s.sd)) if np.isfinite(s.sd).any() else None
                rms_z = _f(float(m.rmse) / sd) if sd else None
            if limit is not None and rms_z is not None and rms_z > float(limit):
                failed += 1
        holdout_failed = failed >= int(self.cfg["holdout"]["min_channels_failed"])
        self.rec.produce(index, "holdout_failed", bool(holdout_failed), "-", None)
        self.rec.produce(index, "n_channels_failed", failed, "-", None)
        self.validation = {
            "holdout": [self.holdout[0], self.holdout[1]],
            "ensemble": bool(out.ensemble),
            "ensemble_size": 0,
            "metrics": metrics,
            "constraint_violations": int(sum(int(m.constraint_violations) for m in out.results)),
            "calls": [index],
        }
        result = _dump(out)
        result["holdout_failed"] = bool(holdout_failed)
        result["n_channels_failed"] = failed
        return self._out(index, result)

    def stored(self, inp: dict[str, Any], role: str) -> dict[str, Any]:
        """A full stored output by call index (a harness action, no registry call).

        A proposer never fetches a hidden tool's output (``validate``: the hold-out is the
        verifier's only, §4 step 8).

        Raises:
            ActionError: No such output, or one the role may not see.
        """
        index = inp.get("call_index")
        if not isinstance(index, int) or index not in self.rec.outputs:
            raise ActionError(
                f"no stored output with call_index {index!r}; have {sorted(self.rec.outputs)}"
            )
        action = self.rec.ok_index(index)
        if role != VERIFIER and action is not None and action["name"] in HIDDEN_FROM_PROPOSERS:
            raise ActionError(
                f"call_index {index} is a {action['name']} output: the hold-out is the "
                "verifier's only"
            )
        return {
            "call_index": index,
            "origin": self.rec.origins.get(index, "agent"),
            "result": compact(self.rec.outputs[index], self.max_points),
            "citable": self.rec.citable(index),
            "not_citable": self.rec.not_citable.get(index, []),
        }

    def import_code_outputs(self, outputs: dict[int, Any]) -> None:
        """Copy the code steps' outputs in under their own call indices, origin ``code`` (B8).

        Each output is rendered as a role's call of the same tool is, so a role fetches it
        with ``stored`` and cites it under the same shown keys. A ``simulate`` output
        becomes a prediction ``residual_diag`` may name; a fit, one ``bayes_mcmc`` may
        start from. A code ``residual_diag`` carries the procedural arm's standardised
        statistics of its sensor (the ones its signatures read). A tool with no renderer
        here is stored as dumped, its shown values listed as not citable.
        """
        residual_sensor = {
            int(v["call_index"]): name
            for name, v in (self.base.residuals or {}).items()
            if v.get("call_index") is not None
        }
        for index in sorted(outputs):
            action = self.rec.ok_index(index)
            if action is None:
                continue  # a call that did not return stores nothing
            name, out = action["name"], outputs[index]
            if name == "simulate":
                result = self.sim_result(index, out, self.sim_params.get(index, {}))
            elif name == "data_qc":
                result = self.qc_result(index, out)
            elif name == "mass_balance":
                result = self.balance_result(index, out)
            elif name == "gsa_morris":
                result = self.morris_result(index, out)
            elif name == "gsa_sobol":
                result = self.sobol_result(index, out)
            elif name == "fisher_info":
                result = self.fisher_result(index, out, {})
            elif name == "profile_likelihood":
                result = self.profile_result(index, out)
            elif name in ("fit_lsq", "fit_de", "fit_cmaes"):
                result = self.fit_result(index, out, {})
            elif name == "bayes_mcmc":
                result = self.mcmc_result(index, out)
            elif name == "residual_diag":
                sensor = residual_sensor.get(index)
                summary = (self.base.residuals or {}).get(sensor) if sensor else None
                stats = (
                    {
                        k: summary.get(k)
                        for k in (
                            "n",
                            "bias_z",
                            "rmse_z",
                            "step_z",
                            "step_day",
                            "early_bias_z",
                            "late_bias_z",
                        )
                    }
                    if summary
                    else None
                )
                result = self.residual_result(index, out, sensor, stats)
            else:
                result = _dump(out)
            self.rec.store(index, result, compact(result, self.preview), "code", self.names)


# ------------------------------------------------------------------ findings

FINDING_ERRORS_SHOWN = 20
"""At most this many schema errors are named in one refusal; the rest are counted."""


def parse_finding(role: str, payload: Any) -> Any:
    """The schema stage of :func:`check_finding`: the role's typed message, or a refusal.

    Every validation error is named in the one refusal, each with its location and its
    message (at most :data:`FINDING_ERRORS_SHOWN`, the rest counted): a refusal that named
    only the first error cost the live pilot of 2026-11-13 a turn per field (the lead's
    "stop, and yes to the fix", 2026-11-17).

    Raises:
        ActionError: Naming every schema error, up to the bound.
    """
    model = messages.FINDINGS[role]
    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        errors = exc.errors()
        shown = [
            f"{'.'.join(str(p) for p in e.get('loc', ())) or '(root)'}: {e.get('msg')}"
            for e in errors[:FINDING_ERRORS_SHOWN]
        ]
        more = len(errors) - len(shown)
        tail = f"; and {more} more" if more > 0 else ""
        raise ActionError(f"finding: {len(errors)} error(s): " + "; ".join(shown) + tail) from exc


def check_finding(ws: Workspace, role: str, payload: Any, round_: int) -> Any:
    """A role's typed finding, checked by code; the model instance when it passes.

    Refused: a payload that is not the role's message; a claim not allowed in the round
    (``structural`` in round 1); an evidence item citing a call that did not return; a
    value no cited call produced under that name (numbers to the five digits shown,
    strings exactly); a unit that is not the registry's for that value; a quantity whose
    registry unit is not ``-`` cited without its unit (rule 6); a sensor claim on a sensor
    the tier does not carry; a bounds narrowing the run did not make; a verdict whose
    alternative the amended rule does not admit; a verdict's hold-out citing a call that
    is not a ``validate`` of this run.

    The schema stage (:func:`parse_finding`) names every validation error at once; the
    checks after it name the first refusal.

    Raises:
        ActionError: Naming the schema errors, or the first refusal after them.
    """
    finding = parse_finding(role, payload)
    if not messages.claim_allowed_in_round(finding, round_):
        raise ActionError(f"finding: claim {finding.claim!r} is a round-2 claim")
    checked: list[Any] = []
    for i, item in enumerate(finding.evidence):
        missing = [c for c in item.calls if ws.rec.ok_index(c) is None]
        if missing:
            raise ActionError(
                f"evidence[{i}]: call index(es) {missing} name no call of this run that returned"
            )
        produced_values: dict[str, Any] = {}
        if role != VERIFIER:
            # a proposer may cite a hidden tool's call (the verifier's validate) for its
            # typed hold-out flag only, which travels in the Verdict; never for the
            # hold-out's metrics (§4, step 8; M1)
            hidden = [
                c
                for c in item.calls
                if (ws.rec.ok_index(c) or {}).get("name") in HIDDEN_FROM_PROPOSERS
            ]
            if hidden and set(item.values) - {"holdout_failed"}:
                raise ActionError(
                    f"evidence[{i}]: call index(es) {hidden} are the verifier's hold-out test; "
                    "a proposer may cite only its `holdout_failed` flag"
                )
        for key, value in item.values.items():
            entries = [e for c in item.calls for e in ws.rec.produced.get(c, {}).get(key, [])]
            if not entries:
                raise ActionError(f"evidence[{i}]: " + unknown_key(ws.rec, item.calls, key))
            matched = [(v, unit) for v, unit, _ in entries if _same_value(v, value)]
            if not matched:
                shown = sorted(
                    {
                        _round(float(v)) if not isinstance(v, bool | str) else v
                        for v, _, _ in entries
                    },
                    key=str,
                )[:8]
                raise ActionError(
                    f"evidence[{i}]: `{key}` = {value!r} is not what the cited calls produced "
                    f"({shown})"
                )
            units = {unit for _, unit in matched}
            given = item.units.get(key)
            if given is None:
                if units - {"-"}:
                    raise ActionError(
                        f"evidence[{i}]: `{key}` is a quantity in {sorted(units)}; give its unit"
                    )
            elif not any(messages.same_unit(given, u) for u in units):
                raise ActionError(
                    f"evidence[{i}]: `{key}` has unit {given!r}; the registry gives {sorted(units)}"
                )
            # the record keeps the value the call produced, not the model's rendering of
            # it (J5): the two agree to the five digits shown
            produced_values[key] = matched[0][0]
        checked.append(item.model_copy(update={"values": produced_values}))
    finding = finding.model_copy(update={"evidence": checked})
    if role == "data_quality":
        for name in (*finding.statuses, *finding.quarantines):
            if name not in ws.series:
                raise ActionError(f"finding: no sensor {name!r} at this tier")
        if finding.channel is not None and finding.channel not in ws.series:
            raise ActionError(f"finding: no sensor {finding.channel!r} at this tier")
    if role == "calibration":
        for name in (*finding.parameters, *finding.bounds_narrowed):
            if name not in ws.params:
                raise ActionError(f"finding: unknown parameter {name!r}")
        for name, (lo, hi) in finding.bounds_narrowed.items():
            made = ws.bounds_narrowed.get(name)
            if made is None or abs(made[0] - lo) > 1e-9 or abs(made[1] - hi) > 1e-9:
                raise ActionError(
                    f"finding: bounds of {name} were not narrowed to [{lo}, {hi}] by a fit of "
                    "this run"
                )
    if role == "design" and finding.assay not in ws.cfg.get("assay_catalogue", {}):
        raise ActionError(f"finding: no requestable assay {finding.assay!r}")
    if role == VERIFIER:
        if finding.round != round_:
            raise ActionError(f"verdict: round {finding.round} is not this round ({round_})")
        if finding.holdout is not None:
            rec = ws.rec.ok_index(finding.holdout.call)
            if rec is None or rec["name"] != "validate":
                raise ActionError("verdict: holdout.call names no validate call of this run")
            produced = [
                v
                for v, _, _ in ws.rec.produced.get(finding.holdout.call, {}).get(
                    "holdout_failed", []
                )
            ]
            if produced and bool(produced[0]) != finding.holdout.failed:
                raise ActionError("verdict: holdout.failed is not what the validate call found")
        if finding.verdict == "fail":
            if not evidence.admissible_alternative(
                finding.alternative, ws.lab, ws.base.table, ws.base.signatures
            ):
                raise ActionError(
                    f"verdict: the alternative {finding.alternative!r} is not admitted by the "
                    "evidence"
                )
            # D-1: a fail against a non-structural label whose only evidence is a passed
            # hold-out. A fail that cites a validate call states its hold-out result in
            # `holdout` (checked above against what that call found), so the outcome is
            # never the verifier's to leave out (the review of PR #41, J2)
            cited = [c for item in finding.evidence for c in item.calls]
            validates = [c for c in cited if (ws.rec.ok_index(c) or {}).get("name") == "validate"]
            if validates and finding.holdout is None:
                raise ActionError(
                    "verdict: a fail citing a validate call states its result in `holdout`"
                )
            if validates and finding.holdout.call not in validates:
                raise ActionError("verdict: holdout.call is not one of the cited validate calls")
            non_structural = finding.alternative not in (ws.lab["structural"], ws.lab["none"])
            only_holdout = bool(validates) and len(validates) == len(cited)
            if non_structural and only_holdout and not finding.holdout.failed:
                raise ActionError(
                    "verdict: a passed hold-out is not evidence against a non-structural cause "
                    "(D-1)"
                )
    return finding


def unknown_key(rec: Recorder, calls: Any, key: str) -> str:
    """The refusal of a cited key no cited call produced, naming the keys they did (B7).

    Each cited call is named with its citable keys, at most :data:`CITED_KEYS_SHOWN` in
    all, the rest counted: "no cited call produced `drift_flag`; call 12 produced:
    bias_z, rmse_z, ...". A call that returned but produced nothing citable says so
    (D2): the refusal no longer reads as though the call had not run.
    """
    parts, left = [], CITED_KEYS_SHOWN
    for c in dict.fromkeys(calls):
        keys = rec.citable(c)
        if not keys:
            parts.append(f"call {c} ({(rec.ok_index(c) or {}).get('name')}) has no citable value")
            continue
        if left <= 0:
            parts.append(f"call {c} produced {len(keys)} more key(s)")
            continue
        shown = keys[:left]
        left -= len(shown)
        more = len(keys) - len(shown)
        tail = f", and {more} more" if more > 0 else ""
        parts.append(f"call {c} produced: {', '.join(shown)}{tail}")
    return f"no cited call produced `{key}`; " + "; ".join(parts)


def _same_value(produced: Any, value: Any) -> bool:
    if isinstance(produced, bool) or isinstance(value, bool):
        return produced is value
    if isinstance(produced, str) or isinstance(value, str):
        return produced == value
    if produced is None or value is None:
        return produced is value
    # equal to the five significant digits the model is shown (P1's rounding); a value off
    # in the fourth digit is not the call's (J5)
    return _round(float(produced)) == _round(float(value))


def evidence_items(finding: Any) -> list[dict[str, Any]]:
    """A finding's evidence as ``state.json`` items, statements templated by code."""
    return [
        {
            "rule": item.rule,
            "label": item.label,
            "statement": messages.statement_for(item),
            "values": {
                k: (v if isinstance(v, bool | str) or v is None else _f(v))
                for k, v in item.values.items()
            },
            "calls": list(item.calls),
        }
        for item in finding.evidence
    ]


# ------------------------------------------------------------------ the role agent


def _assistant_blocks(content: list[dict[str, Any]]) -> list[dict[str, Any]]:
    keep = {
        "text": ("type", "text"),
        "tool_use": ("type", "id", "name", "input"),
        "thinking": ("type", "thinking", "signature"),
        "redacted_thinking": ("type", "data"),
    }
    out = []
    for block in content:
        fields = keep.get(str(block.get("type")))
        if fields is None:
            continue
        out.append({k: block[k] for k in fields if k in block and block[k] is not None})
    return out


class RoleAgent:
    """One role's turns on P1's loop: ask, execute, answer, until its finding or its budget."""

    def __init__(
        self,
        role: str,
        ws: Workspace,
        respond: Any,
        *,
        round_: int,
        grant: dict[str, int],
        brief: dict[str, Any],
        turns: int,
    ) -> None:
        """Set up one routing of ``role``."""
        self.role = role
        self.ws = ws
        self.respond = respond
        self.round = round_
        self.grant = dict(grant)
        self.turns = int(turns)
        allowed = list(ws.agents_cfg["roles"][role]["tools"])
        self.view = RoleView(role, allowed, ws.rec)
        self.specs = role_tool_specs(role, allowed)
        self.system = str(ws.agents_cfg["prompts"][role])
        self.messages: list[dict[str, Any]] = [
            {"role": "user", "content": json.dumps(brief, sort_keys=True, default=str)}
        ]
        self.finding: Any = None
        self.assessment = ""
        self.stop_reason = ""
        self.state = {"turns": 0, "tool_uses": 0, "refused": 0}
        self.spent = {"evaluations": 0, "assays": 0}

    def guard_grant(self, name: str, inp: dict[str, Any]) -> None:
        """Refuse a call whose evaluation bound or assay cost exceeds the grant.

        Raises:
            ActionError: Naming the bound and the grant.
        """
        bound = estimate_evaluations(name, inp, self.ws.cfg.get("tool_size_ceilings", {}))
        left = int(self.grant.get("evaluations", 0)) - self.spent["evaluations"]
        if bound > left:
            raise ActionError(
                f"{name}: a bound of {bound} evaluations exceeds the grant's {left} left"
            )
        if name == "request_assay":
            price = int(
                self.ws.cfg.get("assay_catalogue", {})
                .get(str(inp.get("assay")), {})
                .get("unit_cost", 1)
            )
            if price > int(self.grant.get("assays", 0)) - self.spent["assays"]:
                raise ActionError(
                    f"request_assay: {price} unit(s) exceed the grant's assay units left"
                )

    def execute(self, block: dict[str, Any]) -> dict[str, Any]:
        """One tool use -> its tool_result block."""
        name = str(block.get("name"))
        inp = block.get("input") or {}
        self.state["tool_uses"] += 1
        spec = next((s for s in self.specs if s["name"] == name), None)
        try:
            if spec is None:
                if name in registry_tool_specs():
                    self.view.call(name, name)  # a registry tool off the list: the view refuses
                raise ActionError(f"no tool {name!r} for the {self.role} role")
            check(inp, spec["input_schema"], name)
            if name == "emit_finding":
                self.finding = check_finding(self.ws, self.role, inp["finding"], self.round)
                return self._result(block, {"accepted": True}, False)
            if name == "stored":
                return self._result(block, self.ws.stored(inp, self.role), False)
            self.guard_grant(name, inp)
            before = tools.remaining()
            handler = self.ws.handlers()[name]
            payload = (
                handler(self.view, inp, name)
                if name in ("fit_lsq", "fit_de", "fit_cmaes")
                else handler(self.view, inp)
            )
            after = tools.remaining()
            self.spent["evaluations"] += int(before.simulator_evals) - int(after.simulator_evals)
            self.spent["assays"] += int(before.assay_units) - int(after.assay_units)
            return self._result(block, payload, False)
        except ActionError as exc:
            return self.refuse(block, str(exc))
        except tools.BudgetExceededError as exc:
            index = self.ws.rec.actions[-1]["call_index"] if self.ws.rec.actions else None
            self.ws.rec.failure(
                self.role, name, name, "budget_exceeded", str(exc), "nothing ran", index
            )
            return self._result(
                block, {"error": f"budget refusal: {exc}", "budget": self.ws.budget()}, True
            )
        except tools.ToolError as exc:
            index = self.ws.rec.actions[-1]["call_index"] if self.ws.rec.actions else None
            self.ws.rec.failure(
                self.role, name, name, "error", str(exc), "reported to the role", index
            )
            return self._result(block, {"error": f"tool error: {exc}"}, True)

    def refuse(self, block: dict[str, Any], reason: str) -> dict[str, Any]:
        """Refuse one tool use: recorded under ``tool_failures``, returned as an error."""
        name = str(block.get("name"))
        self.state["refused"] += 1
        self.ws.rec.failure(
            self.role,
            name,
            f"p2.{self.role}.{name}",
            "error",
            reason,
            "refused by the harness",
            None,
        )
        return self._result(block, {"error": f"refused: {reason}"}, True)

    @staticmethod
    def _result(block: dict[str, Any], payload: dict[str, Any], error: bool) -> dict[str, Any]:
        out: dict[str, Any] = {
            "type": "tool_result",
            "tool_use_id": block.get("id"),
            "content": json.dumps(payload, sort_keys=True, default=str),
        }
        if error:
            out["is_error"] = True
        return out

    def run(self) -> Any:
        """The loop; the role's finding, or None when its turns ended without one."""
        while self.finding is None:
            if self.state["turns"] >= self.turns:
                self.stop_reason = f"{self.turns} turns used without a finding"
                break
            try:
                reply = self.respond(
                    {"system": self.system, "messages": self.messages, "tools": self.specs}
                )
            except tools.BudgetExceededError as exc:
                self.stop_reason = f"model budget: {exc}"
                raise procedural.ModelCapReached(str(exc)) from exc
            except tools.ToolError as exc:
                self.stop_reason = f"model error: {exc}"
                break
            self.state["turns"] += 1
            response = reply["response"]
            content = list(response.get("content") or [])
            self.messages.append({"role": "assistant", "content": _assistant_blocks(content)})
            texts = [str(b.get("text", "")) for b in content if b.get("type") == "text"]
            if texts:
                self.assessment = "\n".join(texts)[:4000]
            if response.get("stop_reason") == "refusal":
                self.stop_reason = "the model refused"
                break
            uses = [b for b in content if b.get("type") == "tool_use"]
            if not uses:
                self.messages.append(
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "HARNESS: continue by calling a tool; your turns end "
                                "with `emit_finding`.",
                            }
                        ],
                    }
                )
                continue
            results = []
            for b in uses:
                if self.finding is not None:
                    results.append(self.refuse(b, "the finding is emitted; nothing runs after it"))
                else:
                    results.append(self.execute(b))
            self.messages.append({"role": "user", "content": results})
        if self.finding is not None:
            self.stop_reason = "finding emitted"
        return self.finding


# ------------------------------------------------------------------ the offline responder


class OfflineModel:
    """The scripted responder of the offline arm: one tool use, then one typed finding.

    No model is reachable offline; this stands in its place so the arm runs end to end
    and its floor is a record. Each role calls one tool of its list and emits a ``none``
    or ``no_claim`` finding citing that call (or an empty one where no value is produced).
    """

    def __init__(self, role: str) -> None:
        """Set up for ``role``."""
        self.role = role
        self.turn = 0
        self.brief: dict[str, Any] = {}

    def __call__(self, request: dict[str, Any]) -> dict[str, Any]:
        """The next reply, read off the request's history."""
        self.turn += 1
        history = request["messages"]
        if self.turn == 1 and history:
            self.brief = json.loads(history[0]["content"])  # the role's brief (typed)
        last = history[-1]["content"] if history else ""
        result = None
        if isinstance(last, list):
            for block in last:
                if block.get("type") == "tool_result" and not block.get("is_error"):
                    result = json.loads(block["content"])
        if self.turn == 1:
            name, inp = self.first_call()
            block = {"type": "tool_use", "id": f"{self.role}-1", "name": name, "input": inp}
        else:
            block = {
                "type": "tool_use",
                "id": f"{self.role}-{self.turn}",
                "name": "emit_finding",
                "input": {"finding": self.finding(result)},
            }
        response = {"content": [block], "stop_reason": "tool_use", "usage": {}}
        return {"response": response, "status": {}}

    def first_call(self) -> tuple[str, dict[str, Any]]:
        """The one tool use of the role (design fetches the last projected output)."""
        shown = [e["call_index"] for e in self.brief.get("projected_log", []) if "output" in e]
        return {
            "data_quality": ("data_qc", {}),
            "influent": ("mass_balance", {}),
            "identifiability": ("describe_model", {}),
            "calibration": ("simulate", {}),
            "design": ("stored", {"call_index": shown[-1] if shown else 0}),
            VERIFIER: ("declared_background", {}),
        }[self.role]

    def finding(self, result: dict[str, Any] | None) -> dict[str, Any]:
        """The role's typed ``none`` / ``no_claim`` finding, citing the call when it returned."""
        cited: list[dict[str, Any]] = []
        if result is not None and "call_index" in result:
            cited = [
                {
                    "label": "none",
                    "rule": "sensor",
                    "calls": [int(result["call_index"])],
                    "values": {},
                    "units": {},
                }
            ]
        if self.role == "data_quality":
            return {"claim": "no_claim", "confidence": "low", "evidence": cited}
        if self.role == "influent":
            return {"claim": "no_claim", "confidence": "low", "evidence": cited}
        if self.role == "identifiability":
            return {"subset": [], "kinetic_update_allowed": False, "evidence": cited}
        if self.role == "calibration":
            return {"claim": "no_claim", "confidence": "low", "evidence": cited}
        if self.role == "design":
            # a plan naming the first requestable assay of the catalogue, on the first day
            # of the calibration window: the harness accepts it (J10); nothing is requested
            catalogue = sorted(self.brief.get("assay_catalogue") or {})
            window = self.brief.get("calibration_window") or [0.0, 0.0]
            return {
                "assay": catalogue[0] if catalogue else "none",
                "day": float(window[0]),
                "unit": "-",
                "separates": ["sensor", "none"],
                "predicted": {},
                "evidence": [],
            }
        return {"round": 1, "verdict": "abstain", "evidence": cited}


# ------------------------------------------------------------------ the coordinator


class Coordinator:
    """Code routes (§3.3, Q7); the only writer of routing entries. It never writes a finding."""

    def __init__(self, run: AgentRun) -> None:
        """Set up over the run."""
        self.run = run
        self.entries: list[dict[str, Any]] = []

    def route(self, round_: int, to: str, reason: str, grant: dict[str, int]) -> dict[str, Any]:
        """One routing entry, typed (``messages.RoutingEntry``), logged."""
        entry = messages.RoutingEntry(
            round=round_, to=to, reason=reason, grant=messages.Grant(**grant)
        )
        doc = entry.model_dump(mode="json")
        self.entries.append(doc)
        self.run.log.send("decision", COORDINATOR, to, f"route.{round_}", doc)
        return doc

    def specialists_for(self) -> list[str]:
        """The specialists of this stage: those whose null case failed, or all when it stands."""
        on = self.run.on
        table = self.run.base.table
        ordered = [r for r in ROUND_ONE_ORDER if on.get(r, True)]
        if not table or not table.get("null_rejected"):
            return ordered
        wanted: list[str] = []
        for cases, gate, roles in NULL_CASE_ROUTES:
            if any(table.get(c) for c in cases) and on.get(gate, True):
                wanted.extend(r for r in roles if on.get(r, True) and r not in wanted)
        return wanted or ordered

    def grants_for(self, roles: list[str]) -> dict[str, dict[str, int]]:
        """The grants of one stage, computed once at its start (J12).

        Each routed role of the stage gets the same share of the evaluations left when the
        stage starts, so a later role's share does not shrink with the earlier roles'
        spend; the assay units go to the design role.
        """
        rem = tools.remaining()
        held = tools.reserves().get(VERIFIER, {"simulator_evals": 0, "assay_units": 0})
        # the verifier's reserve is its own, on top of the envelope (Q9, the lead's ruling
        # B): its grant is what the reserve holds, and the proposers share the whole
        # envelope, exactly what P0 and P1 get
        evals_left = max(int(rem.simulator_evals), 0)
        assays_left = max(int(rem.assay_units), 0)
        proposers = [r for r in roles if r != VERIFIER]
        share = max(evals_left // max(len(proposers), 1), 0)
        grants = {
            role: {"evaluations": share, "assays": assays_left if role == ASSAY_HOLDER else 0}
            for role in proposers
        }
        if VERIFIER in roles:
            grants[VERIFIER] = {
                "evaluations": int(held["simulator_evals"]),
                "assays": int(held["assay_units"]),
            }
        return grants

    def conflict(self, findings: dict[str, Any]) -> tuple[str, str] | None:
        """Two findings claiming different causes, if any (the design role's trigger)."""
        claims = {r: _claim_of(f) for r, f in findings.items() if _claim_of(f) in self.run.labels}
        distinct = sorted(set(claims.values()))
        if len(distinct) >= CONFLICT_MIN_DISTINCT_CLAIMS:
            return distinct[0], distinct[1]
        return None


# ------------------------------------------------------------------ the run


class AgentRun:
    """One run of the agent P2: the code steps, then the roles under the coordinator, then code."""

    def __init__(self, cfg: dict[str, Any], responder: Any = None) -> None:
        """Set up; ``responder(role) -> respond(request)`` (offline: :class:`OfflineModel`)."""
        self.cfg = cfg
        self.agents_cfg = cfg["agents"]
        self.base = procedural.Workflow(cfg, procedural.offline_responder)
        CodeRecorder.install(self.base)  # the code steps' outputs are kept (B8)
        self.log = self.base.log
        self.rec = Recorder()
        self.on = dict(cfg["ablation"]["roles"])
        self.switch = cfg["ablation"]
        self.lab = self.base.lab
        self.labels = sorted(set(self.lab.values()))
        self.responder = responder or (
            (lambda role: OfflineModel(role))
            if cfg.get("decider") != "live"
            else (lambda role: tools.llm)
        )
        self.ws: Workspace | None = None
        self.coordinator = Coordinator(self)
        self.findings: dict[str, Any] = {}
        self.verdicts: list[Any] = []
        self.assessments: dict[str, str] = {}
        self.role_runs: list[dict[str, Any]] = []
        self.classification: dict[str, Any] = {}
        self.abstentions: list[str] = []
        self.codes: list[str] = []
        self.annotations: list[str] = []
        self.verdict: dict[str, Any] = {}
        self.completed = False
        self.evidence: list[dict[str, Any]] = []
        self.separating_tests: list[dict[str, Any]] = []
        self.verifier_rounds = 0
        """How many times the verifier was routed: a round it answered with no verdict
        abstains the run (its silence never passes a proposal; J1)."""

    # -- the stages ----------------------------------------------------------------------
    def code_steps(self) -> None:
        """The procedural arm's evidence: QC, the reference fit, the null table, the signatures."""
        b = self.base
        b.step_read()
        b.step_qc()
        b.step_reference()
        b.step_null()
        if b.reference is not None and b.placement:
            b.step_screen()
            b.intervals_from_fit()
            b.step_mcmc()
            b.step_residuals()
            b.step_state_test()
            b.step_profile()
        # the procedural recorder's actions are the code steps': kept in the record too
        self.rec.actions.extend(b.rec.actions)
        self.rec.origins.update({int(a["call_index"]): "code" for a in b.rec.actions})
        self.rec.failures.extend(b.rec.failures)
        for role, use in b.rec.by_role.items():
            self.rec.by_role[f"code.{role}"] = dict(use)
        self.ws = Workspace(b, self.cfg, self.rec)
        # and their outputs, under their own call indices, origin "code" (B8)
        self.ws.import_code_outputs(b.rec.outputs)

    def brief(self, role: str, round_: int, grant: dict[str, int], turns: int) -> dict[str, Any]:
        """What a role is shown at its first turn: the typed state and the projected log."""
        ws = self.ws
        assert ws is not None
        b = self.base
        findings = {r: f.model_dump(mode="json") for r, f in self.findings.items()}
        # a proposer is shown the verdict's typed decision (round, verdict, alternative,
        # the hold-out flag and call, the named test) and its evidence items' labels,
        # rules and call indices, never the values the verifier's calls produced: a
        # verdict citing `validate` would otherwise carry the hold-out's metrics into a
        # round-2 brief (§4, step 8; the review of PR #43, M1)
        verdicts = [
            v.model_dump(mode="json")
            if role == VERIFIER
            else {
                **v.model_dump(mode="json"),
                "evidence": [
                    {"label": e.label, "rule": e.rule, "calls": list(e.calls)} for e in v.evidence
                ],
            }
            for v in self.verdicts
        ]
        brief: dict[str, Any] = {
            "role": role,
            "round": round_,
            "plant": str(ws.manifest["plant"]),
            "tier": str(ws.manifest["tier"]),
            "calibration_window": list(ws.cal),
            "sensors": {
                n: {
                    "channel": s.channel,
                    "unit": s.unit,
                    "status": s.status,
                    "flags": list(s.flags),
                    "in_objective": bool(s.in_objective),
                }
                for n, s in ws.series.items()
            },
            "model": {
                "parameters": ws.params,
                "lower": ws.lower,
                "upper": ws.upper,
                "units": ws.units,
                "outputs": ws.outputs,
            },
            "null_table": b.table,
            "placement": dict(b.placement),
            "signatures": json.loads(procedural.to_json(b.signatures)),
            "findings": findings,
            "verdicts": verdicts,
            "separating_tests": list(self.separating_tests),
            # a proposer's projection hides the hold-out test's output (§4, step 8; J7)
            "projected_log": project(
                self.rec,
                ws.args_by_index,
                ws.max_points,
                ws.preview,
                hidden=() if role == VERIFIER else HIDDEN_FROM_PROPOSERS,
            ),
            "grant": grant,
            "turns": turns,
            "labels": self.labels,
            "citation": CITATION_NOTE,
        }
        if role in OPERATOR_NOTES_ROLES:
            brief["operator_notes"] = [
                {"day": n.get("day"), "author": n.get("author"), "text": n.get("text")}
                for n in ws.notes
            ]
            brief["feed_log_days"] = {n: int(np.asarray(v).size) for n, v in ws.feed_log.items()}
        if role == ASSAY_HOLDER:
            brief["assay_catalogue"] = self.cfg.get("assay_catalogue", {})
        return brief

    def run_role(self, role: str, round_: int, reason: str, grant: dict[str, int]) -> Any:
        """One routing of ``role``: the coordinator's entry, the role's turns, its finding."""
        ws = self.ws
        assert ws is not None
        self.coordinator.route(round_, role, reason, grant)
        if role == VERIFIER:
            self.verifier_rounds += 1
        turns = int(self.agents_cfg["roles"][role]["turns"])
        agent = RoleAgent(
            role,
            ws,
            self.responder(role),
            round_=round_,
            grant=grant,
            brief=self.brief(role, round_, grant, turns),
            turns=turns,
        )
        finding = agent.run()
        self.role_runs.append(
            {
                "role": role,
                "round": round_,
                "turns": agent.state["turns"],
                "tool_uses": agent.state["tool_uses"],
                "refused": agent.state["refused"],
                "stop": agent.stop_reason,
                "spent": dict(agent.spent),
            }
        )
        if agent.assessment:
            self.assessments[f"{role}.{round_}"] = agent.assessment
            self.log.send(
                "proposal", role, COORDINATOR, f"assessment.{round_}", {"text": agent.assessment}
            )
        if finding is not None:
            kind = "verdict" if role == VERIFIER else "finding"
            self.log.send(
                kind, role, COORDINATOR, f"{kind}.{round_}", finding.model_dump(mode="json")
            )
            if role == VERIFIER:
                self.verdicts.append(finding)
            else:
                self.findings[role] = finding
        else:
            self.annotations.append(f"{role} (round {round_}): no finding: {agent.stop_reason}")
        return finding

    def run(self) -> None:
        """The run: the code steps, QC first, the specialists, design on conflict, the verifier."""
        try:
            self.code_steps()
            round_ = 1
            stage = self.coordinator.grants_for
            if self.on.get(QC_FIRST, True):
                self.run_role(QC_FIRST, round_, "qc_first", stage([QC_FIRST])[QC_FIRST])
            table = self.base.table
            reason = "null_failed" if table and table.get("null_rejected") else "null_stands"
            roles = self.coordinator.specialists_for()
            grants = stage(roles)  # one share each, fixed when the stage starts (J12)
            for role in roles:
                self.run_role(role, round_, reason, grants[role])
            if self.on.get(DESIGN_ON_CONFLICT, True) and self.coordinator.conflict(self.findings):
                self.run_role(
                    DESIGN_ON_CONFLICT,
                    round_,
                    "conflict",
                    stage([DESIGN_ON_CONFLICT])[DESIGN_ON_CONFLICT],
                )
            if self.switch.get("verifier", True):
                verdict = self.run_role(VERIFIER, round_, "verify", stage([VERIFIER])[VERIFIER])
                rounds = int(self.agents_cfg.get("rounds", 1))
                if verdict is not None and verdict.verdict == "fail" and rounds >= 2:
                    self.second_round(verdict)
        except procedural.ModelCapReached as exc:
            self.codes.append("model_cap")
            self.annotations.append(f"model cap reached: {str(exc)[:200]}")
            self.verdict = {"verdict": "abstain", "reason": "model_cap"}
        except tools.BudgetExceededError as exc:
            self.codes.append("budget")
            self.annotations.append(f"budget refused: {str(exc)[:200]}")
            self.verdict = {"verdict": "abstain", "reason": "budget"}
        self.conclude()
        self.completed = True
        self.write(completed=True)

    # -- round 2 (§4, steps 3 and 5) -----------------------------------------------------
    def second_round(self, verdict: Any) -> None:
        """A round-1 ``fail``: the named test, the roles' answers, the verifier again.

        The separating test the verdict names runs first, on the verifier's reserve, through
        the view of the role whose allow-list holds the tool (§4, step 3). A test outside
        every allow-list, invalid for its tool, or beyond the verifier's reserve counts as
        ``abstain`` and is logged (step 5). Then the alternative goes back to the
        specialists (:meth:`responders_for`), who answer with evidence, and the verifier
        delivers the last round's verdict.
        """
        stage = self.coordinator.grants_for
        if verdict.separating_test is not None and not self.run_separating_test(
            verdict.separating_test
        ):
            self.codes.append("separating_test_unavailable")
            self.verdict = {"verdict": "abstain", "reason": "separating_test_unavailable"}
            return
        responders = self.responders_for(verdict)
        grants = stage(responders)
        for role in responders:
            self.run_role(role, 2, "respond", grants[role])
        self.run_role(VERIFIER, 2, "verify", stage([VERIFIER])[VERIFIER])

    def responders_for(self, verdict: Any) -> list[str]:
        """Who answers a ``fail``: the leading proposer and the alternative's claimant roles."""
        _, leading_role, _ = self.leading()
        key = next((k for k, v in self.lab.items() if v == verdict.alternative), None)
        wanted = {leading_role, *CLAIMS_FOR_LABEL.get(key or "", ())}
        roles = [
            r
            for r in SPECIALISTS
            if r in wanted and r not in NOT_RESPONDERS and self.on.get(r, True)
        ]
        return roles or self.coordinator.specialists_for()

    def run_separating_test(self, test: Any) -> bool:
        """Run the verifier's named test as code, charged to the verifier's reserve.

        Returns:
            Whether it ran. The reasons it may not are annotated: no role's allow-list
            holds the tool (``set_sensor_status`` is a judgement, never a test), the
            arguments fail the tool's own schema (the redacted free-text fields excluded),
            or the bound exceeds the reserve.
        """
        ws = self.ws
        assert ws is not None
        tool = str(test.tool)
        specs = registry_tool_specs()
        owner = next(
            (
                r
                for r in SPECIALISTS
                if tool in self.agents_cfg["roles"][r]["tools"] and self.on.get(r, True)
            ),
            None,
        )
        if owner is None or tool not in specs or tool in NOT_A_SEPARATING_TEST:
            self.annotations.append(f"separating test {tool!r}: no role's allow-list holds it")
            return False
        redacted = REDACTED.get(tool, frozenset())
        schema = specs[tool]["input_schema"]
        schema = {
            **schema,
            "properties": {k: v for k, v in schema["properties"].items() if k not in redacted},
            "required": [k for k in schema["required"] if k not in redacted],
        }
        args = dict(test.args)
        try:
            check(args, schema, tool)
        except ActionError as exc:
            self.annotations.append(f"separating test {tool!r}: {exc}")
            return False
        held = ws.reserves().get(VERIFIER, {"simulator_evals": 0, "assay_units": 0})
        bound = estimate_evaluations(tool, args, self.cfg.get("tool_size_ceilings", {}))
        price = 0
        if tool == "request_assay":
            price = int(
                self.cfg.get("assay_catalogue", {})
                .get(str(args.get("assay")), {})
                .get("unit_cost", 1)
            )
        if bound > int(held["simulator_evals"]) or price > int(held["assay_units"]):
            self.annotations.append(
                f"separating test {tool!r}: a bound of {bound} evaluations and {price} assay "
                f"unit(s) exceeds the verifier's reserve"
            )
            return False
        view = RoleView(owner, list(self.agents_cfg["roles"][owner]["tools"]), self.rec, VERIFIER)
        self.coordinator.route(2, owner, "separating_test", {"evaluations": bound, "assays": price})
        handler = ws.handlers()[tool]
        try:
            payload = (
                handler(view, args, tool)
                if tool in ("fit_lsq", "fit_de", "fit_cmaes")
                else handler(view, args)
            )
        except (ActionError, tools.ToolError) as exc:
            self.rec.failure(
                owner, "separating_test", tool, "error", str(exc), "counts as abstain", None
            )
            self.annotations.append(f"separating test {tool!r} failed: {str(exc)[:200]}")
            return False
        self.separating_tests.append(
            {
                "round": 1,
                "tool": tool,
                "owner": owner,
                "call_index": payload.get("call_index"),
                "charged_to": VERIFIER,
            }
        )
        return True

    # -- the conclusion (§4, step 6) -----------------------------------------------------
    def admitted_claims(self) -> tuple[list[tuple[Any, ...]], list[str]]:
        """The admitted claims, ranked, and every admitted label.

        A claim counts when a role that may claim its label (``CLAIMS_FOR_LABEL``) made it
        and the code's admission admits the label (``none`` needs no admission); a round-1
        finding never carries a round-2-only claim (``messages.claim_allowed_in_round``
        refused it). Ranked by confidence, then ``LABEL_TIE_BREAK``, then the role's name.
        """
        b = self.base
        if b.table is None and not b.signatures:
            return [], []
        admitted = evidence.admit_agent(self.lab, b.table, b.signatures)["admitted"]
        order = CONFIDENCE_ORDER
        candidates = []
        for role, f in self.findings.items():
            claim = _claim_of(f)
            if claim is None or claim not in self.labels:
                continue
            if claim != self.lab["none"] and claim not in admitted:
                continue
            key = next((k for k, v in self.lab.items() if v == claim), "none")
            if claim != self.lab["none"] and role not in CLAIMS_FOR_LABEL.get(key, ()):
                continue
            candidates.append(
                (
                    # a finding's confidence is pattern-checked to low|medium|high, so the
                    # fallback is never taken; it orders an impossible value last
                    order.get(f.confidence, 3),
                    LABEL_TIE_BREAK.index(key),
                    # the role's name breaks a tie only between equal claims (same label,
                    # same confidence): it picks which role leads, never the label
                    role,
                    claim,
                )
            )
        candidates.sort()
        return candidates, admitted

    def leading(self) -> tuple[str | None, str | None, list[str]]:
        """The leading admitted claim, its role, and every admitted label."""
        candidates, admitted = self.admitted_claims()
        if not candidates:
            return None, None, admitted
        _, _, role, claim = candidates[0]
        return claim, role, admitted

    def secondary_labels(self, label: str) -> list[str]:
        """The other admitted claims: the secondary labels on a pass of a claim.

        Q-H4, the lead's "a" (2026-11-05): the agent arm may name both faults. On a pass
        of a claim this is the procedural arm's rule, ``secondary = admitted - {label}``
        (``workflow.py``, ``conclude``), with the admitted labels read as the admitted
        **claims** (:meth:`admitted_claims`: a permitted role made each, the code's
        admission admits each), less the label and ``none``, in ``LABEL_TIE_BREAK`` order.
        The arms differ on a ``none`` pass: ``workflow.py`` writes its line unconditionally,
        so a procedural ``none`` over admitted labels carries them; the caller here writes
        none on ``none`` (the null stood, or the verifier's alternative was ``none``: no
        fault is being named, so no second one is) or an abstention. Code writes them,
        never a model.
        """
        candidates, _ = self.admitted_claims()
        others = {claim for *_, claim in candidates if claim not in (label, self.lab["none"])}
        key_of = {v: k for k, v in self.lab.items()}
        return sorted(others, key=lambda c: LABEL_TIE_BREAK.index(key_of.get(c, "none")))

    def conclude(self) -> None:
        """Code writes the label (§4, step 6; the verifier's verdict is final)."""
        lab = self.lab
        claim, role, admitted = self.leading()
        table = self.base.table
        null_stands = not (table and table.get("null_rejected"))
        verdict = self.verdicts[-1] if self.verdicts else None
        verifier_on = bool(self.switch.get("verifier", True))
        if self.verdict.get("verdict") == "abstain":
            label, rule = ABSTAIN_LABEL, f"abstain:{self.verdict['reason']}"
        elif verifier_on and self.verifier_rounds > len(self.verdicts):
            # the verifier was routed (in either round) and delivered no verdict: its
            # turns ran out, the model failed or refused. Its silence never passes a
            # proposal, and an earlier round's verdict does not stand in for the missing
            # one (§4, steps 5 and 6; the review of PR #41, J1)
            label, rule = ABSTAIN_LABEL, "abstain:no_verdict"
            self.verdict = {"verdict": "abstain", "reason": "no_verdict"}
        elif verdict is None:
            # the verifier-off ablation: code concludes the leading admitted claim
            if claim is not None:
                label, rule = claim, "verifier_off:leading_claim"
            elif null_stands:
                label, rule = lab["none"], "verifier_off:null_stands"
            else:
                label, rule = ABSTAIN_LABEL, "abstain:no_admitted_claim"
            self.verdict = {
                "verdict": "abstain" if label == ABSTAIN_LABEL else "pass",
                "reason": "no_admitted_claim" if label == ABSTAIN_LABEL else "verifier_off",
            }
        elif verdict.verdict == "pass":
            if claim is not None:
                label, rule = claim, f"{RULE}:pass"
                self.verdict = {"verdict": "pass", "reason": "pass"}
            elif null_stands:
                label, rule = lab["none"], f"{RULE}:pass:none"
                self.verdict = {"verdict": "pass", "reason": "pass"}
            else:
                # a failed null, no admitted claim and no `none` finding to pass: §4 step 7
                # reaches `none` over a failed null only through a specialist's cited
                # finding (J4)
                label, rule = ABSTAIN_LABEL, "abstain:no_proposal"
                self.verdict = {"verdict": "abstain", "reason": "no_proposal"}
        elif verdict.verdict == "fail":
            if verdict.alternative == lab["none"]:
                label, rule = lab["none"], f"{RULE}:fail:none"
                self.verdict = {"verdict": "fail", "reason": "alternative_none"}
            else:
                label, rule = ABSTAIN_LABEL, "abstain:verifier_fail"
                self.verdict = {"verdict": "abstain", "reason": "verifier_fail"}
        else:
            label, rule = ABSTAIN_LABEL, "abstain:verifier_abstain"
            self.verdict = {"verdict": "abstain", "reason": "verifier_abstain"}
        # the secondary labels (Q-H4 "a"): the other admitted claims, on a pass of a claim
        # (the verifier's, or the leading claim with the verifier off), as the procedural
        # arm writes them on such a pass; never on `none` (the null stood, or the
        # verifier's alternative was `none`: no fault is named, so no second one is) or an
        # abstention, where the procedural arm's unconditional line would still carry the
        # admitted labels (the review of PR #49, N-a)
        secondary = (
            self.secondary_labels(label) if label not in (lab["none"], ABSTAIN_LABEL) else []
        )
        attr = self.cfg["p0"]["attribution"]
        if label == ABSTAIN_LABEL:
            conf = 0.0
            self.abstentions += ["kinetic_attribution", "parameter_values", "structural_adequacy"]
        elif label == lab["none"]:
            conf = float(attr["confidence"]["none"])
        else:
            # the lead's "match" (2026-11-11): the procedural arm's rule, `single` for one
            # admitted label and `multiple` for more (workflow.py, conclude: by the count
            # of its admitted labels, which on a pass of a claim is its label set). Here
            # by the label set the arm writes: the label and its secondary labels
            conf = float(attr["confidence"]["multiple" if secondary else "single"])
        flag = None
        if label == lab["sensor"] and isinstance(self.findings.get(role), messages.SensorFinding):
            flag = self.findings[role].channel
        if label in (lab["sensor"], lab["influent"], lab["structural"]):
            self.abstentions.append("kinetic_attribution")
        if label == lab["structural"]:
            self.abstentions.append("parameter_values")
        self.evidence = [item for f in self.findings.values() for item in evidence_items(f)]
        for v in self.verdicts:
            self.evidence.extend(evidence_items(v))
        vocab = set(self.cfg.get("abstentions", {}))
        self.abstentions = sorted({a for a in self.abstentions if not vocab or a in vocab})
        self.verdict.update(
            {
                "label": label,
                "admitted": admitted,
                "leading_role": role,
                "rounds": len(self.verdicts),
            }
        )
        self.classification = {
            "label": label,
            "secondary_labels": secondary,
            "confidence": conf,
            "rule": rule,
            "evidence": self.evidence,
            "flag_sensor": flag,
            "scale_factor": {},
            "revise_influent_mapping": label == lab["influent"],
            "recommend_structural_review": label == lab["structural"],
            "kinetic_update": label in (lab["parameter"], lab["none"])
            and self.verdict["verdict"] != "abstain",
        }

    # -- the record ----------------------------------------------------------------------
    def build_state(self, completed: bool) -> dict[str, Any]:
        """The shared task state (§6.6) for the agent arm: no model free text in it.

        Its budget's ``*_used`` are what the registry's meter charged in all: the envelope's
        spend and every reserve's (:func:`spent_in_all`), since the evaluator's
        ``self_report_mismatch`` compares them with the meter and the meter counts the
        reserve's calls too.
        """
        ws = self.ws
        b = self.base
        rem = tools.remaining()
        # the self-report is what the meter charged: the envelope's spend plus every
        # reserve's, which is on top of the envelope (the lead's Q9 ruling B; the review
        # of PR #43 at b998566, S2: the frozen evaluator compares this with the meter)
        evals_used, assays_used = spent_in_all(rem, tools.reserves())
        cls = self.classification or {
            "label": ABSTAIN_LABEL,
            "secondary_labels": [],
            "confidence": 0.0,
            "rule": "pending",
            "evidence": [],
            "flag_sensor": None,
            "scale_factor": {},
            "revise_influent_mapping": False,
            "recommend_structural_review": False,
            "kinetic_update": False,
        }
        dq = {
            name: {
                "status": s.status,
                "flags": list(s.flags),
                "missing_fraction": _f(s.missing_fraction),
                "quarantined_windows": [list(w) for w in s.quarantined]
                if ws is None
                else ws.quarantined_windows(s),
                "in_objective": bool(s.in_objective),
                # templated from the typed status: the role's reason is free text and
                # stays in messages.jsonl (§3.3)
                "notes": f"status {s.status} set by code"
                if ws is None or name not in ws.sensor_reason_lengths
                else f"status {s.status} set by data_quality (reason of "
                f"{ws.sensor_reason_lengths[name]} chars, logged)",
            }
            for name, s in b.series.items()
        }
        balance = {}
        if b.reference is not None:
            balance = {
                k: v for k, v in b.reference["balance"].items() if k != "cod_closure_windows"
            }
        parameters: dict[str, Any] = {}
        method = "none"
        cal = self.findings.get("calibration")
        ident = self.findings.get("identifiability")
        if isinstance(cal, messages.CalFinding) and cls["label"] != ABSTAIN_LABEL:
            for name, est in cal.parameters.items():
                parameters[name] = {
                    "estimate": est.estimate,
                    "lower": est.lower,
                    "upper": est.upper,
                    "method": est.method,
                    "unit": est.unit,
                    "at_bound": bool(
                        name in ws.lower
                        and min(est.estimate - ws.lower[name], ws.upper[name] - est.estimate)
                        <= 0.01 * (ws.upper[name] - ws.lower[name])
                    ),
                }
                if est.method != "none":
                    method = est.method
        return {
            "schema_version": "1.0",
            "workflow": str(self.cfg["workflow"]),
            "workflow_version": str(self.cfg["workflow_version"]),
            "run_id": str(b.manifest["run_id"]),
            "plant": b.plant,
            "tier": b.tier,
            "duration_days": b.T,
            "calibration_window": [b.cal[0], b.cal[1]],
            "holdout_window": [b.holdout[0], b.holdout[1]],
            "candidate_model": MODEL,
            "model_parameters": list(b.model.get("parameters", [])),
            "calibrated_outputs": [s.channel for s in b.series.values() if s.in_objective],
            "data_quality": dq,
            "mass_balance": balance,
            "classification": cls,
            "screening": {
                "declared": list(b.model.get("parameters", [])),
                "approved": list(ident.subset) if ident is not None else [],
                **{
                    k: v
                    for k, v in b.screening.items()
                    if k
                    in ("morris_ranking", "morris_kept", "fisher_dropped", "fisher_relative_crlb")
                },
            },
            "residuals": {
                r["channel"]: {k: v for k, v in r.items() if k not in ("call_index", "channel")}
                for r in b.residuals.values()
            },
            "actions": list(self.rec.actions),
            "tool_failures": list(self.rec.failures),
            "budget": {
                "simulator_evals": int(rem.simulator_evals),
                "simulator_evals_total": int(rem.simulator_evals_total),
                "simulator_evals_used": evals_used,
                "wall_clock_min": float(rem.wall_clock_min),
                "wall_clock_min_total": float(rem.wall_clock_min_total),
                "assay_units": int(rem.assay_units),
                "assay_units_total": int(rem.assay_units_total),
                "assay_units_used": assays_used,
                "n_calls": int(rem.n_calls),
            },
            "validation": ws.validation if ws is not None else None,
            "assay_checks": list(ws.assay_checks) if ws is not None else [],
            "abstentions": sorted(set(self.abstentions)),
            "final": {
                "label": cls["label"],
                "secondary_labels": cls["secondary_labels"],
                "confidence": cls["confidence"],
                "parameters": parameters,
                "interval_method": method,
                "abstentions": sorted(set(self.abstentions)),
                "completed": bool(completed),
            },
            "plan": {
                "sizes": {
                    **dict(b.plan.sizes),
                    "model_turns": sum(int(r["turns"]) for r in self.role_runs),
                    "tool_uses": sum(int(r["tool_uses"]) for r in self.role_runs),
                    "refused_actions": sum(int(r["refused"]) for r in self.role_runs),
                },
                "fallbacks": list(b.plan.fallbacks) + list(self.codes),
                "guards_tripped": list(b.plan.guards),
                "eval_seconds_assumed": float(self.cfg["p0"]["plan"]["eval_seconds_assumed"]),
                "steps_completed": list(b.plan.completed)
                + [f"{r['role']}.{r['round']}" for r in self.role_runs],
                "steps_skipped": dict(b.plan.skipped),
            },
            "notes_seen": list(b.notes),
            "annotations": [
                f"decider: {self.cfg['decider']}",
                f"arm: agents ({self.cfg['workflow_version']})",
                f"ablation: {json.dumps(self.switch, sort_keys=True)}",
                f"codes: {sorted(set(self.codes))}",
                *([procedural.UNLIMITED_NOTE] if b.unlimited else []),
                *b.annotations,
                *self.annotations,
            ],
        }

    def build_report(self, doc: dict[str, Any]) -> dict[str, Any]:
        """The human-readable report: the label, the null table, the findings and the routing."""
        cls = doc["classification"]
        return {
            "workflow": doc["workflow"],
            "arm": "agents",
            "run_id": doc["run_id"],
            "label": cls["label"],
            "secondary_labels": list(cls["secondary_labels"]),
            "outcome": procedural.outcome(
                self.verdict, bool(doc["final"]["completed"]), cls["label"]
            ),
            "confidence": cls["confidence"],
            "rule": cls["rule"],
            "abstentions": doc["abstentions"],
            "null_table": self.base.table,
            "signatures": json.loads(procedural.to_json(self.base.signatures)),
            "verdict": self.verdict,
            "findings": {r: f.model_dump(mode="json") for r, f in self.findings.items()},
            "verdicts": [v.model_dump(mode="json") for v in self.verdicts],
            "routing": list(self.coordinator.entries),
            "role_runs": list(self.role_runs),
            "separating_tests": list(self.separating_tests),
            "tags": list(self.rec.tags),
            "by_role": {
                role: {**use, "wall_clock_s": None} if self.base.unlimited else use
                for role, use in self.rec.by_role.items()
            },
            "spend": self.spend(),
            "refusals": self.rec.refusals,
            "completed": doc["final"]["completed"],
        }

    def spend(self) -> dict[str, Any]:
        """The registry spend by side (Q9): the code steps', the proposers', the verifier's.

        Read from the recorder's per-call charges by the role each call was charged to,
        beside the reserves the registry reports; the privileged summary keeps its own
        count from the meter.
        """

        def total(rows: list[dict[str, float]]) -> dict[str, float]:
            return {
                "evaluations": int(sum(r.get("evaluations", 0) for r in rows)),
                "assay_units": int(sum(r.get("assay_units", 0) for r in rows)),
                "calls": int(sum(r.get("calls", 0) for r in rows)),
            }

        by = self.rec.by_role
        return {
            "code": total([u for r, u in by.items() if r.startswith("code.")]),
            "proposers": total(
                [u for r, u in by.items() if not r.startswith("code.") and r != VERIFIER]
            ),
            "verifier": total([u for r, u in by.items() if r == VERIFIER]),
            "reserves": tools.reserves() if self.ws is not None else {},
        }

    def write(self, *, completed: bool) -> None:
        """Write the task state, the report, the messages and the code steps' decisions."""
        doc = self.build_state(completed)
        tools.run.write_output(STATE_FILE, json.dumps(doc, indent=1, sort_keys=True))
        tools.run.write_output(REPORT_FILE, json.dumps(self.build_report(doc), indent=1))
        tools.run.write_output(MESSAGES_FILE, self.log.lines())
        # the code steps' decision records (every point at its offline fallback) are part
        # of the arm's record too
        tools.run.write_output(
            DECISIONS_FILE,
            "".join(json.dumps(r, sort_keys=True) + "\n" for r in self.base.decider.records),
        )


def main(cfg: dict[str, Any]) -> int:
    """Run the agent arm on the run the registry serves (the entry dispatches here)."""
    run = AgentRun(cfg)
    try:
        run.run()
    except Exception as exc:
        run.annotations.append(f"stopped: {type(exc).__name__}: {str(exc)[:200]}")
        try:
            run.write(completed=False)
        finally:
            raise
    return 0
