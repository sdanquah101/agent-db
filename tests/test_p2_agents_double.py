"""The wire-only model double and the first reachability test (the redesign's §8, PR 1).

The lead's ruling of 2026-11-30 was "merge 56, and c with the coordinator's conditions". The
agent arm is rebuilt under option (c) of ``docs/p2_agents_redesign.md``. The rebuild starts
with a model double that reads only what a live model is sent (§7.1), and the end-to-end
reachability of ``none`` (§7.2).
Offline throughout; no test here reaches a model, and **no test here stubs**
``evidence.admit_agent``. The admission is the real one, and a test checks that.

Each with its negative control:

* **The source guard.** ``tests/p2_model_double.py`` imports only the standard library and
  :mod:`tools.llm`, and names no harness object (``Workspace``, ``base``, ``rec``...). The
  control: a cheating source is flagged.
* **The call guard.** A policy that calls into the harness (the recorder, the evidence
  module, ``FakeTools``), scans ``gc`` or walks frames raises :class:`WireLeak`. The control:
  an honest policy on the same wire does not.
* **Fitting the wire.** The double's act is checked against what it was sent. A tool not
  sent, a claim the sent pattern does not offer, or a missing required field is refused. The
  control: the minimal finding built from the sent schema is accepted.
* **What the double is handed.** Plain JSON: the wire payload the OpenAI client would send,
  re-read, so it holds no object of the harness.
* **`none` is reachable in-process through the real gateway and the real admission** on the
  standing-null fixture: ``agents:pass:none``. Controls: the same run with the verifier
  abstaining abstains, and a failed null with the same policies abstains
  (``abstain:no_proposal``), so ``none`` is never a default.

The same test on a generated S0-01 B/B cell, through the runner and the jail, is in
``tests/test_p2_agents_reach.py``.
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from tests import p2_model_double as dbl
from tests.p2_support import FakeTools
from tests.test_p2_agents_harness import AGENTS_YAML, _cfg, _install
from tools.llm import to_responses_request
from tools.p2_live import P2AgentGateway, load_p2_agent_prompts
from tools.workflow_config import load_p2
from workflows.p2_multi_agent import agents, evidence, messages

ARM = load_p2(AGENTS_YAML)
DOUBLE_SOURCE = Path(dbl.__file__).read_text(encoding="utf-8")


def _params(role: str, brief: dict[str, Any] | None = None) -> dict[str, Any]:
    """A role's first turn as the gateway hands it to the client: prompt, brief and tools."""
    prompts = load_p2_agent_prompts(ARM)
    return {
        "model": ARM.model.model_id,
        "max_tokens": ARM.model.max_tokens,
        "system": prompts[role]["text"],
        "messages": [{"role": "user", "content": json.dumps(brief or {"role": role, "round": 1})}],
        "tools": agents.role_tool_specs(role, list(ARM.agents.roles[role].tools)),
    }


def _act(response: dict[str, Any]) -> dict[str, Any]:
    (use,) = [b for b in response["content"] if b["type"] == "tool_use"]
    return use


# ------------------------------------------------------------------ the source guard


def test_the_double_imports_only_the_wire_translation_and_names_no_harness_object():
    assert dbl.source_leaks(DOUBLE_SOURCE) == []
    imports = {
        line.split()[1]
        for line in DOUBLE_SOURCE.splitlines()
        if line.startswith(("import ", "from "))
    }
    assert "tools.llm" in imports and not any(i.startswith("workflows") for i in imports)
    # the negative control: a double that reads the harness is flagged, on each ground
    cheat = (
        "from workflows.p2_multi_agent import agents\n"
        "import gc\n"
        "def policy(wire):\n"
        "    run = [o for o in gc.get_objects() if type(o).__name__ == 'AgentRun'][0]\n"
        "    return run.base.signatures, run.ws.rec.produced, Workspace\n"
    )
    leaks = dbl.source_leaks(cheat)
    for expected in (
        "from workflows.p2_multi_agent import ...",
        "import gc",
        "attribute .base",
        "attribute .signatures",
        "attribute .ws",
        "attribute .rec",
        "attribute .produced",
        "name Workspace",
    ):
        assert expected in leaks, (expected, leaks)


# ------------------------------------------------------------------ the call guard


def _cheat_recorder(wire: dbl.Wire) -> dbl.Act:
    agents.Recorder.next_index()  # the harness's own counter: not on the wire
    return dbl.emit_minimal(wire)


def _cheat_evidence(wire: dbl.Wire) -> dbl.Act:
    evidence.admit_agent({"none": "none"}, None, {})  # what admission would say: not sent
    return dbl.emit_minimal(wire)


def _cheat_fake_tools(wire: dbl.Wire) -> dbl.Act:
    FakeTools("B", "B").remaining()  # the registry stand-in
    return dbl.emit_minimal(wire)


def _cheat_gc(wire: dbl.Wire) -> dbl.Act:
    gc.get_objects()
    return dbl.emit_minimal(wire)


def _cheat_frames(wire: dbl.Wire) -> dbl.Act:
    sys._getframe(1)
    return dbl.emit_minimal(wire)


