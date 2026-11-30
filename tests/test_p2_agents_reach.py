"""`none` reached end to end on a generated S0-01 B/B cell (``docs/p2_agents_redesign.md`` §7.2).

The redesign's §8, PR 1. The agent arm runs in the jail through the runner, on a generated
clean cell (S0-01, plant B, tier B, truth ``none`` in ``scenarios/S0-01.yaml``), with the real
registry, the real code steps and the **real admission**. Nothing here stubs
``evidence.admit_agent``, and the workflow's code is not touched: it runs in the jail's own
process.

Every role's turn goes from the jail's ``tools.llm`` through the privileged
:class:`tools.p2_live.P2AgentGateway`, which checks the prompt, tools and history as on a live
run. It reaches :class:`tests.p2_model_double.WireDouble`, which reads only the request as the
provider would receive it. **No network.**

- The runner's approval gate (``require_live_approval``, ``cell_of``) is stood down, as in
  ``tests/test_p2_live.py``. The committed approval names only the eight H4 runs in their
  store, and this is not a live call.
- A tripwire replaces ``p2_live_client``: if the real client were ever built, the test fails.

The claim: on this cell the null stands, every specialist answers ``no_claim`` from the
schema it was sent, the verifier passes, and code concludes ``none`` (``agents:pass:none``).

The control: the same cell (a second copy from the same scenario and seed, checked to hold
identical observations), with the verifier abstaining, abstains
(``abstain:verifier_abstain``). So ``none`` comes from the verdict through the real conclusion,
not from a default.

The cell is shortened to :data:`DAYS` days, as ``jailed_agents`` in
``tests/test_p2_agents_harness.py`` shortens S0-01, so the test fits an ordinary CI run. The
test asserts that the null stands, so a cell whose null failed could not pass it silently.
"""

from __future__ import annotations

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest

from tests import p2_model_double as dbl
from tests.test_p2_agents_harness import AGENTS_YAML
from tools import p2_live

REPO = Path(__file__).resolve().parents[1]
DAYS = 60.0
"""The cell's length: long enough for the code steps' first HRT (30 d) and their windows."""
EVALS = 450
"""The cell's simulator budget for the shortened run (S0-01 declares more for 150 days)."""


def _cell(tmp_path_factory, name: str) -> tuple[Any, Any, Path]:
    """One generated S0-01 B/B cell, shortened, in its own run store."""
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run

    s = load_scenario(REPO / "scenarios" / "S0-01.yaml")
    assert list(s.truth_label) == ["none"]  # the scenario file is the only source of truth
    budget = s.budget.model_copy(update={"simulator_evals": EVALS})
    s = s.model_copy(update={"duration_days": DAYS, "budget": budget})
    root = tmp_path_factory.mktemp(name) / "runs"
    run = generate_run(s, "B", plant=load_plant_config("B"), runs_root=root)
    return s, run, root


def _observations_digest(cell: tuple[Any, Any, Path]) -> str:
    _, run, root = cell
    obs = root / run.run_id / "observations"
    h = hashlib.sha256()
    for path in sorted(p for p in obs.rglob("*") if p.is_file()):
        h.update(path.relative_to(obs).as_posix().encode())
        h.update(path.read_bytes())
    return h.hexdigest()


@pytest.fixture(scope="module")
def s0_bb(tmp_path_factory):
    """Two copies of the same S0-01 B/B cell (the scenario's seed): the claim's and the control's.

    Each run has its own store, so the two can run at once without sharing a call log.
    """
    claim, control = _cell(tmp_path_factory, "reach"), _cell(tmp_path_factory, "control")
    assert _observations_digest(claim) == _observations_digest(control)  # the same cell
    return claim, control


def _no_client(*a: Any, **k: Any) -> Any:
    raise AssertionError("the real live client was built")


def _run(cell, verifier: str, out: str) -> tuple[dict[str, Any], dbl.WireDouble]:
    from tools.runner import run_workflow

    s, run, root = cell
    double = dbl.WireDouble(
        {"data_quality": dbl.first_call_then("data_qc"), "verification": dbl.verdict(verifier)}
    )
    result = run_workflow(
        run.run_id,
        "p2",
        runs_root=root,
        scenario=s,
        config_path=AGENTS_YAML,
        live=True,
        model_client=double,
        output_name=out,
    )
    assert result.completed, result.failure_reason
    report = json.loads((root / run.run_id / "workflows" / out / "report.json").read_text())
    return report, double


def test_none_is_reached_end_to_end_on_s0_01_bb_through_the_real_admission(monkeypatch, s0_bb):
    claim_cell, control_cell = s0_bb
    # stood down before the threads start (monkeypatch is not thread-safe)
    monkeypatch.setattr(p2_live, "require_live_approval", lambda *a, **k: {})
    monkeypatch.setattr(p2_live, "cell_of", lambda path: {})
    monkeypatch.setattr(p2_live, "p2_live_client", _no_client)
    with ThreadPoolExecutor(max_workers=2) as pool:  # two jails at once: half the wall time
        claim = pool.submit(_run, claim_cell, "pass", "p2_reach_none")
        ctl = pool.submit(_run, control_cell, "abstain", "p2_reach_control")
        (report, double), (control, _) = claim.result(), ctl.result()
    table = report["null_table"]
    assert table is not None and not table["null_rejected"], table  # the null stands here
    assert (report["label"], report["rule"]) == ("none", "agents:pass:none")
    assert report["refusals"] == []  # the gateway accepted every turn
    # every role spoke, from the wire alone, through the gateway
    roles = {dbl.Wire(p).role for p in double.seen}
    assert roles == {"data_quality", "influent", "identifiability", "calibration", "verification"}
    routed = [e["to"] for e in report["routing"]]
    assert routed[0] == "data_quality" and routed[-1] == "verification"
    # the control: the same cell, the verifier abstaining, abstains
    assert control["null_table"] == table  # the same evidence as the claim's run
    assert (control["label"], control["rule"]) == ("abstain", "abstain:verifier_abstain")
