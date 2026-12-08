"""The Harvard Dataverse reader: every mapping on made-up files, facts on the real one.

The dataset's licence (CC BY-NC-ND 4.0) forbids committing any of it, so the mapping
tests run on files written here in the provider's column layout. Every number and every
comment in them is invented. The tests of the real record run only where ``python -m
anchor.fetch`` has put the files on disk; CI does not fetch, so there they skip.
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
from pathlib import Path

import pytest

from anchor import ingest_harvard as ih

MG = 3785.41  # m3 in a million US gallons
GAL = 0.00378541
CF = 0.0283168

# field -> (provider column, invented cell, expected value). Every cell is different, so a
# field read from the wrong column cannot give the expected value.
FULL = {
    "primary_sludge_m3_d": ("primary_flow_total_mgd", "0.031", 0.031 * MG),
    "twas_m3_d": ("twas_flow_total_mg", "0.017", 0.017 * MG),
    "fog_slurry_m3_d": ("fog_slurry_flow_total_mg", "0.023", 0.023 * MG),
    "total_feed_m3_d": ("total_feed_flow_mgd", "0.071", 0.071 * MG),
    "waste_provider_1_m3_d": ("waste_provider_daily_fw_total_1_mgd", "0.0041", 0.0041 * MG),
    "waste_provider_2_m3_d": ("waste_provider_daily_fw_total_2_mgd", "0.0093", 0.0093 * MG),
    "primary_ts_kg_kg": ("primary_TS_pct", "5.1", 0.051),
    "twas_ts_kg_kg": ("twas_TS_pct", "6.2", 0.062),
    "slurry_ts_kg_kg": ("slurry_TS_pct", "7.3", 0.073),
    "primary_vs_kg_per_kg_ts": ("primary_VS_pct", "81", 0.81),
    "twas_vs_kg_per_kg_ts": ("twas_VS_pct", "82", 0.82),
    "slurry_vs_kg_per_kg_ts": ("slurry_VS_pct", "93", 0.93),
    "temperature_K": ("temperature_deg_c", "38.8", 311.95),
    "detention_time_d": ("detention_time_1_dig_in_service_days", "34.5", 34.5),
    "biogas_m3_d": ("biogas_produced_avg_cfday", "1000", 1000 * CF),
    "gas_labelled_methane_m3_d": ("methane_produced_avg_cfmin", "2", 2 * 1440 * CF),
    "pH": ("ph_su", "7.21", 7.21),
    "alkalinity_kg_m3": ("alkalinity_mgl", "4100", 4.1),
    "volatile_acids_kg_m3": ("volatile_acids_mgl", "55", 0.055),
    "digester_ts_kg_kg": ("total_solids_pct", "2.4", 0.024),
    "digester_vs_kg_per_kg_ts": ("volatile_solids_pct", "71", 0.71),
    "ccr_digester_as_reported": ("daily_ccr_digester", "301", 301.0),
    "ccr_slurry_as_reported": ("daily_ccr_slurry", "152", 152.0),
}
PILOT = {
    "pd1_pH": ("PD1_ph_su", "7.41", 7.41),
    "pd2_pH": ("PD2_ph_su", "7.32", 7.32),
    "pd1_T_K": ("PD1_temperature_degf", "98.6", 310.15),
    "pd2_T_K": ("PD2_temperature_degf", "32", 273.15),
    "pd1_gas_m3_d": ("PD1_gas_generation_cfday", "100", 100 * CF),
    "pd2_gas_m3_d": ("PD2_gas_generation_cfday", "110", 110 * CF),
    "pd1_volatile_acids_kg_m3": ("PD1_volatile_acids_mgl", "250", 0.25),
    "pd2_volatile_acids_kg_m3": ("PD2_volatile_acids_mgl", "260", 0.26),
    "pd1_ch4_fraction": ("PD1_methane_pct", "62", 0.62),
    "pd2_ch4_fraction": ("PD2_methane_pct", "63", 0.63),
    "pd1_co2_fraction": ("PD1_co2_pct", "38", 0.38),
    "pd2_co2_fraction": ("PD2_co2_pct", "37", 0.37),
    "fog_fed_m3": ("fog_feed_volume_gal", "10", 10 * GAL),
    "food_waste_fed_m3": ("food_feed_volume_gal", "0.7", 0.7 * GAL),
    "primary_sludge_fed_m3": ("PS_feed_volume_gal", "8", 8 * GAL),
    "twas_fed_m3": ("TWAS_feed_volume_gal", "5", 5 * GAL),
    "pd1_comment": ("comments_digester_1_ac", "invented note one", "invented note one"),
    "pd2_comment": ("comments_digester_2_ac", "invented note two", "invented note two"),
}
FLAGS = {"date", "gas_reference_conditions_known"}


def _write(path: Path, table: dict, date: str, *, blank: str | None = None,
           drop: str | None = None) -> Path:  # fmt: skip
    """One row in the provider's layout; ``blank`` writes every data cell as that marker."""
    columns = ["datetime", *(column for column, _, _ in table.values())]
    row = {"datetime": date} | {c: (v if blank is None else blank) for c, v, _ in table.values()}
    columns = [c for c in columns if c != drop]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerow(row)
    return path


