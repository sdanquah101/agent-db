"""Scoring side: the frozen detector on seeds it has not seen, and the arbiter after it.

For every cell: the combiner is designed and frozen on the cell's **development** rows
(its statistic list, the clean runs' location and scale, the threshold, the margin), then
applied to the **final-test** rows and to the held-out **variant** rows. Nothing of those
seeds sets anything. For the runs the combiner leaves in the band between the threshold
and the margin, the arbiter asks for one assay through a metered desk.

Reported per cell and per fault type: runs, right, wrong fault, abstentions, clean false
alarms, precision, coverage, seconds per run; and for the arbiter, how often one assay
settles a band case and which way.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import arbiter, combiner, score  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

FAMILIES = {
    "methods 1-3": ("sensor.vph_", "sensor.fos_alk", "sensor.cod_vs", "sensor.saw", "sensor.flat:",
                    "sensor.step:", "sensor.drift:", "sensor.gas_step", "sensor.missing_",
                    "influent.assay_", "influent.feed_", "influent.gas_burst", "influent.ts_trend",
                    "initial_state.early", "parameter.gas_solids", "structural.level:",
                    "structural.flow_slope", "structural.yield_level"),
    "twins+signatures": ("sensor.twin_", "sensor.sig_", "influent.twin_", "influent.sig_",
                    "initial_state.twin_", "initial_state.sig_", "parameter.twin_",
                    "parameter.sig_", "structural.twin_", "structural.sig_"),
}  # fmt: skip
"""Statistic families by key prefix: the model-free specialists and the model-based ones.
The model-based keys are the same for the fair backend and the oracle; which one a table
holds is decided by the tag its rows were computed under (``*_fair`` or ``*_oracle``), and
the report folder says so in its name."""


def cell_rows(rows: list[dict[str, Any]], cell: str) -> list[dict[str, Any]]:
    plant, tier = cell.split("/")
    return [r for r in rows if r["plant"] == plant and r["tier"] == tier]


def books(store: Path, rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Job -> its assay book, for the rows that have one."""
    out = {}
    for r in rows:
        p = store / "assays" / f"{r['job']}.json"
        if p.is_file():
            out[r["job"]] = json.loads(p.read_text())
    return out


def with_arbiter(store: Path, table: dict[str, Any], rows: list[dict[str, Any]],
                 clean: arbiter.CleanAssays | None, horizon: int) -> dict[str, Any]:  # fmt: skip
    """Send every band run to the arbiter; returns the outcome counts and the changed answers."""
    stats_of = {r["job"]: r["statistics"] for r in rows}
    book_of = books(store, rows)
    out: dict[str, Any] = dict.fromkeys(
        ("band", "asked", "named_right", "named_wrong", "cleared_right", "cleared_missed",
         "no_plan", "no_budget", "no_book"), 0)  # fmt: skip
    out["cases"] = []
    for p in table["runs"]:
        if not p["band"]:
            continue
        out["band"] += 1
        if clean is None or p["job"] not in book_of:
            out["no_book"] += 1
            continue
        desk = arbiter.open_desk(book_of[p["job"]])
        detail = stats_of[p["job"]].get(p["statistic"], {})
        verdict = arbiter.arbitrate(p["suspect"], detail, desk, clean, horizon)
        truth = set(p["truth"])
        if verdict["settled"] in ("no_plan", "no_budget"):
            out[verdict["settled"]] += 1
        else:
            out["asked"] += 1
            if verdict["settled"] == "named":
                out["named_right" if verdict["label"] in truth else "named_wrong"] += 1
            else:
                out["cleared_right" if p["suspect"] not in truth else "cleared_missed"] += 1
        out["cases"].append({"job": p["job"], "truth": p["truth"], "suspect": p["suspect"],
                             **{k: v for k, v in verdict.items() if k != "asked"},
                             "asked": verdict["asked"]})  # fmt: skip
    return out


def evaluate(store: Path, dev_tag: str, test_tag: str, cells: list[str],
             families: tuple[str, ...] = ("methods 1-3",),
             margin: float = combiner.MARGIN) -> dict[str, Any]:  # fmt: skip
    """Freeze each cell's detector on ``dev_tag`` and score ``test_tag`` with it."""
    dev, test = score.load(store, dev_tag), score.load(store, test_tag)
    among = tuple(p for f in families for p in FAMILIES[f])
    out: dict[str, Any] = {"dev_tag": dev_tag, "test_tag": test_tag, "families": list(families),
                           "margin": margin, "cells": {}}  # fmt: skip
    for cell in cells:
        d, t = cell_rows(dev, cell), cell_rows(test, cell)
        if not d or not t:
            continue
        keys = combiner.select(d, among=among)
        if not keys:
            continue
        detector = combiner.fit(d, keys, margin)
        table = combiner.table(detector, t)
        clean_books = [b for r in d if r["truth"] == ["none"]
                       for b in [books(store, [r]).get(r["job"])] if b]  # fmt: skip
        clean = arbiter.CleanAssays.from_books(clean_books) if len(clean_books) >= 20 else None
        table["arbiter"] = with_arbiter(store, table, t, clean, 200)
        table["arbiter"]["clean_books"] = len(clean_books)
        secs = [sum(v for k, v in r["seconds"].items()) for r in t]
        table["seconds_per_run"] = float(np.mean(secs)) if secs else None
        out["cells"][cell] = table
    return out


