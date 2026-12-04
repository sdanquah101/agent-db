"""EVALUATOR-SIDE information budget: how much of each fault is in the observations at all.

**This is an evaluator's analysis, not a workflow** (the lead's "Go" of 2026-12-04, step
2). It calls the truth simulator (``sim/``, called, not changed) and knows which run is
faulted, exactly as the oracle rows of the bake-off do; no diagnoser module may import it.

For a scenario, a plant and a seed, the truth is simulated twice from the same seeds, with
the scenario's faults and without them. Both are read through a **noise-free** copy of the
tier's observation model: each sensor's truth channel at its own sample times, with the
scenario's sensor faults applied (ramp with recalibration, scale, stuck reading) and no
noise, drift, gap or fouling. The feed assays of the tier are compared the same way (the
generator draws the same assay noise in both runs, so their difference is the fault's).

Two numbers per scenario and cell, as the decisions entry defines them:

* **all else known**: ``d' = sqrt(sum_i (delta_i / sigma_i)^2)`` over every sample of every
  sensor and feed assay the tier observes, ``sigma_i`` the declared measurement noise at
  the clean value. An upper bound on any method.
* **nuisance-aware**: the same after the whitened difference is projected off the
  directions the declared nuisance spans: each feed's COD fractionation, the kinetic
  constants the fitted model declares as calibratable, and the initial state (each biomass
  group at day 0). The directions are finite-difference sensitivities.

**Which simulator each part comes from.** The fault's effect ``delta`` is from ``sim/``'s
own ``simulate_truth``, twice. The sensitivities are from the bake-off's numba stand-in
configured as the truth model (``oracle.simulate_given``: the truth extensions, the run's
own true fractionation, solids and active volume, on the run's feed log), one perturbed
run per direction against one unperturbed run; ``reports/p3_bakeoff/fastsim.json`` has the
stand-in's agreement with ``sim/``. A fractionation direction also moves that feed's COD,
TKN and alkalinity assays, computed with the generator's own assay function.

Beside the hard projection, a **range-weighted** number is kept: each direction is free
only as far as its declared range (the Dirichlet concentration of the catalogue, the
calibration bounds of ``configs/tools/model.yaml``), and for the initial state, which has
no declared range, as far as the healthy digesters of the same plant differ at day 0 (the
spread of the clean runs' burn-in states, an evaluator-side quantity). It equals the hard
projection when a range is wide and the all-else-known number when it is narrow.

What ``d'`` does not measure, said here once: a fault that changes no value. Informative
missingness (S4-02) removes samples, a stuck sensor (S2-02) is betrayed by the noise it
no longer has, and a tool failure (S8-01's second half) is not in the record at all.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import zlib
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import oracle  # noqa: E402
from scripts.p3_bakeoff.generate import DEFAULT_STORE  # noqa: E402
from scripts.p3_bakeoff.jobs import FAULTED, Job, load  # noqa: E402

REPLICATES = tuple(range(400, 410))
"""Development replicates of the transfer study (400 to 439 are reserved for it)."""
CELLS = (("B", "B"), ("C", "B"), ("B", "C"), ("B", "A"))
NAMEABLE, BORDERLINE = 4.0, 2.0
"""Class bounds on the nuisance-aware d', fixed by the decisions entry of 2026-12-04."""
FRACTION_STEP, LOG_STEP = 0.02, 0.05
"""Finite-difference steps: absolute on a COD fraction, in the log on a multiplier."""
FAMILIES = ("fractionation", "kinetics", "initial_state")
NO_MEAN_SHIFT = {
    "informative_missingness": "removes samples; changes no value",
    "ch4_analyser_flatline": "a stuck reading: betrayed by the noise it lacks, not its mean",
    "tool_failure": "not in the record",
}
"""Fault types whose evidence d' does not measure."""


def dprime(delta: np.ndarray, sigma: np.ndarray) -> float:
    """``sqrt(sum (delta / sigma)^2)``: the detectability of a known mean shift."""
    delta, sigma = np.asarray(delta, dtype=float), np.asarray(sigma, dtype=float)
    if delta.size == 0:
        return 0.0
    return float(np.sqrt(np.sum((delta / sigma) ** 2)))


def projected(delta: np.ndarray, directions: np.ndarray) -> float:
    """Norm of ``delta`` after least-squares removal of the span of ``directions``' columns."""
    delta = np.asarray(delta, dtype=float)
    if delta.size == 0 or directions.size == 0:
        return float(np.linalg.norm(delta))
    coef, *_ = np.linalg.lstsq(directions, delta, rcond=1e-10)
    return float(np.linalg.norm(delta - directions @ coef))


