# reports/p3_bakeoff/

Results of the P3 bake-off of fast, purpose-built diagnosers (`scripts/p3_bakeoff/`;
decisions log, 2026-12-03). "P3" here is the fast diagnosers, not the proposal's deferred
reinforcement-learning P3. No model is called anywhere in it.

| path | what it is | made by |
|---|---|---|
| `fastsim.json` | the fast stand-in against `sim/` on one clean Plant B truth: wall times, speed-up, and each channel's largest gap beside its declared noise | `fastsim_report.py` |
| `dev_methods123_margin1/`, `dev_methods123_margin1p5/` | methods 1 to 3 on the development seeds (replicates 200–239), plant B's three cells, at naming margins 1 and 1.5; the first report on PR #60 | `report.py` |
| `final_methods123/`, `variant_methods123/` | the frozen model-free detector (methods 1–3 through the combiner) on the final-test seeds (replicates 300–339) and on the held-out variants (300–319), four cells | `final.py` |
| `final_oracle67/`, `variant_oracle67/` | **ORACLE upper bound** (coordinator's ruling, 2026-12-03): the same with twins and signatures built from the simulator's own model and hidden sampling (`oracle.py`), cells B/B and C/B. Not a headline number: a workflow could not build these twins | `final.py` |
| `final2_methods123/` | the frozen model-free detector on the second final-test seeds (replicates 340–379), four cells | `final.py` |
| `final2_fair67/`, `final2_oracle67/` | **FAIR** twins and signatures (the fitted model as the registry serves it, declared ranges only, `served.py`) beside the **ORACLE** ones, both frozen on the development seeds and scored once on replicates 340–379, cells B/B and C/B | `final.py` |
| `ceiling/` | coverage ceiling per scenario and cell: in how many development runs the fault is visible at all, model-free, fair and oracle, beside the evaluator's `reports/p0_distinguishability.csv` | `ceiling.py` |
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
