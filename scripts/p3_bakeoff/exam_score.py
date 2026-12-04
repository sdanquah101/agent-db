"""Scoring side: the real-data exam's two arms, and the one scoring of the exam windows.

Step 4 of the transfer study. A window of a real record (``exam.py``) is given to the
bake-off's model-free detectors exactly as a simulated run is (``features.compute``), and
its statistics are judged by a frozen detector (``combiner``) in two arms:

* **arm S, simulation-calibrated.** The detector is fitted on **simulated** development
  runs (replicates 200 to 239) cut to the exam's window and to the dataset's channels:
  the statistics that enter (the bake-off's selection rule), their clean location and
  scale, the second-largest leave-one-out clean threshold and the naming margin. No real
  record sets anything. This is the transfer claim.
* **arm H, history-calibrated.** The same statistics, but their clean location and scale
  and the threshold come from the record's own history windows.

``simulated`` and ``history`` may be run at any time: they read simulated runs and the
held-in part of each record. ``final`` reads the exam windows and **refuses to run until
the layout is frozen** (the file ``FROZEN`` beside the layout, written by ``freeze`` after
the coordinator's review, names the layout's checksum).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
import zlib
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import combiner, exam, features, visible  # noqa: E402
from scripts.p3_bakeoff import exam_layout as layout  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

OUT = REPO / "reports" / "p3_bakeoff" / "real_exam"
LAYOUT = OUT / "layout.json"
FROZEN = OUT / "FROZEN"
SIM_CELL = {"muscatine": ("B", "B"), "ilri": ("B", "A")}
"""The simulated cell behind each dataset's arm S."""
WINDOW = {"muscatine": layout.MUSCATINE_WINDOW_D, "ilri": layout.ILRI_WINDOW_ROWS}
MODEL_FREE = ("sensor.", "influent.", "initial_state.", "parameter.", "structural.")
KEPT_ASSAYS = ("ts", "vs")
"""The assays a real record can supply; a simulated run keeps only these."""


# ------------------------------------------------------------------ simulated runs, cut down


def _cut(series: visible.Series, length: int) -> visible.Series:
    keep = series.t < length
    arrays = {f.name: getattr(series, f.name) for f in dataclasses.fields(series)}
    return dataclasses.replace(
        series, **{k: v[keep] for k, v in arrays.items() if isinstance(v, np.ndarray)}
    )


def like_dataset(run: visible.VisibleRun, dataset: str) -> visible.VisibleRun:
    """A simulated run cut to a dataset's window, channels, feeds and assays.

    Muscatine: the five sensors it has; every feed keeps its solids assays except ``fog``,
    which Muscatine does not assay and which gets the declared constant instead. ILRI: gas
    flow and temperature; the plant's feeds summed into one, with the declared constant.
    """
    length = WINDOW[dataset]
    days = np.arange(length, dtype=float)
    weekly = np.arange(0.0, length, exam.LAB_EVERY)
    cat = exam._catalogue().feeds
    sensors = {name: _cut(run.sensors[name], length) for name in layout.SENSORS[dataset]
               if name in run.sensors}  # fmt: skip

    def constant(feed: str) -> dict[tuple[str, str], Any]:
        ts, vs = float(cat[feed].ts), float(cat[feed].vs_of_ts)
        full = np.full(weekly.size, 1.0)
        return {(feed, "ts"): (weekly, weekly.copy(), ts * full, "declared"),
                (feed, "vs"): (weekly, weekly.copy(), vs * full, "declared")}  # fmt: skip

    if dataset == "ilri":
        total = sum(np.nan_to_num(mass[:length]) for mass in run.feed_log.values())
        feed_log = {exam.ILRI_FEED: total}
        assays = constant(exam.ILRI_FEED)
    else:
        feed_log = {feed: mass[:length].copy() for feed, mass in run.feed_log.items()}
        assays = {}
        for (feed, assay), (t, report, value, unit) in run.assays.items():
            if assay in KEPT_ASSAYS and feed != "fog":
                keep = t < length
                assays[(feed, assay)] = (t[keep], report[keep], value[keep], unit)
        assays.update(constant("fog"))
    return dataclasses.replace(
        run, duration_days=float(length - 1), sensors=sensors, feed_days=days,
        feed_log=feed_log, assays=assays, notes=(),
    )  # fmt: skip


