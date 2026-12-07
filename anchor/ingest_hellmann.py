"""Ingest the Hellmann et al. lab-reactor file into unit-explicit tables.

The file (``anchor/raw/zenodo-23730272-hellmann-lab-reactor/data_repo.h5``, CC BY 4.0; see
``anchor/MANIFEST.json`` and ``docs/anchor_datasets.md`` section 3.7) is 65 days of one 15 L
reactor fed maize silage and cattle manure once a day: four online channels on a 1-minute
grid, two offline analytes, and a feed log that gives, for every feeding, its mass and the
influent concentrations the providers derived from their substrate characterisation. It
is the only open record found with all three on the same reactor.

Raw files are never edited (``anchor/README.md``); this module only reads. What it writes
are three small tables under ``anchor/derived/``, committed with their attribution, so the
rest of the repository, and a fresh clone without the HDF5 file or a reader for it, can
use the record. Every value is the provider's, written with ``repr`` so that reading the
tables back gives the same floating-point numbers.

Five things about the record, stated rather than repaired (CLAUDE.md rule 6):

* **The gas reference conditions are named but not given.** The file calls the gas flow
  "dry biogas production at norm conditions" and the two partial pressures "at norm
  conditions"; it states no temperature or pressure, and neither does the associated
  preprint as far as it was read. The unit is kept and :data:`GAS_REFERENCE_CONDITIONS_KNOWN`
  is ``False``. Nothing here converts a partial pressure into a fraction.
* **The basis of the feed mass is not stated** (the file says "mass of individual
  feedings", in kg). It is kept as recorded.
* **The influent concentrations are model inputs, not per-feeding measurements.** The
  file calls them "influent concentrations of ADM1-R3-core, resulting after mixing
  individual substrates". The 63 feedings hold 10 distinct compositions; nine of the 14
  states are zero throughout and only S_ac, S_IN, X_ch, X_pr and X_li vary.
* **The series are preprocessed by the provider** (outlier removal and missing-data
  handling, by the file's own description). A missing online value means "no sensor data
  recorded" in the provider's words; the gas flow is missing on about a third of the
  minutes.
* **The offline acid value is not acetic acid alone**: it is an effective concentration,
  the mole-based sum of acetic, propionic, butyric and valeric acid expressed as acetic
  acid.

Reading the HDF5 file needs ``h5py`` (the ``anchor`` extra of ``pyproject.toml``); reading
the derived tables needs nothing beyond NumPy.
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import io
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ANALYTES",
    "FEED_FILE",
    "GAS_REFERENCE_CONDITIONS_KNOWN",
    "INFLUENT_STATES",
    "MINUTES_PER_DAY",
    "OFFLINE_FILE",
    "ONLINE_CHANNELS",
    "ONLINE_FILE",
    "PHASES",
    "RAW_FILE",
    "T_REF",
    "Feeding",
    "OfflineSample",
    "OnlineSeries",
    "Record",
    "load",
    "read_raw",
    "write_derived",
]

HERE = Path(__file__).resolve().parent
RAW_FILE = HERE / "raw" / "zenodo-23730272-hellmann-lab-reactor" / "data_repo.h5"
ONLINE_FILE = HERE / "derived" / "hellmann-lab-reactor-online.csv.gz"
FEED_FILE = HERE / "derived" / "hellmann-lab-reactor-feed.csv"
OFFLINE_FILE = HERE / "derived" / "hellmann-lab-reactor-offline.csv"

MINUTES_PER_DAY = 1440
T_REF = dt.datetime(2022, 6, 1, 0, 1)
"""The file's reference time, Central European Summer Time; every time is days after it."""
PHASES = {
    "initialisation": (dt.date(2022, 6, 1), dt.date(2022, 6, 20)),
    "auto_validation": (dt.date(2022, 6, 20), dt.date(2022, 7, 15)),
    "cross_validation": (dt.date(2022, 7, 15), dt.date(2022, 8, 5)),
}
"""The provider's three phases as (start, end) dates, taken from the file's metadata."""
GAS_REFERENCE_CONDITIONS_KNOWN = False
"""False: "norm conditions" is named by the provider without a temperature or pressure."""

ONLINE_CHANNELS = {
    "gas_flow_m3_per_d": "gasflow",
    "ch4_partial_pressure_bar": "methane",
    "co2_partial_pressure_bar": "co2",
    "pH": "ph",
}
"""Column of the derived online table -> dataset name under ``online/`` in the file."""
ANALYTES = {
    "acetic_acid_equivalent": "AC",
    "ammonium_nitrogen": "NH4_N",
}
"""Analyte name in the derived offline table -> group name under ``offline/`` in the file."""
_PHASE_ATTRIBUTES = {"initialisation": "init", "auto_validation": "auto",
                     "cross_validation": "cross"}  # fmt: skip