def weighted(delta: np.ndarray, directions: np.ndarray, prior_sd: np.ndarray) -> float:
    """``sqrt(delta' (I + S L S')^-1 delta)``: each direction free as far as its prior sd."""
    delta = np.asarray(delta, dtype=float)
    if delta.size == 0 or directions.size == 0:
        return float(np.linalg.norm(delta))
    s = directions * np.asarray(prior_sd, dtype=float)[None, :]
    inner = np.eye(s.shape[1]) + s.T @ s
    explained = (s.T @ delta) @ np.linalg.solve(inner, s.T @ delta)
    return float(math.sqrt(max(float(delta @ delta) - float(explained), 0.0)))


def classify(value: float) -> str:
    """The fixed classes: nameable at 4 or more, borderline from 2, erased below."""
    return "nameable" if value >= NAMEABLE else "borderline" if value >= BORDERLINE else "erased"


# ------------------------------------------------------------------ noise-free observation


def read_sensor(
    spec: Any,
    channels: Any,
    horizon: float,
    faults: Any = None,
    recalibration_interval_d: float = math.inf,
) -> tuple[np.ndarray, np.ndarray]:
    """One sensor's sample times and noise-free readings, with its injected faults.

    The fault arithmetic is ``sim.observation.model``'s own, less the random blocks: a ramp
    accumulates since the last recalibration after its onset where the instrument is
    recalibrated, a scale multiplies from its onset, a stuck sensor repeats its last
    reading.
    """
    from sim.observation import sample_times

    t = sample_times(spec.sampling_interval_d, horizon)
    value = np.interp(t, channels.t, channels[spec.channel]).astype(float)
    if faults is None:
        return t, value
    if spec.name in faults.ramps:
        onset, rate = faults.ramps[spec.name]
        elapsed = np.maximum(t - onset, 0.0)
        if spec.drift is not None and spec.drift.recalibrated:
            since = t - np.floor(t / recalibration_interval_d) * recalibration_interval_d
            elapsed = np.where(t >= onset, np.minimum(elapsed, since), 0.0)
        value = value + rate * elapsed
    if spec.name in faults.scales:
        onset, factor = faults.scales[spec.name]
        value = np.where(t >= onset, value * factor, value)
    if spec.name in faults.flatlines:
        onset, end = faults.flatlines[spec.name]
        for i in range(1, t.size):
            if onset <= t[i] < end:
                value[i] = value[i - 1]
    return t, value


def noise_sd(noise: Any, value: np.ndarray) -> np.ndarray:
    """Declared measurement sd at a value: relative and absolute terms in quadrature."""
    return np.sqrt((noise.cv * np.asarray(value, dtype=float)) ** 2 + noise.sd_abs**2)


def sensor_block(config: Any, tier: str, clean: Any, other: Any, horizon: float,
                 faults: Any = None) -> dict[str, np.ndarray]:  # fmt: skip
    """Per sensor of a tier: ``(other - clean) / sigma`` on that sensor's samples."""
    spec_tier = config.tiers[tier]
    out = {}
    for name in spec_tier.sensors:
        spec = config.sensors[name]
        _, base = read_sensor(spec, clean, horizon)
        _, moved = read_sensor(spec, other, horizon, faults, spec_tier.recalibration_interval_d)
        out[name] = (moved - base) / noise_sd(spec.noise, base)
    return out


def assay_keys(record: Any, feed_assays: tuple[str, ...]) -> list[tuple[str, str, int]]:
    """The tier's feed assays of a run, in a fixed order: (feed, assay, sample day)."""
    return sorted((a.feed_id, a.assay, a.sample_day) for a in record.assays
                  if a.assay in feed_assays)  # fmt: skip


def assay_block(clean: Any, other: Any, feed_assays: tuple[str, ...],
                assay_noise: Any) -> np.ndarray:  # fmt: skip
    """``(other - clean) / sigma`` on the clean run's feed assays visible at a tier.

    Both runs come from one seed, so an assay's noise draw is the same in both and the
    difference is the fault's effect on the assayed quantity, times ``1 + cv z``: the
    declared repeatability (3 to 10 %) is the relative error of this block.
    """
    there = {(a.feed_id, a.assay, a.sample_day): a.value for a in other.assays}
    here = {(a.feed_id, a.assay, a.sample_day): a.value for a in clean.assays}
    out = []
    for key in assay_keys(clean, feed_assays):
        base = float(here[key])
        sd = float(noise_sd(assay_noise[key[1]], np.array(base)))
        out.append((float(there.get(key, base)) - base) / sd if sd > 0 else 0.0)
    return np.array(out, dtype=float)