def markdown(result: dict[str, Any]) -> list[str]:
    """The tables as markdown."""
    head = f"# Frozen on `{result['dev_tag']}`, scored on `{result['test_tag']}` "
    lines = [head + f"({', '.join(result['families'])}; naming margin {result['margin']:g})", ""]
    if "oracle" in result["test_tag"] or "oracle" in result["dev_tag"]:
        lines += ["**ORACLE UPPER BOUND, not a workflow result.** The twins and signatures in "
                  "these tables are built with the truth model and the generator's "
                  "distributions (`scripts/p3_bakeoff/oracle.py`), which no workflow is given.",
                  ""]  # fmt: skip
    elif "fair" in result["test_tag"]:
        lines += ["FAIR twins and signatures: the registry's fitted model, declared ranges, and "
                  "the run's own assays (`scripts/p3_bakeoff/served.py`).", ""]  # fmt: skip
    for cell, t in result["cells"].items():
        prec = "n/a" if t["precision"] is None else f"{t['precision']:.1%}"
        a = t["arbiter"]
        lines += [
            f"## {cell}", "",
            f"- {t['n_statistics']} statistics entered: " + ", ".join(f"`{k}`" for k in
                                                                     t["statistics"]),
            f"- clean runs naming a fault: {t['clean_named']} of {t['n_clean']} "
            f"(above the threshold itself: {t['clean_above_threshold']}; its bound "
            f"{t['bound']:.1%})",
            f"- faulted runs: named {t['faulted_named']}, right {t['faulted_right']} -> "
            f"precision {prec}, coverage {t['coverage']:.1%}",
            f"- seconds per run: {t['seconds_per_run']:.2f}",
            f"- arbiter: {a['band']} band runs; asked one assay on {a['asked']} "
            f"(named right {a['named_right']}, named wrong {a['named_wrong']}, cleared rightly "
            f"{a['cleared_right']}, cleared a true suspect {a['cleared_missed']}); no plan "
            f"{a['no_plan']}, no budget {a['no_budget']}, no book {a['no_book']}",
            "",
            "| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |",
            "|---|---|---|---|---|---|---|---|",
        ]  # fmt: skip
        for sid, r in t["by_scenario"].items():
            named = ", ".join(f"{k} {v}" for k, v in sorted(r["named"].items())) or "-"
            lines.append(f"| {sid} | {r['truth']} | {r['runs']} | {r['right']} | {r['wrong']} | "
                         f"{r['abstain']} | {r['band']} | {named} |")  # fmt: skip
        lines.append("")
    return lines


def write(result: dict[str, Any], out_dir: Path) -> None:
    """``table.md``, ``table.json`` and ``runs.csv`` under ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "table.md").write_text("\n".join(markdown(result)) + "\n")
    slim = {**result, "cells": {c: {k: v for k, v in t.items() if k != "runs"}
                                for c, t in result["cells"].items()}}  # fmt: skip
    (out_dir / "table.json").write_text(json.dumps(slim, indent=1, default=str) + "\n")
    with (out_dir / "runs.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "job", "scenario", "truth", "answer", "suspect", "statistic",
                    "z_over_threshold", "band", "second"])  # fmt: skip
        for cell, t in result["cells"].items():
            for p in t["runs"]:
                second = p["second"]["label"] if p["second"] else ""
                w.writerow([cell, p["job"], p["scenario"], "+".join(p["truth"]), p["label"],
                            p["suspect"] or "", p["statistic"] or "", f"{p['ratio']:.3f}",
                            int(p["band"]), second])  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    """``--dev TAG --test TAG --name N [--cells ..] [--families "methods 1-3,twins+signatures"]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.final")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--dev", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--cells", default="B/B,C/B,B/C,B/A")
    ap.add_argument("--families", default="methods 1-3")
    ap.add_argument("--margin", type=float, default=combiner.MARGIN)
    a = ap.parse_args(argv)
    result = evaluate(a.store, a.dev, a.test, a.cells.split(","), tuple(a.families.split(",")),
                      a.margin)  # fmt: skip
    write(result, REPO / "reports" / "p3_bakeoff" / a.name)
    for cell, t in result["cells"].items():
        prec = "n/a" if t["precision"] is None else f"{t['precision']:.1%}"
        print(f"{cell}: clean {t['clean_named']}/{t['n_clean']}, named {t['faulted_named']}, "
              f"right {t['faulted_right']}, precision {prec}, coverage {t['coverage']:.1%}, "
              f"band {t['arbiter']['band']}")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
