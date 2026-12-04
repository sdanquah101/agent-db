"""Scoring side: the real-data exam's tables, against the criteria fixed before it.

Reads the per-window results ``exam_score.final`` wrote and reports, per dataset and arm:

* **C-T2, false alarms:** the share of untouched exam windows that are flagged (score
  beyond the clean threshold), and the share that are named. At most 5 %.
* **C-T1, precision:** among windows with an injected fault at the benchmark's own
  magnitude (size 1) that are named, the share named rightly. At least 95 %.
* **Detection against size:** the share of injected windows named, and named rightly, at
  each of the four sizes, per fault.

Every share carries its 95 % Wilson interval. The windows overlap and two Muscatine
records share a feed log and a gas meter, so they are not independent and the intervals
are too narrow; the number of non-overlapping windows is printed beside them.

A window that is flagged untouched will usually be flagged with a fault injected, whatever
the fault. Each injected table is therefore given twice: over all exam windows, and over
the windows that were silent when untouched.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import exam_layout as layout  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

OUT = REPO / "reports" / "p3_bakeoff" / "real_exam"
C_T1, C_T2 = 0.95, 0.05
ARMS = {"S": "simulation-calibrated", "H": "history-calibrated"}


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """The 95 % Wilson interval of ``k`` out of ``n``."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(c - h, 0.0), min(c + h, 1.0)


def share(k: int, n: int) -> str:
    if n == 0:
        return "0 / 0"
    lo, hi = wilson(k, n)
    return f"{k} / {n} ({100 * k / n:.1f} %; {100 * lo:.1f} % to {100 * hi:.1f} %)"


def load(store: Path) -> list[dict[str, Any]]:
    return [json.loads(p.read_text()) for p in sorted((store / "exam" / "final").glob("*.json"))]


