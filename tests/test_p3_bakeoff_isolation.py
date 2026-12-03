"""Rule 1 for the P3 bake-off: a diagnoser cannot reach truth (``scripts/p3_bakeoff``).

Three checks, each with a negative control, so none passes by refusing everything:

1. **Statically**, the diagnoser-side modules import nothing that knows a run's scenario
   (``scenarios``, the run harness, the matrix, the job list, the generator, the scoring
   code) and spell no truth-store path. The same checker flags a module that does.
2. **At run time**, the loader reads a visible run directory and refuses the truth store of
   the same run, a directory under a truth store, and a run directory that hidden-truth
   files were copied into.
3. **By construction**, the diagnosers' output for a run is a function of its visible
   record alone: computed from a copy of the run with its truth store deleted and the
   directory renamed, it is identical. The control: the scoring-side index, which does
   name the scenario, is not readable through the loader.
"""

from __future__ import annotations

import ast
import json
import shutil
from pathlib import Path

import pytest

from scripts.p3_bakeoff import features, visible
from tests.conftest import REPO_ROOT

PACKAGE = REPO_ROOT / "scripts" / "p3_bakeoff"
DIAGNOSER_SIDE = ("visible", "contract", "series", "virtual_ph", "sawtooth", "balances",
                  "features", "fastsim", "twins", "twin_stats", "signatures",
                  "arbiter")  # fmt: skip
SCORING_SIDE = (
    "jobs",
    "generate",
    "run_features",
    "score",
    "report",
    "fastsim_report",
    "combiner",
    "final",
)

FORBIDDEN_IMPORTS = (
    "scenarios", "sim.run", "sim.faults", "sim.influent", "eval", "distinguish", "workflows",
    "tools", "scripts.p2_label_tests",
    *(f"scripts.p3_bakeoff.{m}" for m in SCORING_SIDE),
)  # fmt: skip
"""What a diagnoser-side module may not import: anything that names a scenario, generates a
run, holds a fault plan or a true influent, or scores."""

FORBIDDEN_STRINGS = ("truth_store", "index.jsonl", "faults.json", "parameters.json")

DECLARED_ONLY = {"twins": ("sim.influent",)}
"""The one exception, by module. A clean twin draws its own hidden quantities from the
declared feed catalogue and the generator's declared statistics, so ``twins`` imports
``sim.influent``'s loaders, mapping and fractionation draw. What stays barred there is the
generator's entry point, which is what produces a run's truth."""

FORBIDDEN_NAMES = ("generate_influent", "simulate_truth", "generate_run", "build_plan")


def reaches_truth(source: str, declared_only: tuple[str, ...] = ()) -> list[str]:
    """Every forbidden import or truth-path string of a module's source.

    ``declared_only`` lifts the import bar on the named packages; the generator's and the
    harness's entry points stay barred by name whatever is lifted.
    """
    found = []
    tree = ast.parse(source)
    refusals: set[int] = set()  # the loader's own refuse-lists name what they refuse
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and all(
            isinstance(t, ast.Name) and t.id.startswith("REFUSED_") for t in node.targets
        ):
            refusals |= {id(n) for n in ast.walk(node.value)}
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]
        for name in names:
            lifted = any(name == d or name.startswith(d + ".") for d in declared_only)
            if name.rsplit(".", 1)[-1] in FORBIDDEN_NAMES or (
                not lifted and any(name == f or name.startswith(f + ".") for f in FORBIDDEN_IMPORTS)
            ):
                found.append(f"import {name}")
        if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_NAMES:
            found.append(f"attribute {node.attr}")
        if id(node) in refusals:
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            is_doc = "\n" in node.value  # a docstring may name what the module must not read
            if not is_doc and any(s in node.value for s in FORBIDDEN_STRINGS):
                found.append(f"string {node.value!r}")
    return found


_A_DIAGNOSER_THAT_CHEATS = '''
"""A diagnoser that looks the answer up."""
from scenarios.schema import load_scenario
from scripts.p3_bakeoff.jobs import load
import sim.run.harness
def scores(run_dir):
    return open(run_dir.parent.parent / "truth_store" / run_dir.name / "faults.json").read()
'''

_A_DIAGNOSER_THAT_DOES_NOT = '''
"""A diagnoser that reads the record, and whose text mentions the truth it may not read."""
import numpy as np
from scripts.p3_bakeoff.visible import load_run
from sim.observation import load_observation_config
def scores(run):
    return {"sensor.level": float(np.nanmean(run.sensors["ph"].value))}
'''


