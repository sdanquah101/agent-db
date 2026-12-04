"""P0 on three more seeds: the reseed of the Level 0-5 sweep (step 5 of the transfer study).

The lead's ruling of 2026-12-04 (`docs/decisions.md`): the same 78 Level 0-5 cells as
``reports/p0_sweep*``, at the frozen P0, the frozen budgets and the frozen evaluator, on
replicates 300, 301 and 302. Nothing is tuned on the result and no cell is rerun for a
better answer. This driver changes nothing under ``sim/``, ``scenarios/``, ``workflows/``,
``eval/``, ``tools/`` or the frozen configs: it calls ``sim.run.matrix`` to generate,
``python -m tools.runner`` to run P0 and ``python -m eval`` to score, as the sweep did.

    python scripts/p0_reseed.py cells                  # the queue, in run order
    python scripts/p0_reseed.py generate 300           # one replicate into the store
    python scripts/p0_reseed.py drive 0                # a worker (three run at once)
    python scripts/p0_reseed.py checkpoint --loop 900  # score, append, commit, push
    python scripts/p0_reseed.py status                 # one line
    python scripts/p0_reseed.py report                 # per scenario, every seed so far
    python scripts/p0_reseed.py aggregate              # intervals over the four seeds
    python scripts/p0_reseed.py reset                  # restore cells a dead worker left

**The store** (``P0_RESEED_STORE``, default ``/home/user/reseed_store``) holds ``runs/``
and its sibling ``truth_store/``; only the evaluator reads the truth store. A replaced
container loses the store, so **the committed scored table is the checkpoint**: a cell
whose scored row is in ``reports/p0_reseed_scored.json`` is never run again, in any
container, and the workers skip it. **Order:** all of replicate 300, then 301, then 302;
within a replicate the cells the bake-off scored (B/B, C/B, B/C, B/A) come first, then
Plant A, then C/A and C/C. **Workers** claim a cell by creating a directory, so three
run at once without a shared list. **A seed the simulator refuses** is left out and
listed in ``<store>/failed_generation.json``, never replaced. **A cell a dead worker
left half-run** is restored from the pristine copy taken at generation (``reset``), so
its logs carry one run only.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import json
import os
import shutil
import statistics
import subprocess
import sys
import tarfile
import time
from collections import defaultdict
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

STORE = Path(os.environ.get("P0_RESEED_STORE", "/home/user/reseed_store"))
RUNS = STORE / "runs"
TRUTH = STORE / "truth_store"  # the sibling rule of sim.run.layout.truth_store_for
REPORTS = REPO / "reports"
TABLE = REPORTS / "p0_reseed.csv"
SCORED = REPORTS / "p0_reseed_scored.csv"
AGGREGATE = REPORTS / "p0_reseed_scored_aggregate.csv"
BASELINE_SCORED = REPORTS / "p0_sweep_scored.json"

REPLICATES = (300, 301, 302)
LEVELS = range(0, 6)
# the cells the bake-off scored, in the order the coordinator asked for
BAKEOFF_FIRST = (("B", "B"), ("C", "B"), ("B", "C"), ("B", "A"))
WORKFLOW = "p0"
# never reach a model: the scripted pipeline needs no key, so none is passed down
STRIPPED_ENV = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL")
COMMIT_TRAILER = (
    "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>\n"
    "Claude-Session: https://claude.ai/code/session_01Jv2gArdzzUzfeDp3gSbXFs\n"
)

Key = tuple[str, str, str, int]  # (scenario_id, plant, tier, replicate)


def _env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if k not in STRIPPED_ENV}


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def key_name(key: Key) -> str:
    """``S2-01_B_B_r300``: the claim directory and the failure file of a cell."""
    return f"{key[0]}_{key[1]}_{key[2]}_r{key[3]}"


def key_of(row: dict[str, Any]) -> Key:
    """The cell key of an index row or a scored row."""
    return (str(row["scenario_id"]), str(row["plant"]), str(row["tier"]), int(row["replicate"]))


# ------------------------------------------------------------------ the queue


def queue(replicates: Sequence[int] = REPLICATES) -> list[Any]:
    """The 78 Level 0-5 cells per replicate, in run order (see the module docstring)."""
    from sim.run.matrix import Cell, load_library, matrix_cells

    library = load_library()
    base = [c for c in matrix_cells(library) if library[c.scenario_id].level in LEVELS]

    def rank(cell: Any) -> tuple[int, str, str]:
        pt = (cell.plant, cell.tier)
        if pt in BAKEOFF_FIRST:
            block = BAKEOFF_FIRST.index(pt)
        elif cell.plant == "A":
            block = len(BAKEOFF_FIRST)  # the long 365-day cells next
        else:
            block = len(BAKEOFF_FIRST) + 1
        return (block, cell.scenario_id, cell.tier)

    out = []
    for rep in replicates:
        cells = [Cell(c.scenario_id, c.plant, c.tier, c.seed, rep) for c in base]
        out.extend(sorted(cells, key=rank))
    return out


def cell_key(cell: Any) -> Key:
    return (cell.scenario_id, cell.plant, cell.tier, int(cell.replicate))


# ------------------------------------------------------------------ the store


def index() -> dict[Key, dict[str, Any]]:
    """The truth store's index, one row per cell (the last row of a key wins)."""
    path = TRUTH / "index.jsonl"
    out: dict[Key, dict[str, Any]] = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:  # a line still being appended by a generator
                    continue
                out[key_of(row)] = row
    return out


