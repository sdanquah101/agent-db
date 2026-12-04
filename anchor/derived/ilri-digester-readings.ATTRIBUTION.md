# Attribution — derived from the ILRI farm-scale biodigester dataset

`ilri-digester-readings.csv` is **derived** from
`Farm-scale Biodigester 2024_Performance.xlsx` in the archive of

Mulat, D. (2025). *Process monitoring and weather datasets on farm-scale biogas
digesters.* Mendeley Data, V1. <https://doi.org/10.17632/gk3f363sfg.1>

redistributed under **CC BY 4.0** (<http://creativecommons.org/licenses/by/4.0>), which
permits redistribution of derived works with attribution. The archive's SHA-256, URL and
download date are in `anchor/MANIFEST.json` (`mendeley-gk3f363sfg-ilri-farm-scale`), which
is also where this citation is taken from.

| File | What it is |
|---|---|
| `ilri-digester-readings.csv` | Every dated row of the four digester sheets (R1 306, R2 306, R3 277, R4 273 rows), in sheet order, with the five columns that carry data: manure fed, water added, the gas meter's cumulative reading, air temperature and digester temperature. Values are the provider's; a free-text feed amount ("20kg") is kept as its leading number. |

Stated rather than repaired (see `anchor/ingest_ilri.py`): the unit of the gas meter's
count is not given by the provider; in the two fixed-dome sheets a spreadsheet read
day/month dates as month/day wherever the day was 12 or less and left 15 dates per sheet
as text, so `date_as_recorded` is kept exactly as the cell holds it and the row order is
the time axis downstream.

Produced by `python -m anchor.ingest_ilri` after `python -m anchor.fetch`; needs the
`anchor` extra (`openpyxl`). `tests/test_p3_exam_layout.py` compares the table with the
workbook when the archive is present.
