"""Method 7: sensitivity-signature decomposition.

For one run, the stand-in is asked how each **cause** would bend each sensor's trace on
this run's own feed log: a kinetic change from a given day, too little biomass at day 0,
a delivery the log does not show, one feed's composition over a window, and (with no
simulation at all) a step in one instrument. Each answer is a *signature*: the cause's
trace less the nominal one, sample by sample, in the same units as the twin residual.

The run's residual against its clean twins is then split by weighted least squares:

* the **nuisance** signatures are fitted and removed first, always: the active volume and
  each feed's strength and degradability, which a clean run is free to differ in;
* each **family** of causes is scanned over its candidates (its onset days, its feeds) for
  the one that explains most of what the nuisances left, in the direction the cause can
  act;
* the weights are the twins' own scatter at each sample, and the family's score is judged
  against the same scan run on each twin (a personal z), so the search over candidates
  and the nuisances' flexibility are paid for in the null;
* **two causes at once**: the best candidate found is added to the nuisances and every
  other family is scanned again, conditionally;
* what no signature explains is the **structural** remainder.

The size of each family's best signature, in units of the twins' scatter, is reported as
well (``reach``): it says whether the cause could be seen on this run at all.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from scripts.p3_bakeoff.series import n_days
from scripts.p3_bakeoff.twin_stats import CHANNELS, LINEAR, N_TWINS, clone, residuals
from scripts.p3_bakeoff.visible import VisibleRun

HYDROLYSIS = {"k_hyd_ch": 0.6, "k_hyd_pr": 0.6, "k_hyd_li": 0.6}
KINETIC_ONSETS = (0, 40, 80, 120, 160)
WINDOW_STARTS, WINDOW_D = (30, 60, 90, 120), 60
STEP_DAYS = tuple(range(20, 181, 10))
DELIVERY_DAYS = tuple(range(10, 191, 5))
IMPULSE_DAY, IMPULSE_MEDIANS = 60, 3.0
DIRECTION = {"influent.sig_unrecorded": 1.0, "initial_state.sig_biomass": 1.0}
"""Families whose cause can only act one way (more mass than logged; less biomass)."""


def _f(name: str, values: np.ndarray) -> np.ndarray:
    if name in LINEAR:
        return values
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(values > 0, np.log(values), np.nan)


def _shifted(frac: Any, to_inert: float) -> Any:
    """A fractionation with ``to_inert`` of its COD moved from the degradable classes to X_I."""
    degradable = frac.f_ch + frac.f_pr + frac.f_li
    k = max(degradable - to_inert, 0.0) / degradable if degradable > 0 else 1.0
    return frac.model_copy(update={
        "f_ch": frac.f_ch * k, "f_pr": frac.f_pr * k, "f_li": frac.f_li * k,
        "f_xi": frac.f_xi + degradable * (1.0 - k)})  # fmt: skip


class Signatures:
    """The nominal trace of a run and the signature of every simulated cause."""

    def __init__(self, run: VisibleRun, names: list[str], backend: Any,
                 rtol: float = 1e-2) -> None:  # fmt: skip
        """Simulate the nominal digester and each cause on ``run``'s own feed log.

        ``backend`` is the module that simulates: the fair ``served`` or the ``oracle``.
        """
        self.run, self.names, self.backend = run, names, backend
        self.feed_ids = tuple(backend.feeds(run))
        self.n = n_days(run) - 1
        self.rtol = rtol
        self.base = backend.nominal(run)
        self.sizes = [run.sensors[name].t.size for name in names]
        self.nominal = self._trace()
        self.sims = 1

    def _trace(self, **changes: Any) -> np.ndarray:
        channels = self.backend.channels(self.run, rtol=self.rtol, **{**self.base, **changes})
        parts = []
        for name in self.names:
            s = self.run.sensors[name]
            day = np.clip(np.round(s.t).astype(int), 0, self.n)
            channel = self.backend.channel_of(self.run, name)
            parts.append(_f(name, np.asarray(channels[channel])[day]))
        return np.concatenate(parts)

    def of(self, **changes: Any) -> np.ndarray:
        """The signature of one simulated cause: its trace less the nominal one."""
        self.sims += 1
        return np.nan_to_num(self._trace(**changes) - self.nominal)

    def template(self, name: str, day: float) -> np.ndarray:
        """A unit step in one instrument from ``day`` (no simulation)."""
        parts = [np.zeros(k) for k in self.sizes]
        if name in self.names:
            i = self.names.index(name)
            parts[i] = (self.run.sensors[name].t >= day).astype(float)
        return np.concatenate(parts)

    def nuisances(self) -> dict[str, np.ndarray]:
        """What a clean run is free to differ in: volume, and each feed's strength and inerts."""
        out = {"volume": self.of(volume_error=0.10)}
        for feed in self.feed_ids:
            ts = dict(self.base["ts"])
            ts[feed] = ts[feed] * 1.2
            out[f"strength:{feed}"] = self.of(ts=ts)
            fr = dict(self.base["fractions"])
            fr[feed] = _shifted(fr[feed], 0.10)
            out[f"inerts:{feed}"] = self.of(fractions=fr)
        return out

    def families(self) -> dict[str, dict[str, np.ndarray]]:
        """Each family's candidate signatures."""
        fam: dict[str, dict[str, np.ndarray]] = {}
        fam["parameter.sig_hydrolysis"] = {
            f"day {d}": self.of(kinetics=(d, HYDROLYSIS)) for d in KINETIC_ONSETS}  # fmt: skip
        fam["parameter.sig_acetoclastic"] = {
            f"day {d}": self.of(kinetics=(d, {"k_m_ac": 0.6})) for d in KINETIC_ONSETS}  # fmt: skip
        fam["initial_state.sig_biomass"] = {
            f"x{b}": self.of(biomass=b) for b in (0.5, 0.25)}  # fmt: skip
        unrecorded: dict[str, np.ndarray] = {}
        window: dict[str, np.ndarray] = {}
        for feed in self.feed_ids:
            logged = np.nan_to_num(self.run.feed_log.get(feed, np.zeros(1)))
            if not (logged > 0).any():
                continue
            size = IMPULSE_MEDIANS * float(np.median(logged[logged > 0]))
            response = self.of(extra=(feed, IMPULSE_DAY, size))
            for d in DELIVERY_DAYS:
                unrecorded[f"{feed} day {d}"] = self._shift(response, d - IMPULSE_DAY)
            for start in WINDOW_STARTS:
                changed = _shifted(self.base["fractions"][feed], 0.15)
                window[f"{feed} days {start}-{start + WINDOW_D}"] = self.of(
                    window=(feed, start, start + WINDOW_D, changed))  # fmt: skip
        fam["influent.sig_unrecorded"] = unrecorded
        fam["influent.sig_composition"] = window
        for sensor in ("gas_flow", "ph", "ch4_fraction"):
            if sensor in self.names:
                fam[f"sensor.sig_step:{sensor}"] = {
                    f"day {d}": self.template(sensor, d) for d in STEP_DAYS}  # fmt: skip
        return fam

    def _shift(self, signature: np.ndarray, days: int) -> np.ndarray:
        """A response moved in time (the digester is close to linear in one delivery)."""
        out, at = [], 0
        for name, k in zip(self.names, self.sizes, strict=True):
            t = self.run.sensors[name].t
            part = signature[at : at + k]
            out.append(np.interp(t - days, t, part, left=0.0, right=0.0))
            at += k
        return np.concatenate(out)


