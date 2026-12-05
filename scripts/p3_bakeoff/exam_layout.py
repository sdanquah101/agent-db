"""Scoring side: the layout of the real-data exam, built from dates and row counts only.

The transfer study's step 4 (the lead's "Go" of 2026-12-04) scores the model-free
detectors on real digester records with injected faults. The decisions entry requires the
exam's layout to be **frozen by commit before any score on exam values**: this module
proposes it, and it reads nothing of a record but its dates, its row order and which
columns exist. No reading of any channel is used here.

What is fixed here:

* **the records**: Muscatine digesters 1 and 2 (the daily file; feed and biogas are plant
  totals, pH, temperature, alkalinity and VFA are per digester) and the four ILRI
  digesters;
* **what is held out**: Muscatine from 2022-03-18 on is the exam and earlier records are
  history; at ILRI the first 100 dated rows of each digester are history and are not
  scored;
* **the windows**: 120 days every 20 days at Muscatine; 60 readings every 20 readings at
  ILRI, whose time axis is the row order (two sheets' dates are not reliable; see
  ``anchor/ingest_ilri.py``). A window never crosses the 2021 gap in the Muscatine file
  or the history boundary;
* **the injected faults**, their sizes and one seeded onset per exam window and fault.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import zlib
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

MUSCATINE_EXAM_FROM = dt.date(2022, 3, 18)
MUSCATINE_WINDOW_D, MUSCATINE_STEP_D = 120, 20
ILRI_HISTORY_ROWS = 100
ILRI_WINDOW_ROWS, ILRI_STEP_ROWS, ILRI_HISTORY_STEP_ROWS = 60, 20, 10
SIZES = (0.25, 0.5, 1.0, 2.0)
"""Multiples of the benchmark scenario's magnitude."""
ONSET_SPAN = (0.25, 0.60)
"""An onset is drawn uniformly on the days (readings) in this share of the window."""
RECALIBRATION_D = 30.0
"""The benchmark's tier-B recalibration interval, which an injected pH drift resets on."""

SENSORS = {
    "muscatine": {
        "ph": "Dig{k}-pH (pH units)",
        "temperature": "Dig{k}-T_degF, to K",
        "gas_flow": "Biogas (cfm, to m3/d; plant total of both digesters; reference "
                    "conditions not stated by the provider)",
        "alkalinity": "Dig{k}-alk_mgL (as CaCO3, to kg CaCO3/m3), one reading a week",
        "vfa_total": "Dig{k}-VFA_mgL (to kg/m3, as reported), one reading a week",
    },
    "ilri": {
        "gas_flow": "difference of the gas meter's cumulative reading between consecutive "
                    "readings (count per reading; the count's unit is not stated)",
        "temperature": "DigesterTemp (C, to K); digesters R1 and R2 only",
    },
}  # fmt: skip
ABSENT = {
    "muscatine": ("ch4_fraction", "tan", "cod_total"),
    "ilri": ("ph", "ch4_fraction", "alkalinity", "vfa_total", "tan", "cod_total"),
}
FEEDS = {
    "muscatine": {
        "thickened_was": "V-TWAS_gal (to kg wet; plant total)",
        "primary_sludge": "V-PS_gal",
        "high_strength_waste": "V-HSW_gal",
        "fog": "FOG_gal",
    },
    "ilri": {"cattle_slurry": "Manure fed (kg wet); the water added with it is not feed mass"},
}
ASSAYS = {
    "muscatine": {
        "thickened_was": "TWAS-VS_percent",
        "primary_sludge": "PS-VS_percent",
        "high_strength_waste": "HSW-VS_percent, HSW-COD_mgL",
        "fog": "none: the declared catalogue solids of the benchmark's `fog`, as a constant",
    },
    "ilri": {"cattle_slurry": "none: the declared catalogue solids of the benchmark's "
                              "`cattle_slurry`, as a constant"},
}  # fmt: skip
ASSAY_RULE = (
    "The detectors compute a feed's load as logged mass times its assayed solids. Muscatine "
    "reports volatile solids per wet mass only, so a feed's total-solids assay is its VS "
    "per cent divided by the benchmark catalogue's declared VS/TS of that feed, and its "
    "VS/TS assay is that declared constant on the same days. A feed with no assay at all "
    "is given the catalogue's declared solids as a constant on a weekly schedule: it adds "
    "no information and only lets a load be computed."
)
LAB_RULE = (
    "Alkalinity and VFA are laboratory channels that the benchmark's tier B reads once a "
    "week. Muscatine measured them on most days; the exam takes one reading a week (every "
    "7th day of a window, or the nearest earlier result within 3 days), so that a "
    "statistic which counts samples is on the footing it was built on."
)

