"""Method 1, the sensor specialist of tiers B and C: virtual pH by acid-base charge balance.

The pH a digester must have follows from quantities other instruments report: bicarbonate
(total alkalinity less the VFA anions) against dissolved CO2 (Henry's law on the CO2 share
of the dry gas at the measured temperature), ``pH = pKa1 + log10([HCO3-]/[CO2])``. The pH
probe is not used, so ``D = pH_probe - pH_virtual`` moves only when an instrument does: a
kinetic or influent fault moves both together.

At Tier C the VFA anions are the speciated VFAs. At Tier B the only VFA reading is the
titrimetric FOS, which is mostly bicarbonate carry-over; its declared transfer function and
the alkalinity definition are two linear equations in bicarbonate and total VFA, solved
together. The constants are the fitted model's declared defaults; the activity correction
and CO2 supersaturation they leave out are a near-constant offset in ``D``, which every
statistic here is indifferent to or is standardised against clean runs for.

The analogous checks of other redundant pairs: FOS against alkalinity (two titrations of
one bicarbonate pool), and at Tier C digestate COD against digestate VS.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from scripts.p3_bakeoff import contract
from scripts.p3_bakeoff.series import daily, n_days, welch_scan
from scripts.p3_bakeoff.visible import VisibleRun

KG_CACO3_PER_KMOL = 50.0
M_ACID = {"vfa_ac": 60.05, "vfa_pro": 74.08, "vfa_bu": 88.11, "vfa_va": 102.13}
TITRATION = (5.0, 4.4)
"""The two end points of the declared titrimetric FOS (sensors.yaml's channel)."""


def _frac(K: float, ph: float) -> float:
    return K / (K + 10.0**-ph)


def _around(y: np.ndarray, day: int, half: int) -> float:
    lo, hi = max(day - half, 0), min(day + half + 1, y.size)
    w = y[lo:hi]
    return float(np.nanmedian(w)) if np.isfinite(w).any() else float("nan")


def virtual_ph(run: VisibleRun) -> dict[str, np.ndarray] | None:
    """Virtual pH at each alkalinity sample: ``t``, ``virtual``, ``probe``, ``D``.

    ``None`` when the tier lacks alkalinity, a VFA reading or the methane fraction.
    """
    s = run.sensors
    if not {"alkalinity", "ch4_fraction", "ph"} <= set(s):
        return None
    speciated = all(k in s for k in M_ACID)
    if not speciated and "vfa_total" not in s:
        return None
    n = n_days(run)
    ch4, ph = daily(s["ch4_fraction"], n), daily(s["ph"], n)
    temp = daily(s["temperature"], n) if "temperature" in s else np.full(n, np.nan)
    t_set = contract.geometry(run.plant)["T_op_K"]
    alk = s["alkalinity"]
    out_t, out_v, out_p = [], [], []
    for k, t in enumerate(alk.t):
        day = round(float(t))
        a, x = alk.value[k], _around(ch4, day, 1)
        T = _around(temp, day, 1)
        c = contract.acid_base(round(T if np.isfinite(T) else t_set, 1))
        if not (np.isfinite(a) and np.isfinite(x)):
            continue
        co2 = c["K_H_co2"] * (1.0 - x) * (c["P_atm"] - c["p_h2o"])  # kmol/m3
        if speciated:
            vals = [s[name].value[np.argmin(np.abs(s[name].t - t))] for name in M_ACID]
            if not np.all(np.isfinite(vals)):
                continue
            anions = sum(v / M_ACID[name] for v, name in zip(vals, M_ACID, strict=True))
            hco3 = a / KG_CACO3_PER_KMOL - anions
        else:
            fos = s["vfa_total"].value[np.argmin(np.abs(s["vfa_total"].t - t))]
            if not np.isfinite(fos):
                continue
            hi, lo = TITRATION
            f_ac = _frac(c["K_a_ac"], hi) - _frac(c["K_a_ac"], lo)
            carry = _frac(c["K_a_co2"], hi) - _frac(c["K_a_co2"], lo)
            # alkalinity: hco3 + vfa = a/50 ; FOS: carry (hco3 + co2) + f_ac vfa = rhs
            rhs = fos * f_ac / M_ACID["vfa_ac"] - (10.0**-lo - 10.0**-hi) - carry * co2
            hco3, _vfa = np.linalg.solve([[1.0, 1.0], [carry, f_ac]], [a / KG_CACO3_PER_KMOL, rhs])
        if hco3 <= 0 or co2 <= 0:
            continue
        probe = _around(ph, day, 1)
        if not np.isfinite(probe):
            continue
        out_t.append(float(t))
        out_v.append(float(-np.log10(c["K_a_co2"] * co2 / hco3)))
        out_p.append(probe)
    if len(out_t) < 8:
        return None
    t, v, p = np.array(out_t), np.array(out_v), np.array(out_p)
    return {"t": t, "virtual": v, "probe": p, "D": p - v}


def scores(run: VisibleRun) -> dict[str, dict[str, Any]]:
    """The specialist's statistics; an absent key is a statistic this tier cannot compute."""
    out: dict[str, dict[str, Any]] = {}
    s = run.sensors
    vp = virtual_ph(run)
    if vp is not None:
        step, cut, diff = welch_scan(vp["t"], vp["D"], 4)
        out["sensor.vph_step"] = {"value": step, "target": "ph", "day": cut, "size": diff}
        # the spread of D about its own median: a sawtooth or a ramp widens it, a level
        # offset (the constants' own bias) does not
        d = vp["D"] - np.median(vp["D"])
        out["sensor.vph_spread"] = {"value": float(np.sqrt(np.mean(d**2))), "target": "ph"}
        out["sensor.vph_level"] = {"value": float(np.median(vp["D"])), "target": "ph",
                                   "two_sided": True}  # fmt: skip
    if "alkalinity" in s and "vfa_total" in s:
        a, f = s["alkalinity"], s["vfa_total"]
        m = min(a.t.size, f.t.size)
        with np.errstate(invalid="ignore", divide="ignore"):
            ratio = np.log(f.value[:m] / a.value[:m])
        step, cut, diff = welch_scan(a.t[:m], ratio, 4)
        out["sensor.fos_alk_step"] = {"value": step, "target": "alkalinity|vfa_total",
                                      "day": cut, "size": diff}  # fmt: skip
    if "cod_total" in s and "digestate_vs" in s:
        a, f = s["cod_total"], s["digestate_vs"]
        m = min(a.t.size, f.t.size)
        with np.errstate(invalid="ignore", divide="ignore"):
            ratio = np.log(a.value[:m] / f.value[:m])
        step, cut, diff = welch_scan(a.t[:m], ratio, 4)
        out["sensor.cod_vs_step"] = {"value": step, "target": "cod_total|digestate_vs",
                                     "day": cut, "size": diff}  # fmt: skip
    return out
