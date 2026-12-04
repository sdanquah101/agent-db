"""Diagnoser side: every specialist's statistics for one run, from its visible record."""

from __future__ import annotations

import dataclasses
import time
from pathlib import Path
from typing import Any

from scripts.p3_bakeoff import balances, sawtooth, virtual_ph
from scripts.p3_bakeoff.visible import VisibleRun, load_run


def _fair(run: VisibleRun) -> dict[str, Any]:
    """Methods 6f and 7f: twins and signatures on the registry's fitted model."""
    from scripts.p3_bakeoff import served  # numba is optional: imported on use

    try:
        return served.scores(run)
    except ValueError as exc:
        # the registry's fitted model refuses some feed logs (an empty first window of the
        # declared buffer). A diagnoser that cannot build its twins says nothing: the run
        # keeps its model-free statistics and the refusal is recorded beside them.
        raise Refused(str(exc)) from exc


class Refused(Exception):
    """A method could not be run on this record; it contributes no statistic."""


METHODS = {"virtual_ph": virtual_ph.scores, "sawtooth": sawtooth.scores,
           "balances": balances.scores, "fair": _fair}  # fmt: skip
"""Launch items 1 to 3, and the fair 6f with 7f. A statistic's key is
``<label>.<name>[:<target>]``. The oracle versions of 6 and 7 are not registered here: the
scoring driver adds them (``run_features.py``), so no diagnoser module names the oracle."""
MODEL_FREE = ("virtual_ph", "sawtooth", "balances")


def compute(run: VisibleRun, methods: tuple[str, ...] = MODEL_FREE,
            extra: dict[str, Any] | None = None) -> dict[str, Any]:  # fmt: skip
    """Statistics by key, the method each came from, and seconds per method.

    ``extra`` adds methods by name beside :data:`METHODS` (the scoring driver's oracle).
    """
    stats: dict[str, Any] = {}
    seconds: dict[str, float] = {}
    refused: dict[str, str] = {}
    for method in methods:
        fn = {**METHODS, **(extra or {})}[method]
        t0 = time.perf_counter()
        try:
            found = fn(run)
        except Refused as exc:
            found, refused[method] = {}, str(exc)
        for key, value in found.items():
            stats[key] = {**value, "method": method}
        seconds[method] = round(time.perf_counter() - t0, 4)
    return {"plant": run.plant, "tier": run.tier, "statistics": stats, "seconds": seconds,
            "refused": refused}  # fmt: skip


def compute_dir(run_dir: Path, methods: tuple[str, ...] = MODEL_FREE,
                extra: dict[str, Any] | None = None,
                served_extensions: tuple[str, ...] | None = None) -> dict[str, Any]:  # fmt: skip
    """:func:`compute` on a run directory (the visible record only).

    ``served_extensions`` is the registry's declared model description for the run.
    """
    t0 = time.perf_counter()
    run = load_run(run_dir)
    if served_extensions is not None:
        run = dataclasses.replace(run, served_extensions=tuple(served_extensions))
    out = compute(run, methods, extra)
    out["seconds"]["load"] = round(time.perf_counter() - t0 - sum(out["seconds"].values()), 4)
    return out