# ------------------------------------------------------------------ the two truths


def changes_truth(plan: Any) -> bool:
    """Whether a fault plan changes the digester (and not only its record)."""
    return bool(plan.influent or plan.parameter or plan.state) or not plan_mixing(plan).ideal


def plan_mixing(plan: Any) -> Any:
    from sim.faults import load_fault_config, truth_mixing

    return truth_mixing(plan, load_fault_config())


def truths(scenario: Any, plant: Any, replicate: int) -> tuple[Any, Any]:
    """``(clean, faulted)`` truths of a scenario from one set of seeds.

    A fault that lives in the record only (a sensor fault, an omitted extension of the
    *fitted* model, a tool failure) leaves the digester alone, so the faulted truth is the
    clean one and is not simulated again; its plan is still the faulted plan.
    """
    from sim.faults import build_plan
    from sim.run.harness import simulate_truth
    from sim.run.seeds import RunSeeds

    seeds = RunSeeds.derive(scenario.seed, plant.id, replicate)
    clean = simulate_truth(scenario.model_copy(update={"faults": ()}), plant, seeds)
    feed_ids = tuple(clean.influent.observed.feed_log_kg_wet_d)
    plan = build_plan(scenario, [f.name for f in plant.feeds], fault_seed=seeds.fault)
    if not changes_truth(plan):
        return clean, SimpleNamespace(channels=clean.channels, plan=plan,
                                      influent=clean.influent, feed_ids=feed_ids)  # fmt: skip
    return clean, simulate_truth(scenario, plant, seeds)


# ------------------------------------------------------------------ nuisance directions


def kinetic_ranges() -> dict[str, tuple[float, float]]:
    """The fitted model's calibratable kinetic multipliers and their declared bounds."""
    cfg = yaml.safe_load((REPO / "configs" / "tools" / "model.yaml").read_text("utf-8"))
    return {name: (float(p["lower"]), float(p["upper"]))
            for name, p in cfg["parameters"].items() if p["group"] == "kinetics"}  # fmt: skip


def nudged(fraction: Any, name: str, step: float) -> Any:
    """A fractionation with one component raised by ``step``, the others scaled to sum to 1."""
    parts = fraction.model_dump()
    rest = 1.0 - parts[name]
    scale = (rest - step) / rest
    moved = {k: (v + step if k == name else v * scale) for k, v in parts.items()}
    return type(fraction)(**moved)


def directions(clean: Any, scenario: Any, plant: Any, rtol: float = 1e-3) -> dict[str, Any]:
    """Finite-difference sensitivities of the clean digester, as stand-in channel series.

    Returns the unperturbed channels, one perturbed channel series per direction, each
    direction's family, step and prior sd (``None`` for the initial state, set later from
    the clean runs' spread), and for fractionation directions the moved fractionation.
    """
    ctx = oracle.context(plant.id)
    truth = clean.influent.truth
    run = SimpleNamespace(plant=plant.id, duration_days=float(scenario.duration_days),
                          feed_log=clean.influent.observed.feed_log_kg_wet_d)  # fmt: skip
    base = {"fractions": dict(truth.fractionations.fractionations),
            "volume_error": float(clean.geometry.error_fraction),
            "ts": {f: np.asarray(truth.feeds[f].ts, dtype=float) for f in ctx.feed_ids},
            "rtol": rtol}  # fmt: skip
    out: dict[str, Any] = {"base": oracle.simulate_given(run, **base), "columns": []}
    for feed in ctx.feed_ids:
        frac = base["fractions"][feed]
        kappa = float(ctx.catalogue.feeds[feed].fractionation_concentration)
        for name, share in frac.model_dump().items():
            if share <= 0.0 or share + FRACTION_STEP >= 1.0:
                continue
            moved = nudged(frac, name, FRACTION_STEP)
            series = oracle.simulate_given(run, **{**base, "fractions": {**base["fractions"],
                                                                         feed: moved}})  # fmt: skip
            out["columns"].append({
                "name": f"{feed}.{name}", "family": "fractionation", "step": FRACTION_STEP,
                "prior_sd": math.sqrt(share * (1.0 - share) / (kappa + 1.0)),
                "channels": series, "feed": feed, "fraction": moved})  # fmt: skip
    for name, (lower, upper) in kinetic_ranges().items():
        series = oracle.simulate_given(run, **base,
                                       constant_kinetics={name: math.exp(LOG_STEP)})  # fmt: skip
        out["columns"].append({
            "name": name, "family": "kinetics", "step": LOG_STEP,
            "prior_sd": math.log(upper / lower) / math.sqrt(12.0), "channels": series})  # fmt: skip
    names = clean.state_names
    for state in oracle.BIOMASS:
        if state not in names:
            continue
        series = oracle.simulate_given(run, **base, start_scale={state: math.exp(LOG_STEP)})
        out["columns"].append({"name": f"start.{state}", "family": "initial_state",
                               "step": LOG_STEP, "prior_sd": None, "channels": series})  # fmt: skip
    return out


