"""Scoring side: generate the bake-off's runs, observations only, restart-safe.

One job per process. A job generates every tier of its plant from one truth integration
into a store of its own, moves each tier's **visible** run directory to
``<store>/runs/<run_id>/`` and deletes the job's truth store without reading it. What maps
a run back to its scenario is ``<store>/index/<job>.json``, written here from the scenario
file and read only by the scoring code. A finished job is skipped; a failed one is recorded
in ``<store>/failed/`` and not retried (the simulator is frozen).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff.jobs import PLANTS, TIERS, TRUTH_TO_LABEL, Job, jobs, load  # noqa: E402

DEFAULT_STORE = Path(os.environ.get("P3_STORE", "/home/user/p3_store"))


def write_json(path: Path, record: dict) -> None:
    """Write atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1, sort_keys=True, default=str) + "\n")
    os.replace(tmp, path)


def one(job: Job, store: Path) -> int:
    """Generate one job; its index entry is written last, so a present entry means done."""
    from sim.run.harness import generate_cells

    tmp = store / "tmp" / job.name
    shutil.rmtree(tmp, ignore_errors=True)
    started = time.perf_counter()
    try:
        scenario, plant = load(job)
        arts = generate_cells(scenario, plant, TIERS, replicate=job.replicate,
                              runs_root=tmp / "runs")  # fmt: skip
        runs = {}
        for tier, art in zip(TIERS, arts, strict=True):
            dest = store / "runs" / art.run_id
            shutil.rmtree(dest, ignore_errors=True)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(tmp / "runs" / art.run_id), dest)
            runs[tier] = art.run_id
        faults = [f.model_dump(mode="json") for f in scenario.faults]
        truth = [TRUTH_TO_LABEL.get(str(x), str(x)) for x in scenario.truth_label]
    except Exception as exc:
        failure = {"job": job.name, "error": repr(exc)[:2000]}
        write_json(store / "failed" / f"{job.name}.json", failure)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)  # the truth store goes, unread
    write_json(store / "index" / f"{job.name}.json", {
        "job": job.name, "scenario": job.scenario, "base": job.base, "plant": job.plant,
        "replicate": job.replicate, "set": job.set, "truth": truth, "faults": faults,
        "runs": runs, "wall_s": round(time.perf_counter() - started, 1),
    })  # fmt: skip
    return 0


def drive(store: Path, which: str, plants: tuple[str, ...], part: str) -> None:
    """Run every unfinished job of this part, one process each."""
    i, n = (int(x) for x in part.split("/"))
    for k, job in enumerate(jobs(which, plants)):
        if k % n != i:
            continue
        if (store / "index" / f"{job.name}.json").is_file():
            continue
        if (store / "failed" / f"{job.name}.json").is_file():
            continue
        t0 = time.perf_counter()
        code = subprocess.call([sys.executable, __file__, "one", job.scenario, job.plant,
                                str(job.replicate), which, str(store)])  # fmt: skip
        print(f"{'DONE' if code == 0 else 'FAILED'} {job.name} {time.perf_counter() - t0:.0f} s",
              flush=True)  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    """``one <scenario> <plant> <rep> <set> <store>``, or ``run --set S [--plants ..] [--part i/n]``."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "one":
        return one(Job(argv[1], argv[2], int(argv[3]), argv[4]), Path(argv[5]))
    ap = argparse.ArgumentParser(prog="p3_bakeoff.generate")
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--set", dest="which", required=True)
    ap.add_argument("--plants", default=",".join(PLANTS))
    ap.add_argument("--part", default="0/1")
    a = ap.parse_args(argv)
    drive(a.store, a.which, tuple(a.plants.split(",")), a.part)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