def summary_path(run_id: str) -> Path:
    return RUNS / run_id / "workflows" / WORKFLOW / "summary.json"


def committed_keys() -> set[Key]:
    """Cells whose scored row is in the committed table: never run again."""
    path = SCORED.with_suffix(".json")
    if not path.is_file():
        return set()
    return {key_of(r) for r in json.loads(path.read_text(encoding="utf-8"))}


def failed_runs() -> set[Key]:
    out = set()
    for p in (STORE / "failed_runs").glob("*.json"):
        row = json.loads(p.read_text(encoding="utf-8"))
        a, b, c, rep = row["key"]
        out.add((str(a), str(b), str(c), int(rep)))
    return out


def snapshot(run_id: str) -> None:
    """Keep the freshly generated cell, so a half-run one can be restored (``reset``)."""
    dest = STORE / "pristine"
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(dest / f"{run_id}.tar", "w") as tar:
        tar.add(RUNS / run_id, arcname=run_id)
    shutil.copy2(TRUTH / run_id / "calls.jsonl", dest / f"{run_id}.truth_calls.jsonl")
    listing = sorted(str(p.relative_to(TRUTH / run_id)) for p in (TRUTH / run_id).rglob("*"))
    (dest / f"{run_id}.truth_files.json").write_text(json.dumps(listing, indent=1))


def restore(run_id: str) -> None:
    """Put a cell back as generated: the visible tree from the snapshot, the truth log too."""
    src = STORE / "pristine"
    shutil.rmtree(RUNS / run_id, ignore_errors=True)
    with tarfile.open(src / f"{run_id}.tar") as tar:
        tar.extractall(RUNS, filter="data")
    shutil.copy2(src / f"{run_id}.truth_calls.jsonl", TRUTH / run_id / "calls.jsonl")
    keep = set(json.loads((src / f"{run_id}.truth_files.json").read_text()))
    for p in sorted((TRUTH / run_id).rglob("*"), reverse=True):
        if str(p.relative_to(TRUTH / run_id)) not in keep:
            p.unlink() if p.is_file() else p.rmdir()


# ------------------------------------------------------------------ generate