def simulated_rows(store: Path, dataset: str) -> list[dict[str, Any]]:
    """Statistics of every development run of the dataset's simulated cell, cut down."""
    plant, tier = SIM_CELL[dataset]
    cache = store / "features" / f"exam_sim_{dataset}"
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted((store / "index").glob("*.json")):
        job = json.loads(path.read_text())
        if job["set"] != "dev" or job["plant"] != plant or tier not in job["runs"]:
            continue
        saved = cache / f"{job['job']}-{tier}.json"
        if not saved.is_file():
            run = like_dataset(visible.load_run(store / "runs" / job["runs"][tier]), dataset)
            saved.write_text(json.dumps(
                {"job": job["job"], "scenario": job["scenario"], "truth": job["truth"],
                 "statistics": features.compute(run)["statistics"]}))  # fmt: skip
        rows.append(json.loads(saved.read_text()))
    return rows


def arm_s(store: Path, dataset: str) -> combiner.Detector:
    """The simulation-calibrated detector of a dataset."""
    rows = simulated_rows(store, dataset)
    keys = combiner.select(rows, among=MODEL_FREE)
    return combiner.fit(rows, keys)


# ------------------------------------------------------------------ real windows


def records() -> dict[tuple[str, str], tuple[exam.Record, list[Any] | None]]:
    out: dict[tuple[str, str], tuple[exam.Record, list[Any] | None]] = {}
    for name, (rec, dates) in exam.muscatine_records().items():
        out[("muscatine", name)] = (rec, dates)
    for name, rec in exam.ilri_records().items():
        out[("ilri", name)] = (rec, None)
    return out


def position(dates: list[Any] | None, start: Any) -> int:
    """A window's first position in its record: the row of its date, or the reading number."""
    if dates is None:
        return int(start)
    return [d.isoformat() for d in dates].index(str(start))


def window_statistics(recs: dict, dataset: str, record: str, start: Any,
                      inject: tuple[str, int, float] | None = None) -> dict[str, Any]:  # fmt: skip
    """The detectors' statistics of one window, untouched or with one injected fault."""
    rec, dates = recs[(dataset, record)]
    run = exam.window(rec, position(dates, start), WINDOW[dataset])
    if inject is not None:
        run = exam.inject(run, *inject)
    return features.compute(run)["statistics"]


def history_rows(spec: dict[str, Any], recs: dict, dataset: str) -> list[dict[str, Any]]:
    """Statistics of every history window of a dataset (the held-in part of each record)."""
    rows = []
    for rec in spec["records"]:
        if rec["dataset"] != dataset:
            continue
        for w in rec["history"]:
            rows.append({"job": f"{rec['record']}@{w['start']}", "scenario": "history",
                         "truth": ["none"],
                         "statistics": window_statistics(recs, dataset, rec["record"],
                                                         w["start"])})  # fmt: skip
    return rows


def arm_h(detector_s: combiner.Detector, history: list[dict[str, Any]]) -> combiner.Detector:
    """Arm S's statistics, calibrated on a record's own history windows instead."""
    return combiner.fit(history, list(detector_s.keys))


def judge(detector: combiner.Detector, stats: dict[str, Any]) -> dict[str, Any]:
    """One arm's reading of a window: flagged (beyond the clean threshold), and the answer.

    A detector into which no statistic entered has nothing to judge with: it abstains, and
    the window is not flagged.
    """
    got = combiner.decide(detector, stats)
    if not detector.keys or got["statistic"] is None:
        return {"flagged": False, "label": "none", "suspect": None, "statistic": None,
                "ratio": 0.0}  # fmt: skip
    return {"flagged": bool(got["ratio"] > 1.0), "label": got["label"],
            "suspect": got["suspect"], "statistic": got["statistic"],
            "ratio": float(got["ratio"])}  # fmt: skip


