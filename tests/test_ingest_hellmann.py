"""The Hellmann lab-reactor tables and the reader of the provider's file.

What is committed, that it is reproducible byte for byte, and that the reader refuses a
file laid out differently from what it expects.
"""

from __future__ import annotations

import datetime as dt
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


def test_committed_tables_are_what_the_writer_produces(tmp_path: Path):
    """Byte for byte: nobody edited a committed table by hand, and the gzip is reproducible."""
    committed = (ih.ONLINE_FILE, ih.FEED_FILE, ih.OFFLINE_FILE)
    for written, original in zip(_write(ih.load(), tmp_path), committed, strict=True):
        assert written.read_bytes() == original.read_bytes(), original.name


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


def _h5(
    path: Path,
    *,
    t_ref: str = "2022-06-01T00:01:00",
    step: float = 1 / 1440,
    states: tuple[str, ...] = ih.INFLUENT_STATES,
    short: str | None = None,
) -> Path:
    """A tiny file in the provider's layout, with made-up numbers and switchable defects."""
    h5py = pytest.importorskip("h5py")
    n = 4
    with h5py.File(path, "w") as h:
        h.create_group("metadata").attrs["T_ref"] = np.array([t_ref], dtype=object)
        h["online/time"] = (np.arange(n) * step).reshape(1, n)
        for k, name in enumerate(ih.ONLINE_CHANNELS.values()):
            values = np.full(n - 1 if name == short else n, 0.5 + k)
            values[0] = math.nan
            h[f"online/{name}"] = values.reshape(1, -1)
        h["feed/time"] = np.array([[0.25, 1.25]])
        h["feed/mass"] = np.array([[0.2, 0.3]])
        h["feed/influent_concentrations"] = np.arange(2.0 * len(states)).reshape(len(states), 2)
        h["feed/influent_concentrations"].attrs["columns"] = np.array(states, dtype=object)
        for group, values in (("AC", [0.2, 0.4]), ("NH4_N", [1.6])):
            h[f"offline/{group}/time"] = np.arange(1.0, 1.0 + len(values)).reshape(1, -1)
            h[f"offline/{group}/data"] = np.array([values])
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
        ({"short": "ph"}, "one value per grid row"),
    ],
)
def test_reader_refuses_a_different_layout(tmp_path: Path, defect: dict, message: str):
    with pytest.raises(ValueError, match=message):
        ih.read_raw(_h5(tmp_path / "bad.h5", **defect))


@pytest.mark.skipif(not ih.RAW_FILE.exists(), reason="HDF5 file not present (anchor.fetch)")
def test_committed_tables_equal_the_provider_file():
    pytest.importorskip("h5py")
    raw = ih.read_raw()
    assert _same(ih.load(), raw)
    assert dt.datetime.fromisoformat("2022-06-01T00:01:00") == ih.T_REF
