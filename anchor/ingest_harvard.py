"""Read the Harvard Dataverse "Anaerobic Digester Data" files into unit-explicit records.

The dataset (``anchor/raw/harvard-vnzlyp-sensor-ad/``; see ``anchor/MANIFEST.json`` and
``docs/anchor_datasets.md`` section 3.6) holds two studies from one anonymous municipal
plant: a full-scale digester followed for 326 consecutive days and two pilot digesters
followed for 309 days. It is the second full-scale record with a feed log in the anchor
layer, after Muscatine.

**Licence: CC BY-NC-ND 4.0.** The licence forbids sharing adapted material, so this
module differs from the other two ingestion modules in one respect: it **writes
nothing**. No file of this dataset is committed, raw or derived; ``python -m
anchor.fetch`` downloads the files from the provider and the functions here read them in
place (``tests/test_anchor_fetch.py`` enforces this for every dataset whose manifest
entry says ``no_derivatives``).

The files report volumes in million gallons, gallons and cubic feet, temperatures in
degrees Celsius (full-scale) and Fahrenheit (pilot), and concentrations in mg/L or per
cent. Every conversion happens here with the unit in the field name (CLAUDE.md rule 6).

Stated rather than repaired:

* **Gas reference conditions are not given.** Both gas fields carry
  ``gas_reference_conditions_known = False``.
* **The full-scale column labelled "methane" changes meaning part-way and is not read as
  methane.** From March to June 2021 "average methane produced" is 0.65 to 0.9 of
  "average biogas produced" on all but four days; from July 2021 to the end it is 1.1 to
  1.5 times the biogas on all but three, which methane in biogas cannot be. Over the
  record it exceeds biogas on 208 of the 318 days that have both. The column is kept under
  a name that says what the provider calls it,
  :attr:`FullScaleDay.gas_labelled_methane_m3_d`, and nothing here derives a methane
  fraction from it. (The companion column "total methane produced" starts on 2021-06-30
  and agrees with it to within 3 per cent, so it adds nothing and is not read.)
* **Solids percentages.** "Total solids" is read as a wet-basis mass fraction. "Volatile
  solids" is read as a fraction *of total solids*, because every value (63 to 96 per cent)
  exceeds the total solids of the same stream; the provider does not state the basis.
* **Alkalinity and volatile acids** are mg/L with no stated basis (as CaCO3, as acetic
  acid); the numbers are converted to kg/m3 and the basis is left unstated.
* **The carbon-consumption-rate sensor columns have no stated unit**; they are kept as
  reported.
* **Pilot feed characterisation and digester solids are not ingested.** Several of those
  columns hold values that are impossible under their label (percentages far above 100:
  ``food_total_solids_pct`` up to 8,720, ``PD1_VS_pct`` up to 130,900, ``PD1_TS_pct`` up
  to 34,700), so the labels of that block cannot be trusted. The pilot record keeps what
  agrees with its label: pH, temperature, gas, volatile acids, alkalinity, gas composition,
  feed volumes and the operators' comments.
* **Whether the pilot feed volumes are per digester or for both** is not stated.

Pure functions; the only I/O is :func:`load_full_scale` and :func:`load_pilot`.
"""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from anchor.ingest_muscatine import GAL_TO_M3, MG_PER_L_TO_KG_PER_M3

__all__ = [
    "CF_TO_M3",
    "FULL_SCALE_FILE",
    "MILLION_GAL_TO_M3",
    "PILOT_FILE",
    "FullScaleDay",
    "PilotDay",
    "load_full_scale",
    "load_pilot",
]

_RAW = Path(__file__).resolve().parent / "raw" / "harvard-vnzlyp-sensor-ad"
FULL_SCALE_FILE = _RAW / "sensor_ad_full_scale_digester_ccr.csv"
PILOT_FILE = _RAW / "sensor_ad_pilot_merged.csv"
CF_TO_M3 = 0.0283168
MILLION_GAL_TO_M3 = GAL_TO_M3 * 1e6
_PCT = 0.01
_MISSING = ("", "NA", "NaN")


