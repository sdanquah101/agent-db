"""Diagnoser side: the standard baseline, PCA monitoring with Hotelling's T2 and the SPE.

The textbook multivariate monitor (Jackson & Mudholkar 1979; MacGregor & Kourti 1995): a
principal-component model of normal operation, and for every new sample its distance
inside the model plane (Hotelling's ``T2``) and off it (the squared prediction error,
``SPE`` or ``Q``). It is the baseline the transfer study's step 3 asks for, built from a
run's visible record and nothing else; which runs are clean, and so what the model is
fitted on, is the scoring side's business (``pca_baseline.py``).

One sample is one day. A run's matrix has one column per sensor of its tier and,
optionally, one per feed of the log:

* a sensor read daily is put on the day grid; a day without a usable reading holds the
  last one (a leading gap takes the first);
* a laboratory channel read weekly holds each result until the next (zero-order hold);
* positive, multiplicative channels are taken in the log; pH, the methane fraction and
  temperature as they are;
* a feed is the log of one plus its logged mass averaged over the trailing 7 days, so a
  delivery pattern is an input the model can explain gas with and a single truck is not
  a sample of its own.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from scripts.p3_bakeoff.series import daily, n_days
from scripts.p3_bakeoff.visible import VisibleRun

LINEAR = ("ph", "ch4_fraction", "temperature")
"""Channels used as they are; every other sensor in the log."""
FEED_WINDOW_D = 7
LIMIT_QUANTILE = 0.99
"""A day is out of control when its statistic is beyond this quantile of the clean days."""


def hold(y: np.ndarray) -> np.ndarray:
    """Zero-order hold over NaN: each gap takes the last value, a leading gap the first."""
    out = np.asarray(y, dtype=float).copy()
    ok = np.isfinite(out)
    if not ok.any():
        return out
    idx = np.where(ok, np.arange(out.size), -1)
    np.maximum.accumulate(idx, out=idx)
    idx[idx < 0] = int(np.argmax(ok))
    return out[idx]


def matrix(run: VisibleRun, feeds: bool = True) -> tuple[list[str], np.ndarray]:
    """The run as ``(variable names, days x variables)``; a column with no reading is NaN."""
    n = n_days(run)
    names: list[str] = []
    cols: list[np.ndarray] = []
    for name in sorted(run.sensors):
        y = daily(run.sensors[name], n)
        if name not in LINEAR:
            with np.errstate(invalid="ignore", divide="ignore"):
                y = np.where(y > 0, np.log(y), np.nan)
        names.append(f"sensor:{name}")
        cols.append(hold(y))
    if feeds:
        kernel = np.ones(FEED_WINDOW_D) / FEED_WINDOW_D
        for feed in sorted(run.feed_log):
            mass = np.zeros(n)
            logged = np.nan_to_num(run.feed_log[feed][:n])
            mass[: logged.size] = logged
            smooth = np.convolve(mass, kernel, mode="full")[:n]  # trailing mean
            names.append(f"feed:{feed}")
            cols.append(np.log1p(smooth))
    return names, np.stack(cols, axis=1)


class Model:
    """A PCA model of normal operation and the two monitoring statistics."""

    def __init__(self, samples: np.ndarray, variance: float = 0.9) -> None:
        """Fit on ``samples`` (rows are days of clean runs, columns the variables).

        ``variance`` is the share of the standardised variance the retained components
        explain (at least one component is kept, and at least one direction is left out).
        """
        x = np.asarray(samples, dtype=float)
        self.mean = x.mean(axis=0)
        sd = x.std(axis=0, ddof=1)
        self.sd = np.where(sd > 0, sd, 1.0)
        z = (x - self.mean) / self.sd
        _, s, vt = np.linalg.svd(z, full_matrices=False)
        eig = s**2 / max(x.shape[0] - 1, 1)
        share = np.cumsum(eig) / eig.sum()
        k = int(np.searchsorted(share, variance) + 1)
        self.k = int(np.clip(k, 1, max(x.shape[1] - 1, 1)))
        self.loadings = vt[: self.k].T
        self.eig = eig[: self.k]
        own = self.statistics(x)
        self.limits = {key: float(np.quantile(own[key], LIMIT_QUANTILE)) for key in ("t2", "spe")}
        """The control limits: the clean samples' own 99th percentile of each statistic."""

    def statistics(self, x: np.ndarray) -> dict[str, np.ndarray]:
        """Per day: ``t2``, ``spe`` and each variable's contribution to both."""
        z = (np.asarray(x, dtype=float) - self.mean) / self.sd
        z = np.where(np.isfinite(z), z, 0.0)  # a missing column sits at the clean mean
        scores = z @ self.loadings
        weighted = scores / self.eig
        resid = z - scores @ self.loadings.T
        return {"t2": np.sum(scores * weighted, axis=1), "spe": np.sum(resid**2, axis=1),
                "t2_contribution": z * (weighted @ self.loadings.T),
                "spe_contribution": resid**2}  # fmt: skip


def run_statistics(model: Model, names: list[str], x: np.ndarray, smooth_d: int = 7,
                   kind: str = "peak") -> dict[str, dict[str, Any]]:  # fmt: skip
    """A run's two statistics, one from T2 and one from the SPE.

    ``kind`` is how a run's days are summarised:

    * ``"peak"``: the largest ``smooth_d``-day mean of the statistic;
    * ``"share"``: the share of days beyond the model's control limit (the usual reading
      of a control chart: how much of the run is out of control).

    Each carries the day it is taken from (the peak's first day, or the first day out of
    control) and the variable with the largest contribution over the days it summarises,
    with its share of the positive contributions.
    """
    got = model.statistics(x)
    out: dict[str, dict[str, Any]] = {}
    for key in ("t2", "spe"):
        if kind == "share":
            beyond = got[key] > model.limits[key]
            value = float(beyond.mean())
            days = np.flatnonzero(beyond) if beyond.any() else np.arange(beyond.size)
        else:
            mean = np.convolve(got[key], np.ones(smooth_d) / smooth_d, mode="valid")
            value = float(mean.max())
            days = np.arange(int(np.argmax(mean)), int(np.argmax(mean)) + smooth_d)
        part = np.clip(got[f"{key}_contribution"][days].mean(axis=0), 0.0, None)
        top = int(np.argmax(part))
        total = float(part.sum())
        out[f"pca.{key}"] = {
            "value": value, "day": int(days[0]), "top_variable": names[top],
            "top_share": float(part[top] / total) if total > 0 else 0.0,
        }  # fmt: skip
    return out
