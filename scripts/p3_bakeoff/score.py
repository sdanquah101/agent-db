"""Scoring side: calibrate on clean runs, name a fault or abstain, and tabulate.

**Calibration** is the power study's rule (``scripts/p2_label_tests.py``, the coordinator's
rule of 2 Dec), per (plant, tier) cell and from the clean runs only:

* each statistic is standardised against the clean runs as a robust z;
* a run's score is its largest z;
* each clean run is scored leave-one-out; the threshold is the second-largest of those
  scores, so a new clean run exceeds it with probability at most ``2 / (n + 1)``.

Two things differ from that file, neither of which touches the bound (it holds for any
score that treats the clean runs exchangeably): a two-sided statistic is folded about the
clean median first, and the robust scale is the larger of the MAD scale and the clean
upper tail's ``(q90 - median) / 1.2816`` and, for a count, its own resolution (one sample
of a flatline), so a count that is zero in most clean runs is not standardised by a zero
MAD.

**The answer** of a run is the label of its single most anomalous statistic when that
exceeds the threshold, and an abstention otherwise. A named answer is right when it is in
the run's truth label set (read from ``scenarios/*.yaml`` by the generator's index).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

MAD_FLOOR = 1e-6
Z90 = 1.2816


def load(store: Path, tag: str) -> list[dict[str, Any]]:
    """Every result of a tag; ``a+b`` merges the statistics of two tags run by run.

    A run missing from any of the merged tags is left out, so every row carries every
    method's statistics.
    """
    tags = tag.split("+")
    merged: dict[str, dict[str, Any]] = {}
    for i, name in enumerate(tags):
        seen = set()
        for p in sorted((store / "features" / name).glob("*.json")):
            row = json.loads(p.read_text())
            seen.add(p.name)
            if i == 0:
                merged[p.name] = row
            elif p.name in merged:
                merged[p.name]["statistics"].update(row["statistics"])
                merged[p.name]["seconds"].update(row["seconds"])
        merged = {k: v for k, v in merged.items() if k in seen}
    return list(merged.values())


def label_of(key: str) -> str:
    return key.split(".", 1)[0]


class Reference:
    """The clean runs' location and scale of every statistic."""

    def __init__(self, clean: list[dict[str, Any]], keys: list[str],
                 scale: str = "tail") -> None:  # fmt: skip
        """Location and scale of each of ``keys`` over the clean runs' statistics.

        ``scale`` is ``"tail"`` (the larger of the MAD scale and the upper-decile scale),
        ``"range"`` (the clean runs' largest excursion above their median: a z of 1 is
        then "as far out as the farthest clean run", statistic by statistic, which puts
        heavy- and light-tailed statistics on one footing) or ``"upper"`` (the same with
        the third-largest clean value, which one stray clean run cannot move).
        """
        self.keys = keys
        self.params: dict[str, tuple[bool, float, float, float]] = {}
        for key in keys:
            entries = [c[key] for c in clean if key in c and c[key].get("value") is not None]
            x = np.array([e["value"] for e in entries], dtype=float)
            x = x[np.isfinite(x)]
            if x.size < 5:
                continue
            two = bool(entries[0].get("two_sided", False))
            centre = float(np.median(x)) if two else 0.0
            u = np.abs(x - centre) if two else x
            med = float(np.median(u))
            mad = 1.4826 * float(np.median(np.abs(u - med)))
            tail = (float(np.quantile(u, 0.9)) - med) / Z90
            floor = float(entries[0].get("floor", 0.0))  # a count's own resolution
            if scale == "range":
                width = max(float(u.max()) - med, floor, MAD_FLOOR * max(1.0, abs(med)))
            elif scale == "upper":
                third = float(np.sort(u)[-min(3, u.size)])
                width = max(third - med, mad, floor, MAD_FLOOR * max(1.0, abs(med)))
            else:
                width = max(mad, tail, floor, MAD_FLOOR * max(1.0, abs(med)))
            self.params[key] = (two, centre, med, width)

    def z(self, stats: dict[str, Any]) -> dict[str, float]:
        """Robust z of each statistic the run and the reference both have."""
        out = {}
        for key, (two, centre, med, scale) in self.params.items():
            if key not in stats or stats[key].get("value") is None:
                continue
            x = float(stats[key]["value"])
            if not math.isfinite(x):
                continue
            u = abs(x - centre) if two else x
            out[key] = (u - med) / scale
        return out


def top(z: dict[str, float]) -> tuple[str | None, float]:
    """The most anomalous statistic and its z."""
    if not z:
        return None, -math.inf
    key = max(z, key=z.__getitem__)
    return key, z[key]