FAULTS: dict[str, dict[str, Any]] = {
    "ph_drift": {
        "label": "sensor", "scenario": "S2-01", "datasets": ("muscatine",),
        "what": "the digester's pH reading ramps at the benchmark's rate times the size "
                "(-0.01 pH/d at size 1) from the onset, and returns to zero every 30 days "
                "of the window (the benchmark's recalibration sawtooth)",
        "magnitude": {"rate_ph_per_d": -0.01},
    },
    "stuck_reading": {
        "label": "sensor", "scenario": "S2-02", "datasets": ("muscatine", "ilri"),
        "what": "Muscatine: the pH reading repeats its last value for 6 days times the "
                "size (rounded up). ILRI: the gas meter's count stands still for that many "
                "readings and then resumes at the true count. The benchmark's stuck sensor "
                "is the methane analyser, which neither dataset has",
        "magnitude": {"duration_d": 6.0},
    },
    "gas_meter_scale": {
        "label": "sensor", "scenario": "S2-03", "datasets": ("muscatine", "ilri"),
        "what": "the gas flow is multiplied by 1 + 0.08 times the size from the onset",
        "magnitude": {"excess": 0.08},
    },
    "delivery_deleted": {
        "label": "influent", "scenario": "S3-02", "datasets": ("muscatine", "ilri"),
        "what": "logged deliveries of the target feed are removed from the log, day by "
                "day from the onset, until the removed mass reaches 3 times the size "
                "times the feed's median delivery in the window. Target: `fog` at "
                "Muscatine, the manure at ILRI. The digester did receive them",
        "magnitude": {"median_deliveries": 3.0},
    },
    "feed_relabelled": {
        "label": "influent", "scenario": "S3-01", "datasets": ("muscatine",),
        "what": "from the onset, for 60 days times the size (cut at the window's end), "
                "the `fog` deliveries are logged as `high_strength_waste`. The "
                "benchmark's magnitude (5) is a property of the simulated material and "
                "has no counterpart in a real record; the size scales the duration",
        "magnitude": {"duration_d": 60.0},
    },
}  # fmt: skip


def _runs_of_days(dates: list[dt.date]) -> list[tuple[int, int]]:
    """Index ranges ``[lo, hi)`` of consecutive calendar days."""
    out, lo = [], 0
    for i in range(1, len(dates) + 1):
        if i == len(dates) or (dates[i] - dates[i - 1]).days != 1:
            out.append((lo, i))
            lo = i
    return out


def starts(length: int, window: int, step: int) -> list[int]:
    """Window starts covering ``length`` positions: 0, step, ... while the window fits."""
    return list(range(0, length - window + 1, step)) if length >= window else []


def muscatine_windows(dates: list[dt.date]) -> dict[str, list[dict[str, Any]]]:
    """History and exam windows of the Muscatine daily file, by date."""
    out: dict[str, list[dict[str, Any]]] = {"history": [], "exam": []}
    for lo, hi in _runs_of_days(dates):
        for part, keep in (("history", lambda d: d < MUSCATINE_EXAM_FROM),
                           ("exam", lambda d: d >= MUSCATINE_EXAM_FROM)):  # fmt: skip
            idx = [i for i in range(lo, hi) if keep(dates[i])]
            if not idx:
                continue
            for s in starts(len(idx), MUSCATINE_WINDOW_D, MUSCATINE_STEP_D):
                first = dates[idx[0] + s]
                out[part].append({
                    "start": first.isoformat(),
                    "end": (first + dt.timedelta(days=MUSCATINE_WINDOW_D - 1)).isoformat(),
                    "length": MUSCATINE_WINDOW_D})  # fmt: skip
    return out


def ilri_windows(n_rows: int) -> dict[str, list[dict[str, Any]]]:
    """History and exam windows of one ILRI digester, by row position."""

    def window(first: int) -> dict[str, Any]:
        return {"start": first, "end": first + ILRI_WINDOW_ROWS - 1, "length": ILRI_WINDOW_ROWS}

    before = starts(ILRI_HISTORY_ROWS, ILRI_WINDOW_ROWS, ILRI_HISTORY_STEP_ROWS)
    after = starts(n_rows - ILRI_HISTORY_ROWS, ILRI_WINDOW_ROWS, ILRI_STEP_ROWS)
    return {"history": [window(s) for s in before],
            "exam": [window(ILRI_HISTORY_ROWS + s) for s in after]}  # fmt: skip


