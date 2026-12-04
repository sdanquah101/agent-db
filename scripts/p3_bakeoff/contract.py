"""Diagnoser side: the declared contract a workflow is given beside a run's record.

Three declared things, the same for every run and carrying nothing of a run's truth:

* the **declared instrument noise** of every sensor, exactly the fields
  ``tools.workflow_config.sandbox_config`` hands the jail (``cv``, ``sd_abs``, the drift
  bound and the drift sd). The tier's recalibration interval is **not** among them and is
  not read here;
* the **declared geometry** of the plant (liquid volume, set point);
* the fitted model's **declared acid-base chemistry** (the ADM1 default physico-chemical
  constants), which is what a charge balance is computed with.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any


@lru_cache(maxsize=1)
def sensor_noise() -> dict[str, dict[str, float | None]]:
    """Declared noise per sensor: ``cv``, ``sd_abs``, ``drift_bound``, ``drift_sd_per_sqrt_d``."""
    from sim.observation import load_observation_config

    out: dict[str, dict[str, float | None]] = {}
    for name, spec in load_observation_config().sensors.items():
        out[name] = {
            "cv": float(spec.noise.cv),
            "sd_abs": float(spec.noise.sd_abs),
            "drift_bound": None if spec.drift is None else float(spec.drift.bound),
            "drift_sd_per_sqrt_d": None if spec.drift is None else float(spec.drift.sd_per_sqrt_d),
        }
    return out


@lru_cache(maxsize=4)
def geometry(plant: str) -> dict[str, float]:
    """Declared liquid volume (m3) and set point (K) of a plant."""
    from sim.plants import declared_geometry, load_plant_config

    g = declared_geometry(load_plant_config(plant))
    return {"V_liq_m3": float(g.V_liq), "T_op_K": float(g.T_op)}


@lru_cache(maxsize=1)
def _physchem() -> Any:
    from sim.adm1.defaults import load_parameters

    return load_parameters().physchem


@lru_cache(maxsize=64)
def acid_base(T_K: float) -> dict[str, float]:
    """Declared equilibrium constants at ``T_K`` (rounded to 0.1 K by the caller)."""
    from sim.adm1.physchem import temperature_corrected

    pc = _physchem()
    tc = temperature_corrected(pc, float(T_K))
    return {
        "K_a_co2": float(tc.K_a_co2), "K_a_ac": float(tc.K_a_ac), "K_a_pro": float(tc.K_a_pro),
        "K_a_bu": float(tc.K_a_bu), "K_a_va": float(tc.K_a_va), "K_H_co2": float(tc.K_H_co2),
        "p_h2o": float(tc.p_h2o), "P_atm": float(pc.P_atm),
    }  # fmt: skip
