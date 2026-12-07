"""Ingest the ILRI farm-scale digester workbook into one unit-explicit table of readings.

The workbook (``anchor/raw/mendeley-gk3f363sfg-ilri-farm-scale/``, CC BY 4.0; see
``anchor/MANIFEST.json`` and ``docs/anchor_datasets.md`` section 3.3) logs four unheated
manure digesters by hand: one sheet per digester, one row per reading. Only five columns
carry data and they are what is kept: manure fed, water added, the gas meter's cumulative
reading, air temperature and (two digesters only) digester temperature. The pH, solids,
nitrogen and methane columns are empty.

Raw files are never edited (``anchor/README.md``); this module only reads. What it
writes, :data:`ROWS_FILE`, is a small derived table committed with its attribution so the
rest of the repository, and a fresh clone without the 12 MB archive or a spreadsheet
reader, can use the readings.

Three things about the record, stated rather than repaired:

* **Feed amounts are free text** ("20kg", "30"). The leading number is taken as kg wet;
  anything without one is missing.
* **The gas meter's unit is not stated** (the header says "Reading (No.)"). The column is
  kept as a dimensionless count and flagged; only its differences mean anything here.
* **Dates are not reliable in two sheets.** In the fixed-dome sheets a spreadsheet read
  day/month dates as month/day wherever the day was 12 or less, and left the rest as text.
  The date is kept exactly as the cell holds it, with a flag for text cells, and the
  **row order** (which is chronological in every sheet) is the time axis downstream.

Reading the workbook needs ``openpyxl`` (the ``anchor`` extra of ``pyproject.toml``);
reading :data:`ROWS_FILE` needs nothing.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

__all__ = ["ARCHIVE", "DIGESTERS", "ROWS_FILE", "Reading", "load_rows", "read_workbook",
           "write_rows"]  # fmt: skip

HERE = Path(__file__).resolve().parent
ARCHIVE = (HERE / "raw" / "mendeley-gk3f363sfg-ilri-farm-scale"
           / "Farm-scale_Biodigester_Performance_dataset.zip")  # fmt: skip
WORKBOOK = ("Farm-scale_Biodigester_Perfromance_dataset/"
            "Farm-scale Biodigester 2024_Performance.xlsx")  # fmt: skip
"""Member name inside the archive (the provider's spelling)."""
ROWS_FILE = HERE / "derived" / "ilri-digester-readings.csv"
DIGESTERS = {
    "R1": ("RI-FLEX", "flexible bag"),
    "R2": ("R2-FLEX", "flexible bag"),
    "R3": ("R3-FIXED DOME", "fixed dome"),
    "R4": ("R4-FIXED DOME", "fixed dome"),
}
"""Digester id -> (sheet name as the provider wrote it, digester type)."""
COLUMNS = {"manure": 4, "water": 5, "gas": 6, "air_T": 7, "digester_T": 8}
"""Zero-based sheet columns of the five that carry data (the same in all four sheets)."""
FIELDS = ("digester", "row", "date_as_recorded", "date_is_text", "manure_fed_kg_wet",
          "water_added_kg", "gas_meter_reading_count", "air_temperature_degC",
          "digester_temperature_degC")  # fmt: skip
_NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")


@dataclass(frozen=True)
class Reading:
    """One manual reading of one digester; a missing value is ``None``."""

    digester: str
    row: int
    """Position among the digester's dated rows, from 0: the time axis downstream."""
    date_as_recorded: str
    """ISO date when the cell is a date, otherwise the cell's text, untouched."""
    date_is_text: bool
    manure_fed_kg_wet: float | None
    water_added_kg: float | None
    gas_meter_reading_count: float | None
    """Cumulative gas-meter reading; the unit of the count is not stated by the provider."""
    air_temperature_degC: float | None
    digester_temperature_degC: float | None


def _number(cell: object) -> float | None:
    """The leading number of a cell: 20 from "20kg", 30.0 from 30; ``None`` if there is none."""
    if cell is None or isinstance(cell, (dt.date, dt.time)):
        return None
    if isinstance(cell, (int, float)):
        return float(cell)
    found = _NUMBER.search(str(cell))
    return float(found.group()) if found else None


def read_workbook(archive: Path = ARCHIVE) -> list[Reading]:
    """Every dated row of the four digester sheets, in sheet order."""
    import openpyxl

    with zipfile.ZipFile(archive) as z:
        book = openpyxl.load_workbook(io.BytesIO(z.read(WORKBOOK)), read_only=True,
                                      data_only=True)  # fmt: skip
    out: list[Reading] = []
    for digester, (sheet, _kind) in DIGESTERS.items():
        position = 0
        for cells in list(book[sheet].iter_rows(values_only=True))[1:]:
            first = cells[0] if cells else None
            if first is None or str(first).strip() == "":
                continue
            is_date = isinstance(first, (dt.datetime, dt.date))
            stamp = first.date().isoformat() if isinstance(first, dt.datetime) else str(first)
            value = {k: _number(cells[i]) if i < len(cells) else None
                     for k, i in COLUMNS.items()}  # fmt: skip
            out.append(Reading(digester, position, stamp.strip(), not is_date, value["manure"],
                               value["water"], value["gas"], value["air_T"],
                               value["digester_T"]))  # fmt: skip
            position += 1
    return out


def write_rows(rows: list[Reading], path: Path = ROWS_FILE) -> None:
    """Write the derived table (the committed artefact)."""
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(FIELDS)
        for r in rows:
            writer.writerow(["" if getattr(r, f) is None else getattr(r, f) for f in FIELDS])


def load_rows(path: Path = ROWS_FILE) -> list[Reading]:
    """Read the derived table back."""

    def number(text: str) -> float | None:
        return None if text == "" else float(text)

    with path.open(encoding="utf-8", newline="") as fh:
        return [Reading(r["digester"], int(r["row"]), r["date_as_recorded"],
                        r["date_is_text"] == "True", number(r["manure_fed_kg_wet"]),
                        number(r["water_added_kg"]), number(r["gas_meter_reading_count"]),
                        number(r["air_temperature_degC"]),
                        number(r["digester_temperature_degC"]))
                for r in csv.DictReader(fh)]  # fmt: skip


if __name__ == "__main__":
    write_rows(read_workbook())
    print(f"wrote {ROWS_FILE}")
