"""Diagnoser side: small numerical helpers shared by the specialists."""

from __future__ import annotations

import math

import numpy as np

from scripts.p3_bakeoff.visible import Series, VisibleRun


def n_days(run: VisibleRun) -> int:
    """Number of daily slots, day 0 to the horizon inclusive."""
    return round(float(run.duration_days)) + 1


def daily(s: Series, n: int) -> np.ndarray:
    """A sensor on the integer-day grid, NaN where it has no usable sample."""
    out = np.full(n, np.nan)
    idx = np.round(s.t).astype(int)
    ok = (idx >= 0) & (idx < n) & np.isfinite(s.value)
    out[idx[ok]] = s.value[ok]
    return out


def fill(y: np.ndarray) -> np.ndarray:
    """Linear interpolation over NaN (ends held)."""
    ok = np.isfinite(y)
    if not ok.any():
        return y.copy()
    x = np.arange(y.size)
    return np.interp(x, x[ok], y[ok])


def mad_sd(x: np.ndarray) -> float:
    """Robust standard deviation, ``1.4826 * MAD``."""
    x = x[np.isfinite(x)]
    if x.size < 3:
        return float("nan")
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def welch_scan(t: np.ndarray, y: np.ndarray, min_side: int = 4) -> tuple[float, float, float]:
    """The largest Welch ``|t|`` of a mean step over every cut.

    Returns ``(|t|, cut time, mean after - mean before)``.
    """
    ok = np.isfinite(y)
    t, y = np.asarray(t, dtype=float)[ok], np.asarray(y, dtype=float)[ok]
    n = y.size
    if n < 2 * min_side + 1:
        return 0.0, float("nan"), 0.0
    c1, c2 = np.cumsum(y), np.cumsum(y * y)
    k = np.arange(min_side, n - min_side + 1)  # sizes of the "before" side
    na, nb = k.astype(float), (n - k).astype(float)
    ma, mb = c1[k - 1] / na, (c1[-1] - c1[k - 1]) / nb
    va = np.maximum(c2[k - 1] / na - ma**2, 0.0) * na / (na - 1)
    vb = np.maximum((c2[-1] - c2[k - 1]) / nb - mb**2, 0.0) * nb / (nb - 1)
    pooled = np.sqrt(va / na + vb / nb)
    with np.errstate(divide="ignore", invalid="ignore"):
        tt = np.where(pooled > 0, (mb - ma) / pooled, 0.0)
    j = int(np.argmax(np.abs(tt)))
    return float(abs(tt[j])), float(t[k[j]]), float(mb[j] - ma[j])


def welch_at(t: np.ndarray, y: np.ndarray, cut: float, min_side: int = 3) -> float:
    """Signed Welch t of ``mean(after cut) - mean(before cut)``; 0 where a side is too short."""
    ok = np.isfinite(y)
    t, y = np.asarray(t, dtype=float)[ok], np.asarray(y, dtype=float)[ok]
    a, b = y[t < cut], y[t >= cut]
    if a.size < min_side or b.size < min_side:
        return 0.0
    pooled = math.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)
    return float((b.mean() - a.mean()) / pooled) if pooled > 0 else 0.0


def window_scan(
    t: np.ndarray, y: np.ndarray, starts: np.ndarray, lengths: tuple[float, ...], min_n: int = 3
) -> tuple[float, float, float, float]:
    """The largest Welch ``|t|`` of inside-a-window against outside.

    Returns ``(|t|, start, length, mean inside - mean outside)``.
    """
    ok = np.isfinite(y)
    t, y = np.asarray(t, dtype=float)[ok], np.asarray(y, dtype=float)[ok]
    best = (0.0, float("nan"), float("nan"), 0.0)
    for a in starts:
        for w in lengths:
            m = (t >= a) & (t < a + w)
            ins, out = y[m], y[~m]
            if ins.size < min_n or out.size < min_n:
                continue
            pooled = math.sqrt(ins.var(ddof=1) / ins.size + out.var(ddof=1) / out.size)
            if pooled <= 0:
                continue
            tt = (ins.mean() - out.mean()) / pooled
            if abs(tt) > best[0]:
                best = (float(abs(tt)), float(a), float(w), float(ins.mean() - out.mean()))
    return best


def slope_t(t: np.ndarray, y: np.ndarray) -> float:
    """Signed t statistic of the least-squares slope of ``y`` on ``t``."""
    ok = np.isfinite(y)
    t, y = np.asarray(t, dtype=float)[ok], np.asarray(y, dtype=float)[ok]
    if y.size < 5:
        return 0.0
    tc = t - t.mean()
    sxx = float(tc @ tc)
    if sxx <= 0:
        return 0.0
    b = float(tc @ (y - y.mean())) / sxx
    resid = y - y.mean() - b * tc
    se = math.sqrt(float(resid @ resid) / (y.size - 2) / sxx)
    return b / se if se > 0 else 0.0
