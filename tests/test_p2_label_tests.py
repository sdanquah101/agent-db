"""The power study's calibration and statistics (``scripts/p2_label_tests.py``), offline.

The study itself runs generated cells for hours; these tests check its arithmetic on
synthetic statistics, each with a control: the run-level threshold lets at most one clean run
raise a label (C1); a faulted run beyond every clean value raises its label and one inside
does not; the isolated-channel statistic ignores a channel with no coupled channel observed
(D1); the jobs are fresh seeds of single-fault scenarios only, never S7 or H4.
"""

from __future__ import annotations

import numpy as np
import pytest

from scripts import p2_label_tests as plt


def _run(**values: float) -> dict[str, float | None]:
    run: dict[str, float | None] = dict.fromkeys(plt.STATISTICS, 0.0)
    run.update(values)
    return run


def _clean(n: int, seed: int = 1) -> list[dict[str, float | None]]:
    rng = np.random.default_rng(seed)
    return [{s: float(rng.normal()) for s in plt.STATISTICS} for _ in range(n)]


def test_the_clean_rank_p_value():
    assert plt.clean_rank_p(5.0, [1.0, 2.0, 3.0]) == 1 / 4  # beyond every clean value
    assert plt.clean_rank_p(0.0, [1.0, 2.0, 3.0]) == 1.0  # the control: below them all
    assert plt.clean_rank_p(2.0, [1.0, 2.0, 3.0]) == 3 / 4  # ties count against the run
    assert plt.clean_rank_p(None, [1.0]) is None and plt.clean_rank_p(1.0, []) is None


@pytest.mark.parametrize("n", [10, 40])
def test_at_most_one_clean_run_raises_any_label(n):
    clean = _clean(n)
    cal = plt.calibrate(clean)
    raised = [plt.raised(c, clean, cal["threshold"], exclude=k) for k, c in enumerate(clean)]
    assert sum(1 for r in raised if r) <= 1
    assert cal["n_clean"] == n and len(cal["clean_minima"]) == n


def test_a_faulted_run_beyond_every_clean_value_raises_its_label_and_only_it():
    clean = _clean(40)
    tau = plt.calibrate(clean)["threshold"]
    top = {s: max(c[s] for c in clean) for s in plt.STATISTICS}
    low = {s: min(c[s] for c in clean) for s in plt.STATISTICS}
    run = {**low, "influent.closure": top["influent.closure"] + 1.0}
    assert plt.raised(run, clean, tau) == ["influent"]
    # the control: the same run inside the clean range raises nothing
    inside = {**low, "influent.closure": float(np.median([c["influent.closure"] for c in clean]))}
    assert plt.raised(inside, clean, tau) == []


def test_the_threshold_comes_from_clean_runs_only():
    clean = _clean(20)
    tau = plt.calibrate(clean)["threshold"]
    # nothing about a faulted run enters calibrate(); the same clean runs, the same threshold
    assert plt.calibrate([dict(c) for c in clean])["threshold"] == tau


def test_an_unobserved_coupled_channel_is_unknown_not_inside():
    coupled = {"ph": ["alkalinity"], "gas_flow": ["ch4_fraction"]}
    # gas_flow's coupled channel is not observed: gas_flow is no target (D1)
    assert plt._isolated({"ph": 5.0, "alkalinity": 1.0, "gas_flow": 50.0}, coupled) == 4.0
    # the control: with ch4_fraction observed, gas_flow is a target
    got = plt._isolated({"ph": 5.0, "alkalinity": 1.0, "gas_flow": 50.0, "ch4_fraction": 2.0},
                        coupled)  # fmt: skip
    assert got == 48.0
    assert plt._isolated({"gas_flow": 50.0}, coupled) is None


def test_the_step_search_covers_every_allowed_cut():
    t = np.arange(20.0)
    z = np.r_[np.zeros(10), np.ones(10) * 3.0] + np.random.default_rng(0).normal(0, 0.1, 20)
    steps = plt.welch_steps(t, z)
    assert sorted(steps) == [float(d) for d in range(plt.MIN_STEP_SIDE, 20 - plt.MIN_STEP_SIDE)]
    assert max(steps, key=steps.get) == 10.0  # the step's own day
    # the control: no step, no large statistic
    flat = plt.welch_steps(t, np.random.default_rng(0).normal(0, 1, 20))
    assert max(flat.values()) < max(steps.values()) / 5


def test_the_jobs_are_fresh_single_fault_seeds_never_s7_or_h4():
    for stage in (1, 2):
        for sid, _, _, rep in plt.jobs(stage):
            assert not sid.startswith("S7"), sid
            assert rep >= plt.FIRST_REPLICATE  # the committed runs used replicates 0 and 1
            assert sid in plt.CLEAN or sid in plt.FAULTED
    assert all(sid in plt.CLEAN for sid, *_ in plt.jobs(2))  # stage 2 is clean only
    assert len({plt.job_name(*j) for j in plt.jobs(1)}) == len(plt.jobs(1))
