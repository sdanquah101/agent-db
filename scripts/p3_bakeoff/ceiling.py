"""Scoring side: a coverage ceiling per scenario and cell.

"Could any threshold on these statistics have named this run?" For each faulted run, the
fault counts as **visible** when at least one statistic *of its own truth label* lies
beyond every clean run's value of that statistic. That is deliberately generous: one
statistic at a time, no joint threshold, no margin, no penalty for the other statistics
that would have to be watched as well. A run that is not visible by this test cannot be
named by any rule built on these statistics; a visible one may still not be nameable at
98 % precision. With many statistics per label a clean run passes this test by luck fairly
often, so the same count on clean-equivalent runs (S6-02) is given as the chance level.

Beside it, where the evaluator's best-case analysis has the cell
(``reports/p0_distinguishability.csv``, one run per cell, built on the truth simulation):
whether the truth label was admissible there.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import score  # noqa: E402
from scripts.p3_bakeoff.final import cell_rows  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

CLEAN_EQUIVALENT = "S6-02"


def visible_share(rows: list[dict[str, Any]], prefixes: tuple[str, ...] | None = None) -> dict:
    """Per scenario: runs with an own-label statistic beyond every clean run, and the runs."""
    clean = [r["statistics"] for r in rows if r["truth"] == ["none"]]
    keys = sorted({k for c in clean for k in c})
    if prefixes is not None:
        keys = [k for k in keys if any(k.startswith(p) for p in prefixes)]
    ref = score.Reference(clean, keys)
    top = {}
    for key in ref.params:
        zs = [z[key] for z in (ref.z(c) for c in clean) if key in z]
        top[key] = max(zs) if zs else float("inf")
    out: dict[str, list[int]] = {}
    # the chance level of each truth-label set: S6-02 runs are clean records (the truth
    # always precipitates), so how often one of them looks "visible" under a label is how
    # often a clean run would
    blank = [ref.z(r["statistics"]) for r in rows if r["scenario"] == CLEAN_EQUIVALENT]
    for r in rows:
        if r["truth"] == ["none"]:
            continue
        z = ref.z(r["statistics"])
        seen = any(v > top[k] for k, v in z.items() if score.label_of(k) in r["truth"])
        c = out.setdefault(r["scenario"], [0, 0, 0, len(blank)])
        c[0] += int(seen)
        c[1] += 1
        if c[2] == 0 and blank:
            c[2] = sum(
                any(v > top[k] for k, v in b.items() if score.label_of(k) in r["truth"])
                for b in blank
            )
    return out


def evaluator(cell: str) -> dict[str, str]:
    """Scenario -> the evaluator's verdict at the cell (admissible, not, or not representable)."""
    plant, tier = cell.split("/")
    out = {}
    with (REPO / "reports" / "p0_distinguishability.csv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["plant"] == plant and row["tier"] == tier:
                if row["truth_representable"] != "True":
                    out[row["scenario_id"]] = "not representable"
                else:
                    out[row["scenario_id"]] = "yes" if row["truth_admissible"] == "True" else "no"
    return out


def build(store: Path, tags: dict[str, str], cells: list[str]) -> dict[str, Any]:
    """``tags`` maps a column name to a feature tag (e.g. model-free, with oracle)."""
    out: dict[str, Any] = {"tags": tags, "cells": {}}
    for cell in cells:
        entry: dict[str, Any] = {"evaluator": evaluator(cell), "columns": {}}
        for name, tag in tags.items():
            rows = cell_rows(score.load(store, tag), cell)
            if rows:
                entry["columns"][name] = visible_share(rows)
        out["cells"][cell] = entry
    return out


def markdown(result: dict[str, Any]) -> list[str]:
    """One table per cell."""
    lines = ["# Coverage ceiling: the share of runs in which the fault is visible at all", "",
             "Visible = some statistic of the run's own truth label lies beyond every clean "
             "run's value of it (one statistic at a time, no margin). Development seeds. "
             "\"chance\" is the same count on the S6-02 runs, which are clean records, read "
             "under the scenario's label: what a clean run scores by luck.", ""]  # fmt: skip
    for cell, entry in result["cells"].items():
        cols = list(entry["columns"])
        lines += [f"## {cell}", "", "| scenario | " + " | ".join(cols) +
                  " | evaluator: truth admissible (one run, best case) |",
                  "|---|" + "---|" * (len(cols) + 1)]  # fmt: skip
        scenarios = sorted({s for c in entry["columns"].values() for s in c})
        for s in scenarios:
            cells_ = []
            for c in cols:
                got = entry["columns"][c].get(s)
                if got is None:
                    cells_.append("-")
                else:
                    chance = f"; chance {got[2]} / {got[3]}" if got[3] else ""
                    cells_.append(f"{got[0]} / {got[1]} ({got[0] / got[1]:.0%}{chance})")
            lines.append(f"| {s} | " + " | ".join(cells_) +
                         f" | {entry['evaluator'].get(s, 'cell not in the file')} |")  # fmt: skip
        lines.append("")
    return lines


def main(argv: list[str] | None = None) -> int:
    """``--tags "model-free=dev,with fair twins=dev+dev_fair" [--cells ..] --name N``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.ceiling")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--tags", default="model-free=dev")
    ap.add_argument("--cells", default="B/B,C/B,B/C,B/A")
    ap.add_argument("--name", default="ceiling")
    a = ap.parse_args(argv)
    tags = dict(t.split("=", 1) for t in a.tags.split(","))
    result = build(a.store, tags, a.cells.split(","))
    out = REPO / "reports" / "p3_bakeoff" / a.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "table.md").write_text("\n".join(markdown(result)) + "\n")
    (out / "table.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(markdown(result)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