def non_overlapping(spec: dict[str, Any], dataset: str) -> int:
    """Windows of a dataset's exam that share no position: per record, span over length."""
    total = 0
    for rec in spec["records"]:
        if rec["dataset"] != dataset or not rec["exam"]:
            continue
        length = rec["exam"][0]["length"]
        total += max(1, (len(rec["exam"]) - 1) * _step(dataset) // length + 1)
    return total


def _step(dataset: str) -> int:
    return layout.MUSCATINE_STEP_D if dataset == "muscatine" else layout.ILRI_STEP_ROWS


def summarise(rows: list[dict[str, Any]], dataset: str, arm: str) -> dict[str, Any]:
    """Counts of one dataset and arm."""
    key = f"arm_{arm}"
    mine = [r for r in rows if r["dataset"] == dataset]
    clean = [r for r in mine if r["fault"] is None]
    silent = {(r["record"], str(r["window_start"])) for r in clean if not r[key]["flagged"]}
    out: dict[str, Any] = {
        "clean": len(clean),
        "clean_flagged": sum(r[key]["flagged"] for r in clean),
        "clean_named": sum(r[key]["label"] != "none" for r in clean),
        "sizes": {}, "faults": {},
    }  # fmt: skip
    for scope in ("all", "silent"):
        for r in mine:
            if r["fault"] is None:
                continue
            if scope == "silent" and (r["record"], str(r["window_start"])) not in silent:
                continue
            named = r[key]["label"] != "none"
            right = named and r[key]["label"] == r["truth"]
            for group, name in (("sizes", str(r["size"])), ("faults", f"{r['fault']}@{r['size']}")):
                c = out[group].setdefault(scope, {}).setdefault(
                    name, {"windows": 0, "flagged": 0, "named": 0, "right": 0})  # fmt: skip
                c["windows"] += 1
                c["flagged"] += int(r[key]["flagged"])
                c["named"] += int(named)
                c["right"] += int(right)
    return out


def verdicts(s: dict[str, Any]) -> dict[str, str]:
    """Each criterion, met or failed, on the point estimate (as the decisions entry fixes it)."""
    at_one = s["sizes"].get("all", {}).get("1.0", {"named": 0, "right": 0})
    t2 = s["clean_flagged"] / s["clean"] if s["clean"] else float("nan")
    if at_one["named"] == 0:
        t1 = "C-T1 cannot be read: no fault of the benchmark's magnitude was named"
    else:
        p = at_one["right"] / at_one["named"]
        t1 = f"C-T1 {'met' if p >= C_T1 else 'FAILED'}: {share(at_one['right'], at_one['named'])}"
    flagged = share(s["clean_flagged"], s["clean"])
    t2_text = f"C-T2 {'met' if t2 <= C_T2 else 'FAILED'}: {flagged} of untouched windows flagged"
    return {"C-T1": t1, "C-T2": t2_text}


def markdown(rows: list[dict[str, Any]], spec: dict[str, Any]) -> str:
    lines = ["# The real-data exam of the model-free detectors", "",
             "Scored once, with the layout frozen by commit before any exam value was read. "
             "C-T1: a named fault is right at least 95 % of the time, at the benchmark's own "
             "magnitudes. C-T2: at most 5 % of untouched held-out windows are flagged. "
             "Intervals are 95 % Wilson and treat windows as independent, which they are not "
             "(they overlap, and the two Muscatine records share a feed log and a gas meter): "
             "the intervals are too narrow.", ""]  # fmt: skip
    for dataset in ("muscatine", "ilri"):
        free = non_overlapping(spec, dataset)
        for arm, label in ARMS.items():
            s = summarise(rows, dataset, arm)
            v = verdicts(s)
            lines += [f"## {dataset}, arm {arm} ({label})", "",
                      f"- {v['C-T2']}; named: {share(s['clean_named'], s['clean'])}. "
                      f"Non-overlapping exam windows: {free}.",
                      f"- {v['C-T1']} (named right of named, size 1, all exam windows).",
                      ""]  # fmt: skip
            for scope, title in (("all", "all exam windows"),
                                 ("silent", "windows silent when untouched")):  # fmt: skip
                lines += [f"**Injected, {title}**", "",
                          "| size | windows | flagged | named | named right | precision |",
                          "|---|---|---|---|---|---|"]  # fmt: skip
                for size, c in sorted(
                    s["sizes"].get(scope, {}).items(), key=lambda kv: float(kv[0])
                ):
                    lines.append(
                        f"| {size} | {c['windows']} | {share(c['flagged'], c['windows'])} | "
                        f"{share(c['named'], c['windows'])} | {share(c['right'], c['windows'])} | "
                        f"{share(c['right'], c['named'])} |")  # fmt: skip
                lines.append("")
            lines += ["**Per fault and size, all exam windows: named right / named / windows**", "",
                      "| fault | " + " | ".join(str(z) for z in layout.SIZES) + " |",
                      "|---|" + "---|" * len(layout.SIZES)]  # fmt: skip
            for fault in layout.FAULTS:
                cells = []
                for size in layout.SIZES:
                    c = s["faults"].get("all", {}).get(f"{fault}@{size}")
                    cells.append("-" if c is None else
                                 f"{c['right']} / {c['named']} / {c['windows']}")  # fmt: skip
                if any(c != "-" for c in cells):
                    lines.append(f"| `{fault}` | " + " | ".join(cells) + " |")
            lines.append("")
    return "\n".join(lines) + "\n"


def runs_csv(rows: list[dict[str, Any]]) -> str:
    arms = ",".join(f"{a}_{f}" for a in ("S", "H")
                    for f in ("flagged", "label", "statistic", "ratio"))  # fmt: skip
    lines = [f"dataset,record,window_start,fault,size,onset,truth,{arms}"]
    for r in rows:
        cells = [r["dataset"], r["record"], r["window_start"], r["fault"] or "", r["size"] or "",
                 "" if r["onset"] is None else r["onset"], r["truth"]]  # fmt: skip
        for arm in ("S", "H"):
            a = r[f"arm_{arm}"]
            cells += [int(a["flagged"]), a["label"], a["statistic"] or "", f"{a['ratio']:.3f}"]
        lines.append(",".join(str(c) for c in cells))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Write ``table.md``, ``table.json`` and ``runs.csv`` from the scored windows."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.exam_report")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    a = ap.parse_args(argv)
    rows = load(a.store)
    spec = json.loads((OUT / "layout.json").read_text())
    table = {d: {arm: summarise(rows, d, arm) for arm in ARMS} for d in ("muscatine", "ilri")}
    (OUT / "table.json").write_text(json.dumps(table, indent=1) + "\n")
    (OUT / "table.md").write_text(markdown(rows, spec))
    (OUT / "runs.csv").write_text(runs_csv(rows))
    print(markdown(rows, spec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
