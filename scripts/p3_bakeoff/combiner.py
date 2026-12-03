"""Method 9, scoring side: the combiner. One joint threshold, explain-away, a frozen design.

**Which specialists enter** is decided on the development seeds, by one stated rule: a
statistic enters when, on some development scenario whose truth carries the statistic's
own label, it puts at least :data:`MIN_POWER` of that scenario's runs beyond every clean
run. A statistic with no power only raises the joint threshold for the others. The rule
reads faulted development outcomes to *choose statistics*; it sets no threshold.

**One joint threshold** over the entered statistics: the power study's rule
(:mod:`scripts.p3_bakeoff.score`), so at most ``2 / (n + 1)`` of clean runs exceed it, and a
naming margin above it.

**Explain-away.** One fault trips several specialists; it is named once, by the most
anomalous. A *second* label is switched off (:data:`SECOND_LABEL`); when on, it is reported
only when a statistic of another label clears the
naming margin too, and for the signature families the value used there is the one
conditional on the leading cause (``given``), so a cause already explained is not counted
again.

**Frozen for the final test.** :func:`fit` keeps the development clean runs' location and
scale, the threshold, the margin and the statistic list. :func:`decide` applies them to a
run's statistics and nothing of the final-test seeds sets anything.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from scripts.p3_bakeoff import score

MIN_POWER = 0.25
SCALE = "upper"
MARGIN = 1.75
SECOND_LABEL = False
"""Whether a second label is reported. **Off** (the coordinator's ruling, 2026-12-03): on
the first final test all 7 second labels at C/B were wrong, because the conditioning on
the leading cause reaches the signature families and not the plain twin step statistics.
The code path stays, behind this switch, for whoever fixes that."""


def select(rows: list[dict[str, Any]], min_power: float = MIN_POWER,
           among: tuple[str, ...] | None = None) -> list[str]:  # fmt: skip
    """The statistics with demonstrated power on their own label (development rows of a cell)."""
    truth_of = {r["scenario"]: set(r["truth"]) for r in rows}
    keep = []
    for key, v in score.power_by_statistic(rows).items():
        if among is not None and not any(key.startswith(p) for p in among):
            continue
        for scenario, (beyond, runs) in v["beyond"].items():
            if score.label_of(key) in truth_of[scenario] and runs and beyond / runs >= min_power:
                keep.append(key)
                break
    return sorted(keep)


@dataclass(frozen=True)
class Detector:
    """A cell's frozen detector."""

    keys: tuple[str, ...]
    reference: score.Reference
    threshold: float
    margin: float
    n_clean: int

    @property
    def bound(self) -> float:
        """The clean false-alarm bound of the threshold itself, ``2 / (n + 1)``."""
        return 2 / (self.n_clean + 1)


def fit(rows: list[dict[str, Any]], keys: list[str], margin: float = MARGIN,
        scale: str = SCALE) -> Detector:  # fmt: skip
    """Freeze a detector from a cell's development rows (its clean runs set the threshold)."""
    clean = [r["statistics"] for r in rows if r["truth"] == ["none"]]
    cal = score.calibrate(clean, keys, scale)
    return Detector(tuple(keys), score.Reference(clean, keys, scale), float(cal["threshold"]),
                    float(margin), len(clean))  # fmt: skip


def conditional(stats: dict[str, Any], lead_key: str) -> dict[str, Any]:
    """The statistics with each signature family replaced by its value given the lead."""
    out = {}
    for key, entry in stats.items():
        given = entry.get("given") if isinstance(entry, dict) else None
        if key != lead_key and given and given.get("lead") == lead_key:
            out[key] = {**entry, "value": given["value"]}
        else:
            out[key] = entry
    return out


def decide(detector: Detector, stats: dict[str, Any],
           second_label: bool | None = None) -> dict[str, Any]:  # fmt: skip
    """Name a fault, abstain, or flag the band between the threshold and the margin.

    Returns ``label`` (``none`` for an abstention), the statistic behind it, its z as a
    multiple of the threshold (``ratio``), ``band`` (above the threshold, inside the
    margin: the arbiter's cases), and ``second`` (another label that clears the margin
    after explain-away, or ``None``).
    """
    z = detector.reference.z(stats)
    key, top = score.top(z)
    tau, bar = detector.threshold, detector.margin * detector.threshold
    out: dict[str, Any] = {"label": "none", "statistic": key, "z": top,
                           "ratio": top / tau if tau > 0 else float("inf"),
                           "band": False, "second": None, "suspect": None}  # fmt: skip
    if key is None or top <= tau:
        return out
    label = score.label_of(key)
    out["suspect"] = label
    if top <= bar:
        out["band"] = True
        return out
    out["label"] = label
    if not (SECOND_LABEL if second_label is None else second_label):
        return out
    z2 = detector.reference.z(conditional(stats, key))
    others = {k: v for k, v in z2.items() if score.label_of(k) != label}
    k2, s2 = score.top(others)
    if k2 is not None and s2 > bar:
        out["second"] = {"label": score.label_of(k2), "statistic": k2, "z": s2}
    return out


def table(detector: Detector, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Apply a frozen detector to rows it did not see and tabulate (the final-test path)."""
    per_run = [{"job": r["job"], "scenario": r["scenario"], "truth": r["truth"],
                **decide(detector, r["statistics"])} for r in rows]  # fmt: skip
    by: dict[str, dict[str, Any]] = {}
    for p in per_run:
        row = by.setdefault(p["scenario"], {"truth": "+".join(p["truth"]), "runs": 0, "right": 0,
                                            "wrong": 0, "abstain": 0, "band": 0, "second": 0,
                                            "named": {}})  # fmt: skip
        row["runs"] += 1
        row["band"] += int(p["band"])
        row["second"] += int(p["second"] is not None)
        if p["label"] == "none":
            row["abstain"] += 1
        else:
            row["right" if p["label"] in p["truth"] else "wrong"] += 1
            row["named"][p["label"]] = row["named"].get(p["label"], 0) + 1
    faulted = [p for p in per_run if p["truth"] != ["none"]]
    clean = [p for p in per_run if p["truth"] == ["none"]]
    named = [p for p in faulted if p["label"] != "none"]
    right = sum(1 for p in named if p["label"] in p["truth"])
    return {
        "n_clean": len(clean), "n_faulted": len(faulted), "threshold": detector.threshold,
        "margin": detector.margin, "bound": detector.bound, "n_statistics": len(detector.keys),
        "statistics": list(detector.keys),
        "clean_named": sum(1 for p in clean if p["label"] != "none"),
        "clean_above_threshold": sum(1 for p in clean if p["z"] > detector.threshold),
        "faulted_named": len(named), "faulted_right": right,
        "precision": right / len(named) if named else None,
        "coverage": right / len(faulted) if faulted else None,
        "by_scenario": dict(sorted(by.items())), "runs": per_run,
    }  # fmt: skip