@pytest.mark.parametrize(
    ("table", "model", "load", "date"),
    [(FULL, ih.FullScaleDay, ih.load_full_scale, "2021-03-12"),
     (PILOT, ih.PilotDay, ih.load_pilot, "2019-10-26")],
    ids=["full-scale", "pilot"],
)  # fmt: skip
class TestMappings:
    def test_the_table_covers_every_field(self, table, model, load, date):
        assert set(table) == set(model.model_fields) - FLAGS
        cells = [cell for _, cell, _ in table.values()]
        assert len(set(cells)) == len(cells), "two columns share a cell: a swap could hide"

    def test_every_field_is_read_from_its_column_in_its_unit(
        self, tmp_path, table, model, load, date
    ):
        (day,) = load(_write(tmp_path / "file.csv", table, date))
        assert day.date == dt.date.fromisoformat(date)
        assert day.gas_reference_conditions_known is False
        for field, (column, _, expected) in table.items():
            got = getattr(day, field)
            if isinstance(expected, str):
                assert got == expected, (field, column)
            else:
                assert got == pytest.approx(expected, rel=1e-9), (field, column)

    @pytest.mark.parametrize("marker", ["NA", "", "NaN", "  NA "])
    def test_a_missing_cell_stays_missing(self, tmp_path, table, model, load, date, marker):
        (day,) = load(_write(tmp_path / "file.csv", table, date, blank=marker))
        assert set(day.model_dump(exclude=FLAGS).values()) == {None}

    def test_a_missing_column_is_an_error_not_a_silent_gap(
        self, tmp_path, table, model, load, date
    ):
        for column in ["datetime", *(column for column, _, _ in table.values())]:
            with pytest.raises(KeyError, match=column):
                load(_write(tmp_path / "file.csv", table, date, drop=column))


def test_pilot_alkalinity_is_not_exposed():
    """The pilot's digester-1 alkalinity column holds another quantity in 2019."""
    assert not [f for f in ih.PilotDay.model_fields if "alk" in f]


# --------------------------------------------------------------------------- #
# The real record, where it has been fetched (never in CI)
# --------------------------------------------------------------------------- #

fetched = pytest.mark.skipif(
    not (ih.FULL_SCALE_FILE.exists() and ih.PILOT_FILE.exists()),
    reason="Harvard files not present (python -m anchor.fetch)",
)
SWITCH = dt.date(2021, 7, 1)


@fetched
def test_full_scale_record_is_what_the_notes_say():
    days = ih.load_full_scale()
    assert len(days) == 326
    assert (days[0].date, days[-1].date) == (dt.date(2021, 3, 12), dt.date(2022, 1, 31))
    assert all((b.date - a.date).days == 1 for a, b in itertools.pairwise(days))

    present = {f: sum(getattr(d, f) is not None for d in days) for f in FULL}
    assert present["biogas_m3_d"] == 318
    assert present["pH"] == 67
    assert present["volatile_acids_kg_m3"] == 213
    assert present["alkalinity_kg_m3"] == 129
    assert (present["waste_provider_1_m3_d"], present["waste_provider_2_m3_d"]) == (208, 45)
    # volatile solids are read as a fraction of total solids: never below the stream's TS
    for stream in ("primary", "twas", "slurry"):
        for d in days:
            ts, vs = getattr(d, f"{stream}_ts_kg_kg"), getattr(d, f"{stream}_vs_kg_per_kg_ts")
            assert ts is None or vs is None or vs > ts


