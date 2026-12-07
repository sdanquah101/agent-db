# Frozen on `dev+dev_oracle`, scored on `final+final_oracle` (methods 1-3, twins+signatures; naming margin 1.75)

**ORACLE UPPER BOUND, not a workflow result.** The twins and signatures in these tables are built with the truth model and the generator's distributions (`scripts/p3_bakeoff/oracle.py`), which no workflow is given.

## B/B

- 11 statistics entered: `influent.ts_trend:fog`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 2; its bound 2.5%)
- faulted runs: named 91, right 90 -> precision 98.9%, coverage 18.8%
- seconds per run: 10.92
- arbiter: 83 band runs; asked one assay on 18 (named right 4, named wrong 0, cleared rightly 2, cleared a true suspect 12); no plan 65, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 2 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 30 | 0 | 10 | 10 | sensor 30 |
| S2-03 | sensor | 40 | 1 | 0 | 39 | 2 | sensor 1 |
| S3-01 | influent | 40 | 0 | 0 | 40 | 3 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 2 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 6 | influent 1 |
| S4-01 | initial_state | 40 | 16 | 0 | 24 | 13 | initial_state 16 |
| S4-02 | initial_state+sensor | 39 | 2 | 0 | 37 | 32 | sensor 2 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | 1 | sensor 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | 4 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 7 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 1 | - |

## C/B

- 18 statistics entered: `influent.assay_window:thickened_was`, `influent.sig_composition`, `influent.ts_trend:thickened_was`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:gas_flow`, `sensor.sig_step:ph`, `sensor.step:ph`, `sensor.twin_gas_step_alone`, `sensor.twin_step:gas_flow`, `sensor.twin_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 3; its bound 2.5%)
- faulted runs: named 153, right 153 -> precision 100.0%, coverage 31.9%
- seconds per run: 7.53
- arbiter: 136 band runs; asked one assay on 7 (named right 2, named wrong 0, cleared rightly 3, cleared a true suspect 2); no plan 129, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 30 | 0 | 10 | 10 | sensor 30 |
| S2-03 | sensor | 40 | 11 | 0 | 29 | 18 | sensor 11 |
| S3-01 | influent | 40 | 26 | 0 | 14 | 8 | influent 26 |
| S3-02 | influent | 40 | 0 | 0 | 40 | 6 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 22 | influent 1 |
| S4-01 | initial_state | 40 | 37 | 0 | 3 | 2 | initial_state 37 |
| S4-02 | initial_state+sensor | 40 | 2 | 0 | 38 | 36 | sensor 2 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 1 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 5 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 6 | - |
| S8-01 | sensor | 40 | 7 | 0 | 33 | 18 | sensor 7 |

