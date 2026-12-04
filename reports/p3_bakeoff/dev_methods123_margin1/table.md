# P3 bake-off: `dev`

## Cell B/B

### Statistic set `all`

**B/B** — 80 clean, 480 faulted; 57 statistics; threshold z = 2.94; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 5 of 80; clean runs above the threshold itself: 1
- faulted runs: named 92, right 91 -> precision 98.9%, coverage 19.0%
- seconds per run: 0.68

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | influent 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 39 | 0 | 1 | sensor 39 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S3-02 | influent | 40 | 0 | 0 | 40 | - |
| S3-03 | influent | 40 | 3 | 0 | 37 | influent 3 |
| S4-01 | initial_state | 40 | 1 | 0 | 39 | initial_state 1 |
| S4-02 | initial_state+sensor | 40 | 7 | 0 | 33 | initial_state 1, sensor 6 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 1 | 39 | initial_state 1 |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `method1_virtual_ph`

**B/B** — 80 clean, 480 faulted; 4 statistics; threshold z = 1.61; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 3 of 80; clean runs above the threshold itself: 1
- faulted runs: named 54, right 44 -> precision 81.5%, coverage 9.2%
- seconds per run: 0.68

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 37 | 0 | 3 | sensor 37 |
| S2-02 | sensor | 40 | 1 | 0 | 39 | sensor 1 |
| S2-03 | sensor | 40 | 1 | 0 | 39 | sensor 1 |
| S3-01 | influent | 40 | 0 | 3 | 37 | sensor 3 |
| S3-02 | influent | 40 | 0 | 4 | 36 | sensor 4 |
| S3-03 | influent | 40 | 0 | 0 | 40 | - |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 4 | 0 | 36 | sensor 4 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 2 | 38 | sensor 2 |
| S6-03 | structural | 40 | 0 | 1 | 39 | sensor 1 |
| S8-01 | sensor | 40 | 1 | 0 | 39 | sensor 1 |

### Statistic set `method2_sawtooth`

**B/B** — 80 clean, 480 faulted; 20 statistics; threshold z = 2.08; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 6 of 80; clean runs above the threshold itself: 1
- faulted runs: named 104, right 88 -> precision 84.6%, coverage 18.3%
- seconds per run: 0.68

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 39 | 0 | 1 | sensor 39 |
| S2-03 | sensor | 40 | 5 | 0 | 35 | sensor 5 |
| S3-01 | influent | 40 | 0 | 1 | 39 | sensor 1 |
| S3-02 | influent | 40 | 0 | 1 | 39 | sensor 1 |
| S3-03 | influent | 40 | 0 | 2 | 38 | sensor 2 |
| S4-01 | initial_state | 40 | 0 | 4 | 36 | sensor 4 |
| S4-02 | initial_state+sensor | 40 | 1 | 0 | 39 | sensor 1 |
| S5-02 | parameter | 40 | 0 | 2 | 38 | sensor 2 |
| S6-02 | structural | 40 | 0 | 3 | 37 | sensor 3 |
| S6-03 | structural | 40 | 0 | 3 | 37 | sensor 3 |
| S8-01 | sensor | 40 | 3 | 0 | 37 | sensor 3 |

### Statistic set `method3_balances`

**B/B** — 80 clean, 480 faulted; 33 statistics; threshold z = 2.44; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 5 of 80; clean runs above the threshold itself: 1
- faulted runs: named 29, right 26 -> precision 89.7%, coverage 5.4%
- seconds per run: 0.68

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | influent 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 0 | 1 | 39 | initial_state 1 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S3-02 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S3-03 | influent | 40 | 5 | 0 | 35 | influent 5 |
| S4-01 | initial_state | 40 | 2 | 0 | 38 | initial_state 2 |
| S4-02 | initial_state+sensor | 40 | 17 | 0 | 23 | initial_state 1, sensor 16 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | influent 1 |
| S6-02 | structural | 40 | 0 | 1 | 39 | initial_state 1 |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `core`

**B/B** — 80 clean, 480 faulted; 14 statistics; threshold z = 1.77; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 5 of 80; clean runs above the threshold itself: 1
- faulted runs: named 153, right 142 -> precision 92.8%, coverage 29.6%
- seconds per run: 0.68

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-03 | sensor | 40 | 3 | 1 | 36 | influent 1, sensor 3 |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 1 | 1 | 38 | influent 1, structural 1 |
| S3-03 | influent | 40 | 18 | 0 | 22 | influent 18 |
| S4-01 | initial_state | 40 | 0 | 2 | 38 | sensor 2 |
| S4-02 | initial_state+sensor | 40 | 31 | 1 | 8 | influent 1, sensor 31 |
| S5-02 | parameter | 40 | 0 | 2 | 38 | influent 1, sensor 1 |
| S6-02 | structural | 40 | 1 | 0 | 39 | structural 1 |
| S6-03 | structural | 40 | 7 | 3 | 30 | sensor 3, structural 7 |
| S8-01 | sensor | 40 | 1 | 1 | 38 | influent 1, sensor 1 |

### Beside it: P0 (committed sweep, replicate 0)

P0 names the right fault in 1 of 9 of this cell's faulted scenarios (one run each).