# ------------------------------------------------------------------ freeze and score


def checksum() -> str:
    return hashlib.sha256(LAYOUT.read_bytes()).hexdigest()


def freeze(note: str) -> None:
    """Record that the layout is frozen: its checksum and why (the coordinator's reply)."""
    FROZEN.write_text(json.dumps({"layout_sha256": checksum(), "note": note}, indent=1) + "\n")


def require_frozen() -> dict[str, Any]:
    if not FROZEN.is_file():
        raise SystemExit("the exam layout is not frozen: no exam value may be scored yet")
    mark = json.loads(FROZEN.read_text())
    if mark["layout_sha256"] != checksum():
        raise SystemExit("the layout changed after it was frozen; the exam cannot be scored")
    return mark


def final(store: Path, part: str = "0/1") -> int:
    """Score every exam window, untouched and injected, in both arms. Once; restart-safe."""
    require_frozen()
    spec = json.loads(LAYOUT.read_text())
    recs = records()
    i, n = (int(x) for x in part.split("/"))
    out_dir = store / "exam" / "final"
    out_dir.mkdir(parents=True, exist_ok=True)
    arms = {}
    for dataset in ("muscatine", "ilri"):
        s = arm_s(store, dataset)
        arms[dataset] = {"S": s, "H": arm_h(s, history_rows(spec, recs, dataset))}
    cases = []
    for rec in spec["records"]:
        for w in rec["exam"]:
            cases.append((rec["dataset"], rec["record"], w["start"], None))
    for inj in spec["injections"]:
        cases.append((inj["dataset"], inj["record"], inj["window_start"],
                      (inj["fault"], inj["onset"], inj["size"])))  # fmt: skip
    done = 0
    for dataset, record, start, inject in cases:
        name = f"{dataset}-{record}-{start}-" + ("clean" if inject is None
                                                 else f"{inject[0]}-{inject[2]}")  # fmt: skip
        if zlib.crc32(name.encode()) % n != i or (out_dir / f"{name}.json").is_file():
            continue
        stats = window_statistics(recs, dataset, record, start, inject)
        row = {"dataset": dataset, "record": record, "window_start": start,
               "fault": None if inject is None else inject[0],
               "onset": None if inject is None else inject[1],
               "size": None if inject is None else inject[2],
               "truth": "none" if inject is None else layout.FAULTS[inject[0]]["label"],
               **{f"arm_{a}": judge(d, stats) for a, d in arms[dataset].items()}}  # fmt: skip
        (out_dir / f"{name}.json").write_text(json.dumps(row) + "\n")
        done += 1
    return done


def main(argv: list[str] | None = None) -> int:
    """``simulated`` (arm S on simulated runs only), ``freeze --note ..`` or ``final``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.exam_score")
    ap.add_argument("command", choices=("simulated", "freeze", "final"))
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--note", default="")
    a = ap.parse_args(argv)
    if a.command == "simulated":
        for dataset in ("muscatine", "ilri"):
            rows = simulated_rows(a.store, dataset)
            det = arm_s(a.store, dataset)
            tab = combiner.table(det, rows)
            print(dataset, "simulated cell", "/".join(SIM_CELL[dataset]), "window",
                  WINDOW[dataset], "statistics", len({k for r in rows for k in r["statistics"]}),
                  "entered", list(det.keys), "threshold", round(det.threshold, 2))  # fmt: skip
            for sc, c in tab["by_scenario"].items():
                print("   ", sc, {k: c[k] for k in ("runs", "right", "wrong", "abstain", "band")})
        return 0
    if a.command == "freeze":
        if not a.note:
            raise SystemExit("say why the layout is frozen (--note)")
        freeze(a.note)
        print(FROZEN.read_text())
        return 0
    print(final(a.store, a.part))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
