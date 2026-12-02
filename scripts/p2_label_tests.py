"""The power study of option (c)'s per-label admission tests (the lead's "do it", 2026-12-01).

Evaluator-side and offline: no model is called, nothing under ``workflows/`` reads this file,
its store or ``truth_store/``, and a run's truth label is read from ``scenarios/*.yaml`` only.

**What a run is.** One generated cell and seed, then the agent arm's own code steps
(:class:`workflows.p2_multi_agent.agents.AgentRun`'s procedural base, the steps the tests
read: ``read``, ``qc``, ``reference``, ``null``, ``residuals``), served by the run's real
registry over its socket, exactly as the jail's client reaches it. Then the candidate tests:
one or two statistics per label, each computed from those steps' registry tool outputs and
the observations (rule 2), with fixed settings, and each taking its extreme over every
target an agent could name (C2): every objective channel, every onset day the step search
allows, every fitted parameter, every balance window.

**The statistics** (larger is stronger evidence for the label):

* ``sensor.isolated_step``: over channels ``c`` with an observed coupled channel,
  ``|step_z_c|`` minus the largest ``|step_z|`` of ``c``'s coupled channels
  (``coupled_channels`` in ``p2.yaml``). A channel with no coupled channel observed is
  unknown, never inside (the redesign note's D1), so it is not a target.
* ``sensor.isolated_misfit``: the same with the after-fit ``rms_z``.
* ``influent.closure``: over the balance windows, the COD closure's excess outside the
  band's closure envelope, in envelope widths.
* ``influent.feed_structure``: over channels and the feed covariates (``feed_batch`` and
  each feed fraction), the residual's ``eta_squared`` from ``residual_diag``.
* ``initial_state.early_late``: over channels, ``|early_bias_z| - |late_bias_z|``.
* ``parameter.shift``: over the fitted parameters, ``|theta - default| / crlb_sd`` (the
  reference fit's optimum against the Fisher bound at the defaults).
* ``parameter.common_step``: over onset days ``d`` (the residual step search's cuts), the
  second-largest Welch ``|t|`` across channels of a step at ``d``: a step two channels
  share, which one faulty sensor cannot make.
* ``structural.broad_misfit``: the median over channels of the after-fit ``rms_z``.
* ``structural.serial``: the median over channels of ``|lag1_autocorrelation|``.

**Calibration (C1; the coordinator's rule of 2 Dec, replacing the clean-rank minimum).** Per
(plant, tier) cell, from the clean runs only:

* each statistic is standardised against the clean runs as a robust z,
  ``(x - median) / (1.4826 * MAD)`` with a floor on the scale (:data:`MAD_FLOOR`);
* a run's score is its largest z;
* each clean run is scored leave-one-out, and the threshold is the second-largest of those
  scores, so at most 1 of the n clean runs exceeds it, and a new clean run exceeds it with
  probability at most ``2 / (n + 1)`` (18.2% at n = 10, 4.9% at n = 40);
* a label is raised on a run when one of its statistics' z exceeds the threshold.

The clean-rank minimum first used here does not bound the rate: with nine statistics it raises
a label whenever one statistic beats every clean run, and a new clean run does so often
(``tests/test_p2_label_tests.py`` shows both). Faulted outcomes never set a threshold.

**Restart-safe.** One run per process; one result file per (cell, seed), written
atomically; a rerun skips every finished file. A failed run is recorded once in
``failed/`` and retried once on the next pass.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:  # run as a file in a subprocess
    sys.path.insert(0, str(REPO))

REPORT_DIR = REPO / "reports" / "p2_label_tests"

LABELS = ("sensor", "influent", "initial_state", "parameter", "structural")
"""The labels the tests admit; a run with none raised is ``none``."""

STATISTICS: dict[str, str] = {
    "sensor.isolated_step": "sensor",
    "sensor.isolated_misfit": "sensor",
    "influent.closure": "influent",
    "influent.feed_structure": "influent",
    "initial_state.early_late": "initial_state",
    "parameter.shift": "parameter",
    "parameter.common_step": "parameter",
    "structural.broad_misfit": "structural",
    "structural.serial": "structural",
}
"""Each statistic and the label it bears on."""

TRUTH_TO_LABEL = {"state": "initial_state"}
"""The scenarios' truth vocabulary onto the tests' (``state`` is ``initial_state``)."""

STEPS = ("step_read", "step_qc", "step_reference", "step_null", "step_residuals")
"""The code steps the statistics read, in order; the others (screen, MCMC, profile, the
state pair) are not run."""

CLEAN = ("S0-01", "S1-01")
FAULTED = (
    "S2-01", "S2-02", "S2-03", "S3-01", "S3-02", "S3-03", "S4-01", "S4-02",
    "S5-01", "S5-02", "S6-01", "S6-02", "S6-03", "S6-04", "S8-01",
)  # fmt: skip
"""The single-fault scenarios (the coordinator's S2 to S6 and S8-01); never S7 or H4."""

FIRST_REPLICATE = 10
"""Fresh seeds: every committed run (the P0 sweep, the P2 cells, H4) used replicate 0 or 1."""

STAGE1_CELLS = (("B", "B"), ("C", "B"), ("A", "A"))
STAGE1_CLEAN, STAGE1_FAULTED = 10, 5
STAGE2_CELLS = (("B", "A"), ("B", "B"), ("B", "C"), ("A", "C"), ("A", "A"), ("C", "B"))
STAGE2_CLEAN = 40

MIN_STEP_SIDE = 4
"""The residual step search's own margin (``step_residuals``: cuts 4 to n - 4)."""


# ------------------------------------------------------------------ the jobs


def cell_scenarios(plant: str, tier: str, ids: tuple[str, ...]) -> list[str]:
    """The scenarios of ``ids`` the §7 matrix runs at (plant, tier)."""
    from sim.run.matrix import matrix_cells

    have = {(c.scenario_id, c.plant, c.tier) for c in matrix_cells()}
    return [s for s in ids if (s, plant, tier) in have]


def jobs(stage: int) -> list[tuple[str, str, str, int]]:
    """Every (scenario, plant, tier, replicate) of a stage, cell by cell, clean first."""
    out: list[tuple[str, str, str, int]] = []
    if stage == 1:
        for plant, tier in STAGE1_CELLS:
            clean = list(CLEAN)  # the clean scenarios run at every cell, matrix or not
            for k in range(STAGE1_CLEAN):  # alternate the clean scenarios
                sid = clean[k % len(clean)]
                out.append((sid, plant, tier, FIRST_REPLICATE + k // len(clean)))
            for sid in cell_scenarios(plant, tier, FAULTED):
                out += [(sid, plant, tier, FIRST_REPLICATE + r) for r in range(STAGE1_FAULTED)]
    elif stage == 2:
        for plant, tier in STAGE2_CELLS:
            clean = list(CLEAN)  # the clean scenarios run at every cell, matrix or not
            for k in range(STAGE2_CLEAN):
                sid = clean[k % len(clean)]
                out.append((sid, plant, tier, FIRST_REPLICATE + k // len(clean)))
    else:
        raise ValueError(f"no stage {stage}")
    return out


def job_name(sid: str, plant: str, tier: str, rep: int) -> str:
    return f"{sid}-{plant}{tier}-r{rep}"


# ------------------------------------------------------------------ the statistics


def welch_steps(t: np.ndarray, z: np.ndarray) -> dict[float, float]:
    """Welch ``|t|`` of a mean step at each cut day the residual step search allows."""
    out: dict[float, float] = {}
    n = z.size
    for cut in range(MIN_STEP_SIDE, n - MIN_STEP_SIDE):
        a, b = z[:cut], z[cut:]
        pooled = math.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)
        if pooled > 0:
            out[float(t[cut])] = abs(float(a.mean() - b.mean())) / pooled
    return out


def _finite(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _isolated(values: dict[str, float], coupled: dict[str, list[str]]) -> float | None:
    """Over channels with an observed coupled channel: its value minus its coupled maximum."""
    best = None
    for c, v in values.items():
        partners = [values[k] for k in coupled.get(c, []) if k in values]
        if not partners:
            continue  # no coupled channel observed: unknown, never inside (D1)
        d = v - max(partners)
        best = d if best is None else max(best, d)
    return best


def _plain(x: Any) -> Any:
    """JSON values: numbers as floats (non-finite as ``None``), arrays as lists."""
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_plain(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, float, np.integer, np.floating)):
        return _finite(x)
    return x


SUMMARY_KEYS = ("step_z", "step_day", "early_bias_z", "late_bias_z", "lag1_autocorrelation",
                "rmse_z", "bias_z", "n")  # fmt: skip
"""The residual summaries the code steps write per channel (``step_residuals``)."""


def snapshot(base: Any, outputs: dict[int, Any]) -> dict[str, Any]:
    """What the statistics read of one run, as plain JSON: kept so they can be recomputed.

    ``base`` is the procedural workflow after :data:`STEPS`; ``outputs`` its recorder's
    tool outputs by call index (``CodeRecorder``). Every value is a registry tool's output,
    a summary the code steps computed from one, or the observations.
    """
    channels: dict[str, Any] = {}
    pred = base.reference_prediction
    for name, r in (base.residuals or {}).items():
        s = base.series[name]
        entry = {k: r.get(k) for k in SUMMARY_KEYS}
        out = outputs.get(r.get("call_index")) if r.get("call_index") is not None else None
        entry["covariates"] = {
            str(c.name): c.eta_squared for c in (getattr(out, "covariates", None) or [])
        }
        if pred is not None:
            m = np.isfinite(s.raw) & (s.t >= base.cal[0]) & (s.t <= base.cal[1])
            t = s.t[m]
            resid = s.raw[m] - np.interp(
                t, np.asarray(pred.t, dtype=float), np.asarray(pred.outputs[s.channel], dtype=float)
            )
            entry["t"], entry["z"] = t, resid / base.reference_sd.get(name, s.sd)[m]
        channels[name] = entry
    ref = base.reference or {}
    env = (base.band or {}).get("cod_closure_windows") or {}
    describe = next(
        (o for o in outputs.values() if hasattr(o, "parameter_names") and hasattr(o, "defaults")),
        None,
    )
    fim = next(
        (o for o in outputs.values() if hasattr(o, "crlb_sd") and hasattr(o, "parameters")),
        None,
    )
    fit = base.reference_fit
    return _plain({
        "coupled": base.cfg["coupled_channels"],
        "channels": channels,
        "after_fit": {c: ch["after_fit"] for c, ch in (ref.get("channels") or {}).items()},
        "closure_envelope": [env.get("min"), env.get("max")],
        "closures": [w.get("closure") for w in (base.window_closures or [])],
        "defaults": None if describe is None
        else dict(zip(describe.parameter_names, describe.defaults, strict=True)),
        "crlb_sd": None if fim is None else dict(zip(fim.parameters, fim.crlb_sd, strict=True)),
        "fit": None if fit is None else dict(zip(fit.parameters, fit.theta, strict=True)),
        "at_bound": [] if fit is None else list(fit.at_bound),
    })  # fmt: skip


def statistics(snap: dict[str, Any]) -> dict[str, Any]:
    """Every statistic of one run from its :func:`snapshot`.

    Returns the statistics (``None`` where a statistic has no target in this run) and,
    under ``detail``, the target each one's extreme was taken at.
    """
    coupled = {k: list(v) for k, v in snap["coupled"].items()}
    res = snap["channels"]
    stats: dict[str, float | None] = dict.fromkeys(STATISTICS)
    detail: dict[str, Any] = {}

    step = {c: abs(_finite(r.get("step_z")) or 0.0) for c, r in res.items()}
    stats["sensor.isolated_step"] = _isolated(step, coupled)
    rms = {
        c: v
        for c, a in (snap.get("after_fit") or {}).items()
        if c in res and (v := _finite(a.get("rms_z"))) is not None
    }
    stats["sensor.isolated_misfit"] = _isolated(rms, coupled)

    lo, hi = (_finite(x) for x in snap.get("closure_envelope") or [None, None])
    closures = [c for c in (_finite(x) for x in snap.get("closures") or []) if c is not None]
    if closures and lo is not None and hi is not None and hi > lo:
        excess = [max(c - hi, lo - c) / (hi - lo) for c in closures]
        stats["influent.closure"] = max(excess)
        detail["influent.closure"] = int(np.argmax(excess))

    feed_best, feed_at = None, None
    for c, r in res.items():
        for name, eta in (r.get("covariates") or {}).items():
            if name != "feed_batch" and not name.startswith("feed_"):
                continue
            v = _finite(eta)
            if v is not None and (feed_best is None or v > feed_best):
                feed_best, feed_at = v, [c, name]
    stats["influent.feed_structure"] = feed_best
    detail["influent.feed_structure"] = feed_at

    el = {
        c: abs(_finite(r.get("early_bias_z")) or 0.0) - abs(_finite(r.get("late_bias_z")) or 0.0)
        for c, r in res.items()
        if r.get("early_bias_z") is not None
    }
    if el:
        stats["initial_state.early_late"] = max(el.values())
        detail["initial_state.early_late"] = max(el, key=el.__getitem__)

    shift = {}
    defaults, sd, fit = snap.get("defaults") or {}, snap.get("crlb_sd") or {}, snap.get("fit") or {}
    for name, theta in fit.items():
        s, d = _finite(sd.get(name)), _finite(defaults.get(name))
        if s is not None and s > 0 and d is not None and _finite(theta) is not None:
            shift[name] = abs(float(theta) - d) / s
    if shift:
        stats["parameter.shift"] = max(shift.values())
        detail["parameter.shift"] = max(shift, key=shift.__getitem__)

    per_day: dict[float, list[float]] = {}
    for r in res.values():
        if r.get("t") is None:
            continue
        t = np.asarray(r["t"], dtype=float)
        z = np.asarray([np.nan if v is None else v for v in r["z"]], dtype=float)
        keep = np.isfinite(z)
        for d, v in welch_steps(t[keep], z[keep]).items():
            per_day.setdefault(d, []).append(v)
    for d, vals in per_day.items():
        if len(vals) >= 2:
            second = sorted(vals)[-2]
            if stats["parameter.common_step"] is None or second > stats["parameter.common_step"]:
                stats["parameter.common_step"], detail["parameter.common_step"] = second, d

    if rms:
        stats["structural.broad_misfit"] = float(np.median(list(rms.values())))
    lag = [abs(_finite(r.get("lag1_autocorrelation")) or 0.0) for r in res.values()]
    if lag:
        stats["structural.serial"] = float(np.median(lag))
    return {"statistics": stats, "detail": detail}


# ------------------------------------------------------------------ one run (one process)


def run_one(sid: str, plant_id: str, tier: str, rep: int, store: Path) -> dict[str, Any]:
    """Generate one cell and seed, run the code steps, compute the statistics."""
    import tools.client as client
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run
    from sim.run.matrix import at_plant_horizon
    from tools import open_registry
    from tools.p2_live import COMMITTED_P2_AGENTS
    from tools.runner import truth_store_for
    from tools.server import RegistryServer
    from tools.workflow_config import load_p2, sandbox_config
    from workflows.p2_multi_agent import agents
    from workflows.p2_multi_agent import workflow as wf

    root = store / "runs"
    root.mkdir(parents=True, exist_ok=True)
    plant = load_plant_config(plant_id)
    scenario = at_plant_horizon(load_scenario(REPO / "scenarios" / f"{sid}.yaml"), plant)
    timing: dict[str, float] = {}
    started = time.perf_counter()
    art = generate_run(scenario, tier, plant=plant, replicate=rep, runs_root=root)
    timing["generate"] = round(time.perf_counter() - started, 1)
    registry = open_registry(
        art.run_id,
        runs_root=root,
        truth_store=truth_store_for(root),
        scenario=scenario,
        wall_clock_enforced=False,
    )
    sock_dir = Path(tempfile.mkdtemp(prefix="plt"))  # a Unix socket path must stay short
    server = RegistryServer(
        registry, sock_dir / "r.sock", run_dir=root / art.run_id, workflow="p2_label_tests"
    ).start()
    os.environ[client.SOCKET_ENV] = str(sock_dir / "r.sock")
    wf.tools = client  # the workflow side reaches the registry as the jail's client does
    agents.tools = client
    try:
        cfg = json.loads(json.dumps(sandbox_config(load_p2(COMMITTED_P2_AGENTS))))
        run = agents.AgentRun(cfg)
        base = run.base
        for name in STEPS:
            if name == "step_residuals" and not (base.reference is not None and base.placement):
                timing[name] = 0.0
                continue
            t0 = time.perf_counter()
            getattr(base, name)()
            timing[name] = round(time.perf_counter() - t0, 1)
        used = client.remaining()
        meta = {
            "job": job_name(sid, plant_id, tier, rep),
            "scenario": sid,
            "plant": plant_id,
            "tier": tier,
            "replicate": rep,
            "run_id": art.run_id,
            # the truth label from the scenario file only (never truth_store/)
            "truth": [TRUTH_TO_LABEL.get(x, x) for x in scenario.truth_label],
            "level": int(scenario.level),
            "null": None
            if base.table is None
            else {k: base.table[k] for k in ("NB", "NM", "NS", "failed_channels", "null_rejected")},
            "reference_ok": base.reference is not None,
            "codes": list(base.codes),
            "timing_s": {**timing, "total": round(time.perf_counter() - started, 1)},
            "evaluations_left": int(used.simulator_evals),
        }
        snap = {"meta": _plain(meta), **snapshot(base, dict(base.rec.outputs))}
        # kept before the statistics run: a definition can be recomputed without a rerun
        _write(store / "snapshots" / f"{meta['job']}.json", snap)
    finally:
        server.stop()
        shutil.rmtree(sock_dir, ignore_errors=True)
    return {**snap["meta"], **statistics(snap)}


def _write(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1, sort_keys=True, default=str) + "\n")
    os.replace(tmp, path)


def one(argv: list[str]) -> int:
    """The child process: one job, its result file, its run directory removed."""
    sid, plant, tier, rep, store = argv[0], argv[1], argv[2], int(argv[3]), Path(argv[4])
    name = job_name(sid, plant, tier, rep)
    kept = store / "snapshots" / f"{name}.json"
    try:
        if kept.is_file():  # the run is done: only its statistics are recomputed
            snap = json.loads(kept.read_text())
            record = {**snap["meta"], **statistics(snap)}
        else:
            record = run_one(sid, plant, tier, rep, store)
    except Exception as exc:  # recorded, reported, retried once
        _write(store / "failed" / f"{name}.json", {"job": name, "error": repr(exc)[:2000]})
        return 1
    _write(store / "results" / f"{name}.json", record)
    shutil.rmtree(store / "runs" / record["run_id"], ignore_errors=True)
    (store / "failed" / f"{name}.json").unlink(missing_ok=True)
    return 0


def drive(store: Path, stage: int, part: str = "0/1") -> None:
    """Run every job of this part that has no result, one process each."""
    i, n = (int(x) for x in part.split("/"))
    # a stage-2 job stage 1 also runs is stage 1's: never two processes on one job
    theirs = set(jobs(1)) if stage == 2 else set()
    for j, (sid, plant, tier, rep) in enumerate(jobs(stage)):
        if j % n != i or (sid, plant, tier, rep) in theirs:
            continue
        name = job_name(sid, plant, tier, rep)
        if (store / "results" / f"{name}.json").is_file():
            continue
        failed = store / "failed" / f"{name}.json"
        tries = json.loads(failed.read_text()).get("tries", 1) if failed.is_file() else 0
        if tries >= 2:
            continue  # failed twice: reported, not retried again
        print(f"START {name}", flush=True)
        t0 = time.perf_counter()
        code = subprocess.call([sys.executable, __file__, "one", sid, plant, tier, str(rep),
                                str(store)])  # fmt: skip
        if code != 0 and failed.is_file():
            rec = json.loads(failed.read_text())
            rec["tries"] = tries + 1
            _write(failed, rec)
        print(f"{'DONE' if code == 0 else 'FAILED'} {name} in {time.perf_counter() - t0:.0f} s",
              flush=True)  # fmt: skip


# ------------------------------------------------------------------ calibration and the table


MAD_FLOOR = 1e-6
"""The smallest robust scale a statistic is standardised by, relative to ``max(1, |median|)``
of its reference values: a statistic constant across the clean runs (a zero MAD) would
otherwise make any departure infinitely anomalous."""


def robust_z(
    run: dict[str, float | None], reference: list[dict[str, float | None]]
) -> dict[str, float | None]:
    """Each statistic standardised against the reference clean runs.

    ``z_s = (x_s - median) / max(1.4826 * MAD, MAD_FLOOR * max(1, |median|))``, every
    statistic oriented "larger is more anomalous" (all nine are). ``None`` where the run or
    every reference run lacks the statistic.
    """
    out: dict[str, float | None] = {}
    for s in STATISTICS:
        x = run.get(s)
        ref = np.asarray([r[s] for r in reference if r.get(s) is not None], dtype=float)
        if x is None or ref.size == 0:
            out[s] = None
            continue
        med = float(np.median(ref))
        mad = float(np.median(np.abs(ref - med)))
        scale = max(1.4826 * mad, MAD_FLOOR * max(1.0, abs(med)))
        out[s] = (float(x) - med) / scale
    return out


def score(z: dict[str, float | None]) -> float:
    """The run's score: its largest standardised statistic (``-inf`` with none defined)."""
    vals = [v for v in z.values() if v is not None]
    return max(vals) if vals else -math.inf


def calibrate(clean: list[dict[str, float | None]]) -> dict[str, Any]:
    """The run-level threshold (C1), from clean runs only (the coordinator's rule, 2 Dec).

    Each clean run is scored leave-one-out, against the other clean runs. The threshold is
    the second-largest of those scores, so at most 1 of the n clean runs exceeds it; a new
    clean run then exceeds it with probability at most ``2 / (n + 1)`` (exchangeability).
    """
    n = len(clean)
    scores = [score(robust_z(c, [o for j, o in enumerate(clean) if j != k]))
              for k, c in enumerate(clean)]  # fmt: skip
    ordered = sorted(scores, reverse=True)
    threshold = ordered[1] if n >= 2 else math.inf
    return {"n_clean": n, "threshold": threshold, "clean_scores": scores,
            "bound": 2 / (n + 1)}  # fmt: skip


def raised(run: dict[str, float | None], clean: list[dict[str, float | None]], threshold: float,
           exclude: int | None = None) -> list[str]:  # fmt: skip
    """The labels a run raises: one of the label's statistics standardised above the threshold.

    The run is standardised against every clean run but itself (``exclude``: its own index).
    """
    z = robust_z(run, [c for j, c in enumerate(clean) if j != exclude])
    return [
        label
        for label in LABELS
        if any(v is not None and v > threshold for s, v in z.items() if STATISTICS[s] == label)
    ]


def cross_validated(clean: list[dict[str, float | None]]) -> dict[str, int]:
    """Clean false alarms out of sample: calibrate on one half, count flags on the other.

    The halves are the even- and odd-indexed clean runs (in their file order), each way.
    """
    halves = (clean[0::2], clean[1::2])
    flagged = 0
    for train, test in (halves, halves[::-1]):
        if len(train) < 2:
            continue
        tau = calibrate(train)["threshold"]
        flagged += sum(1 for run in test if raised(run, train, tau))
    return {"flagged": flagged, "n": len(clean)}


def clean_rank_p(value: float | None, reference: list[float]) -> float | None:
    """``(1 + #{reference >= value}) / (len(reference) + 1)``; ``None`` for no value.

    The replaced rule's p-value (the minimum over statistics of these, against one threshold
    on the clean minima). It does not bound the false-alarm rate with nine statistics; it is
    kept for the test that shows it fails (``tests/test_p2_label_tests.py``).
    """
    if value is None or not reference:
        return None
    return (1 + sum(1 for x in reference if x >= value)) / (len(reference) + 1)


def p0_sweep(plant: str, tier: str) -> dict[str, dict[str, Any]]:
    """What P0 scored per scenario at (plant, tier), from the committed sweep (replicate 0)."""
    import csv

    path = REPO / "reports" / "p0_sweep_scored.csv"
    out = {}
    for row in csv.DictReader(path.open(encoding="utf-8")):
        if row["plant"] == plant and row["tier"] == tier:
            out[row["scenario_id"]] = {
                "truth": row["truth_label"],
                "final_label": row["final_label"],
                "primary_in_truth": row["primary_in_truth"] == "True",
            }
    return out


def table(store: Path) -> dict[str, Any]:
    """The stage table, per cell: the threshold and each label's clean false alarms.

    Beside them: each label's hit rate and the confusion on the faulted seeds, and P0's
    sweep on the same scenarios.
    """
    results = [json.loads(p.read_text()) for p in sorted((store / "results").glob("*.json"))]
    cells: dict[str, Any] = {}
    for plant, tier in sorted({(r["plant"], r["tier"]) for r in results}):
        rows = [r for r in results if (r["plant"], r["tier"]) == (plant, tier)]
        clean_rows = [r for r in rows if r["truth"] == ["none"]]
        faulted = [r for r in rows if r["truth"] != ["none"]]
        clean = [r["statistics"] for r in clean_rows]
        cal = calibrate(clean)
        tau = cal["threshold"]
        clean_raised = [raised(c, clean, tau, exclude=k) for k, c in enumerate(clean)]
        confusion: dict[str, dict[str, int]] = {}
        per_label: dict[str, Any] = {}
        for r in faulted:
            truth = r["truth"][0]
            got = raised(r["statistics"], clean, tau) or ["none"]
            row = confusion.setdefault(truth, {})
            for g in got:
                row[g] = row.get(g, 0) + 1
            row["_runs"] = row.get("_runs", 0) + 1
        for label in LABELS:
            mine = [r for r in faulted if r["truth"][0] == label]
            hits = sum(1 for r in mine if label in raised(r["statistics"], clean, tau))
            per_label[label] = {
                "clean_false_alarms": sum(1 for x in clean_raised if label in x),
                "faulted_runs": len(mine),
                "hits": hits,
                "scenarios": sorted({r["scenario"] for r in mine}),
            }
        sweep = p0_sweep(plant, tier)
        p0 = {sid: sweep[sid] for sid in sorted({r["scenario"] for r in rows}) if sid in sweep}
        per_stat = {}
        for s in STATISTICS:
            ref = [c[s] for c in clean if c[s] is not None]
            top = max(ref) if ref else None
            per_stat[s] = {
                "clean_max": top,
                "beyond_clean_max": {
                    label: sum(
                        1
                        for r in faulted
                        if r["truth"][0] == label
                        and top is not None
                        and r["statistics"][s] is not None
                        and r["statistics"][s] > top
                    )
                    for label in LABELS
                },
            }
        # every run's standardised statistics, so a reader can recompute the table: a clean
        # run against the other clean runs, a faulted run against all of them
        runs = [
            {"job": r["job"], "truth": r["truth"], "clean": True,
             "z": robust_z(c, [o for j, o in enumerate(clean) if j != k]),
             "raised": clean_raised[k]}
            for k, (r, c) in enumerate(zip(clean_rows, clean, strict=True))
        ] + [
            {"job": r["job"], "truth": r["truth"], "clean": False,
             "z": robust_z(r["statistics"], clean),
             "raised": raised(r["statistics"], clean, tau)}
            for r in faulted
        ]  # fmt: skip
        cells[f"{plant}/{tier}"] = {
            **cal,
            "indicative_only": cal["n_clean"] < STAGE2_CLEAN,
            "clean_runs_any_label": sum(1 for x in clean_raised if x),
            "cross_validated": cross_validated(clean),
            "runs": runs,
            "faulted_runs": len(faulted),
            "labels": per_label,
            "confusion": confusion,
            "per_statistic": per_stat,
            "p0_sweep": p0,
        }
    return {"cells": cells, "n_results": len(results)}


def write_report(store: Path, out: Path = REPORT_DIR) -> dict[str, Any]:
    """``table.json`` and a readable ``table.md`` under ``reports/p2_label_tests/``."""
    t = table(store)
    out.mkdir(parents=True, exist_ok=True)
    (out / "table.json").write_text(json.dumps(t, indent=1, sort_keys=True, default=str) + "\n")
    lines = ["# Option (c) label tests: power study", ""]
    for cell, c in t["cells"].items():
        cv = c["cross_validated"]
        lines += [
            f"## {cell}: {c['n_clean']} clean, {c['faulted_runs']} faulted",
            "",
            f"- Threshold: a label is raised when one of its statistics' robust z exceeds "
            f"{c['threshold']:.3f} (the second-largest leave-one-out clean score).",
            f"- False-alarm bound for a new clean run at n = {c['n_clean']}: at most "
            f"{c['bound']:.1%} (2/(n+1))."
            + (
                " **Indicative only**: the 5% claim (C1) needs 40 clean seeds (stage 2)."
                if c["indicative_only"]
                else ""
            ),
            f"- Clean runs raising any label, in sample (leave-one-out): "
            f"{c['clean_runs_any_label']} of {c['n_clean']} (at most 1 by construction).",
            f"- Clean runs raising any label, cross-validated (calibrated on half, counted on "
            f"the other half, each way): {cv['flagged']} of {cv['n']}.",
            "",
            "| label | clean false alarms | hits on its faulted seeds | scenarios |",
            "|---|---|---|---|",
        ]
        for label, v in c["labels"].items():
            lines.append(
                f"| {label} | {v['clean_false_alarms']} of {c['n_clean']} | "
                f"{v['hits']} of {v['faulted_runs']} | {', '.join(v['scenarios'])} |"
            )
        lines += ["", "Confusion (truth -> labels raised; `none` = nothing raised):", ""]
        for truth, row in sorted(c["confusion"].items()):
            runs = row.get("_runs", 0)
            got = ", ".join(f"{k} {v}" for k, v in sorted(row.items()) if k != "_runs")
            lines.append(f"- {truth} ({runs} runs): {got}")
        lines += ["", "P0 (committed sweep, replicate 0):", ""]
        for sid, v in c["p0_sweep"].items():
            ok = "right" if v["primary_in_truth"] else "wrong"
            lines.append(f"- {sid}: truth {v['truth']}, P0 {v['final_label']} ({ok})")
        lines.append("")
    (out / "table.md").write_text("\n".join(lines) + "\n")
    return t


def main(argv: list[str] | None = None) -> int:
    """``one``, ``run --stage N [--part i/n]``, ``report``."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "one":
        return one(argv[1:])
    ap = argparse.ArgumentParser(prog="p2_label_tests")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--store", type=Path, required=True)
    r.add_argument("--stage", type=int, required=True)
    r.add_argument("--part", default="0/1")
    p = sub.add_parser("report")
    p.add_argument("--store", type=Path, required=True)
    p.add_argument("--out", type=Path, default=REPORT_DIR)
    sub.add_parser("plan")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        drive(a.store, a.stage, a.part)
    elif a.cmd == "report":
        print(json.dumps(write_report(a.store, a.out), indent=1, default=str)[:4000])
    else:
        for stage in (1, 2):
            print(stage, len(jobs(stage)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
