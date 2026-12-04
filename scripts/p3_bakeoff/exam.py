"""Scoring side: real digester records as the detectors' visible runs, and injected faults.

Step 4 of the transfer study (the lead's "Go" of 2026-12-04). Two things live here and
neither computes a detector statistic:

* **ingestion**: the Muscatine daily file and the ILRI readings become records in the
  detectors' own contract (the channel names, units and sampling of
  ``scripts/p3_bakeoff/visible.py``), and a window of a record becomes a ``VisibleRun``;
* **injection**: the five faults of ``exam_layout.FAULTS`` applied to a window's record.

The mapping is the one the exam's layout declares (``exam_layout.py``), stated again where
it is applied. Three choices in it are made to keep the real record on the footing the
detectors were built on, not to help them:

* the laboratory channels (alkalinity, VFA) are taken **once a week**, the benchmark's
  tier-B cadence, although Muscatine measured them most days: a statistic that counts
  samples would otherwise sit on another scale than its simulated reference;
* a feed's solids are what its assay says where it has one and the **declared catalogue
  value** of the benchmark's feed of that type where it has none, entered as a constant;
* nothing is flagged: a real record carries no "stuck", "fouled" or "saturated" marks.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

import numpy as np

from scripts.p3_bakeoff import exam_layout as layout
from scripts.p3_bakeoff.visible import Series, VisibleRun

LAB_EVERY = 7
"""Laboratory channels are read on every 7th position of a window (tier B's cadence)."""
LAB_REACH = 3
"""... or, where that day has no result, on the nearest earlier day within this many."""
UNITS = {
    "ph": ("pH", "pH units"),
    "temperature": ("temperature", "K"),
    "gas_flow": ("q_gas_stp_dry", "m3/d at the meter's conditions (reference not stated)"),
    "alkalinity": ("alkalinity_total", "kg CaCO3/m3"),
    "vfa_total": ("vfa_titrimetric", "kg/m3 as reported"),
}
"""Contract sensor -> (channel, unit of the real value)."""
ILRI_GAS_UNIT = "meter counts per reading (the count's unit is not stated)"
LAB = ("alkalinity", "vfa_total")
MUSCATINE_FEEDS = {"thickened_was": "twas", "primary_sludge": "ps",
                   "high_strength_waste": "hsw", "fog": "fog"}  # fmt: skip
"""Contract feed -> the prefix of its fields in ``anchor.ingest_muscatine.DailyRecord``."""
ILRI_FEED = "cattle_slurry"


@dataclass(frozen=True)
class Record:
    """One real digester's whole record on its own time axis (days, or readings)."""

    dataset: str
    name: str
    tier: str
    sensors: dict[str, np.ndarray]
    """Contract sensor -> one value per position, NaN where there is none."""
    feeds: dict[str, np.ndarray]
    """Contract feed -> logged kg wet per position."""
    solids: dict[tuple[str, str], np.ndarray] = field(default_factory=dict)
    """(feed, assay) -> the assayed value per position, NaN where it was not assayed."""
    constant: dict[tuple[str, str], float] = field(default_factory=dict)
    """(feed, assay) -> the declared catalogue value entered where a feed has no assay."""
    units: dict[str, tuple[str, str]] = field(default_factory=dict)

    @property
    def length(self) -> int:
        return next(iter(self.feeds.values())).size


@lru_cache(maxsize=1)
def _catalogue() -> Any:
    from sim.influent import load_feed_fractionation

    return load_feed_fractionation()


def _column(rows: list[Any], name: str) -> np.ndarray:
    return np.array([np.nan if getattr(r, name) is None else getattr(r, name) for r in rows],
                    dtype=float)  # fmt: skip


def muscatine_records() -> dict[str, tuple[Record, list[Any]]]:
    """``M1`` and ``M2`` with the file's dates. Feed and biogas are plant totals in both."""
    from anchor.ingest_muscatine import load_daily

    rows = load_daily()
    cat = _catalogue().feeds
    feeds, solids, constant = {}, {}, {}
    for feed, prefix in MUSCATINE_FEEDS.items():
        volume = np.nan_to_num(_column(rows, f"{prefix}_m3"))
        feeds[feed] = volume * float(cat[feed].density)
        ratio = float(cat[feed].vs_of_ts)
        if hasattr(rows[0], f"{prefix}_vs_kg_kg"):
            vs_wet = _column(rows, f"{prefix}_vs_kg_kg")
            vs_wet = np.where(vs_wet > 0, vs_wet, np.nan)  # a zero is "not measured" here
            solids[(feed, "ts")] = vs_wet / ratio
            solids[(feed, "vs")] = np.where(np.isfinite(vs_wet), ratio, np.nan)
        else:
            constant[(feed, "ts")], constant[(feed, "vs")] = float(cat[feed].ts), ratio
    out = {}
    for k in (1, 2):
        sensors = {
            "ph": _column(rows, f"dig{k}_pH"),
            "temperature": _column(rows, f"dig{k}_T_K"),
            "gas_flow": _column(rows, "biogas_m3_d"),
            "alkalinity": _column(rows, f"dig{k}_alk_kg_caco3_m3"),
            "vfa_total": _column(rows, f"dig{k}_vfa_kg_m3"),
        }
        out[f"M{k}"] = (Record("muscatine", f"M{k}", "B", sensors, feeds, solids, constant,
                               dict(UNITS)), [r.date for r in rows])  # fmt: skip
    return out


def ilri_records() -> dict[str, Record]:
    """The four ILRI digesters on their reading axis.

    Gas flow is the difference of the meter's cumulative count between consecutive
    readings (the first reading has none; a count that went down is not a flow and is
    missing). The feed is the manure; the water added with it carries no solids.
    """
    from anchor.ingest_ilri import load_rows

    cat = _catalogue().feeds[ILRI_FEED]
    by: dict[str, list[Any]] = {}
    for r in load_rows():
        by.setdefault(r.digester, []).append(r)
    out = {}
    for name, rows in by.items():
        count = _column(rows, "gas_meter_reading_count")
        flow = np.full(count.size, np.nan)
        flow[1:] = np.diff(count)
        flow = np.where(flow >= 0, flow, np.nan)
        sensors = {"gas_flow": flow}
        kelvin = _column(rows, "digester_temperature_degC") + 273.15
        if np.isfinite(kelvin).any():
            sensors["temperature"] = kelvin
        units = {"gas_flow": ("q_gas_stp_dry", ILRI_GAS_UNIT), "temperature": UNITS["temperature"]}
        out[name] = Record(
            "ilri", name, "A", sensors,
            {ILRI_FEED: np.nan_to_num(_column(rows, "manure_fed_kg_wet"))},
            constant={(ILRI_FEED, "ts"): float(cat.ts), (ILRI_FEED, "vs"): float(cat.vs_of_ts)},
            units=units)  # fmt: skip
    return out


def _series(name: str, channel: str, unit: str, t: np.ndarray, value: np.ndarray) -> Series:
    missing = ~np.isfinite(value)
    off = np.zeros(t.size, dtype=bool)
    return Series(name=name, channel=channel, unit=unit, t=t, report_t=t.copy(), value=value,
                  raw=value.copy(), missing=missing, flatlined=off, fouled=off.copy(),
                  saturated=off.copy())  # fmt: skip


def _weekly(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Positions 0, 7, 14, ... of a window with the value there or just before it."""
    t, v = [], []
    for day in range(0, values.size, LAB_EVERY):
        back = [d for d in range(day, max(day - LAB_REACH, 0) - 1, -1) if np.isfinite(values[d])]
        t.append(float(day))
        v.append(float(values[back[0]]) if back else np.nan)
    return np.array(t), np.array(v)


def window(record: Record, start: int, length: int) -> VisibleRun:
    """Positions ``start`` to ``start + length - 1`` of a record as a visible run."""
    part = slice(start, start + length)
    days = np.arange(length, dtype=float)
    sensors = {}
    for name, values in record.sensors.items():
        channel, unit = record.units[name]
        if name in LAB:
            t, v = _weekly(values[part])
            sensors[name] = _series(name, channel, unit, t, v)
        else:
            sensors[name] = _series(name, channel, unit, days.copy(), values[part].copy())
    assays = {}
    for (feed, assay), values in record.solids.items():
        v = values[part]
        ok = np.isfinite(v)
        assays[(feed, assay)] = (days[ok], days[ok].copy(), v[ok], "as assayed")
    weekly = np.arange(0.0, length, LAB_EVERY)
    for (feed, assay), value in record.constant.items():
        assays[(feed, assay)] = (weekly, weekly.copy(), np.full(weekly.size, value),
                                 "declared catalogue value")  # fmt: skip
    return VisibleRun(
        plant="B", tier=record.tier, duration_days=float(length - 1), start_doy=1,
        start_weekday=0, sensors=sensors, feed_days=days,
        feed_log={feed: mass[part].copy() for feed, mass in record.feeds.items()},
        assays=assays)  # fmt: skip


# ------------------------------------------------------------------ injected faults


def _with_sensor(run: VisibleRun, name: str, value: np.ndarray) -> VisibleRun:
    s = run.sensors[name]
    moved = dataclasses.replace(s, value=value, raw=value.copy(), missing=~np.isfinite(value))
    return dataclasses.replace(run, sensors={**run.sensors, name: moved})


def ph_drift(run: VisibleRun, onset: int, size: float) -> VisibleRun:
    """The benchmark's pH ramp with its recalibration sawtooth, at ``size`` times its rate."""
    s = run.sensors["ph"]
    rate = layout.FAULTS["ph_drift"]["magnitude"]["rate_ph_per_d"] * size
    since = s.t - np.floor(s.t / layout.RECALIBRATION_D) * layout.RECALIBRATION_D
    elapsed = np.where(s.t >= onset, np.minimum(s.t - onset, since), 0.0)
    return _with_sensor(run, "ph", s.value + rate * elapsed)


def stuck_duration(size: float) -> int:
    return math.ceil(layout.FAULTS["stuck_reading"]["magnitude"]["duration_d"] * size)


def stuck_reading(run: VisibleRun, onset: int, size: float) -> VisibleRun:
    """A reading that stands still: the pH probe, or where there is none the gas count."""
    last = onset + stuck_duration(size)
    if "ph" in run.sensors:
        value = run.sensors["ph"].value.copy()
        for i in range(max(onset, 1), min(last, value.size)):
            value[i] = value[i - 1]
        return _with_sensor(run, "ph", value)
    # a cumulative count that stands still reads no flow, then all of it when it resumes
    value = run.sensors["gas_flow"].value.copy()
    held = float(np.nansum(value[onset:last]))
    value[onset:last] = 0.0
    if last < value.size:
        value[last] = (0.0 if not np.isfinite(value[last]) else value[last]) + held
    return _with_sensor(run, "gas_flow", value)


def gas_meter_scale(run: VisibleRun, onset: int, size: float) -> VisibleRun:
    """The gas flow times ``1 + 0.08 * size`` from the onset."""
    s = run.sensors["gas_flow"]
    factor = 1.0 + layout.FAULTS["gas_meter_scale"]["magnitude"]["excess"] * size
    return _with_sensor(run, "gas_flow", np.where(s.t >= onset, s.value * factor, s.value))


def delivery_deleted(run: VisibleRun, onset: int, size: float) -> VisibleRun:
    """Deliveries of the target feed leave the log from the onset until enough mass is gone.

    "Enough" is ``3 * size`` times the feed's median logged delivery in the window. Whole
    days are removed. If the feed has no delivery from the onset on, nothing changes and
    the caller can tell (the log is the same object's copy, equal to the original).
    """
    feed = "fog" if "fog" in run.feed_log else next(iter(run.feed_log))
    mass = run.feed_log[feed].copy()
    delivered = mass[mass > 0]
    if delivered.size == 0:
        return run
    target = layout.FAULTS["delivery_deleted"]["magnitude"]["median_deliveries"] * size
    target *= float(np.median(delivered))
    removed = 0.0
    for day in range(onset, mass.size):
        if removed >= target:
            break
        removed += float(mass[day])
        mass[day] = 0.0
    return dataclasses.replace(run, feed_log={**run.feed_log, feed: mass})


def feed_relabelled(run: VisibleRun, onset: int, size: float) -> VisibleRun:
    """The fog deliveries logged as high-strength waste for ``60 * size`` days from the onset."""
    days = layout.FAULTS["feed_relabelled"]["magnitude"]["duration_d"] * size
    span = slice(onset, min(onset + math.ceil(days), run.feed_log["fog"].size))
    fog, hsw = run.feed_log["fog"].copy(), run.feed_log["high_strength_waste"].copy()
    hsw[span] += fog[span]
    fog[span] = 0.0
    return dataclasses.replace(run, feed_log={**run.feed_log, "fog": fog,
                                              "high_strength_waste": hsw})  # fmt: skip


INJECT = {"ph_drift": ph_drift, "stuck_reading": stuck_reading,
          "gas_meter_scale": gas_meter_scale, "delivery_deleted": delivery_deleted,
          "feed_relabelled": feed_relabelled}  # fmt: skip


def inject(run: VisibleRun, fault: str, onset: int, size: float) -> VisibleRun:
    """One of the layout's faults applied to a window's record."""
    return INJECT[fault](run, int(onset), float(size))
