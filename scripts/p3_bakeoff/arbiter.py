"""Method 8: the assay arbiter.

When the combiner is left between a label and "none" (a score above the clean threshold
but inside the naming margin), one requested lab assay can settle it, if there is an assay
that the suspected cause and a clean digester answer differently. The arbiter asks for
**one** assay, the one the suspected label's plan names, inside the scenario's assay
budget, and compares the answer with what clean runs' assays say on the same day.

**The plans** (a suspected label -> the assay and the day it is asked for):

==================  ====================  =========================================
suspected           assay (cost)          why it separates
==================  ====================  =========================================
``structural``      VFA speciation (2),   a digester that short-circuits carries
                    late in the record    acetate it should have consumed, always
``initial_state``   VFA speciation (2),   too little biomass leaves the first
                    in the first week     days' acids unconsumed; it heals
``influent``        VFA speciation (2),   mass the log does not show is a pulse of
                    two days after the    acids just after it arrived
                    suspected day
==================  ====================  =========================================

A suspected ``sensor`` or ``parameter`` has no plan: no single assay tells a healthy
digester with a faulty instrument from a healthy digester, and a kinetic change that
moves no channel moves no assay.

**The desk** is how an assay is asked for. It serves one (assay, day) at a time from the
book the generator recorded with the registry's own assay server, charges the catalogue's
price, and refuses past the scenario's budget. The arbiter never sees the book.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np

SPECIATION = "vfa_speciation"
READ = ("vfa_ac", "vfa_pro")
"""The acids read off a speciation; the arbiter's score is the larger of their two z."""
LATE_DAY, EARLY_DAY, AFTER_D = 150, 5, 2


class BudgetExceeded(RuntimeError):
    """An assay was asked for that the scenario's budget does not cover."""


@dataclass
class Desk:
    """Serves single assays of one run against its budget.

    Built by :func:`open_desk` on the scoring side. The book is held in a closure, not on
    this object: what a caller can do is ask, and be charged.
    """

    serve: Callable[[str, int], dict[str, float]]
    prices: dict[str, int]
    budget: int
    spent: int = 0
    asked: list[tuple[str, int]] = field(default_factory=list)

    def request(self, assay: str, day: int) -> dict[str, float]:
        """One assay on one day: channel -> reported value.

        Raises:
            BudgetExceeded: If the price is more than what is left.
            KeyError: For an assay the catalogue does not have.
        """
        price = self.prices[assay]
        if self.spent + price > self.budget:
            raise BudgetExceeded(f"{assay} costs {price}, {self.budget - self.spent} left")
        self.spent += price
        self.asked.append((assay, int(day)))
        return self.serve(assay, int(day))


def open_desk(book: dict[str, Any], budget: int | None = None) -> Desk:
    """A desk over one run's assay book (scoring side); ``budget`` overrides the book's."""
    assays = book["assays"]

    def serve(assay: str, day: int) -> dict[str, float]:
        return {channel: float(v[day]) for channel, v in assays[assay]["values"].items()}

    return Desk(serve=serve, prices={k: int(v["unit_cost"]) for k, v in assays.items()},
                budget=int(book["budget_units"] if budget is None else budget))  # fmt: skip


def plan(suspect: str, statistic_detail: dict[str, Any], horizon: int) -> tuple[str, int] | None:
    """The one assay a suspected label calls for, ``(assay, day)``, or ``None``."""
    if suspect == "structural":
        return SPECIATION, min(LATE_DAY, horizon)
    if suspect == "initial_state":
        return SPECIATION, EARLY_DAY
    if suspect == "influent":
        day = statistic_detail.get("day")
        target = str(statistic_detail.get("candidate", ""))
        if day is None and " day " in target:
            day = float(target.rsplit(" day ", 1)[1])
        if day is None or not np.isfinite(day):
            return None
        return SPECIATION, int(np.clip(round(float(day)) + AFTER_D, 0, horizon))
    return None


@dataclass(frozen=True)
class CleanAssays:
    """What clean runs' assays say, per (assay channel, day): the log-values of each run."""

    values: dict[str, np.ndarray]
    """Channel -> ``(n_clean, n_days)`` of log assay values."""

    @classmethod
    def from_books(cls, books: list[dict[str, Any]], assay: str = SPECIATION) -> CleanAssays:
        """Stack the clean development runs' books (scoring side)."""
        out = {}
        for channel in books[0]["assays"][assay]["values"]:
            rows = [np.asarray(b["assays"][assay]["values"][channel], dtype=float) for b in books]
            n = min(r.size for r in rows)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[channel] = np.log(np.stack([r[:n] for r in rows]))
        return cls(out)

    def z(self, channel: str, day: int, value: float) -> float:
        """How far above the clean assays of that day one answer is, in their robust sd."""
        ref = self.values[channel][:, min(int(day), self.values[channel].shape[1] - 1)]
        ref = ref[np.isfinite(ref)]
        med = float(np.median(ref))
        sd = 1.4826 * float(np.median(np.abs(ref - med)))
        if not (value > 0) or sd <= 0:
            return 0.0
        return (float(np.log(value)) - med) / sd

    def threshold(self, day: int, channels: tuple[str, ...] = READ) -> float:
        """The largest clean score of that day: an answer has to beat every clean assay."""
        scores = []
        for i in range(next(iter(self.values.values())).shape[0]):
            zs = []
            for channel in channels:
                col = self.values[channel]
                d = min(int(day), col.shape[1] - 1)
                rest = np.delete(col[:, d], i)
                rest = rest[np.isfinite(rest)]
                med = float(np.median(rest))
                sd = 1.4826 * float(np.median(np.abs(rest - med)))
                zs.append((col[i, d] - med) / sd if sd > 0 and np.isfinite(col[i, d]) else 0.0)
            scores.append(max(zs))
        return float(max(scores))


def arbitrate(suspect: str, detail: dict[str, Any], desk: Desk, clean: CleanAssays,
              horizon: int) -> dict[str, Any]:  # fmt: skip
    """Ask for the one assay the suspected label calls for, and say what it settles.

    Returns ``settled`` (``"named"`` when the assay confirms the suspect, ``"cleared"``
    when it reads like a clean digester, ``"no_plan"`` or ``"no_budget"`` otherwise),
    the label to answer with, and what was asked.
    """
    step = plan(suspect, detail, horizon)
    if step is None:
        return {"settled": "no_plan", "label": "none", "asked": None}
    assay, day = step
    try:
        answer = desk.request(assay, day)
    except BudgetExceeded:
        return {"settled": "no_budget", "label": "none", "asked": step}
    z = max(clean.z(channel, day, answer[channel]) for channel in READ if channel in answer)
    confirmed = z > clean.threshold(day)
    return {"settled": "named" if confirmed else "cleared",
            "label": suspect if confirmed else "none", "asked": step, "z": float(z),
            "units": desk.spent}  # fmt: skip