def generate(replicate: int) -> int:
    """Generate the replicate's cells that the store lacks; list the seeds it refuses."""
    from sim.run.matrix import generate_matrix

    have = index()
    cells = [c for c in queue((replicate,)) if cell_key(c) not in have]
    if not cells:
        print(f"replicate {replicate}: every cell is in the store", flush=True)
        return 0
    groups = {(c.scenario_id, c.plant) for c in cells}
    partial = {g for g in groups if any((k[0], k[1]) == g and k[3] == replicate for k in have)}
    if partial:
        # a group's tiers share one truth; a group with some tiers present was generated by
        # a run this process did not finish, and regenerating it would overwrite them
        raise RuntimeError(f"groups partly generated, inspect before regenerating: {partial}")
    RUNS.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    results = []
    # one truth group at a time, its pristine copies taken before the next group starts,
    # so a worker never finds a generated cell without its copy for long
    for group in sorted(groups):
        members = [c for c in cells if (c.scenario_id, c.plant) == group]
        results.extend(generate_matrix(members, runs_root=RUNS))
        for result in results[-len(members) :]:
            if result.ok and result.run_id:
                snapshot(result.run_id)
    failures = []
    for result in results:
        print(result, flush=True)
        if not result.ok:
            failures.append(
                {
                    "cell": str(result.cell),
                    "key": list(cell_key(result.cell)),
                    "detail": result.detail,
                    "when": _now(),
                }
            )
    if failures:
        path = STORE / "failed_generation.json"
        old = json.loads(path.read_text()) if path.is_file() else []
        path.write_text(json.dumps(old + failures, indent=1) + "\n")
    ok = sum(1 for r in results if r.ok)
    print(
        f"replicate {replicate}: {ok}/{len(results)} cells generated in "
        f"{time.perf_counter() - started:.0f} s; {len(failures)} refused (left out, listed)",
        flush=True,
    )
    return 1 if failures else 0


# ------------------------------------------------------------------ drive


def claim(key: Key) -> bool:
    try:
        (STORE / "claims" / key_name(key)).mkdir(parents=True)
        return True
    except FileExistsError:
        return False


def drive(worker: int) -> int:
    """Run cells from the queue until none is left for this worker.

    A cell is taken only if it is generated, not committed, not finished, not failed and
    not claimed. When nothing is runnable but cells remain (a replicate still generating,
    or every remaining cell claimed by another worker), the worker waits and rescans.
    """
    tables = STORE / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    (STORE / "logs").mkdir(exist_ok=True)
    log = (STORE / "logs" / f"worker{worker}.log").open("a", encoding="utf-8")

    def say(msg: str) -> None:
        line = f"{_now()} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    say(f"worker {worker} starting (pid {os.getpid()})")
    idle_rounds = 0
    while True:
        have, done, failed = index(), committed_keys(), failed_runs()
        remaining = [
            c
            for c in queue()
            if cell_key(c) not in done
            and cell_key(c) not in failed
            and not (cell_key(c) in have and summary_path(have[cell_key(c)]["run_id"]).is_file())
        ]
        if not remaining:
            say("nothing left: every cell is committed, finished or failed")
            return 0
        runnable = [
            c
            for c in remaining
            if cell_key(c) in have
            and (STORE / "pristine" / f"{have[cell_key(c)]['run_id']}.tar").is_file()
        ]
        taken = None
        for cell in runnable:
            if claim(cell_key(cell)):
                taken = cell
                break
        if taken is None:
            idle_rounds += 1
            if idle_rounds % 10 == 1:
                say(f"waiting: {len(remaining)} cells remain, {len(runnable)} generated, none free")
            time.sleep(60)
            continue
        idle_rounds = 0
        key = cell_key(taken)
        run_id = have[key]["run_id"]
        say(f"START {key_name(key)} {run_id}")
        started = time.perf_counter()
        cmd = [
            sys.executable, "-m", "tools.runner", "--workflow", WORKFLOW,
            "--runs-root", str(RUNS), "--run", run_id,
            "--table", str(tables / f"worker{worker}.csv"),
        ]  # fmt: skip
        with (STORE / "logs" / f"{key_name(key)}.log").open("a", encoding="utf-8") as cell_log:
            code = subprocess.call(cmd, cwd=REPO, env=_env(), stdout=cell_log, stderr=cell_log)
        wall = time.perf_counter() - started
        if code != 0 or not summary_path(run_id).is_file():
            (STORE / "failed_runs").mkdir(exist_ok=True)
            record = {"key": list(key), "run_id": run_id, "returncode": code,
                      "wall_s": round(wall, 1), "when": _now()}  # fmt: skip
            (STORE / "failed_runs" / f"{key_name(key)}.json").write_text(
                json.dumps(record, indent=1) + "\n"
            )
            say(f"FAILED {key_name(key)} {run_id} code={code} in {wall:.0f} s (recorded, no retry)")
        else:
            say(f"END {key_name(key)} {run_id} in {wall:.0f} s")


