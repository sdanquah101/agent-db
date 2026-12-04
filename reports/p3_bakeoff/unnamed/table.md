# What no method here can name: the size of the effect on the clean scale

Development seeds. For each scenario and cell, the statistic of the fault's own label whose faulted runs sit furthest from the clean runs (chosen after the fact, which flatters the fault). Shift and largest clean value are in units of the clean runs' scatter of that statistic.

| scenario | cell | methods | best own-label statistic | median shift of the faulted runs | largest clean value | faulted runs beyond it |
|---|---|---|---|---|---|---|
| S5-02 | B/B | model-free | `parameter.gas_solids_opposed` | 0.00 | 3.28 | 0 / 40 |
| S5-02 | C/B | model-free | `parameter.gas_solids_opposed` | 0.06 | 1.83 | 3 / 40 |
| S5-02 | B/C | model-free | `parameter.gas_solids_opposed` | 0.00 | 2.68 | 0 / 40 |
| S6-02 | B/B | model-free | `structural.yield_level` | 0.26 | 1.80 | 1 / 40 |
| S6-02 | C/B | model-free | `structural.yield_level` | 0.20 | 2.08 | 0 / 40 |
| S6-02 | B/C | model-free | `structural.yield_level` | 0.35 | 2.36 | 1 / 40 |
| S3-02 | B/B | model-free | `influent.ts_trend:fog` | 0.48 | 2.60 | 1 / 40 |
| S3-02 | C/B | model-free | `influent.feed_window:thickened_was` | 0.13 | 2.91 | 0 / 40 |
| S3-02 | B/C | model-free | `influent.ts_trend:fog` | 0.48 | 2.60 | 1 / 40 |
| S2-03 | B/B | model-free | `sensor.missing_clustered` | 0.93 | 3.00 | 0 / 40 |
| S8-01 | B/B | model-free | `sensor.gas_step` | 0.62 | 3.15 | 0 / 40 |
| S2-03 | B/C | model-free | `sensor.saw:ph` | 0.82 | 3.76 | 3 / 40 |
| S8-01 | B/C | model-free | `sensor.gas_step_alone` | 0.66 | 1.85 | 5 / 40 |
| S3-03 | B/B | model-free | `influent.ts_trend:fog` | 2.53 | 2.60 | 19 / 40 |
| S3-03 | C/B | model-free | `influent.ts_trend:thickened_was` | 4.36 | 2.23 | 36 / 40 |
| S4-02 | B/B | model-free | `sensor.missing_clustered` | 4.05 | 3.00 | 32 / 40 |
| S4-02 | C/B | model-free | `sensor.missing_clustered` | 4.46 | 3.29 | 37 / 40 |
| S5-02 | B/B | with fair twins | `parameter.gas_solids_opposed` | 0.00 | 3.28 | 0 / 40 |
| S5-02 | C/B | with fair twins | `parameter.sig_hydrolysis` | 0.13 | 4.38 | 2 / 40 |
| S6-02 | B/B | with fair twins | `structural.twin_flow_slope` | 0.47 | 3.18 | 1 / 40 |
| S6-02 | C/B | with fair twins | `structural.twin_flow_slope` | 0.48 | 4.24 | 0 / 40 |
| S3-02 | B/B | with fair twins | `influent.ts_trend:fog` | 0.48 | 2.60 | 1 / 40 |
| S3-02 | C/B | with fair twins | `influent.sig_unrecorded` | 0.28 | 2.85 | 2 / 40 |
| S2-03 | B/B | with fair twins | `sensor.sig_step:gas_flow` | 1.41 | 3.97 | 3 / 40 |
| S8-01 | B/B | with fair twins | `sensor.twin_gas_step_alone` | 1.12 | 2.99 | 2 / 40 |
| S3-03 | B/B | with fair twins | `influent.ts_trend:fog` | 2.53 | 2.60 | 19 / 40 |
| S3-03 | C/B | with fair twins | `influent.ts_trend:thickened_was` | 4.36 | 2.23 | 36 / 40 |
| S4-02 | B/B | with fair twins | `sensor.missing_clustered` | 4.05 | 3.00 | 32 / 40 |
| S4-02 | C/B | with fair twins | `sensor.missing_clustered` | 4.46 | 3.29 | 37 / 40 |
