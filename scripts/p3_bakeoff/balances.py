"""Method 3, the feed specialist: balance triangulation.

**A feed-to-gas transfer function, fitted per run.** The methane COD leaving in the gas is
regressed on each feed stream's logged COD load (logged mass x the feed's own assays),
passed through a fast and a slow first-order lag, with non-negative yields (one linear,
non-negative least-squares fit; the slow rate is chosen on a grid). Nothing here is ADM1:
it is the COD balance with a memory. The same regression is run for the digestate's COD,
its ammonia (on the nitrogen load) and its alkalinity. Each sensor and each feed stream
enters different regressions, so **which residuals move, and how, names the culprit**:

==========================  =====================================================
gas residual steps, alone    the gas meter (a scale fault)
gas down, digestate COD up   conversion fell: kinetics (hydrolysis)
gas burst, then gone         COD arrived that the log does not show (unrecorded)
residual follows one feed's  that feed's composition is not what its label says
deliveries, in a window
a feed's assays move         the feed itself changed (solids trend, fractionation)
gas deficit in the first     the digester did not start where the model says
weeks that heals
==========================  =====================================================

The feed's own assays are read directly as well (a trend in one feed's solids, a window in
its COD:VS or TKN:COD), and missingness is tested against load.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.optimize import nnls

from scripts.p3_bakeoff.series import (
    daily,
    fill,
    n_days,
    slope_t,
    welch_at,
    welch_scan,
    window_scan,
)
from scripts.p3_bakeoff.visible import VisibleRun

COD_PER_M3_CH4_STP = 64.0 / 22.414
"""kg COD per m3 of methane at 0 degC and 1 atm."""
DENSITY = 1000.0
"""kg wet per m3 of feed (declared: the feeds are pumped liquids taken as water)."""
SLOW_RATES = (0.03, 0.05, 0.08, 0.12, 0.2)
FAST_RATE = 1.0
PREHISTORY_D = 120
"""Days of the feed's own mean load assumed before day 0 (a digester already running)."""


def assay_daily(run: VisibleRun, feed: str, assay: str, n: int) -> np.ndarray | None:
    """One feed's assay on the daily grid (running median of 3, interpolated, ends held)."""
    key = (feed, assay)
    if key not in run.assays:
        return None
    t, _report, v, _unit = run.assays[key]
    ok = np.isfinite(v)
    if ok.sum() < 3:
        return None
    t, v = t[ok], v[ok]
    sm = v.copy()
    sm[1:-1] = np.median(np.stack([v[:-2], v[1:-1], v[2:]]), axis=0)
    return np.interp(np.arange(n), t, sm)


def assay_ratio(
    run: VisibleRun, feed: str, num: str, den: tuple[str, ...]
) -> tuple[np.ndarray, np.ndarray] | None:
    """Log of one feed's assay ``num`` over the product of ``den``, on their common days."""
    keys = [(feed, num)] + [(feed, d) for d in den]
    if not all(k in run.assays for k in keys):
        return None
    t0 = run.assays[keys[0]][0]
    with np.errstate(invalid="ignore", divide="ignore"):
        vals = np.log(run.assays[keys[0]][2])
        for k in keys[1:]:
            tk, _r, vk, _u = run.assays[k]
            common, i0, ik = np.intersect1d(t0, tk, return_indices=True)
            t0, vals = common, vals[i0] - np.log(vk[ik])
    return t0, vals


def loads(run: VisibleRun, n: int) -> dict[str, dict[str, np.ndarray]]:
    """Per feed, the logged load per day: ``cod`` (kg COD/d), ``n`` (kmol N/d), ``vs``, ``wet``."""
    out: dict[str, dict[str, np.ndarray]] = {}
    for feed, mass in run.feed_log.items():
        m = np.zeros(n)
        m[: min(n, mass.size)] = mass[:n]
        m = np.where(np.isfinite(m), m, 0.0)
        entry = {"wet": m}
        ts, vs = assay_daily(run, feed, "ts", n), assay_daily(run, feed, "vs", n)
        if ts is not None and vs is not None:
            entry["vs"] = m * ts * vs
        cod = assay_daily(run, feed, "cod", n)
        if cod is not None:
            entry["cod"] = m / DENSITY * cod
        tkn = assay_daily(run, feed, "tkn", n)
        if tkn is not None:
            entry["n"] = m / DENSITY * tkn
        out[feed] = entry
    return out


def lagged(x: np.ndarray, rate: float) -> np.ndarray:
    """``x`` through a first-order lag of ``rate`` per day, started at its own mean."""
    a = math.exp(-rate)
    y = np.empty(x.size)
    state = float(x.mean())
    for i, v in enumerate(x):
        state = a * state + (1.0 - a) * v
        y[i] = state
    return y


