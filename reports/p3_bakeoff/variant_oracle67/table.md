# Frozen on `dev+dev_oracle`, scored on `variant+variant_oracle` (methods 1-3, twins+signatures; naming margin 1.75)

**ORACLE UPPER BOUND, not a workflow result.** The twins and signatures in these tables are built with the truth model and the generator's distributions (`scripts/p3_bakeoff/oracle.py`), which no workflow is given.

## B/B

- 11 statistics entered: `influent.ts_trend:fog`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 26, right 25 -> precision 96.2%, coverage 13.9%
- seconds per run: 9.99
- arbiter: 21 band runs; asked one assay on 1 (named right 0, named wrong 0, cleared rightly 0, cleared a true suspect 1); no plan 20, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 8 | 0 | 12 | 7 | sensor 8 |
| S2-02v | sensor | 20 | 16 | 0 | 4 | 4 | sensor 16 |
| S2-03v | sensor | 20 | 1 | 0 | 19 | 2 | sensor 1 |
| S3-01v | influent | 20 | 0 | 0 | 20 | 1 | - |
| S3-02v | influent | 20 | 0 | 0 | 20 | 1 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 2 | - |
| S4-01v | initial_state | 20 | 0 | 0 | 20 | 3 | - |
| S5-02v | parameter | 20 | 0 | 1 | 19 | 0 | sensor 1 |
| S6-03v | structural | 20 | 0 | 0 | 20 | 1 | - |

## C/B

- 18 statistics entered: `influent.assay_window:thickened_was`, `influent.sig_composition`, `influent.ts_trend:thickened_was`, `initial_state.sig_biomass`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.sig_step:gas_flow`, `sensor.sig_step:ph`, `sensor.step:ph`, `sensor.twin_gas_step_alone`, `sensor.twin_step:gas_flow`, `sensor.twin_step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 36, right 35 -> precision 97.2%, coverage 19.4%
- seconds per run: 9.64
- arbiter: 46 band runs; asked one assay on 11 (named right 1, named wrong 0, cleared rightly 1, cleared a true suspect 9); no plan 35, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 9 | 0 | 11 | 7 | sensor 9 |
| S2-02v | sensor | 20 | 14 | 0 | 6 | 5 | sensor 14 |
| S2-03v | sensor | 20 | 1 | 0 | 19 | 11 | sensor 1 |
| S3-01v | influent | 20 | 11 | 0 | 9 | 5 | influent 11 |
| S3-02v | influent | 20 | 0 | 0 | 20 | 0 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 6 | - |
| S4-01v | initial_state | 20 | 0 | 1 | 19 | 10 | sensor 1 |
| S5-02v | parameter | 20 | 0 | 0 | 20 | 0 | - |
| S6-03v | structural | 20 | 0 | 0 | 20 | 2 | - |

