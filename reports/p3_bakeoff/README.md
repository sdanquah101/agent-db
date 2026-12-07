# reports/p3_bakeoff/

Results of the P3 bake-off of fast, purpose-built diagnosers (`scripts/p3_bakeoff/`;
decisions log, 2026-12-03). "P3" here is the fast diagnosers, not the proposal's deferred
reinforcement-learning P3. No model is called anywhere in it.

## Headline: the two final tests pooled

Both tests were scored once, with every detector frozen on the development seeds
(replicates 200–239). Intervals are 95 % Wilson.

| detector | cells | right when a fault is named | wrong fault | precision | clean runs named |
|---|---|---|---|---|---|
| **model-free** (methods 1–3; the headline) | B/B, C/B, B/C, B/A; replicates 300–339 and 340–379 | 654 | 10 | **98.5 %** (97.3 % to 99.2 %) | 1 of 640 (0.2 %; 0.0 % to 0.9 %) |
| **fair twins added** (methods 1–3 with 6f–7f) | B/B, C/B; replicates 340–379 only | 251 | 3 | **98.8 %** (96.6 % to 99.6 %) | 0 of 160 (0 %; 0 % to 2.3 %) |

The point estimates meet the 98 % target; neither interval excludes 97 %.

- The fair twins have one final test, not two: they were built after replicates 300–339
  had been scored, and those seeds were not reused. Their row pools the two tier-B cells
  of the second test only.
- Precision is right / (right + wrong fault) among faulted runs that were named. Counting
  the one named clean run as a wrong naming gives 654 of 665 for the model-free row.
- Per cell, model-free, pooled: B/B 152 of 154, C/B 160 of 164 (97.6 %; 93.9 % to
  99.0 %), B/C 270 of 274, B/A 72 of 72. C/B was under 98 % on both tests.
- Coverage is 16–29 % of faulted runs model-free and 20–33 % with the fair twins: most
  faulted runs get an abstention. `unnamed/` and `ceiling/` say why, scenario by scenario.
- The oracle versions of methods 6–7 (`*_oracle67/`) are an upper bound, not a result.

## What no method here can name, and why

