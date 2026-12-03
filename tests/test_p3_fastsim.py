"""The fast stand-in against ``sim.adm1`` (``scripts/p3_bakeoff/fastsim.py``).

The stand-in ports the *form* of the extended model's right-hand side and reads every
number off the model ``sim.adm1`` compiled, so the checks are of the port:

1. the right-hand side equals ``sim.adm1.extensions.rhs_extended`` to round-off at perturbed
   states, with all four of Plant B's extensions and with none. Control: against a model
   with one parameter changed the same comparison fails;
2. a trajectory under a swinging influent stays within a stated tolerance of
   ``simulate_extended``'s, in the states and in the derived pH and gas flow. Control: a
   trajectory of the changed model does not.

The measured speed-up is machine-bound and is reported by ``scripts/p3_bakeoff/fastsim_report.py``,
not asserted here beyond "faster".
"""

from __future__ import annotations

import time

import numpy as np
import pytest

pytest.importorskip("numba")

from scripts.p3_bakeoff import fastsim
from sim.adm1 import (
    compile_extended,
    extended_state,
    load_extensions,
    load_initial_state,
    load_matrix,
    load_parameters,
    load_solver_config,
    simulate_extended,
)
from sim.adm1.extensions import derived_extended, rhs_extended
from sim.adm1.schema import N_STATES, Influent
from sim.plants import declared_geometry, load_plant_config

ALL = ("sao", "ionic_strength", "carbonate", "precipitation")


def _model(enabled=ALL, **kinetics: float):
    params = load_parameters()
    if kinetics:
        params = params.model_copy(
            update={"kinetics": params.kinetics.model_copy(update=kinetics)}
        )
    plant = declared_geometry(load_plant_config("B"))
    return compile_extended(params, plant, load_matrix(), load_solver_config(),
                            load_extensions(), enabled)  # fmt: skip


def _start(model):
    ext = {"X_sao": 0.01, "S_ca": 0.003, "X_caco3": 0.0}
    return extended_state(model, load_initial_state(),
                          {k: v for k, v in ext.items() if k in model.state_names})  # fmt: skip


def _influent(model, days, seed=3):
    """A swinging influent around the initial state's own composition (a stress test)."""
    rng = np.random.default_rng(seed)
    y0 = _start(model)
    base = np.array(y0[:26])
    base[12:16] = [20.0, 8.0, 8.0, 6.0]  # particulate feed, kg COD/m3
    base[16:24] = 0.0  # no biomass fed
    conc = base[None, :] * np.exp(0.4 * rng.normal(size=(days, 1)))
    q = 94.0 * np.exp(0.5 * rng.normal(size=days))
    return conc, q


def _u_ext(model):
    u = np.zeros(model.n_ext)
    if "S_ca" in model.state_names:
        u[model.index("S_ca") - N_STATES] = 0.003
    return u


def _rhs_gap(sim_model, fast_model, seed=0):
    rng = np.random.default_rng(seed)
    y0 = _start(sim_model)
    conc, q = _influent(sim_model, 12)
    u_ext = _u_ext(sim_model)
    worst = 0.0
    for k in range(12):
        y = y0 * np.exp(0.3 * rng.normal(size=y0.size))
        a = rhs_extended(0.0, y, conc[k], float(q[k]), sim_model, u_ext)
        b = fast_model.derivative(y, conc[k], float(q[k]), u_ext)
        worst = max(worst, float(np.max(np.abs(a - b) / (np.abs(a) + 1e-9 * np.abs(a).max()))))
    return worst


@pytest.mark.parametrize("enabled", [ALL, (), ("ionic_strength",), ("carbonate", "precipitation")])
def test_the_right_hand_side_is_sims_to_round_off(enabled):
    model = _model(enabled)
    assert _rhs_gap(model, fastsim.pack(model)) < 1e-8
    # the control: a model whose hydrolysis is slower is not the same right-hand side
    assert _rhs_gap(model, fastsim.pack(_model(enabled, k_hyd_ch=6.0))) > 1e-3


def _trajectories(sim_model, fast_model, days=12):
    conc, q = _influent(sim_model, days)
    edges = np.arange(0.0, days + 1.0)
    y0 = _start(sim_model)
    influent = Influent(t=edges[:-1], concentrations=conc, q=q, interpolation="hold")
    t0 = time.perf_counter()
    ref = simulate_extended(y0=y0, influent=influent, model=sim_model, t_span=(0.0, float(days)),
                            t_eval=edges, u_ext={"S_ca": 0.003})  # fmt: skip
    t_sim = time.perf_counter() - t0
    fast_model.simulate(y0, edges[:2], conc[:1], q[:1], _u_ext(sim_model))  # compile
    t0 = time.perf_counter()
    out = fast_model.simulate(y0, edges, conc, q, _u_ext(sim_model), rtol=1e-3, atol=1e-6)
    t_fast = time.perf_counter() - t0
    assert ref.success and out["success"]
    return ref, out, t_sim, t_fast


def _gaps(ref, out, model):
    # relative to each state's own size, with a floor: a state that is numerically zero
    # (a strong ion at 1e-43) has no relative error worth the name
    scale = np.abs(ref.y) + 1e-4 * np.abs(ref.y).max(axis=1, keepdims=True) + 1e-9
    state = float(np.max(np.abs(out["y"] - ref.y) / scale))
    mine = derived_extended(out["y"], model)
    ph = float(np.max(np.abs(mine["pH"] - ref.derived["pH"])))
    gas = float(np.max(np.abs(mine["q_gas_stp_dry"] / ref.derived["q_gas_stp_dry"] - 1.0)))
    return state, ph, gas


def test_a_trajectory_stays_within_tolerance_of_sims_and_is_faster():
    model = _model()
    ref, out, t_sim, t_fast = _trajectories(model, fastsim.pack(model))
    state, ph, gas = _gaps(ref, out, model)
    # far inside the declared instrument noise (pH 0.02, gas 2.1 %)
    assert state < 2e-2 and ph < 2e-3 and gas < 5e-3
    assert t_fast < t_sim
    # the control: the slower-hydrolysis model's trajectory is outside that tolerance
    _, other, _, _ = _trajectories(model, fastsim.pack(_model(k_hyd_ch=6.0)))
    assert _gaps(ref, other, model)[2] > 5e-3
