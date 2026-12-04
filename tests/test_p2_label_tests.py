"""The power study's calibration and statistics (``scripts/p2_label_tests.py``), offline.

The study itself runs generated cells for hours; these tests check its arithmetic on
synthetic statistics, each with a control: the run-level threshold lets at most one clean run
raise a label (C1); a faulted run beyond every clean value raises its label and one inside
does not; the isolated-channel statistic ignores a channel with no coupled channel observed
(D1); the jobs are fresh seeds of single-fault scenarios only, never S7 or H4.
"""

from __future__ import annotations

import math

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
    assert cal["n_clean"] == n and len(cal["clean_scores"]) == n
    assert cal["bound"] == 2 / (n + 1)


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
            # the committed runs used replicates 0 and 1; not FIRST_REPLICATE, which passes at 0
            assert rep > 1
            assert sid in plt.CLEAN or sid in plt.FAULTED
    assert all(sid in plt.CLEAN for sid, *_ in plt.jobs(2))  # stage 2 is clean only
    assert len({plt.job_name(*j) for j in plt.jobs(1)}) == len(plt.jobs(1))


def _snapshot(step_on: tuple[str, ...]) -> dict:
    rng = np.random.default_rng(3)
    t = np.arange(40.0)
    channels = {}
    for c in ("ph", "alkalinity", "gas_flow", "ch4_fraction"):
        z = rng.normal(0, 1, t.size)
        if c in step_on:
            z[20:] += 6.0
        channels[c] = {
            "step_z": 9.0 if c == "ph" else 1.0,
            "early_bias_z": 5.0 if c == "gas_flow" else 0.5,
            "late_bias_z": 0.5,
            "lag1_autocorrelation": 0.2 if c != "ph" else 0.8,
            "covariates": {"load": 0.9, "feed_batch": 0.1, "feed_maize": 0.4 if c == "ph" else 0.0},
            "t": t.tolist(),
            "z": z.tolist(),
        }
    return {
        "coupled": {
            "ph": ["alkalinity"],
            "alkalinity": ["ph"],
            "gas_flow": ["ch4_fraction"],
            "ch4_fraction": ["gas_flow"],
        },
        "channels": channels,
        "after_fit": {
            "ph": {"rms_z": 4.0},
            "alkalinity": {"rms_z": 1.0},
            "gas_flow": {"rms_z": 1.5},
            "ch4_fraction": {"rms_z": 1.2},
        },
        "closure_envelope": [-0.1, 0.1],
        "closures": [0.0, 0.25, -0.05],
        "defaults": {"k": 1.0, "K": 2.0},
        "crlb_sd": {"k": 0.1, "K": 1.0},
        "fit": {"k": 1.5, "K": 2.5},
        "at_bound": [],
    }


def test_each_statistic_from_a_snapshot_takes_its_extreme_over_the_targets():
    out = plt.statistics(_snapshot(("ph", "alkalinity")))
    s, d = out["statistics"], out["detail"]
    assert s["sensor.isolated_step"] == 8.0  # ph's 9 against alkalinity's 1
    assert s["sensor.isolated_misfit"] == 3.0  # ph's rms 4 against alkalinity's 1
    assert s["influent.closure"] == pytest.approx(0.75) and d["influent.closure"] == 1
    assert s["influent.feed_structure"] == 0.4 and d["influent.feed_structure"] == [
        "ph",
        "feed_maize",
    ]
    assert s["initial_state.early_late"] == 4.5 and d["initial_state.early_late"] == "gas_flow"
    assert s["parameter.shift"] == 5.0 and d["parameter.shift"] == "k"  # |1.5 - 1| / 0.1
    assert s["structural.broad_misfit"] == pytest.approx(1.35)  # the median of 4, 1, 1.5, 1.2
    assert s["structural.serial"] == pytest.approx(0.2)
    # a step two channels share at day 20 is the common step
    assert d["parameter.common_step"] == 20.0 and s["parameter.common_step"] > 10


