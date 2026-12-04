# Frozen on `dev`, scored on `variant` (methods 1-3; naming margin 1.75)

## B/B

- 9 statistics entered: `influent.ts_trend:fog`, `sensor.flat:ch4_fraction`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 27, right 26 -> precision 96.3%, coverage 14.4%
- seconds per run: 0.54
- arbiter: 21 band runs; asked one assay on 0 (named right 0, named wrong 0, cleared rightly 0, cleared a true suspect 0); no plan 21, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 9 | 0 | 11 | 6 | sensor 9 |
| S2-02v | sensor | 20 | 16 | 0 | 4 | 4 | sensor 16 |
| S2-03v | sensor | 20 | 1 | 0 | 19 | 2 | sensor 1 |
| S3-01v | influent | 20 | 0 | 0 | 20 | 1 | - |
| S3-02v | influent | 20 | 0 | 0 | 20 | 1 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 4 | - |
| S4-01v | initial_state | 20 | 0 | 0 | 20 | 2 | - |
| S5-02v | parameter | 20 | 0 | 1 | 19 | 0 | sensor 1 |
| S6-03v | structural | 20 | 0 | 0 | 20 | 1 | - |

## C/B

- 11 statistics entered: `influent.assay_window:thickened_was`, `influent.ts_trend:thickened_was`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.step:ph`, `sensor.vph_level`, `sensor.vph_spread`, `structural.yield_level`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 26, right 25 -> precision 96.2%, coverage 13.9%
- seconds per run: 0.50
- arbiter: 24 band runs; asked one assay on 1 (named right 0, named wrong 0, cleared rightly 1, cleared a true suspect 0); no plan 23, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 9 | 0 | 11 | 7 | sensor 9 |
| S2-02v | sensor | 20 | 14 | 0 | 6 | 5 | sensor 14 |
| S2-03v | sensor | 20 | 0 | 0 | 20 | 0 | - |
| S3-01v | influent | 20 | 2 | 0 | 18 | 4 | influent 2 |
| S3-02v | influent | 20 | 0 | 0 | 20 | 0 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 7 | - |
| S4-01v | initial_state | 20 | 0 | 1 | 19 | 0 | sensor 1 |
| S5-02v | parameter | 20 | 0 | 0 | 20 | 0 | - |
| S6-03v | structural | 20 | 0 | 0 | 20 | 1 | - |

## B/C

- 14 statistics entered: `influent.ts_trend:fog`, `initial_state.early:h2_offgas`, `initial_state.early:vfa_ac`, `sensor.flat:ch4_fraction`, `sensor.missing_by_load`, `sensor.missing_clustered`, `sensor.saw:ph`, `sensor.sawc:ph`, `sensor.vph_level`, `sensor.vph_spread`, `sensor.vph_step`, `structural.level:cod_total`, `structural.level:vfa_ac`, `structural.level:vfa_pro`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 36, right 36 -> precision 100.0%, coverage 20.0%
- seconds per run: 0.67
- arbiter: 27 band runs; asked one assay on 12 (named right 0, named wrong 0, cleared rightly 2, cleared a true suspect 10); no plan 15, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 9 | 0 | 11 | 6 | sensor 9 |
| S2-02v | sensor | 20 | 17 | 0 | 3 | 3 | sensor 17 |
| S2-03v | sensor | 20 | 1 | 0 | 19 | 1 | sensor 1 |
| S3-01v | influent | 20 | 0 | 0 | 20 | 2 | - |
| S3-02v | influent | 20 | 0 | 0 | 20 | 1 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 2 | - |
| S4-01v | initial_state | 20 | 0 | 0 | 20 | 3 | - |
| S5-02v | parameter | 20 | 0 | 0 | 20 | 1 | - |
| S6-03v | structural | 20 | 9 | 0 | 11 | 8 | structural 9 |

## B/A

- 2 statistics entered: `influent.ts_trend:fog`, `sensor.saw:ph`
- clean runs naming a fault: 0 of 0 (above the threshold itself: 0; its bound 2.5%)
- faulted runs: named 5, right 5 -> precision 100.0%, coverage 2.8%
- seconds per run: 0.41
- arbiter: 13 band runs; asked one assay on 0 (named right 0, named wrong 0, cleared rightly 0, cleared a true suspect 0); no plan 13, no budget 0, no book 0

| scenario | truth | runs | right | wrong fault | abstain | in the band | named as |
|---|---|---|---|---|---|---|---|
| S2-01v | sensor | 20 | 5 | 0 | 15 | 13 | sensor 5 |
| S2-02v | sensor | 20 | 0 | 0 | 20 | 0 | - |
| S2-03v | sensor | 20 | 0 | 0 | 20 | 0 | - |
| S3-01v | influent | 20 | 0 | 0 | 20 | 0 | - |
| S3-02v | influent | 20 | 0 | 0 | 20 | 0 | - |
| S3-03v | influent | 20 | 0 | 0 | 20 | 0 | - |
| S4-01v | initial_state | 20 | 0 | 0 | 20 | 0 | - |
| S5-02v | parameter | 20 | 0 | 0 | 20 | 0 | - |
| S6-03v | structural | 20 | 0 | 0 | 20 | 0 | - |

