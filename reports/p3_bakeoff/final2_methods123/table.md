# Frozen on `dev`, scored on `final2` (methods 1-3; naming margin 1.75)

## B/B

- 9 statistics entered: `influent.ts_trend:fog`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 3; its bound 2.5%)
- faulted runs: named 79, right 78 -> precision 98.7%, coverage 16.2%
- seconds per run: 0.55
- arbiter: 73 band runs; asked one assay on 5 (named right 0, named wrong 0, cleared rightly 1, cleared a true suspect 4); no plan 68, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 2 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 1 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 33 | 0 | 7 | 7 | sensor 33 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 1 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 3 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | 7 | influent 1 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | 4 | - |
| S4-02 | initial_state+sensor | 40 | 5 | 0 | 35 | 33 | sensor 5 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | 2 | sensor 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | 4 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 4 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 4 | - |

## C/B

- 11 statistics entered: `influent.assay_window:thickened_was`, `influent.ts_trend:thickened_was`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 1 of 80 (above the threshold itself: 7; its bound 2.5%)
- faulted runs: named 85, right 83 -> precision 97.6%, coverage 17.3%
- seconds per run: 0.54
- arbiter: 109 band runs; asked one assay on 6 (named right 0, named wrong 0, cleared rightly 5, cleared a true suspect 1); no plan 103, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S1-01 | none | 40 | 0 | 1 | 39 | 3 | sensor 1 |
| S2-01 | sensor | 40 | 39 | 0 | 1 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 34 | 0 | 6 | 5 | sensor 34 |
| S2-03 | sensor | 40 | 1 | 0 | 39 | 8 | sensor 1 |
| S3-01 | influent | 40 | 6 | 0 | 34 | 13 | influent 6 |
| S3-02 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-03 | influent | 40 | 3 | 1 | 36 | 26 | influent 3, sensor 1 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | 4 | - |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | 35 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 1 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 3 | - |
| S6-03 | structural | 40 | 0 | 1 | 39 | 4 | sensor 1 |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 3 | - |

## B/C

- 14 statistics entered: `influent.ts_trend:fog`, `initial_state.early:h2_offgas`, `initial_state.early:vfa_ac`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`, `structural.level:vfa_ac`, `structural.level:vfa_pro`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 4; its bound 2.5%)
- faulted runs: named 141, right 139 -> precision 98.6%, coverage 29.0%
- seconds per run: 0.68
- arbiter: 73 band runs; asked one assay on 44 (named right 10, named wrong 0, cleared rightly 7, cleared a true suspect 27); no plan 29, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 3 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 1 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 35 | 0 | 5 | 5 | sensor 35 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 1 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 1 | - |
| S3-02 | influent | 40 | 0 | 1 | 39 | 3 | initial_state 1 |
| S3-03 | influent | 40 | 0 | 0 | 40 | 8 | - |
| S4-01 | initial_state | 40 | 3 | 0 | 37 | 31 | initial_state 3 |
| S4-02 | initial_state+sensor | 40 | 35 | 0 | 5 | 5 | sensor 35 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | 1 | sensor 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | 2 | - |
| S6-03 | structural | 40 | 26 | 0 | 14 | 11 | structural 26 |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 1 | - |

## B/A

- 2 statistics entered: `influent.ts_trend:fog`, `sensor.saw:ph`
- clean runs naming a fault: 0 of 80 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 37, right 37 -> precision 100.0%, coverage 7.7%
- seconds per run: 0.40
- arbiter: 8 band runs; asked one assay on 0 (named right 0, named wrong 0, cleared rightly 0, cleared a true suspect 0); no plan 8, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | 0 | - |
| S2-01 | sensor | 40 | 37 | 0 | 3 | 2 | sensor 37 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | 0 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | 0 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | 0 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | 4 | - |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | 1 | - |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | 0 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | 0 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | 0 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | 1 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | 0 | - |

