# The real-data exam of the model-free detectors

Scored once, with the layout frozen by commit before any exam value was read. **C-T1**: a named fault is right at least 95 % of the time, at the benchmark's own magnitudes (size 1). **C-T2**: at most 5 % of untouched held-out windows are flagged. The claim is the point estimate; the 95 % Wilson interval is beside it and treats windows as independent, which they are not (they overlap), so it is too narrow.

**Units.** A pH fault is counted per digester window (26 at Muscatine). The gas-meter scale, the deleted delivery and the relabelled feed act on series the two Muscatine records share, so their unit is the **plant window** (13): both records are scored, and a plant window is named once whichever record names it, rightly only if every record that names it is right. The per-record counts follow each table.

## Muscatine

### Arm H, history-calibrated (the primary reading of the criteria)

- **C-T2 FAILED: 6 / 26 (23.1 %; 11.0 % to 42.1 %) of untouched windows flagged** (per digester window; named: 6 / 26 (23.1 %; 11.0 % to 42.1 %)). As plant windows: 6 of 13 flagged in at least one digester. Windows that do not overlap: 6. 26 overlapping windows (6 that do not overlap) can refute "at most 5 %" but can barely confirm it: 0 flagged of 26 still has a Wilson upper bound of 12.9 %.
- **C-T1 FAILED: 17 / 29 (58.6 %; 40.7 % to 74.5 %)** (named right of named, size 1, all exam windows, the units above).

**Injected, all exam windows**

| size | units | flagged | named | named right | precision |
|---|---|---|---|---|---|
| 0.25 | 91 | 30 / 91 (33.0 %; 24.2 % to 43.1 %) | 30 / 91 (33.0 %; 24.2 % to 43.1 %) | 18 / 91 (19.8 %; 12.9 % to 29.1 %) | 18 / 30 (60.0 %; 42.3 % to 75.4 %) |
| 0.5 | 91 | 30 / 91 (33.0 %; 24.2 % to 43.1 %) | 30 / 91 (33.0 %; 24.2 % to 43.1 %) | 18 / 91 (19.8 %; 12.9 % to 29.1 %) | 18 / 30 (60.0 %; 42.3 % to 75.4 %) |
| 1.0 | 91 | 31 / 91 (34.1 %; 25.2 % to 44.3 %) | 29 / 91 (31.9 %; 23.2 % to 42.0 %) | 17 / 91 (18.7 %; 12.0 % to 27.9 %) | 17 / 29 (58.6 %; 40.7 % to 74.5 %) |
| 2.0 | 91 | 33 / 91 (36.3 %; 27.1 % to 46.5 %) | 30 / 91 (33.0 %; 24.2 % to 43.1 %) | 18 / 91 (19.8 %; 12.9 % to 29.1 %) | 18 / 30 (60.0 %; 42.3 % to 75.4 %) |

**Injected, windows silent when untouched** (not flagged in either digester for a plant window; empty if every untouched window is flagged)