def reset() -> int:
    """Restore every claimed cell that has no summary (a worker died on it); free the claim.

    Run only when no worker is alive: a live worker's claim is not a dead one.
    """
    have = index()
    by_name = {key_name(k): r for k, r in have.items()}
    n = 0
    for claim_dir in sorted((STORE / "claims").glob("*")):
        row = by_name.get(claim_dir.name)
        if row is None:
            continue
        if summary_path(row["run_id"]).is_file():
            continue
        restore(row["run_id"])
        claim_dir.rmdir()
        print(f"restored {claim_dir.name} ({row['run_id']})", flush=True)
        n += 1
    print(f"{n} cells restored", flush=True)
    return 0


# ------------------------------------------------------------------ checkpoint


def _runner_rows() -> dict[str, dict[str, Any]]:
    """The runner's table rows of every worker, by run id."""
    out: dict[str, dict[str, Any]] = {}
    for path in sorted((STORE / "tables").glob("worker*.csv")):
        with path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                out[row["run_id"]] = row
    return out


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=REPO, text=True, capture_output=True)


def _write_csv_json(rows: list[dict[str, Any]], csv_path: Path, columns: list[str]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns)
        w.writeheader()
        for row in rows:
            w.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in columns})
    csv_path.with_suffix(".json").write_text(json.dumps(rows, indent=1, default=str) + "\n")


def _sort_key(row: dict[str, Any]) -> tuple[int, str, str, str]:
    return (int(row["replicate"]), str(row["scenario_id"]), str(row["plant"]), str(row["tier"]))