def _project(basis: np.ndarray, x: np.ndarray) -> np.ndarray:
    """``x`` (rows) less its projection on the orthonormal columns of ``basis``."""
    return x - (x @ basis) @ basis.T


def scan(left: np.ndarray, columns: dict[str, np.ndarray], basis: np.ndarray, weight: np.ndarray,
         direction: float = 0.0) -> tuple[np.ndarray, list[str], np.ndarray]:  # fmt: skip
    """Per member: the largest reduction in weighted SSE by one candidate of a family.

    Returns ``(root gain per member, the candidate behind each, its coefficient)``.
    """
    names = list(columns)
    c = _project(basis, np.stack([columns[k] for k in names]) * weight)
    norm = np.einsum("ij,ij->i", c, c)
    ok = norm > 1e-12
    beta = np.zeros((left.shape[0], len(names)))
    beta[:, ok] = (left @ c[ok].T) / norm[ok]
    gain = beta**2 * norm
    if direction:
        gain = np.where(np.sign(beta) == direction, gain, 0.0)
    best = np.argmax(gain, axis=1)
    rows = np.arange(left.shape[0])
    return np.sqrt(gain[rows, best]), [names[i] for i in best], beta[rows, best]


def _basis(columns: list[np.ndarray], weight: np.ndarray) -> np.ndarray:
    a = np.stack(columns, axis=1) * weight[:, None]
    q, r = np.linalg.qr(a)
    keep = np.abs(np.diag(r)) > 1e-10 * max(float(np.abs(np.diag(r)).max()), 1e-300)
    return q[:, keep]


