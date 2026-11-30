"""Citations: the shown keys, and the code steps' outputs (the redesign's §8, PR 2; B7, B8, D2).

The lead's ruling of 2026-11-30 was "merge 57, yes to all three". The second PR of the rebuild
makes what a role cites what it is shown:

* **B7.** Every key a call lets a role cite is a key the call's result shows, under the same
  name (``drift_signal_to_noise``, not ``signal_to_noise``). Every other number, flag or
  array it shows is listed under ``not_citable``. A cited key no cited call produced is
  refused, and the refusal names the keys the cited calls did produce, at most 20.
* **B8.** The code steps' outputs are copied into the workspace recorder under their own
  call indices, with origin ``code``. ``stored`` fetches them, and they are cited like a
  role's own.
* **D2.** A cited call that returned but produced nothing citable says so, instead of
  reading as though the call had not run.

Every test drives the arm through the real :class:`tools.p2_live.P2AgentGateway` to
:class:`tests.p2_model_double.WireDouble`, whose policies read only the request as sent.
Each test has its control. Offline throughout. **No test here stubs**
``evidence.admit_agent``.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from tests import p2_model_double as dbl
from tests.p2_support import FakeTools
from tests.test_p2_agents_harness import AGENTS_YAML, _cfg, _install
from tools.p2_live import P2AgentGateway
from tools.workflow_config import load_p2
from workflows.p2_multi_agent import agents

ARM = load_p2(AGENTS_YAML)


def _run(
    tmp_path: Path, policies: dict[str, dbl.Policy], fake: FakeTools | None = None
) -> tuple[Any, dbl.WireDouble]:
    """One in-process run of the arm on ``FakeTools``, every turn through the gateway."""
    mp = pytest.MonkeyPatch()
    try:
        _install(mp, fake or FakeTools("B", "B"))
        double = dbl.WireDouble(policies)
        gateway = P2AgentGateway.for_config(ARM, client=double, log_dir=tmp_path)
        run = agents.AgentRun(_cfg(), responder=lambda role: gateway.complete)
        run.run()
        return run, double
    finally:
        mp.undo()


def _evidence(calls: list[int], values: dict[str, Any]) -> dict[str, Any]:
    return {"label": "none", "rule": "sensor", "calls": calls, "values": values, "units": {}}


def _last_result(wire: dbl.Wire) -> dict[str, Any]:
    return wire.results()[-1]


def _script(steps: list[Callable[[dbl.Wire], dbl.Act]]) -> dbl.Policy:
    """A policy that takes step ``n`` on the role's turn ``n``, then emits the minimal finding."""

    def policy(wire: dbl.Wire) -> dbl.Act:
        return steps[wire.turn](wire) if wire.turn < len(steps) else dbl.emit_minimal(wire)

    return policy


def _call(tool: str, make: Callable[[dbl.Wire], dict[str, Any]] | None = None) -> Any:
    return lambda wire: {"call": tool, "input": make(wire) if make else {}}


def _emit_citing(calls_values: Callable[[dbl.Wire], tuple[list[int], dict[str, Any]]]) -> Any:
    def step(wire: dbl.Wire) -> dbl.Act:
        finding = dbl.minimal_finding(wire)
        calls, values = calls_values(wire)
        finding["evidence"] = [_evidence(calls, values)]
        return {"emit": finding}

    return step


# ------------------------------------------------------------------ B7: the shown keys


def _params(wire: dbl.Wire) -> list[str]:
    return list(wire.brief["model"]["parameters"])[:2]


def _prediction(wire: dbl.Wire) -> int:
    """The latest simulate the role can see: its own, else a code step's."""
    own = [
        r["output"]["call_index"]
        for r in wire.results()
        if not r["error"] and "by_sensor" in (r["output"].get("result") or {})
    ]
    code = [e["call_index"] for e in wire.brief["projected_log"] if e["tool"] == "simulate"]
    return (own or code)[-1]


def _posterior(wire: dbl.Wire) -> int:
    return next(
        r["output"]["call_index"]
        for r in reversed(wire.results())
        if not r["error"] and "rhat" in (r["output"].get("result") or {})
    )


