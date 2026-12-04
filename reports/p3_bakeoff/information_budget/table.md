# Information budget: how much of each fault is in the observations

**EVALUATOR-SIDE.** Built with the truth simulator and the knowledge of which run is faulted, like the oracle rows; no workflow could compute it. Replicates 400 to 409; median (range) over the seeds.

- *all else known*: d' of the noise-free difference between the faulted run and its fault-free twin, against the declared measurement noise. An upper bound.
- *nuisance-aware*: after projecting off feed fractionation, the calibratable kinetics and the initial state. **The class is on this number**: nameable at 4 or more, borderline from 2 to 4, erased below 2.
- *range-weighted*: each nuisance free only as far as its declared range (for the initial state: as far as healthy digesters of the plant differ at day 0).
- *off one family*: the projection with that family alone, to show which one takes the fault away.

**What the budget leaves out**, in the order I think matters most: (1) each feed's solids between assays, which move gas day by day and are the nearest look-alike of an unrecorded delivery or a moisture drift; (2) the hidden active volume, a run-long level in every channel; (3) mis-keyed log entries (2 % of days, about 30 %), each a one-day gas residual of its own; (4) the instruments' own drift (the pH probe's random walk above all); (5) the Level-1 nuisances of clean runs (more noise, more gaps); (6) everything non-linear: the directions are first-order. Each of these lowers the true figure; none raises it.

| scenario | cell | seeds | all else known | nuisance-aware | class | range-weighted | class if range-weighted | off fractionation | off kinetics | off initial state | d' does not measure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S2-01 | B/B | 10 | 97.6 (97.6 to 97.6) | 58.0 (53.3 to 59.3) | **nameable** | 76.1 (74.4 to 78.8) | nameable | 63.7 (58.1 to 67.3) | 76.7 (74.8 to 79.0) | 97.5 (97.3 to 97.5) | - |
| S2-01 | C/B | 10 | 97.6 (97.6 to 97.6) | 63.5 (55.0 to 64.7) | **nameable** | 79.2 (77.3 to 79.6) | nameable | 67.7 (62.3 to 69.6) | 78.4 (76.1 to 80.6) | 97.1 (96.7 to 97.4) | - |
| S2-01 | B/C | 10 | 97.6 (97.6 to 97.6) | 65.3 (59.6 to 68.6) | **nameable** | 79.2 (77.1 to 82.5) | nameable | 69.8 (66.4 to 72.2) | 84.2 (81.0 to 85.6) | 97.6 (97.6 to 97.6) | - |
| S2-01 | B/A | 10 | 260.4 (260.4 to 260.4) | 120.2 (81.0 to 138.5) | **nameable** | 155.3 (121.3 to 178.1) | nameable | 134.4 (99.5 to 166.6) | 179.0 (165.1 to 186.5) | 260.1 (259.4 to 260.3) | - |
| S2-02 | B/B | 10 | 2.3 (1.4 to 4.7) | 2.3 (1.4 to 4.5) | **borderline** | 2.3 (1.4 to 4.6) | borderline | 2.3 (1.4 to 4.6) | 2.3 (1.4 to 4.6) | 2.3 (1.4 to 4.7) | ch4_analyser_flatline: a stuck reading: betrayed by the noise it lacks, not its mean |
| S2-02 | C/B | 10 | 3.2 (2.0 to 8.2) | 3.1 (2.0 to 8.0) | **borderline** | 3.2 (2.0 to 8.1) | borderline | 3.2 (2.0 to 8.1) | 3.2 (2.0 to 8.1) | 3.2 (2.0 to 8.2) | ch4_analyser_flatline: a stuck reading: betrayed by the noise it lacks, not its mean |
| S2-02 | B/C | 10 | 2.3 (1.4 to 4.7) | 2.3 (1.4 to 4.6) | **borderline** | 2.3 (1.4 to 4.6) | borderline | 2.3 (1.4 to 4.6) | 2.3 (1.4 to 4.7) | 2.3 (1.4 to 4.7) | ch4_analyser_flatline: a stuck reading: betrayed by the noise it lacks, not its mean |
| S2-02 | B/A | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | ch4_analyser_flatline: a stuck reading: betrayed by the noise it lacks, not its mean |
| S2-03 | B/B | 10 | 45.2 (45.2 to 45.2) | 21.1 (16.0 to 22.7) | **nameable** | 25.0 (19.5 to 25.3) | nameable | 24.5 (19.3 to 25.2) | 27.4 (24.1 to 28.6) | 45.2 (45.2 to 45.2) | - |
| S2-03 | C/B | 10 | 45.2 (45.2 to 45.2) | 17.4 (15.7 to 19.0) | **nameable** | 25.4 (21.9 to 26.1) | nameable | 25.2 (21.4 to 25.7) | 26.3 (25.3 to 27.2) | 45.2 (45.2 to 45.2) | - |
| S2-03 | B/C | 10 | 45.2 (45.2 to 45.2) | 24.3 (18.7 to 25.8) | **nameable** | 27.4 (22.8 to 28.7) | nameable | 25.9 (20.8 to 27.3) | 31.8 (30.0 to 33.2) | 45.2 (45.2 to 45.2) | - |
| S2-03 | B/A | 10 | 45.2 (45.2 to 45.2) | 16.8 (13.4 to 18.2) | **nameable** | 23.0 (17.1 to 23.6) | nameable | 22.6 (17.3 to 23.3) | 23.7 (20.9 to 25.2) | 45.2 (45.2 to 45.2) | - |
| S3-01 | B/B | 10 | 14.6 (5.3 to 42.4) | 10.8 (4.2 to 30.9) | **nameable** | 11.7 (4.6 to 34.1) | nameable | 11.5 (4.6 to 33.0) | 12.2 (4.4 to 34.9) | 14.6 (5.3 to 42.3) | - |
| S3-01 | C/B | 10 | 62.3 (9.4 to 156.1) | 41.7 (7.2 to 92.1) | **nameable** | 47.4 (7.4 to 102.1) | nameable | 47.4 (7.3 to 102.6) | 49.3 (8.6 to 110.2) | 62.1 (9.3 to 155.1) | - |
| S3-01 | B/C | 10 | 16.3 (5.7 to 44.7) | 12.4 (4.5 to 34.3) | **nameable** | 13.2 (4.9 to 35.9) | nameable | 12.8 (4.9 to 35.6) | 14.0 (4.9 to 37.3) | 16.3 (5.7 to 44.7) | - |
| S3-01 | B/A | 10 | 13.6 (4.8 to 32.0) | 9.9 (3.6 to 23.1) | **nameable** | 10.9 (4.1 to 25.4) | nameable | 10.6 (3.9 to 24.4) | 11.3 (3.9 to 26.4) | 13.6 (4.8 to 32.0) | - |
| S3-02 | B/B | 10 | 51.8 (39.4 to 91.6) | 50.8 (38.3 to 89.5) | **nameable** | 51.0 (39.0 to 90.4) | nameable | 51.0 (38.9 to 90.1) | 51.5 (38.8 to 90.7) | 51.8 (39.4 to 91.6) | - |
| S3-02 | C/B | 10 | 22.9 (17.0 to 46.4) | 22.5 (16.1 to 45.2) | **nameable** | 22.7 (16.7 to 45.8) | nameable | 22.7 (16.8 to 46.1) | 22.6 (16.5 to 45.9) | 22.9 (17.0 to 46.4) | - |
| S3-02 | B/C | 10 | 58.3 (43.7 to 100.5) | 56.7 (42.4 to 97.6) | **nameable** | 57.1 (42.9 to 98.2) | nameable | 57.4 (43.1 to 99.7) | 57.4 (43.0 to 98.5) | 58.3 (43.7 to 100.5) | - |
| S3-02 | B/A | 10 | 51.6 (39.2 to 91.5) | 50.4 (34.6 to 88.3) | **nameable** | 50.7 (38.7 to 90.1) | nameable | 50.7 (36.7 to 89.6) | 51.2 (38.5 to 90.1) | 51.6 (39.2 to 91.5) | - |
| S3-03 | B/B | 10 | 44.9 (41.5 to 48.2) | 35.4 (33.8 to 37.2) | **nameable** | 37.0 (34.8 to 39.5) | nameable | 36.6 (34.7 to 39.4) | 38.4 (36.1 to 41.0) | 44.9 (41.5 to 48.2) | - |
| S3-03 | C/B | 10 | 108.4 (104.3 to 110.5) | 94.7 (92.9 to 96.8) | **nameable** | 98.1 (95.7 to 100.6) | nameable | 96.7 (94.5 to 99.4) | 103.1 (101.5 to 104.9) | 108.3 (104.3 to 110.5) | - |
| S3-03 | B/C | 10 | 45.3 (42.1 to 48.5) | 36.9 (34.6 to 39.1) | **nameable** | 37.9 (35.1 to 40.0) | nameable | 37.8 (35.3 to 39.9) | 39.6 (37.1 to 42.3) | 45.3 (42.1 to 48.5) | - |
| S3-03 | B/A | 10 | 43.5 (40.3 to 47.1) | 33.8 (32.2 to 35.5) | **nameable** | 35.0 (33.4 to 37.6) | nameable | 34.7 (33.2 to 37.3) | 36.3 (33.7 to 38.9) | 43.5 (40.3 to 47.1) | - |
| S4-01 | B/B | 10 | 23.2 (15.4 to 65.0) | 20.5 (12.2 to 54.6) | **nameable** | 22.7 (14.7 to 64.4) | nameable | 22.9 (15.0 to 64.8) | 22.7 (15.0 to 63.8) | 21.2 (12.5 to 55.9) | - |
| S4-01 | C/B | 10 | 27.7 (17.7 to 55.7) | 17.9 (13.2 to 35.9) | **nameable** | 24.0 (16.9 to 46.2) | nameable | 27.2 (17.5 to 52.1) | 24.0 (17.1 to 49.1) | 18.5 (13.5 to 38.4) | - |
| S4-01 | B/C | 10 | 53.3 (44.5 to 341.8) | 25.0 (16.8 to 178.4) | **nameable** | 37.1 (31.1 to 278.6) | nameable | 52.6 (43.6 to 329.7) | 49.4 (43.1 to 309.2) | 26.1 (17.5 to 190.5) | - |
| S4-01 | B/A | 10 | 21.6 (13.2 to 63.1) | 17.0 (11.0 to 39.5) | **nameable** | 21.1 (12.8 to 62.4) | nameable | 21.2 (12.7 to 62.7) | 20.7 (12.8 to 61.7) | 18.6 (11.4 to 43.5) | - |
| S4-02 | B/B | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | informative_missingness: removes samples; changes no value |
| S4-02 | C/B | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | informative_missingness: removes samples; changes no value |
| S4-02 | B/C | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | informative_missingness: removes samples; changes no value |
| S4-02 | B/A | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | informative_missingness: removes samples; changes no value |
| S5-02 | B/B | 10 | 2.3 (2.0 to 3.7) | 1.5 (1.2 to 2.0) | **erased** | 1.7 (1.4 to 2.2) | erased | 1.9 (1.5 to 2.7) | 1.7 (1.4 to 2.2) | 2.3 (2.0 to 3.7) | - |
| S5-02 | C/B | 10 | 2.9 (2.7 to 3.9) | 1.8 (1.6 to 2.1) | **erased** | 2.3 (1.9 to 2.6) | borderline | 2.6 (2.4 to 3.2) | 2.1 (1.8 to 2.5) | 2.9 (2.7 to 3.9) | - |
| S5-02 | B/C | 10 | 2.4 (2.1 to 3.7) | 1.7 (1.3 to 2.3) | **erased** | 1.8 (1.5 to 2.4) | erased | 2.0 (1.6 to 2.9) | 1.8 (1.5 to 2.4) | 2.4 (2.1 to 3.7) | - |
| S5-02 | B/A | 10 | 2.2 (1.9 to 3.5) | 1.3 (1.0 to 1.8) | **erased** | 1.7 (1.3 to 2.1) | erased | 1.7 (1.3 to 2.1) | 1.6 (1.3 to 2.1) | 2.2 (1.9 to 3.5) | - |
| S6-02 | B/B | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| S6-02 | C/B | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| S6-02 | B/C | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| S6-02 | B/A | 10 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | **erased** | 0.0 (0.0 to 0.0) | erased | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | - |
| S6-03 | B/B | 10 | 46.8 (44.6 to 49.0) | 6.4 (4.5 to 9.2) | **nameable** | 9.2 (6.8 to 12.6) | nameable | 10.5 (6.5 to 15.2) | 9.9 (8.4 to 12.2) | 43.8 (40.8 to 46.9) | - |
| S6-03 | C/B | 10 | 43.0 (42.3 to 43.5) | 5.3 (4.1 to 6.3) | **nameable** | 10.4 (8.1 to 12.9) | nameable | 9.6 (7.7 to 12.0) | 12.3 (10.3 to 14.3) | 38.3 (36.9 to 41.5) | - |
| S6-03 | B/C | 10 | 116.7 (81.7 to 198.7) | 30.2 (15.4 to 56.2) | **nameable** | 32.3 (16.9 to 59.9) | nameable | 83.7 (48.0 to 172.7) | 32.8 (19.8 to 59.6) | 112.5 (74.7 to 181.2) | - |
| S6-03 | B/A | 10 | 43.4 (42.1 to 46.0) | 2.0 (0.8 to 2.8) | **erased** | 4.0 (2.4 to 7.3) | borderline | 3.6 (1.6 to 6.1) | 6.9 (5.2 to 8.8) | 40.4 (38.5 to 43.4) | - |
| S8-01 | B/B | 10 | 45.2 (45.2 to 45.2) | 21.8 (19.7 to 23.7) | **nameable** | 25.2 (23.0 to 26.1) | nameable | 24.8 (22.9 to 25.8) | 27.3 (25.0 to 28.8) | 45.2 (45.1 to 45.2) | tool_failure: not in the record |
| S8-01 | C/B | 10 | 45.2 (45.2 to 45.2) | 18.4 (17.1 to 19.2) | **nameable** | 25.7 (24.2 to 26.4) | nameable | 25.1 (23.8 to 26.1) | 26.4 (24.9 to 27.5) | 45.2 (45.1 to 45.2) | tool_failure: not in the record |
| S8-01 | B/C | 10 | 45.2 (45.2 to 45.2) | 24.8 (23.3 to 25.4) | **nameable** | 27.6 (25.9 to 28.9) | nameable | 26.2 (24.4 to 26.8) | 32.6 (31.6 to 34.1) | 45.2 (45.1 to 45.2) | tool_failure: not in the record |
| S8-01 | B/A | 10 | 45.2 (45.2 to 45.2) | 17.8 (12.9 to 19.8) | **nameable** | 23.3 (21.0 to 24.5) | nameable | 22.9 (20.8 to 24.3) | 24.5 (22.1 to 25.7) | 45.2 (45.1 to 45.2) | tool_failure: not in the record |