def test_a_step_on_one_channel_is_not_a_common_step():
    """The control: the same step on ph alone; the second-largest channel step stays small."""
    shared = plt.statistics(_snapshot(("ph", "alkalinity")))["statistics"]["parameter.common_step"]
    alone = plt.statistics(_snapshot(("ph",)))["statistics"]["parameter.common_step"]
    assert alone < shared / 3


# ------------------------------------------------------------------ C1 out of sample


def _noise(rng: np.random.Generator, heavy: bool) -> dict[str, float | None]:
    draw = (lambda: float(rng.standard_t(3))) if heavy else (lambda: float(rng.normal()))
    return {s: draw() for s in plt.STATISTICS}


def _rank_rule_raises(new: dict, clean: list[dict]) -> bool:
    """The replaced rule: one threshold on the minimum clean-rank p-value over the statistics.

    The threshold sits just under the second-smallest leave-one-out clean minimum.
    """
    minima = []
    for k, c in enumerate(clean):
        others = [o for j, o in enumerate(clean) if j != k]
        minima.append(min(plt.clean_rank_p(c[s], [o[s] for o in others]) for s in plt.STATISTICS))
    ordered = sorted(minima)
    below = [m for m in ordered if m < ordered[1]]
    tau = max(below) if below else ordered[1] - 1e-12
    p = min(plt.clean_rank_p(new[s], [c[s] for c in clean]) for s in plt.STATISTICS)
    return p <= tau


def _out_of_sample(rule, n: int, trials: int, heavy: bool, seed: int) -> float:
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(trials):
        clean = [_noise(rng, heavy) for _ in range(n)]
        hits += bool(rule(_noise(rng, heavy), clean))
    return hits / trials


def _new_rule_raises(new: dict, clean: list[dict]) -> bool:
    return bool(plt.raised(new, clean, plt.calibrate(clean)["threshold"]))


@pytest.mark.parametrize("heavy", [False, True])
@pytest.mark.parametrize("n", [10, 40])
def test_a_new_clean_run_raises_a_label_at_most_at_the_bound(n, heavy):
    """C1 out of sample: on pure noise the false-alarm rate is at most 2/(n+1).

    Within three Monte Carlo standard errors.
    """
    trials = 1500
    bound = 2 / (n + 1)
    rate = _out_of_sample(_new_rule_raises, n, trials, heavy, seed=11 + n)
    assert rate <= bound + 3 * math.sqrt(bound * (1 - bound) / trials), rate


@pytest.mark.parametrize("n", [10, 40])
def test_the_replaced_rank_rule_fails_the_same_test(n):
    """The control: the minimum clean-rank p-value rule raises far above 2/(n+1)."""
    trials = 600
    bound = 2 / (n + 1)
    rate = _out_of_sample(_rank_rule_raises, n, trials, False, seed=7 + n)
    assert rate > bound + 3 * math.sqrt(bound * (1 - bound) / trials), rate


def test_the_cross_validated_count_calibrates_on_one_half_and_counts_the_other():
    clean = _clean(20)
    cv = plt.cross_validated(clean)
    assert cv["n"] == 20 and 0 <= cv["flagged"] <= 20
    # the control: a clean run far beyond the others is flagged out of sample
    loud = [dict(c) for c in clean]
    loud[3]["parameter.shift"] = 1e6
    assert plt.cross_validated(loud)["flagged"] >= 1


def test_a_constant_clean_statistic_is_standardised_by_the_floor():
    clean = [{**_run(), "structural.serial": 0.5} for _ in range(5)]
    z = plt.robust_z({**_run(), "structural.serial": 0.5 + 1e-3}, clean)
    assert z["structural.serial"] == pytest.approx(1e-3 / (plt.MAD_FLOOR * 1.0))
    assert plt.robust_z({**_run(), "structural.serial": 0.5}, clean)["structural.serial"] == 0.0
