"""Diagnoser side: the only door onto a run (CLAUDE.md rule 1).

A diagnoser is handed a :class:`VisibleRun` and nothing else. The loader opens exactly four
observation files and the redacted manifest under ``<run>/``; it has no accessor for
anything else, refuses a directory that is (or is under) a truth store, and keeps no path
on the object it returns. The redacted manifest gives the plant, the tier, the horizon and
the calendar phase; it does **not** give the recalibration cadence, so no method here is
told it (the sawtooth filter searches for it).
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

OBSERVATION_FILES = ("sensors.json", "feed_log.csv", "feed_assays.csv", "operator_notes.json")
"""Everything a diagnoser may read of a run, beside its redacted manifest."""

MANIFEST_FIELDS = ("plant", "tier", "duration_days", "n_days", "start_doy", "start_weekday")
"""The redacted manifest's fields a diagnoser is given (never the run id or the hashes)."""

REFUSED_PARTS = ("truth_store", "index", "scenarios")
"""Path components the loader refuses: the truth tree, the job index, the scenario files."""
REFUSED_FILES = ("parameters.json", "faults.json", "influent.npz", "states.npz")
"""Hidden-truth files; a directory holding one is not a visible run."""


class TruthReach(PermissionError):
    """A diagnoser-side read was pointed at something that is not a visible run."""


@dataclass(frozen=True)
class Series:
    """One sensor's record. ``value`` is NaN where the sample is missing or flagged."""

    name: str
    channel: str
    unit: str
    t: np.ndarray
    """Sample times, d."""
    report_t: np.ndarray
    value: np.ndarray
    raw: np.ndarray
    """As reported (NaN only where missing), flagged samples included."""
    missing: np.ndarray
    flatlined: np.ndarray
    fouled: np.ndarray
    saturated: np.ndarray


@dataclass(frozen=True)
class VisibleRun:
    """What a workflow could read of one run, and nothing that locates it on disk."""

    plant: str
    tier: str
    duration_days: float
    start_doy: int
    start_weekday: int
    sensors: dict[str, Series]
    feed_days: np.ndarray
    feed_log: dict[str, np.ndarray]
    """Feed id -> logged kg wet/d per day."""
    assays: dict[tuple[str, str], tuple[np.ndarray, np.ndarray, np.ndarray, str]]
    """(feed id, assay) -> (sample day, report day, value, unit)."""
    notes: tuple[tuple[int, str], ...] = field(default=())
    served_extensions: tuple[str, ...] | None = None
    """The extensions the fitted model served for this run carries: part of the registry's
    declared model description, attached by whoever stands in for the registry. ``None``
    when nobody said (the plant contract's declared set is then assumed)."""


def _guard(run_dir: Path) -> Path:
    resolved = Path(run_dir).resolve()
    if any(part in REFUSED_PARTS for part in resolved.parts):
        raise TruthReach(f"{resolved} is not a visible run directory")
    if not (resolved / "observations" / "sensors.json").is_file():
        raise TruthReach(f"{resolved} holds no observations")
    if any((resolved / name).exists() for name in REFUSED_FILES):
        raise TruthReach(f"{resolved} carries hidden truth")
    return resolved


def load_run(run_dir: Path) -> VisibleRun:
    """Read one run's visible record.

    Raises:
        TruthReach: If ``run_dir`` is not a visible run directory.
    """
    root = _guard(run_dir)
    obs = root / "observations"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    record = json.loads((obs / "sensors.json").read_text(encoding="utf-8"))
    sensors: dict[str, Series] = {}
    for name, s in record["sensors"].items():
        raw = np.array([np.nan if v is None else v for v in s["value"]], dtype=float)
        flags = {k: np.asarray(s[k], dtype=bool)
                 for k in ("missing", "flatlined", "fouled", "saturated")}  # fmt: skip
        bad = flags["missing"] | flags["flatlined"] | flags["fouled"] | flags["saturated"]
        sensors[name] = Series(
            name=name, channel=s["channel"], unit=s["unit"],
            t=np.asarray(s["sample_t_d"], dtype=float),
            report_t=np.asarray(s["report_t_d"], dtype=float),
            value=np.where(bad, np.nan, raw), raw=raw, **flags,
        )  # fmt: skip
    with (obs / "feed_log.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    days = np.array([float(r["day_d"]) for r in rows])
    suffix = "_kg_wet_per_d"
    feed_log = {
        k[: -len(suffix)]: np.array([float(r[k]) for r in rows])
        for k in rows[0] if k.endswith(suffix)
    }  # fmt: skip
    grouped: dict[tuple[str, str], list[tuple[float, float, float, str]]] = {}
    with (obs / "feed_assays.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["value"] in ("", "nan"):
                continue
            grouped.setdefault((r["feed_id"], r["assay"]), []).append(
                (float(r["sample_day_d"]), float(r["report_day_d"]), float(r["value"]), r["unit"])
            )
    assays = {
        key: (np.array([x[0] for x in v]), np.array([x[1] for x in v]),
              np.array([x[2] for x in v]), v[0][3])
        for key, v in grouped.items()
    }  # fmt: skip
    notes_doc = json.loads((obs / "operator_notes.json").read_text(encoding="utf-8"))
    notes = tuple((int(e["day"]), str(e["text"])) for e in notes_doc.get("entries", []))
    return VisibleRun(
        plant=str(manifest["plant"]), tier=str(manifest["tier"]),
        duration_days=float(manifest["duration_days"]), start_doy=int(manifest["start_doy"]),
        start_weekday=int(manifest["start_weekday"]), sensors=sensors, feed_days=days,
        feed_log=feed_log, assays=assays, notes=notes,
    )  # fmt: skip