"""Phase name here -> the middle of the file's ``T_<name>_start`` / ``_end`` attributes."""
_UNITS = {
    "online/time": "d",
    "online/gasflow": "m^3/d",
    "online/methane": "bar",
    "online/co2": "bar",
    "online/ph": "-",
    "feed/time": "d",
    "feed/mass": "kg",
    "feed/influent_concentrations": "kg/m^3 (same as corresponding states)",
    "offline/AC/time": "d",
    "offline/AC/data": "kg/m^3",
    "offline/NH4_N/time": "d",
    "offline/NH4_N/data": "kg/m^3",
}
"""The ``unit`` attribute of every dataset read: the field names here depend on them."""
INFLUENT_STATES = ("S_ac", "S_ch4", "S_IC", "S_IN", "X_ch", "X_pr", "X_li", "X_bac", "X_ac",
                   "S_ac-", "S_hco3-", "S_nh3", "S_ch4_gas", "S_co2_gas")  # fmt: skip
"""The 14 ADM1-R3 states the file gives an influent concentration for, in the file's order."""


class Feeding(BaseModel):
    """One feeding: when, how much, and the concentrations of what was fed."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    time_d: float = Field(description="Time of the feeding, d after T_REF")
    mass_kg: float = Field(description="Mass fed, kg; the basis (fresh matter?) is not stated")
    influent_kg_per_m3: dict[str, float] = Field(
        description="Influent concentration of each ADM1-R3 state, kg/m3, provider-derived"
    )


class OfflineSample(BaseModel):
    """One laboratory sample of the reactor liquid."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    analyte: str = Field(description="acetic_acid_equivalent or ammonium_nitrogen")
    time_d: float = Field(description="Time the sample was drawn, d after T_REF")
    value_kg_per_m3: float = Field(description="Mass concentration, kg/m3")


@dataclass(frozen=True)
class OnlineSeries:
    """The four online channels on the provider's 1-minute grid; missing values are NaN."""

    minute: np.ndarray
    """Minutes after T_REF, 0, 1, 2, ...; the time in days is ``minute / 1440``."""
    gas_flow_m3_per_d: np.ndarray
    """Dry biogas production, m3/d "at norm conditions" (temperature, pressure not stated)."""
    ch4_partial_pressure_bar: np.ndarray
    co2_partial_pressure_bar: np.ndarray
    pH: np.ndarray

    @property
    def time_d(self) -> np.ndarray:
        """Time of each row, d after T_REF."""
        return self.minute / MINUTES_PER_DAY


@dataclass(frozen=True)
class Record:
    """Everything the file holds: the online series, the feed log and the offline samples."""

    online: OnlineSeries
    feedings: tuple[Feeding, ...]
    offline: tuple[OfflineSample, ...]


def read_raw(path: Path = RAW_FILE) -> Record:
    """Read the provider's HDF5 file. Needs ``h5py``.

    Raises:
        ValueError: if the file is not laid out as this module expects: the online time
            is not the 1-minute grid starting at zero, the reference time differs from
            :data:`T_REF`, the phases differ from :data:`PHASES`, a dataset's ``unit``
            attribute is not the unit this module's field names state, the influent
            states are not :data:`INFLUENT_STATES`, or two arrays that belong together
            differ in length.
    """
    import h5py

    with h5py.File(path, "r") as h:
        reference = _text(h["metadata"].attrs["T_ref"])
        if dt.datetime.fromisoformat(reference) != T_REF:
            raise ValueError(f"reference time is {reference}, expected {T_REF.isoformat()}")
        for phase, attribute in _PHASE_ATTRIBUTES.items():
            span = tuple(
                dt.datetime.fromisoformat(_text(h["metadata"].attrs[f"T_{attribute}_{end}"])).date()
                for end in ("start", "end")
            )
            if span != PHASES[phase]:
                raise ValueError(f"phase {phase} is {span}, expected {PHASES[phase]}")
        for name, unit in _UNITS.items():
            found = _text(h[name].attrs["unit"])
            if found != unit:
                raise ValueError(f"unit of {name} is {found!r}, expected {unit!r}")
        time = np.asarray(h["online/time"], dtype=float).ravel()
        minute = np.arange(time.size)
        if not np.allclose(time, minute / MINUTES_PER_DAY, rtol=0.0, atol=1e-9):
            raise ValueError("online/time is not a 1-minute grid starting at zero")
        channels = {
            column: np.asarray(h[f"online/{name}"], dtype=float).ravel()
            for column, name in ONLINE_CHANNELS.items()
        }
        if any(values.size != time.size for values in channels.values()):
            raise ValueError("an online channel does not have one value per grid row")
        states = tuple(_text(s) for s in h["feed/influent_concentrations"].attrs["columns"])
        if states != INFLUENT_STATES:
            raise ValueError(f"influent states are {states}, expected {INFLUENT_STATES}")
        feed_time = np.asarray(h["feed/time"], dtype=float).ravel()
        feed_mass = np.asarray(h["feed/mass"], dtype=float).ravel()
        influent = np.asarray(h["feed/influent_concentrations"], dtype=float)
        if feed_mass.size != feed_time.size:
            raise ValueError("feed/mass does not have one value per feeding")
        if influent.shape != (len(INFLUENT_STATES), feed_time.size):
            raise ValueError(f"influent concentrations have shape {influent.shape}")
        feedings = tuple(
            Feeding(
                time_d=float(feed_time[j]),
                mass_kg=float(feed_mass[j]),
                influent_kg_per_m3={
                    s: float(influent[i, j]) for i, s in enumerate(INFLUENT_STATES)
                },
            )
            for j in range(feed_time.size)
        )
        offline: list[OfflineSample] = []
        for analyte, group in ANALYTES.items():
            when = np.asarray(h[f"offline/{group}/time"], dtype=float).ravel()
            value = np.asarray(h[f"offline/{group}/data"], dtype=float).ravel()
            if when.size != value.size:
                raise ValueError(f"offline/{group} does not have one time per value")
            offline += [
                OfflineSample(analyte=analyte, time_d=float(t), value_kg_per_m3=float(v))
                for t, v in zip(when, value, strict=True)
            ]
    return Record(OnlineSeries(minute, **channels), feedings, tuple(offline))


