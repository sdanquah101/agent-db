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


ASSAY_SEED = 20261203
"""Seed of the assay server the book is drawn from (the registry's draws are keyed by it)."""


def assay_book(truth: object, scenario: object) -> dict:
    """What the registry's assay server would answer for every (assay, day) of one truth.

    Built with ``tools.assays.AssayServer`` itself from the in-memory truth channels, so a
    requested assay here is the registry's own: the declared lab noise on the truth of
    that day, the same number however often it is asked for. A diagnoser never reads the
    book; the scoring side serves single entries from it against the scenario's assay
    budget (``scripts/p3_bakeoff/arbiter.py``).
    """
    from tools.assays import AssayServer

    channels = truth.channels
    server = AssayServer(t=channels.t, channels={n: channels[n] for n in channels.names},
                         seed=ASSAY_SEED)  # fmt: skip
    days = range(int(channels.t[-1]) + 1)
    book: dict = {"budget_units": int(scenario.budget.assay_units), "assays": {}}
    for name, spec in server.catalogue.assays.items():
        try:
            served = [server.serve(name, float(d)) for d in days]
        except Exception:  # a channel this truth does not carry
            continue
        book["assays"][name] = {
            "unit_cost": int(spec.unit_cost), "turnaround_d": float(spec.turnaround_d),
            "values": {r.channel: [float(o.results[i].value) for o in served]
                       for i, r in enumerate(served[0].results)},
            "sd": {r.channel: [float(o.results[i].sd) for o in served]
                   for i, r in enumerate(served[0].results)},
        }  # fmt: skip
    return book


def one(job: Job, store: Path, book_only: bool = False) -> int:
    """Generate one job; its index entry is written last, so a present entry means done.

    ``book_only`` regenerates the truth in memory (the generator is deterministic in the
    job) and writes the assay book alone, for a job generated before the book existed.
    """
    from sim.run.harness import generate_cells

    if book_only:
        try:
            scenario, plant = load(job)
            arts = generate_cells(scenario, plant, TIERS[:1], replicate=job.replicate,
                                  write=False)  # fmt: skip
            write_json(store / "assays" / f"{job.name}.json", assay_book(arts[0].truth, scenario))
        except Exception as exc:
            failure = {"job": job.name, "error": repr(exc)[:2000]}
            write_json(store / "failed" / f"{job.name}.book.json", failure)
            return 1
        return 0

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
        write_json(store / "assays" / f"{job.name}.json", assay_book(arts[0].truth, scenario))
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


def drive(store: Path, which: str, plants: tuple[str, ...], part: str, books: bool = False,
          only: tuple[str, ...] | None = None) -> None:  # fmt: skip
    """Run every unfinished job of this part, one process each.

    With ``books``, only the missing assay books of already generated jobs are written.
    ``only`` restricts the pass to the named scenarios.
    """
    i, n = (int(x) for x in part.split("/"))
    for k, job in enumerate(jobs(which, plants)):
        if k % n != i or (only is not None and job.scenario not in only):
            continue
        done = (store / "index" / f"{job.name}.json").is_file()
        if books:
            if not done or (store / "assays" / f"{job.name}.json").is_file():
                continue
            if (store / "failed" / f"{job.name}.book.json").is_file():
                continue
        elif done or (store / "failed" / f"{job.name}.json").is_file():
            continue
        t0 = time.perf_counter()
        code = subprocess.call([sys.executable, __file__, "book" if books else "one",
                                job.scenario, job.plant, str(job.replicate), which,
                                str(store)])  # fmt: skip
        print(f"{'DONE' if code == 0 else 'FAILED'} {job.name} {time.perf_counter() - t0:.0f} s",
              flush=True)  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    """``one <scenario> <plant> <rep> <set> <store>``, or ``run --set S [--part i/n]``."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("one", "book"):
        return one(Job(argv[1], argv[2], int(argv[3]), argv[4]), Path(argv[5]),
                   book_only=argv[0] == "book")  # fmt: skip
    ap = argparse.ArgumentParser(prog="p3_bakeoff.generate")
    ap.add_argument("cmd", choices=["run", "books"])
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--set", dest="which", required=True)
    ap.add_argument("--plants", default=",".join(PLANTS))
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--scenarios", default=None, help="comma-separated; default all")
    a = ap.parse_args(argv)
    only = tuple(a.scenarios.split(",")) if a.scenarios else None
    drive(a.store, a.which, tuple(a.plants.split(",")), a.part, books=a.cmd == "books",
          only=only)  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
