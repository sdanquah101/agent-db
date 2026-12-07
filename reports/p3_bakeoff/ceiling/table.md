# Coverage ceiling: the share of runs in which the fault is visible at all

Visible = some statistic of the run's own truth label lies beyond every clean run's value of it (one statistic at a time, no margin). Development seeds. "chance" is the same count on the S6-02 runs, which are clean records, read under the scenario's label: what a clean run scores by luck.

## B/B

| scenario | model-free | with FAIR twins and signatures | with ORACLE twins and signatures | evaluator: truth admissible (one run, best case) |
|---|---|---|---|---|
| S2-01 | 40 / 40 (100%; chance 10 / 40) | 40 / 40 (100%; chance 20 / 40) | 40 / 40 (100%; chance 18 / 40) | yes |
| S2-02 | 40 / 40 (100%; chance 10 / 40) | 40 / 40 (100%; chance 20 / 40) | 40 / 40 (100%; chance 18 / 40) | yes |
| S2-03 | 20 / 40 (50%; chance 10 / 40) | 23 / 40 (57%; chance 20 / 40) | 25 / 40 (62%; chance 18 / 40) | yes |
| S3-01 | 6 / 40 (15%; chance 6 / 40) | 11 / 40 (28%; chance 7 / 40) | 8 / 40 (20%; chance 6 / 40) | yes |
| S3-02 | 7 / 40 (18%; chance 6 / 40) | 12 / 40 (30%; chance 7 / 40) | 13 / 40 (32%; chance 6 / 40) | yes |
| S3-03 | 21 / 40 (52%; chance 6 / 40) | 21 / 40 (52%; chance 7 / 40) | 21 / 40 (52%; chance 6 / 40) | yes |
| S4-01 | 7 / 40 (18%; chance 3 / 40) | 34 / 40 (85%; chance 5 / 40) | 34 / 40 (85%; chance 4 / 40) | yes |
| S4-02 | 37 / 40 (92%; chance 12 / 40) | 38 / 40 (95%; chance 21 / 40) | 38 / 40 (95%; chance 19 / 40) | not representable |
| S5-02 | 0 / 40 (0%; chance 0 / 40) | 0 / 40 (0%; chance 0 / 40) | 0 / 40 (0%; chance 0 / 40) | no |
| S6-02 | 3 / 40 (8%; chance 3 / 40) | 5 / 40 (12%; chance 5 / 40) | 4 / 40 (10%; chance 4 / 40) | cell not in the file |
| S6-03 | 14 / 40 (35%; chance 3 / 40) | 18 / 40 (45%; chance 5 / 40) | 17 / 40 (42%; chance 4 / 40) | cell not in the file |
| S8-01 | 12 / 40 (30%; chance 10 / 40) | 18 / 40 (45%; chance 20 / 40) | 22 / 40 (55%; chance 18 / 40) | cell not in the file |

## C/B

| scenario | model-free | with FAIR twins and signatures | with ORACLE twins and signatures | evaluator: truth admissible (one run, best case) |
|---|---|---|---|---|
| S2-01 | 40 / 40 (100%; chance 17 / 40) | 40 / 40 (100%; chance 19 / 40) | 40 / 40 (100%; chance 19 / 40) | yes |
| S2-02 | 40 / 40 (100%; chance 17 / 40) | 40 / 40 (100%; chance 19 / 40) | 40 / 40 (100%; chance 19 / 40) | yes |
| S2-03 | 21 / 40 (52%; chance 17 / 40) | 39 / 40 (98%; chance 19 / 40) | 35 / 40 (88%; chance 19 / 40) | yes |
| S3-01 | 19 / 40 (48%; chance 1 / 40) | 32 / 40 (80%; chance 1 / 40) | 31 / 40 (78%; chance 1 / 40) | yes |
| S3-02 | 0 / 40 (0%; chance 1 / 40) | 5 / 40 (12%; chance 1 / 40) | 6 / 40 (15%; chance 1 / 40) | yes |
| S3-03 | 37 / 40 (92%; chance 1 / 40) | 37 / 40 (92%; chance 1 / 40) | 37 / 40 (92%; chance 1 / 40) | yes |
| S4-01 | 9 / 40 (22%; chance 2 / 40) | 40 / 40 (100%; chance 3 / 40) | 40 / 40 (100%; chance 2 / 40) | yes |
| S4-02 | 38 / 40 (95%; chance 18 / 40) | 39 / 40 (98%; chance 20 / 40) | 38 / 40 (95%; chance 20 / 40) | not representable |
| S5-02 | 3 / 40 (8%; chance 1 / 40) | 6 / 40 (15%; chance 1 / 40) | 7 / 40 (18%; chance 2 / 40) | no |
| S6-02 | 5 / 40 (12%; chance 5 / 40) | 7 / 40 (18%; chance 7 / 40) | 9 / 40 (22%; chance 9 / 40) | cell not in the file |
| S6-03 | 17 / 40 (42%; chance 5 / 40) | 21 / 40 (52%; chance 7 / 40) | 20 / 40 (50%; chance 9 / 40) | cell not in the file |
| S8-01 | 21 / 40 (52%; chance 17 / 40) | 39 / 40 (98%; chance 19 / 40) | 36 / 40 (90%; chance 19 / 40) | cell not in the file |

## B/C

| scenario | model-free | evaluator: truth admissible (one run, best case) |
|---|---|---|
| S2-01 | 40 / 40 (100%; chance 14 / 40) | yes |
| S2-02 | 40 / 40 (100%; chance 14 / 40) | yes |
| S2-03 | 27 / 40 (68%; chance 14 / 40) | yes |
| S3-01 | 6 / 40 (15%; chance 3 / 40) | yes |
| S3-02 | 5 / 40 (12%; chance 3 / 40) | yes |
| S3-03 | 20 / 40 (50%; chance 3 / 40) | yes |
| S4-01 | 31 / 40 (78%; chance 4 / 40) | yes |
| S4-02 | 40 / 40 (100%; chance 16 / 40) | not representable |
| S5-02 | 0 / 40 (0%; chance 2 / 40) | no |
| S6-02 | 4 / 40 (10%; chance 4 / 40) | cell not in the file |
| S6-03 | 40 / 40 (100%; chance 4 / 40) | cell not in the file |
| S8-01 | 19 / 40 (48%; chance 14 / 40) | cell not in the file |

## B/A

| scenario | model-free | evaluator: truth admissible (one run, best case) |
|---|---|---|
| S2-01 | 38 / 40 (95%; chance 10 / 40) | yes |
| S2-02 | 8 / 40 (20%; chance 10 / 40) | no |
| S2-03 | 6 / 40 (15%; chance 10 / 40) | yes |
| S3-01 | 3 / 40 (8%; chance 7 / 40) | yes |
| S3-02 | 5 / 40 (12%; chance 7 / 40) | yes |
| S3-03 | 22 / 40 (55%; chance 7 / 40) | yes |
| S4-01 | 0 / 40 (0%; chance 0 / 40) | yes |
| S4-02 | 13 / 40 (32%; chance 10 / 40) | not representable |
| S5-02 | 0 / 40 (0%; chance 0 / 40) | no |
| S6-02 | 4 / 40 (10%; chance 4 / 40) | cell not in the file |
| S6-03 | 3 / 40 (8%; chance 4 / 40) | cell not in the file |
| S8-01 | 9 / 40 (22%; chance 10 / 40) | cell not in the file |

