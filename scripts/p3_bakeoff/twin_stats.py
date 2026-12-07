"""Method 6's statistics: a run judged against its own clean twins.

Backend-agnostic: the twins come from a backend module, the fair
:mod:`scripts.p3_bakeoff.served` or the oracle :mod:`scripts.p3_bakeoff.oracle`.

For every channel the run's record is compared with the mean of its twins, sample by
sample (in the log for the multiplicative channels). What is left, ``r``, has the run's own
feed dynamics taken out, so the shapes a fault leaves are looked for in ``r``:

* a **level**: ``r`` is off throughout (a structural or a persistent cause);
* an **early** offset that heals (the digester did not start where a clean one does);
* a **step** at some day (a sensor scale, or kinetics changing), with the day searched;
* a **burst**: a short excess that flanks do not share (mass the log does not show);
* a slope of the gas residual against throughput (a hydraulic fault scales with flow).

Each statistic is computed for the run and, leave-one-out, for each twin, and reported as
the run's **personal z** against its twins. A personal z of a clean run should be standard
normal; how far that holds is measured on the clean development runs and reported, and
the cell's clean runs still set the threshold.
"""

from __future__ import annotations

import math
import zlib
from typing import Any

import numpy as np

from scripts.p3_bakeoff.balances import burst
from scripts.p3_bakeoff.series import n_days, slope_t, welch_at, welch_scan
from scripts.p3_bakeoff.visible import VisibleRun

N_TWINS = 30
LINEAR = ("ph", "ch4_fraction", "temperature")
"""Channels compared by difference; every other by log ratio."""
CHANNELS = ("gas_flow", "ch4_fraction", "ph", "alkalinity", "vfa_total", "tan", "cod_total",
            "vfa_ac", "vfa_pro", "h2_offgas", "digestate_vs")  # fmt: skip
EARLY_D, LATER_D = 21.0, (35.0, 110.0)
LABEL_OF_LEVEL = "structural"


def _values(run: VisibleRun, name: str) -> np.ndarray:
    v = run.sensors[name].value
    if name in LINEAR:
        return v
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(v > 0, np.log(v), np.nan)


