"""FAIR twins: clean digesters built from what a workflow is actually given.

The fair counterpart of :mod:`scripts.p3_bakeoff.oracle` (the coordinator's ruling,
2026-12-03). A twin here is the **fitted model as the registry serves it**
(``tools.fitted.FittedADM1``: BSM2 parameters, the extensions declared as fitted for the
run, the declared geometry, the operator's feed log through the declared catalogue and the
declared blend tank, the registry's own staging constants of ``configs/tools/model.yaml``),
integrated by the fast stand-in configured to exactly that model. With nothing drawn, it
reproduces the registry's ``simulate`` (``tests/test_p3_served.py``).

**What a fair twin draws, and from where.**

==========================  =========================================================
quantity                    source
==========================  =========================================================
active-volume error         DECLARED: the plant contract's ``hidden_active_volume``
                            range and sign rule
each feed's fractionation   DECLARED: a Dirichlet about the catalogue entry with the
                            catalogue's own ``fractionation_concentration``
sensor noise and drift      DECLARED: the sensor specification's ``cv``, ``sd_abs`` and
                            drift sd and bound (what the runner hands every workflow)
solids on assayed days      the run's own record: its solids assays, as reported
solids on unassayed days    ESTIMATED from the run's own assays of that feed: their
                            scatter and their lag-one correlation
which samples are missing   the run's own record: its mask is copied
==========================  =========================================================

**What it does not know, and so does not use:** the truth model or the truth's inert
nitrogen, the generator's solids scatter or delivery statistics, the assay noise, the
recalibration cadence (a twin's drift is never reset), fouling, flatlines, the
missingness mechanism, unrecorded deliveries and mis-logged masses.

This is the one fair module that touches the registry's model class. It reaches the model
compiler and the declared feed mapping only *through* ``tools.fitted``, with the fitted
model's own arguments, because configuring a stand-in to that model needs its compiled
structure; it imports no generator, no hidden sampler and no observation simulator.
"""

from __future__ import annotations

import dataclasses
from functools import lru_cache
from typing import Any

import numpy as np

import tools.fitted as registry
from scripts.p3_bakeoff import fastsim
from scripts.p3_bakeoff.series import n_days
from scripts.p3_bakeoff.visible import Series, VisibleRun

NOT_TWINNED = ("digestate_ts",)
"""Sensors a twin does not carry (the ash tracer behind digestate TS is not simulated)."""
LINEAR_DRIFT_DT = 1.0


@lru_cache(maxsize=4)
def plant_of(plant_id: str) -> Any:
    """The plant's declared contract."""
    from sim.plants import load_plant_config

    return load_plant_config(plant_id)


@lru_cache(maxsize=1)
def sensor_spec() -> Any:
    """The declared sensor specification (channel, noise, drift per sensor)."""
    from sim.observation import load_observation_config

    return load_observation_config().sensors


_LAST: dict[str, Any] = {}
"""The model of the run last asked for: building it reads six configuration files, and a
run asks for it once per twin and per signature."""


def model_of(run: VisibleRun) -> Any:
    """The registry's fitted model of this run, built as the registry builds it."""
    key = (id(run.feed_log), run.plant, run.duration_days, run.served_extensions)
    if _LAST.get("key") != key:
        _LAST["key"], _LAST["model"] = key, _build(run)
    return _LAST["model"]


def _build(run: VisibleRun) -> Any:
    plant = plant_of(run.plant)
    n = n_days(run) - 1
    log = {f: np.nan_to_num(np.asarray(v, dtype=float)[:n]) for f, v in run.feed_log.items()}
    extensions = run.served_extensions
    if extensions is None:
        extensions = tuple(plant.truth_model.extensions)  # the contract's declared set
    return registry.FittedADM1(plant=plant, feed_log=log, extensions=tuple(extensions),
                               horizon_d=float(run.duration_days))  # fmt: skip