def transfer_fit(
    target_t: np.ndarray, target: np.ndarray, drivers: dict[str, np.ndarray],
    rates: tuple[float, ...] = SLOW_RATES, fast: bool = True, intercept: bool = False,
) -> dict[str, Any] | None:  # fmt: skip
    """Non-negative regression of a sensor on the lagged feed loads.

    Returns the prediction at ``target_t``, the log residual, and the columns behind it.
    """
    ok = np.isfinite(target) & (target > 0)
    if ok.sum() < 12 or not drivers:
        return None
    idx = np.clip(np.round(target_t).astype(int), 0, next(iter(drivers.values())).size - 1)
    best: dict[str, Any] | None = None
    for rate in rates:
        cols, names = [], []
        for feed, x in drivers.items():
            cols.append(lagged(x, rate))
            names.append((feed, "slow"))
            if fast:
                cols.append(lagged(x, FAST_RATE))
                names.append((feed, "fast"))
        if intercept:
            cols.append(np.ones(cols[0].size))
            names.append(("", "intercept"))
        full = np.stack(cols, axis=1)
        scale = full.mean(axis=0)
        scale[scale <= 0] = 1.0
        A = full[idx] / scale
        coef, _ = nnls(A[ok], target[ok])
        pred = A @ coef
        sse = float(np.sum((target[ok] - pred[ok]) ** 2))
        if best is None or sse < best["sse"]:
            best = {"sse": sse, "rate": rate, "pred": pred, "coef": coef / scale,
                    "names": names, "columns": full}  # fmt: skip
    assert best is not None
    with np.errstate(invalid="ignore", divide="ignore"):
        resid = np.where(ok & (best["pred"] > 0), np.log(target / best["pred"]), np.nan)
    best["resid"] = resid
    return best


