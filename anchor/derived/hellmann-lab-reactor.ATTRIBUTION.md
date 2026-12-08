# Attribution — derived from the Hellmann et al. lab-reactor dataset

The three `hellmann-lab-reactor-*` tables are **derived** from `data_repo.h5` of

Hellmann, S., Delory, F. S., Lerch, L., Benndorf, A. and Weinrich, S. (2026). *Dynamic
operation dataset of anaerobic digestion reactor with intensive offline sampling* (v2).
Zenodo. <https://doi.org/10.5281/zenodo.23730272>. Described in Hellmann et al. (2026),
arXiv:2610.19098.

redistributed under **CC BY 4.0** (<https://creativecommons.org/licenses/by/4.0/>), which
permits redistribution of derived works with attribution. The file's SHA-256, URL and
download date are in `anchor/MANIFEST.json` (`zenodo-23730272-hellmann-lab-reactor`), which
is also where this citation is taken from.

| File | What it is |
|---|---|
| `hellmann-lab-reactor-online.csv.gz` | The four online channels on the provider's 1-minute grid, 93,600 rows (65 days): `minute` (minutes after the reference time 2022-06-01T00:01 CEST), dry biogas production in m3/d, the partial pressures of methane and carbon dioxide in bar, and pH. An empty cell is a value the provider recorded as missing. |
| `hellmann-lab-reactor-feed.csv` | The 63 feedings: time in days after the reference time, mass in kg, and the influent concentration of each of the 14 ADM1-R3 states in kg/m3. |
| `hellmann-lab-reactor-offline.csv` | The laboratory samples: 104 of the effective acetic-acid concentration and 10 of ammonium nitrogen, in kg/m3, with the time each was drawn. |

**What was changed:** the layout only. Every number is the provider's, written so that it
reads back to the same floating-point value; nothing was filtered, filled, resampled or
converted. The time column of the online table is the row's minute number instead of the
provider's time in days (the provider's grid is exactly one minute).

Stated rather than repaired (see `anchor/ingest_hellmann.py`): the provider gives the gas
flow and partial pressures "at norm conditions" without a temperature or pressure; the
basis of the feed mass is not stated; the series were preprocessed by the provider
(outlier removal, missing-data handling); the acid value is a mole-based sum of acetic,
propionic, butyric and valeric acid expressed as acetic acid.

Produced by `python -m anchor.ingest_hellmann` after `python -m anchor.fetch`; needs the
`anchor` extra (`h5py`). `tests/test_ingest_hellmann.py` checks that the committed tables
are byte for byte what the writer produces and, when the HDF5 file is present, that they
equal it.
