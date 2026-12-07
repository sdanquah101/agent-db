"""The Hellmann lab-reactor tables and the reader of the provider's file.

What is committed, that it is reproducible byte for byte, and that the reader refuses a
file laid out differently from what it expects.
"""

from __future__ import annotations

import gzip
import hashlib
import itertools
import math
from pathlib import Path

import numpy as np
import pytest

from anchor import ingest_hellmann as ih


def _record(n: int = 5) -> ih.Record:
    """A small made-up record with a missing value in every online channel."""
    grid = np.arange(n)
    channels = {c: 0.1 * (k + 1) + grid / 3.0 for k, c in enumerate(ih.ONLINE_CHANNELS)}
    for k, values in enumerate(channels.values()):
        values[k % n] = math.nan
    feedings = (
        ih.Feeding(time_d=0.25, mass_kg=0.2,
                   influent_kg_per_m3={s: i / 7.0 for i, s in enumerate(ih.INFLUENT_STATES)}),
    )  # fmt: skip
    offline = (
        ih.OfflineSample(analyte="acetic_acid_equivalent", time_d=1 / 3, value_kg_per_m3=0.3),
        ih.OfflineSample(analyte="ammonium_nitrogen", time_d=2 / 3, value_kg_per_m3=1.7),
    )
    return ih.Record(ih.OnlineSeries(grid, **channels), feedings, offline)


def _same(a: ih.Record, b: ih.Record) -> bool:
    return (
        np.array_equal(a.online.minute, b.online.minute)
        and all(
            np.array_equal(getattr(a.online, c), getattr(b.online, c), equal_nan=True)
            for c in ih.ONLINE_CHANNELS
        )
        and a.feedings == b.feedings
        and a.offline == b.offline
    )


def _write(record: ih.Record, folder: Path) -> tuple[Path, Path, Path]:
    paths = (folder / "online.csv.gz", folder / "feed.csv", folder / "offline.csv")
    ih.write_derived(record, *paths)
    return paths


def test_tables_read_back_to_the_same_numbers(tmp_path: Path):
    record = _record()
    assert _same(ih.load(*_write(record, tmp_path)), record)
    # the comparison is not vacuous: a changed value, or a missing one filled in, is seen
    changed = _record()
    assert not math.isnan(changed.online.pH[4])
    changed.online.pH[4] += 1e-12
    assert not _same(changed, record)
    filled = _record()
    filled.online.gas_flow_m3_per_d[0] = 0.0
    assert not _same(filled, record)


def _content(path: Path) -> bytes:
    """A table's text; the gzip container is opened, since its bytes depend on the zlib build."""
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


CONTENT_SHA256 = {
    "hellmann-lab-reactor-online.csv.gz": (
        "bbd4dbda81e39f4b6fcb97cc453bf6af5611a5bed9782d61cdc7b7c968982035"
    ),
    "hellmann-lab-reactor-feed.csv": (
        "bf20408bd1aad860dcad10fde8b6e28bc983006cafa0d966f01f62551146caa0"
    ),
    "hellmann-lab-reactor-offline.csv": (
        "60741d8c0b73b8a32d7b02735a2d042833301d51f76f6e856851f20ec610e16f"
    ),
}
"""SHA-256 of each committed table's text, as written from the provider's file on
2026-12-07 (the file's own SHA-256 is in the manifest). CI does not have the provider's
file, so this is what stands between a committed table and an edit made by hand."""


def test_committed_tables_have_not_been_edited():
    for path in (ih.ONLINE_FILE, ih.FEED_FILE, ih.OFFLINE_FILE):
        assert hashlib.sha256(_content(path)).hexdigest() == CONTENT_SHA256[path.name], path.name


def test_committed_tables_are_what_the_writer_produces(tmp_path: Path):
    """Reading the committed tables and writing them again gives the same text."""
    committed = (ih.ONLINE_FILE, ih.FEED_FILE, ih.OFFLINE_FILE)
    for written, original in zip(_write(ih.load(), tmp_path), committed, strict=True):
        assert _content(written) == _content(original), original.name


def test_the_gzip_container_carries_no_timestamp_or_name(tmp_path: Path):
    """What makes the committed archive reproducible on one zlib build: a fixed header."""
    online, _, _ = _write(_record(), tmp_path)
    header = online.read_bytes()[:10]
    assert header[:4] == b"\x1f\x8b\x08\x00", "no optional fields (no stored file name)"
    assert header[4:8] == b"\x00\x00\x00\x00", "modification time is zero"


