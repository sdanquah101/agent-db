"""The information budget (``scripts/p3_bakeoff/budget.py``, evaluator-side).

1. A fault of zero magnitude gives exactly 0, on every number: a gas-meter scale of 1.0
   and a pH ramp of rate 0, read through the noise-free observer on real truth channels.
   Control: the benchmark's own magnitude does not.
2. A known step on one channel gives the analytic value: a scale of 1.08 from day 60 on
   a daily sensor of relative noise ``cv`` is ``0.08 / cv * sqrt(samples from day 60)``.
3. The noise-free fault arithmetic is the simulator's: with the same observation seed,
   ``sim.observation.observe`` with and without the fault differ by the same ramp, scale
   and stuck reading, up to the instrument noise riding on them.
4. The projection: a difference that is a nuisance direction projects to 0, one orthogonal
   to every direction keeps its length, and the range-weighted number sits between the
   two and reaches each end as the range goes wide or narrow.
5. The classes are the fixed ones.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

pytest.importorskip("numba")

from scripts.p3_bakeoff import budget
from sim.faults.plan import ObservationFaults
from sim.observation import TruthChannels, load_observation_config, observe


@pytest.fixture(scope="module")
def config():
    return load_observation_config()


@pytest.fixture(scope="module")
def channels(config):
    """Smooth, strictly positive truth channels for every sensor of tier C, 180 days."""
    t = np.arange(0.0, 180.0 + 1e-9, 0.25)
    names = {config.sensors[s].channel for s in config.tiers["C"].sensors} | {"vfa_total"}
    level = {"pH": 7.2, "temperature": 308.15, "ch4_fraction": 0.62}
    series = {n: level.get(n, 5.0) * (1.0 + 0.05 * np.sin(t / 9.0 + i))
              for i, n in enumerate(sorted(names))}  # fmt: skip
    return TruthChannels(t, series)


def _dprime(config, channels, tier, faults):
    blocks = budget.sensor_block(config, tier, channels, channels, 180.0, faults)
    return float(np.linalg.norm(np.concatenate(list(blocks.values()))))


def test_a_fault_of_zero_magnitude_is_exactly_zero(config, channels):
    nothing = ObservationFaults(scales={"gas_flow": (60.0, 1.0)}, ramps={"ph": (60.0, 0.0)})
    for tier in ("A", "B", "C"):
        assert _dprime(config, channels, tier, nothing) == 0.0
    # the control: the benchmark's own gas-meter scale is not zero
    assert _dprime(config, channels, "B", ObservationFaults(scales={"gas_flow": (60.0, 1.08)})) > 1


def test_a_known_step_on_one_channel_gives_the_analytic_value(config, channels):
    spec = config.sensors["gas_flow"]
    assert spec.noise.sd_abs == 0.0 and spec.sampling_interval_d == 1.0
    faults = ObservationFaults(scales={"gas_flow": (60.0, 1.08)})
    t, _ = budget.read_sensor(spec, channels, 180.0)
    expected = 0.08 / spec.noise.cv * math.sqrt(int((t >= 60.0).sum()))
    assert _dprime(config, channels, "B", faults) == pytest.approx(expected, rel=1e-12)
    # only that sensor carries it
    blocks = budget.sensor_block(config, "B", channels, channels, 180.0, faults)
    assert all(not v.any() for k, v in blocks.items() if k != "gas_flow")
    # and an additive step: a pH offset of 0.1 on a sensor of absolute noise sd_abs
    ph = config.sensors["ph"]
    assert ph.noise.cv == 0.0
    moved = TruthChannels(channels.t, {n: channels[n] + (0.1 if n == "pH" else 0.0)
                                       for n in channels.names})  # fmt: skip
    got = budget.sensor_block(config, "A", channels, moved, 180.0)["ph"]
    assert np.linalg.norm(got) == pytest.approx(0.1 / ph.noise.sd_abs * math.sqrt(got.size))


@pytest.mark.parametrize("faults", [
    ObservationFaults(ramps={"ph": (40.0, 0.004)}),
    ObservationFaults(scales={"gas_flow": (60.0, 1.08)}),
    ObservationFaults(flatlines={"ch4_fraction": (90.0, 104.0)}),
])  # fmt: skip
def test_the_noise_free_fault_arithmetic_is_the_simulators(config, channels, faults):
    name = next(iter({**faults.ramps, **faults.scales, **faults.flatlines}))
    spec, tier = config.sensors[name], config.tiers["B"]
    with_f = observe(channels, config, "B", seed=5, faults=faults)[name]
    without = observe(channels, config, "B", seed=5)[name]
    ok = ~(with_f.missing | without.missing)
    seen = (with_f.value - without.value)[ok]
    _, base = budget.read_sensor(spec, channels, 180.0)
    _, moved = budget.read_sensor(spec, channels, 180.0, faults, tier.recalibration_interval_d)
    mine = (moved - base)[ok]
    assert np.abs(mine).max() > 0
    if faults.flatlines:
        # a stuck reading holds a noisy value, so only where and when is comparable
        onset, end = faults.flatlines[name]
        inside = (with_f.sample_t >= onset) & (with_f.sample_t < end)
        assert with_f.flatlined[inside & ~with_f.missing].all()
        assert not (moved - base)[~inside].any()
        return
    # the simulator's difference is mine times (1 + cv z): equal to within the noise on it
    noise = spec.noise.cv * 5.0 * np.abs(mine) + 1e-12
    assert np.all(np.abs(seen - mine) <= noise)
    assert np.array_equal(seen == 0.0, mine == 0.0)


def test_the_projection_removes_a_nuisance_direction_and_nothing_else():
    rng = np.random.default_rng(3)
    s = rng.normal(size=(200, 6))
    inside = s @ rng.normal(size=6)
    assert budget.projected(inside, s) == pytest.approx(0.0, abs=1e-9)
    q, _ = np.linalg.qr(np.column_stack([s, rng.normal(size=200)]))
    outside = 7.0 * q[:, -1]  # orthogonal to every column of s
    assert budget.projected(outside, s) == pytest.approx(7.0)
    assert budget.projected(inside + outside, s) == pytest.approx(7.0)
    # the control: with no directions nothing is removed
    assert budget.projected(inside, np.zeros((200, 0))) == pytest.approx(np.linalg.norm(inside))
    # range-weighted: between the two, and each end is reached
    full = float(np.linalg.norm(inside + outside))
    mid = budget.weighted(inside + outside, s, np.full(6, 0.05))
    assert 7.0 < mid < full
    assert budget.weighted(inside + outside, s, np.full(6, 1e6)) == pytest.approx(7.0, rel=1e-6)
    assert budget.weighted(inside + outside, s, np.full(6, 1e-9)) == pytest.approx(full)


def test_the_classes_are_the_fixed_ones():
    assert [budget.classify(v) for v in (0.0, 1.99, 2.0, 3.99, 4.0, 40.0)] == [
        "erased", "erased", "borderline", "borderline", "nameable", "nameable"]  # fmt: skip
    assert budget.dprime(np.zeros(5), np.ones(5)) == 0.0
    assert budget.dprime(np.array([3.0, 4.0]), np.array([1.0, 1.0])) == pytest.approx(5.0)


def test_the_located_dprime_names_the_channel_and_the_days_it_was_put_in(config):
    """A difference placed on gas flow on days 90 to 92, with no nuisance to project."""
    from sim.observation import sample_times

    sizes = [sample_times(config.sensors[s].sampling_interval_d, 180.0).size
             for s in config.tiers["B"].sensors]  # fmt: skip
    at = dict(zip(config.tiers["B"].sensors, np.cumsum([0, *sizes[:-1]]), strict=True))
    delta = np.zeros(sum(sizes) + 5)  # five feed-assay samples at the end
    delta[at["gas_flow"] + 90 : at["gas_flow"] + 93] = (3.0, 4.0, 3.0)
    delta[at["ph"] + 10] = 1.0
    arrays = {"delta_B": delta, "directions_B": np.zeros((delta.size, 0))}
    got = budget.located({}, arrays, "B", config, 180.0)
    assert got["share"]["gas_flow"] == pytest.approx(34.0 / 35.0)
    assert got["share"]["ph"] == pytest.approx(1.0 / 35.0)
    assert (got["first_day"], got["last_day"]) == (90, 91)  # 9 + 16 of 35 is over half
    # the control: move it to the assay block and no sensor or day holds it
    late = np.zeros_like(delta)
    late[-2] = 5.0
    moved = budget.located({}, {**arrays, "delta_B": late}, "B", config, 180.0)
    assert moved["share"]["feed_assays"] == pytest.approx(1.0)
    assert moved["share"]["gas_flow"] == 0.0
