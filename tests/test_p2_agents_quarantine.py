"""The quarantine as a mask: its floor, scope and objective floor (the redesign's §8 PR 3, B9).

The lead's ruling of 2026-11-30 was "merge 58". The third PR of the rebuild changes how a
role's ``set_sensor_status`` quarantine acts:

* **A mask, not a write.** The workspace's series keep their values. Fits, the objective and
  the diagnostics read through the roles' mask.
* **The floor.** A quarantine that would leave a sensor fewer than 4 samples in the
  calibration window (``residual_diag``'s own minimum) is refused. A whole sensor is dropped
  with ``status: excluded``, never by quarantining the whole window.
* **The scope.** ``inspect_record``, ``data_qc`` and ``residual_diag`` may read the observed
  record with ``raw: true``. The argument is kept in the call's record and in the projected
  log, so it is recorded as such.
* **The objective floor.** One objective sensor with a hold-out sample always stays in the
  objective, so ``validate`` can run.
* **The undo.** ``reset: true`` lifts the sensor's mask, and the lift is logged as a reversal.

Every test drives the arm through the real :class:`tools.p2_live.P2AgentGateway` to
:class:`tests.p2_model_double.WireDouble`, whose policies read only the request as sent.
Each test has its control. Offline throughout. **No test here stubs**
``evidence.admit_agent``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np

from tests import p2_model_double as dbl
from tests.p2_support import FakeTools
from tests.test_p2_agents_citations import _prediction, _run, _script

SENSOR = "ph"
"""An objective sensor of the fixture (plant B, tier B): one sample a day, days 0 to 199."""


def _status(sensor: str, **extra: Any) -> Callable[[dbl.Wire], dbl.Act]:
    """``set_sensor_status`` keeping ``sensor`` ok and in the objective, with ``extra``."""

    def step(wire: dbl.Wire) -> dbl.Act:
        inp = {"sensor": sensor, "status": "ok", "in_objective": True, "reason": "test"}
        return {"call": "set_sensor_status", "input": {**inp, **extra}}

    return step


def _recording(
    into: list[dict[str, Any]], then: Callable[[dbl.Wire], dbl.Act]
) -> Callable[[dbl.Wire], dbl.Act]:
    """Keep the previous turn's result as the wire returned it, then take ``then``."""

    def step(wire: dbl.Wire) -> dbl.Act:
        into.append(wire.results()[-1])
        return then(wire)

    return step


def _residual(sensor: str, **extra: Any) -> Callable[[dbl.Wire], dbl.Act]:
    def step(wire: dbl.Wire) -> dbl.Act:
        inp = {"sensor": sensor, "prediction": _prediction(wire), **extra}
        return {"call": "residual_diag", "input": inp}

    return step


def _done(into: list[dict[str, Any]]) -> Callable[[dbl.Wire], dbl.Act]:
    return _recording(into, dbl.emit_minimal)


def _window(wire: dbl.Wire) -> list[float]:
    """The calibration window, as the brief sends it."""
    return [float(x) for x in wire.brief["calibration_window"]]


# ------------------------------------------------------------------ the floor


