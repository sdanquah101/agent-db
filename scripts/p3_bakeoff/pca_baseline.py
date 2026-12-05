"""Scoring side: the standard baseline (PCA, T2 and SPE) fitted, frozen and scored.

The transfer study's step 3 (the lead's "Go" of 2026-12-04): the textbook monitor of
``pca.py`` on the same runs as the bake-off's detectors, with the same clean-run rule.

* **Fitted on clean development runs only** (replicates 200 to 239, the cell's S0-01 and
  S1-01 runs): one model per (plant, tier) cell.
* **The same threshold rule as every other detector**: each clean run is scored by a
  model fitted without it, the two statistics are put on the clean runs' scale
  (``score.Reference``, scale ``"upper"``), a run's score is the larger of the two, and
  the threshold is the second-largest leave-one-out clean score (``score.calibrate``).
* **It is a detector**: a run is flagged or not. Where the flagging statistic's largest
  contribution is a sensor channel carrying at least half of the positive contributions,
  that channel is reported as a **sensor answer**, in columns of its own.
* **Settings are fixed on the development seeds** and written to ``settings.json`` before
  a final set is read: the share of variance kept, how a run's days are summarised (the
  largest 1- or 7-day mean, or the share of days out of control) and whether the feed log
  enters. ``choose`` writes them; ``final`` refuses to run without
  the file and scores replicates 300 to 379 with it.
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

from scripts.p3_bakeoff import pca, score, visible  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

CELLS = ("B/B", "C/B", "B/C", "B/A")
KEYS = ["pca.t2", "pca.spe"]
SCALE = "upper"
"""The clean-run scale of the bake-off's frozen detectors (``combiner.SCALE``)."""
ANSWER_SHARE = 0.5
"""A sensor answer needs the top variable to carry this share of the contributions."""
GRID = [{"variance": v, "smooth_d": s, "kind": k, "feeds": f}
        for v in (0.8, 0.9, 0.95) for k, s in (("peak", 1), ("peak", 7), ("share", 1))
        for f in (True, False)]  # fmt: skip
"""The settings compared on the development seeds; one is chosen for all four cells."""
OUT = REPO / "reports" / "p3_bakeoff" / "pca_baseline"
FAULTED_SENSOR = {"S2-01": "ph", "S2-02": "ch4_fraction", "S2-03": "gas_flow",
                  "S8-01": "gas_flow"}  # fmt: skip
"""The sensor each sensor-fault scenario acts on (from the scenario files)."""


def load_set(store: Path, which: str, cell: str) -> list[dict[str, Any]]:
    """Every run of a set in a cell as its day matrix, cached beside the store."""
    plant, tier = cell.split("/")
    cache = store / "pca" / which
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted((store / "index").glob("*.json")):
        job = json.loads(path.read_text())
        if job["set"] != which or job["plant"] != plant or tier not in job["runs"]:
            continue
        saved = cache / f"{job['job']}-{tier}.npz"
        if not saved.is_file():
            names, x = pca.matrix(visible.load_run(store / "runs" / job["runs"][tier]))
            np.savez_compressed(saved, names=np.array(names), x=x)
        got = np.load(saved)
        rows.append({"job": job["job"], "scenario": job["scenario"], "truth": job["truth"],
                     "names": [str(n) for n in got["names"]], "x": got["x"]})  # fmt: skip
    return rows


def columns(row: dict[str, Any], feeds: bool) -> tuple[list[str], np.ndarray]:
    keep = [i for i, n in enumerate(row["names"]) if feeds or not n.startswith("feed:")]
    return [row["names"][i] for i in keep], row["x"][:, keep]


