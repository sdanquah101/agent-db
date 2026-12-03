"""Scoring side: run the diagnosers over a set and keep one result file per run.

The diagnoser is handed the run directory and nothing else; what the job is (scenario,
truth label, set) is joined here, from the job index, after the diagnoser has returned.
Restart-safe: a run with a result file is skipped.
"""

from __future__ import annotations

import argparse
import json
import sys
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import features  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE, write_json  # noqa: E402

OMITS = {"omitted_precipitation": "precipitation", "omitted_sao": "sao"}
"""Fault type -> the extension the fitted model served for that run lacks."""


def served_extensions(job: dict) -> tuple[str, ...]:
    """The extensions the registry's fitted model of a job carries.

    The registry declares its model to every workflow (the coordinator's ruling,
    2026-12-03), and its privileged side takes this set from the run's truth store. That
    store is deleted here, so the same set is rebuilt from the job's scenario: the plant
    contract's declared extensions, less what a Level-6 row removes.
    """
    from sim.plants import load_plant_config

    declared = tuple(load_plant_config(job["plant"]).truth_model.extensions)
    gone = {OMITS[f["type"]] for f in job.get("faults", []) if f["type"] in OMITS}
    return tuple(e for e in declared if e not in gone)


def drive(store: Path, which: str, part: str, tag: str,
          methods: tuple[str, ...] = features.MODEL_FREE, tiers: tuple[str, ...] = ("A", "B", "C"),
          plants: tuple[str, ...] = ("B", "C")) -> int:  # fmt: skip
    """Compute every missing result of a set; returns how many were written."""
    i, n = (int(x) for x in part.split("/"))
    done = 0
    for path in sorted((store / "index").glob("*.json")):
        if zlib.crc32(path.name.encode()) % n != i:  # by name: the index grows while we run
            continue
        job = json.loads(path.read_text())
        if job["set"] != which or job["plant"] not in plants:
            continue
        for tier, run_id in job["runs"].items():
            out = store / "features" / tag / f"{job['job']}-{tier}.json"
            if tier not in tiers or out.is_file():
                continue
            extra = None
            if "oracle" in methods:
                from scripts.p3_bakeoff import oracle  # the upper bound; never a diagnoser

                def _oracle(run, _scores=oracle.scores):
                    try:
                        return _scores(run)
                    except ValueError as exc:  # the plant refuses the feed log
                        raise features.Refused(str(exc)) from exc

                extra = {"oracle": _oracle}
            result = features.compute_dir(store / "runs" / run_id, methods, extra,
                                          served_extensions(job))  # fmt: skip
            meta = {k2: job[k2] for k2 in ("job", "scenario", "base", "plant", "replicate",
                                           "set", "truth")}  # fmt: skip
            write_json(out, {**meta, "tier": tier, **result})
            done += 1
    return done


def main(argv: list[str] | None = None) -> int:
    """``--set dev|final|variant [--part i/n] [--tag name] [--methods ..] [--tiers ..]``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.run_features")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--set", dest="which", required=True)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--tag", default=None, help="results folder (default: the set's name)")
    ap.add_argument("--methods", default=",".join(features.MODEL_FREE))
    ap.add_argument("--tiers", default="A,B,C")
    ap.add_argument("--plants", default="B,C")
    a = ap.parse_args(argv)
    print(
        drive(
            a.store,
            a.which,
            a.part,
            a.tag or a.which,
            tuple(a.methods.split(",")),
            tuple(a.tiers.split(",")),
            tuple(a.plants.split(",")),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