@fetched
def test_the_total_feed_flow_is_the_three_streams_except_on_four_days():
    """On four days the total also holds a waste-provider delivery; on the others it does not."""
    apart = []
    for d in ih.load_full_scale():
        if d.total_feed_m3_d is None:
            continue
        gap = d.total_feed_m3_d - (d.primary_sludge_m3_d + d.twas_m3_d + d.fog_slurry_m3_d)
        if abs(gap) > 1.0:  # m3/d; the file's rounding leaves under 0.5
            apart.append((d.date, gap, d.waste_provider_1_m3_d))
    assert [date for date, _, _ in apart] == [
        dt.date(2021, 7, 27), dt.date(2021, 7, 30), dt.date(2021, 9, 1), dt.date(2021, 9, 3)
    ]  # fmt: skip
    assert all(gap == pytest.approx(delivery, abs=0.2) for _, gap, delivery in apart)


@fetched
def test_the_two_gas_columns_contradict_each_other_from_july_2021():
    """Why neither column is exposed as methane, and why the gas series is not one series."""
    days = [d for d in ih.load_full_scale() if d.biogas_m3_d and d.gas_labelled_methane_m3_d]
    ratio = {d.date: d.gas_labelled_methane_m3_d / d.biogas_m3_d for d in days}
    before = [r for date, r in ratio.items() if date < SWITCH]
    after = [r for date, r in ratio.items() if date >= SWITCH]
    assert (len(before), sum(r > 1 for r in before)) == (111, 4)
    assert (len(after), sum(r > 1 for r in after)) == (207, 204)
    assert (min(before), max(before)) == (
        pytest.approx(0.651, abs=1e-3),
        pytest.approx(1.190, abs=1e-3),
    )
    assert (min(after), max(after)) == (
        pytest.approx(0.519, abs=1e-3),
        pytest.approx(1.536, abs=1e-3),
    )

    # the biogas column steps at the same date, by more than the methane-labelled one
    def median(field: str, year: int, month: int) -> float:
        values = sorted(
            getattr(d, field) for d in days if (d.date.year, d.date.month) == (year, month)
        )
        return values[len(values) // 2]

    assert median("biogas_m3_d", 2021, 7) / median("biogas_m3_d", 2021, 6) < 0.45
    drop = median("gas_labelled_methane_m3_d", 2021, 7) / median(
        "gas_labelled_methane_m3_d", 2021, 6
    )
    assert 0.5 < drop < 0.65


@fetched
def test_detention_time_times_feed_flow_has_two_levels():
    volume = {d.date: d.detention_time_d * d.total_feed_m3_d for d in ih.load_full_scale()
              if d.detention_time_d and d.total_feed_m3_d}  # fmt: skip
    assert min(volume) == dt.date(2021, 6, 1)
    assert all(4250 < v < 4270 for date, v in volume.items() if date < SWITCH)
    assert all(3690 < v < 3710 for date, v in volume.items() if date >= SWITCH)


@fetched
def test_pilot_record_is_what_the_notes_say():
    days = ih.load_pilot()
    assert len(days) == 309
    assert (days[0].date, days[-1].date) == (dt.date(2019, 10, 17), dt.date(2020, 8, 31))
    assert all(d.pd1_pH is not None and d.pd2_pH is not None for d in days)
    assert sum(d.pd1_gas_m3_d is not None for d in days) == 296
    assert sum(d.pd1_comment is not None or d.pd2_comment is not None for d in days) == 7
    both = [d.pd1_ch4_fraction + d.pd1_co2_fraction for d in days
            if d.pd1_ch4_fraction is not None and d.pd1_co2_fraction is not None]  # fmt: skip
    assert len(both) == 88 and all(0.97 <= total <= 1.0 + 1e-9 for total in both)
