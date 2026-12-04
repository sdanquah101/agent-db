"""The fair backend (``scripts/p3_bakeoff/served.py``) against the registry's fitted model.

1. With nothing drawn, the stand-in configured to the fitted model reproduces the
   registry's own ``simulate`` (``tools.fitted.FittedADM1.evaluate`` at the default
   parameters) on every channel. Control: with a 10 % volume error it does not.
2. A fair twin's draws stay inside what is declared: the volume error inside the plant
   contract's range, the fractionation a composition summing to one about the catalogue's,
   the solids equal to the run's own assays on assayed days. Its record has the run's
   sampling and gaps and none of the instrument flags a workflow is not told the model of.
3. The served model lacks what the registry says it lacks: a run served without
   precipitation gives a different alkalinity than one served with it.
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

pytest.importorskip("numba")

from scripts.p3_bakeoff import served, visible
from tests.conftest import REPO_ROOT

CHANNELS = ("q_gas_stp_dry", "pH", "ch4_fraction", "alkalinity_total", "vfa_titrimetric", "tan",
            "cod_total")  # fmt: skip


@pytest.fixture(scope="module")
def run(tmp_path_factory) -> visible.VisibleRun:
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run

    root = tmp_path_factory.mktemp("p3served") / "runs"
    scenario = load_scenario(REPO_ROOT / "scenarios" / "S0-01.yaml").model_copy(
        update={"duration_days": 40.0}
    )
    art = generate_run(scenario, "B", plant=load_plant_config("B"), replicate=200, runs_root=root)
    return visible.load_run(art.paths.root)


def _gap(a, b):
    return max(float(np.max(np.abs(np.asarray(b[c]) - np.asarray(a[c])) / np.abs(a[c])))
               for c in CHANNELS)  # fmt: skip


def test_the_stand_in_reproduces_the_registrys_simulate(run):
    fm = served.model_of(run)
    reference = fm.evaluate(np.ones(len(fm.parameter_names)))
    assert fm.last_status()[0]
    catalogue = {f: fm._specs[f].fractionation for f in fm._feed_ids}
    mine = served.channels(run, fractions=catalogue, rtol=1e-3)
    assert _gap(reference, mine) < 5e-3
    # the control: the same model with a tenth more volume is not the registry's
    assert _gap(reference, served.channels(run, fractions=catalogue, volume_error=0.1)) > 5e-3


def test_a_fair_twin_draws_only_inside_what_is_declared(run):
    fm = served.model_of(run)
    hav = fm.plant.hidden_active_volume
    for seed in range(8):
        d = served.draw(run, seed)
        assert hav.error_min <= abs(d["volume_error"]) <= hav.error_max
        for feed, frac in d["fractions"].items():
            parts = frac.model_dump()
            assert sum(parts.values()) == pytest.approx(1.0)
            zero = [k for k, v in fm._specs[feed].fractionation.model_dump().items() if v == 0.0]
            assert all(parts[k] == 0.0 for k in zero)
    t, _report, value, _unit = run.assays[("primary_sludge", "ts")]
    drawn = served.draw(run, 3)["ts"]["primary_sludge"]
    day = t.astype(int)[t < drawn.size]
    assert np.allclose(drawn[day], value[: day.size])  # an assayed day is its assay
    twin = served.twin(run, 3)
    for name, s in twin.sensors.items():
        assert np.array_equal(s.t, run.sensors[name].t)
        assert np.array_equal(np.isnan(s.value), np.isnan(run.sensors[name].value))
        assert not (s.flatlined.any() or s.fouled.any() or s.saturated.any())
    assert not np.array_equal(served.twin(run, 4).sensors["ph"].value, twin.sensors["ph"].value)


def test_the_served_model_lacks_what_the_registry_says_it_lacks(run):
    full = served.model_of(run).extensions
    assert "precipitation" in full  # nobody said: the contract's declared set
    without = dataclasses.replace(
        run, served_extensions=tuple(e for e in full if e != "precipitation")
    )
    assert served.model_of(without).extensions == tuple(e for e in full if e != "precipitation")
    cat = served.nominal(run)["fractions"]
    a = served.channels(run, fractions=cat)["alkalinity_total"]
    b = served.channels(without, fractions=cat)["alkalinity_total"]
    shift = float(np.max(np.abs(np.asarray(b) / np.asarray(a) - 1.0)))
    # it differs, and by well under the alkalinity titration's declared 5 %: a diagnoser
    # told that precipitation is missing still cannot see it in this record
    assert 1e-3 < shift < 0.02
