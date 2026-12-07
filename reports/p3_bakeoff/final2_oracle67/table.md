# Frozen on `dev+dev_oracle`, scored on `final2+final2_oracle` (methods 1-3, twins+signatures; naming margin 1.75)

**ORACLE UPPER BOUND, not a workflow result.** The twins and signatures in these tables are built with the truth model and the generator's distributions (`scripts/p3_bakeoff/oracle.py`), which no workflow is given.

## B/B

- 11 statistics entered: `influent.ts_trend:fog`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 2; its bound 2.5%)
- faulted runs: named 93, right 92 -> precision 98.9%, coverage 19.2%
- seconds per run: 13.96
- arbiter: 80 band runs; asked one assay on 15 (named right 4, named wrong 0, cleared rightly 1, cleared a true suspect 10); no plan 65, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 2 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 33 | 0 | 7 | 7 | sensor 33 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 1 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 4 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 7 | influent 1 |
| S4-01 | initial_state | 40 | 17 | 0 | 23 | 14 | initial_state 17 |
| S4-02 | initial_state+sensor | 40 | 2 | 0 | 38 | 34 | sensor 2 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | 2 | sensor 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 2 | - |

## C/B

- 18 statistics entered: `influent.assay_window:thickened_was`, `influent.sig_composition`, `influent.ts_trend:thickened_was`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:gas_flow`, `sensor.sig_step:ph`, `sensor.step:ph`, `sensor.twin_gas_step_alone`, `sensor.twin_step:gas_flow`, `sensor.twin_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 1 of 80 (above the threshold itself: 10; its bound 2.5%)
- faulted runs: named 147, right 145 -> precision 98.6%, coverage 30.2%
- seconds per run: 11.52
- arbiter: 143 band runs; asked one assay on 5 (named right 1, named wrong 0, cleared rightly 1, cleared a true suspect 3); no plan 138, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 5 | - |
| S1-01 | none | 40 | 0 | 1 | 39 | 4 | sensor 1 |
| S2-01 | sensor | 40 | 40 | 0 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 34 | 0 | 6 | 5 | sensor 34 |
| S2-03 | sensor | 40 | 9 | 0 | 31 | 25 | sensor 9 |
| S3-01 | influent | 40 | 22 | 0 | 18 | 10 | influent 22 |
| S3-02 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-03 | influent | 40 | 2 | 1 | 37 | 26 | influent 2, sensor 1 |
| S4-01 | initial_state | 40 | 36 | 0 | 4 | 4 | initial_state 36 |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | 35 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 1 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S6-03 | structural | 40 | 0 | 1 | 39 | 3 | sensor 1 |
| S8-01 | sensor | 40 | 2 | 0 | 38 | 22 | sensor 2 |