def _text(value: object) -> str:
    """An HDF5 string attribute as ``str`` (they arrive as one-element arrays or bytes)."""
    while isinstance(value, np.ndarray):
        value = value.ravel()[0]
    return value.decode("utf-8") if isinstance(value, bytes) else str(value)


def _cell(value: float) -> str:
    """A float as text that reads back to the same float; a missing value as nothing."""
    return "" if math.isnan(value) else repr(float(value))


def write_derived(
    record: Record,
    online: Path = ONLINE_FILE,
    feed: Path = FEED_FILE,
    offline: Path = OFFLINE_FILE,
) -> None:
    """Write the three derived tables (the committed artefacts)."""
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(["minute", *ONLINE_CHANNELS])
    series = [getattr(record.online, column) for column in ONLINE_CHANNELS]
    for i, minute in enumerate(record.online.minute):
        writer.writerow([int(minute), *(_cell(values[i]) for values in series)])
    # mtime=0 and no stored name, so the bytes of the committed file are reproducible
    with online.open("wb") as fh, gzip.GzipFile("", "wb", 9, fh, mtime=0) as packed:
        packed.write(text.getvalue().encode("utf-8"))

    with feed.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["time_d", "mass_kg", *(f"{s}_kg_per_m3" for s in INFLUENT_STATES)])
        for f in record.feedings:
            concentrations = (repr(f.influent_kg_per_m3[s]) for s in INFLUENT_STATES)
            writer.writerow([repr(f.time_d), repr(f.mass_kg), *concentrations])

    with offline.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["analyte", "time_d", "value_kg_per_m3"])
        for s in record.offline:
            writer.writerow([s.analyte, repr(s.time_d), repr(s.value_kg_per_m3)])


def load(
    online: Path = ONLINE_FILE, feed: Path = FEED_FILE, offline: Path = OFFLINE_FILE
) -> Record:
    """Read the derived tables back; needs neither the HDF5 file nor ``h5py``."""
    with gzip.open(online, "rt", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    channels = {
        column: np.array([float(r[column]) if r[column] else math.nan for r in rows])
        for column in ONLINE_CHANNELS
    }
    series = OnlineSeries(np.array([int(r["minute"]) for r in rows]), **channels)
    with feed.open(encoding="utf-8", newline="") as fh:
        feedings = tuple(
            Feeding(
                time_d=float(r["time_d"]),
                mass_kg=float(r["mass_kg"]),
                influent_kg_per_m3={s: float(r[f"{s}_kg_per_m3"]) for s in INFLUENT_STATES},
            )
            for r in csv.DictReader(fh)
        )
    with offline.open(encoding="utf-8", newline="") as fh:
        samples = tuple(
            OfflineSample(
                analyte=r["analyte"],
                time_d=float(r["time_d"]),
                value_kg_per_m3=float(r["value_kg_per_m3"]),
            )
            for r in csv.DictReader(fh)
        )
    return Record(series, feedings, samples)


if __name__ == "__main__":
    write_derived(read_raw())
    print(f"wrote {ONLINE_FILE.name}, {FEED_FILE.name}, {OFFLINE_FILE.name}")
