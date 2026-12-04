"""Method 2, the sensor specialist of every tier: the recalibration sawtooth filter.

A calibration fault is removed by a calibration: a drifting probe ramps away and steps back
at every recalibration. The cadence is **not** in the redacted manifest or the declared
contract, so the filter searches for it: for every period and phase it adds up the
day-to-day jumps on the candidate recalibration days, over every contiguous block of them
(a fault has an onset and may end), in units of the signal's own robust day-to-day scatter.
A process cannot step the same way on a fixed calendar; the instrument's own declared drift
does, a little, and the clean runs' statistics carry that.

Beside it, per online channel: the longest flatline (flagged, or bit-identical readings),
a plain step and a plain drift.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from scripts.p3_bakeoff.series import daily, mad_sd, n_days, slope_t, welch_scan
from scripts.p3_bakeoff.visible import Series, VisibleRun

ONLINE = ("ph", "ch4_fraction", "gas_flow", "temperature", "h2_offgas")
LOGGED = ("gas_flow", "h2_offgas")
"""Channels with multiplicative noise, filtered on the log."""
PERIODS = range(14, 101)
"""Candidate recalibration periods, d: two weeks to half the shortest horizon."""


def jumps(y: np.ndarray) -> np.ndarray:
    """Standardised day-to-day jump into each day; a one-day gap either side is bridged."""
    n = y.size
    after, before = y.copy(), np.roll(y, 1)
    before[0] = np.nan
    nxt = np.roll(y, -1)
    nxt[-1] = np.nan
    prev2 = np.roll(y, 2)
    prev2[:2] = np.nan
    after = np.where(np.isfinite(after), after, nxt)
    before = np.where(np.isfinite(before), before, prev2)
    j = after - before
    plain = np.diff(y)
    sd = mad_sd(plain)
    if not np.isfinite(sd) or sd <= 0:
        return np.zeros(n)
    return np.where(np.isfinite(j), j / sd, 0.0)


def best_block(z: np.ndarray) -> tuple[float, int, int]:
    """Largest ``|sum| / sqrt(m)`` over contiguous blocks of at least two: ``(value, i, m)``."""
    c = np.concatenate(([0.0], np.cumsum(z)))
    best, bi, bm = 0.0, 0, 0
    n = z.size
    for m in range(2, n + 1):
        sums = np.abs(c[m:] - c[:-m]) / np.sqrt(m)
        i = int(np.argmax(sums))
        if sums[i] > best:
            best, bi, bm = float(sums[i]), i, m
    return best, bi, bm


def consistent_block(z: np.ndarray, least: int = 3) -> tuple[float, int, int]:
    """Largest ``min |z| * sqrt(m)`` over same-sign contiguous blocks of at least ``least``.

    Every reset of the block has to jump, and the same way: one large reset beside small
    ones (the instrument's own drift) scores by its smallest member.
    """
    best, bi, bm = 0.0, 0, 0
    n = z.size
    for sign in (1.0, -1.0):
        s = sign * z
        for i in range(n - least + 1):
            low = np.inf
            for m in range(1, n - i + 1):
                low = min(low, s[i + m - 1])
                if low <= 0.0:
                    break
                if m >= least and low * np.sqrt(m) > best:
                    best, bi, bm = float(low * np.sqrt(m)), i, m
    return best, bi, bm


def sawtooth(y: np.ndarray) -> tuple[dict[str, Any], dict[str, Any]]:
    """The matched filter's best (period, phase, block) for one daily signal.

    Two scores: the summed jumps of the best block, and the consistent score of
    :func:`consistent_block`.
    """
    z = jumps(y)
    n = z.size
    best: dict[str, Any] = {"value": 0.0}
    steady: dict[str, Any] = {"value": 0.0}
    for period in PERIODS:
        for phase in range(period):
            days = np.arange(phase if phase > 0 else period, n, period)
            if days.size < 2:
                continue
            value, i, m = best_block(z[days])
            if value > best["value"]:
                best = {"value": value, "period": period, "phase": phase,
                        "day": int(days[i]), "resets": m,
                        "mean_jump_z": float(z[days[i : i + m]].mean())}  # fmt: skip
            if days.size >= 3:
                value, i, m = consistent_block(z[days])
                if value > steady["value"]:
                    steady = {"value": value, "period": period, "phase": phase,
                              "day": int(days[i]), "resets": m,
                              "mean_jump_z": float(z[days[i : i + m]].mean())}  # fmt: skip
    return best, steady


def flatline(s: Series) -> float:
    """Longest run of flagged-flatlined or bit-identical consecutive readings, in samples."""
    same = np.zeros(s.raw.size, dtype=bool)
    same[1:] = np.isfinite(s.raw[1:]) & (s.raw[1:] == s.raw[:-1])
    held = same | s.flatlined
    best = run = 0
    for h in held:
        run = run + 1 if h else 0
        best = max(best, run)
    return float(best)


def scores(run: VisibleRun) -> dict[str, dict[str, Any]]:
    """Per online channel: sawtooth, flatline, plain step and plain drift."""
    out: dict[str, dict[str, Any]] = {}
    n = n_days(run)
    days = np.arange(n, dtype=float)
    for name in ONLINE:
        if name not in run.sensors:
            continue
        y = daily(run.sensors[name], n)
        if name in LOGGED:
            with np.errstate(invalid="ignore", divide="ignore"):
                y = np.where(y > 0, np.log(y), np.nan)
        if np.isfinite(y).sum() < 30:
            continue
        saw, steady = sawtooth(y)
        out[f"sensor.saw:{name}"] = {**saw, "target": name}
        out[f"sensor.sawc:{name}"] = {**steady, "target": name}
        out[f"sensor.flat:{name}"] = {
            "value": flatline(run.sensors[name]),
            "target": name,
            "floor": 1.0,
        }
        step, cut, diff = welch_scan(days, y, 10)
        out[f"sensor.step:{name}"] = {"value": step, "target": name, "day": cut, "size": diff}
        out[f"sensor.drift:{name}"] = {"value": abs(slope_t(days, y)), "target": name}
    return out
