"""Method 5: a fast stand-in for ``sim.adm1``'s extended model, outside ``sim/``.

Same equations, different machinery. ``sim/`` integrates the extended ADM1 with SciPy's BDF
and a Python right-hand side whose charge balance is a ``brentq`` call (about 0.4 ms per
evaluation; 80 % of a run is spent there). This module compiles the same right-hand side
with numba, solves the charge balance by a warm-started safeguarded Newton iteration, and
integrates with an adaptive, Richardson-extrapolated implicit Euler step on a
finite-difference Jacobian, the whole horizon inside one compiled loop.

Nothing is re-derived or re-typed from the model's configuration: every number (the
stoichiometric matrix, the kinetic, physico-chemical and extension parameters, the plant
geometry, the solver switches) is read off the ``ExtendedModel`` that ``sim.adm1`` itself
compiled. What is ported is the *form* of the rate laws, the speciation and the gas
transfer. ``tests/test_p3_fastsim.py`` holds the stand-in to ``sim/``: the right-hand side
to round-off at random states, and trajectories to a stated tolerance.

It is a stand-in for the **fitted** (ideal CSTR) model with any of the extensions. The
two-zone truth variant of the imperfect-mixing fault is deliberately not ported: a clean
twin never needs it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numba import njit

KINETIC_NAMES = (
    "k_dis", "k_hyd_ch", "k_hyd_pr", "k_hyd_li", "k_m_su", "K_S_su", "k_m_aa", "K_S_aa",
    "k_m_fa", "K_S_fa", "k_m_c4", "K_S_c4", "k_m_pro", "K_S_pro", "k_m_ac", "K_S_ac",
    "k_m_h2", "K_S_h2", "K_S_IN", "K_I_h2_fa", "K_I_h2_c4", "K_I_h2_pro", "K_I_nh3",
    "pH_UL_aa", "pH_LL_aa", "pH_UL_ac", "pH_LL_ac", "pH_UL_h2", "pH_LL_h2",
    "k_dec_X_su", "k_dec_X_aa", "k_dec_X_fa", "k_dec_X_c4", "k_dec_X_pro", "k_dec_X_ac",
    "k_dec_X_h2", "eps_c4",
)  # fmt: skip
"""Kinetic parameters in the order they are packed (positions 0-36 of the vector)."""

# positions in the packed parameter vector, after the kinetics
_K = len(KINETIC_NAMES)
(P_KW, P_KVA, P_KBU, P_KPRO, P_KAC, P_KCO2, P_KIN, P_KA2, P_KSP, P_DAVA, P_DAVB, P_IMAX,
 P_RTOLI, P_VLIQ, P_VGAS, P_RT, P_KP, P_PATM, P_KLA, P_PH2O, P_KMSAO, P_KSSAO, P_KINH3SAO,
 P_KIH2SAO, P_KDECSAO, P_KPREC, P_NPREC, P_LO, P_HI) = range(_K, _K + 29)  # fmt: skip
N_P = _K + 29

# positions in the packed integer vector
(I_IONIC, I_CARB, I_CLIP, I_MAXIT, I_CA, I_XSAO, I_NLIQ, I_NSTD, I_NPROC) = range(9)
N_I = 9

COD_AC, COD_PRO, COD_BU, COD_VA = 64.0, 112.0, 160.0, 208.0
"""kg COD per kmol of each VFA (checked against ``sim.adm1`` when a model is packed)."""

JAC_MAX_AGE = 25
"""Steps a finite-difference Jacobian is kept for. It only preconditions Newton's
iteration: a stale one costs iterations, never accuracy, and is refreshed as soon as a
stage needs more than four."""

EXT_CODES = {"uptake_acetate_sao": 0, "decay_X_sao": 1, "precipitation_caco3": 2}


@njit(cache=True)
def _gamma(ionic: float, z: float, A: float, b: float) -> float:
    if ionic <= 0.0:
        return 1.0
    s = np.sqrt(ionic)
    return 10.0 ** (-A * z * z * (s / (1.0 + s) - b * ionic))


@njit(cache=True)
def _charge(x, va, bu, pro, ac, ic, inn, cat, an, ca, kw, kva, kbu, kpro, kac, k1, kin, k2, carb):
    """Charge-balance residual and its derivative in ``x = ln [H+]``."""
    h = np.exp(x)
    nh4 = inn * h / (kin + h)
    d_nh4 = inn * kin / ((kin + h) * (kin + h))
    if carb:
        d = h * h + k1 * h + k1 * k2
        hco3 = ic * k1 * h / d
        co3 = ic * k1 * k2 / d
        d_hco3 = ic * k1 * (k1 * k2 - h * h) / (d * d)
        d_co3 = -ic * k1 * k2 * (2.0 * h + k1) / (d * d)
    else:
        hco3 = ic * k1 / (k1 + h)
        co3 = 0.0
        d_hco3 = -ic * k1 / ((k1 + h) * (k1 + h))
        d_co3 = 0.0
    vfa = (
        ac * kac / (kac + h) / COD_AC
        + pro * kpro / (kpro + h) / COD_PRO
        + bu * kbu / (kbu + h) / COD_BU
        + va * kva / (kva + h) / COD_VA
    )
    d_vfa = -(
        ac * kac / ((kac + h) * (kac + h)) / COD_AC
        + pro * kpro / ((kpro + h) * (kpro + h)) / COD_PRO
        + bu * kbu / ((kbu + h) * (kbu + h)) / COD_BU
        + va * kva / ((kva + h) * (kva + h)) / COD_VA
    )
    f = cat + 2.0 * ca + nh4 + h - hco3 - 2.0 * co3 - vfa - an - kw / h
    df = d_nh4 + 1.0 - d_hco3 - 2.0 * d_co3 - d_vfa + kw / (h * h)
    return f, df * h


@njit(cache=True)
def _solve_h(
    x0, lo, hi, va, bu, pro, ac, ic, inn, cat, an, ca, kw, kva, kbu, kpro, kac, k1, kin, k2, carb
):
    """Root of the charge balance in ``x = ln [H+]``: Newton from ``x0``, bisection as guard.

    The residual increases with ``x`` (more protons, more positive charge), so the bracket
    is kept and a Newton step that leaves it is replaced by its midpoint.
    """
    f_lo = _charge(
        lo, va, bu, pro, ac, ic, inn, cat, an, ca, kw, kva, kbu, kpro, kac, k1, kin, k2, carb
    )[0]
    f_hi = _charge(
        hi, va, bu, pro, ac, ic, inn, cat, an, ca, kw, kva, kbu, kpro, kac, k1, kin, k2, carb
    )[0]
    if f_lo * f_hi > 0.0:
        return np.nan
    x = x0
    if not (lo < x < hi):
        x = 0.5 * (lo + hi)
    for _ in range(200):
        f, df = _charge(
            x, va, bu, pro, ac, ic, inn, cat, an, ca, kw, kva, kbu, kpro, kac, k1, kin, k2, carb
        )
        if f > 0.0:
            hi = x
        else:
            lo = x
        step = -f / df if df > 0.0 else 0.0
        x_new = x + step
        if df <= 0.0 or not (lo < x_new < hi):
            x_new = 0.5 * (lo + hi)
        if abs(x_new - x) < 1e-14 * max(1.0, abs(x)) or hi - lo < 1e-14:
            return x_new
        x = x_new
    return x


@njit(cache=True)
def speciate(y, P, ints, guess, out):
    """Speciation of ``y`` into ``out``: S_h, gamma1, gamma2, hco3, co3, co2, nh3, ionic strength.

    ``guess`` carries ``ln [H+]`` and the ionic strength between calls (a warm start; the
    answer does not depend on it beyond the solver tolerances).
    """
    va, bu, pro, ac, ic, inn, cat, an = y[3], y[4], y[5], y[6], y[9], y[10], y[24], y[25]
    ca = y[ints[I_CA]] if ints[I_CA] >= 0 else 0.0
    ionic_on, carb = ints[I_IONIC] == 1, ints[I_CARB] == 1
    # x = ln[H+]; the bracket is pH P_LO..P_HI
    lo, hi = -P[P_HI] * np.log(10.0), -P[P_LO] * np.log(10.0)
    g1 = g2 = 1.0
    ionic = guess[1] if ionic_on else 0.0
    if ionic_on and ionic > 0.0:
        capped = min(ionic, P[P_IMAX])
        g1 = _gamma(capped, 1.0, P[P_DAVA], P[P_DAVB])
        g2 = _gamma(capped, 2.0, P[P_DAVA], P[P_DAVB])
        ionic = capped
    x = guess[0]
    hco3 = co3 = nh3 = 0.0
    k2 = P[P_KA2]
    h = 1.0
    n_it = ints[I_MAXIT] if ionic_on else 1
    ok = not ionic_on
    for _ in range(n_it):
        g11 = g1 * g1
        kw, kva, kbu, kpro = P[P_KW] / g11, P[P_KVA] / g11, P[P_KBU] / g11, P[P_KPRO] / g11
        kac, k1, kin = P[P_KAC] / g11, P[P_KCO2] / g11, P[P_KIN]
        k2 = P[P_KA2] / g2
        x = _solve_h(
            x,
            lo,
            hi,
            va,
            bu,
            pro,
            ac,
            ic,
            inn,
            cat,
            an,
            ca,
            kw,
            kva,
            kbu,
            kpro,
            kac,
            k1,
            kin,
            k2,
            carb,
        )
        h = np.exp(x)
        if carb:
            d = h * h + k1 * h + k1 * k2
            hco3 = ic * k1 * h / d
            co3 = ic * k1 * k2 / d
        else:
            hco3 = ic * k1 / (k1 + h)
            co3 = 0.0
        nh3 = inn * kin / (kin + h)
        vfa = (
            ac * kac / (kac + h) / COD_AC
            + pro * kpro / (kpro + h) / COD_PRO
            + bu * kbu / (kbu + h) / COD_BU
            + va * kva / (kva + h) / COD_VA
        )
        new = 0.5 * (cat + an + (inn - nh3) + h + kw / h + hco3 + 4.0 * co3 + 4.0 * ca + vfa)
        if not ionic_on:
            ionic = new
            break
        new = min(new, P[P_IMAX])
        g1 = _gamma(new, 1.0, P[P_DAVA], P[P_DAVB])
        g2 = _gamma(new, 2.0, P[P_DAVA], P[P_DAVB])
        done = abs(new - ionic) <= P[P_RTOLI] * new
        ionic = new
        if done:
            ok = True
            break
    co2 = ic - hco3 - co3
    if not carb:
        co3 = k2 * hco3 / h
    guess[0] = x
    guess[1] = ionic
    out[0], out[1], out[2], out[3], out[4], out[5], out[6], out[7] = (
        h,
        g1,
        g2,
        hco3,
        co3,
        co2,
        nh3,
        ionic,
    )
    return ok and np.isfinite(x)


@njit(cache=True)
def _hill(s_h, ul, ll):
    n = 3.0 / (ul - ll)
    kn = (10.0 ** (-(ul + ll) / 2.0)) ** n
    return kn / (s_h**n + kn)


@njit(cache=True)
def _monod(s, k):
    return s / (k + s)


@njit(cache=True)
def _second(s, k):
    return 0.0 if s <= 0.0 else 1.0 / (1.0 + k / s)


@njit(cache=True)
def rhs(
    y, uc, uq, uext, nu, P, ints, codes, tr_liq, tr_gas, tr_cod, tr_kh, tr_free, guess, sp, rho, dy
):
    """``dy/dt`` of the extended state into ``dy``; returns False if the speciation failed."""
    n_liq, n_std, n = ints[I_NLIQ], ints[I_NSTD], y.size
    yr = np.maximum(y, 0.0) if ints[I_CLIP] == 1 else y
    ok = speciate(yr, P, ints, guess, sp)
    s_h, g1, g2, s_co3, s_co2, s_nh3 = sp[0], sp[1], sp[2], sp[4], sp[5], sp[6]
    h_eff = s_h * g1
    (S_su, S_aa, S_fa, S_va, S_bu, S_pro, S_ac, S_h2) = (
        yr[0],
        yr[1],
        yr[2],
        yr[3],
        yr[4],
        yr[5],
        yr[6],
        yr[7],
    )
    S_IN = yr[10]
    X_xc, X_ch, X_pr, X_li, X_su, X_aa, X_fa, X_c4, X_pro, X_ac, X_h2 = (
        yr[12],
        yr[13],
        yr[14],
        yr[15],
        yr[16],
        yr[17],
        yr[18],
        yr[19],
        yr[20],
        yr[21],
        yr[22],
    )
    i_ph_aa = _hill(h_eff, P[23], P[24])
    i_ph_ac = _hill(h_eff, P[25], P[26])
    i_ph_h2 = _hill(h_eff, P[27], P[28])
    i_in = _second(S_IN, P[18])
    i_h2_fa = 1.0 / (1.0 + S_h2 / P[19])
    i_h2_c4 = 1.0 / (1.0 + S_h2 / P[20])
    i_h2_pro = 1.0 / (1.0 + S_h2 / P[21])
    i_nh3 = 1.0 / (1.0 + s_nh3 / P[22])
    acido = i_ph_aa * i_in
    c4 = S_va + S_bu + P[36]
    rho[0] = P[0] * X_xc
    rho[1] = P[1] * X_ch
    rho[2] = P[2] * X_pr
    rho[3] = P[3] * X_li
    rho[4] = P[4] * _monod(S_su, P[5]) * X_su * acido
    rho[5] = P[6] * _monod(S_aa, P[7]) * X_aa * acido
    rho[6] = P[8] * _monod(S_fa, P[9]) * X_fa * acido * i_h2_fa
    rho[7] = P[10] * _monod(S_va, P[11]) * X_c4 * (S_va / c4) * acido * i_h2_c4
    rho[8] = P[10] * _monod(S_bu, P[11]) * X_c4 * (S_bu / c4) * acido * i_h2_c4
    rho[9] = P[12] * _monod(S_pro, P[13]) * X_pro * acido * i_h2_pro
    rho[10] = P[14] * _monod(S_ac, P[15]) * X_ac * i_ph_ac * i_in * i_nh3
    rho[11] = P[16] * _monod(S_h2, P[17]) * X_h2 * i_ph_h2 * i_in
    rho[12] = P[29] * X_su
    rho[13] = P[30] * X_aa
    rho[14] = P[31] * X_fa
    rho[15] = P[32] * X_c4
    rho[16] = P[33] * X_pro
    rho[17] = P[34] * X_ac
    rho[18] = P[35] * X_h2
    for j in range(codes.size):
        c = codes[j]
        if c == 0:
            x_sao = yr[ints[I_XSAO]]
            rho[19 + j] = (
                P[P_KMSAO]
                * _monod(S_ac, P[P_KSSAO])
                * x_sao
                * i_ph_h2
                * i_in
                / (1.0 + s_nh3 / P[P_KINH3SAO])
                / (1.0 + S_h2 / P[P_KIH2SAO])
            )
        elif c == 1:
            rho[19 + j] = P[P_KDECSAO] * yr[ints[I_XSAO]]
        else:
            si = max(yr[ints[I_CA]], 0.0) * max(s_co3, 0.0) * g2 * g2 / P[P_KSP]
            rho[19 + j] = 0.0 if si <= 1.0 else P[P_KPREC] * (np.sqrt(si) - 1.0) ** P[P_NPREC]
    reaction = nu @ rho
    d = uq / P[P_VLIQ]
    for i in range(n_liq):
        dy[i] = d * (uc[i] - y[i]) + reaction[i]
    for i in range(n_std, n):
        dy[i] = d * (uext[i - n_std] - y[i]) + reaction[n_liq + i - n_std]
    p_gas = P[P_PH2O]
    for i in range(tr_liq.size):
        p_gas += yr[tr_gas[i]] * P[P_RT] / tr_cod[i]
    q_raw = max(P[P_KP] * (p_gas - P[P_PATM]), 0.0)
    for i in range(tr_liq.size):
        p_i = yr[tr_gas[i]] * P[P_RT] / tr_cod[i]
        liquid = s_co2 if tr_free[i] == 1 else yr[tr_liq[i]]
        rho_t = P[P_KLA] * (liquid - tr_cod[i] * tr_kh[i] * p_i)
        dy[tr_liq[i]] -= rho_t
        dy[tr_gas[i]] = -yr[tr_gas[i]] * q_raw / P[P_VGAS] + rho_t * P[P_VLIQ] / P[P_VGAS]
    return ok


@njit(cache=True)
def _lu(a, piv):
    n = a.shape[0]
    for k in range(n):
        p = k
        big = abs(a[k, k])
        for i in range(k + 1, n):
            if abs(a[i, k]) > big:
                big, p = abs(a[i, k]), i
        piv[k] = p
        if p != k:
            for j in range(n):
                a[k, j], a[p, j] = a[p, j], a[k, j]
        if a[k, k] == 0.0:
            return False
        for i in range(k + 1, n):
            a[i, k] /= a[k, k]
            f = a[i, k]
            if f != 0.0:
                for j in range(k + 1, n):
                    a[i, j] -= f * a[k, j]
    return True


@njit(cache=True)
def _lu_solve(a, piv, b):
    n = a.shape[0]
    for k in range(n):
        p = piv[k]
        if p != k:
            b[k], b[p] = b[p], b[k]
    for i in range(1, n):
        s = b[i]
        for j in range(i):
            s -= a[i, j] * b[j]
        b[i] = s
    for i in range(n - 1, -1, -1):
        s = b[i]
        for j in range(i + 1, n):
            s -= a[i, j] * b[j]
        b[i] = s / a[i, i]


@njit(cache=True)
def integrate(
    y0,
    edges,
    U,
    Q,
    uext,
    nu,
    P,
    ints,
    codes,
    tr_liq,
    tr_gas,
    tr_cod,
    tr_kh,
    tr_free,
    rtol,
    atol,
    guess0,
):
    """States at every edge under a piecewise-constant influent.

    ``U[k]``, ``Q[k]`` hold over ``[edges[k], edges[k+1])``. Each step is one implicit Euler
    step of ``h`` and two of ``h/2`` on a Jacobian taken at the step's start; their
    difference is the error estimate and their Richardson extrapolation the accepted
    state (second order, L-stable components). The Jacobian is reused across steps
    (:data:`JAC_MAX_AGE`).

    Returns ``(Y, n_steps, n_rhs, ok)`` with ``Y[k]`` the state at ``edges[k]``.
    """
    n = y0.size
    n_seg = edges.size - 1
    Y = np.empty((n_seg + 1, n))
    Y[0] = y0
    y = y0.copy()
    guess = guess0.copy()
    sp, rho = np.empty(8), np.empty(nu.shape[1])
    f0, f1, ypert, work = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    J = np.empty((n, n))
    M1, M2 = np.empty((n, n)), np.empty((n, n))
    p1, p2 = np.empty(n, np.int64), np.empty(n, np.int64)
    y_full, y_half, res = np.empty(n), np.empty(n), np.empty(n)
    n_steps = n_rhs = 0
    age = JAC_MAX_AGE
    slow = False
    h = 0.02
    for k in range(n_seg):
        t, t_end = edges[k], edges[k + 1]
        uc, uq = U[k], Q[k]
        h = min(h, 0.05)  # the input has just jumped
        while t_end - t > 1e-12:
            h = min(h, t_end - t)
            if age >= JAC_MAX_AGE:
                if not rhs(
                    y,
                    uc,
                    uq,
                    uext,
                    nu,
                    P,
                    ints,
                    codes,
                    tr_liq,
                    tr_gas,
                    tr_cod,
                    tr_kh,
                    tr_free,
                    guess,
                    sp,
                    rho,
                    f0,
                ):
                    return Y, n_steps, n_rhs, False
                g_keep0, g_keep1 = guess[0], guess[1]
                for j in range(n):
                    ypert[:] = y
                    eps = 1e-7 * max(abs(y[j]), 1e-9)
                    ypert[j] = y[j] + eps
                    rhs(
                        ypert,
                        uc,
                        uq,
                        uext,
                        nu,
                        P,
                        ints,
                        codes,
                        tr_liq,
                        tr_gas,
                        tr_cod,
                        tr_kh,
                        tr_free,
                        guess,
                        sp,
                        rho,
                        f1,
                    )
                    for i in range(n):
                        J[i, j] = (f1[i] - f0[i]) / eps
                n_rhs += n + 1
                guess[0], guess[1] = g_keep0, g_keep1
                age = 0
            g_keep0, g_keep1 = guess[0], guess[1]
            while True:
                accepted = False
                for i in range(n):
                    for j in range(n):
                        M1[i, j] = -h * J[i, j]
                        M2[i, j] = -0.5 * h * J[i, j]
                    M1[i, i] += 1.0
                    M2[i, i] += 1.0
                good = _lu(M1, p1) and _lu(M2, p2)
                # one step of h, then two of h/2: (target, start, step, matrix)
                conv = good
                if conv:
                    for stage in range(3):
                        if stage == 0:
                            hh, start = h, y
                            target = y_full
                        elif stage == 1:
                            hh, start = 0.5 * h, y
                            target = y_half
                        else:
                            hh = 0.5 * h
                            work[:] = y_half
                            start = work
                            target = y_half
                        target[:] = start
                        stage_ok = False
                        for it in range(8):
                            if not rhs(
                                target,
                                uc,
                                uq,
                                uext,
                                nu,
                                P,
                                ints,
                                codes,
                                tr_liq,
                                tr_gas,
                                tr_cod,
                                tr_kh,
                                tr_free,
                                guess,
                                sp,
                                rho,
                                f1,
                            ):
                                break
                            n_rhs += 1
                            for i in range(n):
                                res[i] = -(target[i] - start[i] - hh * f1[i])
                            if stage == 0:
                                _lu_solve(M1, p1, res)
                            else:
                                _lu_solve(M2, p2, res)
                            norm = 0.0
                            for i in range(n):
                                target[i] += res[i]
                                sc = atol + rtol * abs(target[i])
                                norm += (res[i] / sc) ** 2
                            if np.sqrt(norm / n) < 0.03:
                                stage_ok = True
                                if it >= 4:
                                    slow = True  # the Jacobian has aged: refresh next step
                                break
                        if not stage_ok:
                            conv = False
                            break
                if conv:
                    err = 0.0
                    for i in range(n):
                        sc = atol + rtol * max(abs(y[i]), abs(y_half[i]))
                        err += ((y_half[i] - y_full[i]) / sc) ** 2
                    err = np.sqrt(err / n)
                    if err <= 1.0:
                        for i in range(n):
                            y[i] = 2.0 * y_half[i] - y_full[i]
                        t += h
                        n_steps += 1
                        age = JAC_MAX_AGE if slow else age + 1
                        slow = False
                        h = h * min(4.0, max(0.3, 0.9 / np.sqrt(max(err, 1e-10))))
                        accepted = True
                    else:
                        h = h * max(0.2, 0.9 / np.sqrt(err))
                else:
                    guess[0], guess[1] = g_keep0, g_keep1
                    if age > 0:  # first suspect the old Jacobian, then the step
                        age = JAC_MAX_AGE
                        break
                    h *= 0.25
                if accepted:
                    break
                if h < 1e-10:
                    return Y, n_steps, n_rhs, False
        Y[k + 1] = y
    return Y, n_steps, n_rhs, True


@dataclass(frozen=True)
class FastModel:
    """An ``ExtendedModel`` packed for the compiled right-hand side."""

    state_names: tuple[str, ...]
    nu: np.ndarray
    P: np.ndarray
    ints: np.ndarray
    codes: np.ndarray
    transfers: tuple[np.ndarray, ...]

    def args(self) -> tuple[Any, ...]:
        """The packed arguments every compiled function takes after the influent."""
        return (self.nu, self.P, self.ints, self.codes, *self.transfers)

    def derivative(self, y: np.ndarray, u_conc: np.ndarray, u_q: float,
                   u_ext: np.ndarray) -> np.ndarray:  # fmt: skip
        """``dy/dt`` at one state (cold start of the charge balance)."""
        dy = np.empty(y.size)
        ok = rhs(np.asarray(y, dtype=float), np.asarray(u_conc, dtype=float), float(u_q),
                 np.asarray(u_ext, dtype=float), *self.args(), np.array([-16.0, 0.0]),
                 np.empty(8), np.empty(self.nu.shape[1]), dy)  # fmt: skip
        if not ok:
            raise ValueError("the charge balance has no root, or the ionic strength no fixed point")
        return dy

    def simulate(self, y0: np.ndarray, edges: np.ndarray, conc: np.ndarray, q: np.ndarray,
                 u_ext: np.ndarray, rtol: float = 1e-3,
                 atol: float = 1e-6) -> dict[str, Any]:  # fmt: skip
        """Integrate over ``edges`` under the piecewise-constant influent ``conc``, ``q``."""
        Y, n_steps, n_rhs, ok = integrate(
            np.asarray(y0, dtype=float), np.asarray(edges, dtype=float),
            np.ascontiguousarray(conc, dtype=float), np.asarray(q, dtype=float),
            np.asarray(u_ext, dtype=float), *self.args(), float(rtol), float(atol),
            np.array([-16.0, 0.0]),
        )  # fmt: skip
        return {"y": Y.T, "t": np.asarray(edges, dtype=float), "n_steps": int(n_steps),
                "n_rhs": int(n_rhs), "success": bool(ok)}  # fmt: skip


def pack(model: Any) -> FastModel:
    """Read every number the right-hand side needs off a compiled ``ExtendedModel``."""
    from sim.adm1 import physchem_ext
    from sim.adm1.schema import STATE_NAMES

    base = model.base
    kin, pc, plant, k = base.params.kinetics, base.params.physchem, base.plant, base.k
    names = tuple(model.state_names)
    expected = ("S_su", "S_aa", "S_fa", "S_va", "S_bu", "S_pro", "S_ac", "S_h2", "S_ch4", "S_IC",
                "S_IN", "S_I", "X_xc", "X_ch", "X_pr", "X_li", "X_su", "X_aa", "X_fa", "X_c4",
                "X_pro", "X_ac", "X_h2", "X_I", "S_cat", "S_an")  # fmt: skip
    if names[:26] != expected or tuple(STATE_NAMES) != names[: len(STATE_NAMES)]:
        raise ValueError("the state order is not the one this stand-in was written for")
    if (physchem_ext.COD_PER_KMOL_AC, physchem_ext.COD_PER_KMOL_PRO, physchem_ext.COD_PER_KMOL_BU,
            physchem_ext.COD_PER_KMOL_VA) != (COD_AC, COD_PRO, COD_BU, COD_VA):  # fmt: skip
        raise ValueError("the VFA COD equivalents differ from sim.adm1's")
    P = np.full(N_P, np.nan)
    for i, name in enumerate(KINETIC_NAMES):
        P[i] = float(getattr(kin, name))
    opts, ext = model.options, model.ext_params
    P[P_KW], P[P_KVA], P[P_KBU], P[P_KPRO] = k.K_w, k.K_a_va, k.K_a_bu, k.K_a_pro
    P[P_KAC], P[P_KCO2], P[P_KIN] = k.K_a_ac, k.K_a_co2, k.K_a_IN
    P[P_KA2] = 10.0**-opts.pK_a2_co2
    P[P_KSP] = 10.0**-opts.pK_sp_caco3 if np.isfinite(opts.pK_sp_caco3) else np.nan
    P[P_DAVA], P[P_DAVB], P[P_IMAX] = opts.davies_A, opts.davies_b, opts.I_max
    ph = base.solver.pH_solver
    P[P_RTOLI] = ph.ionic_strength_solver.rtol_I
    P[P_LO], P[P_HI] = ph.bracket_pH
    P[P_VLIQ], P[P_VGAS], P[P_RT] = plant.V_liq, plant.V_gas, pc.R * plant.T_op
    P[P_KP], P[P_PATM], P[P_KLA], P[P_PH2O] = pc.k_p, pc.P_atm, pc.k_La, k.p_h2o
    for pos, name in ((P_KMSAO, "k_m_sao"), (P_KSSAO, "K_S_sao"), (P_KINH3SAO, "K_I_nh3_sao"),
                      (P_KIH2SAO, "K_I_h2_sao"), (P_KDECSAO, "k_dec_X_sao"),
                      (P_KPREC, "k_prec_caco3"), (P_NPREC, "n_prec_caco3")):  # fmt: skip
        P[pos] = float(ext.get(name, np.nan))
    ints = np.zeros(N_I, dtype=np.int64)
    ints[I_IONIC], ints[I_CARB] = int(opts.ionic_strength), int(opts.carbonate)
    ints[I_CLIP] = int(base.solver.clip_negative_states_in_rates)
    ints[I_MAXIT] = int(ph.ionic_strength_solver.max_iter)
    ints[I_CA] = names.index("S_ca") if "S_ca" in names else -1
    ints[I_XSAO] = names.index("X_sao") if "X_sao" in names else -1
    ints[I_NLIQ], ints[I_NSTD] = 26, len(STATE_NAMES)
    ints[I_NPROC] = model.nu.shape[1]
    codes = np.array([EXT_CODES[p.name] for p in model.processes], dtype=np.int64)
    tr = base.transfers
    transfers = (
        np.array([t.liquid for t in tr], dtype=np.int64),
        np.array([t.gas for t in tr], dtype=np.int64),
        np.array([t.cod_per_kmol for t in tr], dtype=float),
        np.array([t.K_H for t in tr], dtype=float),
        np.array([int(t.free_co2) for t in tr], dtype=np.int64),
    )
    return FastModel(state_names=names, nu=np.ascontiguousarray(model.nu, dtype=float), P=P,
                     ints=ints, codes=codes, transfers=transfers)  # fmt: skip
