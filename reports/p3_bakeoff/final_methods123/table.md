# Frozen on `dev`, scored on `final` (methods 1-3; naming margin 1.75)

## B/B

- 9 statistics entered: `influent.ts_trend:fog`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 2; its bound 2.5%)
- faulted runs: named 75, right 74 -> precision 98.7%, coverage 15.4%
- seconds per run: 0.39
- arbiter: 74 band runs; asked one assay on 5 (named right 0, named wrong 0, cleared rightly 1, cleared a true suspect 4); no plan 69, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 2 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 30 | 0 | 10 | 10 | sensor 30 |
| S2-03 | sensor | 40 | 1 | 0 | 39 | 2 | sensor 1 |
| S3-01 | influent | 40 | 0 | 0 | 40 | 3 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 1 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 6 | influent 1 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | 4 | - |
| S4-02 | initial_state+sensor | 39 | 2 | 0 | 37 | 33 | sensor 2 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | 1 | sensor 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 8 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 1 | - |

## C/B

- 11 statistics entered: `influent.assay_window:thickened_was`, `influent.ts_trend:thickened_was`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 3; its bound 2.5%)
- faulted runs: named 79, right 77 -> precision 97.5%, coverage 16.0%
- seconds per run: 0.33
- arbiter: 102 band runs; asked one assay on 9 (named right 0, named wrong 1, cleared rightly 6, cleared a true suspect 2); no plan 93, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 30 | 0 | 10 | 10 | sensor 30 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 3 | - |
| S3-01 | influent | 40 | 5 | 1 | 34 | 10 | influent 5, structural 1 |
| S3-02 | influent | 40 | 0 | 0 | 40 | 4 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 23 | influent 1 |
| S4-01 | initial_state | 40 | 0 | 1 | 39 | 0 | sensor 1 |
| S4-02 | initial_state+sensor | 40 | 2 | 0 | 38 | 37 | sensor 2 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 0 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 4 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 5 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 2 | - |

## B/C

- 14 statistics entered: `influent.ts_trend:fog`, `initial_state.early:h2_offgas`, `initial_state.early:vfa_ac`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`, `structural.level:vfa_ac`, `structural.level:vfa_pro`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 5; its bound 2.5%)
- faulted runs: named 133, right 131 -> precision 98.5%, coverage 27.3%
- seconds per run: 0.47
- arbiter: 85 band runs; asked one assay on 59 (named right 12, named wrong 0, cleared rightly 10, cleared a true suspect 37); no plan 26, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 5 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 34 | 0 | 6 | 6 | sensor 34 |
| S2-03 | sensor | 40 | 1 | 1 | 38 | 3 | initial_state 1, sensor 1 |
| S3-01 | influent | 40 | 0 | 0 | 40 | 3 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 1 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | 5 | - |
| S4-01 | initial_state | 40 | 3 | 0 | 37 | 33 | initial_state 3 |
| S4-02 | initial_state+sensor | 39 | 32 | 0 | 7 | 7 | sensor 32 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 1 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S6-03 | structural | 40 | 22 | 0 | 18 | 16 | structural 22 |
| S8-01 | sensor | 40 | 0 | 1 | 39 | 1 | initial_state 1 |

## B/A

- 2 statistics entered: `influent.ts_trend:fog`, `sensor.saw:ph`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 35, right 35 -> precision 100.0%, coverage 7.3%
- seconds per run: 0.28
- arbiter: 9 band runs; asked one assay on 0 (named right 0, named wrong 0, cleared rightly 0, cleared a true suspect 0); no plan 9, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 35 | 0 | 5 | 4 | sensor 35 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | 1 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 0 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | 2 | - |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | 0 | - |
| S4-02 | initial_state+sensor | 39 | 0 | 0 | 39 | 1 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 0 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 1 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 0 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 0 | - |

