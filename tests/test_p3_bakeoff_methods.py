"""The P3 bake-off's specialists and scoring on synthetic records, each with its control.

No run is generated here: a :class:`~scripts.p3_bakeoff.visible.VisibleRun` is built by hand
with a planted signature, and the same record without it is the control.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from scripts.p3_bakeoff import balances, contract, sawtooth, score, virtual_ph
from scripts.p3_bakeoff.visible import Series, VisibleRun

N = 201


def _series(name, t, value, missing=None):
    value = np.asarray(value, dtype=float)
    missing = np.zeros(value.size, bool) if missing is None else np.asarray(missing, bool)
    none = np.zeros(value.size, bool)
    return Series(name=name, channel=name, unit="", t=np.asarray(t, float),
                  report_t=np.asarray(t, float), value=np.where(missing, np.nan, value),
                  raw=np.where(missing, np.nan, value), missing=missing, flatlined=none,
                  fouled=none, saturated=none)  # fmt: skip


def _run(sensors, feed_log=None, assays=None):
    return VisibleRun(plant="B", tier="B", duration_days=200.0, start_doy=1, start_weekday=0,
                      sensors=sensors, feed_days=np.arange(200.0), feed_log=feed_log or {},
                      assays=assays or {})  # fmt: skip


# ------------------------------------------------------------------ method 2: the sawtooth


def _ph(rng, ramp=0.0, period=30, onset=45, phase=0):
    t = np.arange(N, dtype=float)
    y = 7.2 + 0.03 * np.sin(t / 17.0) + 0.02 * rng.normal(size=N)
    since = (t - phase) % period
    return y + np.where(t >= onset, ramp * np.minimum(t - onset, since), 0.0)


def test_the_sawtooth_filter_finds_a_planted_cadence_it_was_not_told():
    rng = np.random.default_rng(1)
    for period, phase in ((30, 0), (45, 10)):
        found, _steady = sawtooth.sawtooth(_ph(rng, ramp=-0.01, period=period, phase=phase))
        assert found["period"] == period and found["phase"] == phase % period
        assert found["value"] > 12 and found["mean_jump_z"] > 0  # it steps back up
    # the control: the same probe without the ramp scores like noise
    quiet, _ = sawtooth.sawtooth(_ph(rng))
    assert quiet["value"] < 6


def test_the_consistent_score_wants_every_reset_to_jump():
    z = np.array([0.1, 9.0, -0.2, 0.3])  # one large reset beside small ones
    assert sawtooth.consistent_block(z)[0] == 0.0
    assert sawtooth.best_block(z)[0] > 6  # the summed score is taken in by it
    assert sawtooth.consistent_block(np.array([8.0, 9.0, 7.5, 8.2]))[0] == pytest.approx(15.0)


def test_a_flatline_is_counted_from_flags_or_identical_readings():
    t = np.arange(N, dtype=float)
    rng = np.random.default_rng(2)
    v = 0.65 + 0.01 * rng.normal(size=N)
    assert sawtooth.flatline(_series("ch4_fraction", t, v)) == 0  # the control
    v[90:96] = v[89]
    assert sawtooth.flatline(_series("ch4_fraction", t, v)) == 6


# ------------------------------------------------------------------ method 1: virtual pH


def _acid_base_run(probe_shift=None):
    """A record whose alkalinity, FOS and gas are consistent with a known pH."""
    c = contract.acid_base(round(contract.geometry("B")["T_op_K"], 1))
    weekly, daily = np.arange(0.0, 200.0, 7.0), np.arange(N, dtype=float)
    ph_true = 7.2 + 0.05 * np.sin(weekly / 20.0)
    x_ch4 = 0.65
    co2 = c["K_H_co2"] * (1 - x_ch4) * (c["P_atm"] - c["p_h2o"])
    hco3 = co2 * c["K_a_co2"] / 10.0**-ph_true
    vfa = np.full(weekly.size, 0.002)  # kmol/m3, fully dissociated at this pH to 0.3 %
    hi, lo = virtual_ph.TITRATION
    f = lambda K, p: K / (K + 10.0**-p)  # noqa: E731
    f_ac = f(c["K_a_ac"], hi) - f(c["K_a_ac"], lo)
    carry = f(c["K_a_co2"], hi) - f(c["K_a_co2"], lo)
    fos = (carry * (hco3 + co2) + f_ac * vfa + (10.0**-lo - 10.0**-hi)) * 60.05 / f_ac
    probe = np.interp(daily, weekly, ph_true)
    if probe_shift is not None:
        probe = probe + probe_shift(daily)
    return _run({
        "alkalinity": _series("alkalinity", weekly, 50.0 * (hco3 + vfa)),
        "vfa_total": _series("vfa_total", weekly, fos),
        "ch4_fraction": _series("ch4_fraction", daily, np.full(N, x_ch4)),
        "temperature": _series("temperature", daily, np.full(N, contract.geometry("B")["T_op_K"])),
        "ph": _series("ph", daily, probe),
    })  # fmt: skip


def test_virtual_ph_recovers_the_ph_the_other_instruments_imply():
    vp = virtual_ph.virtual_ph(_acid_base_run())
    assert vp is not None and np.max(np.abs(vp["D"])) < 5e-3
    # a probe that drifts away moves D by the drift and nothing else; the control is above
    drifted = virtual_ph.virtual_ph(_acid_base_run(lambda t: -0.2 * (t >= 100)))
    late = drifted["D"][drifted["t"] >= 110]
    assert np.allclose(late, -0.2, atol=5e-3)
    stats = virtual_ph.scores(_acid_base_run(lambda t: -0.2 * (t >= 100)))
    assert stats["sensor.vph_step"]["day"] == pytest.approx(105.0, abs=7.0)


def test_virtual_ph_needs_the_tier_that_measures_alkalinity():
    run = _acid_base_run()
    tier_a = _run({k: v for k, v in run.sensors.items() if k in ("ph", "temperature")})
    assert virtual_ph.virtual_ph(tier_a) is None and virtual_ph.scores(tier_a) == {}


# ------------------------------------------------------------------ method 3: balances


def test_the_transfer_fit_recovers_a_lagged_yield_and_leaves_a_planted_step():
    rng = np.random.default_rng(3)
    days = np.arange(N, dtype=float)
    load = {"a": 1000.0 * np.exp(0.4 * rng.normal(size=N)), "b": 500.0 * (rng.random(N) < 0.5)}
    gas = 0.6 * balances.lagged(load["a"], 0.12) + 0.8 * balances.lagged(load["b"], 0.12)
    fit = balances.transfer_fit(days, gas, load)
    assert fit["rate"] == 0.12 and np.nanmax(np.abs(fit["resid"])) < 1e-6
    stepped = gas * np.where(days >= 60, 1.08, 1.0)  # a meter that reads 8 % high from day 60
    resid = balances.transfer_fit(days, stepped, load)["resid"]
    jump = np.nanmean(resid[60:]) - np.nanmean(resid[:60])
    assert jump == pytest.approx(math.log(1.08), abs=0.01)


def test_clustered_missingness_raises_the_dispersion_and_more_gaps_alone_do_not():
    rng = np.random.default_rng(4)
    t = np.arange(N, dtype=float)

    def run(rate, stressed_rate=None):
        stress = rng.random(N) < 0.2
        sensors = {}
        for name in ("ph", "gas_flow", "temperature", "ch4_fraction"):
            p = np.where(stress, stressed_rate or rate, rate)
            sensors[name] = _series(name, t, np.ones(N), missing=rng.random(N) < p)
        return _run(sensors)

    plain = balances.co_missing(run(0.04), N)["value"]
    doubled = balances.co_missing(run(0.08), N)["value"]  # the control: Level 1's extra gaps
    clustered = balances.co_missing(run(0.04, 0.6), N)["value"]
    # independent gaps: a binomial count, dispersion just under 1 whatever the rate
    assert plain < 1.25 and doubled < 1.25 and clustered > 1.8


# ------------------------------------------------------------------ scoring


def _stats(**values: float):
    return {k: {"value": v} for k, v in values.items()}


def _clean(n, seed=0, keys=("sensor.a", "influent.b", "structural.c")):
    rng = np.random.default_rng(seed)
    return [{"job": f"c{i}", "scenario": "S0-01", "truth": ["none"], "seconds": {"x": 0.1},
             "statistics": _stats(**{k: float(rng.normal()) for k in keys})}
            for i in range(n)]  # fmt: skip


def _faulted(job, truth, **values: float):
    base = {"sensor.a": 0.0, "influent.b": 0.0, "structural.c": 0.0, **values}
    return {"job": job, "scenario": "S9-99", "truth": [truth], "seconds": {"x": 0.1},
            "statistics": _stats(**base)}  # fmt: skip


@pytest.mark.parametrize("n", [10, 40])
def test_at_most_one_clean_run_is_named_and_a_fault_beyond_them_is(n):
    rows = [*_clean(n), _faulted("hit", "influent", **{"influent.b": 30.0}),
            _faulted("inside", "influent", **{"influent.b": 0.5})]  # fmt: skip
    table = score.cell_table(rows)
    assert table["clean_named"] <= 1 and table["bound"] == 2 / (n + 1)
    answers = {p["job"]: p["label"] for p in table["runs"]}
    assert answers["hit"] == "influent" and answers["inside"] == "none"  # the control abstains
    assert table["precision"] == 1.0 and table["coverage"] == 0.5


def test_a_wrong_label_counts_against_precision():
    rows = [*_clean(40), _faulted("wrong", "sensor", **{"structural.c": 30.0})]
    by = score.cell_table(rows)["by_scenario"]["S9-99"]
    assert (by["right"], by["wrong"], by["abstain"]) == (0, 1, 0)


def test_the_naming_margin_only_ever_removes_names():
    rows = [*_clean(40), _faulted("near", "sensor", **{"sensor.a": 6.0}),
            _faulted("far", "sensor", **{"sensor.a": 60.0})]  # fmt: skip
    plain = {p["job"]: p["label"] for p in score.cell_table(rows)["runs"]}
    strict = {p["job"]: p["label"] for p in score.cell_table(rows, margin=3.0)["runs"]}
    assert plain["near"] == "sensor" and plain["far"] == "sensor"
    assert strict["near"] == "none" and strict["far"] == "sensor"


def test_a_two_sided_statistic_is_folded_and_a_one_sided_one_is_not():
    clean = [c["statistics"] for c in _clean(40, keys=("structural.c",))]
    low = _stats(**{"structural.c": -40.0})
    assert score.Reference(clean, ["structural.c"]).z(low)["structural.c"] < 0  # the control
    for c in clean:
        c["structural.c"]["two_sided"] = True
    assert score.Reference(clean, ["structural.c"]).z(low)["structural.c"] > 10


def test_a_count_that_is_zero_in_every_clean_run_is_standardised_by_its_own_resolution():
    clean = [{"sensor.flat": {"value": 0.0, "floor": 1.0}} for _ in range(40)]
    ref = score.Reference(clean, ["sensor.flat"])
    assert ref.z({"sensor.flat": {"value": 1.0}})["sensor.flat"] == pytest.approx(1.0)
    assert ref.z({"sensor.flat": {"value": 6.0}})["sensor.flat"] == pytest.approx(6.0)
    # the control: without the floor the same count is "infinitely" anomalous
    bare = score.Reference([{"sensor.flat": {"value": 0.0}} for _ in range(40)], ["sensor.flat"])
    assert bare.z({"sensor.flat": {"value": 1.0}})["sensor.flat"] > 1e5


def test_the_out_of_sample_clean_rate_is_inside_the_bound():
    """A new clean run exceeds the threshold at most 2/(n+1) of the time, heavy tails or not."""
    n, trials, keys = 40, 300, [f"sensor.s{i}" for i in range(6)]
    rng = np.random.default_rng(5)
    for draw in (rng.normal, lambda size: rng.standard_t(3, size=size)):
        flagged = 0
        for _ in range(trials):
            x = draw(size=(n + 1, len(keys)))
            runs = [_stats(**dict(zip(keys, row, strict=True))) for row in x]
            tau = score.calibrate(runs[:n], keys)["threshold"]
            flagged += score.top(score.Reference(runs[:n], keys).z(runs[n]))[1] > tau
        bound = 2 / (n + 1)
        assert flagged / trials <= bound + 3 * math.sqrt(bound * (1 - bound) / trials)
    # the control: the largest clean statistic itself, as a threshold on raw values, is not
    # what bounds it; a threshold at the clean median flags half of all new runs
    assert score.top(score.Reference(runs[:n], keys).z(runs[n]))[1] > -10


# ------------------------------------------------------------------ methods 8 and 9


def _book(acetate, budget=2):
    days = 201
    return {"budget_units": budget, "assays": {"vfa_speciation": {
        "unit_cost": 2, "turnaround_d": 3.0,
        "values": {"vfa_ac": [acetate] * days, "vfa_pro": [0.01] * days}}}}  # fmt: skip


def _clean_assays(n=40, seed=6):
    from scripts.p3_bakeoff import arbiter

    rng = np.random.default_rng(seed)
    books = []
    for _ in range(n):
        b = _book(0.05)
        for channel, level in (("vfa_ac", 0.05), ("vfa_pro", 0.01)):
            b["assays"]["vfa_speciation"]["values"][channel] = list(
                level * np.exp(0.1 * rng.normal(size=201)))  # fmt: skip
        books.append(b)
    return arbiter.CleanAssays.from_books(books)


def test_one_assay_settles_a_structural_suspicion_either_way():
    from scripts.p3_bakeoff import arbiter

    clean = _clean_assays()
    high = arbiter.arbitrate("structural", {}, arbiter.open_desk(_book(0.25)), clean, 200)
    assert (high["settled"], high["label"], high["asked"]) == (
        "named", "structural", ("vfa_speciation", 150))  # fmt: skip
    # the control: the same suspicion on a digester whose acetate is ordinary is cleared
    plain = arbiter.arbitrate("structural", {}, arbiter.open_desk(_book(0.05)), clean, 200)
    assert (plain["settled"], plain["label"]) == ("cleared", "none")


def test_the_arbiter_asks_once_inside_the_budget_and_has_no_plan_for_a_sensor():
    from scripts.p3_bakeoff import arbiter

    clean = _clean_assays()
    desk = arbiter.open_desk(_book(0.25, budget=2))
    assert arbiter.arbitrate("initial_state", {}, desk, clean, 200)["asked"][1] == 5
    assert desk.spent == 2 and desk.asked == [("vfa_speciation", 5)]
    with pytest.raises(arbiter.BudgetExceeded):
        desk.request("vfa_speciation", 6)  # the budget is spent
    poor = arbiter.open_desk(_book(0.25, budget=1))
    broke = arbiter.arbitrate("structural", {}, poor, clean, 200)
    assert broke["settled"] == "no_budget" and broke["label"] == "none"
    assert arbiter.arbitrate("sensor", {}, arbiter.open_desk(_book(0.25)), clean, 200)[
        "settled"] == "no_plan"  # fmt: skip
    after = arbiter.plan("influent", {"candidate": "fog day 90"}, 200)
    assert after == ("vfa_speciation", 92) and not hasattr(desk, "book")


def test_the_combiner_keeps_statistics_with_power_and_reports_the_band():
    from scripts.p3_bakeoff import combiner

    rows = _clean(40, keys=("sensor.a", "influent.b", "structural.c"))
    rows += [_faulted(f"s{i}", "sensor", **{"sensor.a": 40.0}) for i in range(8)]
    rows += [_faulted(f"w{i}", "sensor", **{"sensor.a": 0.0}) for i in range(8)]
    keys = combiner.select(rows)
    assert keys == ["sensor.a"]  # the two statistics with no power are left out
    det = combiner.fit(rows, keys, margin=1.75)
    named = combiner.decide(det, _stats(**{"sensor.a": 40.0}))
    assert named["label"] == "sensor" and not named["band"] and named["second"] is None
    quiet = combiner.decide(det, _stats(**{"sensor.a": 0.0}))
    assert quiet["label"] == "none" and not quiet["band"]  # the control abstains
    # between the threshold and the margin: suspected, not named, handed to the arbiter
    edge = det.reference.params["sensor.a"]
    between = edge[2] + edge[3] * det.threshold * 1.3
    band = combiner.decide(det, _stats(**{"sensor.a": between}))
    assert band["label"] == "none" and band["band"] and band["suspect"] == "sensor"


def test_a_second_label_is_reported_only_after_explain_away():
    from scripts.p3_bakeoff import combiner

    rows = _clean(40, keys=("sensor.a", "influent.b"))
    det = combiner.fit(rows, ["sensor.a", "influent.b"], margin=1.5)
    both = {"sensor.a": {"value": 600.0}, "influent.b": {"value": 50.0}}
    assert combiner.decide(det, both, second_label=True)["second"]["label"] == "influent"
    # the same reading, but the second statistic is explained by the first: named once
    given = {"lead": "sensor.a", "value": 0.1}
    explained = {"sensor.a": {"value": 600.0}, "influent.b": {"value": 50.0, "given": given}}
    out = combiner.decide(det, explained, second_label=True)
    assert out["label"] == "sensor" and out["second"] is None
    # and by default no second label is reported at all: it is switched off
    assert not combiner.SECOND_LABEL and combiner.decide(det, both)["second"] is None