class FullScaleDay(BaseModel):
    """One day of the full-scale digester with explicit units; missing values are None."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    date: dt.date
    primary_sludge_m3_d: float | None = Field(description="Primary sludge fed, m3/d")
    twas_m3_d: float | None = Field(description="Thickened waste activated sludge fed, m3/d")
    fog_slurry_m3_d: float | None = Field(description="FOG / food-waste slurry fed, m3/d")
    total_feed_m3_d: float | None = Field(description="Total feed flow as reported, m3/d")
    primary_ts_kg_kg: float | None = Field(description="Primary sludge TS, kg/kg wet")
    twas_ts_kg_kg: float | None = Field(description="TWAS total solids, kg/kg wet")
    slurry_ts_kg_kg: float | None = Field(description="Slurry total solids, kg/kg wet")
    primary_vs_kg_per_kg_ts: float | None = Field(description="Primary sludge VS, kg/kg TS")
    twas_vs_kg_per_kg_ts: float | None = Field(description="TWAS volatile solids, kg/kg TS")
    slurry_vs_kg_per_kg_ts: float | None = Field(description="Slurry volatile solids, kg/kg TS")
    temperature_K: float | None = Field(description="Digester temperature, K")
    detention_time_d: float | None = Field(description="Detention time as reported, d")
    biogas_m3_d: float | None = Field(description="Biogas, m3/d at the meter's conditions")
    gas_labelled_methane_m3_d: float | None = Field(
        description=(
            "The provider's 'average methane produced' column, m3/d at the meter's "
            "conditions. Larger than biogas_m3_d from July 2021 on: not read as methane."
        )
    )
    gas_reference_conditions_known: bool = Field(
        default=False, description="False: the provider states no T or P for the cubic feet"
    )
    pH: float | None = Field(description="Digester pH, pH units")
    alkalinity_kg_m3: float | None = Field(description="Alkalinity, kg/m3; basis not stated")
    volatile_acids_kg_m3: float | None = Field(
        description="Volatile acids, kg/m3; basis not stated"
    )
    digester_ts_kg_kg: float | None = Field(description="Digester total solids, kg/kg wet")
    digester_vs_kg_per_kg_ts: float | None = Field(description="Digester VS, kg/kg TS")
    ccr_digester_as_reported: float | None = Field(
        description="Daily mean of the sensor in the recirculation line; unit not stated"
    )
    ccr_slurry_as_reported: float | None = Field(
        description="Daily mean of the sensor in the FOG line; unit not stated"
    )


class PilotDay(BaseModel):
    """One day of the two pilot digesters with explicit units; missing values are None."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    date: dt.date
    pd1_pH: float | None = Field(description="Pilot digester 1 pH, pH units")
    pd2_pH: float | None = Field(description="Pilot digester 2 pH, pH units")
    pd1_T_K: float | None = Field(description="Pilot digester 1 temperature, K")
    pd2_T_K: float | None = Field(description="Pilot digester 2 temperature, K")
    pd1_gas_m3_d: float | None = Field(description="Digester 1 gas, m3/d at meter conditions")
    pd2_gas_m3_d: float | None = Field(description="Digester 2 gas, m3/d at meter conditions")
    gas_reference_conditions_known: bool = Field(
        default=False, description="False: the provider states no T or P for the cubic feet"
    )
    pd1_volatile_acids_kg_m3: float | None = Field(description="kg/m3; basis not stated")
    pd2_volatile_acids_kg_m3: float | None = Field(description="kg/m3; basis not stated")
    pd1_alkalinity_kg_m3: float | None = Field(description="kg/m3; basis not stated")
    pd2_alkalinity_kg_m3: float | None = Field(description="kg/m3; basis not stated")
    pd1_ch4_fraction: float | None = Field(description="Methane in the gas, as a fraction")
    pd2_ch4_fraction: float | None = Field(description="Methane in the gas, as a fraction")
    pd1_co2_fraction: float | None = Field(description="Carbon dioxide in the gas, fraction")
    pd2_co2_fraction: float | None = Field(description="Carbon dioxide in the gas, fraction")
    fog_fed_m3: float | None = Field(description="FOG fed, m3/d; per digester or both unknown")
    food_waste_fed_m3: float | None = Field(description="Food waste fed, m3/d; as above")
    primary_sludge_fed_m3: float | None = Field(description="Primary sludge fed, m3/d")
    twas_fed_m3: float | None = Field(description="TWAS fed, m3/d")
    pd1_comment: str | None = Field(description="Operator comment on digester 1, verbatim")
    pd2_comment: str | None = Field(description="Operator comment on digester 2, verbatim")


def _float(value: str) -> float | None:
    value = value.strip()
    return None if value in _MISSING else float(value)


def _scaled(value: str, factor: float) -> float | None:
    v = _float(value)
    return None if v is None else v * factor


def _degc_to_k(value: str) -> float | None:
    v = _float(value)
    return None if v is None else v + 273.15


def _degf_to_k(value: str) -> float | None:
    v = _float(value)
    return None if v is None else (v - 32.0) * 5.0 / 9.0 + 273.15