def feeds(run: VisibleRun) -> tuple[str, ...]:
    """The plant's feed ids that the log carries, in plant order."""
    return tuple(f.name for f in plant_of(run.plant).feeds if f.name in run.feed_log)


def channel_of(run: VisibleRun, sensor: str) -> str:
    """The channel a sensor reads (declared)."""
    return sensor_spec()[sensor].channel


def assayed_solids(run: VisibleRun, feed: str, catalogue_ts: float, n: int,
                   rng: np.random.Generator | None = None) -> np.ndarray:  # fmt: skip
    """A feed's total solids per day from the run's own assays.

    Without ``rng``: the assays, interpolated. With it: on unassayed days the scatter the
    feed's own assay series shows is given back, shrunk near an assay by the series' own
    lag-one correlation. A feed never assayed stays at the catalogue's solids.
    """
    got = run.assays.get((feed, "ts"))
    if got is None or got[0].size < 3:
        return np.full(n, catalogue_ts)
    t, _report, value, _unit = got
    ok = np.isfinite(value) & (value > 0)
    t, logv = t[ok], np.log(value[ok])
    days = np.arange(n, dtype=float)
    centre = np.interp(days, t, logv)
    if rng is None or logv.size < 6:
        return np.exp(centre)
    dev = logv - np.median(logv)
    sd = 1.4826 * float(np.median(np.abs(dev)))
    r1 = float(np.corrcoef(dev[:-1], dev[1:])[0, 1])
    step = float(np.median(np.diff(t)))
    rho = min(max(r1, 0.0), 0.99) ** (1.0 / max(step, 1.0))  # per day
    gap = np.min(np.abs(days[:, None] - t[None, :]), axis=1)
    left = sd * np.sqrt(np.maximum(1.0 - rho ** (2.0 * gap), 0.0))
    return np.exp(centre + left * rng.normal(size=n))


def nominal(run: VisibleRun) -> dict[str, Any]:
    """The nominal digester: catalogue fractionations, declared volume, assayed solids."""
    fm = model_of(run)
    n = fm.n_days
    return {
        "fractions": {f: fm._specs[f].fractionation for f in fm._feed_ids},
        "volume_error": 0.0,
        "ts": {f: assayed_solids(run, f, fm._specs[f].ts, n) for f in fm._feed_ids},
    }


def _influent(
    fm: Any,
    fractions: dict[str, Any],
    ts: dict[str, np.ndarray] | None,
    extra: tuple[str, int, float] | None,
    window: tuple[str, int, int, Any] | None,
) -> Any:
    """The fitted model's own influent builder, with the fractionation and solids given."""
    n = fm.n_days
    width = registry.N_STATES - 3
    conc, q = np.zeros((n, width)), np.zeros(n)
    q_buf, load_buf = np.zeros(n), np.zeros((n, width))
    buffered = tuple(fm.plant.equalisation.feeds) if fm.plant.equalisation else ()
    for fid in fm._feed_ids:
        spec = fm._specs[fid]
        mass = np.array(fm._log[fid][:n], dtype=float)
        if extra is not None and extra[0] == fid and 0 <= extra[1] < n:
            mass[extra[1]] += extra[2]
        for day in np.flatnonzero(mass > 0.0):
            frac = fractions[fid]
            if window is not None and window[0] == fid and window[1] <= day < window[2]:
                frac = window[3]
            solids = None if ts is None else float(ts[fid][day])
            c_f = registry.feed_concentrations(spec, frac, solids)
            q_f = mass[day] / spec.density
            conc[day] += q_f * c_f
            q[day] += q_f
            if fid in buffered:
                q_buf[day] += q_f
                load_buf[day] += q_f * c_f
    fed = q > 0.0
    conc[fed] /= q[fed, None]
    series = registry.Influent(t=np.arange(n, dtype=float), concentrations=conc, q=q)
    if buffered and np.any(q_buf > 0.0):
        series = registry.apply_equalisation(
            series, q_buf, load_buf, fm.plant.equalisation
        ).influent
    return series