| scenario | truth | P0's label | right |
|---|---|---|---|
| S0-01 | none | none | yes |
| S1-01 | none | none | yes |
| S2-01 | sensor | none | no |
| S2-02 | sensor | sensor | yes |
| S2-03 | sensor | parameter | no |
| S3-01 | influent | none | no |
| S3-02 | influent | none | no |
| S3-03 | influent | none | no |
| S4-01 | state | none | no |
| S4-02 | state+sensor | none | no |
| S5-02 | parameter | none | no |

### Single-statistic power

Runs of each scenario beyond every clean run's value of the statistic (statistics with no such run are left out).

| statistic | clean max z | scenarios (beyond/runs) |
|---|---|---|
| `influent.assay_window:fog` | 2.8 | S2-01 1/40, S3-01 2/40, S3-02 1/40, S4-01 1/40, S8-01 1/40 |
| `influent.assay_window:high_strength_waste` | 3.0 | S2-01 1/40, S2-02 1/40, S2-03 1/40, S3-01 2/40, S3-02 1/40, S4-02 3/40 |
| `influent.assay_window:primary_sludge` | 3.0 | S6-02 1/40 |
| `influent.assay_window:thickened_was` | 3.1 | S2-03 1/40, S4-02 1/40, S8-01 1/40 |
| `influent.feed_window:high_strength_waste` | 2.8 | S2-01 1/40, S2-03 1/40, S3-02 1/40, S3-03 1/40, S4-02 1/40, S6-02 1/40, S8-01 1/40 |
| `influent.feed_window:primary_sludge` | 4.8 | S2-03 1/40 |
| `influent.feed_window:thickened_was` | 3.1 | S2-03 1/40, S3-03 1/40, S4-02 1/40, S5-02 1/40, S6-02 1/40, S8-01 1/40 |
| `influent.gas_burst` | 2.0 | S2-01 3/40, S2-02 1/40, S2-03 1/40, S3-01 2/40, S3-02 3/40, S3-03 1/40, S4-01 3/40, S4-02 2/40, S5-02 3/40, S6-02 4/40, S6-03 3/40, S8-01 4/40 |
| `influent.ts_trend:fog` | 2.6 | S2-01 1/40, S2-02 1/40, S3-02 1/40, S3-03 19/40, S4-02 2/40, S5-02 3/40, S8-01 1/40 |
| `influent.ts_trend:high_strength_waste` | 2.1 | S2-01 1/40, S2-03 1/40, S3-01 1/40, S4-01 1/40, S4-02 1/40 |
| `influent.ts_trend:primary_sludge` | 3.3 | S2-02 1/40, S6-03 1/40 |
| `influent.ts_trend:thickened_was` | 2.3 | S4-01 1/40, S6-02 1/40 |
| `initial_state.early:ch4_fraction` | 5.0 | S6-02 1/40 |
| `initial_state.early:cod_total` | 2.9 | S2-02 1/40, S3-02 1/40, S4-01 2/40, S4-02 1/40, S6-02 1/40 |
| `initial_state.early:ph` | 2.2 | S3-01 2/40, S4-01 1/40 |
| `initial_state.early:tan` | 2.5 | S2-01 1/40, S2-03 1/40, S3-01 1/40, S4-01 3/40, S4-02 1/40, S6-03 1/40, S8-01 1/40 |
| `initial_state.early:vfa_total` | 3.0 | S4-01 2/40, S8-01 1/40 |
| `initial_state.early_deficit` | 2.2 | S4-02 1/40, S6-02 1/40 |
| `parameter.gas_solids_opposed` | 3.3 | S2-02 2/40, S3-01 1/40, S3-03 1/40, S4-01 1/40, S4-02 1/40 |
| `sensor.drift:ch4_fraction` | 2.1 | S2-01 4/40, S2-03 4/40, S3-01 1/40, S3-02 1/40, S4-01 5/40, S4-02 3/40, S5-02 1/40, S6-02 2/40, S6-03 3/40 |
| `sensor.drift:gas_flow` | 2.4 | S2-01 1/40, S2-03 1/40, S5-02 1/40, S6-03 1/40 |
| `sensor.drift:ph` | 2.7 | S2-01 6/40, S2-03 1/40, S3-02 1/40, S4-02 2/40, S5-02 1/40, S6-02 1/40 |
| `sensor.drift:temperature` | 3.6 | S2-02 1/40, S3-01 2/40, S3-03 1/40, S4-01 2/40, S8-01 1/40 |
| `sensor.flat:ch4_fraction` | 1.0 | S2-02 40/40 |
| `sensor.fos_alk_step` | 3.6 | S2-03 1/40, S3-01 1/40, S4-02 4/40, S6-02 1/40, S8-01 1/40 |
| `sensor.gas_step` | 3.2 | S2-01 1/40, S2-03 1/40, S6-02 1/40 |
| `sensor.gas_step_alone` | 2.6 | S2-01 1/40, S8-01 2/40 |
| `sensor.missing_by_load` | 2.4 | S2-01 1/40, S2-02 1/40, S4-02 7/40, S8-01 2/40 |
| `sensor.missing_clustered` | 3.0 | S2-02 1/40, S4-01 1/40, S4-02 32/40, S8-01 1/40 |
| `sensor.saw:ch4_fraction` | 3.4 | S3-01 1/40, S3-03 1/40 |
| `sensor.saw:gas_flow` | 2.9 | S2-01 2/40, S3-02 1/40, S3-03 1/40, S4-01 1/40, S6-02 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.saw:ph` | 4.5 | S2-01 40/40, S2-02 1/40, S2-03 3/40, S4-01 1/40, S5-02 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.saw:temperature` | 2.5 | S3-01 1/40 |
| `sensor.sawc:gas_flow` | 3.3 | S3-03 1/40, S4-01 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.sawc:ph` | 2.6 | S2-01 38/40, S2-02 2/40, S2-03 4/40, S3-01 3/40, S3-02 4/40, S3-03 4/40, S4-02 5/40, S5-02 1/40, S6-02 2/40, S6-03 4/40, S8-01 2/40 |
| `sensor.sawc:temperature` | 1.6 | S2-01 3/40, S2-02 1/40, S2-03 4/40, S3-01 2/40, S3-03 1/40, S4-01 3/40, S4-02 1/40, S5-02 1/40, S6-02 3/40, S8-01 1/40 |
| `sensor.step:ch4_fraction` | 3.9 | S2-03 1/40, S4-01 1/40, S6-02 1/40, S6-03 1/40 |
| `sensor.step:gas_flow` | 2.7 | S2-01 1/40, S2-03 1/40, S3-01 2/40, S3-03 3/40, S4-01 2/40, S4-02 2/40, S5-02 1/40, S6-02 1/40, S8-01 3/40 |
| `sensor.step:ph` | 2.9 | S2-01 4/40, S2-02 2/40, S2-03 2/40, S3-01 2/40, S3-02 2/40, S3-03 1/40, S4-01 1/40, S4-02 2/40, S5-02 3/40, S6-02 1/40, S6-03 2/40, S8-01 1/40 |
| `sensor.step:temperature` | 2.7 | S2-01 1/40, S3-01 2/40, S3-02 1/40 |
| `sensor.vph_level` | 2.4 | S2-01 36/40 |
| `sensor.vph_spread` | 2.0 | S2-01 28/40, S6-03 1/40 |
| `sensor.vph_step` | 2.7 | S2-01 12/40, S2-03 3/40, S3-01 4/40, S3-02 2/40, S3-03 1/40, S5-02 1/40, S6-03 1/40 |
| `structural.flow_slope` | 1.8 | S2-02 5/40, S2-03 2/40, S3-01 1/40, S3-02 1/40, S3-03 1/40, S4-01 1/40, S4-02 1/40, S5-02 4/40, S6-02 1/40, S6-03 2/40 |
| `structural.level:alkalinity` | 2.6 | S2-01 1/40, S3-02 1/40, S3-03 2/40, S4-01 1/40, S6-03 1/40 |
| `structural.level:ch4_fraction` | 2.1 | S2-03 2/40, S3-01 3/40, S3-02 1/40, S3-03 1/40, S4-02 2/40, S5-02 1/40, S6-02 1/40 |
| `structural.level:cod_total` | 1.7 | S2-01 2/40, S2-02 1/40, S3-01 3/40, S3-02 3/40, S3-03 3/40, S4-02 1/40, S6-02 1/40, S6-03 10/40, S8-01 1/40 |
| `structural.level:ph` | 2.3 | S2-01 5/40, S2-02 1/40, S3-03 2/40, S4-01 1/40, S6-03 1/40 |
| `structural.level:vfa_total` | 2.9 | S2-01 1/40, S3-03 2/40, S6-03 1/40 |
| `structural.yield_level` | 1.8 | S2-01 2/40, S2-03 6/40, S3-02 1/40, S4-01 2/40, S4-02 1/40, S6-02 1/40, S6-03 7/40, S8-01 4/40 |

## Cell B/C

### Statistic set `all`

**B/C** — 80 clean, 480 faulted; 71 statistics; threshold z = 3.32; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 2 of 80; clean runs above the threshold itself: 1
- faulted runs: named 145, right 144 -> precision 99.3%, coverage 30.0%
- seconds per run: 0.84

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 35 | 0 | 5 | sensor 35 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S4-01 | initial_state | 40 | 9 | 0 | 31 | initial_state 9 |
| S4-02 | initial_state+sensor | 40 | 34 | 0 | 6 | initial_state 2, sensor 32 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | - |
| S6-03 | structural | 40 | 25 | 1 | 14 | initial_state 1, structural 25 |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `method1_virtual_ph`

**B/C** — 80 clean, 480 faulted; 5 statistics; threshold z = 1.67; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 9 of 80; clean runs above the threshold itself: 1
- faulted runs: named 54, right 47 -> precision 87.0%, coverage 9.8%
- seconds per run: 0.84

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 37 | 0 | 3 | sensor 37 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 4 | 0 | 36 | sensor 4 |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 0 | 4 | 36 | sensor 4 |
| S3-03 | influent | 40 | 0 | 1 | 39 | sensor 1 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 4 | 0 | 36 | sensor 4 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 1 | 39 | sensor 1 |
| S6-03 | structural | 40 | 0 | 1 | 39 | sensor 1 |
| S8-01 | sensor | 40 | 2 | 0 | 38 | sensor 2 |

### Statistic set `method2_sawtooth`

**B/C** — 80 clean, 480 faulted; 25 statistics; threshold z = 3.32; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 2 of 80; clean runs above the threshold itself: 1
- faulted runs: named 76, right 76 -> precision 100.0%, coverage 15.8%
- seconds per run: 0.84

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 35 | 0 | 5 | sensor 35 |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | - |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 1 | 0 | 39 | sensor 1 |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `method3_balances`

**B/C** — 80 clean, 480 faulted; 41 statistics; threshold z = 2.22; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 7 of 80; clean runs above the threshold itself: 1
- faulted runs: named 129, right 117 -> precision 90.7%, coverage 24.4%
- seconds per run: 0.84

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | initial_state 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 0 | 2 | 38 | influent 1, initial_state 1 |
| S2-02 | sensor | 40 | 0 | 1 | 39 | influent 1 |
| S2-03 | sensor | 40 | 0 | 2 | 38 | initial_state 2 |
| S3-01 | influent | 40 | 1 | 1 | 38 | influent 1, sensor 1 |
| S3-02 | influent | 40 | 1 | 1 | 38 | influent 1, initial_state 1 |
| S3-03 | influent | 40 | 7 | 1 | 32 | influent 7, initial_state 1 |
| S4-01 | initial_state | 40 | 31 | 0 | 9 | initial_state 31 |
| S4-02 | initial_state+sensor | 40 | 39 | 0 | 1 | initial_state 2, sensor 37 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | initial_state 1 |
| S6-02 | structural | 40 | 1 | 1 | 38 | initial_state 1, structural 1 |
| S6-03 | structural | 40 | 36 | 1 | 3 | initial_state 1, structural 36 |
| S8-01 | sensor | 40 | 1 | 1 | 38 | initial_state 1, sensor 1 |

### Statistic set `core`

**B/C** — 80 clean, 480 faulted; 19 statistics; threshold z = 2.00; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 4 of 80; clean runs above the threshold itself: 1
- faulted runs: named 218, right 204 -> precision 93.6%, coverage 42.5%
- seconds per run: 0.84

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | initial_state 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-02 | sensor | 40 | 40 | 0 | 0 | sensor 40 |
| S2-03 | sensor | 40 | 2 | 2 | 36 | initial_state 2, sensor 2 |
| S3-01 | influent | 40 | 0 | 2 | 38 | sensor 2 |
| S3-02 | influent | 40 | 1 | 2 | 37 | influent 1, initial_state 1, structural 1 |
| S3-03 | influent | 40 | 10 | 2 | 28 | influent 10, initial_state 2 |
| S4-01 | initial_state | 40 | 34 | 1 | 5 | initial_state 34, sensor 1 |
| S4-02 | initial_state+sensor | 40 | 39 | 0 | 1 | initial_state 2, sensor 37 |
| S5-02 | parameter | 40 | 0 | 2 | 38 | initial_state 2 |
| S6-02 | structural | 40 | 1 | 1 | 38 | initial_state 1, structural 1 |
| S6-03 | structural | 40 | 37 | 1 | 2 | initial_state 1, structural 37 |
| S8-01 | sensor | 40 | 0 | 1 | 39 | initial_state 1 |

### Beside it: P0 (committed sweep, replicate 0)

P0 names the right fault in 1 of 9 of this cell's faulted scenarios (one run each).

| scenario | truth | P0's label | right |
|---|---|---|---|
| S0-01 | none | none | yes |
| S1-01 | none | none | yes |
| S2-01 | sensor | none | no |
| S2-02 | sensor | sensor | yes |
| S2-03 | sensor | none | no |
| S3-01 | influent | none | no |
| S3-02 | influent | none | no |
| S3-03 | influent | none | no |
| S4-01 | state | none | no |
| S4-02 | state+sensor | none | no |
| S5-02 | parameter | none | no |

### Single-statistic power

Runs of each scenario beyond every clean run's value of the statistic (statistics with no such run are left out).

| statistic | clean max z | scenarios (beyond/runs) |
|---|---|---|
| `influent.assay_window:fog` | 2.8 | S2-01 1/40, S3-01 2/40, S3-02 1/40, S4-01 1/40, S8-01 1/40 |
| `influent.assay_window:high_strength_waste` | 3.0 | S2-01 1/40, S2-02 1/40, S2-03 1/40, S3-01 2/40, S3-02 1/40, S4-02 3/40 |
| `influent.assay_window:primary_sludge` | 3.0 | S6-02 1/40 |
| `influent.assay_window:thickened_was` | 3.1 | S2-03 1/40, S4-02 1/40, S8-01 1/40 |
| `influent.feed_window:high_strength_waste` | 2.7 | S2-01 2/40, S3-02 1/40, S3-03 1/40, S4-02 1/40, S6-02 1/40, S8-01 2/40 |
| `influent.feed_window:primary_sludge` | 3.5 | S2-01 1/40, S2-03 2/40, S4-02 2/40, S8-01 3/40 |
| `influent.feed_window:thickened_was` | 2.4 | S2-01 2/40, S2-02 1/40, S2-03 1/40, S3-01 2/40, S3-02 1/40, S3-03 1/40, S4-01 2/40, S4-02 3/40, S5-02 2/40, S6-02 1/40, S6-03 1/40, S8-01 5/40 |
| `influent.gas_burst` | 3.2 | S2-01 2/40, S2-02 1/40, S3-02 1/40, S5-02 2/40, S6-02 1/40, S6-03 2/40, S8-01 1/40 |
| `influent.ts_trend:fog` | 2.6 | S2-01 1/40, S2-02 1/40, S3-02 1/40, S3-03 19/40, S4-02 2/40, S5-02 3/40, S8-01 1/40 |
| `influent.ts_trend:high_strength_waste` | 2.1 | S2-01 1/40, S2-03 1/40, S3-01 1/40, S4-01 1/40, S4-02 1/40 |
| `influent.ts_trend:primary_sludge` | 3.3 | S2-02 1/40, S6-03 1/40 |
| `influent.ts_trend:thickened_was` | 2.3 | S4-01 1/40, S6-02 1/40 |
| `initial_state.early:ch4_fraction` | 4.8 | S6-02 1/40 |
| `initial_state.early:cod_total` | 3.2 | S2-02 1/40, S3-02 1/40, S4-01 2/40, S4-02 1/40, S6-02 1/40 |
| `initial_state.early:digestate_vs` | 4.2 | S4-01 4/40, S4-02 1/40, S6-03 1/40 |
| `initial_state.early:h2_offgas` | 3.4 | S2-03 2/40, S3-02 1/40, S3-03 1/40, S4-01 29/40, S4-02 2/40, S5-02 1/40, S6-03 1/40, S8-01 1/40 |
| `initial_state.early:ph` | 2.0 | S3-01 1/40, S4-01 1/40, S8-01 1/40 |
| `initial_state.early:tan` | 3.3 | S2-01 1/40, S3-01 1/40, S4-01 1/40, S4-02 1/40, S8-01 1/40 |
| `initial_state.early:vfa_ac` | 2.4 | S2-02 1/40, S2-03 1/40, S3-03 1/40, S4-01 11/40, S4-02 1/40, S6-02 1/40 |
| `initial_state.early:vfa_pro` | 3.3 | S3-02 1/40, S4-01 3/40, S4-02 1/40 |
| `initial_state.early:vfa_total` | 3.2 | S4-01 2/40, S8-01 1/40 |
| `initial_state.early_deficit` | 1.9 | S3-02 1/40, S4-02 1/40, S6-02 1/40 |
| `parameter.gas_solids_opposed` | 2.7 | S2-02 2/40, S3-01 1/40, S3-02 1/40, S4-01 1/40, S4-02 1/40, S6-02 2/40 |
| `sensor.cod_vs_step` | 3.1 | S2-02 1/40, S2-03 2/40, S3-03 1/40, S4-01 2/40, S4-02 2/40, S6-03 1/40, S8-01 1/40 |
| `sensor.drift:ch4_fraction` | 2.3 | S2-01 4/40, S2-03 4/40, S3-01 2/40, S4-01 5/40, S4-02 3/40, S5-02 1/40, S6-02 2/40, S6-03 2/40 |
| `sensor.drift:gas_flow` | 2.6 | S2-01 1/40, S2-03 1/40, S5-02 1/40 |
| `sensor.drift:h2_offgas` | 3.9 | S4-01 1/40 |
| `sensor.drift:ph` | 2.5 | S2-01 6/40, S2-03 1/40, S3-02 1/40, S4-02 2/40, S5-02 1/40, S6-02 1/40 |
| `sensor.drift:temperature` | 3.7 | S2-02 1/40, S3-01 2/40, S4-01 2/40, S8-01 1/40 |
| `sensor.flat:ch4_fraction` | 1.0 | S2-02 40/40 |
| `sensor.fos_alk_step` | 3.6 | S2-02 1/40, S2-03 1/40, S3-02 1/40, S4-02 4/40, S6-02 1/40, S8-01 1/40 |
| `sensor.gas_step` | 2.4 | S2-01 2/40, S2-03 2/40, S3-02 1/40, S3-03 1/40, S4-01 1/40, S4-02 1/40, S6-02 2/40 |
| `sensor.gas_step_alone` | 1.9 | S2-01 3/40, S2-03 1/40, S3-01 1/40, S3-02 2/40, S3-03 1/40, S4-02 1/40, S6-02 2/40, S8-01 5/40 |
| `sensor.missing_by_load` | 2.4 | S2-01 2/40, S3-01 1/40, S3-02 1/40, S4-02 22/40, S8-01 1/40 |
| `sensor.missing_clustered` | 2.4 | S2-01 1/40, S2-02 1/40, S2-03 1/40, S3-01 4/40, S3-02 3/40, S3-03 2/40, S4-01 2/40, S4-02 39/40, S5-02 2/40, S6-02 2/40, S6-03 3/40, S8-01 1/40 |
| `sensor.saw:ch4_fraction` | 3.6 | S3-03 1/40 |
| `sensor.saw:gas_flow` | 2.4 | S2-01 2/40, S3-01 1/40, S3-02 1/40, S3-03 4/40, S4-01 3/40, S5-02 3/40, S6-02 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.saw:h2_offgas` | 4.6 | S6-03 1/40 |
| `sensor.saw:ph` | 3.8 | S2-01 40/40, S2-02 3/40, S2-03 3/40, S3-01 3/40, S3-03 1/40, S4-01 2/40, S4-02 3/40, S6-03 2/40, S8-01 3/40 |
| `sensor.saw:temperature` | 2.9 | S3-01 1/40 |
| `sensor.sawc:gas_flow` | 3.0 | S3-03 1/40, S4-01 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.sawc:h2_offgas` | 2.9 | S4-02 2/40 |
| `sensor.sawc:ph` | 2.4 | S2-01 38/40, S2-02 4/40, S2-03 9/40, S3-01 3/40, S3-02 2/40, S3-03 3/40, S4-02 5/40, S5-02 3/40, S6-02 1/40, S6-03 4/40, S8-01 3/40 |
| `sensor.sawc:temperature` | 2.0 | S2-01 3/40, S2-02 3/40, S2-03 4/40, S3-01 2/40, S3-02 1/40, S3-03 1/40, S4-01 2/40, S4-02 1/40, S5-02 5/40, S6-02 4/40, S8-01 1/40 |
| `sensor.step:ch4_fraction` | 4.3 | S4-01 1/40, S6-02 1/40, S6-03 1/40 |
| `sensor.step:gas_flow` | 2.4 | S2-01 1/40, S2-03 1/40, S3-01 2/40, S3-03 3/40, S4-01 3/40, S4-02 1/40, S5-02 1/40, S6-02 2/40, S6-03 1/40, S8-01 3/40 |
| `sensor.step:ph` | 3.1 | S2-01 4/40, S2-02 1/40, S2-03 2/40, S3-01 2/40, S3-02 2/40, S3-03 1/40, S4-01 1/40, S4-02 2/40, S5-02 2/40, S6-02 1/40, S6-03 2/40 |
| `sensor.step:temperature` | 2.7 | S2-01 1/40, S3-01 2/40, S3-02 1/40 |
| `sensor.vph_level` | 3.1 | S2-01 35/40, S8-01 1/40 |
| `sensor.vph_spread` | 2.3 | S2-01 25/40 |
| `sensor.vph_step` | 2.1 | S2-01 21/40, S2-02 2/40, S2-03 4/40, S3-01 1/40, S3-02 4/40, S3-03 2/40, S4-01 1/40, S4-02 1/40, S5-02 1/40, S6-02 1/40, S6-03 3/40, S8-01 2/40 |
| `structural.level:alkalinity` | 2.5 | S2-01 1/40, S3-02 1/40, S3-03 2/40, S4-01 1/40, S6-03 1/40 |
| `structural.level:ch4_fraction` | 2.2 | S2-03 1/40, S3-01 3/40, S3-02 1/40, S3-03 1/40, S4-02 2/40, S6-02 1/40 |
| `structural.level:cod_total` | 1.9 | S2-01 2/40, S3-01 3/40, S3-02 2/40, S3-03 2/40, S6-02 1/40, S6-03 10/40 |
| `structural.level:digestate_vs` | 2.2 | S2-01 2/40, S3-01 2/40, S3-02 2/40, S4-02 2/40, S6-02 1/40, S6-03 6/40, S8-01 1/40 |
| `structural.level:h2_offgas` | 2.7 | S2-01 1/40, S4-01 2/40, S6-02 1/40 |
| `structural.level:ph` | 2.2 | S2-01 5/40, S2-02 1/40, S3-03 2/40, S4-01 1/40, S6-03 1/40 |
| `structural.level:vfa_ac` | 3.4 | S3-01 1/40, S3-03 2/40, S4-01 1/40, S5-02 1/40, S6-03 40/40 |
| `structural.level:vfa_pro` | 2.3 | S2-01 3/40, S2-02 1/40, S2-03 2/40, S4-01 2/40, S4-02 1/40, S5-02 1/40, S6-02 1/40, S6-03 16/40, S8-01 1/40 |
| `structural.level:vfa_total` | 2.7 | S2-01 1/40, S3-03 2/40, S6-03 1/40 |
| `structural.yield_level` | 2.4 | S2-01 3/40, S2-03 4/40, S3-01 1/40, S3-02 1/40, S4-01 1/40, S4-02 1/40, S6-02 1/40, S6-03 5/40, S8-01 3/40 |

## Cell B/A

### Statistic set `all`

**B/A** — 80 clean, 480 faulted; 37 statistics; threshold z = 3.37; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 4 of 80; clean runs above the threshold itself: 1
- faulted runs: named 39, right 39 -> precision 100.0%, coverage 8.1%
- seconds per run: 0.49

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 38 | 0 | 2 | sensor 38 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | - |
| S3-03 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `method1_virtual_ph`

**B/A** — 80 clean, 480 faulted; 0 statistics; threshold z = -inf; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 0 of 80 (leave-one-out); cross-validated halves: 0 of 80; clean runs above the threshold itself: 0
- faulted runs: named 0, right 0 -> precision n/a, coverage 0.0%
- seconds per run: 0.49

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 0 | 40 | - |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 0 | 0 | 40 | - |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 0 | 0 | 40 | - |
| S3-03 | influent | 40 | 0 | 0 | 40 | - |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 0 | 0 | 40 | - |
| S5-02 | parameter | 40 | 0 | 0 | 40 | - |
| S6-02 | structural | 40 | 0 | 0 | 40 | - |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `method2_sawtooth`

**B/A** — 80 clean, 480 faulted; 15 statistics; threshold z = 2.22; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 6 of 80; clean runs above the threshold itself: 1
- faulted runs: named 53, right 44 -> precision 83.0%, coverage 9.2%
- seconds per run: 0.49

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 1 | 39 | sensor 1 |
| S3-02 | influent | 40 | 0 | 3 | 37 | sensor 3 |
| S3-03 | influent | 40 | 0 | 0 | 40 | - |
| S4-01 | initial_state | 40 | 0 | 2 | 38 | sensor 2 |
| S4-02 | initial_state+sensor | 40 | 4 | 0 | 36 | sensor 4 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | sensor 1 |
| S6-02 | structural | 40 | 0 | 2 | 38 | sensor 2 |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 1 | 0 | 39 | sensor 1 |

### Statistic set `method3_balances`

**B/A** — 80 clean, 480 faulted; 22 statistics; threshold z = 2.21; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 4 of 80; clean runs above the threshold itself: 1
- faulted runs: named 20, right 13 -> precision 65.0%, coverage 2.7%
- seconds per run: 0.49

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | influent 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 0 | 1 | 39 | influent 1 |
| S2-02 | sensor | 40 | 1 | 0 | 39 | sensor 1 |
| S2-03 | sensor | 40 | 0 | 3 | 37 | influent 3 |
| S3-01 | influent | 40 | 0 | 0 | 40 | - |
| S3-02 | influent | 40 | 1 | 0 | 39 | influent 1 |
| S3-03 | influent | 40 | 9 | 0 | 31 | influent 9 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 2 | 1 | 37 | influent 1, initial_state 1, sensor 1 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | influent 1 |
| S6-02 | structural | 40 | 0 | 0 | 40 | - |
| S6-03 | structural | 40 | 0 | 1 | 39 | influent 1 |
| S8-01 | sensor | 40 | 0 | 0 | 40 | - |

### Statistic set `core`

**B/A** — 80 clean, 480 faulted; 10 statistics; threshold z = 2.22; bound for a new clean run 2.5%; naming margin 1; scale `upper`

- clean runs naming a fault: 1 of 80 (leave-one-out); cross-validated halves: 4 of 80; clean runs above the threshold itself: 1
- faulted runs: named 58, right 52 -> precision 89.7%, coverage 10.8%
- seconds per run: 0.49

| scenario | truth | runs | right | wrong fault | abstain | named as |
|---|---|---|---|---|---|---|
| S0-01 | none | 40 | 0 | 1 | 39 | sensor 1 |
| S1-01 | none | 40 | 0 | 0 | 40 | - |
| S2-01 | sensor | 40 | 39 | 0 | 1 | sensor 39 |
| S2-02 | sensor | 40 | 0 | 0 | 40 | - |
| S2-03 | sensor | 40 | 0 | 0 | 40 | - |
| S3-01 | influent | 40 | 0 | 1 | 39 | sensor 1 |
| S3-02 | influent | 40 | 1 | 3 | 36 | influent 1, sensor 3 |
| S3-03 | influent | 40 | 7 | 0 | 33 | influent 7 |
| S4-01 | initial_state | 40 | 0 | 0 | 40 | - |
| S4-02 | initial_state+sensor | 40 | 4 | 0 | 36 | sensor 4 |
| S5-02 | parameter | 40 | 0 | 1 | 39 | sensor 1 |
| S6-02 | structural | 40 | 0 | 1 | 39 | sensor 1 |
| S6-03 | structural | 40 | 0 | 0 | 40 | - |
| S8-01 | sensor | 40 | 1 | 0 | 39 | sensor 1 |

### Beside it: P0 (committed sweep, replicate 0)

P0 names the right fault in 1 of 9 of this cell's faulted scenarios (one run each).

| scenario | truth | P0's label | right |
|---|---|---|---|
| S0-01 | none | none | yes |
| S1-01 | none | none | yes |
| S2-01 | sensor | sensor | yes |
| S2-02 | sensor | none | no |
| S2-03 | sensor | none | no |
| S3-01 | influent | none | no |
| S3-02 | influent | parameter | no |
| S3-03 | influent | none | no |
| S4-01 | state | none | no |
| S4-02 | state+sensor | parameter | no |
| S5-02 | parameter | state | no |

### Single-statistic power

Runs of each scenario beyond every clean run's value of the statistic (statistics with no such run are left out).

| statistic | clean max z | scenarios (beyond/runs) |
|---|---|---|
| `influent.assay_window:fog` | 3.1 | S3-02 1/40 |
| `influent.assay_window:high_strength_waste` | 3.3 | S3-03 1/40 |
| `influent.assay_window:primary_sludge` | 3.4 | S3-01 1/40, S4-01 1/40 |
| `influent.assay_window:thickened_was` | 2.0 | S2-01 1/40, S2-02 1/40, S2-03 1/40, S3-01 1/40, S3-02 1/40, S3-03 2/40, S4-01 1/40, S5-02 1/40, S6-02 2/40, S6-03 1/40 |
| `influent.feed_window:high_strength_waste` | 3.7 | S2-01 1/40, S2-03 1/40, S3-03 1/40, S4-01 1/40, S4-02 1/40, S8-01 1/40 |
| `influent.feed_window:primary_sludge` | 5.1 | S2-03 1/40 |
| `influent.feed_window:thickened_was` | 3.7 | S2-01 1/40, S2-03 1/40, S5-02 1/40, S6-02 1/40, S8-01 1/40 |
| `influent.gas_burst` | 2.7 | S2-02 2/40, S3-02 2/40, S4-01 2/40, S4-02 3/40, S5-02 3/40, S6-02 4/40, S8-01 3/40 |
| `influent.ts_trend:fog` | 2.6 | S2-01 1/40, S2-02 1/40, S3-02 1/40, S3-03 19/40, S4-02 2/40, S5-02 3/40, S8-01 1/40 |
| `influent.ts_trend:high_strength_waste` | 2.1 | S2-01 1/40, S2-03 1/40, S3-01 1/40, S4-01 1/40, S4-02 1/40 |
| `influent.ts_trend:primary_sludge` | 3.3 | S2-02 1/40, S6-03 1/40 |
| `influent.ts_trend:thickened_was` | 2.3 | S4-01 1/40, S6-02 1/40 |
| `initial_state.early:ph` | 3.9 | S4-02 1/40 |
| `initial_state.early_deficit` | 2.7 | S2-01 1/40, S4-02 1/40 |
| `sensor.drift:gas_flow` | 2.4 | S2-01 1/40, S2-03 1/40, S5-02 1/40 |
| `sensor.drift:ph` | 1.9 | S2-01 5/40, S2-02 2/40, S2-03 2/40, S3-01 2/40, S3-02 2/40, S4-02 2/40, S5-02 1/40, S6-02 2/40, S6-03 1/40, S8-01 1/40 |
| `sensor.drift:temperature` | 3.6 | S2-02 1/40, S3-01 2/40, S3-03 1/40, S4-01 2/40, S8-01 1/40 |
| `sensor.gas_step` | 4.1 | S2-02 1/40, S2-03 1/40 |
| `sensor.gas_step_alone` | 4.1 | S2-02 1/40, S2-03 1/40 |
| `sensor.missing_by_load` | 3.2 | S2-01 1/40, S4-02 1/40 |
| `sensor.missing_clustered` | 1.7 | S2-02 1/40, S2-03 1/40, S3-01 2/40, S3-02 2/40, S4-02 7/40, S5-02 1/40, S6-02 4/40, S6-03 2/40, S8-01 3/40 |
| `sensor.saw:gas_flow` | 2.7 | S2-01 1/40, S3-01 1/40, S3-02 1/40, S3-03 1/40, S6-02 1/40, S6-03 1/40 |
| `sensor.saw:ph` | 8.8 | S2-01 38/40 |
| `sensor.sawc:gas_flow` | 2.7 | S3-03 1/40, S4-01 1/40, S6-03 1/40 |
| `sensor.sawc:ph` | 2.6 | S2-01 1/40, S2-02 2/40, S3-01 3/40, S3-02 1/40, S3-03 2/40, S4-01 1/40, S5-02 1/40, S6-03 1/40, S8-01 1/40 |
| `sensor.sawc:temperature` | 1.8 | S2-02 1/40, S2-03 2/40, S3-01 1/40, S3-03 1/40, S4-01 4/40, S4-02 1/40, S6-02 2/40, S6-03 1/40, S8-01 1/40 |
| `sensor.step:gas_flow` | 3.1 | S2-01 1/40, S2-03 1/40, S3-01 3/40, S3-03 3/40, S4-01 1/40, S4-02 2/40, S5-02 1/40, S6-02 1/40, S8-01 2/40 |
| `sensor.step:ph` | 2.3 | S2-02 1/40, S2-03 1/40, S3-01 2/40, S4-02 1/40, S5-02 3/40, S6-02 1/40 |
| `sensor.step:temperature` | 2.4 | S2-01 1/40, S2-02 1/40, S3-01 2/40, S3-02 1/40, S4-02 1/40 |
| `structural.flow_slope` | 2.4 | S2-01 1/40, S2-02 1/40, S3-01 1/40, S4-01 1/40, S4-02 1/40, S5-02 1/40, S6-02 1/40, S6-03 1/40 |
| `structural.level:ph` | 3.2 | S2-01 15/40, S3-01 1/40, S6-02 1/40 |
| `structural.yield_level` | 2.4 | S2-03 1/40, S6-02 2/40, S6-03 2/40 |