def test_the_checker_flags_a_diagnoser_that_reaches_truth_and_passes_one_that_does_not():
    found = reaches_truth(_A_DIAGNOSER_THAT_CHEATS)
    assert any("scenarios" in f for f in found)
    assert any("jobs" in f for f in found)
    assert any("sim.run" in f for f in found)
    assert any("truth_store" in f for f in found)
    assert reaches_truth(_A_DIAGNOSER_THAT_DOES_NOT) == []  # the negative control


@pytest.mark.parametrize("module", DIAGNOSER_SIDE)
def test_no_diagnoser_side_module_reaches_truth(module):
    source = (PACKAGE / f"{module}.py").read_text(encoding="utf-8")
    assert reaches_truth(source, DECLARED_ONLY.get(module, ())) == []


def test_the_declared_only_exception_still_bars_the_generator():
    cheat = "from sim.influent import generate_influent\nimport sim.influent.generator as g\n"
    assert reaches_truth(cheat, ("sim.influent",)) == ["import sim.influent.generate_influent"]
    assert reaches_truth("import sim.influent\nx = sim.influent.generate_influent\n",
                         ("sim.influent",)) == ["attribute generate_influent"]  # fmt: skip
    # the control: the declared loaders pass under the exception and not without it
    ok = "from sim.influent import load_feed_fractionation\n"
    assert reaches_truth(ok, ("sim.influent",)) == []
    assert reaches_truth(ok) != []


def test_every_module_is_on_one_side():
    modules = {p.stem for p in PACKAGE.glob("*.py")} - {"__init__"}
    assert modules == set(DIAGNOSER_SIDE) | set(SCORING_SIDE)
    # the control: the scoring side does import what the diagnoser side may not
    assert reaches_truth((PACKAGE / "jobs.py").read_text(encoding="utf-8")) != []


@pytest.fixture(scope="module")
def store(tmp_path_factory) -> dict[str, Path]:
    """One generated run, with its truth store kept (the generator proper deletes it)."""
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run

    root = tmp_path_factory.mktemp("p3") / "runs"
    scenario = load_scenario(REPO_ROOT / "scenarios" / "S2-01.yaml").model_copy(
        update={"duration_days": 60.0}
    )
    art = generate_run(scenario, "B", plant=load_plant_config("B"), replicate=200,
                       runs_root=root)  # fmt: skip
    return {"run": art.paths.root, "truth": art.paths.truth}


def test_the_loader_reads_the_visible_run_and_refuses_the_truth_store(store, tmp_path):
    run = visible.load_run(store["run"])  # the negative control: the visible run loads
    assert run.plant == "B" and run.tier == "B" and "ph" in run.sensors
    assert store["truth"].is_dir() and (store["truth"] / "faults.json").is_file()
    with pytest.raises(visible.TruthReach):
        visible.load_run(store["truth"])
    with pytest.raises(visible.TruthReach):
        visible.load_run(store["truth"].parent)
    planted = tmp_path / "planted"
    shutil.copytree(store["run"], planted)
    visible.load_run(planted)  # a plain copy still loads
    shutil.copy(store["truth"] / "faults.json", planted / "faults.json")
    with pytest.raises(visible.TruthReach):
        visible.load_run(planted)


def test_the_visible_run_carries_no_path_scenario_or_seed(store):
    run = visible.load_run(store["run"])
    text = repr(run)
    assert str(store["run"]) not in text and store["run"].name not in text
    assert "S2-01" not in text and "ph_electrode_drift" not in text
    manifest = json.loads((store["run"] / "manifest.json").read_text())
    # what the redacted manifest does not expose, the loader cannot hand over: no
    # recalibration cadence, no scenario, no seeds, no fault layers
    for absent in ("recalibration_interval_d", "scenario_id", "seeds", "fault_layers", "level"):
        assert absent not in manifest
    assert not hasattr(run, "recalibration_interval_d")


def test_the_statistics_are_a_function_of_the_visible_record_alone(store, tmp_path):
    with_truth = features.compute_dir(store["run"])["statistics"]
    moved = tmp_path / "elsewhere" / "an_opaque_name"
    shutil.copytree(store["run"], moved)  # no truth store beside it, another name
    assert not (moved.parent.parent / "truth_store").exists()
    alone = features.compute_dir(moved)["statistics"]
    assert json.dumps(with_truth, sort_keys=True) == json.dumps(alone, sort_keys=True)
    assert with_truth  # the control: there are statistics to compare
    # and the answer is where the diagnoser is not: the truth store names the fault
    assert "ph_electrode_drift" in (store["truth"] / "faults.json").read_text()