def _sensor(wire: dbl.Wire) -> str:
    return sorted(n for n, s in wire.brief["sensors"].items() if s["in_objective"])[0]


SMALL = {"n_trajectories": 2}
"""Small designs, so every call fits the role's grant on the fixture."""

EVERY_TOOL: dict[str, list[Any]] = {
    "data_quality": [
        _call("data_qc"),
        _call("simulate"),
        _call("residual_diag", lambda w: {"sensor": _sensor(w), "prediction": _prediction(w)}),
        _call("declared_background"),
    ],
    "influent": [_call("mass_balance"), _call("feed_loads"), _call("simulate")],
    "identifiability": [
        _call("describe_model"),
        _call("gsa_morris", lambda w: {"parameters": _params(w), **SMALL}),
        _call(
            "gsa_sobol",
            lambda w: {"parameters": _params(w)[:1], "n_samples": 4, "second_order": False},
        ),
        _call("fisher_info", lambda w: {"parameters": _params(w)}),
        _call(
            "profile_likelihood",
            lambda w: {
                "parameters": _params(w),
                "profile": _params(w)[0],
                "n_grid": 3,
                "n_starts": 1,
            },
        ),
    ],
    "calibration": [
        _call("fit_lsq", lambda w: {"parameters": _params(w)[:1], "max_nfev_per_start": 2}),
        _call("bayes_mcmc", lambda w: {"parameters": _params(w)[:1], "n_walkers": 4, "n_steps": 2}),
        _call("simulate"),
    ],
    "verification": [
        _call("simulate"),
        _call("validate", lambda w: {"prediction": _prediction(w)}),
    ],
}
"""Each role calls every registry tool it holds that returns a result to cite."""


def _shown_results(double: dbl.WireDouble) -> dict[str, dict[str, Any]]:
    """Every successful registry result sent back, by tool, read from the wire."""
    out: dict[str, dict[str, Any]] = {}
    for payload in double.seen:
        wire = dbl.Wire(payload)
        calls = {
            i.get("call_id"): i.get("name") for i in wire.items if i.get("type") == "function_call"
        }
        for r in wire.results():
            name = calls.get(r["call_id"])
            if not r["error"] and isinstance(r["output"], dict) and "citable" in r["output"]:
                out.setdefault(str(name), r["output"])
    return out


def _violations(response: dict[str, Any], names: frozenset[str]) -> list[str]:
    """How a shown result breaks B7: a citable key it does not show, or a value left unlisted."""
    shown = agents.shown_keys(response["result"], names)
    citable, not_citable = set(response["citable"]), set(response["not_citable"])
    out = [f"citable but not shown: {k}" for k in sorted(citable - shown)]
    out += [f"shown but neither: {k}" for k in sorted(shown - citable - not_citable)]
    out += [f"both: {k}" for k in sorted(citable & not_citable)]
    return out


@pytest.fixture(scope="module")
def every_tool(tmp_path_factory):
    run, double = _run(
        tmp_path_factory.mktemp("every"),
        {role: _script(steps) for role, steps in EVERY_TOOL.items()},
        # an envelope whose grants hold a profile's bound (n_grid x n_starts x the
        # fitter's ceiling), so every tool returns
        FakeTools("B", "B", evals=60000),
    )
    return run, double


def test_every_value_a_call_shows_is_citable_under_its_shown_name_or_listed(every_tool):
    run, double = every_tool
    shown = _shown_results(double)
    called = {
        "data_qc",
        "simulate",
        "residual_diag",
        "declared_background",
        "mass_balance",
        "feed_loads",
        "describe_model",
        "gsa_morris",
        "gsa_sobol",
        "fisher_info",
        "profile_likelihood",
        "fit_lsq",
        "bayes_mcmc",
        "validate",
    }
    assert called <= set(shown), sorted(called - set(shown))  # every tool returned
    for name, response in shown.items():
        assert _violations(response, run.ws.names) == [], name
    # the keys the smoke run's roles were refused under are the shown names now (B7)
    assert "drift_signal_to_noise" in shown["data_qc"]["citable"]
    assert "signal_to_noise" not in shown["data_qc"]["citable"]
    # (the fixture's residual_diag returns a subset of the real fields; the real tool's
    # trend_p_value is checked end to end in tests/test_p2_agents_reach.py)
    assert {"lag1_autocorrelation", "serially_structured"} <= set(shown["residual_diag"]["citable"])
    assert "informative_missingness" in shown["data_qc"]["citable"]