def burst(e: np.ndarray, widths: tuple[int, ...] = (5, 8, 12), flank: int = 20) -> dict[str, Any]:
    """Largest local excess of the residual: a window's mean above both flanks', in se."""
    n = e.size
    best = {"value": 0.0, "day": float("nan"), "width": 0}
    for w in widths:
        for a in range(flank, n - w - flank):
            ins = e[a : a + w]
            out = np.concatenate((e[a - flank : a], e[a + w : a + w + flank]))
            ins, out = ins[np.isfinite(ins)], out[np.isfinite(out)]
            if ins.size < max(3, w // 2) or out.size < flank:
                continue
            se = math.sqrt(out.var(ddof=1) * (1.0 / ins.size + 1.0 / out.size))
            if se <= 0:
                continue
            v = (ins.mean() - out.mean()) / se
            if v > best["value"]:
                best = {"value": float(v), "day": float(a), "width": w}
    return best


def feed_window(
    e: np.ndarray, load: np.ndarray, pred: np.ndarray, rate: float,
    starts: range = range(0, 170, 10), lengths: tuple[int, ...] = (30, 40, 60),
) -> dict[str, Any]:  # fmt: skip
    """Largest ``|t|`` of the residual on one feed's deliveries inside a window.

    The regressor is what a change of that feed's yield over the window would add to the
    gas: the feed's load inside the window, lagged, as a share of the prediction.
    """
    best = {"value": 0.0, "start": float("nan"), "length": 0, "sign": 0.0}
    ok = np.isfinite(e) & (pred > 0)
    n = e.size
    for a in starts:
        for w in lengths:
            if a + w > n:
                continue
            inside = np.zeros(n)
            inside[a : a + w] = load[a : a + w]
            if not inside.any():
                continue
            x = np.zeros(n)
            decay = math.exp(-rate)
            state = 0.0
            for i in range(a, n):
                state = decay * state + (1.0 - decay) * inside[i]
                x[i] = state
            x = x / np.where(pred > 0, pred, np.inf)
            xo, eo = x[ok] - x[ok].mean(), e[ok] - e[ok].mean()
            sxx = float(xo @ xo)
            if sxx <= 0:
                continue
            b = float(xo @ eo) / sxx
            r = eo - b * xo
            se = math.sqrt(float(r @ r) / (eo.size - 2) / sxx)
            t = b / se if se > 0 else 0.0
            if abs(t) > best["value"]:
                best = {"value": float(abs(t)), "start": float(a), "length": w,
                        "sign": float(np.sign(t))}  # fmt: skip
    return best


def missing_by_load(run: VisibleRun, n: int, load: np.ndarray) -> dict[str, Any]:
    """Whether samples go missing on the loaded days: a z of two missing rates.

    The loaded days are the top fifth of the 3-day mean load over its trailing 30-day
    median. Every scheduled sample of every sensor counts once.
    """
    smooth = np.convolve(load, np.ones(3) / 3.0, mode="same")
    base = np.array([np.median(smooth[max(0, i - 30) : i + 1]) for i in range(n)])
    surge = smooth / np.where(base > 0, base, np.inf)
    high = surge >= np.quantile(surge, 0.8)
    miss_hi = n_hi = miss_lo = n_lo = 0
    for s in run.sensors.values():
        day = np.clip(np.round(s.t).astype(int), 0, n - 1)
        h = high[day]
        miss_hi += int(s.missing[h].sum())
        n_hi += int(h.sum())
        miss_lo += int(s.missing[~h].sum())
        n_lo += int((~h).sum())
    p = (miss_hi + miss_lo) / max(n_hi + n_lo, 1)
    se = math.sqrt(max(p * (1 - p), 1e-12) * (1.0 / max(n_hi, 1) + 1.0 / max(n_lo, 1)))
    z = (miss_hi / max(n_hi, 1) - miss_lo / max(n_lo, 1)) / se
    return {"value": float(z), "rate": p, "rate_high": miss_hi / max(n_hi, 1)}


def co_missing(run: VisibleRun, n: int) -> dict[str, Any] | None:
    """How clustered across probes the missing samples are: the dispersion of the daily count.

    Random gaps hit one online probe at a time, so the number of probes missing on a day
    is close to binomial. A stressed digester takes several down on the same days, and the
    count's variance climbs above its mean. The statistic is that variance over the mean;
    it does not rise with the overall missing rate (Level 1 doubles the gaps and leaves it).
    """
    online = [s for s in run.sensors.values() if s.t.size >= n - 1]
    if len(online) < 3:
        return None
    count = np.stack([s.missing[: n - 1] for s in online]).astype(float).sum(axis=0)
    mean = float(count.mean())
    if mean <= 0:
        return {"value": 1.0, "rate": 0.0}
    return {"value": float(count.var() / mean), "rate": mean / len(online),
            "days_three_or_more": int((count >= 3).sum())}  # fmt: skip


LEVEL_CHANNELS = ("cod_total", "vfa_total", "tan", "alkalinity", "vfa_ac", "vfa_pro",
                  "digestate_vs", "h2_offgas", "ch4_fraction", "ph")  # fmt: skip
EARLY_D, LATER_D = 21.0, (35.0, 110.0)


def levels_and_early(run: VisibleRun) -> dict[str, dict[str, Any]]:
    """Per channel: its level over the run, and its first three weeks against what follows.

    A level is compared between runs (against the clean runs of the cell), so it carries the
    plant's own hidden spread. The early statistic is within the run: a digester that
    started somewhere else heals, and nothing else here does.
    """
    out: dict[str, dict[str, Any]] = {}
    for name in LEVEL_CHANNELS:
        if name not in run.sensors:
            continue
        s = run.sensors[name]
        with np.errstate(invalid="ignore", divide="ignore"):
            v = s.value if name in ("ph", "ch4_fraction") else np.log(s.value)
        ok = np.isfinite(v)
        if ok.sum() < 10:
            continue
        out[f"structural.level:{name}"] = {"value": float(np.median(v[ok])), "target": name,
                                           "two_sided": True}  # fmt: skip
        early = v[ok & (s.t < EARLY_D)]
        later = v[ok & (s.t >= LATER_D[0]) & (s.t < LATER_D[1])]
        if early.size >= 2 and later.size >= 6:
            se = math.sqrt(later.var(ddof=1) * (1.0 / early.size + 1.0 / later.size))
            if se > 0:
                out[f"initial_state.early:{name}"] = {
                    "value": float((early.mean() - later.mean()) / se), "target": name,
                    "two_sided": True}  # fmt: skip
    return out


def scores(run: VisibleRun) -> dict[str, dict[str, Any]]:
    """The feed specialist's statistics."""
    out: dict[str, dict[str, Any]] = {}
    n = n_days(run)
    days = np.arange(n, dtype=float)
    ld = loads(run, n)
    basis = "cod" if all("cod" in v for v in ld.values()) else "vs"
    if not all(basis in v for v in ld.values()):
        return out
    drivers = {f: v[basis] for f, v in ld.items()}
    total = sum(drivers.values())
    s = run.sensors
    out.update(levels_and_early(run))
    together = co_missing(run, n)
    if together is not None:
        out["sensor.missing_clustered"] = {**together, "target": "missingness"}

    # ---- the feed's own assays
    for feed in ld:
        ts = run.assays.get((feed, "ts"))
        if ts is not None and ts[0].size >= 8:
            with np.errstate(invalid="ignore", divide="ignore"):
                out[f"influent.ts_trend:{feed}"] = {
                    "value": slope_t(ts[0], np.log(ts[2])),
                    "target": feed,
                    "two_sided": True,
                }
        ratios = {}
        for num, den in (("cod", ("ts", "vs")), ("tkn", ("cod",)), ("tan", ("tkn",)), ("vs", ())):
            got = assay_ratio(run, feed, num, den)
            if got is not None:
                ratios[f"{num}/{'.'.join(den)}"] = got
        best = {"value": 0.0}
        for name, (t, v) in ratios.items():
            val, a, w, diff = window_scan(t, v, np.arange(0, 170, 10), (30.0, 40.0, 60.0))
            if val > best["value"]:
                best = {"value": val, "ratio": name, "start": a, "length": w, "size": diff}
        if ratios:
            out[f"influent.assay_window:{feed}"] = {**best, "target": feed}

    # ---- the gas regression and what its residual does
    if "gas_flow" not in s:
        return out
    gas = daily(s["gas_flow"], n)
    if "ch4_fraction" in s:
        gas = gas * fill(daily(s["ch4_fraction"], n)) * COD_PER_M3_CH4_STP
    fit = transfer_fit(days, gas, drivers)
    if fit is None:
        return out
    e = fit["resid"]
    step, cut, diff = welch_scan(days, e, 15)
    companions: dict[str, float] = {}
    for name, driver_key in (("cod_total", basis), ("tan", "n"), ("alkalinity", basis),
                             ("digestate_vs", basis)):  # fmt: skip
        if name not in s or not all(driver_key in v for v in ld.values()):
            continue
        f2 = transfer_fit(s[name].t, s[name].value, {f: v[driver_key] for f, v in ld.items()},
                          fast=False, intercept=True)  # fmt: skip
        if f2 is not None:
            companions[name] = welch_at(s[name].t, f2["resid"], cut)
    if "ch4_fraction" in s:
        companions["ch4_fraction"] = welch_at(days, daily(s["ch4_fraction"], n), cut, 10)
    if "ph" in s:
        companions["ph"] = welch_at(days, daily(s["ph"], n), cut, 10)
    signed = math.copysign(step, diff)
    out["sensor.gas_step"] = {"value": step, "target": "gas_flow", "day": cut, "size": diff,
                              "companions": companions}  # fmt: skip
    solids = [companions[k] for k in ("cod_total", "digestate_vs") if k in companions]
    lab = [abs(companions[k]) for k in ("cod_total", "digestate_vs", "tan", "alkalinity")
           if k in companions]  # fmt: skip
    out["sensor.gas_step_alone"] = {
        "value": step - (max(lab) if lab else 0.0) * math.sqrt(n / 7.0) / 3.0,
        "target": "gas_flow", "day": cut, "size": diff}  # fmt: skip
    if solids:
        opposed = max((-math.copysign(1.0, signed) * c for c in solids), default=0.0)
        out["parameter.gas_solids_opposed"] = {
            "value": min(step, max(opposed, 0.0) * 3.0), "target": "hydrolysis", "day": cut,
            "gas_t": signed, "solids_t": solids}  # fmt: skip
    out["influent.gas_burst"] = {**burst(e), "target": "feed_log"}
    for feed, x in drivers.items():
        if x.any():
            out[f"influent.feed_window:{feed}"] = {
                **feed_window(e, x, fit["pred"], fit["rate"]),
                "target": feed,
            }
    early = e[:21][np.isfinite(e[:21])]
    later = e[35:90][np.isfinite(e[35:90])]
    if early.size >= 8 and later.size >= 20:
        se = math.sqrt(early.var(ddof=1) / early.size + later.var(ddof=1) / later.size)
        out["initial_state.early_deficit"] = {
            "value": float((later.mean() - early.mean()) / se) if se > 0 else 0.0,
            "target": "biomass"}  # fmt: skip
    flow = sum(v["wet"] for v in ld.values())
    sm = np.convolve(flow, np.ones(7) / 7.0, mode="same")
    with np.errstate(invalid="ignore", divide="ignore"):
        out["structural.flow_slope"] = {
            "value": -slope_t(np.log(np.where(sm > 0, sm, np.nan)), e),
            "target": "mixing",
        }
    okg = np.isfinite(gas)
    out["structural.yield_level"] = {
        "value": float(np.log(np.nansum(gas[okg]) / max(float(total[okg].sum()), 1e-9))),
        "target": "conversion", "two_sided": True}  # fmt: skip
    out["sensor.missing_by_load"] = {**missing_by_load(run, n, total),
                                     "target": "missingness"}  # fmt: skip
    return out