def assay_direction(clean: Any, column: dict[str, Any], feed_assays: tuple[str, ...],
                    assay_noise: Any, catalogue: Any, params: Any) -> np.ndarray:  # fmt: skip
    """A fractionation direction's effect on its feed's assays, whitened; zero elsewhere."""
    from sim.influent.generator import _true_assay

    keys = assay_keys(clean.influent.observed, feed_assays)
    out = np.zeros(len(keys))
    if column["family"] != "fractionation":
        return out
    feed = column["feed"]
    spec = catalogue.feeds[feed]
    before = clean.influent.truth.fractionations.fractionations[feed]
    ts = clean.influent.truth.feeds[feed].ts
    n_aa, physchem = params.stoichiometry.N_aa, params.physchem
    for i, (fid, assay, day) in enumerate(keys):
        if fid != feed:
            continue
        a = _true_assay(assay, spec, before, float(ts[day]), n_aa, physchem)
        b = _true_assay(assay, spec, column["fraction"], float(ts[day]), n_aa, physchem)
        sd = float(noise_sd(assay_noise[assay], np.array(a)))
        out[i] = (b - a) / sd if sd > 0 else 0.0
    return out


# ------------------------------------------------------------------ one scenario, one seed


def one(scenario_id: str, plant_id: str, replicate: int, rtol: float = 1e-3) -> dict[str, Any]:
    """Whitened fault effect and nuisance directions of one pair, for every tier."""
    from sim.adm1 import load_parameters
    from sim.influent import load_feed_fractionation, load_generator_config
    from sim.observation import load_observation_config

    scenario, plant = load(Job(scenario_id, plant_id, replicate, "budget"))
    config = load_observation_config()
    assay_noise = load_generator_config().assays
    clean, faulted = truths(scenario, plant, replicate)
    horizon = float(scenario.duration_days)
    sens = directions(clean, scenario, plant, rtol)
    catalogue, params = load_feed_fractionation(), load_parameters()
    out: dict[str, Any] = {
        "scenario": scenario_id, "plant": plant_id, "replicate": replicate,
        "fault_types": [f.type.value for f in scenario.faults],
        "truth_changed": changes_truth(faulted.plan),
        "columns": [{k: c[k] for k in ("name", "family", "step", "prior_sd")}
                    for c in sens["columns"]],
        "start_log": {s: float(np.log(max(clean.burn_in_state[clean.state_names.index(s)],
                                          1e-300)))
                      for s in oracle.BIOMASS if s in clean.state_names},
        "tiers": {},
    }  # fmt: skip
    arrays: dict[str, np.ndarray] = {}
    for tier, spec_tier in config.tiers.items():
        if (plant_id, tier) not in CELLS:
            continue
        blocks = sensor_block(config, tier, clean.channels, faulted.channels, horizon,
                              faulted.plan.observation)  # fmt: skip
        assays = assay_block(clean.influent.observed, faulted.influent.observed,
                             spec_tier.feed_assays, assay_noise)  # fmt: skip
        delta = np.concatenate([*blocks.values(), assays])
        cols = []
        for column in sens["columns"]:
            moved = sensor_block(config, tier, sens["base"], column["channels"], horizon)
            extra = assay_direction(clean, column, spec_tier.feed_assays, assay_noise,
                                    catalogue, params)  # fmt: skip
            cols.append(np.concatenate([*moved.values(), extra]) / column["step"])
        arrays[f"delta_{tier}"] = delta
        arrays[f"directions_{tier}"] = np.stack(cols, axis=1)
        out["tiers"][tier] = {
            "samples": int(delta.size),
            "by_channel": {**{k: float(np.sum(v**2)) for k, v in blocks.items()},
                           "feed_assays": float(np.sum(assays**2))},
        }  # fmt: skip
    return {"meta": out, "arrays": arrays}