def test_every_code_step_output_is_citable_or_listed_too(every_tool):
    run, _ = every_tool
    code = [i for i, o in run.rec.origins.items() if o == "code" and i in run.rec.outputs]
    assert len(code) >= 10  # QC, the reference fit, the screen, MCMC, the residuals...
    for index in code:
        response = run.ws.stored({"call_index": index}, "calibration")
        assert response["origin"] == "code"
        assert _violations(response, run.ws.names) == [], (index, response["citable"])


def test_a_key_renamed_from_what_is_shown_is_caught(tmp_path, monkeypatch):
    """The control: the old, renamed key (``signal_to_noise``) breaks the check above."""
    real = agents.Recorder.produce

    def renamed(self, index, key, value, unit, sensor=None):
        key = {"drift_signal_to_noise": "signal_to_noise"}.get(key, key)
        return real(self, index, key, value, unit, sensor)

    monkeypatch.setattr(agents.Recorder, "produce", renamed)
    run, double = _run(tmp_path, {"data_quality": dbl.first_call_then("data_qc")})
    response = _shown_results(double)["data_qc"]
    assert "citable but not shown: signal_to_noise" in _violations(response, run.ws.names)


def test_a_renamed_key_is_refused_and_the_refusal_names_the_valid_keys(tmp_path):
    seen: list[str] = []

    def qc_value(wire: dbl.Wire, key: str) -> tuple[list[int], dict[str, Any]]:
        response = next(r["output"] for r in wire.results() if not r["error"])
        row = next(
            r for r in response["result"]["results"] if r["drift_signal_to_noise"] is not None
        )
        return [response["call_index"]], {key: row["drift_signal_to_noise"]}

    def after_refusal(wire: dbl.Wire) -> dbl.Act:
        last = _last_result(wire)
        assert last["error"]
        seen.append(str(last["output"]["error"]))
        return _emit_citing(lambda w: qc_value(w, "drift_signal_to_noise"))(wire)

    policy = _script(
        [
            _call("data_qc"),
            _emit_citing(lambda w: qc_value(w, "signal_to_noise")),  # the old, renamed key
            after_refusal,  # the control: the shown key
        ]
    )
    run, _ = _run(tmp_path, {"data_quality": policy})
    (refusal,) = seen
    assert "no cited call produced `signal_to_noise`" in refusal
    assert "produced: " in refusal and "drift_signal_to_noise" in refusal
    (item,) = run.findings["data_quality"].evidence
    assert set(item.values) == {"drift_signal_to_noise"}  # the shown key is accepted


def test_the_refusal_names_at_most_twenty_keys():
    rec = agents.Recorder()
    rec.actions.append({"call_index": 4, "name": "data_qc", "outcome": "ok"})
    for i in range(30):
        rec.produce(4, f"k{i:02d}", 1.0, "-")
    text = agents.unknown_key(rec, [4], "nope")
    assert text.startswith("no cited call produced `nope`; call 4 produced: k00, k01")
    assert "k19" in text and "k20" not in text and "and 10 more" in text
    # the control: a call with fewer keys is named in full
    rec.produce(5, "only", 1.0, "-")
    rec.actions.append({"call_index": 5, "name": "simulate", "outcome": "ok"})
    assert agents.unknown_key(rec, [5], "nope").endswith("call 5 produced: only")


# ------------------------------------------------------------------ B8: the code steps' outputs


def _code_entry(wire: dbl.Wire, tool: str, key: str) -> int:
    return next(
        e["call_index"]
        for e in wire.brief["projected_log"]
        if e["origin"] == "code" and e["tool"] == tool and key in e.get("citable", [])
    )


