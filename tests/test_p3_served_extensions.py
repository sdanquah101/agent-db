"""The served-extension set the P3 driver rebuilds equals the set the registry serves.

The fair twins (``scripts/p3_bakeoff/served.py``) are configured to the fitted model the
registry serves, extensions included. The registry's privileged side takes that set from
the run's truth store; the bake-off deletes each truth store unread, so its scoring driver
rebuilds the set from the job's scenario (``run_features.served_extensions``). This test
generates runs with their truth stores, opens the registry on the privileged side (the
only reader of the truth store here; no diagnoser module is involved) and compares.

Control: on a Level-6 run that omits an extension, the set rebuilt *without* the job's
faults is not the registry's, so the comparison is able to fail.
"""

from __future__ import annotations

import pytest

from scenarios.schema import load_scenario
from scripts.p3_bakeoff.run_features import OMITS, served_extensions
from sim.plants import load_plant_config
from sim.run.harness import generate_run
from tests.conftest import REPO_ROOT
from tools import open_registry

SCENARIOS = REPO_ROOT / "scenarios"
SHORT_DAYS = 30.0
CASES = (("S0-01", "C"), ("S6-01", "A"), ("S6-02", "C"), ("S6-02", "B"), ("S6-03", "B"))


def _short(scenario_id: str):
    scenario = load_scenario(SCENARIOS / f"{scenario_id}.yaml")
    faults = tuple(
        f.model_copy(update={"onset_day": min(f.onset_day, SHORT_DAYS / 2)})
        for f in scenario.faults
    )
    return scenario.model_copy(update={"duration_days": SHORT_DAYS, "faults": faults})


def _job(scenario, plant: str) -> dict:
    """The part of a bake-off index entry the driver reads (``generate.py``)."""
    return {"plant": plant, "faults": [f.model_dump(mode="json") for f in scenario.faults]}


@pytest.mark.parametrize(("scenario_id", "plant"), CASES)
def test_the_rebuilt_set_is_the_set_the_registry_serves(scenario_id, plant, tmp_path):
    scenario = _short(scenario_id)
    run = generate_run(scenario, "B", plant=load_plant_config(plant), runs_root=tmp_path / "runs")
    registry = open_registry(run.run_id, runs_root=tmp_path / "runs", scenario=scenario)
    served = registry._models["adm1_fitted"].extensions
    assert served_extensions(_job(scenario, plant)) == tuple(served)

    omitted = [OMITS[f.type.value] for f in scenario.faults if f.type.value in OMITS]
    declared = tuple(load_plant_config(plant).truth_model.extensions)
    if any(name in declared for name in omitted):
        # control: forget the job's faults and the rebuilt set is no longer the registry's
        assert served_extensions({"plant": plant, "faults": []}) != tuple(served)
    else:
        assert tuple(served) == declared


def test_the_omission_map_names_every_fault_that_removes_an_extension():
    """A new ``omitted_*`` fault type must be added to the driver's map, or this fails."""
    from scenarios.schema import FaultType

    removing = {t.value for t in FaultType if t.value.startswith("omitted_")}
    assert removing == set(OMITS)
    assert not removing & {"imperfect_mixing"}  # control: mixing removes no extension
