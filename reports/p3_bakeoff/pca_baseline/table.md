# The standard baseline: PCA monitoring (Hotelling's T2 and the SPE)

Fitted on the clean development runs of each cell (replicates 200 to 239); settings fixed there before these runs were read: 80 % of the variance kept, run statistic = the largest 7-day mean, feed log included. Threshold: the second-largest leave-one-out clean score, as for every other detector. Scored once on replicates 300 to 379. It is a detector: a run is flagged or not; a *sensor answer* is given only where one sensor channel carries at least half of the flagging statistic.

| cell | components / variables | faulted flagged | clean flagged (95 % Wilson) | sensor answers | of them on a sensor fault | on a clean run |
|---|---|---|---|---|---|---|
| B/B | 8 / 12 | 0 / 959 (0.0 %) | 0 / 160 (0.0 % to 2.3 %) | 0 | 0 | 0 |
| C/B | 7 / 10 | 17 / 960 (1.8 %) | 3 / 160 (0.6 % to 5.4 %) | 10 | 9 | 0 |
| B/C | 10 / 19 | 0 / 959 (0.0 %) | 0 / 160 (0.0 % to 2.3 %) | 0 | 0 | 0 |
| B/A | 5 / 7 | 143 / 959 (14.9 %) | 4 / 160 (1.0 % to 6.3 %) | 76 | 76 | 0 |

## Per scenario: flagged / runs, then sensor answers (right channel)

| scenario | B/B | C/B | B/C | B/A |
|---|---|---|---|---|
| S0-01 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 3 / 80; 0 (0) |
| S1-01 | 0 / 80; 0 (0) | 3 / 80; 0 (0) | 0 / 80; 0 (0) | 1 / 80; 0 (0) |
| S2-01 | 0 / 80; 0 (0) | 10 / 80; 9 (9) | 0 / 80; 0 (0) | 80 / 80; 76 (76) |
| S2-02 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 3 / 80; 0 (0) |
| S2-03 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 7 / 80; 0 (0) |
| S3-01 | 0 / 80; 0 (0) | 6 / 80; 0 (0) | 0 / 80; 0 (0) | 3 / 80; 0 (0) |
| S3-02 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 5 / 80; 0 (0) |
| S3-03 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 9 / 80; 0 (0) |
| S4-01 | 0 / 80; 0 (0) | 1 / 80; 1 (0) | 0 / 80; 0 (0) | 8 / 80; 0 (0) |
| S4-02 | 0 / 79; 0 (0) | 0 / 80; 0 (0) | 0 / 79; 0 (0) | 8 / 79; 0 (0) |
| S5-02 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 3 / 80; 0 (0) |
| S6-02 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 4 / 80; 0 (0) |
| S6-03 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 6 / 80; 0 (0) |
| S8-01 | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 0 / 80; 0 (0) | 7 / 80; 0 (0) |

## Beside the model-free detectors, same runs (replicates 300 to 379)

"Over the bare threshold" is the model-free detector read as a detector: its score beyond the clean-run threshold, before the naming margin. "Named" is after the margin.

| cell | PCA: faulted flagged | PCA: clean flagged | model-free: faulted over the bare threshold | model-free: clean over it | model-free: faulted named (right) | model-free: clean named |
|---|---|---|---|---|---|---|
| B/B | 0 / 959 | 0 / 160 | 296 / 959 | 5 / 160 | 154 (152) / 959 | 0 / 160 |
| C/B | 17 / 960 | 3 / 160 | 366 / 960 | 10 / 160 | 164 (160) / 960 | 1 / 160 |
| B/C | 0 / 959 | 0 / 160 | 421 / 959 | 9 / 160 | 274 (270) / 959 | 0 / 160 |
| B/A | 143 / 959 | 4 / 160 | 89 / 959 | 0 / 160 | 72 (72) / 959 | 0 / 160 |
