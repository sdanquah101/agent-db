# reports/p3_bakeoff/

Results of the P3 bake-off of fast, purpose-built diagnosers (`scripts/p3_bakeoff/`;
decisions log, 2026-12-03). "P3" here is the fast diagnosers, not the proposal's deferred
reinforcement-learning P3. No model is called anywhere in it.

| path | what it is | made by |
|---|---|---|
| `fastsim.json` | the fast stand-in against `sim/` on one clean Plant B truth: wall times, speed-up, and each channel's largest gap beside its declared noise | `fastsim_report.py` |
| `dev_methods123_margin1/`, `dev_methods123_margin1p5/` | methods 1 to 3 on the development seeds (replicates 200–239), plant B's three cells, at naming margins 1 and 1.5; the first report on PR #60 | `report.py` |
| `final_methods123/`, `variant_methods123/` | the frozen model-free detector (methods 1–3 through the combiner) on the final-test seeds (replicates 300–339) and on the held-out variants (300–319), four cells | `final.py` |
| `final_methods123_67/`, `variant_methods123_67/` | the same with the model-based methods (twins and signatures), cells B/B and C/B | `final.py` |

Every folder holds `table.md` (the tables), `table.json` (the same, machine-readable) and
`runs.csv` (one row per run: the answer, the statistic behind it and its z over the
threshold), so a reader can recompute any table.

## How the numbers are made

1. `python scripts/p3_bakeoff/generate.py run --set dev|final|variant` generates runs,
   observations only, one job per process, into `$P3_STORE` (default `/home/user/p3_store`,
   never committed). Each job's truth store is deleted unread; its assay book and its index
   entry (scenario, truth label from the scenario file) stay on the scoring side.
2. `python scripts/p3_bakeoff/run_features.py --set S [--methods model]` runs the
   diagnosers on each run's visible record and writes one result file per run.
3. `python scripts/p3_bakeoff/report.py` / `final.py` calibrate on clean runs only and
   tabulate.

Development seeds are what everything was designed and tuned on. The final-test seeds and
the variants were scored once, with the detector frozen on the development seeds.