class Detector:
    """One cell's fitted PCA monitor with its clean-run threshold."""

    def __init__(self, dev: list[dict[str, Any]], variance: float, smooth_d: int,
                 feeds: bool, kind: str = "peak") -> None:  # fmt: skip
        """Fit on the clean runs of ``dev`` and set the leave-one-out threshold."""
        self.settings = {"variance": variance, "smooth_d": smooth_d, "feeds": feeds,
                         "kind": kind}  # fmt: skip
        clean = [r for r in dev if r["truth"] == ["none"]]
        mats = [columns(r, feeds) for r in clean]
        self.names = mats[0][0]
        samples = [m[1][np.isfinite(m[1]).all(axis=1)] for m in mats]
        # leave one run out: a clean run is scored by a model that never saw it
        self.clean_stats = []
        for i, (_, x) in enumerate(mats):
            rest = np.concatenate([s for j, s in enumerate(samples) if j != i])
            self.clean_stats.append(pca.run_statistics(pca.Model(rest, variance), self.names, x,
                                                       smooth_d, kind))  # fmt: skip
        self.model = pca.Model(np.concatenate(samples), variance)
        self.reference = score.Reference(self.clean_stats, KEYS, SCALE)
        self.calibration = score.calibrate(self.clean_stats, KEYS, SCALE)
        self.threshold = float(self.calibration["threshold"])

    def judge(self, row: dict[str, Any]) -> dict[str, Any]:
        """Flagged or not, and a sensor answer where the contributions name a channel."""
        _, x = columns(row, self.settings["feeds"])
        stats = pca.run_statistics(self.model, self.names, x, self.settings["smooth_d"],
                                   self.settings["kind"])  # fmt: skip
        key, s = score.top(self.reference.z(stats))
        flagged = key is not None and s > self.threshold
        out = {"flagged": bool(flagged), "statistic": key, "z_over_threshold": s / self.threshold,
               "sensor_answer": ""}  # fmt: skip
        if flagged:
            top = stats[key]
            out["top_variable"], out["top_share"] = top["top_variable"], top["top_share"]
            if top["top_variable"].startswith("sensor:") and top["top_share"] >= ANSWER_SHARE:
                out["sensor_answer"] = top["top_variable"].split(":", 1)[1]
        return out