def onset(dataset: str, record: str, start: Any, fault: str, length: int) -> int:
    """The seeded onset of one fault in one window, in days (readings) from its start.

    One draw per window and fault, shared by the four sizes, so that along a size curve
    only the size changes.
    """
    seed = zlib.crc32(f"{dataset}/{record}/{start}/{fault}".encode())
    lo, hi = round(ONSET_SPAN[0] * length), round(ONSET_SPAN[1] * length)
    return int(np.random.default_rng(seed).integers(lo, hi + 1))


def build(muscatine_dates: list[dt.date], ilri_rows: dict[str, int]) -> dict[str, Any]:
    """The whole layout from the Muscatine dates and each ILRI digester's row count."""
    records: list[dict[str, Any]] = []
    m = muscatine_windows(muscatine_dates)
    for k in (1, 2):
        records.append({"dataset": "muscatine", "record": f"M{k}", "axis": "calendar days",
                        "rows": len(muscatine_dates), **m})  # fmt: skip
    for digester, n in ilri_rows.items():
        records.append({"dataset": "ilri", "record": digester, "axis": "reading (row order)",
                        "rows": n, **ilri_windows(n)})  # fmt: skip
    injections = []
    for rec in records:
        for w in rec["exam"]:
            for fault, spec in FAULTS.items():
                if rec["dataset"] not in spec["datasets"]:
                    continue
                at = onset(rec["dataset"], rec["record"], w["start"], fault, w["length"])
                for size in SIZES:
                    injections.append({"dataset": rec["dataset"], "record": rec["record"],
                                       "window_start": w["start"], "fault": fault,
                                       "label": spec["label"], "size": size,
                                       "onset": at})  # fmt: skip
    counts: dict[str, dict[str, int]] = {}
    for rec in records:
        c = counts.setdefault(rec["dataset"], {"history_windows": 0, "clean_exam_windows": 0,
                                               "injected_windows": 0})  # fmt: skip
        c["history_windows"] += len(rec["history"])
        c["clean_exam_windows"] += len(rec["exam"])
    for inj in injections:
        counts[inj["dataset"]]["injected_windows"] += 1
    return {
        "built_from": "dates, row order, column names and row counts only",
        "muscatine_exam_from": MUSCATINE_EXAM_FROM.isoformat(),
        "ilri_history_rows": ILRI_HISTORY_ROWS,
        "windows": {"muscatine": {"length_d": MUSCATINE_WINDOW_D, "step_d": MUSCATINE_STEP_D},
                    "ilri": {"length_rows": ILRI_WINDOW_ROWS, "step_rows": ILRI_STEP_ROWS,
                             "history_step_rows": ILRI_HISTORY_STEP_ROWS}},
        "sizes": list(SIZES), "onset_span": list(ONSET_SPAN),
        "sensors": SENSORS, "absent": {k: list(v) for k, v in ABSENT.items()},
        "feeds": FEEDS, "assays": ASSAYS, "assay_rule": ASSAY_RULE, "lab_rule": LAB_RULE,
        "faults": {k: {**v, "datasets": list(v["datasets"])} for k, v in FAULTS.items()},
        "records": records, "injections": injections, "counts": counts,
    }  # fmt: skip


def load_inputs() -> tuple[list[dt.date], dict[str, int]]:
    """The Muscatine dates and the ILRI row counts, and nothing else of either record."""
    from anchor.ingest_ilri import load_rows
    from anchor.ingest_muscatine import load_daily

    dates = [r.date for r in load_daily()]
    rows: dict[str, int] = {}
    for r in load_rows():
        rows[r.digester] = rows.get(r.digester, 0) + 1
    return dates, rows


def main(argv: list[str] | None = None) -> int:
    """Write ``reports/p3_bakeoff/real_exam/layout.json``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.exam_layout")
    default = REPO / "reports" / "p3_bakeoff" / "real_exam" / "layout.json"
    ap.add_argument("--out", type=Path, default=default)
    a = ap.parse_args(argv)
    layout = build(*load_inputs())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(layout, indent=1) + "\n")
    print(json.dumps(layout["counts"], indent=1))
    for rec in layout["records"]:
        print(rec["dataset"], rec["record"], "rows", rec["rows"], "history", len(rec["history"]),
              "exam", len(rec["exam"]),
              [w["start"] for w in rec["exam"]][:3], "...", rec["exam"][-1]["end"])  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