def test_committed_record_is_what_the_notes_say():
    record = ih.load()
    online = record.online
    assert online.minute.size == 93_600 == 65 * ih.MINUTES_PER_DAY
    assert np.array_equal(online.minute, np.arange(93_600))
    assert online.time_d[-1] == pytest.approx(65.0 - 1 / 1440)
    missing = {c: int(np.isnan(getattr(online, c)).sum()) for c in ih.ONLINE_CHANNELS}
    assert missing == {"gas_flow_m3_per_d": 32_276, "ch4_partial_pressure_bar": 7_231,
                       "co2_partial_pressure_bar": 7_232, "pH": 6_365}  # fmt: skip
    # the units are what the field names say: m3/d of a 15 L reactor, bar, pH
    gas = online.gas_flow_m3_per_d
    assert np.nanmin(gas) >= 0.001 and np.nanmax(gas) < 0.14
    total = online.ch4_partial_pressure_bar + online.co2_partial_pressure_bar
    assert np.nanmin(total) > 0.8 and np.nanmax(total) < 1.05
    assert np.nanmin(online.pH) > 7.0 and np.nanmax(online.pH) < 8.0

    assert len(record.feedings) == 63
    times = [f.time_d for f in record.feedings]
    assert times == sorted(times) and times[0] > 0 and times[-1] < 65
    assert all(0.1 < f.mass_kg < 0.7 for f in record.feedings)
    assert all(tuple(f.influent_kg_per_m3) == ih.INFLUENT_STATES for f in record.feedings)
    # model inputs per substrate batch, not a measurement of each feeding
    assert len({tuple(f.influent_kg_per_m3.values()) for f in record.feedings}) == 10
    varying = [s for s in ih.INFLUENT_STATES
               if len({f.influent_kg_per_m3[s] for f in record.feedings}) > 1]  # fmt: skip
    assert varying == ["S_ac", "S_IN", "X_ch", "X_pr", "X_li"]

    count = {a: sum(s.analyte == a for s in record.offline) for a in ih.ANALYTES}
    assert count == {"acetic_acid_equivalent": 104, "ammonium_nitrogen": 10}
    assert all(0 <= s.time_d < 65 and s.value_kg_per_m3 > 0 for s in record.offline)


def test_phases_cover_the_record_without_gaps():
    spans = list(ih.PHASES.values())
    assert spans[0][0] == ih.T_REF.date()
    assert all(a[1] == b[0] for a, b in itertools.pairwise(spans))
    assert (spans[-1][1] - spans[0][0]).days == 65
    assert ih.GAS_REFERENCE_CONDITIONS_KNOWN is False


# --------------------------------------------------------------------------- #
# The provider's HDF5 file (needs h5py, the ``anchor`` extra)
# --------------------------------------------------------------------------- #


UNITS = {
    "online/time": "d", "online/gasflow": "m^3/d", "online/methane": "bar",
    "online/co2": "bar", "online/ph": "-", "feed/time": "d", "feed/mass": "kg",
    "feed/influent_concentrations": "kg/m^3 (same as corresponding states)",
    "offline/AC/time": "d", "offline/AC/data": "kg/m^3",
    "offline/NH4_N/time": "d", "offline/NH4_N/data": "kg/m^3",
}  # fmt: skip
"""The provider's ``unit`` attributes, written out here and not taken from the module."""
PHASE_DATES = {
    "T_init_start": "2022-06-01T00:00:00", "T_init_end": "2022-06-20T00:00:00",
    "T_auto_start": "2022-06-20T00:00:00", "T_auto_end": "2022-07-15T00:00:00",
    "T_cross_start": "2022-07-15T00:00:00", "T_cross_end": "2022-08-05T00:00:00",
}  # fmt: skip


