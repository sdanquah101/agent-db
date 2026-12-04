"""Scoring side: the real-data exam's tables, against the criteria fixed before it.

Reads the per-window results ``exam_score.final`` wrote and reports, per dataset and arm:

Read under the coordinator's five rulings of 2026-12-04 (PR #65, before any score): arm H
is the primary reading at Muscatine and arm S the zero-shot row; ILRI gets words, not
numbers; shared-series faults at Muscatine are counted per plant window; what 26
overlapping windows can show for C-T2 is said beside the result; every flagged untouched
window is listed.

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
ARMS = {"H": "history-calibrated", "S": "simulation-calibrated"}
PRIMARY = {"muscatine": "H"}
"""The arm the criteria are read on (the coordinator's ruling 1, 2026-12-04): at Muscatine a
threshold set from the plant's own healthy record; arm S is the zero-shot row beside it."""
SHARED = ("gas_meter_scale", "delivery_deleted", "feed_relabelled")
"""Faults on series the two Muscatine records share (the biogas and the feed log): their
unit is the plant window, named once whichever record names it (ruling 3)."""
ILRI_TEXT = {
    "H": "not supportable (5 overlapping history windows per digester)",
    "S": "no namings; abstains by construction",
}
"""What is written for ILRI instead of a number (ruling 2)."""
CAN_SHOW = (
    '26 overlapping windows (6 that do not overlap) can refute "at most 5 %" but can '
    "barely confirm it: 0 flagged of 26 still has a Wilson upper bound of 12.9 %."
)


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


def plant_windows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Muscatine's shared-series faults as plant windows: one row per window, fault and size.

    A plant window is flagged if either record's is, and named if either record names it;
    it is named rightly only if every record that names it names the fault's own label.
    Rows of other faults, of clean windows and of other datasets pass through unchanged.
    """
    out, merged = [], {}
    for r in rows:
        if r["dataset"] != "muscatine" or r["fault"] not in SHARED:
            out.append(r)
            continue
        key = (str(r["window_start"]), r["fault"], r["size"])
        m = merged.get(key)
        if m is None:
            merged[key] = {**r, "record": "plant", "onset": None,
                           **{f"arm_{a}": dict(r[f"arm_{a}"]) for a in ARMS}}  # fmt: skip
            continue
        for a in ARMS:
            mine, theirs = m[f"arm_{a}"], r[f"arm_{a}"]
            mine["flagged"] = mine["flagged"] or theirs["flagged"]
            mine["ratio"] = max(mine["ratio"], theirs["ratio"])
            labels = [x for x in (mine["label"], theirs["label"]) if x != "none"]
            wrong = [x for x in labels if x != r["truth"]]
            mine["label"] = wrong[0] if wrong else (labels[0] if labels else "none")
    return out + list(merged.values())


def summarise(rows: list[dict[str, Any]], dataset: str, arm: str) -> dict[str, Any]:
    """Counts of one dataset and arm (pass ``plant_windows(rows)`` for the plant unit)."""
    key = f"arm_{arm}"
    mine = [r for r in rows if r["dataset"] == dataset]
    clean = [r for r in mine if r["fault"] is None]
    silent = {(r["record"], str(r["window_start"])) for r in clean if not r[key]["flagged"]}
    loud = {str(r["window_start"]) for r in clean if r[key]["flagged"]}
    silent |= {("plant", str(r["window_start"])) for r in clean
               if str(r["window_start"]) not in loud}  # fmt: skip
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


def _size_table(s: dict[str, Any], scope: str) -> list[str]:
    lines = ["| size | units | flagged | named | named right | precision |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    for size, c in sorted(s["sizes"].get(scope, {}).items(), key=lambda kv: float(kv[0])):
        lines.append(
            f"| {size} | {c['windows']} | {share(c['flagged'], c['windows'])} | "
            f"{share(c['named'], c['windows'])} | {share(c['right'], c['windows'])} | "
            f"{share(c['right'], c['named'])} |")  # fmt: skip
    return [*lines, ""]


def _fault_table(s: dict[str, Any]) -> list[str]:
    lines = ["| fault | " + " | ".join(str(z) for z in layout.SIZES) + " |",
             "|---|" + "---|" * len(layout.SIZES)]  # fmt: skip
    for fault in layout.FAULTS:
        cells = []
        for size in layout.SIZES:
            c = s["faults"].get("all", {}).get(f"{fault}@{size}")
            cells.append("-" if c is None else f"{c['right']} / {c['named']} / {c['windows']}")
        if any(c != "-" for c in cells):
            lines.append(f"| `{fault}` | " + " | ".join(cells) + " |")
    return [*lines, ""]


def flagged_untouched(rows: list[dict[str, Any]], spec: dict[str, Any], dataset: str,
                      arm: str) -> list[str]:  # fmt: skip
    """Every untouched exam window an arm flags: record, dates, statistic, ratio."""
    ends = {(rec["record"], str(w["start"])): w["end"] for rec in spec["records"]
            if rec["dataset"] == dataset for w in rec["exam"]}  # fmt: skip
    got = [r for r in rows if r["dataset"] == dataset and r["fault"] is None
           and r[f"arm_{arm}"]["flagged"]]  # fmt: skip
    if not got:
        return ["No untouched exam window is flagged.", ""]
    lines = ["| record | window | statistic | ratio to the threshold | answer |",
             "|---|---|---|---|---|"]  # fmt: skip
    for r in sorted(got, key=lambda r: (r["record"], str(r["window_start"]))):
        a = r[f"arm_{arm}"]
        named = a["label"] if a["label"] != "none" else f"abstains (suspect: {a['suspect']})"
        lines.append(f"| {r['record']} | {r['window_start']} to "
                     f"{ends[(r['record'], str(r['window_start']))]} | `{a['statistic']}` | "
                     f"{a['ratio']:.2f} | {named} |")  # fmt: skip
    return [*lines, ""]


def _was_quiet(row: dict[str, Any], quiet: set, both: set) -> bool:
    start = str(row["window_start"])
    return start in both if row["record"] == "plant" else (row["record"], start) in quiet


def newly_named(rows: list[dict[str, Any]], dataset: str, arm: str) -> list[str]:
    """Per fault and size: units named with the fault injected that were not named untouched.

    **Added after the score**, when it turned out that nearly every naming of an injected
    window repeats what the same window says untouched. It is the count of namings the
    injected fault itself caused; it changes no criterion.
    """
    key = f"arm_{arm}"
    clean = [r for r in rows if r["dataset"] == dataset and r["fault"] is None]
    quiet = {(r["record"], str(r["window_start"])) for r in clean if r[key]["label"] == "none"}
    starts = {w for _, w in quiet}
    both = {w for w in starts if sum(1 for q in quiet if q[1] == w) == 2}
    lines = ["| fault | " + " | ".join(str(z) for z in layout.SIZES) + " |",
             "|---|" + "---|" * len(layout.SIZES)]  # fmt: skip
    for fault in layout.FAULTS:
        cells = []
        for size in layout.SIZES:
            mine = [r for r in plant_windows(rows) if r["dataset"] == dataset
                    and r["fault"] == fault and r["size"] == size]  # fmt: skip
            was_quiet = [r for r in mine if _was_quiet(r, quiet, both)]
            named = [r for r in was_quiet if r[key]["label"] != "none"]
            right = sum(r[key]["label"] == r["truth"] for r in named)
            cells.append(f"{right} / {len(named)} / {len(was_quiet)}" if mine else "-")
        if any(c != "-" for c in cells):
            lines.append(f"| `{fault}` | " + " | ".join(cells) + " |")
    return [*lines, ""]


def markdown(rows: list[dict[str, Any]], spec: dict[str, Any]) -> str:
    units = plant_windows(rows)
    lines = [
        "# The real-data exam of the model-free detectors", "",
        "Scored once, with the layout frozen by commit before any exam value was read. "
        "**C-T1**: a named fault is right at least 95 % of the time, at the benchmark's own "
        "magnitudes (size 1). **C-T2**: at most 5 % of untouched held-out windows are flagged. "
        "The claim is the point estimate; the 95 % Wilson interval is beside it and treats "
        "windows as independent, which they are not (they overlap), so it is too narrow.", "",
        "**Units.** A pH fault is counted per digester window (26 at Muscatine). The gas-meter "
        "scale, the deleted delivery and the relabelled feed act on series the two Muscatine "
        "records share, so their unit is the **plant window** (13): both records are scored, "
        "and a plant window is named once whichever record names it, rightly only if every "
        "record that names it is right. The per-record counts follow each table.", "",
        "## Muscatine", "",
    ]  # fmt: skip
    free = non_overlapping(spec, "muscatine")
    for arm, label in ARMS.items():
        role = ("the primary reading of the criteria" if PRIMARY["muscatine"] == arm
                else "the zero-shot row: no real record in its thresholds")  # fmt: skip
        s, raw = summarise(units, "muscatine", arm), summarise(rows, "muscatine", arm)
        v = verdicts(s)
        clean = [r for r in rows if r["dataset"] == "muscatine" and r["fault"] is None]
        plants = {str(r["window_start"]) for r in clean}
        loud = {str(r["window_start"]) for r in clean if r[f"arm_{arm}"]["flagged"]}
        lines += [
            f"### Arm {arm}, {label} ({role})", "",
            f"- **{v['C-T2']}** (per digester window; named: "
            f"{share(s['clean_named'], s['clean'])}). As plant windows: {len(loud)} of "
            f"{len(plants)} flagged in at least one digester. Windows that do not overlap: "
            f"{free}. {CAN_SHOW}",
            f"- **{v['C-T1']}** (named right of named, size 1, all exam windows, the units "
            "above).", "",
            "**Injected, all exam windows**", "", *_size_table(s, "all"),
            "**Injected, windows silent when untouched** (not flagged in either digester for a "
            "plant window; empty if every untouched window is flagged)", "",
            *_size_table(s, "silent"),
            "**Per fault and size, all exam windows: named right / named / units**", "",
            *_fault_table(s),
            "**The same per record (digester windows; a shared-series fault appears twice)**",
            "", *_fault_table(raw),
            "**Added after the score: namings the injected fault itself caused.** Units not "
            "named when untouched: named right / named / such units, with the fault injected.",
            "", *newly_named(rows, "muscatine", arm),
            "**Untouched exam windows that are flagged** (C-T2 counts every one; a real plant "
            "has real events, so a flag is not always a false alarm)", "",
            *flagged_untouched(rows, spec, "muscatine", arm),
        ]  # fmt: skip
    n_clean = sum(1 for r in rows if r["dataset"] == "ilri" and r["fault"] is None)
    n_inj = sum(1 for r in rows if r["dataset"] == "ilri" and r["fault"] is not None)
    lines += [
        "## ILRI", "",
        f"{n_clean} untouched and {n_inj} injected windows were scored.", "",
        "| arm | C-T1 | C-T2 |", "|---|---|---|",
        f"| H, history-calibrated | {ILRI_TEXT['H']} | {ILRI_TEXT['H']} |",
        f"| S, simulation-calibrated | {ILRI_TEXT['S']} | {ILRI_TEXT['S']} |", "",
        "Arm S: on simulated tier-A runs cut to 60 readings, gas flow and temperature, no "
        "statistic passes the selection rule, so the detector has nothing to judge with. "
        "Arm H: five overlapping history windows per digester cannot carry a "
        "second-largest-of-n threshold; its per-window results are in `runs.csv` and are not "
        "summarised.", "",
    ]  # fmt: skip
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
    units = plant_windows(rows)
    table = {"muscatine": {arm: {"plant_unit": summarise(units, "muscatine", arm),
                                 "per_record": summarise(rows, "muscatine", arm)}
                           for arm in ARMS},
             "ilri": dict(ILRI_TEXT)}  # fmt: skip
    (OUT / "table.json").write_text(json.dumps(table, indent=1) + "\n")
    (OUT / "table.md").write_text(markdown(rows, spec))
    (OUT / "runs.csv").write_text(runs_csv(rows))
    print(markdown(rows, spec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
