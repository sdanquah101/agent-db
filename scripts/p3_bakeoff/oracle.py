"""ORACLE twins: clean digesters built with the truth model and the generator's distributions.

**This is an upper bound, not a workflow** (the coordinator's ruling, 2026-12-03). A twin
here is a fault-free digester fed the run's own feed log, but it is built with machinery no
workflow is given: the plant's *truth* extensions compiled as the truth model, the truth
parameters' inert nitrogen (``sim.influent.truth_parameters``), each feed's fractionation
drawn by the generator's own sampler, the active-volume error drawn by the harness's own
sampler, the generator's declared solids scatter for deliveries nobody assayed, the staging
constants of ``configs/runs/harness.yaml``, and the simulator's own observation model with
its drift, gaps and recalibration. Every other workflow (P0, P1, P2) gets the *fitted*
model through the registry and none of these distributions.

So every number produced with this module is labelled "oracle" wherever it appears. The
fair counterpart is :mod:`scripts.p3_bakeoff.served`. Nothing of a run is read here but its
visible record; what makes it an oracle is what it knows about how the benchmark is made.
A twin has no unrecorded delivery and no mis-logged mass (it takes the log at its word).

This is the one module of the package that imports the truth machinery of ``sim/``.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from scripts.p3_bakeoff import fastsim
from scripts.p3_bakeoff.series import n_days
from scripts.p3_bakeoff.visible import Series, VisibleRun

REPO = Path(__file__).resolve().parents[2]
REFERENCE_WINDOW_D = 200
"""Days the mean recipe is taken over (the generator's own reference window)."""
NOT_TWINNED = ("digestate_ts",)
"""Sensors a twin does not carry (the ash tracer behind digestate TS is not simulated)."""
ASSAY_CV = 0.03
"""Declared repeatability of the solids assays (``configs/influent/generator.yaml``)."""


@dataclass(frozen=True)
class Context:
    """The declared pieces a twin of one plant is built from."""

    plant: Any
    catalogue: Any
    generator: Any
    params: Any
    matrix: Any
    solver: Any
    extensions: Any
    observation: Any
    staging: dict[str, Any]
    feed_ids: tuple[str, ...]


@lru_cache(maxsize=4)
def context(plant_id: str) -> Context:
    """Load the declared configuration of a plant, once."""
    from sim.adm1 import load_extensions, load_matrix, load_parameters, load_solver_config
    from sim.influent import load_feed_fractionation, load_generator_config
    from sim.observation import load_observation_config
    from sim.plants import load_plant_config

    plant = load_plant_config(plant_id)
    staging = yaml.safe_load((REPO / "configs" / "runs" / "harness.yaml").read_text("utf-8"))
    return Context(
        plant=plant, catalogue=load_feed_fractionation(),
        generator=load_generator_config().plants[plant_id], params=load_parameters(),
        matrix=load_matrix(), solver=load_solver_config(), extensions=load_extensions(),
        observation=load_observation_config(), staging=staging,
        feed_ids=tuple(f.name for f in plant.feeds),
    )  # fmt: skip


def solids(run: VisibleRun, feed: str, ctx: Context, rng: np.random.Generator,
           n: int) -> np.ndarray:  # fmt: skip
    """One draw of a feed's total solids on every day, given its assays.

    On an assayed day the truth is the assay less its repeatability. Between assays the
    log-solids are interpolated and given back the scatter the generator's AR(1) leaves
    unexplained at that distance from the nearest assay.
    """
    spec = ctx.catalogue.feeds[feed]
    model = ctx.generator.feeds[feed].moisture
    days = np.arange(n, dtype=float)
    got = run.assays.get((feed, "ts"))
    if got is None or got[0].size == 0:
        return np.full(n, spec.ts) * np.exp(model.ts_log_sigma * rng.normal(size=n))
    t, _report, value, _unit = got
    ok = np.isfinite(value) & (value > 0)
    t, value = t[ok], value[ok]
    log_ts = np.interp(days, t, np.log(value))
    gap = np.min(np.abs(days[:, None] - t[None, :]), axis=1)
    rho = max(float(model.lag1), 0.0)
    left = model.ts_log_sigma * np.sqrt(np.maximum(1.0 - rho ** (2.0 * gap), 0.0))
    sd = np.where(gap < 0.5, ASSAY_CV, left)
    return np.exp(log_ts + sd * rng.normal(size=n))


def nominal_solids(run: VisibleRun, ctx: Context, n: int) -> dict[str, np.ndarray]:
    """Each feed's total solids per day as its assays alone say (no draw)."""
    out = {}
    for feed in ctx.feed_ids:
        got = run.assays.get((feed, "ts"))
        if got is None or got[0].size == 0:
            out[feed] = np.full(n, ctx.catalogue.feeds[feed].ts)
            continue
        t, _report, value, _unit = got
        ok = np.isfinite(value) & (value > 0)
        out[feed] = np.exp(np.interp(np.arange(n, dtype=float), t[ok], np.log(value[ok])))
    return out


def influent(run: VisibleRun, ctx: Context, fractions: dict[str, Any],
             ts: dict[str, np.ndarray], extra: tuple[str, int, float] | None = None,
             window: tuple[str, int, int, Any] | None = None) -> dict[str, Any]:  # fmt: skip
    """The fed influent: the logged masses at the given solids, through the blend tank.

    ``extra`` adds one delivery the log does not show, ``(feed, day, kg wet)``; ``window``
    gives one feed another fractionation over ``[start, end)`` days. Both are for the
    signatures of :mod:`scripts.p3_bakeoff.signatures`; a twin uses neither.
    """
    from sim.adm1.schema import Influent
    from sim.influent.mapping import feed_concentrations
    from sim.plants.equalisation import apply_equalisation

    n = n_days(run) - 1
    q_total = np.zeros(n)
    load_total = np.zeros((n, 26))
    q_buf = np.zeros(n)
    load_buf = np.zeros((n, 26))
    buffered = set(ctx.plant.equalisation.feeds) if ctx.plant.equalisation is not None else set()
    recipe = {}
    for feed in ctx.feed_ids:
        spec = ctx.catalogue.feeds[feed]
        mass = np.zeros(n)
        logged = run.feed_log.get(feed)
        if logged is not None:
            mass[: min(n, logged.size)] = np.nan_to_num(logged[:n])
        recipe[feed] = float(mass[: min(n, REFERENCE_WINDOW_D)].mean())
        if extra is not None and extra[0] == feed and 0 <= extra[1] < n:
            mass[extra[1]] += extra[2]
        q = mass / spec.density
        for d in np.flatnonzero(q > 0):
            frac = fractions[feed]
            if window is not None and window[0] == feed and window[1] <= d < window[2]:
                frac = window[3]
            c = feed_concentrations(spec, frac, float(ts[feed][d]))
            q_total[d] += q[d]
            load_total[d] += q[d] * c
            if feed in buffered:
                q_buf[d] += q[d]
                load_buf[d] += q[d] * c
    conc = np.zeros_like(load_total)
    fed = q_total > 0
    conc[fed] = load_total[fed] / q_total[fed, None]
    series = Influent(t=np.arange(n, dtype=float), concentrations=conc, q=q_total,
                      interpolation="hold")  # fmt: skip
    if buffered and q_buf.any():
        series = apply_equalisation(series, q_buf, load_buf, ctx.plant.equalisation).influent
    return {"influent": series, "recipe": recipe}


BIOMASS = ("X_su", "X_aa", "X_fa", "X_c4", "X_pro", "X_ac", "X_h2", "X_sao")
"""The states a mis-initialised digester has too little of (``sim.faults``' own list)."""


def simulate_given(
    run: VisibleRun, *, fractions: dict[str, Any], volume_error: float,
    ts: dict[str, np.ndarray], kinetics: tuple[int, dict[str, float]] | None = None,
    biomass: float = 1.0, extra: tuple[str, int, float] | None = None,
    window: tuple[str, int, int, Any] | None = None, rtol: float = 1e-2,
    constant_kinetics: dict[str, float] | None = None,
    start_scale: dict[str, float] | None = None,
) -> Any:  # fmt: skip
    """The truth channels (daily) of one fully specified clean digester on this run's log.

    Args:
        run: The run whose feed log and assays are used.
        fractions: Each feed's COD fractionation.
        volume_error: Relative error of the active volume against the declared one.
        ts: Each feed's total solids per day.
        kinetics: ``(onset day, {parameter: factor})``, a kinetic change from that day.
        biomass: Factor on every biomass state at day 0.
        extra: One unlogged delivery ``(feed, day, kg wet)``.
        window: One feed's fractionation over a window ``(feed, start, end, fractionation)``.
        rtol: The stand-in's relative tolerance.
        constant_kinetics: ``{parameter: factor}`` on the kinetics of the whole digester,
            burn-in included: a plant whose constant is simply different.
        start_scale: ``{state: factor}`` on single states at day 0, after the burn-in.

    Returns:
        The simulator's own channel series on the stand-in's trajectory.
    """
    from sim.adm1 import compile_extended, extended_state, load_initial_state
    from sim.adm1.extensions import ExtendedResult, derived_extended
    from sim.adm1.schema import N_STATES, PlantGeometry, SolverStats
    from sim.influent import truth_parameters
    from sim.influent.mapping import extension_influent, mix_feeds
    from sim.observation import channel_series, influent_inert_cod_equivalent

    ctx = context(run.plant)
    geometry = PlantGeometry(
        V_liq=ctx.plant.geometry.V_liq_declared * (1.0 + volume_error),
        V_gas=ctx.plant.geometry.V_gas, T_op=ctx.plant.temperature.setpoint_K,
    )  # fmt: skip
    fed = influent(run, ctx, fractions, ts, extra, window)
    recipe = fed["recipe"]
    params = truth_parameters(ctx.params, ctx.catalogue, recipe, fractions)
    if constant_kinetics:
        moved = {k: getattr(params.kinetics, k) * f for k, f in constant_kinetics.items()}
        params = params.model_copy(update={"kinetics": params.kinetics.model_copy(update=moved)})
    enabled = tuple(ctx.plant.truth_model.extensions)
    model = compile_extended(params, geometry, ctx.matrix, ctx.solver, ctx.extensions, enabled)
    fast = fastsim.pack(model)
    u_ext = np.zeros(model.n_ext)
    carried = {"S_ca": float(extension_influent(ctx.catalogue, recipe).get("S_ca", 0.0)),
               **ctx.staging.get("influent_extension_states", {})}  # fmt: skip
    for name, value in carried.items():
        if name in model.state_names[N_STATES:]:
            u_ext[model.index(name) - N_STATES] = float(value)
    y0 = extended_state(model, load_initial_state(), ctx.staging["initial_extension_states"])
    burn_conc, burn_q = mix_feeds(ctx.catalogue, recipe, fractions)
    burn_days = float(ctx.staging["burn_in_days"])
    burn = fast.simulate(y0, np.array([0.0, burn_days]), burn_conc[None, :],
                         np.array([burn_q]), u_ext, rtol=rtol, atol=rtol * 1e-3)  # fmt: skip
    start = burn["y"][:, -1].copy()
    if biomass != 1.0:
        start[[i for i, name in enumerate(model.state_names) if name in BIOMASS]] *= biomass
    for name, factor in (start_scale or {}).items():
        start[model.index(name)] *= factor
    series = fed["influent"]
    n = series.q.size
    edges = np.arange(0.0, n + 1.0)
    cut = n if kinetics is None else int(np.clip(kinetics[0], 0, n))
    parts, ok, steps, calls = [start[:, None]], burn["success"], 0, 0
    state = start
    for lo, hi, changed in ((0, cut, False), (cut, n, True)):
        if hi <= lo:
            continue
        engine = fast
        if changed:
            kin = params.kinetics.model_copy(update={
                k: getattr(params.kinetics, k) * f for k, f in kinetics[1].items()})  # fmt: skip
            engine = fastsim.pack(compile_extended(
                params.model_copy(update={"kinetics": kin}), geometry, ctx.matrix, ctx.solver,
                ctx.extensions, enabled))  # fmt: skip
        out = engine.simulate(state, edges[lo : hi + 1], series.concentrations[lo:hi],
                              series.q[lo:hi], u_ext, rtol=rtol, atol=rtol * 1e-3)  # fmt: skip
        parts.append(out["y"][:, 1:])
        state = out["y"][:, -1]
        ok, steps, calls = ok and out["success"], steps + out["n_steps"], calls + out["n_rhs"]
    if not ok:
        raise RuntimeError("the stand-in failed to integrate a clean digester")
    y = np.concatenate(parts, axis=1)
    stats = SolverStats(nfev=calls, njev=0, nlu=0, n_steps=steps, n_segments=n, min_step=0.0,
                        max_step=1.0, wall_s=0.0)  # fmt: skip
    result = ExtendedResult(t=edges, y=y, state_names=model.state_names,
                            derived=derived_extended(y, model), success=True, message="",
                            stats=stats)  # fmt: skip
    inert = influent_inert_cod_equivalent(ctx.catalogue, recipe, fractions)
    # the ash tracer is not carried: digestate TS is the one channel a twin does not have
    return channel_series(result, T_op=geometry.T_op, inert_cod_equivalent=inert,
                          ash=np.zeros(edges.size), physchem=params.physchem)  # fmt: skip


def simulate(run: VisibleRun, seed: int, rtol: float = 1e-2) -> dict[str, Any]:
    """One twin's truth channels (daily), from a seed: every hidden quantity drawn afresh."""
    from sim.influent import sample_true_fractionations
    from sim.plants import sample_hidden_geometry

    ctx = context(run.plant)
    rng = np.random.default_rng([int(seed), 7])
    fractions = sample_true_fractionations(ctx.catalogue, ctx.feed_ids, int(seed)).fractionations
    hidden = sample_hidden_geometry(ctx.plant, int(seed))
    n = n_days(run) - 1
    ts = {feed: solids(run, feed, ctx, rng, n) for feed in ctx.feed_ids}
    error = float(hidden.error_fraction)
    channels = simulate_given(run, fractions=fractions, volume_error=error, ts=ts, rtol=rtol)
    return {"channels": channels, "volume_error": float(hidden.error_fraction)}


def observe(run: VisibleRun, channels: Any, seed: int) -> dict[str, Series]:
    """A twin's sensors at the run's tier: fresh noise, drift, gaps, no fault."""
    from sim.observation import observe as sim_observe

    ctx = context(run.plant)
    names = [s for s in run.sensors if s not in NOT_TWINNED]
    record = sim_observe(channels, ctx.observation, run.tier, seed=int(seed), sensors=names)
    sensors: dict[str, Series] = {}
    for name, s in record.sensors.items():
        raw = np.asarray(s.value, dtype=float)
        flags = {k: np.asarray(getattr(s, k), dtype=bool)
                 for k in ("missing", "flatlined", "fouled", "saturated")}  # fmt: skip
        raw = np.where(flags["missing"], np.nan, raw)
        bad = flags["missing"] | flags["flatlined"] | flags["fouled"] | flags["saturated"]
        sensors[name] = Series(
            name=name, channel=run.sensors[name].channel, unit=run.sensors[name].unit,
            t=np.asarray(s.sample_t, dtype=float), report_t=np.asarray(s.report_t, dtype=float),
            value=np.where(bad, np.nan, raw), raw=raw, **flags,
        )  # fmt: skip
    return sensors


def twin(run: VisibleRun, seed: int, rtol: float = 1e-2) -> VisibleRun:
    """One clean twin of ``run``: its feed log and assays, a fresh digester and instruments."""
    sim = simulate(run, seed, rtol)
    return dataclasses.replace(run, sensors=observe(run, sim["channels"], seed))


# ------------------------------------------------------------------ the backend interface


def feeds(run: VisibleRun) -> tuple[str, ...]:
    """The plant's feed ids, in plant order."""
    return context(run.plant).feed_ids


def nominal(run: VisibleRun) -> dict[str, Any]:
    """The nominal digester: catalogue fractionations, declared volume, assayed solids."""
    ctx = context(run.plant)
    return {
        "fractions": {f: ctx.catalogue.feeds[f].fractionation for f in ctx.feed_ids},
        "volume_error": 0.0,
        "ts": nominal_solids(run, ctx, n_days(run) - 1),
    }


def channels(run: VisibleRun, rtol: float = 1e-2, **settings: Any) -> Any:
    """The channel series of one fully specified digester (:func:`simulate_given`)."""
    return simulate_given(run, rtol=rtol, **settings)


def channel_of(run: VisibleRun, sensor: str) -> str:
    """The channel a sensor reads."""
    return context(run.plant).observation.sensors[sensor].channel


def scores(run: VisibleRun) -> dict[str, Any]:
    """Oracle methods 6 and 7 on one set of oracle twins."""
    import sys

    from scripts.p3_bakeoff import signatures, twin_stats

    backend = sys.modules[__name__]
    res = twin_stats.residuals(run, twin_stats.clone(run, backend=backend))
    return {**twin_stats.scores(run, res=res), **signatures.scores(run, backend, res=res)}
