"""The Harvard Dataverse reader: unit conversions on a made-up file, facts on the real one.

The dataset's licence (CC BY-NC-ND 4.0) forbids committing any of it, so the conversion
tests run on a file written here with invented numbers in the provider's column layout.
The tests of the real record run when ``python -m anchor.fetch`` has put the files on disk.
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
from pathlib import Path

import pytest

from anchor import ingest_harvard as ih

FULL_COLUMNS = (
    "datetime", "primary_flow_total_mgd", "twas_flow_total_mg", "fog_slurry_flow_total_mg",
    "total_feed_flow_mgd", "primary_TS_pct", "twas_TS_pct", "slurry_TS_pct", "primary_VS_pct",
    "twas_VS_pct", "slurry_VS_pct", "temperature_deg_c", "detention_time_1_dig_in_service_days",
    "biogas_produced_avg_cfday", "methane_produced_avg_cfmin", "ph_su", "alkalinity_mgl",
    "volatile_acids_mgl", "total_solids_pct", "volatile_solids_pct", "daily_ccr_digester",
    "daily_ccr_slurry",
)  # fmt: skip
PILOT_COLUMNS = (
    "datetime", "PD1_ph_su", "PD2_ph_su", "PD1_temperature_degf", "PD2_temperature_degf",
    "PD1_gas_generation_cfday", "PD2_gas_generation_cfday", "PD1_volatile_acids_mgl",
    "PD2_volatile_acids_mgl", "PD1_alkalinity_mgl", "PD2_alkalinity_mgl", "PD1_methane_pct",
    "PD2_methane_pct", "PD1_co2_pct", "PD2_co2_pct", "fog_feed_volume_gal",
    "food_feed_volume_gal", "PS_feed_volume_gal", "TWAS_feed_volume_gal",
    "comments_digester_1_ac", "comments_digester_2_ac",
)  # fmt: skip


def _write(path: Path, columns: tuple[str, ...], rows: list[dict[str, str]]) -> Path:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, restval="NA")
        writer.writeheader()
        writer.writerows(rows)
    return path


def test_full_scale_units_are_converted(tmp_path: Path):
    row = {
        "datetime": "2021-03-12", "primary_flow_total_mgd": "1", "twas_flow_total_mg": "0.5",
        "fog_slurry_flow_total_mg": "0.25", "total_feed_flow_mgd": "1.75",
        "primary_TS_pct": "5", "primary_VS_pct": "80", "temperature_deg_c": "38.8",
        "detention_time_1_dig_in_service_days": "34.5", "biogas_produced_avg_cfday": "1000",
        "methane_produced_avg_cfmin": "1", "ph_su": "7.2", "alkalinity_mgl": "4000",
        "volatile_acids_mgl": "50", "total_solids_pct": "2.5", "volatile_solids_pct": "70",
        "daily_ccr_digester": "300", "daily_ccr_slurry": "150",
    }  # fmt: skip
    (day,) = ih.load_full_scale(_write(tmp_path / "full.csv", FULL_COLUMNS, [row]))
    assert day.date == dt.date(2021, 3, 12)
    assert day.primary_sludge_m3_d == pytest.approx(3785.41)  # one million US gallons
    assert day.twas_m3_d == pytest.approx(1892.705)
    assert day.fog_slurry_m3_d == pytest.approx(946.3525)
    assert day.total_feed_m3_d == pytest.approx(6624.4675)
    assert day.primary_ts_kg_kg == pytest.approx(0.05)
    assert day.primary_vs_kg_per_kg_ts == pytest.approx(0.80)
    assert day.temperature_K == pytest.approx(311.95)
    assert day.detention_time_d == 34.5
    assert day.biogas_m3_d == pytest.approx(28.3168)  # 1000 cubic feet
    assert day.gas_labelled_methane_m3_d == pytest.approx(0.0283168 * 1440)  # 1 cf/min
    assert day.gas_reference_conditions_known is False
    assert day.pH == 7.2
    assert day.alkalinity_kg_m3 == pytest.approx(4.0)
    assert day.volatile_acids_kg_m3 == pytest.approx(0.05)
    assert day.digester_ts_kg_kg == pytest.approx(0.025)
    assert day.digester_vs_kg_per_kg_ts == pytest.approx(0.70)
    assert (day.ccr_digester_as_reported, day.ccr_slurry_as_reported) == (300.0, 150.0)
    # the columns the row left out were written as NA
    assert day.twas_ts_kg_kg is None and day.slurry_vs_kg_per_kg_ts is None


def test_missing_values_stay_missing(tmp_path: Path):
    path = _write(tmp_path / "full.csv", FULL_COLUMNS, [{"datetime": "2021-03-13"}])
    (day,) = ih.load_full_scale(path)
    values = day.model_dump(exclude={"date", "gas_reference_conditions_known"})
    assert set(values.values()) == {None}


def test_pilot_units_are_converted(tmp_path: Path):
    row = {
        "datetime": "2019-10-26", "PD1_ph_su": "7.4", "PD2_ph_su": "7.3",
        "PD1_temperature_degf": "98.6", "PD2_temperature_degf": "32",
        "PD1_gas_generation_cfday": "100", "PD1_volatile_acids_mgl": "250",
        "PD2_alkalinity_mgl": "3000", "PD1_methane_pct": "62", "PD1_co2_pct": "38",
        "fog_feed_volume_gal": "10", "PS_feed_volume_gal": "8",
        "comments_digester_2_ac": "counter o/s",
    }  # fmt: skip
    (day,) = ih.load_pilot(_write(tmp_path / "pilot.csv", PILOT_COLUMNS, [row]))
    assert (day.pd1_pH, day.pd2_pH) == (7.4, 7.3)
    assert day.pd1_T_K == pytest.approx(310.15)
    assert day.pd2_T_K == pytest.approx(273.15)
    assert day.pd1_gas_m3_d == pytest.approx(2.83168)
    assert day.pd2_gas_m3_d is None
    assert day.pd1_volatile_acids_kg_m3 == pytest.approx(0.25)
    assert day.pd2_alkalinity_kg_m3 == pytest.approx(3.0)
    assert day.pd1_ch4_fraction == pytest.approx(0.62)
    assert day.pd1_co2_fraction == pytest.approx(0.38)
    assert day.fog_fed_m3 == pytest.approx(0.0378541)
    assert day.primary_sludge_fed_m3 == pytest.approx(0.03028328)
    assert day.food_waste_fed_m3 is None
    assert (day.pd1_comment, day.pd2_comment) == (None, "counter o/s")


@pytest.mark.parametrize("dropped", ["ph_su", "biogas_produced_avg_cfday", "datetime"])
def test_a_missing_column_is_an_error_not_a_silent_gap(tmp_path: Path, dropped: str):
    columns = tuple(c for c in FULL_COLUMNS if c != dropped)
    row = {c: "2021-03-12" if c == "datetime" else "1" for c in columns}
    path = _write(tmp_path / "full.csv", columns, [row])
    with pytest.raises(KeyError, match=dropped):
        ih.load_full_scale(path)


# --------------------------------------------------------------------------- #
# The real record, when it has been fetched
# --------------------------------------------------------------------------- #

fetched = pytest.mark.skipif(
    not (ih.FULL_SCALE_FILE.exists() and ih.PILOT_FILE.exists()),
    reason="Harvard files not present (python -m anchor.fetch)",
)


@fetched
def test_full_scale_record_is_what_the_notes_say():
    days = ih.load_full_scale()
    assert len(days) == 326
    assert (days[0].date, days[-1].date) == (dt.date(2021, 3, 12), dt.date(2022, 1, 31))
    assert all((b.date - a.date).days == 1 for a, b in itertools.pairwise(days))

    def present(field: str) -> int:
        return sum(getattr(d, field) is not None for d in days)

    assert present("biogas_m3_d") == 318
    assert present("pH") == 67
    assert present("volatile_acids_kg_m3") == 213
    assert present("alkalinity_kg_m3") == 129
    # volatile solids are read as a fraction of total solids: never below the stream's TS
    for stream in ("primary", "twas", "slurry"):
        for d in days:
            ts, vs = getattr(d, f"{stream}_ts_kg_kg"), getattr(d, f"{stream}_vs_kg_per_kg_ts")
            assert ts is None or vs is None or vs > ts
    # the three feed streams add up to the reported total (to the file's rounding)
    for d in days:
        if d.total_feed_m3_d is not None:
            parts = d.primary_sludge_m3_d + d.twas_m3_d + d.fog_slurry_m3_d
            assert parts == pytest.approx(d.total_feed_m3_d, abs=20.0)


@fetched
def test_the_methane_label_cannot_be_trusted():
    """The reason the column is not exposed as methane: it exceeds biogas from July 2021."""
    days = [d for d in ih.load_full_scale() if d.biogas_m3_d and d.gas_labelled_methane_m3_d]
    above = [d.date for d in days if d.gas_labelled_methane_m3_d > d.biogas_m3_d]
    assert (len(above), len(days)) == (208, 318)
    switch = dt.date(2021, 7, 1)
    assert sum(date < switch for date in above) == 4
    assert sum(d.date >= switch for d in days) - sum(date >= switch for date in above) == 3


@fetched
def test_pilot_record_is_what_the_notes_say():
    days = ih.load_pilot()
    assert len(days) == 309
    assert (days[0].date, days[-1].date) == (dt.date(2019, 10, 17), dt.date(2020, 8, 31))
    assert all(d.pd1_pH is not None and d.pd2_pH is not None for d in days)
    assert sum(d.pd1_gas_m3_d is not None for d in days) == 296
    assert sum(d.pd1_comment is not None for d in days) == 6
    both = [d.pd1_ch4_fraction + d.pd1_co2_fraction for d in days
            if d.pd1_ch4_fraction is not None and d.pd1_co2_fraction is not None]  # fmt: skip
    assert both and all(0.97 <= total <= 1.0 + 1e-9 for total in both)
