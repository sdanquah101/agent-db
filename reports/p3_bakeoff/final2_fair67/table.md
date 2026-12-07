# Frozen on `dev+dev_fair`, scored on `final2+final2_fair` (methods 1-3, twins+signatures; naming margin 1.75)

FAIR twins and signatures: the registry's fitted model, declared ranges, and the run's own assays (`scripts/p3_bakeoff/served.py`).

## B/B

- 10 statistics entered: `influent.ts_trend:fog`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 3; its bound 2.5%)
- faulted runs: named 94, right 94 -> precision 100.0%, coverage 19.6%
- seconds per run: 9.68
- arbiter: 67 band runs; asked one assay on 17 (named right 2, named wrong 0, cleared rightly 2, cleared a true suspect 13); no plan 50, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 33 | 0 | 7 | 7 | sensor 33 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 0 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 1 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | 4 | - |
| S4-01 | initial_state | 40 | 22 | 0 | 18 | 15 | initial_state 22 |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | 31 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 2 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 1 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 2 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 0 | - |

## C/B

- 18 statistics entered: `influent.assay_window:thickened_was`, `influent.sig_composition`, `influent.ts_trend:thickened_was`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:gas_flow`, `sensor.sig_step:ph`, `sensor.step:ph`, `sensor.twin_gas_step_alone`, `sensor.twin_step:gas_flow`, `sensor.vph_level`, `sensor.vph_spread`, `structural.twin_level:gas_flow`, `structural.yield_level`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 5; its bound 2.5%)
- faulted runs: named 160, right 157 -> precision 98.1%, coverage 32.7%
- seconds per run: 7.70
- arbiter: 122 band runs; asked one assay on 9 (named right 4, named wrong 0, cleared rightly 0, cleared a true suspect 5); no plan 113, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 2 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 33 | 1 | 6 | 5 | influent 1, sensor 33 |
| S2-03 | sensor | 40 | 16 | 0 | 24 | 19 | sensor 16 |
| S3-01 | influent | 40 | 27 | 1 | 12 | 6 | influent 27, sensor 1 |
| S3-02 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-03 | influent | 40 | 2 | 0 | 38 | 21 | influent 2 |
| S4-01 | initial_state | 40 | 32 | 0 | 8 | 7 | initial_state 32 |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | 28 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 0 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 4 | - |
| S6-03 | structural | 40 | 0 | 1 | 39 | 3 | sensor 1 |
| S8-01 | sensor | 40 | 8 | 0 | 32 | 23 | sensor 8 |