def test_a_whole_window_quarantine_is_refused_and_a_short_one_is_accepted(tmp_path):
    seen: list[dict[str, Any]] = []
    policy = _script(
        [
            # the smoke run's quarantine: the whole calibration window
            lambda w: _status(SENSOR, quarantine=[_window(w)])(w),
            # 4 samples left (days 146 to 149): the floor itself, accepted
            _recording(seen, lambda w: _status(SENSOR, quarantine=[[0.0, 146.0]])(w)),
            # one more sample: 3 left, refused
            _recording(seen, lambda w: _status(SENSOR, quarantine=[[146.0, 147.0]])(w)),
            # the control: a 2-day window from a reset, accepted
            _recording(seen, lambda w: _status(SENSOR, reset=True, quarantine=[[40.0, 42.0]])(w)),
            _recording(seen, lambda w: {"call": "simulate", "input": {}}),
            # and a later residual_diag on that sensor still runs
            _recording(seen, _residual(SENSOR)),
            _done(seen),
        ]
    )
    run, _ = _run(tmp_path, {"data_quality": policy})
    whole, at_floor, below, short, _sim, residual = seen
    for refused in (whole, below):
        assert refused["error"]
        text = str(refused["output"]["error"])
        assert "fewer than 4" in text and "residual_diag's minimum" in text
        assert "set its status to excluded" in text
    assert "leave ph 0 sample(s)" in str(whole["output"]["error"])
    assert "leave ph 3 sample(s)" in str(below["output"]["error"])
    # the controls: the floor itself, and a 2-day window, are accepted
    assert not at_floor["error"]
    assert at_floor["output"]["calibration_samples_left"] == 4
    assert not short["error"]
    assert short["output"]["quarantined_windows"] == [[40.0, 42.0]]
    assert short["output"]["calibration_samples_left"] == 148
    assert not residual["error"]
    assert residual["output"]["result"]["standardised"]["n"] == 148  # read through the mask
    assert residual["output"]["result"]["raw"] is False
    assert run.ws.masks == {SENSOR: [(40.0, 42.0)]}


# ------------------------------------------------------------------ a mask, not a write


def test_a_quarantine_is_a_mask_the_series_is_unchanged_and_the_fit_reads_through_it(tmp_path):
    fake = FakeTools("B", "B")
    observed = np.asarray(fake.run.sensors()["sensors"][SENSOR]["value"], dtype=float)
    seen: list[dict[str, Any]] = []
    inspect = {"what": "sensor", "name": SENSOR, "start_d": 20.0, "end_d": 30.0}
    dq = _script(
        [
            _status(SENSOR, quarantine=[[20.0, 30.0]]),
            _recording(seen, lambda w: {"call": "inspect_record", "input": inspect}),
            _recording(
                seen, lambda w: {"call": "inspect_record", "input": {**inspect, "raw": True}}
            ),
            _recording(seen, lambda w: {"call": "simulate", "input": {}}),
            _recording(seen, _residual(SENSOR, raw=True)),
            _done(seen),
        ]
    )
    fit = _script(
        [
            lambda w: {
                "call": "fit_lsq",
                "input": {
                    "parameters": list(w.brief["model"]["parameters"])[:1],
                    "max_nfev_per_start": 2,
                },
            }
        ]
    )
    run, _ = _run(tmp_path, {"data_quality": dq, "calibration": fit}, fake)
    status, masked, raw, _sim, residual = seen
    assert not status["error"] and status["output"]["quarantined_windows"] == [[20.0, 30.0]]
    # the shared series is unchanged: a raw read equals the observation...
    assert raw["output"]["raw"] is True
    np.testing.assert_allclose(raw["output"]["value"], observed[20:30], rtol=1e-4)
    s = run.ws.series[SENSOR]
    np.testing.assert_array_equal(s.raw, observed)
    np.testing.assert_array_equal(s.value, observed)  # the code steps quarantined nothing here
    # ...and the read through the mask has the window missing
    assert masked["output"]["raw"] is False and masked["output"]["value"] == [None] * 10
    # a diagnostic asked for the record, and it is recorded as such
    assert residual["output"]["result"]["raw"] is True
    assert residual["output"]["result"]["standardised"]["n"] == 150
    assert run.ws.args_by_index[residual["output"]["call_index"]]["raw"] is True

    # the fit reads through the mask...
    def fit_data(args: dict[str, Any]) -> np.ndarray:
        (ph,) = [d for d in args["data"] if d["output"] == s.channel]
        t, v = np.asarray(ph["t"]), np.asarray(ph["value"], dtype=float)
        return v[(t >= 20.0) & (t < 30.0)]

    fits = [args for name, args in fake.calls if name == "fit_lsq"]
    reference, role_fit = fits[0], fits[-1]
    assert len(fits) >= 2
    assert np.isnan(fit_data(role_fit)).all()
    # the control: the code steps' reference fit, before the quarantine, read those days
    assert np.isfinite(fit_data(reference)).all()