def _h5(
    path: Path,
    *,
    t_ref: str = "2022-06-01T00:01:00",
    step: float = 1 / 1440,
    states: tuple[str, ...] = ih.INFLUENT_STATES,
    short: str | None = None,
    unit: tuple[str, str] | None = None,
    phase: tuple[str, str] | None = None,
) -> Path:
    """A tiny file in the provider's layout, with made-up numbers and switchable defects.

    ``short`` names a dataset written one value short; ``unit`` and ``phase`` replace one
    unit attribute or one phase date.
    """
    h5py = pytest.importorskip("h5py")
    n = 4

    def length(name: str, full: int) -> int:
        return full - 1 if name == short else full

    with h5py.File(path, "w") as h:
        meta = h.create_group("metadata")
        meta.attrs["T_ref"] = np.array([t_ref], dtype=object)
        for name, value in (PHASE_DATES | dict([phase] if phase else [])).items():
            meta.attrs[name] = np.array([value], dtype=object)
        h["online/time"] = (np.arange(n) * step).reshape(1, n)
        for k, name in enumerate(ih.ONLINE_CHANNELS.values()):
            values = np.full(length(f"online/{name}", n), 0.5 + k)
            values[0] = math.nan
            h[f"online/{name}"] = values.reshape(1, -1)
        h["feed/time"] = np.array([[0.25, 1.25]])
        h["feed/mass"] = np.array([[0.2, 0.3][: length("feed/mass", 2)]])
        h["feed/influent_concentrations"] = np.arange(2.0 * len(states)).reshape(len(states), 2)
        h["feed/influent_concentrations"].attrs["columns"] = np.array(states, dtype=object)
        for group, values in (("AC", [0.2, 0.4]), ("NH4_N", [1.6])):
            h[f"offline/{group}/time"] = np.arange(1.0, 1.0 + len(values)).reshape(1, -1)
            data = values[: length(f"offline/{group}/data", len(values))]
            h[f"offline/{group}/data"] = np.array([data])
        for name, value in (UNITS | dict([unit] if unit else [])).items():
            h[name].attrs["unit"] = value
    return path


def test_reader_parses_the_provider_layout(tmp_path: Path):
    record = ih.read_raw(_h5(tmp_path / "ok.h5"))
    assert np.array_equal(record.online.minute, np.arange(4))
    assert math.isnan(record.online.pH[0]) and record.online.pH[1] == 3.5
    assert record.online.gas_flow_m3_per_d[1] == 0.5
    assert [(f.time_d, f.mass_kg) for f in record.feedings] == [(0.25, 0.2), (1.25, 0.3)]
    assert record.feedings[1].influent_kg_per_m3["S_ch4"] == 3.0  # row 1, column 1 of the block
    assert [(s.analyte, s.time_d, s.value_kg_per_m3) for s in record.offline] == [
        ("acetic_acid_equivalent", 1.0, 0.2),
        ("acetic_acid_equivalent", 2.0, 0.4),
        ("ammonium_nitrogen", 1.0, 1.6),
    ]
    assert _same(ih.load(*_write(record, tmp_path)), record)


@pytest.mark.parametrize(
    ("defect", "message"),
    [
        ({"t_ref": "2022-06-02T00:01:00"}, "reference time"),
        ({"step": 1 / 144}, "1-minute grid"),
        ({"states": (*ih.INFLUENT_STATES[1:], ih.INFLUENT_STATES[0])}, "influent states"),
        ({"short": "online/ph"}, "one value per grid row"),
        ({"short": "feed/mass"}, "one value per feeding"),
        ({"short": "offline/AC/data"}, "one time per value"),
        ({"unit": ("online/gasflow", "l/d")}, "unit of online/gasflow"),
        ({"unit": ("online/methane", "%")}, "unit of online/methane"),
        ({"unit": ("feed/mass", "g")}, "unit of feed/mass"),
        ({"unit": ("offline/NH4_N/data", "g/l")}, "unit of offline/NH4_N/data"),
        ({"phase": ("T_auto_end", "2022-07-16T00:00:00")}, "phase auto_validation"),
        ({"phase": ("T_cross_start", "2022-07-16T00:00:00")}, "phase cross_validation"),
    ],
)
def test_reader_refuses_a_different_layout(tmp_path: Path, defect: dict, message: str):
    with pytest.raises(ValueError, match=message):
        ih.read_raw(_h5(tmp_path / "bad.h5", **defect))


@pytest.mark.skipif(not ih.RAW_FILE.exists(), reason="HDF5 file not present (anchor.fetch)")
def test_committed_tables_equal_the_provider_file():
    pytest.importorskip("h5py")
    assert _same(ih.load(), ih.read_raw())