def _personal(values: np.ndarray) -> float:
    ref = values[1:]
    sd = float(ref.std(ddof=1))
    return float((values[0] - ref.mean()) / sd) if sd > 0 else 0.0


def decompose(res: dict[str, np.ndarray], sig: Signatures) -> dict[str, dict[str, Any]]:
    """Split the residuals of the run and its twins (rows) by the signatures.

    ``res`` is :func:`scripts.p3_bakeoff.twin_stats.residuals`' output restricted to
    ``sig.names``; row 0 is the run.
    """
    stacked = np.concatenate([res[name] for name in sig.names], axis=1)
    spread = np.nanstd(stacked[1:], axis=0, ddof=1)
    floor = np.nanmedian(spread[spread > 0]) * 0.1 if (spread > 0).any() else 1.0
    weight = 1.0 / np.maximum(np.nan_to_num(spread, nan=np.inf), floor)
    weight = np.where(np.isfinite(weight), weight, 0.0)
    y = np.nan_to_num(stacked) * weight
    nuisance = list(sig.nuisances().values())
    families = sig.families()
    basis = _basis(nuisance, weight)
    left = _project(basis, y)
    out: dict[str, dict[str, Any]] = {}
    first: dict[str, tuple[float, str, np.ndarray]] = {}
    for family, columns in families.items():
        if not columns:
            continue
        gain, who, beta = scan(left, columns, basis, weight, DIRECTION.get(family, 0.0))
        z = _personal(gain)
        reach = max(float(np.linalg.norm(_project(basis, (c * weight)[None, :])))
                    for c in columns.values())  # fmt: skip
        out[family] = {"value": z, "candidate": who[0], "coefficient": float(beta[0]),
                       "root_gain": float(gain[0]), "reach": reach, "target": who[0]}  # fmt: skip
        first[family] = (z, who[0], columns[who[0]])
    if first:
        # two causes at once: condition on the strongest and scan the others again
        lead = max(first, key=lambda k: first[k][0])
        basis2 = _basis([*nuisance, first[lead][2]], weight)
        left2 = _project(basis2, y)
        for family, columns in families.items():
            if family == lead or not columns:
                continue
            gain, who, beta = scan(left2, columns, basis2, weight, DIRECTION.get(family, 0.0))
            out[family]["given"] = {"lead": lead, "value": _personal(gain), "candidate": who[0]}
        # what no signature explains: project out every family's own best candidate too
        best_cols = [families[f][c] for f, (_z, c, _col) in first.items()]
        rest = _project(_basis([*nuisance, *best_cols], weight), y)
        out["structural.sig_leftover"] = {
            "value": _personal(np.sqrt(np.einsum("ij,ij->i", rest, rest))), "target": "remainder",
            "lead": lead}  # fmt: skip
    return out


def scores(run: VisibleRun, backend: Any, k: int = N_TWINS, rtol: float = 1e-2,
           res: dict[str, np.ndarray] | None = None) -> dict[str, dict[str, Any]]:  # fmt: skip
    """The decomposition's statistics for one run (personal z per family)."""
    if res is None:
        res = residuals(run, clone(run, k, rtol, backend=backend))
    k = next(iter(res.values())).shape[0] - 1 if res else k
    names = [name for name in CHANNELS if name in res]
    if not names:
        return {}
    sig = Signatures(run, names, backend, rtol)
    out = decompose({name: res[name] for name in names}, sig)
    for entry in out.values():
        entry["simulations"] = sig.sims + k
        if not math.isfinite(entry["value"]):
            entry["value"] = 0.0
    return out