# ------------------------------------------------------------------ the objective floor


def _out_of_objective(sensor: str) -> Callable[[dbl.Wire], dbl.Act]:
    def step(wire: dbl.Wire) -> dbl.Act:
        inp = {"sensor": sensor, "status": "ok", "in_objective": False, "reason": "test"}
        return {"call": "set_sensor_status", "input": inp}

    return step


def test_setting_every_hold_out_sensor_out_of_the_objective_is_refused(tmp_path):
    seen: list[dict[str, Any]] = []
    holder: list[list[str]] = []

    def objective(wire: dbl.Wire) -> list[str]:
        if not holder:
            holder.append(sorted(n for n, s in wire.brief["sensors"].items() if s["in_objective"]))
        return holder[0]

    steps: list[Callable[[dbl.Wire], dbl.Act]] = [lambda w: _out_of_objective(objective(w)[0])(w)]
    for i in range(1, 7):  # the fixture's objective holds seven sensors
        steps.append(_recording(seen, lambda w, i=i: _out_of_objective(objective(w)[i])(w)))
    steps.append(_done(seen))
    validated: list[dict[str, Any]] = []
    verify = _script(
        [
            lambda w: {"call": "validate", "input": {"prediction": _prediction(w)}},
            _done(validated),
        ]
    )
    run, _ = _run(tmp_path, {"data_quality": _script(steps), "verification": verify})
    assert len(holder[0]) == 7
    *all_but_one, last = seen
    # the control: all but one set out of the objective, accepted
    assert [r["error"] for r in all_but_one] == [False] * 6
    assert all_but_one[-1]["output"]["objective_now"] == [holder[0][-1]]
    assert last["error"]
    assert "no objective sensor with a hold-out sample" in str(last["output"]["error"])
    assert run.ws.holdout_objective() == [holder[0][-1]]
    # so validate still runs
    (result,) = validated
    assert not result["error"]


# ------------------------------------------------------------------ the undo


def test_a_reset_lifts_the_mask_and_is_logged_as_a_reversal(tmp_path):
    seen: list[dict[str, Any]] = []
    policy = _script(
        [
            _status(SENSOR, quarantine=[[20.0, 30.0]]),
            _recording(seen, lambda w: {"call": "simulate", "input": {}}),
            _recording(seen, _residual(SENSOR)),
            # the control: without reset, a second quarantine adds to the mask
            _recording(seen, _status(SENSOR, quarantine=[[60.0, 62.0]])),
            _recording(seen, _residual(SENSOR)),
            _recording(seen, _status(SENSOR, reset=True)),
            _recording(seen, _residual(SENSOR)),
            _done(seen),
        ]
    )
    run, _ = _run(tmp_path, {"data_quality": policy})
    first, _sim, masked, added, masked_more, reset, lifted = seen
    assert first["output"]["quarantined_windows"] == [[20.0, 30.0]]
    assert masked["output"]["result"]["standardised"]["n"] == 140
    assert added["output"]["quarantined_windows"] == [[20.0, 30.0], [60.0, 62.0]]
    assert masked_more["output"]["result"]["standardised"]["n"] == 138
    assert not reset["error"]
    assert reset["output"]["lifted"] == [[20.0, 30.0], [60.0, 62.0]]
    assert reset["output"]["quarantined_windows"] == []
    assert lifted["output"]["result"]["standardised"]["n"] == 150
    assert run.ws.masks == {}
    assert run.ws.reversals == [
        {"sensor": SENSOR, "lifted": [[20.0, 30.0], [60.0, 62.0]], "role": "data_quality"}
    ]
    logged = [m for m in run.base.log.messages if m.step == "set_sensor_status.reversal"]
    assert [m.body for m in logged] == [{"sensor": SENSOR, "lifted": [[20.0, 30.0], [60.0, 62.0]]}]
    assert logged[0].from_role == "data_quality"