def _stored_value(wire: dbl.Wire, key: str) -> tuple[list[int], dict[str, Any]]:
    response = next(r["output"] for r in reversed(wire.results()) if not r["error"])
    value = response["result"]["standardised"][key]
    return [response["call_index"]], {key: value}


def test_a_code_step_value_fetched_with_stored_and_cited_is_accepted(tmp_path):
    fetched: list[dict[str, Any]] = []
    refusals: list[str] = []

    def fetch(wire: dbl.Wire) -> dbl.Act:
        return {
            "call": "stored",
            "input": {"call_index": _code_entry(wire, "residual_diag", "rmse_z")},
        }

    def wrong(wire: dbl.Wire) -> dbl.Act:
        fetched.append(_last_result(wire)["output"])
        calls, values = _stored_value(wire, "rmse_z")
        values = {"rmse_z": values["rmse_z"] * 1.5 + 1.0}  # not what the call produced
        return _emit_citing(lambda w: (calls, values))(wire)

    def right(wire: dbl.Wire) -> dbl.Act:
        refusals.append(str(_last_result(wire)["output"]["error"]))
        value = fetched[0]["result"]["standardised"]["rmse_z"]  # as the fetch showed it
        return _emit_citing(lambda w: ([fetched[0]["call_index"]], {"rmse_z": value}))(wire)

    run, _ = _run(tmp_path, {"calibration": _script([fetch, wrong, right])})
    (response,) = fetched
    assert response["origin"] == "code" and "rmse_z" in response["citable"]
    # the control: a cited value that does not match is refused
    (refusal,) = refusals
    assert "`rmse_z` = " in refusal and "is not what the cited calls produced" in refusal
    (item,) = run.findings["calibration"].evidence
    assert item.calls == [response["call_index"]] and set(item.values) == {"rmse_z"}
    assert run.rec.origins[response["call_index"]] == "code"


def test_without_the_copy_a_code_step_output_cannot_be_fetched(tmp_path, monkeypatch):
    """The control: with the copy (B8) undone, ``stored`` refuses the code step's index."""
    errors: list[str] = []
    index: list[int] = []

    def fetch(wire: dbl.Wire) -> dbl.Act:
        first = next(e for e in wire.brief["projected_log"] if e["tool"] == "residual_diag")
        index.append(first["call_index"])
        return {"call": "stored", "input": {"call_index": first["call_index"]}}

    def record(wire: dbl.Wire) -> dbl.Act:
        last = _last_result(wire)
        errors.append(str(last["output"]["error"]) if last["error"] else "")
        return dbl.emit_minimal(wire)

    monkeypatch.setattr(agents.Workspace, "import_code_outputs", lambda self, outputs: None)
    _run(tmp_path, {"calibration": _script([fetch, record])})
    assert errors == [f"refused: no stored output with call_index {index[0]}; have []"]


# ------------------------------------------------------------------ D2: a call with nothing to cite


def test_citing_a_call_with_nothing_citable_says_so(tmp_path):
    refusals: list[str] = []

    def index_of(wire: dbl.Wire, tool: str) -> int:
        return next(e["call_index"] for e in wire.brief["projected_log"] if e["tool"] == tool)

    def cite(wire: dbl.Wire) -> dbl.Act:
        calls = [index_of(wire, "describe_model"), index_of(wire, "simulate")]
        return _emit_citing(lambda w: (calls, {"defaults": 1.0}))(wire)

    def record(wire: dbl.Wire) -> dbl.Act:
        refusals.append(str(_last_result(wire)["output"]["error"]))
        return dbl.emit_minimal(wire)

    _run(tmp_path, {"calibration": _script([cite, record])})
    (refusal,) = refusals
    assert "no cited call produced `defaults`" in refusal
    # the code step's describe_model returned, and has nothing to cite: said so (D2)
    assert "(describe_model) has no citable value" in refusal
    # the control: the cited simulate does produce values, and the refusal names them
    assert "produced: mean_observed, mean_predicted, mean_z, rms_z" in refusal