def calibrate(clean: list[dict[str, Any]], keys: list[str],
              scale: str = "tail") -> dict[str, Any]:  # fmt: skip
    """Leave-one-out clean scores and the threshold (their second largest)."""
    scores, tops = [], []
    for k, c in enumerate(clean):
        ref = Reference([o for j, o in enumerate(clean) if j != k], keys, scale)
        key, s = top(ref.z(c))
        scores.append(s)
        tops.append(key)
    ordered = sorted(scores, reverse=True)
    n = len(clean)
    return {"n_clean": n, "threshold": ordered[1] if n >= 2 else math.inf, "scores": scores,
            "tops": tops, "bound": 2 / (n + 1)}  # fmt: skip


def answer(z: dict[str, float], threshold: float, margin: float = 1.0) -> dict[str, Any]:
    """The run's answer: the top statistic's label above ``margin * threshold``, else ``none``."""
    key, s = top(z)
    raised = sorted({label_of(k) for k, v in z.items() if v > margin * threshold})
    if key is None or s <= margin * threshold:
        return {"label": "none", "statistic": key, "z": s, "raised": raised}
    return {"label": label_of(key), "statistic": key, "z": s, "raised": raised}


def cross_validated(clean: list[dict[str, Any]], keys: list[str], scale: str = "tail",
                    margin: float = 1.0) -> dict[str, int]:  # fmt: skip
    """Clean false alarms out of sample: calibrate on one half, count on the other, each way."""
    halves = (clean[0::2], clean[1::2])
    flagged = 0
    for train, test in (halves, halves[::-1]):
        tau = calibrate(train, keys, scale)["threshold"]
        ref = Reference(train, keys, scale)
        flagged += sum(1 for c in test if top(ref.z(c))[1] > margin * tau)
    return {"flagged": flagged, "n": len(clean)}


def select(keys: list[str], include: tuple[str, ...] | None) -> list[str]:
    """The statistics whose key starts with one of ``include`` (all when ``None``)."""
    if include is None:
        return keys
    return [k for k in keys if any(k.startswith(p) for p in include)]


def cell_table(rows: list[dict[str, Any]], include: tuple[str, ...] | None = None,
               reference_rows: list[dict[str, Any]] | None = None,
               margin: float = 1.0, scale: str = "tail") -> dict[str, Any]:  # fmt: skip
    """One cell's table.

    ``margin`` is the naming margin: a fault is named only when the run's score exceeds
    ``margin`` times the clean threshold. At 1 the rule is the calibration rule itself (at
    most ``2 / (n + 1)`` of clean runs named); above 1 it trades coverage for precision. The
    threshold still comes from clean runs alone.

    ``reference_rows`` are the runs the threshold comes from (their clean ones); by default
    the cell's own. Passing the development runs while scoring the final-test runs is how
    the final test is scored without its seeds setting anything.
    """
    own = reference_rows is None
    ref_rows = rows if own else reference_rows
    clean_rows = [r for r in ref_rows if r["truth"] == ["none"]]
    clean = [r["statistics"] for r in clean_rows]
    keys = select(sorted({k for c in clean for k in c}), include)
    cal = calibrate(clean, keys, scale)
    tau = cal["threshold"]
    ref = Reference(clean, keys, scale)
    per_run = []
    if own:
        for k, r in enumerate(clean_rows):
            loo = Reference([o for j, o in enumerate(clean) if j != k], keys, scale)
            per_run.append({"job": r["job"], "scenario": r["scenario"], "truth": r["truth"],
                            **answer(loo.z(r["statistics"]), tau, margin)})  # fmt: skip
    for r in rows:
        if own and r["truth"] == ["none"]:
            continue
        per_run.append({"job": r["job"], "scenario": r["scenario"], "truth": r["truth"],
                        **answer(ref.z(r["statistics"]), tau, margin)})  # fmt: skip
    by_scenario: dict[str, dict[str, Any]] = {}
    for p in per_run:
        row = by_scenario.setdefault(p["scenario"], {"truth": "+".join(p["truth"]), "runs": 0,
                                                     "right": 0, "wrong": 0, "abstain": 0,
                                                     "named": {}})  # fmt: skip
        row["runs"] += 1
        if p["label"] == "none":
            row["abstain"] += 1
        elif p["label"] in p["truth"]:
            row["right"] += 1
        else:
            row["wrong"] += 1
        if p["label"] != "none":
            row["named"][p["label"]] = row["named"].get(p["label"], 0) + 1
    faulted = [p for p in per_run if p["truth"] != ["none"]]
    cleanp = [p for p in per_run if p["truth"] == ["none"]]
    named = [p for p in faulted if p["label"] != "none"]
    right = sum(1 for p in named if p["label"] in p["truth"])
    secs = [sum(r["seconds"].values()) for r in rows]
    return {
        "n_clean": len(cleanp), "n_faulted": len(faulted), "threshold": tau, "margin": margin,
        "clean_above_threshold": sum(1 for p in cleanp if p["z"] > tau),
        "bound": cal["bound"], "n_statistics": len(keys),
        "clean_named": sum(1 for p in cleanp if p["label"] != "none"),
        "cross_validated": cross_validated(clean, keys, scale, margin) if own else None,
        "scale": scale,
        "faulted_named": len(named), "faulted_right": right,
        "precision": right / len(named) if named else None,
        "coverage": right / len(faulted) if faulted else None,
        "seconds_per_run": float(np.mean(secs)) if secs else None,
        "by_scenario": dict(sorted(by_scenario.items())), "runs": per_run,
    }  # fmt: skip