def drive(store: Path, part: str, scenarios: tuple[str, ...], plants: tuple[str, ...],
          replicates: tuple[int, ...]) -> int:  # fmt: skip
    """Compute every missing pair of a partition; restart-safe."""
    i, n = (int(x) for x in part.split("/"))
    root = store / "budget"
    root.mkdir(parents=True, exist_ok=True)
    done = 0
    for scenario in scenarios:
        for plant in plants:
            for rep in replicates:
                name = f"{scenario}-{plant}-r{rep}"
                if zlib.crc32(name.encode()) % n != i or (root / f"{name}.json").is_file():
                    continue
                try:
                    got = one(scenario, plant, rep)
                except (RuntimeError, ValueError) as exc:  # the simulator refused this seed
                    (root / f"{name}.failed").write_text(f"{type(exc).__name__}: {exc}\n")
                    continue
                np.savez_compressed(root / f"{name}.npz", **got["arrays"])
                (root / f"{name}.json").write_text(json.dumps(got["meta"], indent=1) + "\n")
                done += 1
    return done


# ------------------------------------------------------------------ the table


def start_spread(metas: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Per plant, the sd across clean runs of each biomass group's log at day 0."""
    by_plant: dict[str, dict[str, list[float]]] = {}
    seen = set()
    for m in metas:
        key = (m["plant"], m["replicate"], m["scenario"])
        if key in seen:
            continue
        seen.add(key)
        for state, value in m["start_log"].items():
            by_plant.setdefault(m["plant"], {}).setdefault(state, []).append(value)
    return {plant: {s: float(np.std(v, ddof=1)) for s, v in states.items()}
            for plant, states in by_plant.items()}  # fmt: skip


def numbers(meta: dict[str, Any], arrays: Any, tier: str,
            spread: dict[str, float]) -> dict[str, float]:  # fmt: skip
    """The d' values of one pair at one tier."""
    delta, s = arrays[f"delta_{tier}"], arrays[f"directions_{tier}"]
    family = np.array([c["family"] for c in meta["columns"]])
    prior = np.array([spread[c["name"].split(".", 1)[1]] if c["prior_sd"] is None
                      else c["prior_sd"] for c in meta["columns"]])  # fmt: skip
    out = {"all_else_known": float(np.linalg.norm(delta)),
           "nuisance_aware": projected(delta, s),
           "range_weighted": weighted(delta, s, prior)}  # fmt: skip
    for name in FAMILIES:
        out[f"off_{name}"] = projected(delta, s[:, family == name])
    return out


def table(store: Path) -> list[dict[str, Any]]:
    """One row per scenario and cell: median and range over the seeds, and the class."""
    root = store / "budget"
    metas = [json.loads(p.read_text()) for p in sorted(root.glob("*.json"))]
    spread = start_spread(metas)
    rows: dict[tuple[str, str, str], list[dict[str, float]]] = {}
    info: dict[str, dict[str, Any]] = {}
    for m in metas:
        arrays = np.load(root / f"{m['scenario']}-{m['plant']}-r{m['replicate']}.npz")
        info[m["scenario"]] = m
        for tier in m["tiers"]:
            rows.setdefault((m["scenario"], m["plant"], tier), []).append(
                numbers(m, arrays, tier, spread[m["plant"]]))  # fmt: skip
    out = []
    for scenario in FAULTED:
        for plant, tier in CELLS:
            got = rows.get((scenario, plant, tier))
            if not got:
                continue
            row: dict[str, Any] = {"scenario": scenario, "cell": f"{plant}/{tier}",
                                   "seeds": len(got)}  # fmt: skip
            for key in got[0]:
                v = np.array([g[key] for g in got])
                row[key] = {"median": float(np.median(v)), "min": float(v.min()),
                            "max": float(v.max())}  # fmt: skip
            row["class"] = classify(row["nuisance_aware"]["median"])
            row["class_range_weighted"] = classify(row["range_weighted"]["median"])
            row["class_all_else_known"] = classify(row["all_else_known"]["median"])
            types = info[scenario]["fault_types"]
            row["not_measured"] = "; ".join(
                f"{t}: {NO_MEAN_SHIFT[t]}" for t in types if t in NO_MEAN_SHIFT)  # fmt: skip
            out.append(row)
    return out


def _cell(v: dict[str, float]) -> str:
    return f"{v['median']:.1f} ({v['min']:.1f} to {v['max']:.1f})"


def markdown(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Information budget: how much of each fault is in the observations",
        "",
        "**EVALUATOR-SIDE.** Built with the truth simulator and the knowledge of which run "
        "is faulted, like the oracle rows; no workflow could compute it. Replicates "
        f"{REPLICATES[0]} to {REPLICATES[-1]}; median (range) over the seeds.",
        "",
        "- *all else known*: d' of the noise-free difference between the faulted run and "
        "its fault-free twin, against the declared measurement noise. An upper bound.",
        "- *nuisance-aware*: after projecting off feed fractionation, the calibratable "
        "kinetics and the initial state. **The class is on this number**: nameable at 4 or "
        "more, borderline from 2 to 4, erased below 2.",
        "- *range-weighted*: each nuisance free only as far as its declared range (for the "
        "initial state: as far as healthy digesters of the plant differ at day 0).",
        "- *off one family*: the projection with that family alone, to show which one "
        "takes the fault away.",
        "",
        "**What the budget leaves out**, in the order I think matters most: (1) each feed's "
        "solids between assays, which move gas day by day and are the nearest look-alike of "
        "an unrecorded delivery or a moisture drift; (2) the hidden active volume, a "
        "run-long level in every channel; (3) mis-keyed log entries (2 % of days, about "
        "30 %), each a one-day gas residual of its own; (4) the instruments' own drift (the "
        "pH probe's random walk above all); (5) the Level-1 nuisances of clean runs (more "
        "noise, more gaps); (6) everything non-linear: the directions are first-order. Each "
        "of these lowers the true figure; none raises it.",
        "",
        "| scenario | cell | seeds | all else known | nuisance-aware | class | "
        "range-weighted | class if range-weighted | off fractionation | off kinetics | "
        "off initial state | d' does not measure |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['scenario']} | {r['cell']} | {r['seeds']} | {_cell(r['all_else_known'])} | "
            f"{_cell(r['nuisance_aware'])} | **{r['class']}** | {_cell(r['range_weighted'])} | "
            f"{r['class_range_weighted']} | {_cell(r['off_fractionation'])} | "
            f"{_cell(r['off_kinetics'])} | {_cell(r['off_initial_state'])} | "
            f"{r['not_measured'] or '-'} |")  # fmt: skip
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ where the d' sits

AIMED = ("S3-02", "S2-03", "S8-01")
"""The scenarios whose nuisance-aware d' is located by channel and day (the coordinator's
request of 2026-12-04): the unrecorded delivery and the gas-meter step."""


def located(meta: dict[str, Any], arrays: Any, tier: str, config: Any,
            horizon: float) -> dict[str, Any]:  # fmt: skip
    """Where one pair's nuisance-aware d' squared sits, by channel and by day.

    Returns each channel's share and the shortest run of days that holds half of it. The
    projected residual is split back into the tier's sensors (in the order they were
    stacked, each at its own sample times) and the feed-assay block, which carries no day
    here and is counted as a channel only.
    """
    from sim.observation import sample_times

    delta, s = arrays[f"delta_{tier}"], arrays[f"directions_{tier}"]
    coef, *_ = np.linalg.lstsq(s, delta, rcond=1e-10)
    power = (delta - s @ coef) ** 2
    total = float(power.sum())
    by_channel: dict[str, float] = {}
    days = np.zeros(round(horizon) + 1)
    at = 0
    for name in config.tiers[tier].sensors:
        t = sample_times(config.sensors[name].sampling_interval_d, horizon)
        part = power[at : at + t.size]
        by_channel[name] = float(part.sum())
        np.add.at(days, np.clip(np.floor(t).astype(int), 0, days.size - 1), part)
        at += t.size
    by_channel["feed_assays"] = float(power[at:].sum())
    best = (0, days.size - 1)
    cum = np.concatenate([[0.0], np.cumsum(days)])
    half = 0.5 * float(days.sum())
    for lo in range(days.size):
        hi = int(np.searchsorted(cum, cum[lo] + half, side="left")) - 1
        if hi < days.size and cum[hi + 1] - cum[lo] >= half and hi - lo < best[1] - best[0]:
            best = (lo, hi)
    share = {k: (v / total if total > 0 else 0.0) for k, v in by_channel.items()}
    return {"share": share, "first_day": best[0], "last_day": best[1],
            "onset": meta.get("onset")}  # fmt: skip


def where(store: Path) -> list[dict[str, Any]]:
    """Where the nuisance-aware d' sits, per aimed scenario and cell.

    The two channels holding most of its square and the day range holding half of it,
    as medians over the seeds.
    """
    from sim.observation import load_observation_config

    config = load_observation_config()
    root = store / "budget"
    got: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    onset: dict[str, Any] = {}
    for path in sorted(root.glob("*.json")):
        m = json.loads(path.read_text())
        if m["scenario"] not in AIMED:
            continue
        scenario, _plant = load(Job(m["scenario"], m["plant"], m["replicate"], "budget"))
        onset[m["scenario"]] = [float(f.onset_day) for f in scenario.faults]
        arrays = np.load(root / f"{m['scenario']}-{m['plant']}-r{m['replicate']}.npz")
        for tier in m["tiers"]:
            got.setdefault((m["scenario"], m["plant"], tier), []).append(
                located(m, arrays, tier, config, float(scenario.duration_days)))  # fmt: skip
    out = []
    for scenario in AIMED:
        for plant, tier in CELLS:
            rows = got.get((scenario, plant, tier))
            if not rows:
                continue
            names = rows[0]["share"]
            share = {k: float(np.median([r["share"][k] for r in rows])) for k in names}
            top = sorted(share.items(), key=lambda kv: -kv[1])[:2]
            out.append({
                "scenario": scenario, "cell": f"{plant}/{tier}", "seeds": len(rows),
                "onset_days": onset[scenario], "top_channels": top,
                "first_day": float(np.median([r["first_day"] for r in rows])),
                "last_day": float(np.median([r["last_day"] for r in rows])),
                "days": float(np.median([r["last_day"] - r["first_day"] + 1 for r in rows])),
            })  # fmt: skip
    return out


def where_markdown(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Where the nuisance-aware d' sits: the unrecorded delivery and the gas-meter step",
        "",
        "**EVALUATOR-SIDE.** For the scenarios the detectors miss although the budget calls "
        "them nameable: of the squared d' left after the declared nuisance is projected off, "
        "the two channels that hold the most, and the shortest run of days that holds half "
        "(medians over ten seeds; day 0 is the first day of the run). No new simulation: "
        "computed from the stored differences and directions.",
        "",
        "Read with care: the projection fits the nuisance to the whole run. For the "
        "gas-meter step it takes up the level after the step, so what is left shows as a "
        "deficit in the weeks *before* day 60: the information is the contrast across the "
        "onset, not a feature of those days. For the unrecorded delivery it is one day of "
        "gas, the day after the delivery.",
        "",
        "| scenario | cell | fault onset, day | channel with the most | second | half of it "
        "lies in days | that is |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        (a, sa), (b, sb) = r["top_channels"]
        onset = ", ".join(f"{d:.0f}" for d in r["onset_days"])
        lines.append(
            f"| {r['scenario']} | {r['cell']} | {onset} | `{a}` {100 * sa:.0f} % | "
            f"`{b}` {100 * sb:.0f} % | {r['first_day']:.0f} to {r['last_day']:.0f} | "
            f"{r['days']:.0f} days |")  # fmt: skip
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ against the detectors

REPORTS = REPO / "reports" / "p3_bakeoff"
CAUGHT, MISSED = 0.25, 0.05
"""A scenario is "caught" when a detector names it rightly in a quarter of its runs or
more, "missed" under one in twenty, "partly" between."""


def named(folders: tuple[str, ...]) -> dict[tuple[str, str], list[int]]:
    """``(scenario, cell) -> [named rightly, runs]`` over the per-run files of final tests."""
    import csv

    out: dict[tuple[str, str], list[int]] = {}
    for folder in folders:
        with (REPORTS / folder / "runs.csv").open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                c = out.setdefault((r["scenario"], r["cell"]), [0, 0])
                c[0] += int(r["answer"] in r["truth"].split("+"))
                c[1] += 1
    return out


def verdict(cls: str, share: float) -> str:
    """Whether a budget class and a detector's share of right namings agree."""
    caught = "caught" if share >= CAUGHT else "missed" if share < MISSED else "partly"
    if cls == "borderline" or caught == "partly":
        return f"{caught}; consistent"
    if (cls == "nameable") == (caught == "caught"):
        return f"{caught}; agrees"
    if cls == "nameable":
        return "missed; DISAGREES: the budget says the information is there"
    return "caught; DISAGREES: the detectors name what the budget calls erased"


def against_detectors(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each budget row beside the final tests' right namings and the coverage ceiling."""
    free = named(("final_methods123", "final2_methods123"))
    fair = named(("final2_fair67",))
    ceiling = json.loads((REPORTS / "ceiling" / "table.json").read_text())["cells"]
    out = []
    for r in rows:
        key = (r["scenario"], r["cell"])
        best = max((v[0] / v[1] for v in (free.get(key), fair.get(key)) if v), default=0.0)
        columns = ceiling.get(r["cell"], {}).get("columns", {})
        seen = {name: col[r["scenario"]] for name, col in columns.items()
                if r["scenario"] in col}  # fmt: skip
        out.append({
            "scenario": r["scenario"], "cell": r["cell"],
            "all_else_known": r["all_else_known"]["median"],
            "nuisance_aware": r["nuisance_aware"]["median"], "class": r["class"],
            "range_weighted": r["range_weighted"]["median"],
            "class_range_weighted": r["class_range_weighted"],
            "model_free_named": free.get(key), "fair_named": fair.get(key),
            "ceiling_visible": seen, "best_share": best,
            "verdict": verdict(r["class"], best),
            "verdict_range_weighted": verdict(r["class_range_weighted"], best),
            "not_measured": r["not_measured"],
        })  # fmt: skip
    return out


def comparison_markdown(rows: list[dict[str, Any]]) -> str:
    def frac(v: list[int] | None) -> str:
        return "-" if not v else f"{v[0]} / {v[1]}"

    lines = [
        "# Does the information budget agree with what the detectors caught?",
        "",
        "**EVALUATOR-SIDE.** The budget's class (nuisance-aware d' of 4 or more nameable, 2 to "
        "4 borderline, under 2 erased) beside the right namings of the final tests "
        "(model-free: replicates 300 to 379; with fair twins: 340 to 379, tier-B cells) and "
        "the coverage ceiling on the development seeds (runs with an own-label statistic "
        "beyond every clean run, model-free). A scenario is *caught* when a detector names "
        "it rightly in a quarter of its runs or more, *missed* under one in twenty.",
        "",
        "| scenario | cell | all else known | nuisance-aware | class | range-weighted | "
        "class | named right, model-free | named right, fair twins | ceiling: visible | "
        "against the class | against the range-weighted class | d' does not measure |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        vis = r["ceiling_visible"].get("model-free")
        lines.append(
            f"| {r['scenario']} | {r['cell']} | {r['all_else_known']:.1f} | "
            f"{r['nuisance_aware']:.1f} | **{r['class']}** | {r['range_weighted']:.1f} | "
            f"{r['class_range_weighted']} | {frac(r['model_free_named'])} | "
            f"{frac(r['fair_named'])} | {'-' if not vis else f'{vis[0]} / {vis[1]}'} | "
            f"{r['verdict']} | {r['verdict_range_weighted']} | "
            f"{r['not_measured'] or '-'} |")  # fmt: skip
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """``run [--part i/n] [--scenarios ..] [--plants ..] [--replicates a-b]`` or ``table``."""
    ap = argparse.ArgumentParser(prog="p3_bakeoff.budget")
    ap.add_argument("command", choices=("run", "table"))
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--scenarios", default=",".join(FAULTED))
    ap.add_argument("--plants", default="B,C")
    ap.add_argument("--replicates", default=f"{REPLICATES[0]}-{REPLICATES[-1]}")
    a = ap.parse_args(argv)
    if a.command == "run":
        lo, hi = (int(x) for x in a.replicates.split("-"))
        if lo < 400 or hi > 439:
            raise SystemExit("the transfer study's development replicates are 400 to 439")
        print(drive(a.store, a.part, tuple(a.scenarios.split(",")), tuple(a.plants.split(",")),
                    tuple(range(lo, hi + 1))))  # fmt: skip
        return 0
    rows = table(a.store)
    out = REPO / "reports" / "p3_bakeoff" / "information_budget"
    out.mkdir(parents=True, exist_ok=True)
    (out / "table.json").write_text(json.dumps(rows, indent=1) + "\n")
    (out / "table.md").write_text(markdown(rows))
    compared = against_detectors(rows)
    (out / "against_detectors.json").write_text(json.dumps(compared, indent=1) + "\n")
    (out / "against_detectors.md").write_text(comparison_markdown(compared))
    aimed = where(a.store)
    (out / "where_it_sits.json").write_text(json.dumps(aimed, indent=1) + "\n")
    (out / "where_it_sits.md").write_text(where_markdown(aimed))
    print(markdown(rows))
    print(comparison_markdown(compared))
    print(where_markdown(aimed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
