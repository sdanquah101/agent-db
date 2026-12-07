"""Scoring side: time the stand-in against ``sim/`` on a real clean truth and report the gap.

One clean Plant B truth is generated in memory (nothing is written). Its own model,
initial state and true influent are then integrated twice over the full horizon: by
``sim.adm1.simulate_extended`` and by :mod:`scripts.p3_bakeoff.fastsim`. The report gives
both wall times, the speed-up, and the largest difference in each observable channel
beside that channel's declared instrument noise.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts.p3_bakeoff import fastsim  # noqa: E402

OUT = REPO / "reports" / "p3_bakeoff" / "fastsim.json"
CHANNELS = {"pH": ("ph", "abs"), "q_gas_stp_dry": ("gas_flow", "rel"),
            "ch4_fraction": ("ch4_fraction", "abs"), "alkalinity_total": ("alkalinity", "rel"),
            "vfa_titrimetric": ("vfa_total", "rel"), "tan": ("tan", "rel"),
            "cod_total": ("cod_total", "rel"), "vfa_ac": ("vfa_ac", "rel"),
            "h2_ppm": ("h2_offgas", "rel")}  # fmt: skip


def main(replicate: int = 200, rtols: tuple[float, ...] = (1e-2, 1e-3, 1e-4)) -> dict:
    """Run the comparison and write ``reports/p3_bakeoff/fastsim.json``."""
    from scenarios.schema import load_scenario
    from sim.adm1 import (
        compile_extended,
        load_extensions,
        load_matrix,
        load_solver_config,
        simulate_extended,
    )
    from sim.adm1.extensions import ExtendedResult, derived_extended
    from sim.adm1.schema import N_STATES
    from sim.observation import channel_series, load_observation_config
    from sim.plants import load_plant_config, true_geometry
    from sim.run.harness import generate_run

    plant = load_plant_config("B")
    scenario = load_scenario(REPO / "scenarios" / "S0-01.yaml")
    truth = generate_run(scenario, "C", plant=plant, replicate=replicate, write=False).truth
    model = compile_extended(truth.parameters, true_geometry(plant, truth.geometry),
                             load_matrix(), load_solver_config(), load_extensions(),
                             tuple(plant.truth_model.extensions))  # fmt: skip
    influent = truth.influent.truth.influent
    days = int(scenario.duration_days)
    edges = np.arange(0.0, days + 1.0)
    u_ext = np.zeros(model.n_ext)
    u_ext[model.index("S_ca") - N_STATES] = 0.003
    t0 = time.perf_counter()
    ref = simulate_extended(y0=truth.initial_state, influent=influent, model=model,
                            t_span=(0.0, float(days)), t_eval=edges,
                            u_ext={"S_ca": 0.003})  # fmt: skip
    t_sim = time.perf_counter() - t0
    ref_ch = channel_series(ref, T_op=model.base.plant.T_op)
    fm = fastsim.pack(model)
    fm.simulate(
        truth.initial_state, edges[:2], influent.concentrations[:1], influent.q[:1], u_ext
    )  # compile outside the clock
    noise = load_observation_config().sensors
    rows = []
    for rtol in rtols:
        best = np.inf
        for _ in range(3):
            t0 = time.perf_counter()
            out = fm.simulate(truth.initial_state, edges, influent.concentrations[:days],
                              influent.q[:days], u_ext, rtol=rtol, atol=rtol * 1e-3)  # fmt: skip
            best = min(best, time.perf_counter() - t0)
        res = ExtendedResult(t=edges, y=out["y"], state_names=model.state_names,
                             derived=derived_extended(out["y"], model), success=True,
                             message="", stats=ref.stats)  # fmt: skip
        mine = channel_series(res, T_op=model.base.plant.T_op)
        gaps = {}
        for channel, (sensor, kind) in CHANNELS.items():
            a, b = np.asarray(ref_ch[channel]), np.asarray(mine[channel])
            gap = float(np.max(np.abs(b - a))) if kind == "abs" else float(
                np.max(np.abs(b / a - 1.0)))  # fmt: skip
            spec = noise[sensor].noise
            declared = float(spec.sd_abs) if kind == "abs" else float(spec.cv)
            over = gap / declared if declared > 0 else None
            gaps[channel] = {"max_gap": gap, "kind": kind, "declared_noise": declared,
                             "gap_over_noise": over}  # fmt: skip
        rows.append({"rtol": rtol, "success": out["success"], "steps": out["n_steps"],
                     "rhs_evaluations": out["n_rhs"], "seconds": best,
                     "speed_up": t_sim / best, "channels": gaps})  # fmt: skip
    report = {"plant": "B", "scenario": "S0-01", "replicate": replicate, "days": days,
              "sim_seconds": t_sim, "sim_rhs_evaluations": int(ref.stats.nfev),
              "sim_solver": {"method": model.base.solver.method, "rtol": model.base.solver.rtol},
              "stand_in": rows}  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=1) + "\n")
    return report


if __name__ == "__main__":
    r = main()
    print(f"sim: {r['sim_seconds']:.2f} s, {r['sim_rhs_evaluations']} rhs")
    for row in r["stand_in"]:
        worst = max(v["gap_over_noise"] for v in row["channels"].values())
        print(
            f"rtol {row['rtol']:g}: {row['seconds']:.3f} s, x{row['speed_up']:.0f}, "
            f"{row['steps']} steps, worst channel gap {worst:.3f} of its declared noise"
        )