def tabulate(det: Detector, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts of one cell: clean flagged, faulted flagged, sensor answers right and wrong."""
    per: dict[str, dict[str, int]] = {}
    runs = []
    for r in rows:
        got = det.judge(r)
        clean = r["truth"] == ["none"]
        c = per.setdefault(r["scenario"], {"runs": 0, "flagged": 0, "sensor_answers": 0,
                                           "sensor_right": 0, "channel_right": 0})  # fmt: skip
        c["runs"] += 1
        c["flagged"] += int(got["flagged"])
        if got["sensor_answer"]:
            c["sensor_answers"] += 1
            c["sensor_right"] += int("sensor" in r["truth"])
            c["channel_right"] += int(FAULTED_SENSOR.get(r["scenario"]) == got["sensor_answer"])
        runs.append({"job": r["job"], "scenario": r["scenario"], "truth": "+".join(r["truth"]),
                     "clean": clean, **got})  # fmt: skip
    faulted = [s for s, c in per.items() if s not in ("S0-01", "S1-01")]
    return {
        "by_scenario": per, "runs": runs,
        "clean_runs": sum(per[s]["runs"] for s in per if s not in faulted),
        "clean_flagged": sum(per[s]["flagged"] for s in per if s not in faulted),
        "faulted_runs": sum(per[s]["runs"] for s in faulted),
        "faulted_flagged": sum(per[s]["flagged"] for s in faulted),
        "sensor_answers": sum(c["sensor_answers"] for c in per.values()),
        "sensor_right": sum(c["sensor_right"] for c in per.values()),
        "clean_sensor_answers": sum(per[s]["sensor_answers"] for s in per if s not in faulted),
    }  # fmt: skip


def choose(store: Path) -> dict[str, Any]:
    """Compare the grid on the development seeds and write the chosen settings.

    The setting kept is the one that flags the most faulted development runs over the
    four cells; every setting has the same leave-one-out clean rule, so none buys
    detections with false alarms it is not charged for.
    """
    dev = {cell: load_set(store, "dev", cell) for cell in CELLS}
    table = []
    for setting in GRID:
        entry = {**setting, "cells": {}, "faulted_flagged": 0, "clean_flagged": 0}
        for cell in CELLS:
            det = Detector(dev[cell], **setting)
            got = tabulate(det, dev[cell])
            loo = sum(s > det.threshold for s in det.calibration["scores"])
            entry["cells"][cell] = {"components": det.model.k, "variables": len(det.names),
                                    "faulted_flagged": got["faulted_flagged"],
                                    "faulted_runs": got["faulted_runs"],
                                    "clean_flagged_in_sample": got["clean_flagged"],
                                    "clean_flagged_leave_one_out": int(loo)}  # fmt: skip
            entry["faulted_flagged"] += got["faulted_flagged"]
            entry["clean_flagged"] += int(loo)
        table.append(entry)
    best = max(table, key=lambda e: (e["faulted_flagged"], -e["variance"], e["smooth_d"]))
    chosen = {"variance": best["variance"], "smooth_d": best["smooth_d"], "feeds": best["feeds"],
              "kind": best["kind"],
              "answer_share": ANSWER_SHARE, "scale": SCALE, "fitted_on": "dev (replicates 200-239),"
              " clean runs only", "rule": "most faulted development runs flagged over the four "
              "cells", "grid": table}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "settings.json").write_text(json.dumps(chosen, indent=1) + "\n")
    return chosen


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """The 95 % Wilson interval of ``k`` out of ``n``."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return float(max(c - h, 0.0)), float(min(c + h, 1.0))


def final(store: Path, sets: tuple[str, ...] = ("final", "final2")) -> dict[str, Any]:
    """Score the frozen baseline on the final-test sets, once."""
    settings = json.loads((OUT / "settings.json").read_text())
    setting = {k: settings[k] for k in ("variance", "smooth_d", "feeds", "kind")}
    out: dict[str, Any] = {"settings": setting, "sets": list(sets), "cells": {}}
    for cell in CELLS:
        det = Detector(load_set(store, "dev", cell), **setting)
        rows = [r for which in sets for r in load_set(store, which, cell)]
        got = tabulate(det, rows)
        got["threshold"], got["components"] = det.threshold, det.model.k
        got["variables"] = det.names
        out["cells"][cell] = got
    return out


def _kind(s: dict[str, Any]) -> str:
    if s["kind"] == "share":
        return "the share of days beyond the clean days' 99th percentile"
    return f"the largest {s['smooth_d']}-day mean"


def markdown(result: dict[str, Any]) -> str:
    s = result["settings"]
    lines = [
        "# The standard baseline: PCA monitoring (Hotelling's T2 and the SPE)",
        "",
        f"Fitted on the clean development runs of each cell (replicates 200 to 239); settings "
        f"fixed there before these runs were read: {int(s['variance'] * 100)} % of the variance "
        f"kept, run statistic = {_kind(s)}, feed log "
        f"{'included' if s['feeds'] else 'not included'}. Threshold: the second-largest "
        "leave-one-out clean score, as for every other detector. Scored once on replicates "
        "300 to 379. It is a detector: a run is flagged or not; a *sensor answer* is given "
        "only where one sensor channel carries at least half of the flagging statistic.",
        "",
        "| cell | components / variables | faulted flagged | clean flagged (95 % Wilson) | "
        "sensor answers | of them on a sensor fault | on a clean run |",
        "|---|---|---|---|---|---|---|",
    ]
    for cell, c in result["cells"].items():
        lo, hi = wilson(c["clean_flagged"], c["clean_runs"])
        share = 100 * c["faulted_flagged"] / c["faulted_runs"]
        lines.append(
            f"| {cell} | {c['components']} / {len(c['variables'])} | {c['faulted_flagged']} / "
            f"{c['faulted_runs']} ({share:.1f} %) | {c['clean_flagged']} / {c['clean_runs']} "
            f"({100 * lo:.1f} % to {100 * hi:.1f} %) | {c['sensor_answers']} | "
            f"{c['sensor_right']} | {c['clean_sensor_answers']} |")  # fmt: skip
    lines += ["", "## Per scenario: flagged / runs, then sensor answers (right channel)", ""]
    scenarios = sorted({s for c in result["cells"].values() for s in c["by_scenario"]})
    lines.append("| scenario | " + " | ".join(result["cells"]) + " |")
    lines.append("|---|" + "---|" * len(result["cells"]))
    for sc in scenarios:
        cells = []
        for c in result["cells"].values():
            e = c["by_scenario"].get(sc)
            cells.append("-" if e is None else
                         f"{e['flagged']} / {e['runs']}; {e['sensor_answers']} "
                         f"({e['channel_right']})")  # fmt: skip
        lines.append(f"| {sc} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def beside_detectors(result: dict[str, Any]) -> str:
    """The baseline beside the bake-off's model-free detector on the same runs."""
    import csv

    free: dict[str, dict[str, int]] = {}
    for folder in ("final_methods123", "final2_methods123"):
        path = REPO / "reports" / "p3_bakeoff" / folder / "runs.csv"
        with path.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                c = free.setdefault(r["cell"], {"clean": 0, "clean_over": 0, "clean_named": 0,
                                                "faulted": 0, "over": 0, "named": 0,
                                                "right": 0})  # fmt: skip
                over = float(r["z_over_threshold"]) > 1.0
                named = r["answer"] not in ("none", "abstain", "")
                if r["truth"] == "none":
                    c["clean"] += 1
                    c["clean_over"] += int(over)
                    c["clean_named"] += int(named)
                else:
                    c["faulted"] += 1
                    c["over"] += int(over)
                    c["named"] += int(named)
                    c["right"] += int(r["answer"] in r["truth"].split("+"))
    lines = [
        "", "## Beside the model-free detectors, same runs (replicates 300 to 379)", "",
        "\"Over the bare threshold\" is the model-free detector read as a detector: its "
        "score beyond the clean-run threshold, before the naming margin. \"Named\" is after "
        "the margin.", "",
        "| cell | PCA: faulted flagged | PCA: clean flagged | model-free: faulted over the "
        "bare threshold | model-free: clean over it | model-free: faulted named (right) | "
        "model-free: clean named |",
        "|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    for cell, c in result["cells"].items():
        f = free[cell]
        lines.append(
            f"| {cell} | {c['faulted_flagged']} / {c['faulted_runs']} | {c['clean_flagged']} / "
            f"{c['clean_runs']} | {f['over']} / {f['faulted']} | {f['clean_over']} / "
            f"{f['clean']} | {f['named']} ({f['right']}) / {f['faulted']} | "
            f"{f['clean_named']} / {f['clean']} |")  # fmt: skip
    return "\n".join(lines) + "\n"


def runs_csv(result: dict[str, Any]) -> str:
    lines = ["cell,job,scenario,truth,flagged,statistic,z_over_threshold,sensor_answer"]
    for cell, c in result["cells"].items():
        for r in c["runs"]:
            lines.append(
                f"{cell},{r['job']},{r['scenario']},{r['truth']},{int(r['flagged'])},"
                f"{r['statistic']},{r['z_over_threshold']:.3f},{r['sensor_answer']}"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """``choose`` (development seeds; writes settings.json) or ``final`` (scores once)."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.pca_baseline")
    ap.add_argument("command", choices=("choose", "final"))
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    a = ap.parse_args(argv)
    if a.command == "choose":
        chosen = choose(a.store)
        for e in chosen["grid"]:
            print(e["variance"], e["kind"], e["smooth_d"], e["feeds"], "faulted flagged",
                  e["faulted_flagged"], "clean LOO", e["clean_flagged"],
                  {c: v["faulted_flagged"] for c, v in e["cells"].items()})  # fmt: skip
        print("chosen:", {k: chosen[k] for k in ("variance", "kind", "smooth_d", "feeds")})
        return 0
    result = final(a.store)
    slim = {**result, "cells": {c: {k: v for k, v in got.items() if k != "runs"}
                                for c, got in result["cells"].items()}}  # fmt: skip
    (OUT / "table.json").write_text(json.dumps(slim, indent=1) + "\n")
    (OUT / "table.md").write_text(markdown(result) + beside_detectors(result))
    (OUT / "runs.csv").write_text(runs_csv(result))
    print(markdown(result) + beside_detectors(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