def residuals(run: VisibleRun, clones: list[VisibleRun]) -> dict[str, np.ndarray]:
    """Per channel, ``(1 + K, n_samples)``: the run's residual, then each twin's (leave-one-out)."""
    out: dict[str, np.ndarray] = {}
    for name in CHANNELS:
        if name not in run.sensors or any(name not in c.sensors for c in clones):
            continue
        x = _values(run, name)
        tw = np.stack([_values(c, name) for c in clones])
        if tw.shape[1] != x.size:
            continue
        count = np.isfinite(tw).sum(axis=0)
        total = np.nansum(tw, axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean_all = np.where(count >= 3, total / count, np.nan)
            loo = np.where(
                count - np.isfinite(tw) >= 3,
                (total - np.nan_to_num(tw)) / (count - np.isfinite(tw)),
                np.nan,
            )
        out[name] = np.vstack([x - mean_all, tw - loo])
    return out


def _early(t: np.ndarray, r: np.ndarray) -> float:
    a = r[(t < EARLY_D) & np.isfinite(r)]
    b = r[(t >= LATER_D[0]) & (t < LATER_D[1]) & np.isfinite(r)]
    if a.size < 2 or b.size < 4:
        return float("nan")
    return float(a.mean() - b.mean())


def shapes(run: VisibleRun, res: dict[str, np.ndarray], row: int) -> dict[str, float]:
    """Every shape statistic of one member (row 0 is the run, the others its twins)."""
    out: dict[str, float] = {}
    n = n_days(run)
    for name, block in res.items():
        t, r = run.sensors[name].t, block[row]
        if np.isfinite(r).sum() < 8:
            continue
        out[f"structural.twin_level:{name}"] = float(np.nanmean(r))
        out[f"initial_state.twin_early:{name}"] = _early(t, r)
        side = 15 if t.size > 100 else 4
        out[f"sensor.twin_step:{name}"] = welch_scan(t, r, side)[0]
    if "gas_flow" in res:
        t, r = run.sensors["gas_flow"].t, res["gas_flow"][row]
        step, cut, diff = welch_scan(t, r, 15)
        signed = math.copysign(step, diff)
        lab = [k for k in ("cod_total", "digestate_vs", "tan", "alkalinity") if k in res]
        moved = [welch_at(run.sensors[k].t, res[k][row], cut) for k in lab]
        out["sensor.twin_gas_step_alone"] = step - max((abs(m) for m in moved), default=0.0)
        solids = [welch_at(run.sensors[k].t, res[k][row], cut)
                  for k in ("cod_total", "digestate_vs") if k in res]  # fmt: skip
        if solids:
            opposed = max(-math.copysign(1.0, signed) * s for s in solids)
            out["parameter.twin_gas_solids_opposed"] = min(step, max(opposed, 0.0) * 3.0)
        daily = np.full(n, np.nan)
        idx = np.clip(np.round(t).astype(int), 0, n - 1)
        daily[idx] = r
        out["influent.twin_burst"] = float(burst(daily)["value"])
        flow = sum(np.nan_to_num(m[:n]) for m in run.feed_log.values() if m.size >= n - 1)
        if isinstance(flow, np.ndarray):
            sm = np.convolve(flow, np.ones(7) / 7.0, mode="same")
            m = min(sm.size, daily.size)
            with np.errstate(invalid="ignore", divide="ignore"):
                lf = np.log(np.where(sm[:m] > 0, sm[:m], np.nan))
            ok = np.isfinite(lf)
            out["structural.twin_flow_slope"] = -slope_t(lf[ok], daily[:m][ok])
    return out


TWO_SIDED = ("structural.twin_level:", "initial_state.twin_early:", "structural.twin_flow_slope")


def seeds(run: VisibleRun, k: int) -> list[int]:
    """Twin seeds from the run's own feed log, so a rerun draws the same twins."""
    blob = b"".join(np.ascontiguousarray(v).tobytes() for _, v in sorted(run.feed_log.items()))
    base = zlib.crc32(blob) % 1_000_000
    return [base * 1000 + i for i in range(k)]


def clone(
    run: VisibleRun, k: int = N_TWINS, rtol: float = 1e-2, *, backend: Any
) -> list[VisibleRun]:
    """The run's ``k`` twins, built by ``backend`` (the fair ``served`` or the ``oracle``)."""
    return [backend.twin(run, s, rtol) for s in seeds(run, k)]


def scores(run: VisibleRun, k: int = N_TWINS, rtol: float = 1e-2,
           res: dict[str, np.ndarray] | None = None) -> dict[str, dict[str, Any]]:  # fmt: skip
    """The personal z of every shape statistic, against ``k`` twins.

    ``res`` takes residuals already computed (the signatures share one set of twins).
    """
    if res is None:
        raise ValueError("pass the residuals against the run's twins (residuals(run, clone(...)))")
    k = next(iter(res.values())).shape[0] - 1 if res else k
    mine = shapes(run, res, 0)
    theirs = [shapes(run, res, i) for i in range(1, k + 1)]
    out: dict[str, dict[str, Any]] = {}
    for key, x in mine.items():
        ref = np.array([t.get(key, np.nan) for t in theirs], dtype=float)
        ref = ref[np.isfinite(ref)]
        if not math.isfinite(x) or ref.size < max(8, k // 2):
            continue
        sd = float(ref.std(ddof=1))
        if sd <= 0:
            continue
        z = (x - float(ref.mean())) / sd
        out[key] = {"value": float(z), "raw": float(x), "twin_mean": float(ref.mean()),
                    "twin_sd": sd, "target": key.split(":")[-1],
                    "two_sided": key.startswith(TWO_SIDED)}  # fmt: skip
    return out