def checkpoint(push: bool = True) -> int:
    """Score the finished cells not yet in the tables, append them, commit and push."""
    from tools.runner import TABLE_COLUMNS

    have = index()
    done = committed_keys()
    finished = [
        (k, r) for k, r in have.items() if k not in done and summary_path(r["run_id"]).is_file()
    ]
    if not finished:
        print(f"{_now()} checkpoint: nothing new ({len(done)} cells committed)", flush=True)
        return 0
    scratch = STORE / "scored"
    scratch.mkdir(exist_ok=True)
    out = scratch / f"batch_{int(time.time())}.csv"
    cmd = [sys.executable, "-m", "eval", "--workflow", WORKFLOW, "--runs-root", str(RUNS),
           "--truth-store", str(TRUTH), "--out", str(out)]  # fmt: skip
    for _k, r in finished:
        cmd += ["--run", r["run_id"]]
    proc = subprocess.run(cmd, cwd=REPO, env=_env(), text=True, capture_output=True)
    if proc.returncode != 0:
        print(f"{_now()} checkpoint: eval failed\n{proc.stdout}\n{proc.stderr}", flush=True)
        return 1
    new_rows = json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))

    # the scored table: committed rows kept, new rows added, one row per cell
    scored_path = SCORED.with_suffix(".json")
    scored = json.loads(scored_path.read_text()) if scored_path.is_file() else []
    by_key = {key_of(r): r for r in scored}
    for row in new_rows:
        by_key[key_of(row)] = row
    scored = sorted(by_key.values(), key=_sort_key)
    columns = list(scored[0]) if scored else []
    for row in scored:
        for k in row:
            if k not in columns:
                columns.append(k)
    _write_csv_json(scored, SCORED, columns)

    # the runner's table, with the replicate and the seed of each row
    runner = _runner_rows()
    table_path = TABLE.with_suffix(".json")
    table = json.loads(table_path.read_text()) if table_path.is_file() else []
    t_by_key = {key_of(r): r for r in table}
    for k, r in finished:
        row = runner.get(r["run_id"])
        if row is None:
            continue  # the runner wrote no row (a failed cell); the scored row still says so
        t_by_key[k] = {**row, "replicate": k[3], "seed": r["seed"]}
    table = sorted(t_by_key.values(), key=_sort_key)
    _write_csv_json(table, TABLE, [*TABLE_COLUMNS, "replicate", "seed"])

    counts = defaultdict(int)
    for r in scored:
        counts[int(r["replicate"])] += 1
    per_rep = ", ".join(f"{rep}: {counts.get(rep, 0)}" for rep in REPLICATES)
    msg = (
        f"P0 reseed checkpoint: {len(scored)} of {len(REPLICATES) * 78} cells scored "
        f"({per_rep})\n\n{len(finished)} cells scored in this checkpoint.\n\n{COMMIT_TRAILER}"
    )
    print(f"{_now()} checkpoint: +{len(finished)} -> {len(scored)} scored ({per_rep})", flush=True)
    if not push:
        return 0
    if (STORE / "checkpoint.pause").exists():
        print(f"{_now()} checkpoint: paused, not committing", flush=True)
        return 0
    lint = subprocess.run(["ruff", "check", ".", "-q"], cwd=REPO, capture_output=True, text=True)
    if lint.returncode != 0:
        print(f"{_now()} checkpoint: ruff failed, not committing\n{lint.stdout}", flush=True)
        return 1
    _git("add", "reports/p0_reseed.csv", "reports/p0_reseed.json",
         "reports/p0_reseed_scored.csv", "reports/p0_reseed_scored.json")  # fmt: skip
    if _git("diff", "--cached", "--quiet").returncode == 0:
        return 0
    commit = _git("commit", "-q", "-m", msg)
    if commit.returncode != 0:
        print(f"{_now()} checkpoint: commit failed\n{commit.stderr}", flush=True)
        return 1
    branch = _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    for attempt in range(4):
        pushed = _git("push", "-u", "origin", branch, "-q")
        if pushed.returncode == 0:
            head = _git("rev-parse", "--short", "HEAD").stdout.strip()
            print(f"{_now()} checkpoint: pushed {head}", flush=True)
            return 0
        time.sleep(2 ** (attempt + 1))
    print(f"{_now()} checkpoint: push failed\n{pushed.stderr}", flush=True)
    return 1


# ------------------------------------------------------------------ status, report


def workers_alive() -> int:
    proc = subprocess.run(["pgrep", "-fc", "p0_reseed.py drive"], capture_output=True, text=True)
    return int(proc.stdout.strip() or 0)


def status() -> int:
    """One line: generated, finished, committed, failed, claims, workers, projection."""
    have, done, failed = index(), committed_keys(), failed_runs()
    finished = {k for k, r in have.items() if summary_path(r["run_id"]).is_file()}
    claims = {p.name for p in (STORE / "claims").glob("*")}
    running = [c for c in claims if c not in {key_name(k) for k in finished}]
    walls = []
    for k in finished:
        with contextlib.suppress(KeyError, ValueError, OSError):
            walls.append(float(json.loads(summary_path(have[k]["run_id"]).read_text())["wall_s"]))
    total = len(REPLICATES) * 78
    left = total - len(finished | done) - len(failed)
    rate = f"{statistics.mean(walls) / 60:.0f} min/cell" if walls else "n/a"
    eta = (
        f"~{left * statistics.mean(walls) / 3600 / max(workers_alive(), 1):.0f} h left"
        if walls and workers_alive()
        else "no projection"
    )
    per_rep = {rep: sum(1 for k in finished | done if k[3] == rep) for rep in REPLICATES}
    print(
        f"{_now()} generated {len(have)}/{total}, finished {len(finished)}, committed {len(done)}, "
        f"failed {len(failed)}, running {len(running)}, workers alive {workers_alive()}, "
        f"{rate}, {eta}; per replicate {per_rep}",
        flush=True,
    )
    return 0


def _load_rows() -> list[dict[str, Any]]:
    """Replicate 0 from the sweep's scored table, plus every committed reseed row."""
    rows = json.loads(BASELINE_SCORED.read_text(encoding="utf-8"))
    path = SCORED.with_suffix(".json")
    if path.is_file():
        rows += json.loads(path.read_text(encoding="utf-8"))
    return rows


