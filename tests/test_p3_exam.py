"""The real-data exam's ingestion and injected faults (``scripts/p3_bakeoff/exam.py``).

On a made-up record, so nothing here touches an exam value:

1. A window is a visible run in the detectors' contract: daily sensors as they are,
   laboratory channels once a week, assays where they exist and the declared constant
   where they do not, nothing flagged.
2. Each injected fault does what the layout says and nothing else: the pH ramp is the
   benchmark's sawtooth and is linear in its size; a stuck pH repeats, a stuck gas count
   reads zero and then gives the gas back; the gas scale multiplies from the onset; a
   deleted delivery removes at least the declared mass in whole days and no more days than
   needed; a relabelled feed moves mass between two labels and conserves it.
3. Control: a fault of size zero leaves the record exactly as it was.
"""

from __future__ import annotations

import numpy as np
import pytest

from scripts.p3_bakeoff import exam
from scripts.p3_bakeoff import exam_layout as layout


@pytest.fixture(scope="module")
def record():
    rng = np.random.default_rng(4)
    n = 300
    lab = np.where(rng.uniform(size=n) < 0.9, 4.0 + 0.2 * rng.normal(size=n), np.nan)
    fog = np.where(rng.uniform(size=n) < 0.6, 3e4 * np.exp(0.4 * rng.normal(size=n)), 0.0)
    return exam.Record(
        "made-up", "X", "B",
        sensors={"ph": 7.1 + 0.03 * rng.normal(size=n),
                 "gas_flow": 2500.0 + 200 * rng.normal(size=n), "alkalinity": lab},
        feeds={"fog": fog, "high_strength_waste": np.full(n, 1.5e4),
               "primary_sludge": np.full(n, 3e4)},
        solids={("primary_sludge", "ts"): np.where(np.arange(n) % 7 < 5, 0.04, np.nan)},
        constant={("fog", "ts"): 0.02, ("fog", "vs"): 0.95},
        units=dict(exam.UNITS))  # fmt: skip


@pytest.fixture()
def run(record):
    return exam.window(record, 40, 120)


def test_a_window_is_a_visible_run_in_the_detectors_contract(record, run):
    assert run.duration_days == 119.0 and run.tier == "B"
    assert np.array_equal(run.sensors["ph"].value, record.sensors["ph"][40:160])
    alk = run.sensors["alkalinity"]
    assert alk.t.tolist() == list(range(0, 120, 7))  # once a week
    for t, v in zip(alk.t, alk.value, strict=True):
        near = record.sensors["alkalinity"][40 + int(t) - exam.LAB_REACH : 40 + int(t) + 1]
        assert (np.isnan(v) and np.isnan(near).all()) or v == near[np.isfinite(near)][-1]
    t, _, v, _ = run.assays[("primary_sludge", "ts")]
    assert np.all(v == 0.04) and t.size == int(np.isfinite(record.solids["primary_sludge", "ts"]
                                                           [40:160]).sum())  # fmt: skip
    assert run.assays[("fog", "ts")][2].tolist() == [0.02] * 18  # the declared constant
    for s in run.sensors.values():
        assert not (s.flatlined.any() or s.fouled.any() or s.saturated.any())
    assert all(m.size == 120 for m in run.feed_log.values())


def test_the_ph_ramp_is_the_benchmarks_sawtooth(run):
    got = exam.inject(run, "ph_drift", 45, 1.0)
    diff = got.sensors["ph"].value - run.sensors["ph"].value
    assert not diff[:46].any()  # nothing up to and on the onset day
    assert diff[59] == pytest.approx(-0.01 * 14) and diff[60] == pytest.approx(0.0)  # reset
    assert diff[89] == pytest.approx(-0.01 * 29) and diff[90] == pytest.approx(0.0)
    half = exam.inject(run, "ph_drift", 45, 0.5).sensors["ph"].value - run.sensors["ph"].value
    assert half == pytest.approx(0.5 * diff)
    assert got.feed_log is run.feed_log  # nothing else moved


def test_a_stuck_reading_repeats_or_holds_the_count(run, record):
    got = exam.inject(run, "stuck_reading", 50, 1.0).sensors["ph"].value
    assert np.all(got[50:56] == run.sensors["ph"].value[49])
    assert np.array_equal(got[56:], run.sensors["ph"].value[56:])
    assert exam.stuck_duration(0.25) == 2 and exam.stuck_duration(2.0) == 12
    # without a pH probe the gas count stands still and then gives the gas back
    bare = exam.window(exam.Record("made-up", "Y", "A", {"gas_flow": record.sensors["gas_flow"]},
                                   {"cattle_slurry": np.full(300, 20.0)},
                                   units=dict(exam.UNITS)), 40, 60)  # fmt: skip
    flow = exam.inject(bare, "stuck_reading", 20, 1.0).sensors["gas_flow"].value
    before = bare.sensors["gas_flow"].value
    assert not flow[20:26].any()
    assert flow[26] == pytest.approx(before[20:27].sum())
    assert flow.sum() == pytest.approx(before.sum())  # the meter's total is unchanged


def test_the_gas_scale_and_the_two_log_faults(run):
    gas = exam.inject(run, "gas_meter_scale", 60, 1.0).sensors["gas_flow"].value
    ratio = gas / run.sensors["gas_flow"].value
    assert np.all(ratio[:60] == 1.0) and ratio[60:] == pytest.approx(1.08)
    assert exam.inject(run, "gas_meter_scale", 60, 2.0).sensors["gas_flow"].value[100] == (
        pytest.approx(1.16 * run.sensors["gas_flow"].value[100]))  # fmt: skip

    cut = exam.inject(run, "delivery_deleted", 50, 1.0)
    fog, was = cut.feed_log["fog"], run.feed_log["fog"]
    target = 3.0 * np.median(was[was > 0])
    gone = np.flatnonzero(fog != was)
    assert gone.min() >= 50 and (was - fog).sum() >= target
    assert (was - fog).sum() - was[gone.max()] < target  # not one delivery more than needed
    assert np.all(fog[gone] == 0.0)
    assert cut.feed_log["primary_sludge"] is run.feed_log["primary_sludge"]

    moved = exam.inject(run, "feed_relabelled", 50, 1.0)
    assert not moved.feed_log["fog"][50:110].any()
    assert np.array_equal(moved.feed_log["fog"][110:], run.feed_log["fog"][110:])
    total = sum(m.sum() for m in run.feed_log.values())
    assert sum(m.sum() for m in moved.feed_log.values()) == pytest.approx(total)
    late = exam.inject(run, "feed_relabelled", 70, 2.0)  # 120 days from day 70: cut at the end
    assert not late.feed_log["fog"][70:].any()


@pytest.mark.parametrize("fault", sorted(layout.FAULTS))
def test_a_fault_of_size_zero_changes_nothing(run, fault):
    got = exam.inject(run, fault, 50, 0.0)
    for name, s in run.sensors.items():
        assert np.array_equal(got.sensors[name].value, s.value, equal_nan=True), name
    for feed, mass in run.feed_log.items():
        assert np.array_equal(got.feed_log[feed], mass), feed
    # the control: size one does change the record
    changed = exam.inject(run, fault, 50, 1.0)
    assert any(not np.array_equal(changed.sensors[n].value, s.value, equal_nan=True)
               for n, s in run.sensors.items()) or any(
        not np.array_equal(changed.feed_log[f], m) for f, m in run.feed_log.items())  # fmt: skip