| size | units | flagged | named | named right | precision |
|---|---|---|---|---|---|
| 0.25 | 61 | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 0 |
| 0.5 | 61 | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 0 |
| 1.0 | 61 | 1 / 61 (1.6 %; 0.3 % to 8.7 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 61 (0.0 %; 0.0 % to 5.9 %) | 0 / 0 |
| 2.0 | 61 | 3 / 61 (4.9 %; 1.7 % to 13.5 %) | 1 / 61 (1.6 %; 0.3 % to 8.7 %) | 1 / 61 (1.6 %; 0.3 % to 8.7 %) | 1 / 1 (100.0 %; 20.7 % to 100.0 %) |

**Per fault and size, all exam windows: named right / named / units**

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 6 / 6 / 26 | 6 / 6 / 26 | 6 / 6 / 26 | 7 / 7 / 26 |
| `stuck_reading` | 6 / 6 / 26 | 6 / 6 / 26 | 5 / 5 / 26 | 5 / 5 / 26 |
| `gas_meter_scale` | 6 / 6 / 13 | 6 / 6 / 13 | 6 / 6 / 13 | 6 / 6 / 13 |
| `delivery_deleted` | 0 / 6 / 13 | 0 / 6 / 13 | 0 / 6 / 13 | 0 / 6 / 13 |
| `feed_relabelled` | 0 / 6 / 13 | 0 / 6 / 13 | 0 / 6 / 13 | 0 / 6 / 13 |

**The same per record (digester windows; a shared-series fault appears twice)**

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 6 / 6 / 26 | 6 / 6 / 26 | 6 / 6 / 26 | 7 / 7 / 26 |
| `stuck_reading` | 6 / 6 / 26 | 6 / 6 / 26 | 5 / 5 / 26 | 5 / 5 / 26 |
| `gas_meter_scale` | 6 / 6 / 26 | 6 / 6 / 26 | 6 / 6 / 26 | 6 / 6 / 26 |
| `delivery_deleted` | 0 / 6 / 26 | 0 / 6 / 26 | 0 / 6 / 26 | 0 / 6 / 26 |
| `feed_relabelled` | 0 / 6 / 26 | 0 / 6 / 26 | 0 / 6 / 26 | 0 / 6 / 26 |

**Added after the score: namings the injected fault itself caused.** Units not named when untouched: named right / named / such units, with the fault injected.

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 0 / 0 / 20 | 0 / 0 / 20 | 0 / 0 / 20 | 1 / 1 / 20 |
| `stuck_reading` | 0 / 0 / 20 | 0 / 0 / 20 | 0 / 0 / 20 | 0 / 0 / 20 |
| `gas_meter_scale` | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 |
| `delivery_deleted` | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 |
| `feed_relabelled` | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 | 0 / 0 / 7 |

**Untouched exam windows that are flagged** (C-T2 counts every one; a real plant has real events, so a flag is not always a false alarm)

| record | window | statistic | ratio to the threshold | answer |
|---|---|---|---|---|
| M2 | 2022-05-17 to 2022-09-13 | `sensor.missing_clustered` | 422730.40 | sensor |
| M2 | 2022-06-06 to 2022-10-03 | `sensor.missing_clustered` | 422730.40 | sensor |
| M2 | 2022-06-26 to 2022-10-23 | `sensor.missing_clustered` | 422730.40 | sensor |
| M2 | 2022-07-16 to 2022-11-12 | `sensor.missing_clustered` | 422730.40 | sensor |
| M2 | 2022-08-05 to 2022-12-02 | `sensor.missing_clustered` | 422730.40 | sensor |
| M2 | 2022-08-25 to 2022-12-22 | `sensor.missing_clustered` | 647940.49 | sensor |

### Arm S, simulation-calibrated (the zero-shot row: no real record in its thresholds)

- **C-T2 FAILED: 26 / 26 (100.0 %; 87.1 % to 100.0 %) of untouched windows flagged** (per digester window; named: 17 / 26 (65.4 %; 46.2 % to 80.6 %)). As plant windows: 13 of 13 flagged in at least one digester. Windows that do not overlap: 6. 26 overlapping windows (6 that do not overlap) can refute "at most 5 %" but can barely confirm it: 0 flagged of 26 still has a Wilson upper bound of 12.9 %.
- **C-T1 FAILED: 51 / 77 (66.2 %; 55.1 % to 75.8 %)** (named right of named, size 1, all exam windows, the units above).

**Injected, all exam windows**

| size | units | flagged | named | named right | precision |
|---|---|---|---|---|---|
| 0.25 | 91 | 91 / 91 (100.0 %; 95.9 % to 100.0 %) | 73 / 91 (80.2 %; 70.9 % to 87.1 %) | 47 / 91 (51.6 %; 41.5 % to 61.6 %) | 47 / 73 (64.4 %; 52.9 % to 74.4 %) |
| 0.5 | 91 | 90 / 91 (98.9 %; 94.0 % to 99.8 %) | 76 / 91 (83.5 %; 74.6 % to 89.7 %) | 50 / 91 (54.9 %; 44.7 % to 64.8 %) | 50 / 76 (65.8 %; 54.6 % to 75.5 %) |
| 1.0 | 91 | 90 / 91 (98.9 %; 94.0 % to 99.8 %) | 77 / 91 (84.6 %; 75.8 % to 90.6 %) | 51 / 91 (56.0 %; 45.8 % to 65.8 %) | 51 / 77 (66.2 %; 55.1 % to 75.8 %) |
| 2.0 | 91 | 90 / 91 (98.9 %; 94.0 % to 99.8 %) | 82 / 91 (90.1 %; 82.3 % to 94.7 %) | 56 / 91 (61.5 %; 51.3 % to 70.9 %) | 56 / 82 (68.3 %; 57.6 % to 77.4 %) |

**Injected, windows silent when untouched** (not flagged in either digester for a plant window; empty if every untouched window is flagged)

| size | units | flagged | named | named right | precision |
|---|---|---|---|---|---|

**Per fault and size, all exam windows: named right / named / units**

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 17 / 17 / 26 | 18 / 18 / 26 | 19 / 19 / 26 | 22 / 22 / 26 |
| `stuck_reading` | 17 / 17 / 26 | 19 / 19 / 26 | 19 / 19 / 26 | 21 / 21 / 26 |
| `gas_meter_scale` | 13 / 13 / 13 | 13 / 13 / 13 | 13 / 13 / 13 | 13 / 13 / 13 |
| `delivery_deleted` | 0 / 13 / 13 | 0 / 13 / 13 | 0 / 13 / 13 | 0 / 13 / 13 |
| `feed_relabelled` | 0 / 13 / 13 | 0 / 13 / 13 | 0 / 13 / 13 | 0 / 13 / 13 |

**The same per record (digester windows; a shared-series fault appears twice)**

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 17 / 17 / 26 | 18 / 18 / 26 | 19 / 19 / 26 | 22 / 22 / 26 |
| `stuck_reading` | 17 / 17 / 26 | 19 / 19 / 26 | 19 / 19 / 26 | 21 / 21 / 26 |
| `gas_meter_scale` | 17 / 17 / 26 | 17 / 17 / 26 | 17 / 17 / 26 | 17 / 17 / 26 |
| `delivery_deleted` | 0 / 17 / 26 | 0 / 17 / 26 | 0 / 17 / 26 | 0 / 17 / 26 |
| `feed_relabelled` | 0 / 17 / 26 | 0 / 17 / 26 | 0 / 17 / 26 | 0 / 17 / 26 |

**Added after the score: namings the injected fault itself caused.** Units not named when untouched: named right / named / such units, with the fault injected.

| fault | 0.25 | 0.5 | 1.0 | 2.0 |
|---|---|---|---|---|
| `ph_drift` | 0 / 0 / 9 | 2 / 2 / 9 | 3 / 3 / 9 | 6 / 6 / 9 |
| `stuck_reading` | 1 / 1 / 9 | 3 / 3 / 9 | 3 / 3 / 9 | 6 / 6 / 9 |
| `gas_meter_scale` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| `delivery_deleted` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| `feed_relabelled` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

**Untouched exam windows that are flagged** (C-T2 counts every one; a real plant has real events, so a flag is not always a false alarm)

| record | window | statistic | ratio to the threshold | answer |
|---|---|---|---|---|
| M1 | 2022-03-18 to 2022-07-15 | `sensor.saw:ph` | 2.90 | sensor |
| M1 | 2022-04-07 to 2022-08-04 | `sensor.saw:ph` | 3.85 | sensor |
| M1 | 2022-04-27 to 2022-08-24 | `sensor.saw:ph` | 3.34 | sensor |
| M1 | 2022-05-17 to 2022-09-13 | `sensor.saw:ph` | 3.25 | sensor |
| M1 | 2022-06-06 to 2022-10-03 | `sensor.saw:ph` | 1.66 | abstains (suspect: sensor) |
| M1 | 2022-06-26 to 2022-10-23 | `sensor.saw:ph` | 1.45 | abstains (suspect: sensor) |
| M1 | 2022-07-16 to 2022-11-12 | `sensor.saw:ph` | 1.04 | abstains (suspect: sensor) |
| M1 | 2022-08-05 to 2022-12-02 | `sensor.saw:ph` | 1.19 | abstains (suspect: sensor) |
| M1 | 2022-08-25 to 2022-12-22 | `sensor.saw:ph` | 1.57 | abstains (suspect: sensor) |
| M1 | 2022-09-14 to 2023-01-11 | `sensor.saw:ph` | 2.42 | sensor |
| M1 | 2022-10-04 to 2023-01-31 | `sensor.saw:ph` | 2.52 | sensor |
| M1 | 2022-10-24 to 2023-02-20 | `sensor.saw:ph` | 2.66 | sensor |
| M1 | 2022-11-13 to 2023-03-12 | `sensor.saw:ph` | 2.66 | sensor |
| M2 | 2022-03-18 to 2022-07-15 | `sensor.saw:ph` | 1.22 | abstains (suspect: sensor) |
| M2 | 2022-04-07 to 2022-08-04 | `sensor.saw:ph` | 1.22 | abstains (suspect: sensor) |
| M2 | 2022-04-27 to 2022-08-24 | `sensor.saw:ph` | 1.99 | sensor |
| M2 | 2022-05-17 to 2022-09-13 | `sensor.saw:ph` | 2.38 | sensor |
| M2 | 2022-06-06 to 2022-10-03 | `sensor.saw:ph` | 2.38 | sensor |
| M2 | 2022-06-26 to 2022-10-23 | `sensor.saw:ph` | 3.77 | sensor |
| M2 | 2022-07-16 to 2022-11-12 | `sensor.saw:ph` | 3.77 | sensor |
| M2 | 2022-08-05 to 2022-12-02 | `sensor.saw:ph` | 3.77 | sensor |
| M2 | 2022-08-25 to 2022-12-22 | `sensor.saw:ph` | 2.83 | sensor |
| M2 | 2022-09-14 to 2023-01-11 | `sensor.saw:ph` | 2.65 | sensor |
| M2 | 2022-10-04 to 2023-01-31 | `sensor.saw:ph` | 2.65 | sensor |
| M2 | 2022-10-24 to 2023-02-20 | `sensor.saw:ph` | 1.43 | abstains (suspect: sensor) |
| M2 | 2022-11-13 to 2023-03-12 | `sensor.saw:ph` | 1.49 | abstains (suspect: sensor) |

## ILRI

28 untouched and 336 injected windows were scored.

| arm | C-T1 | C-T2 |
|---|---|---|
| H, history-calibrated | not supportable (5 overlapping history windows per digester) | not supportable (5 overlapping history windows per digester) |
| S, simulation-calibrated | no namings; abstains by construction | no namings; abstains by construction |

Arm S: on simulated tier-A runs cut to 60 readings, gas flow and temperature, no statistic passes the selection rule, so the detector has nothing to judge with. Arm H: five overlapping history windows per digester cannot carry a second-largest-of-n threshold; its per-window results are in `runs.csv` and are not summarised.