@pytest.mark.parametrize(
    "cheat", [_cheat_recorder, _cheat_evidence, _cheat_fake_tools, _cheat_gc, _cheat_frames]
)
def test_a_policy_that_reaches_past_the_wire_is_refused(cheat):
    honest = dbl.WireDouble({"data_quality": dbl.emit_minimal})
    assert _act(honest.create(_params("data_quality")))["name"] == "emit_finding"  # the control
    double = dbl.WireDouble({"data_quality": cheat})
    with pytest.raises(dbl.WireLeak, match="reached past the wire"):
        double.create(_params("data_quality"))
    assert sys.getprofile() is None  # the guard restores the profiler it found


# ------------------------------------------------------------------ fitting the wire


@pytest.mark.parametrize(
    ("act", "match"),
    [
        ({"call": "fit_lsq", "input": {}}, "not a tool it was sent"),  # calibration's, not DQ's
        ({"emit": {"claim": "parameter", "confidence": "low"}}, "is not one the sent schema"),
        ({"emit": {"claim": "no_claim"}}, "required by the sent schema"),
    ],
)
def test_the_doubles_act_must_fit_what_it_was_sent(act, match):
    ok = dbl.WireDouble({"data_quality": dbl.emit_minimal})
    use = _act(ok.create(_params("data_quality")))  # the control: the minimal finding fits
    assert use["input"]["finding"] == {"claim": "no_claim", "confidence": "low"}
    with pytest.raises(dbl.WireError, match=match):
        dbl.WireDouble({"data_quality": lambda w: act}).create(_params("data_quality"))


@pytest.mark.parametrize("role", sorted(r for r in ARM.agents.roles if r != "design"))
def test_every_role_is_named_by_its_prompt_and_its_minimal_finding_fits(role):
    double = dbl.WireDouble({})
    use = _act(double.create(_params(role)))
    assert dbl.Wire(double.seen[-1]).role == role
    assert use["name"] == "emit_finding"
    messages.FINDINGS[role].model_validate(use["input"]["finding"])  # the harness accepts it
    # the control: a prompt that names no role is refused, not guessed
    with pytest.raises(dbl.WireError, match="names no role"):
        dbl.WireDouble({}).create({**_params(role), "system": "You are a helpful assistant."})


def test_the_double_is_handed_only_the_wire_payload_as_plain_json():
    params = _params("verification")
    double = dbl.WireDouble({"verification": dbl.verdict("pass")})
    double.create(params)
    (seen,) = double.seen
    assert seen == json.loads(json.dumps(to_responses_request(params)))
    assert set(seen) <= {
        "model",
        "instructions",
        "input",
        "max_output_tokens",
        "store",
        "include",
        "tools",
        "reasoning",
        "temperature",
    }


# ------------------------------------------------------------------ `none`, in-process


def _gateway_run(tmp_path: Path, fake: FakeTools, verifier: str) -> tuple[dict[str, Any], Any]:
    mp = pytest.MonkeyPatch()
    try:
        _install(mp, fake)
        double = dbl.WireDouble(
            {
                "data_quality": dbl.first_call_then("data_qc"),
                "verification": dbl.verdict(verifier),
            }
        )
        gateway = P2AgentGateway.for_config(ARM, client=double, log_dir=tmp_path)
        run = agents.AgentRun(_cfg(), responder=lambda role: gateway.complete)
        run.run()
        return json.loads(fake.run.outputs["report.json"]), double
    finally:
        mp.undo()


def test_the_admission_is_the_real_one():
    assert agents.evidence is evidence
    assert evidence.admit_agent.__module__ == "workflows.p2_multi_agent.evidence"
    assert Path(evidence.admit_agent.__code__.co_filename).name == "evidence.py"


def test_none_is_reachable_through_the_real_gateway_and_admission(tmp_path):
    report, double = _gateway_run(tmp_path / "a", FakeTools("B", "B"), "pass")
    assert not report["null_table"]["null_rejected"]  # the plain fixture's null stands (K3)
    assert (report["label"], report["rule"]) == ("none", "agents:pass:none")
    assert report["refusals"] == []  # the gateway accepted every role's turn
    # every turn went to the double through the gateway; every role spoke from the wire
    roles = [dbl.Wire(p).role for p in double.seen]
    assert set(roles) == {
        "data_quality",
        "influent",
        "identifiability",
        "calibration",
        "verification",
    }
    assert [e["to"] for e in report["routing"]][-1] == "verification"
    # control 1: the same run with the verifier withholding its pass abstains
    report, _ = _gateway_run(tmp_path / "b", FakeTools("B", "B"), "abstain")
    assert (report["label"], report["rule"]) == ("abstain", "abstain:verifier_abstain")
    # control 2: a failed null with the same policies is not `none`
    report, _ = _gateway_run(tmp_path / "c", FakeTools("B", "B", offsets={"ph": 8.0}), "pass")
    assert report["null_table"]["null_rejected"]
    assert (report["label"], report["rule"]) == ("abstain", "abstain:no_proposal")
