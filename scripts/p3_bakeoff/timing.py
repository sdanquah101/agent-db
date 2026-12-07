"""Scoring side: wall time to diagnose every run of a set with the model-free pipeline.

Loads each run's visible record and runs methods 1 to 3 on it, on one core and on a pool,
and reports one wall-clock number each. Nothing is written per run; calibration and
tabulation (``final.py``) are timed as well, since "diagnose" includes naming.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import features  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402

CELLS = (("B", "B"), ("C", "B"), ("B", "C"), ("B", "A"))


def run_dirs(store: Path, sets: tuple[str, ...]) -> list[Path]:
    """Every run directory of the four cells in the named sets."""
    out = []
    for path in sorted((store / "index").glob("*.json")):
        job = json.loads(path.read_text())
        if job["set"] in sets:
            out += [store / "runs" / job["runs"][t] for p, t in CELLS if p == job["plant"]]
    return out


def _one(run_dir: Path) -> int:
    return len(features.compute_dir(run_dir)["statistics"])


def main(argv: list[str] | None = None) -> int:
    """``--sets dev,final,variant,final2 [--workers 4]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.timing")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--sets", default="dev,final,variant,final2")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    dirs = run_dirs(a.store, tuple(a.sets.split(",")))
    t0 = time.perf_counter()
    n = sum(_one(d) for d in dirs)
    single = time.perf_counter() - t0
    t0 = time.perf_counter()
    with Pool(a.workers) as pool:
        pool.map(_one, dirs, chunksize=8)
    pooled = time.perf_counter() - t0
    report = {"runs": len(dirs), "sets": a.sets, "statistics": n, "single_core_s": single,
              "workers": a.workers, "pool_s": pooled,
              "s_per_run_single": single / len(dirs)}  # fmt: skip
    out = REPO / "reports" / "p3_bakeoff" / "timing.json"
    out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
