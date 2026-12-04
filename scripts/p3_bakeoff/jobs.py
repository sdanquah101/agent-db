"""Scoring side: the bake-off's jobs, their seeds and the held-out variants.

A job is one (scenario, plant, replicate[, variant]); it generates every tier of the plant
from one truth integration (a tier is a mask, §6.4). Replicates 200-239 are development,
300-339 the final test (the builder's power study uses 10-60). The truth label of a job
comes from its scenario file only.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]

CLEAN = ("S0-01", "S1-01")
FAULTED = (
    "S2-01", "S2-02", "S2-03", "S3-01", "S3-02", "S3-03",
    "S4-01", "S4-02", "S5-02", "S6-02", "S6-03", "S8-01",
)  # fmt: skip
"""The single-fault rows the launch names; never S7 and never an H4 run."""

PLANTS = ("B", "C")
TIERS = ("A", "B", "C")
CELLS = (("B", "B"), ("C", "B"), ("B", "C"), ("B", "A"))
"""The cells scored, in the launch's order."""

SETS = {
    "dev": range(200, 240),
    "final": range(300, 340),
    "variant": range(300, 320),
    "final2": range(340, 380),
}
"""Replicates per set. The variant set reuses final-test replicates on altered faults.
``final2`` is the second final test (the coordinator's ruling of 2026-12-03): the seeds
anything tuned after the first final test is scored on."""

TRUTH_TO_LABEL = {"state": "initial_state"}

VARIANTS: dict[str, dict[str, Any]] = {
    # variant id -> (base scenario, the fault fields changed); onsets and sizes the
    # development set never shows. Each stays inside sim/faults' declared ranges.
    "S2-01v": {"base": "S2-01", "onset_day": 80.0, "magnitude": 0.006},
    "S2-02v": {"base": "S2-02", "onset_day": 130.0, "duration_days": 4.0},
    "S2-03v": {"base": "S2-03", "onset_day": 100.0, "magnitude": 0.94},
    "S3-01v": {"base": "S3-01", "onset_day": 90.0, "duration_days": 40.0},
    "S3-02v": {"base": "S3-02", "onset_day": 50.0, "magnitude": 2.0},
    "S3-03v": {"base": "S3-03", "onset_day": 60.0, "magnitude": -0.20, "duration_days": 100.0},
    "S4-01v": {"base": "S4-01", "magnitude": 0.5},
    "S5-02v": {"base": "S5-02", "onset_day": 90.0, "magnitude": 0.75},
    "S6-03v": {"base": "S6-03", "magnitude": 0.20},
}
"""Held-out variants: built in memory with ``model_copy``; ``scenarios/`` is not edited."""


@dataclass(frozen=True)
class Job:
    """One generation job."""

    scenario: str
    plant: str
    replicate: int
    set: str

    @property
    def name(self) -> str:
        return f"{self.scenario}-{self.plant}-r{self.replicate}"

    @property
    def base(self) -> str:
        return VARIANTS[self.scenario]["base"] if self.scenario in VARIANTS else self.scenario


def load(job: Job) -> Any:
    """The job's scenario object, re-timed to the plant; a variant is altered in memory."""
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.matrix import at_plant_horizon

    plant = load_plant_config(job.plant)
    scenario = at_plant_horizon(load_scenario(REPO / "scenarios" / f"{job.base}.yaml"), plant)
    if job.scenario in VARIANTS:
        change = {k: v for k, v in VARIANTS[job.scenario].items() if k != "base"}
        first, *rest = scenario.faults
        scenario = scenario.model_copy(update={"faults": (first.model_copy(update=change), *rest)})
    return scenario, plant


def jobs(which: str, plants: tuple[str, ...] = PLANTS) -> list[Job]:
    """Every job of a set, plant by plant, replicate by replicate, clean first."""
    ids = tuple(VARIANTS) if which == "variant" else (*CLEAN, *FAULTED)
    return [Job(s, p, r, which) for p in plants for r in SETS[which] for s in ids]
