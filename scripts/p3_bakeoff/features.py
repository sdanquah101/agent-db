"""Diagnoser side: every specialist's statistics for one run, from its visible record."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from scripts.p3_bakeoff import balances, sawtooth, virtual_ph
from scripts.p3_bakeoff.visible import VisibleRun, load_run

METHODS = {"virtual_ph": virtual_ph.scores, "sawtooth": sawtooth.scores,
           "balances": balances.scores}  # fmt: skip
"""Launch items 1 to 3. A statistic's key is ``<label>.<name>[:<target>]``."""


def compute(run: VisibleRun) -> dict[str, Any]:
    """Statistics by key, the method each came from, and seconds per method."""
    stats: dict[str, Any] = {}
    seconds: dict[str, float] = {}
    for method, fn in METHODS.items():
        t0 = time.perf_counter()
        for key, value in fn(run).items():
            stats[key] = {**value, "method": method}
        seconds[method] = round(time.perf_counter() - t0, 4)
    return {"plant": run.plant, "tier": run.tier, "statistics": stats, "seconds": seconds}


def compute_dir(run_dir: Path) -> dict[str, Any]:
    """:func:`compute` on a run directory (the visible record only)."""
    t0 = time.perf_counter()
    run = load_run(run_dir)
    out = compute(run)
    out["seconds"]["load"] = round(time.perf_counter() - t0 - sum(out["seconds"].values()), 4)
    return out
