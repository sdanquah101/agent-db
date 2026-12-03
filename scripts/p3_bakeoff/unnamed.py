"""Scoring side: what no method here can name, and how small its effect is.

For a scenario and cell, every statistic of the scenario's own truth label is put on the
clean runs' scale (the robust z of ``score.Reference``: clean median 0, clean scatter 1).
The statistic whose faulted runs sit furthest out, by their median, is reported with

* the **median shift** of the faulted runs, in units of the clean scatter;
* the **largest clean value** of that statistic on the same scale: what a run must exceed
  to be visible at all;
* the share of faulted runs beyond it.

Choosing the best statistic after looking at the faulted runs flatters the fault, so a
small number here is a strong statement and a large one is not a promise. Development
seeds only; nothing here is used by a detector.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import score  # noqa: E402
from scripts.p3_bakeoff.final import cell_rows  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

ROWS = (("S5-02", "B/B"), ("S5-02", "C/B"), ("S5-02", "B/C"),
        ("S6-02", "B/B"), ("S6-02", "C/B"), ("S6-02", "B/C"),
        ("S3-02", "B/B"), ("S3-02", "C/B"), ("S3-02", "B/C"),
        ("S2-03", "B/B"), ("S8-01", "B/B"), ("S2-03", "B/C"), ("S8-01", "B/C"),
        ("S3-03", "B/B"), ("S3-03", "C/B"), ("S4-02", "B/B"), ("S4-02", "C/B"))  # fmt: skip
"""The scenarios the final tests leave unnamed, with the cells they were run in."""


def effect(rows: list[dict[str, Any]], scenario: str) -> dict[str, Any] | None:
    """The best own-label statistic of a scenario in one cell's rows, on the clean scale."""
    clean = [r["statistics"] for r in rows if r["truth"] == ["none"]]
    faulted = [r for r in rows if r["scenario"] == scenario]
    if not clean or not faulted:
        return None
    labels = set(faulted[0]["truth"])
    keys = sorted({k for c in clean for k in c if score.label_of(k) in labels})
    ref = score.Reference(clean, keys)
    zc = [ref.z(c) for c in clean]
    zf = [ref.z(r["statistics"]) for r in faulted]
    best: dict[str, Any] | None = None
    for key in ref.params:
        mine = np.array([z[key] for z in zf if key in z], dtype=float)
        theirs = np.array([z[key] for z in zc if key in z], dtype=float)
        if mine.size < len(faulted) // 2 or theirs.size < len(clean) // 2:
            continue
        row = {"statistic": key, "median_shift": float(np.median(mine)),
               "clean_max": float(theirs.max()), "beyond": int((mine > theirs.max()).sum()),
               "runs": int(mine.size), "truth": sorted(labels)}  # fmt: skip
        if best is None or row["median_shift"] > best["median_shift"]:
            best = row
    return best


def main(argv: list[str] | None = None) -> int:
    """``--tags "model-free=dev,with fair twins=dev+dev_fair" [--name unnamed]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.unnamed")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--tags", default="model-free=dev,with fair twins=dev+dev_fair")
    ap.add_argument("--name", default="unnamed")
    a = ap.parse_args(argv)
    table: list[dict[str, Any]] = []
    for item in a.tags.split(","):
        label, tag = item.split("=")
        loaded = score.load(a.store, tag)
        for scenario, cell in ROWS:
            found = effect(cell_rows(loaded, cell), scenario)
            if found is not None:
                table.append({"scenario": scenario, "cell": cell, "methods": label, **found})
    out = REPO / "reports" / "p3_bakeoff" / a.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "table.json").write_text(json.dumps(table, indent=1) + "\n")
    lines = ["# What no method here can name: the size of the effect on the clean scale", "",
             "Development seeds. For each scenario and cell, the statistic of the fault's own "
             "label whose faulted runs sit furthest from the clean runs (chosen after the "
             "fact, which flatters the fault). Shift and largest clean value are in units of "
             "the clean runs' scatter of that statistic.", "",
             "| scenario | cell | methods | best own-label statistic | median shift of the "
             "faulted runs | largest clean value | faulted runs beyond it |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    for r in table:
        lines.append(f"| {r['scenario']} | {r['cell']} | {r['methods']} | `{r['statistic']}` | "
                     f"{r['median_shift']:.2f} | {r['clean_max']:.2f} | "
                     f"{r['beyond']} / {r['runs']} |")  # fmt: skip
    (out / "table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
