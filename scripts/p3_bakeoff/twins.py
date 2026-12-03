"""Method 6: personal clean twins.

Runs differ from each other more than the faults shift them, mostly because each run has
its own deliveries. A twin is a **fault-free digester fed this run's own feed log**: the
logged masses and the run's own solids assays, a fresh draw of everything a workflow is
not told (each feed's true fractionation about its catalogue entry, the solids of the
deliveries nobody assayed, the active-volume error), integrated by the fast stand-in from
a burn-in on the log's mean recipe, and observed through the declared instrument model
with fresh noise, drift and gaps. Many twins make a **personal null**: what this run's
record would look like if nothing were wrong, given what was actually fed.

Everything a twin is built from is declared and the same for every run: the plant
contract, the feed catalogue and its declared spread, the generator's declared delivery
statistics, the model's parameters and extensions, the staging constants of
``configs/runs/harness.yaml`` and the sensor specifications. Nothing of the run is read
but its visible record. Two things the truth generator does are left out on purpose and
said so in the report: a twin has no unrecorded delivery and no mis-logged mass (it takes
the log at its word).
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


def influent(run: VisibleRun, ctx: Context, fractions: dict[str, Any],
             rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    """The twin's fed influent: the logged masses at drawn solids, through the blend tank."""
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
        ts = solids(run, feed, ctx, rng, n)
        q = mass / spec.density
        for d in np.flatnonzero(q > 0):
            c = feed_concentrations(spec, fractions[feed], float(ts[d]))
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


def simulate(run: VisibleRun, seed: int, rtol: float = 1e-2) -> dict[str, Any]:
    """One twin's truth channels (daily), from a seed.

    Returns ``channels`` (the simulator's own channel series on the stand-in's
    trajectory) and what was drawn.
    """
    from sim.adm1 import compile_extended, extended_state, load_initial_state
    from sim.adm1.extensions import ExtendedResult, derived_extended
    from sim.adm1.schema import N_STATES, SolverStats
    from sim.influent import sample_true_fractionations, truth_parameters
    from sim.influent.mapping import extension_influent, mix_feeds
    from sim.observation import channel_series, influent_inert_cod_equivalent
    from sim.plants import sample_hidden_geometry, true_geometry

    ctx = context(run.plant)
    rng = np.random.default_rng([int(seed), 7])
    fractions = sample_true_fractionations(ctx.catalogue, ctx.feed_ids, int(seed)).fractionations
    hidden = sample_hidden_geometry(ctx.plant, int(seed))
    geometry = true_geometry(ctx.plant, hidden)
    fed = influent(run, ctx, fractions, rng)
    recipe = fed["recipe"]
    params = truth_parameters(ctx.params, ctx.catalogue, recipe, fractions)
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
    series = fed["influent"]
    n = series.q.size
    edges = np.arange(0.0, n + 1.0)
    out = fast.simulate(burn["y"][:, -1], edges, series.concentrations, series.q, u_ext,
                        rtol=rtol, atol=rtol * 1e-3)  # fmt: skip
    if not (burn["success"] and out["success"]):
        raise RuntimeError("the stand-in failed to integrate a twin")
    stats = SolverStats(nfev=out["n_rhs"], njev=0, nlu=0, n_steps=out["n_steps"], n_segments=n,
                        min_step=0.0, max_step=1.0, wall_s=0.0)  # fmt: skip
    result = ExtendedResult(t=edges, y=out["y"], state_names=model.state_names,
                            derived=derived_extended(out["y"], model), success=True, message="",
                            stats=stats)  # fmt: skip
    inert = influent_inert_cod_equivalent(ctx.catalogue, recipe, fractions)
    # the ash tracer is not carried: digestate TS is the one channel a twin does not have
    channels = channel_series(result, T_op=geometry.T_op, inert_cod_equivalent=inert,
                              ash=np.zeros(edges.size), physchem=params.physchem)  # fmt: skip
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