def channels(
    run: VisibleRun, *, fractions: dict[str, Any], volume_error: float = 0.0,
    ts: dict[str, np.ndarray] | None = None, kinetics: tuple[int, dict[str, float]] | None = None,
    biomass: float = 1.0, extra: tuple[str, int, float] | None = None,
    window: tuple[str, int, int, Any] | None = None, rtol: float = 1e-2,
) -> Any:  # fmt: skip
    """The channel series of the fitted model under the given settings, by the stand-in.

    With the catalogue fractionations, no volume error and ``ts=None`` (catalogue solids)
    this is the registry's default ``simulate``. The other arguments are as in
    :func:`scripts.p3_bakeoff.oracle.simulate_given`.
    """
    from sim.adm1.extensions import ExtendedResult, derived_extended
    from sim.adm1.schema import SolverStats

    fm = model_of(run)
    geometry = fm.geometry.model_copy(update={"V_liq": fm.geometry.V_liq * (1.0 + volume_error)})
    params = fm._base

    def compiled(p: Any) -> Any:
        return registry.compile_extended(p, geometry, fm._matrix, fm._solver, fm._ext_config,
                                         fm.extensions)  # fmt: skip

    model = compiled(params)
    fast = fastsim.pack(model)
    ext_states = model.state_names[registry.N_STATES :]
    u_ext = np.zeros(model.n_ext)
    for name, value in fm._u_ext_all.items():
        if name in ext_states:
            u_ext[model.index(name) - registry.N_STATES] = float(value)
    init_ext = {k: v for k, v in fm.config.initial_extension_states.items() if k in ext_states}
    y0 = registry.extended_state(model, registry.load_initial_state(), init_ext)
    burn_c, burn_q = np.zeros(registry.N_STATES - 3), 0.0
    for fid in fm._feed_ids:
        spec = fm._specs[fid]
        q_f = fm._recipe[fid] / spec.density
        burn_c += q_f * registry.feed_concentrations(spec, fractions[fid])
        burn_q += q_f
    burn = fast.simulate(y0, np.array([0.0, float(fm.config.burn_in_days)]),
                         (burn_c / burn_q)[None, :], np.array([burn_q]), u_ext, rtol=rtol,
                         atol=rtol * 1e-3)  # fmt: skip
    start = burn["y"][:, -1].copy()
    if biomass != 1.0:
        hit = [i for i, name in enumerate(model.state_names) if name in registry.BIOMASS_STATES]
        start[hit] *= biomass
    series = _influent(fm, fractions, ts, extra, window)
    n = fm.n_days
    edges = np.arange(0.0, n + 1.0)
    cut = n if kinetics is None else int(np.clip(kinetics[0], 0, n))
    parts, ok, steps, calls, state = [start[:, None]], burn["success"], 0, 0, start
    for lo, hi, changed in ((0, cut, False), (cut, n, True)):
        if hi <= lo:
            continue
        engine = fast
        if changed:
            kin = params.kinetics.model_copy(
                update={k: getattr(params.kinetics, k) * f for k, f in kinetics[1].items()}
            )
            engine = fastsim.pack(compiled(params.model_copy(update={"kinetics": kin})))
        out = engine.simulate(state, edges[lo : hi + 1], series.concentrations[lo:hi],
                              series.q[lo:hi], u_ext, rtol=rtol, atol=rtol * 1e-3)  # fmt: skip
        parts.append(out["y"][:, 1:])
        state = out["y"][:, -1]
        ok, steps, calls = ok and out["success"], steps + out["n_steps"], calls + out["n_rhs"]
    if not ok:
        raise RuntimeError("the stand-in failed to integrate the fitted model")
    y = np.concatenate(parts, axis=1)
    stats = SolverStats(nfev=calls, njev=0, nlu=0, n_steps=steps, n_segments=n, min_step=0.0,
                        max_step=1.0, wall_s=0.0)  # fmt: skip
    result = ExtendedResult(t=edges, y=y, state_names=model.state_names,
                            derived=derived_extended(y, model), success=True, message="",
                            stats=stats)  # fmt: skip
    return registry.channel_series(result, T_op=geometry.T_op, inert_cod_equivalent=fm._inert,
                                   ash=np.zeros(edges.size), physchem=params.physchem)  # fmt: skip