**Corrected by the information budget (2026-12-04, `information_budget/`).** "Not visible"
in this table means *not visible to these detectors' statistics*, and for most rows it
does not mean the fault is absent from the record. Simulating each fault with and without
itself from the same seeds, and projecting off feed fractionation, the calibratable
kinetics and the initial state, leaves a d' of 22 to 57 for the unrecorded delivery
(S3-02), 17 to 25 for the 8 % gas-meter step, 34 to 95 for the moisture drift and 10 to 42
for the mislabelled feed: all "nameable" by the budget's fixed classes. Only the hydrolysis
change (S5-02, d' 1.3 to 1.8) and the omitted precipitation (S6-02, exactly 0) are erased.
The budget is an upper bound and leaves out nuisances the generator declares (feed solids
between assays, mis-keyed log entries, the hidden active volume), so it does not prove
that a better method exists; it does show that the reasons given below for S3-02, the
gas-meter step and S3-03 are limits of these statistics, not of the data.

Sizes are measured on the development seeds (`unnamed/table.md`): the best statistic of
the fault's own label, chosen after the fact, with the faulted runs' median shift in units
of the clean runs' scatter of that statistic ("sd"), beside the largest value any clean
run reaches. "Over the bare threshold" counts are from the two final tests (40 runs each,
`*/runs.csv`).

| scenario | fault as declared | measured effect against the clean scatter | why it is not named |
|---|---|---|---|
| S5-02, every cell | hydrolysis x0.6 from day 120 | 0.0 to 0.1 sd (largest clean value 1.8 to 4.4 sd); 0 to 3 of 40 runs beyond every clean run. On the fitted model it moves gas by 0.3 to 0.6 % and digestate COD by 0.9 %, and its whole signature is 0.7 of the twins' scatter | **not visible.** The effect is under 1 % where two clean runs of the same plant differ by 4 to 7 % in gas against their twins |
| S6-02, every cell | precipitation omitted from the fitted model | 0.2 to 0.5 sd (largest clean value 1.8 to 4.2 sd); 0 to 1 of 40 beyond | **not in the observations.** The truth always precipitates, so the record is a clean record. Told which model it is served, a diagnoser sees alkalinity change by 0.3 to 0.4 % against a declared 5 % titration noise |
| S3-02, every cell | one unrecorded delivery, 3x the feed's median, on day 90 | 0.1 to 0.5 sd (largest clean value 2.6 to 2.9 sd); 0 to 2 of 40 beyond, with or without twins | **not visible.** One day's extra mass: the statistics built for it (a short gas excess its flanks do not share, and the twins' unrecorded-delivery signature) do not separate these runs from clean ones |
| S2-03 and S8-01, plant B | gas meter x1.08 from day 60 | model-free 0.6 to 0.9 sd (largest clean value 1.9 to 3.8 sd); with fair twins 1.1 to 1.4 sd (clean 3.0 to 4.0 sd), 2 to 3 of 40 beyond | **too small for plant B.** An 8 % step against a gas level that scatters 6.6 % about its twins at plant B. At plant C the scatter is 4.5 % and the fair twins name 16 (S2-03) and 8 (S8-01) of 40 |
| S3-03, tier B | feed moisture drifting to -30 % from day 30 | 2.5 sd at B/B (clean 2.6 sd; 19 of 40 beyond), 4.4 sd at C/B (clean 2.2 sd; 36 of 40 beyond) | **seen, not named.** Over the bare threshold in 7 to 8 of 40 at B/B and 24 to 30 of 40 at C/B, mostly with the right suspect (influent: 56 of 62 band cases), but at a median 0.7 to 1.2 times the threshold: under the 1.75 naming margin, so the answer is an abstention. Named 1 to 4 of 40 |
| S4-02, tier B | informative missingness (x3) from day 0 | 4.0 sd at B/B (clean 3.0 sd; 32 of 40 beyond), 4.5 sd at C/B (clean 3.3 sd; 37 of 40 beyond) | **seen, not named.** Over the bare threshold in 35 to 39 of 40, with the right suspect (sensor) in 137 of 138 band cases, but at a median 1.3 to 1.45 times the threshold: under the margin. Named 0 to 5 of 40. At tier C it is named 35 of 40 on the second test |

Two different failures, then. S5-02, S6-02, S3-02 and the plant-B gas-meter step are not
separated from clean runs by any of these statistics, so no threshold on them names these
faults (for S3-02 and the gas-meter step that is the statistics' limit, not the record's:
see the correction above). S4-02 at tier B and S3-03 at C/B are detected with the right suspect and held back by the
naming margin (S3-03 at B/B sits in between), which is what keeps wrong namings at 10 in 664; lowering it was tried on
the development seeds (margin 1.0 with the twins: 8 to 18 wrong per tier-B cell) and is not done here.

## What is in this folder

| path | what it is | made by |
|---|---|---|
| `fastsim.json` | the fast stand-in against `sim/` on one clean Plant B truth: wall times, speed-up, and each channel's largest gap beside its declared noise | `fastsim_report.py` |
| `dev_methods123_margin1/`, `dev_methods123_margin1p5/` | methods 1 to 3 on the development seeds (replicates 200–239), plant B's three cells, at naming margins 1 and 1.5; the first report on PR #60 | `report.py` |
| `final_methods123/`, `variant_methods123/` | the frozen model-free detector (methods 1–3 through the combiner) on the final-test seeds (replicates 300–339) and on the held-out variants (300–319), four cells | `final.py` |
| `final_oracle67/`, `variant_oracle67/` | **ORACLE upper bound** (coordinator's ruling, 2026-12-03): the same with twins and signatures built from the simulator's own model and hidden sampling (`oracle.py`), cells B/B and C/B. Not a headline number: a workflow could not build these twins | `final.py` |
| `final2_methods123/` | the frozen model-free detector on the second final-test seeds (replicates 340–379), four cells | `final.py` |
| `final2_fair67/`, `final2_oracle67/` | **FAIR** twins and signatures (the fitted model as the registry serves it, declared ranges only, `served.py`) beside the **ORACLE** ones, both frozen on the development seeds and scored once on replicates 340–379, cells B/B and C/B | `final.py` |
| `ceiling/` | coverage ceiling per scenario and cell: in how many development runs the fault is visible at all, model-free, fair and oracle, beside the evaluator's `reports/p0_distinguishability.csv` | `ceiling.py` |
| `unnamed/` | what no method here can name, and why: per scenario and cell, the best own-label statistic's shift on the clean runs' scale, development seeds | `unnamed.py` |
| `information_budget/` | **EVALUATOR-SIDE** (the transfer study's step 2): d' of each fault with all else known and after the declared nuisance is projected off, per scenario and cell, ten seeds (replicates 400–409), with the fixed classes; `against_detectors.md` sets it beside what the detectors caught | `budget.py` |
| `pca_baseline/` | the standard baseline (the transfer study's step 3): PCA monitoring with Hotelling's T2 and the SPE, fitted on clean development runs, settings frozen there (`settings.json`), scored once on replicates 300–379, beside the model-free detectors | `pca_baseline.py` |
| `real_exam/` | the real-data exam of the model-free detectors (the transfer study's step 4): `layout.json` (built from dates and row counts, frozen by `FROZEN` before any score), `table.md` against C-T1 and C-T2, `runs.csv` (910 windows) | `exam_layout.py`, `exam_score.py`, `exam_report.py` |
| `timing.json` | measured wall time to diagnose every run of every cell with the model-free pipeline, one core and four | `timing.py` |

The headline is the **model-free** row. Replicates 300–339 were scored once for the first
report and are not used for anything tuned after it; the fair methods were frozen on the
development seeds and scored on 340–379.

Every folder holds `table.md` (the tables), `table.json` (the same, machine-readable) and
`runs.csv` (one row per run: the answer, the statistic behind it and its z over the
threshold), so a reader can recompute any table.

## How the numbers are made

1. `python scripts/p3_bakeoff/generate.py run --set dev|final|variant` generates runs,
   observations only, one job per process, into `$P3_STORE` (default `/home/user/p3_store`,
   never committed). Each job's truth store is deleted unread; its assay book and its index
   entry (scenario, truth label from the scenario file) stay on the scoring side.
2. `python scripts/p3_bakeoff/run_features.py --set S [--methods fair|oracle]` runs the
   diagnosers on each run's visible record and writes one result file per run.
3. `python scripts/p3_bakeoff/report.py` / `final.py` calibrate on clean runs only and
   tabulate.

Development seeds are what everything was designed and tuned on. The final-test seeds and
the variants were scored once, with the detector frozen on the development seeds.