def report() -> int:
    """Per scenario, right / wrong / said none for every seed so far, and coverage medians."""
    rows = _load_rows()
    reps = sorted({int(r["replicate"]) for r in rows})
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[str(r["scenario_id"])][int(r["replicate"])].append(r)

    def tally(cells: Iterable[dict[str, Any]]) -> str:
        right = wrong = none = 0
        for r in cells:
            truth = str(r.get("truth_label") or "")
            label = str(r.get("final_label") or "")
            if r.get("attribution_exact") is True:
                right += 1
            elif label == "none" and truth != "none":
                none += 1
            else:
                wrong += 1
        n = right + wrong + none
        return f"{right}/{wrong}/{none} of {n}" if n else "-"

    print("| scenario | truth | " + " | ".join(f"rep {rep}" for rep in reps) + " |")
    print("|---|---|" + "---|" * len(reps))
    for sid in sorted(by):
        truth = next(str(r.get("truth_label")) for cells in by[sid].values() for r in cells)
        cells = " | ".join(tally(by[sid].get(rep, [])) for rep in reps)
        print(f"| {sid} | {truth} | {cells} |")
    print(
        "\nright / wrong / said none (right = exact label set; said none = `none` where the "
        "truth is a fault)\n"
    )
    cov = ["q_gas_stp_dry_coverage_90", "ch4_fraction_coverage_90", "pH_coverage_90"]
    print("| 90% coverage, median over cells | " + " | ".join(f"rep {rep}" for rep in reps) + " |")
    print("|---|" + "---|" * len(reps))
    for col in cov:
        vals = []
        for rep in reps:
            xs = [
                float(r[col])
                for r in rows
                if int(r["replicate"]) == rep and r.get(col) not in (None, "")
            ]
            vals.append(f"{statistics.median(xs):.2f} (n={len(xs)})" if xs else "-")
        print(f"| {col} | " + " | ".join(vals) + " |")
    return 0


def aggregate_tables() -> int:
    """``reports/p0_reseed_scored_aggregate.*``: intervals over the four seeds per cell."""
    from eval.aggregate import aggregate
    from eval.config import load_eval_config
    from eval.tables import write_tables

    rows = _load_rows()
    agg = aggregate(rows, load_eval_config().aggregate)
    write_tables(agg, AGGREGATE)
    reps = sorted({int(r["replicate"]) for r in rows})
    print(f"{len(agg)} cells aggregated over replicates {reps} -> {AGGREGATE}")
    return 0


# ------------------------------------------------------------------ command line


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("cells")
    g = sub.add_parser("generate")
    g.add_argument("replicate", type=int)
    d = sub.add_parser("drive")
    d.add_argument("worker", type=int)
    c = sub.add_parser("checkpoint")
    c.add_argument("--loop", type=int, default=0, help="seconds between checkpoints; 0 = once")
    c.add_argument("--no-push", action="store_true")
    sub.add_parser("status")
    sub.add_parser("report")
    sub.add_parser("aggregate")
    sub.add_parser("reset")
    args = parser.parse_args(argv)
    if args.cmd == "cells":
        for i, cell in enumerate(queue()):
            print(i, cell.replicate, cell)
        return 0
    if args.cmd == "generate":
        return generate(args.replicate)
    if args.cmd == "drive":
        return drive(args.worker)
    if args.cmd == "checkpoint":
        if not args.loop:
            return checkpoint(push=not args.no_push)
        while True:
            try:
                checkpoint(push=not args.no_push)
            except Exception as exc:  # the loop outlives one bad checkpoint
                print(f"{_now()} checkpoint: {type(exc).__name__}: {exc}", flush=True)
            time.sleep(args.loop)
    if args.cmd == "status":
        return status()
    if args.cmd == "report":
        return report()
    if args.cmd == "aggregate":
        return aggregate_tables()
    if args.cmd == "reset":
        return reset()
    return 2


if __name__ == "__main__":
    sys.exit(main())