def draw(run: VisibleRun, seed: int) -> dict[str, Any]:
    """One twin's hidden quantities, from declared ranges and the run's own assays."""
    fm = model_of(run)
    rng = np.random.default_rng([int(seed), 11])
    fractions = {}
    for fid in fm._feed_ids:
        spec = fm._specs[fid]
        mean = spec.fractionation.model_dump()
        names = [k for k, v in mean.items() if v > 0.0]
        alpha = spec.fractionation_concentration * np.array([mean[k] for k in names])
        sample = dict.fromkeys(mean, 0.0)
        sample.update(dict(zip(names, (float(v) for v in rng.dirichlet(alpha)), strict=True)))
        fractions[fid] = type(spec.fractionation)(**sample)
    hav = fm.plant.hidden_active_volume
    size = float(rng.uniform(hav.error_min, hav.error_max))
    sign = {"negative": -1.0, "positive": 1.0}.get(str(hav.sign), 0.0)
    if sign == 0.0:
        sign = -1.0 if rng.uniform() < 0.5 else 1.0
    ts = {f: assayed_solids(run, f, fm._specs[f].ts, fm.n_days, rng) for f in fm._feed_ids}
    return {"fractions": fractions, "volume_error": sign * size, "ts": ts}


def observe(run: VisibleRun, series: Any, seed: int) -> dict[str, Series]:
    """A twin's sensors: the declared noise and drift on the run's own sampling and gaps."""
    spec = sensor_spec()
    out: dict[str, Series] = {}
    for k, (name, s) in enumerate(sorted(run.sensors.items())):
        if name in NOT_TWINNED:
            continue
        rng = np.random.default_rng([int(seed), 13, k])
        truth = np.asarray(series[spec[name].channel], dtype=float)
        day = np.clip(np.round(s.t).astype(int), 0, truth.size - 1)
        value = truth[day]
        drift = spec[name].drift
        if drift is not None and drift.sd_per_sqrt_d > 0.0:
            # the declared bounded random walk; never reset, the cadence is not declared
            dt = np.diff(s.t, prepend=s.t[0] - LINEAR_DRIFT_DT)
            walk, offset = np.empty(value.size), 0.0
            for i in range(value.size):
                jump = drift.sd_per_sqrt_d * np.sqrt(max(dt[i], 0.0)) * rng.normal()
                offset = float(np.clip(offset + jump, -drift.bound, drift.bound))
                walk[i] = offset
            value = value + walk
        noise = spec[name].noise
        value = value * (1.0 + noise.cv * rng.normal(size=value.size)) + noise.sd_abs * rng.normal(
            size=value.size
        )
        gone = ~np.isfinite(s.value)
        value = np.where(gone, np.nan, value)
        none = np.zeros(value.size, dtype=bool)
        out[name] = Series(name=name, channel=s.channel, unit=s.unit, t=s.t, report_t=s.report_t,
                           value=value, raw=value, missing=gone, flatlined=none, fouled=none,
                           saturated=none)  # fmt: skip
    return out


def twin(run: VisibleRun, seed: int, rtol: float = 1e-2) -> VisibleRun:
    """One fair clean twin of ``run``."""
    series = channels(run, rtol=rtol, **draw(run, seed))
    return dataclasses.replace(run, sensors=observe(run, series, seed))


def scores(run: VisibleRun) -> dict[str, Any]:
    """Fair methods 6f and 7f on one set of fair twins."""
    import sys

    from scripts.p3_bakeoff import signatures, twin_stats

    backend = sys.modules[__name__]
    res = twin_stats.residuals(run, twin_stats.clone(run, backend=backend))
    return {**twin_stats.scores(run, res=res), **signatures.scores(run, backend, res=res)}
