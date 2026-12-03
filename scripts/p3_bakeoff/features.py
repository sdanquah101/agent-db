"""Diagnoser side: every specialist's statistics for one run, from its visible record."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from scripts.p3_bakeoff import balances, sawtooth, virtual_ph
from scripts.p3_bakeoff.visible import VisibleRun, load_run


def _model(run: VisibleRun) -> dict[str, Any]:
    """Methods 6 and 7 on one set of twins: the twin shapes and the signature split."""
    from scripts.p3_bakeoff import signatures, twin_stats  # numba is optional: on use

    res = twin_stats.residuals(run, twin_stats.clone(run))
    return {**twin_stats.scores(run, res=res), **signatures.scores(run, res=res)}


METHODS = {"virtual_ph": virtual_ph.scores, "sawtooth": sawtooth.scores,
           "balances": balances.scores, "model": _model}  # fmt: skip
"""Launch items 1 to 3, and 6 with 7. A statistic's key is ``<label>.<name>[:<target>]``."""
MODEL_FREE = ("virtual_ph", "sawtooth", "balances")


def compute(run: VisibleRun, methods: tuple[str, ...] = MODEL_FREE) -> dict[str, Any]:
    """Statistics by key, the method each came from, and seconds per method."""
    stats: dict[str, Any] = {}
    seconds: dict[str, float] = {}
    for method in methods:
        fn = METHODS[method]
        t0 = time.perf_counter()
        for key, value in fn(run).items():
            stats[key] = {**value, "method": method}
        seconds[method] = round(time.perf_counter() - t0, 4)
    return {"plant": run.plant, "tier": run.tier, "statistics": stats, "seconds": seconds}


def compute_dir(run_dir: Path, methods: tuple[str, ...] = MODEL_FREE) -> dict[str, Any]:
    """:func:`compute` on a run directory (the visible record only)."""
    t0 = time.perf_counter()
    run = load_run(run_dir)
    out = compute(run, methods)
    out["seconds"]["load"] = round(time.perf_counter() - t0 - sum(out["seconds"].values()), 4)
    return out