def power_by_statistic(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Per statistic: how many runs of each scenario lie beyond every clean run's value."""
    clean = [r["statistics"] for r in rows if r["truth"] == ["none"]]
    keys = sorted({k for c in clean for k in c})
    ref = Reference(clean, keys)
    zc = [ref.z(c) for c in clean]
    out: dict[str, dict[str, Any]] = {}
    for key in ref.params:
        top_clean = max((z[key] for z in zc if key in z), default=math.inf)
        counts: dict[str, list[int]] = {}
        for r in rows:
            if r["truth"] == ["none"]:
                continue
            z = ref.z(r["statistics"]).get(key)
            c = counts.setdefault(r["scenario"], [0, 0])
            c[1] += 1
            if z is not None and z > top_clean:
                c[0] += 1
        out[key] = {"clean_max_z": top_clean, "beyond": counts}
    return out


def markdown(cell: str, t: dict[str, Any]) -> list[str]:
    """One cell's table as markdown lines."""
    cv = t["cross_validated"]
    prec = "n/a" if t["precision"] is None else f"{t['precision']:.1%}"
    lines = [
        f"**{cell}** — {t['n_clean']} clean, {t['n_faulted']} faulted; {t['n_statistics']} "
        f"statistics; threshold z = {t['threshold']:.2f}; bound for a new clean run "
        f"{t['bound']:.1%}; naming margin {t['margin']:g}; scale `{t['scale']}`",
        "",
        f"- clean runs naming a fault: {t['clean_named']} of {t['n_clean']}"
        + ("" if cv is None else
           f" (leave-one-out); cross-validated halves: {cv['flagged']} of {cv['n']}")
        + f"; clean runs above the threshold itself: {t['clean_above_threshold']}",
        f"- faulted runs: named {t['faulted_named']}, right {t['faulted_right']} -> "
        f"precision {prec}, coverage {t['coverage']:.1%}",
        f"- seconds per run: {t['seconds_per_run']:.2f}",
        "",
        "| scenario | truth | runs | right | wrong fault | abstain | named as |",
        "|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    for sid, r in t["by_scenario"].items():
        named = ", ".join(f"{k} {v}" for k, v in sorted(r["named"].items())) or "-"
        lines.append(f"| {sid} | {r['truth']} | {r['runs']} | {r['right']} | {r['wrong']} | "
                     f"{r['abstain']} | {named} |")  # fmt: skip
    return [*lines, ""]


def main(argv: list[str] | None = None) -> int:
    """``--tag T [--cells B/B,C/B] [--include prefix,prefix] [--power]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.score")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--cells", default="B/B")
    ap.add_argument("--include", default=None)
    ap.add_argument("--power", action="store_true")
    a = ap.parse_args(argv)
    rows = load(a.store, a.tag)
    include = tuple(a.include.split(",")) if a.include else None
    for cell in a.cells.split(","):
        plant, tier = cell.split("/")
        mine = [r for r in rows if r["plant"] == plant and r["tier"] == tier]
        print("\n".join(markdown(cell, cell_table(mine, include))))
        if a.power:
            for key, v in power_by_statistic(mine).items():
                hits = " ".join(f"{s}:{c[0]}/{c[1]}" for s, c in sorted(v["beyond"].items())
                                if c[0])  # fmt: skip
                print(f"  {key:42s} clean max z {v['clean_max_z']:6.1f}  {hits}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
