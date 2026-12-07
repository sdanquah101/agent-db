"""Scoring side: the bake-off's tables, with P0 and the generic statistics beside them.

Writes, under ``reports/p3_bakeoff/<name>/``: ``table.md`` (one table per cell and
statistic set), ``table.json`` and ``runs.csv`` (one row per run and statistic set: the
answer, the statistic behind it and its z, so every table can be recomputed).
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
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

SETS: dict[str, tuple[str, ...] | None] = {
    "all": None,
    "method1_virtual_ph": ("sensor.vph_", "sensor.fos_alk", "sensor.cod_vs"),
    "method2_sawtooth": ("sensor.saw:", "sensor.sawc:", "sensor.flat:", "sensor.step:",
                         "sensor.drift:"),
    "method3_balances": ("influent.", "initial_state.", "parameter.", "structural.",
                         "sensor.gas_step", "sensor.missing_"),
    "core": ("sensor.saw:ph", "sensor.flat:", "sensor.vph_level", "sensor.vph_spread",
             "sensor.missing_clustered", "influent.ts_trend:", "structural.level:cod_total",
             "structural.level:vfa_ac", "structural.yield_level", "initial_state.early:h2_offgas",
             "initial_state.early:vfa_ac", "initial_state.early:vfa_pro"),
}  # fmt: skip
"""Statistic sets by key prefix. ``core`` is the set chosen on the development seeds."""


def p0_rows(plant: str, tier: str, scenarios: set[str]) -> list[dict[str, str]]:
    """P0's committed sweep (replicate 0) on the cell's scenarios."""
    out = []
    with (REPO / "reports" / "p0_sweep_scored.csv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["plant"] == plant and row["tier"] == tier and row["scenario_id"] in scenarios:
                out.append({"scenario": row["scenario_id"], "truth": row["truth_label"],
                            "label": row["final_label"],
                            "right": row["primary_in_truth"] == "True"})  # fmt: skip
    return sorted(out, key=lambda r: r["scenario"])


def build(store: Path, tag: str, cells: list[str], sets: list[str], margin: float = 1.0,
          scale: str = "tail") -> dict[str, Any]:  # fmt: skip
    """Every (cell, statistic set) table of a tag."""
    rows = score.load(store, tag)
    out: dict[str, Any] = {"tag": tag, "cells": {}}
    for cell in cells:
        plant, tier = cell.split("/")
        mine = [r for r in rows if r["plant"] == plant and r["tier"] == tier]
        if not mine:
            continue
        tables = {
            name: score.cell_table(mine, SETS[name], margin=margin, scale=scale) for name in sets
        }
        scenarios = {r["scenario"] for r in mine}
        out["cells"][cell] = {"tables": tables, "p0": p0_rows(plant, tier, scenarios),
                              "power": score.power_by_statistic(mine)}  # fmt: skip
    return out


def write(report: dict[str, Any], out_dir: Path) -> None:
    """``table.md``, ``table.json`` and ``runs.csv``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"# P3 bake-off: `{report['tag']}`", ""]
    csv_rows = []
    for cell, c in report["cells"].items():
        lines += [f"## Cell {cell}", ""]
        for name, t in c["tables"].items():
            lines += [f"### Statistic set `{name}`", "", *score.markdown(cell, t)]
            for p in t["runs"]:
                csv_rows.append([cell, name, p["job"], p["scenario"], "+".join(p["truth"]),
                                 p["label"], p["statistic"] or "", f"{p['z']:.3f}",
                                 f"{t['threshold']:.3f}"])  # fmt: skip
        faulted = [r for r in c["p0"] if r["truth"] != "none"]
        right = sum(1 for r in faulted if r["right"])
        lines += ["### Beside it: P0 (committed sweep, replicate 0)", "",
                  f"P0 names the right fault in {right} of {len(faulted)} of this cell's faulted "
                  "scenarios (one run each).", "",
                  "| scenario | truth | P0's label | right |", "|---|---|---|---|"]  # fmt: skip
        lines += [f"| {r['scenario']} | {r['truth']} | {r['label']} | "
                  f"{'yes' if r['right'] else 'no'} |" for r in c["p0"]]  # fmt: skip
        lines += ["", "### Single-statistic power", "",
                  "Runs of each scenario beyond every clean run's value of the statistic "
                  "(statistics with no such run are left out).", "",
                  "| statistic | clean max z | scenarios (beyond/runs) |",
                  "|---|---|---|"]  # fmt: skip
        for key, v in c["power"].items():
            hits = ", ".join(f"{s} {b}/{n}" for s, (b, n) in sorted(v["beyond"].items()) if b)
            if hits:
                lines.append(f"| `{key}` | {v['clean_max_z']:.1f} | {hits} |")
        lines.append("")
    (out_dir / "table.md").write_text("\n".join(lines) + "\n")
    slim = {"tag": report["tag"], "cells": {
        cell: {"p0": c["p0"], "tables": {n: {k: v for k, v in t.items() if k != "runs"}
                                         for n, t in c["tables"].items()}}
        for cell, c in report["cells"].items()}}  # fmt: skip
    (out_dir / "table.json").write_text(json.dumps(slim, indent=1, default=str) + "\n")
    with (out_dir / "runs.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "set", "job", "scenario", "truth", "answer", "statistic", "z",
                    "threshold"])  # fmt: skip
        w.writerows(csv_rows)


def main(argv: list[str] | None = None) -> int:
    """``--tag T --name N [--cells B/B,...] [--sets all,core] [--margin 1.5]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.report")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--cells", default="B/B")
    ap.add_argument("--sets", default=",".join(SETS))
    ap.add_argument("--margin", type=float, default=1.0)
    ap.add_argument("--scale", default="tail", choices=["tail", "range", "upper"])
    a = ap.parse_args(argv)
    report = build(a.store, a.tag, a.cells.split(","), a.sets.split(","), a.margin, a.scale)
    write(report, REPO / "reports" / "p3_bakeoff" / a.name)
    for cell, c in report["cells"].items():
        for name, t in c["tables"].items():
            prec = "n/a" if t["precision"] is None else f"{t['precision']:.0%}"
            print(
                f"{cell} {name:20s} clean {t['clean_named']}/{t['n_clean']} named "
                f"{t['faulted_named']} right {t['faulted_right']} precision {prec} "
                f"coverage {t['coverage']:.0%}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
