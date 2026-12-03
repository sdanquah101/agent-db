"""Clean twins and the signature decomposition (``oracle.py``, ``served.py``, ``signatures.py``).

One short clean Plant B run is generated; its visible record is the stage. The "runs" under
test are built on that record by the same code that builds a twin, with causes planted in
them, so what is planted is known without reading any truth:

The planted runs are built with the oracle backend (it is the closer copy of how a truth is
made); the decomposition is run on them with the fair backend and with the oracle.

1. a twin is a fresh digester on the run's own feed log: its record has the run's sensors
   and sampling, and the run's own gas follows its twins' mean;
2. **two causes at once**: a run with too little biomass at day 0 *and* a gas meter reading
   25 % high from day 30 has both families found, each at its own candidate and size.
   Control: the same run with neither planted has neither. (The step is planted large on
   purpose: this test is of the mechanism. The 8 % step of the scenario library is a
   question of power, and the bake-off's tables answer it.)
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

pytest.importorskip("numba")

from scripts.p3_bakeoff import oracle as twins
from scripts.p3_bakeoff import served, signatures, visible
from scripts.p3_bakeoff.series import n_days
from tests.conftest import REPO_ROOT

DAYS = 70.0


@pytest.fixture(scope="module")
def run(tmp_path_factory) -> visible.VisibleRun:
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run

    root = tmp_path_factory.mktemp("p3sig") / "runs"
    scenario = load_scenario(REPO_ROOT / "scenarios" / "S0-01.yaml").model_copy(
        update={"duration_days": DAYS}
    )
    art = generate_run(scenario, "B", plant=load_plant_config("B"), replicate=200,
                       runs_root=root)  # fmt: skip
    return visible.load_run(art.paths.root)


def _built(run: visible.VisibleRun, seed: int, biomass: float = 1.0,
           gas_scale: float = 1.0, from_day: float = 30.0) -> visible.VisibleRun:  # fmt: skip
    """A run on this feed log with known causes: a twin's draws, plus what is planted."""
    from sim.influent import sample_true_fractionations

    ctx = twins.context(run.plant)
    rng = np.random.default_rng(seed)
    n = n_days(run) - 1
    channels = twins.simulate_given(
        run,
        fractions=sample_true_fractionations(ctx.catalogue, ctx.feed_ids, seed).fractionations,
        volume_error=0.08,
        ts={feed: twins.solids(run, feed, ctx, rng, n) for feed in ctx.feed_ids},
        biomass=biomass,
    )
    sensors = twins.observe(run, channels, seed)
    gas = sensors["gas_flow"]
    factor = np.where(gas.t >= from_day, gas_scale, 1.0)
    sensors["gas_flow"] = dataclasses.replace(gas, value=gas.value * factor, raw=gas.raw * factor)
    return dataclasses.replace(run, sensors=sensors)


def test_a_twin_is_a_fresh_digester_on_the_runs_own_feed_log(run):
    a, b = twins.twin(run, 1), twins.twin(run, 2)
    assert set(a.sensors) == set(run.sensors) - set(twins.NOT_TWINNED)
    assert a.feed_log is run.feed_log and a.assays is run.assays
    for name in a.sensors:
        assert np.array_equal(a.sensors[name].t, run.sensors[name].t)
    assert not np.allclose(a.sensors["gas_flow"].raw, b.sensors["gas_flow"].raw, equal_nan=True)
    same = twins.twin(run, 1)  # rule 4: a seed is a twin
    assert np.array_equal(a.sensors["ph"].raw, same.sensors["ph"].raw, equal_nan=True)
    # the run's own gas follows its twins: the feed log is what they share
    mean = np.nanmean([twins.twin(run, s).sensors["gas_flow"].value for s in range(3, 11)], axis=0)
    ok = np.isfinite(mean) & np.isfinite(run.sensors["gas_flow"].value)
    assert np.corrcoef(mean[ok], run.sensors["gas_flow"].value[ok])[0, 1] > 0.7


@pytest.mark.parametrize("backend", [served, twins], ids=["fair", "oracle"])
def test_two_causes_at_once_are_both_found_and_neither_in_the_control(run, backend):
    plain = signatures.scores(_built(run, 11), backend, k=14)
    both = signatures.scores(_built(run, 11, biomass=0.25, gas_scale=1.25), backend, k=14)
    # the control first: nothing planted, nothing found
    assert plain["initial_state.sig_biomass"]["value"] < 3.0
    assert plain["sensor.sig_step:gas_flow"]["value"] < 3.0
    # too little biomass at day 0 ...
    assert both["initial_state.sig_biomass"]["value"] > 5.0
    assert both["initial_state.sig_biomass"]["coefficient"] > 0.0
    # ... and, at the same time, the meter step, at its own day and about its own size
    step = both["sensor.sig_step:gas_flow"]
    found = step["given"] if step.get("given") else step
    assert max(step["value"], found["value"]) > 3.0
    assert step["candidate"] in ("day 20", "day 30", "day 40")
    assert step["coefficient"] == pytest.approx(np.log(1.25), abs=0.12)