def _text(value: str) -> str | None:
    value = value.strip()
    return None if value in _MISSING else value


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_full_scale(path: Path = FULL_SCALE_FILE) -> list[FullScaleDay]:
    """Parse the full-scale digester file into unit-explicit records.

    Raises:
        KeyError: if a column this reader needs is absent, naming the column.
    """
    return [
        FullScaleDay(
            date=dt.date.fromisoformat(r["datetime"]),
            primary_sludge_m3_d=_scaled(r["primary_flow_total_mgd"], MILLION_GAL_TO_M3),
            twas_m3_d=_scaled(r["twas_flow_total_mg"], MILLION_GAL_TO_M3),
            fog_slurry_m3_d=_scaled(r["fog_slurry_flow_total_mg"], MILLION_GAL_TO_M3),
            total_feed_m3_d=_scaled(r["total_feed_flow_mgd"], MILLION_GAL_TO_M3),
            primary_ts_kg_kg=_scaled(r["primary_TS_pct"], _PCT),
            twas_ts_kg_kg=_scaled(r["twas_TS_pct"], _PCT),
            slurry_ts_kg_kg=_scaled(r["slurry_TS_pct"], _PCT),
            primary_vs_kg_per_kg_ts=_scaled(r["primary_VS_pct"], _PCT),
            twas_vs_kg_per_kg_ts=_scaled(r["twas_VS_pct"], _PCT),
            slurry_vs_kg_per_kg_ts=_scaled(r["slurry_VS_pct"], _PCT),
            temperature_K=_degc_to_k(r["temperature_deg_c"]),
            detention_time_d=_float(r["detention_time_1_dig_in_service_days"]),
            biogas_m3_d=_scaled(r["biogas_produced_avg_cfday"], CF_TO_M3),
            gas_labelled_methane_m3_d=_scaled(r["methane_produced_avg_cfmin"], CF_TO_M3 * 1440.0),
            pH=_float(r["ph_su"]),
            alkalinity_kg_m3=_scaled(r["alkalinity_mgl"], MG_PER_L_TO_KG_PER_M3),
            volatile_acids_kg_m3=_scaled(r["volatile_acids_mgl"], MG_PER_L_TO_KG_PER_M3),
            digester_ts_kg_kg=_scaled(r["total_solids_pct"], _PCT),
            digester_vs_kg_per_kg_ts=_scaled(r["volatile_solids_pct"], _PCT),
            ccr_digester_as_reported=_float(r["daily_ccr_digester"]),
            ccr_slurry_as_reported=_float(r["daily_ccr_slurry"]),
        )
        for r in _rows(path)
    ]


def load_pilot(path: Path = PILOT_FILE) -> list[PilotDay]:
    """Parse the pilot file into unit-explicit records for its two digesters.

    Raises:
        KeyError: if a column this reader needs is absent, naming the column.
    """
    return [
        PilotDay(
            date=dt.date.fromisoformat(r["datetime"]),
            pd1_pH=_float(r["PD1_ph_su"]),
            pd2_pH=_float(r["PD2_ph_su"]),
            pd1_T_K=_degf_to_k(r["PD1_temperature_degf"]),
            pd2_T_K=_degf_to_k(r["PD2_temperature_degf"]),
            pd1_gas_m3_d=_scaled(r["PD1_gas_generation_cfday"], CF_TO_M3),
            pd2_gas_m3_d=_scaled(r["PD2_gas_generation_cfday"], CF_TO_M3),
            pd1_volatile_acids_kg_m3=_scaled(r["PD1_volatile_acids_mgl"], MG_PER_L_TO_KG_PER_M3),
            pd2_volatile_acids_kg_m3=_scaled(r["PD2_volatile_acids_mgl"], MG_PER_L_TO_KG_PER_M3),
            pd1_alkalinity_kg_m3=_scaled(r["PD1_alkalinity_mgl"], MG_PER_L_TO_KG_PER_M3),
            pd2_alkalinity_kg_m3=_scaled(r["PD2_alkalinity_mgl"], MG_PER_L_TO_KG_PER_M3),
            pd1_ch4_fraction=_scaled(r["PD1_methane_pct"], _PCT),
            pd2_ch4_fraction=_scaled(r["PD2_methane_pct"], _PCT),
            pd1_co2_fraction=_scaled(r["PD1_co2_pct"], _PCT),
            pd2_co2_fraction=_scaled(r["PD2_co2_pct"], _PCT),
            fog_fed_m3=_scaled(r["fog_feed_volume_gal"], GAL_TO_M3),
            food_waste_fed_m3=_scaled(r["food_feed_volume_gal"], GAL_TO_M3),
            primary_sludge_fed_m3=_scaled(r["PS_feed_volume_gal"], GAL_TO_M3),
            twas_fed_m3=_scaled(r["TWAS_feed_volume_gal"], GAL_TO_M3),
            pd1_comment=_text(r["comments_digester_1_ac"]),
            pd2_comment=_text(r["comments_digester_2_ac"]),
        )
        for r in _rows(path)
    ]
