# Milestones

Progress against proposal §9.3. Updated at the end of every session with what was done,
what is blocked, and what the next session should start on. Resource cost is tracked
per session (wall-clock, notable compute, disk) because cost is itself a benchmark
metric (§6.7 C) and a deployment constraint (§2).

---

## Milestone 1 — Base ADM1 implementation selected; open datasets identified (weeks 1–2)

Exit criterion: stiffness tests pass; licence cleared; anchor dataset(s) chosen.

### Session 2026-09-02

**Done**

- Repository scaffold per CLAUDE.md §9.2: all packages with role docstrings,
  `pyproject.toml` (Python ≥ 3.11, ruff + pytest configured), GitHub Actions CI (ruff
  check, ruff format, pytest on 3.11/3.12), Apache-2.0 `LICENSE` + `NOTICE` (CC-BY-4.0
  for scenarios/results), `.gitignore` excluding `runs/`.
- `scenarios/schema.py`: Pydantic v2 contract for Appendix B, closed enums, unit-bearing
  field descriptions, consistency validators; `scenarios/S2-03.yaml`; 16 schema tests.
- `tests/test_truth_isolation.py`: AST check that nothing under `workflows/` imports a
  `truth` module or references a `truth/` path, with a self-test on a synthetic
  violating file.
- ADM1 candidate evaluation (`scripts/adm1_candidates/`, `docs/adm1_comparison.md`):
  installed and probed PyADM1, bsm2-python, QSDsan/EXPOsan and ADM1F (both source
  variants); installed PyADM1ODE and ran its test suite; inspected the Weinrich
  ADM1-R1…R4 MATLAB/Simulink sources. Four implementations agree to three significant
  figures on both probes; recommendation written up with reasons.
- `docs/decisions.md` (eight entries), `README.md`.

**Decided at end of session**

- ADM1 recommendation **accepted** by the lead with three conditions (time-box to
  weeks 3–6 with a bsm2-python-fork fallback; QSDsan/ADM1p as equation reference only,
  never a dependency; Weinrich R3/R4 ported from the published equations as fitted
  models). Recorded in `docs/decisions.md`.

**Blocked / open**

- **Open datasets not yet identified** (second half of the Milestone-1 exit criterion,
  proposal §8). Not started this session. → Done in the second session of 2026-09-02,
  below.
- ADM1F could not be built as its README describes (PETSc external downloads are
  blocked in the sandbox; the shipped makefile is incompatible with PETSc ≥ 3.15). It
  built against Ubuntu's `petsc-dev` 3.19 + `libadolc-dev` by compiling the source
  directly. Recorded as a deployability finding, not a blocker.

**Next session should start on**

1. Anchor-dataset search (§8): Tisocco et al. co-digestion data, Weinrich-group
   agricultural plant data, Zenodo/Mendeley AD time series; record candidates and
   licences. This closes Milestone 1.
2. Milestone 2 — `sim/adm1/` skeleton: state vector, Petersen matrix as data
   (`configs/`), rate function, gas phase, algebraic pH; ring test against
   `scripts/adm1_candidates/results/bsm2python.json` (primary oracle) and
   `adm1f.json` on Probes 1 and 2, **plus the BSM2 dynamic influent case** (add a
   bsm2-python probe run on PyADM1's `digester_influent.csv` to the harness first, so
   the oracle values are recorded). Acceptance: 3 s.f. agreement on all three by end of
   week 6, else fall back to a bsm2-python fork.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Session total | ≈ 1 h 40 min | — | one agent session; 4 vCPU / 15 GB container |
| Install: QSDsan + EXPOsan | ≈ 8 min (background) | 1.0 GB | largest dependency tree |
| Install: bsm2-python | ≈ 2 min (background) | 0.7 GB | numba, matplotlib pulled in |
| Install: PyADM1ODE | ≈ 1 min | 0.5 GB | test suite 790 tests / 20 s |
| Install: PyADM1 | < 1 min | — | git clone only |
| Build: ADM1F | ≈ 5 min | 0.6 GB | PETSc-from-source failed (network policy, 1.5 min); apt `petsc-dev` 45 s; 2 compiles ≈ 30 s each |
| Probes: all candidates | < 3 min compute | 32 KB results | PyADM1 ≈ 50 s/run ×3; bsm2-python ≈ 10 s; QSDsan ≈ 8 s; ADM1F ≈ 2 s/variant |
| CI (GitHub Actions) | 2 runs × 3 jobs, ≈ 25 s each | — | first runs on the branch |

Totals: ≈ 3.3 GB scratch disk (all outside the repo), no GPU, no external services.

No LLM-agent compute was spent inside the benchmark (no workflows exist yet); the
figures above are development cost only.

### Session 2026-09-02 (second session) — open anchor datasets for §8

**Exit criterion "open datasets identified": done.** Datasets are identified,
characterised and (where openly licensed) fetched with checksums, and the lead has fixed
the anchor: Plants B and C dataset-anchored to Muscatine WRRF; Plant A
statistics-anchored to Tisocco et al. (2024, 2026) for all of Phase 1, with a reduced,
separately reported scenario subset. Full write-up: `docs/anchor_datasets.md`; decision
and consequences: `docs/decisions.md`, proposal v0.2.

**Done**

- Searched the sources named in §8 plus DataCite, Zenodo, figshare, OSF, DBFZ DataLab
  and GitHub; 17 candidates characterised from pages/files actually read (table in
  `docs/anchor_datasets.md`).
- Fetched and checksummed three openly licensed datasets into `anchor/raw/`:
  Muscatine WRRF daily + 1-minute SCADA (ODC-By 1.0; 5 files, 88.9 MB), the matching
  MIT code archive from Zenodo (12.6 MB), and the ILRI farm-scale digester + weather
  set from Mendeley Data (CC BY 4.0; 12 MB).
- `anchor/MANIFEST.json` (schema `anchor/manifest.py`), `anchor/fetch.py` (reproduce
  and verify; pure I/O), `tests/test_anchor_fetch.py` (10 tests, offline, local HTTP
  server), `.gitignore` rules keeping only the < 1 MB ODC-By files in git with an
  `ATTRIBUTION.md`.
- Read both Tisocco et al. papers in full (2024 FESE; 2026 ESE + supplement): neither
  deposits its plant data. Recorded their operating envelopes as the Plant-A summary
  statistics.

**Decided at end of session**

- Anchor recommendation **accepted with amendments** by the lead: no author data
  request in Phase 1; Plant A statistics-anchored permanently for this phase; the §7
  factorial plants are B and C; Plant A runs Levels 2–5 at Tier A and is reported
  separately; benchmark card and paper describe A as statistics-anchored and B/C as
  dataset-anchored. Proposal copy bumped to v0.2. Recorded in `docs/decisions.md`.

**Blocked / open**

- Three pages could not be read from this environment (MDPI, IWA, ScienceDirect return
  403); their data statements are recorded as unknown, not guessed.

**Next session should start on**

1. Milestone 2 truth model: `sim/adm1/` skeleton (state vector, Petersen matrix as data
   in `configs/`, rate function, gas phase, algebraic pH) ring-tested against
   `scripts/adm1_candidates/results/bsm2python.json` on Probes 1 and 2, then the three
   extensions of §6.1 (ionic-strength correction, syntrophic acetate oxidation,
   precipitation / inorganic-carbon sink).
2. `anchor/ingest_muscatine.py`: parse the daily and SCADA files into the unit-explicit
   schema (°F → °C, gallons → m³, cfm → m³ d⁻¹ with an explicit "reference conditions
   unknown" flag), then compute the §8 step-2 statistics (feed-batch variability,
   missingness-by-event, SCADA noise and dropout) for Plants B and C.
3. `configs/plant_a_statistics.yaml`: the Tisocco et al. operating envelopes and
   feedstock tables as the Plant-A anchor, with citations.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Session total | ≈ 1 h 15 min | — | one agent session; most publisher/repository hosts blocked for the first ~40 min, then allow-listed |
| Web search + page reads | ≈ 40 min | 20 MB scratch | ~45 searches; PMC, Springer, Zenodo, Mendeley, DataCite, OAI-PMH reads |
| Downloads | ≈ 2 min | 113 MB in `anchor/raw/` (88.8 MB SCADA CSV) | all verified by SHA-256 |
| Chromium attempt (Esploro page) | ≈ 3 min | — | failed through the proxy (TLS tunnel reset); file URLs obtained from OAI-PMH instead |
| Tests + lint | < 1 min | — | `pytest -q`: all green; `ruff check`, `ruff format --check`: clean |

No LLM-agent compute was spent inside the benchmark.

---

## Milestone 2 — Truth model with extensions; three plants; influent generator (weeks 3–6)

Exit criterion: reproduces published steady-state ranges; stochastic influent statistics
match anchor. Acceptance test of the ADM1 decision (decisions log 2026-09-02): agreement
with bsm2-python to 3 significant figures on Probe 1, Probe 2 and the BSM2 dynamic
influent by end of week 6, else fall back to a bsm2-python fork.

### Session 2026-09-02 (week 3) — standard ADM1 Petersen-matrix core

**Done**

- `sim/adm1/` — standard ADM1 in the BSM2 form (Rosen & Jeppsson 2006): 26 liquid + 3
  headspace states; Petersen matrix as data (`configs/adm1/petersen_matrix.yaml`,
  expression-valued entries evaluated by a restricted AST walker, S_IC/S_IN written out,
  COD/C/N/charge conservation tested to < 1e-12); rates and inhibition functions as pure
  functions (`rates.py`); algebraic pH by Brent root-find on the charge balance,
  van 't Hoff / Henry / vapour-pressure corrections and the BSM2 gas law (`physchem.py`);
  `simulate()` over `solve_ivp` BDF (Radau cross-check) with sample-and-hold (restart at
  every breakpoint) or linear influent interpolation, returning a typed
  `SimulationResult` with pH, ion speciation, partial pressures, q_gas in both the BSM2
  and dry-STP conventions, and solver statistics. No file I/O in the model, no
  module-level mutable state, no randomness. Pydantic schemas with units on every field;
  BSM2 defaults, plant geometry and solver tolerances under `configs/adm1/`.
- Oracle extended: `probe_bsm2python_dynamic.py` (BSM2 dynamic influent, 280 d at 15 min
  from PyADM1's `digester_influent.csv`, committed gzipped with SHA-256s), Probe 1/2
  records now carry the full final state.
- Ring tests (`tests/test_adm1_ring.py`, 3 s.f. = relative difference ≤ 5e-4):

  | Case | Quantities compared | Largest relative discrepancy vs bsm2-python |
  |---|---|---|
  | Probe 1, 100 d constant feed (BDF) | pH, q_gas, p_CH₄, p_CO₂, VFA, S_ac; all 29 states + 6 ions | ≈ 5e-7 (S_ac) |
  | Probe 1 (Radau cross-check) | summary quantities | ≈ 1e-6 |
  | Probe 2, 3× overload step (BDF) | summary; all states; pH_min, q_gas_max | 1.3e-4 (S_ac, VFA) |
  | Dynamic influent, sample-and-hold, 280 d | daily pH (days 1–280), q_gas, S_ac; final 29 states + ions | 1.5e-4 (S_ac, day 62) |
  | Dynamic influent, linear interpolation, first 30 d | daily pH, q_gas, S_ac | < 5e-4 |

  **Acceptance met on all three cases in week 3.** No tolerance was loosened. One
  documented exclusion: the oracle's pH at t = 0 of the dynamic case is 8.49, an artefact
  of bsm2-python's ODE ion states initialised from the rounded R&J table (they do not
  close the charge balance until they relax); the algebraic pH of the same state is
  7.267, and the test asserts both facts instead of comparing that one sample.
- Step-size collapse test on the overload probe: BDF integrates the 3× step in ≈ 260
  accepted steps / ≈ 600 RHS evaluations, smallest step 2.4e-6 d, no failure.
- 8 decision-log entries (state order, algebraic ions, S_h2, matrix-as-data, parameter
  naming, solver/influent handling, oracle data and the definition of 3 s.f.).

**Numbers worth knowing**

- RHS cost ≈ 53 µs (pure NumPy/SciPy, of which the pH root-find ≈ 20 µs); Probe 1
  (100 d) integrates in ≈ 0.06 s, Probe 2 in ≈ 0.1 s. The 280-day sample-and-hold case
  restarts the integrator 26 880 times (≈ 10 steps + 1 Jacobian each) and takes
  ≈ 150 s; the linearly interpolated variant ≈ 40 s. bsm2-python (numba) takes 62 s
  and 17 s respectively for the same runs.
- Sample-and-hold and linear interpolation of the same 15-minute series differ at the
  third significant figure (final S_ac 59.95 vs 59.99 g COD m⁻³), so the influent
  treatment is part of any future ring-test definition.

**Blocked / open**

- Open-dataset identification (Milestone-1 exit criterion, §8) is still not started.
  → Done the same day by the anchor session (Milestone 1, second session, above).
- The sample-and-hold ring test makes `pytest -q` take ≈ 3 min. Acceptable for CI; if it
  becomes a nuisance, the candidates are an analytical Jacobian (removes ≈ 30 RHS
  evaluations per restart) or a compiled RHS, not a shorter horizon.
- Not done (out of scope for this session by design): SAO, ionic-strength correction,
  precipitation sink, Plants A–C, influent generator, Weinrich R3/R4 ports.

**Next session should start on**

1. Domain review of the PR (matrix entries, rate forms, pH/gas conventions), then merge.
2. Extension rows: SAO (+1 process, +1 biomass component) as the first structural
   extension, ring-tested against QSDsan/EXPOsan equations only (no dependency); then
   ionic strength in the speciation routine; then the precipitation sink.
3. Anchor-dataset search (§8), still owed from Milestone 1.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Session total | ≈ 1 h 45 min | — | one agent session; 4 vCPU container |
| Install: bsm2-python venv (throwaway) | ≈ 1.5 min (background) | 0.7 GB | outside the repo; numba JIT warm-up on first call |
| Oracle: dynamic influent, 3 modes | ≈ 105 s compute | 0.6 MB JSON + 2.4 MB gz influent in repo | hold 62 s, shipped 24 s, linear 17 s |
| Oracle: Probes 1–2 re-record | ≈ 10 s | — | values unchanged to all digits vs Milestone 1 |
| Model runs during development | ≈ 10 min compute | — | ≈ 5 full 280-day runs + profiling |
| Test suite (`pytest -q`) | ≈ 3 min | — | dominated by the 280-day sample-and-hold ring test |
| CI (GitHub Actions) | 3 jobs per push | — | expect ≈ 4 min per pytest job |

No LLM-agent compute inside the benchmark (no workflows yet); development cost only.

### Session 2026-09-02 (third session) — truth-model extensions on the PR #2 core

**Reconciliation first.** This session initially re-implemented the ADM1 core from
`main` because PR #2 was still open (see `docs/decisions.md`, "Duplicate ADM1 core").
On the lead's instruction PR #2 was merged with `main`, its CI fixed (`tests/__init__.py`)
and merged; the extension work was rebuilt on #2's core and PR #4 was repointed at it.
The duplicate core is discarded. CLAUDE.md now carries the follow-on-session rule.

**Done**

- `sim/adm1/model.py`: behaviour-preserving refactor exposing `integrate()` and
  `gas_exchange()` so an extended right-hand side reuses the influent handling and gas
  transfer unchanged. All base tests and the full ring test (including the 280-day
  dynamic case) pass unchanged.
- `sim/adm1/physchem_ext.py`: extended speciation with optional Davies activity
  correction and carbonate second dissociation; falls back to the base routine when
  both switches are off and S_ca = 0.
- `sim/adm1/extensions.py` + `configs/adm1/extensions.yaml`: extension declarations
  (components, processes with expression-valued stoichiometry, parameters, speciation
  switches), `compile_extended()` (validates names, rate code, overrides; embeds the
  base matrix), `rhs_extended()`, `simulate_extended()` returning an `ExtendedResult`
  with pH, activities, ionic strength and gas quantities.
- Extensions: SAO (X_sao, uptake + decay, own weaker NH₃ inhibition), ionic strength
  (Davies, A scaled to T_op), carbonate second dissociation (own switch, default off),
  calcite precipitation (S_ca, X_caco3, SI rate). Formulation, defaults and the lead's
  domain answers in `docs/decisions.md`.
- `tests/test_adm1_extensions.py`: 28 tests — conservation of every row (charge −2 for
  the calcite row by matrix convention, S_IC carrying charge 0 as a total; the calcium
  balance and the 2 eq/mol alkalinity drop are tested dynamically instead), the
  ionic-strength iteration cap raising, units on every derived quantity, state layout,
  compile-time rejections, inert
  identity against the Probe-1 oracle for all three additive extensions, the carbonate
  switch pinned as a small genuine change, SAO takeover (60-d HRT, 2.8 g N/L, 300 d)
  and washout (20-d HRT), SAO NH₃ term weaker than acetoclastic, Davies limits and
  A(T), ionic-strength pH/NH₃ shifts, calcite as a sink, all four together, determinism.
- Full suite on the combined code: 123 passed, including the dynamic-influent ring test
  (max relative discrepancy 1.5e-4, unchanged).
- Independent review round (coordinating session): ionic-strength iteration cap and
  criterion moved to `configs/adm1/solver.yaml` (`ionic_strength_solver`, relative
  criterion, non-convergence raises); a vacuous "charge balance closes" test replaced
  by calcium-balance and alkalinity-drop tests; inert tolerances tightened to the
  measured gaps (1e-5 / 1e-8 / 1e-5); washout test bounded from both sides; loader moved
  to `defaults.py`; rate table and stoichiometric matrices read-only; units table for
  every derived quantity; ionic strength reported whether or not the correction is
  applied; missing extension constants raise instead of defaulting.

**Blocked / open**

- No external oracle for the extended model; correctness rests on conservation,
  inert identity and qualitative behaviour. `k_m_sao`, `K_I_nh3_sao` and `k_prec` remain
  order-of-magnitude values for the external AD reviewer.
- With μ_max 0.08 d⁻¹ SAO cannot establish at a 40-day HRT under 250 mg/L free
  ammonia in this model; the takeover test therefore runs at 60 days. If Plant B is to
  show SAO at its HRT, `k_m_sao` needs the reviewer's number, not this one.

**Next session should start on**

1. Domain review and merge of PR #4 (extensions only).
2. Plants A–C (`sim/plants/`): geometry, temperature, feedstock definitions;
   `configs/plant_a_statistics.yaml` from the Tisocco et al. envelopes.
3. Influent generator (§6.1) with `anchor/ingest_muscatine.py` feeding the Plant-B/C
   statistics.
4. Weinrich R3/R4 ports as fitted models.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Session total | ≈ 3 h | — | ≈ 1 h lost to the duplicate core and its reconciliation |
| Duplicate core (discarded) | ≈ 1 h | — | 73 tests; not merged |
| Extensions on the #2 core | ≈ 1 h 15 min | — | worktree on the #2 branch |
| Full suite (`pytest -q`), combined code | ≈ 4.5 min per run, 4 runs | — | dominated by the sample-and-hold ring test |
| Domain-answer revision (SAO NH₃, carbonate switch, A(T)) | ≈ 40 min | — | incl. SAO takeover probes (≈ 1 min compute) |
| Review round (M1, M2, L1–L5, nits) | ≈ 35 min | — | 2 fast test runs + 1 full run (≈ 4.5 min) |
| CI (GitHub Actions) | 3 jobs per push on #2 and #4 | — | |

No LLM-agent compute inside the benchmark; development cost only.

### Session 2026-09-02 (fourth session) — extension follow-ups before the plant configs

PR #4 merged (07a7fae). The lead's three follow-ups were done on a branch from `main`:

**Done**

- (1) `K_I_nh3_sao` anchored to a cited literature range (0.02–0.1 kmol N m⁻³, from the
  pathway-shift window of Hao et al. 2017/2021, the tolerance ceiling of Westerholm
  2012 / Wang 2015 / Yan 2020 / Rocamora 2023, and the hydrogenotrophic-to-acetoclastic
  IC50 ratio of Liu et al. 2023); 0.05 is inside, so the constant and the takeover test
  stay. The ADM1–SAO modelling papers' tables could not be read (hosts blocked) and are
  listed in `docs/decisions.md` as the check that would change the constant.
- (2) SAO Level-6 scenario assigned to **Plant A**: Muscatine's SRT (mean 24.7 d,
  median 22 d) and feed-volume HRT (median 19.5 d) were computed from the daily file;
  it has no ammonia column, and a municipal digester at its pH and alkalinity sits an
  order of magnitude below the free-ammonia shift threshold. Recorded with the
  condition that the Plant-A configuration must let SAO establish (design content for
  the plant PR).
- (3) SAO pH inhibition uses the hydrogenotrophic limits; calcite's missing surface
  term, dissolution and retention are documented, with `calcite_SI` and a
  `calcite_undersaturated` flag among the derived quantities; K_sp(T) by Plummer &
  Busenberg (1982), no longer a config constant; strong-ion (monovalent) convention
  documented. 3 new tests (31 in the extension file).

**Blocked / open**

- Full texts of the four ADM1–SAO parameter papers (IWA, Elsevier, HAL, PMC) were
  unreachable from this environment; the literature anchoring rests on abstracts.
- Plant A's TAN/pH envelope is not yet in the repository; it is needed both for the
  influent generator and for the SAO-establishment condition.

**Plant configurations A/B/C — proposed in a draft PR (branch from the follow-ups
branch, since PR #5 was not yet merged).**

- `sim/plants/schema.py` (declared plant contract with units and sources; hidden
  active-volume error as a distribution), `sim/plants/__init__.py` (loader, seeded
  sampling of the hidden geometry, declared vs true `PlantGeometry`),
  `configs/plants/plant_{A,B,C}.yaml`, `configs/plant_a_statistics.yaml` (Tisocco
  envelopes as recorded; untranscribed fields null with `todo`),
  `scripts/plant_a_sao_probe.py`, `tests/test_plants.py` (9 tests; B/C statistics
  re-derived from the committed Muscatine file).
- The seven design questions were answered by the lead the same day and the configs
  are **frozen** (`docs/decisions.md`, "Plant configurations A/B/C — frozen"):
  `k_m_sao` 4.0 (μ_max 0.16 d⁻¹, Westerholm et al. 2019), Plant A HRT 35–45 d with the
  feed derived from it, B as Muscatine co-digestion with load swings, C as the
  sludge-only controlled pair of B, BSM2 headspace ratio, ideal CSTR with imperfect
  mixing as a fault-injection truth variant, and the Plant-A ammonia envelope left to
  the lead. Proposal copy at v0.3. SAO takeover at Plant A is now a test (12 plant
  tests; full suite 139 at the time; 141 after the engineering review below).

- The lead transcribed the Plant-A ammonia envelope (digestate TAN 2.3–4.3 kg N m⁻³,
  feed TAN/TS, the paper's adapted acetoclastic K_I of 1.0 kg m⁻³) into
  `configs/plant_a_statistics.yaml`; the SAO test now reads its midpoint. Plant A
  hydraulics are AFBI-anchored only; Foulum is the thermophilic envelope.

**Blocked / open**

- Plant A digestate pH (plotted only in Tisocco 2024) and hence free ammonia remain
  untranscribed.

**Next session should start on**

1. Influent generator (§6.1) with `anchor/ingest_muscatine.py` for Plants B/C and the
   Tisocco feedstock tables for Plant A.
2. Fault-injection API, including the imperfect-mixing truth variant.
3. Weinrich R3/R4 ports as fitted models.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Literature search | ≈ 25 min | — | Consensus abstracts + web search; every full-text host blocked |
| Code + tests + docs | ≈ 35 min | — | 2 fast test runs, 1 full run |

No LLM-agent compute inside the benchmark; development cost only.

### Session 2026-09-02 (fifth session) — salvage from PR #7 into the #6 contract

PR #6 merged (5237ac7). A parallel session had built a second plant layer (PR #7, draft,
different schema); the lead kept #6 as the design authority and asked for #7's
engineering to be salvaged with no design re-decision (`docs/decisions.md`, "Duplicate
plant layer — salvage"). Branch `claude/milestone-2-salvage-pr7` from `main`; PR #7
closed as superseded.

**Done**

- `sim/influent/` (new package; the home of the §6.1 influent generator, whose
  stochastic dynamics are a later session): `schema.py` (`CODFractionation`,
  `FeedFractionation` keyed by the plants' feed ids with kind cross-check, units on every
  field), `fractionation.py` (seeded Dirichlet draw of the hidden true fractionation,
  one `default_rng(seed)` stream in sorted feed order, order-independent and
  deterministic), `mapping.py` (recipe → 26-state ADM1 influent, flow-weighted; OLR and
  COD loading; TKN implied vs declared; `nominal_mass_rates` from a `PlantConfig`),
  `defaults.py` (loader).
- `configs/influent/feed_fractionation.yaml`: PR #7's seven feed compositions with
  their sources and "assumed" notes verbatim, every value `# DESIGN` and
  `status: provisional` (decisions log, "Feed fractionation values are provisional").
  The plant-level `N_I` override #7 used is recorded per feed as
  `inert_N_I`, not applied anywhere.
- `sim/plants/mixing.py` (parked): the two-zone imperfect-mixing structure from #7's
  `reactor.py`, compiled on a `PlantGeometry` (true volume from `true_geometry`); the
  Level-6 truth variant for the fault-injection API, not part of the plant contract.
  Bitwise reduction to `simulate` and `simulate_extended` at β = φ = 0; analytical
  tracer solution; fast-exchange limit (gas bookkeeping); the contract is asserted to
  stay CSTR-only.
- Tests: `tests/test_influent.py` (14) and `tests/test_mixing.py` (7), 21 new; full suite
  162 passed (see the resource table). Duplicates of #6's tests dropped.
- Not carried from #7: `PlantDeclared`/`PlantTruth`, its plant YAMLs, hidden-volume
  sampler, 100-day plausibility table, parameter-override field, `dilution_water`.

**Blocked / open**

- ~~Pending: Plant A ammonia envelope from the lead~~ **Resolved with the PR #8
  review**: the lead's envelope is identical to the block PR #6 committed
  (`configs/plant_a_statistics.yaml` unchanged; addendum in `docs/decisions.md`).
  `test_sao_establishes_at_plant_a` reads the TAN midpoint from the file and carries
  no envelope literal.
- The catalogue values are provisional; the influent generator cannot be frozen until
  the lead reviews them. A first read against Tisocco 2026 Table 1 and the sludge/FOG
  literature is posted on PR #8: the fractionations and the declared COD/VS are not
  mutually consistent for high-strength waste (−20 %), primary sludge (−15 %) and FOG
  (−12 %), and the cattle-slurry inert share (0.24) is at the degradable end of the
  literature; to settle at the freeze.
- **Inert nitrogen decided** (lead, `docs/decisions.md` "Per-feed inert nitrogen in the
  truth model"): the truth model applies the per-feed `inert_N_I`, the fitted model keeps
  the ADM1 default, an intentional structural mismatch. Implementation belongs to the
  influent-generator session.
- The 100-day plant plausibility check of #7 returns with the influent generator, once
  the recipes and the `N_I` question are settled.

**Decided after the merge (lead, recorded in `docs/decisions.md` "Feed catalogue
consistency").** (1) COD/VS is derived from the fractionation, the literature value
becomes a ±10 % check field enforced by a test; FOG's mass/COD-share mix-up is fixed and
the HSW and primary-sludge splits adjusted and cited. (2) The cattle-slurry hidden-truth
Dirichlet is centred at inert 0.40 with spread 0.30–0.50 (κ ≈ 100). (3) Tisocco 2024
Table 1 N is g N per kg TS (silage 25.6 / 21.8); the untraced 7.28 g/L is traced or
dropped. The entry records that the 2024 column reads as total N (it reproduces the
ESM's slurry `S_IN`), which the session must settle before deriving `tan`.

**Next session (influent generator) should start on, in this order**

1. `inert_N_I` in the truth model: COD-weighted mean of the fed feeds' values as a
   hidden truth parameter; fitted model keeps the ADM1 default (decision "Per-feed inert
   nitrogen in the truth model").
2. Catalogue consistency (1): derived `cod_per_vs`, literature check field, ±10 % test;
   FOG, HSW and primary-sludge adjustments cited in the YAML.
3. Catalogue consistency (2): cattle-slurry fractionation re-centred at inert 0.40,
   κ ≈ 100, with the BMP citation.
4. Catalogue consistency (3): silage (and slurry) TAN/TKN from the 2024 Table 1 basis
   once the column's meaning (ammoniacal vs total N) is settled; trace or drop 7.28 g/L.
5. Then the generator dynamics (§6.1) on `sim/influent`: delivery process from the
   `FeedStream` schedules and `zero_days_fraction`, assay noise and lag, seasonal drift,
   mis-logged deliveries; `anchor/ingest_muscatine.py` for the B/C statistics.
6. Fault-injection API; the imperfect-mixing scenario picks up `sim/plants/mixing.py`
   and owns the `(β, φ, k_ex)` distribution that #7 had as a plant prior.
7. Weinrich R3/R4 ports as fitted models.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Reading #6, #7, decisions, proposal | ≈ 15 min | — | |
| Code + tests + docs | ≈ 40 min | — | 2 fast runs of the new tests (≈ 2 s), 1 full run |
| Review round (envelope check, inert-N decision, composition read) | ≈ 20 min | — | 1 fast run, 1 full run |
| Full suite (`pytest -q`) | ≈ 2 min 40 s, 162 passed | — | dominated by the sample-and-hold ring test, as before |

No LLM-agent compute inside the benchmark; development cost only.

### Session 2026-09-02 (sixth session) — influent generator (§6.1)

PRs #8 and #9 merged (41ffdd4). Branch `claude/milestone-2-influent-generator` from
`main`. The lead's four catalogue answers were applied first, then the generator.

**Done**

- **Per-feed inert N in the truth model** (`sim/influent/nitrogen.py`): the truth `N_I`
  is the inert-COD-weighted mean of the fed feeds' `inert_N_I`, a hidden truth parameter
  derived from catalogue + recipe; `truth_parameters` returns a copy of the BSM2 set, the
  file and the loaded default are untouched (tested); `feed_tkn` is the assay TKN. The
  mismatch is documented as intentional; a test shows it is real for Plants A and B and
  absent for C (both sludges carry the BSM2 value).
- **Catalogue consistency (1)**: `cod_per_vs` is derived from the fractionation
  (`1 / Σ f_i/e_i`, equivalents 1.19 / 1.42 / 2.90 / 1.07, inerts at 1.19);
  `cod_per_vs_literature` is a check within `cod_per_vs_tolerance` (10 %), enforced by
  the schema and by tests. FOG fixed (lipid COD share 0.95 → 2.72), HSW re-split (lipid
  0.75 → 2.15 vs the measured 2.23), primary sludge re-split (lipid 0.35, inerts 0.33 →
  1.56 vs 1.60), each with its reason beside the value. Total COD now follows the true
  fractionation (a different composition carries a different COD per VS).
- **Catalogue consistency (2)**: cattle slurry at inerts 0.40 (particulate 0.38 +
  soluble 0.02), κ 100 (sd 0.049 on the inert share, 2.5–97.5 % ≈ 0.30–0.50, tested);
  carbohydrate 0.18, not the entry's 0.16, so the shares sum to one.
- **Catalogue consistency (3)**: both Tisocco papers read in full (Springer PDF + ESM;
  Europe PMC). The 2024 Table 1 "NH4-N [g/kg TS]" row is total N (it equals XP/6.25 for
  silage; the ESM feeds it as `S_IN`; the Foulum measured NH4-N is 0.49 of it); silage
  and slurry `tkn` on that basis at the catalogue TS, `tan` by cited TAN/TKN ratios
  (0.10, 0.55); the 2026 "7.28 g/L" cannot be traced and is dropped.
- **Generator** (`sim/influent/generator.py`, `configs/influent/generator.yaml`):
  delivery days (continuous / weekday with skips / two-state Markov), lognormal AR(1)
  amounts with a seasonal factor, per-delivery TS with its own AR(1) and season,
  unrecorded deliveries and mis-logged masses, routine assays with noise, lag, unit and
  basis, and a daily sample-and-hold `Influent`; one `default_rng(seed)` per run in a
  documented order after the true-fractionation draw. Hidden truth (`InfluentTruth`)
  and the visible `OperatorRecord` are returned to the run layer; nothing is written.
- **`anchor/ingest_muscatine.py`**: unit-explicit parsing of the daily file (gallons,
  °F, cfm with a "reference conditions unknown" flag) and the §8 step-2 delivery and
  assay statistics; the generator's Plant B/C blocks are re-derived from it by tests
  (zero fractions, weekday patterns, nonzero medians, log spreads, lag-1, seasonal
  amplitudes; HSW's mean no-delivery run 6.9 d reproduced by the Markov chain).
- Tests: `tests/test_influent.py` 19 (was 14), `tests/test_generator.py` 12,
  `tests/test_ingest_muscatine.py` 4. Four decision-log entries.

**Blocked / open**

- Engineering review of PR #10 (coordinating session) applied the same day: weekly
  assay schedules anchored to the first eligible day (a weekend start produced none);
  assays sample logged deliveries only (no hidden-truth leak); the 30-day Plant C
  integration now runs the truth parameters and asserts methane per COD fed (0.55,
  band 0.40–0.70) and linear scaling with the load; the stream-order test now changes
  the first-sorted feed's variate count; moisture log sds by quadrature; unit
  descriptions tested on every generator model; docstring corrections (decisions log
  addendum).
- **Freeze answers applied** (lead, same day; `docs/decisions.md`, "FREEZE ... silage on
  the Tisocco 2024 basis; the inert COD equivalent is per feed"): grass silage moved to
  the 2024 basis (TS % FM, composition per kg TS, VS = TS − ash), `inert_cod_equivalent`
  became a per-feed field (1.2 lignocellulosic, 1.42 sludge-derived, FOG and food waste
  at the sludge value by instruction). Cattle slurry moved to the same basis because the
  mixed basis put Plant A's OLR at 1.17 against the published 1.4–2.1 (1.78 with both on
  2024) — flagged for the lead in the decision entry and on the PR.
- The rest of the catalogue stays `provisional` until the lead freezes it; every changed
  value is listed in the PR checklist.
- Assay noise and lags, mis-log and unrecorded-delivery rates, feed pH values and the
  Plant A moisture statistics are assumed (marked `ASSUMED` in `generator.yaml`).
- Temperature seasonality is left to the plant heating / observation model; the
  Level-3 "feed mislabelled" scenario is a fault injection on the mapping, not part of
  the generator.
- The 1-minute SCADA file is not ingested (the observation model's job).

**Next session should start on**

1. Fault-injection API (§6.1): scenario YAML → truth variants (imperfect mixing via
   `sim/plants/mixing.py`, feed mislabelling on the mapping, unrecorded-delivery and
   moisture-drift scenarios on the generator's parameters, the SAO/precipitation
   omissions on the fitted model); the run layer that writes `runs/<id>/truth/`.
2. Observation model (§6.1) with the SCADA noise and dropout statistics.
3. Weinrich R3/R4 ports as fitted models.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Reading (CLAUDE.md, decisions, milestones, proposal, sim/influent, plants, tests) | ≈ 15 min | — | |
| Literature (Tisocco 2024 PDF + ESM via Springer; 2026 via Europe PMC) | ≈ 15 min | 10 MB scratch | PyMuPDF for the PDF (pdfminer/pypdf broken by the container's `cryptography`); the 2026 supplement (mmc1.docx) unreachable on PMC and Elsevier |
| Tasks 1–4 (code, YAML, tests) | ≈ 30 min | — | 3 fast runs |
| Generator + ingest + tests | ≈ 45 min | — | generator ≈ 0.05 s per 365-day plant run |
| Docs | ≈ 15 min | — | |
| Full suite (`python -m pytest -q`) | ≈ 2 min 44 s, 182 passed | — | dominated by the sample-and-hold ring test |
| Review round (M1–M3, L1–L7 of the coordinating session) | ≈ 25 min | — | 2 fast runs, 1 full run (see the PR for the count) |

No LLM-agent compute inside the benchmark; development cost only.

### Session 2026-09-02 (seventh session) — observation model and fault injection

PR #10 merged (2204dcf), including the lead's freeze answers. Branch
`claude/milestone-2-observation-fault-injection` from `main`.

**Done**

- **Observation model** (`sim/observation/`, `configs/observation/sensors.yaml`;
  `docs/decisions.md`, "Observation model"): 20 truth channels with units and
  conventions; the declared sensor model (schedule, fouling, bounded drift with
  recalibration, noise, saturation, flatline, conditional missingness, lag); 15 sensors
  and the three tier masks, with tier containment enforced by the schema. Digestate VS
  comes from the COD states and the influent's own inert equivalent; TS adds a
  conserved-ash tracer, so the frozen ADM1 core gains no state. One seeded stream per
  run, consumed per sensor in sorted order.
- **Anchored sensor values**: digester-temperature noise (0.029 K) and biogas-flow noise
  (2.1 % relative) plus both flatline occupancies are re-derived from the Muscatine
  1-minute SCADA file (89 MB, fetched and checksum-verified) by
  `anchor.ingest_muscatine.scada_noise_statistics`. The FOS/TAC overload threshold (0.40)
  is the 92nd percentile of the plant's own column, which the channel reproduces to
  r = 0.99. Every missingness rate is ASSUMED — the SCADA file is pre-cleaned and 100 %
  finite, so no dropout statistics exist.
- **Fault-injection API** (`sim/faults/`): magnitude semantics for all 17 fault types
  (unit, range, target, layer) with the benchmark-card table rendered from the same
  table; `build_plan()` routing into six per-layer directive objects; appliers for the
  parameter segmentation, the state corruption, the truth reactor's mixing structure and
  the fitted model's extension list. The influent and observation layers consume their
  directives inside `generate_influent()` and `observe()`.
- **The fault layer has its own random stream**, so a faulted run differs from its clean
  twin only by the fault (tested on both layers).
- **Level-6 imperfect mixing wired in**: the parked two-zone reactor is now the truth
  variant. It is the CSTR bit for bit at magnitude 0; at a stagnant fraction of 0.30 the
  gas deficit is 24.7 / 41.2 / 57.9 m³ d⁻¹ at 0.6× / 1.0× / 1.4× the feed — proportional
  to the load, the hydraulic signature the row asks for.
- **`tests/test_plausibility.py`**: the Milestone-2 exit criterion as a test (published
  ranges and the anchor's own biogas). It caught the FOG solids content — see below.
- Tests: 15 observation, 11 fault, 4 plausibility; two decision entries.

**Domain findings for the lead (flagged, not silently absorbed)**

- **FOG solids were an order of magnitude too high.** At the assumed 10 % TS, FOG alone
  was 5,813 of Plant B's 10,965 kg COD d⁻¹ (OLR 5.97 kg COD m⁻³ d⁻¹); the truth model
  produced 4,395 m³ d⁻¹ of biogas against the 2,111 m³ d⁻¹ per digester the Muscatine
  file measures, and under the generator's swings **the digester collapsed** (pH 4.50,
  CH₄ 0.9 %, acetate 10 kg COD m⁻³ over 180 d). Set to the anchor-derived **2.0 %**: the
  same run sits at pH 6.93, CH₄ 67 %, biogas 2,582 m³ d⁻¹ (+22 % on the measured value,
  inside the uncertainty of the conversion). Pinned by the plausibility test.
- **Sensor specs and the missingness rule** are the lead's to review: two values anchored,
  everything else assumed, and no dropout statistics exist in the anchor at all.

**Blocked / open**

- H₂S is not modelled (no sulfur in ADM1), so §6.4's Tier-C off-gas H₂S has no truth to
  observe; declared rather than faked.
- Reactor temperature varies only as sensor noise: the truth model integrates at a fixed
  set point, and the heating model that would use the plant's `day_sd_K` is not built.
- Workflow-layer faults (`tool_failure`, `adversarial_log_note`) are routed and typed but
  applied by the run harness, which does not exist yet.
- The requested-assay budget of §6.4 (assays beyond the tier's schedule, at a cost) is
  not implemented; it belongs with the tool registry.

**Self-review of PR #11 (same session, at the lead's request)**

Six findings, all fixed on the branch and recorded in `docs/decisions.md`: the correlated
noise draws (real, one sensor affected), the ash tracer ignoring the hold convention
(latent), the mixing constants hard-coded rather than configured, the implicitly ordered
fault target, one dead helper and one untyped result. The rule-1 hygiene check now covers
`sim/faults` and `sim/observation`. The conditional-missingness test was re-sized after a
flake: pooled over forty seeds the estimator is 2.055 ± 0.088 and 1.981 ± 0.061 against
an expected 2.0, so it was sample size and not bias. Stated plainly: this is a
self-review, not an independent one.

**Next session should start on**

1. The run harness: `runs/<id>/truth/` and `calls.jsonl`, wiring generator → truth model
   → observation record → scenario, with the workflow-layer faults applied.
2. The remaining scenario YAMLs (19 of them, v0.3) with their answer keys.
3. Weinrich R3/R4 ports as the fitted models.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Freeze answers + merge of PR #10 | ≈ 25 min | — | 1 full suite run |
| SCADA fetch | ≈ 4 min | 89 MB (git-ignored) | checksum-verified by `anchor.fetch` |
| Observation model + config + tests | ≈ 55 min | — | SCADA statistics ≈ 20 s per channel |
| Fault API + wiring + tests | ≈ 45 min | — | mixing runs ≈ 2 s each |
| Plausibility investigation (FOG) | ≈ 20 min | — | 8 steady-state runs |
| Docs | ≈ 15 min | — | |

No LLM-agent compute inside the benchmark; development cost only.

---

### Session 2026-09-02 (seventh session, continued) — the lead's freeze applied to PR #11

Same branch. The lead answered the two flags raised above (sensor specs, missingness rule)
and approved the three domain findings; PR #11 is now the Milestone-2 observation and
fault-injection component, reviewed and marked ready.

**Done**

- **Missingness restructured as a tier policy** (`MissingnessPolicy`), because the lead
  gave the base rate per tier (8/4/2 % at A/B/C) and the multipliers per instrument kind
  (4× overload and 3× foaming online, 1.5× lab). Two more values moved with it by the same
  argument — a tier is the plant's monitoring capability, not the instrument's: laboratory
  turnaround (7/3/1 d) and recalibration cadence (90/30/30 d). `SensorSpec` lost
  `missingness` and `lag_d`; `DriftModel.recalibration_interval_d` became the boolean
  `recalibrated`. Tiers are still masks on identical truth.
- **Sensor defaults set to the lead's figures** (`configs/observation/sensors.yaml`,
  version 2), with the two per-month drifts converted to random-walk scales — pH
  0.05–0.1 pH/month → `sd_per_sqrt_d` 0.0137 (the midpoint of 0.0091–0.0183), CH₄
  0.5 %/month → 0.0009 — and the CH₄ tolerance read as ±1 *percentage point* of methane
  content rather than 1 % of the reading.
- **`docs/benchmark_card.md` written**: intended use, the explicit non-claims, the
  anchoring status of each plant, the hidden/visible table, known limitations, and §5.1
  "corrections the anchor caught", where the FOG solids error is recorded at the lead's
  instruction.
- **Tests follow the restructuring** (19 in `tests/test_observation.py`): the tier
  properties as declared, and observed — Tier A loses ~4× the samples of Tier C on the
  tiers' shared sensors and identical truth; the weekly assay's lag is the tier's; and
  with only the cadence varied (same stream, same draws) the pH walk's rms offset scales
  as the √3 the reset interval predicts, resetting at every boundary and only there.
- Decisions entry, `configs/README.md` and this file updated.

**Flagged to the lead (interpretations where the answer was silent)**

- The single lab multiplier (1.5×) is applied to **both** flags, not overload alone.
- The tier's recalibration cadence applies to every sensor declaring `recalibrated: true`,
  so the CH₄ analyser is now recalibrated monthly at B/C and quarterly at A.
- **TAN** (cv 5 %) and the **H₂ cell** (cv 15 % + 1 ppm floor) were not in the lead's list
  and keep the branch's assumptions. The 8 % VFA figure is applied to all four speciated
  assays; valerate sits near the quantification limit, so 8 % is probably optimistic there.

**Blocked / open**

Unchanged from the entry above (H₂S, reactor temperature, workflow-layer faults, the
requested-assay budget). The missingness rates remain **assumed** and unfittable: the only
open SCADA file is pre-cleaned.

**Next session should start on**

1. The run harness: `runs/<id>/truth/` and `calls.jsonl`, wiring generator → truth model
   → observation record → scenario, with the workflow-layer faults applied.
2. The remaining scenario YAMLs (19 of them, v0.3) with their answer keys.
3. Weinrich R3/R4 ports as the fitted models.

**Resource cost (this continuation)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Schema/config/model restructuring | ≈ 20 min | — | |
| Test updates and re-sizing | ≈ 20 min | — | 3 suite runs + a 40-seed convergence check |
| Benchmark card and decisions entry | ≈ 20 min | — | |

---

### Session 2026-09-02 (seventh session, review pass) — PR #11 reviewed and merged

The lead approved #11 with one change (valerate assay cv 15 % plus a 0.05 g/L floor) and
asked for an independent review before merging.

**Done**

- **Valerate** at cv 0.15 with `sd_abs` 0.05 kg m⁻³; the other three speciated acids stay
  at 8 %. Flagged: with a floor the size of the quantity, 17 % of reported values are
  negative (565 samples, mean 0.0494, sd 0.0497, min −0.102). Left unclipped; the three
  options and their costs are in the decisions log for the lead.
- **Independent review** (fresh context, instructed to verify rather than trust and to try
  to construct broken implementations that pass each test). Nine real defects, all fixed.
- **The one that mattered: every VFA channel was 1000× too small.** `kmol/m3 × kg/kmol`
  already gives kg/m3; the extra `/1000` had no dimensional justification. FOS/TAC was
  therefore 1000× small, and the overload and foaming flags are thresholded on it — so
  `condition_flags` returned all-`False` on every real run and **conditional missingness,
  the §6.1 property this component exists to deliver, never fired**. The test that claimed
  to check the arithmetic restated the implementation and passed under any scale error.
- Eight more: sub-interval episode durations inflated the anchored flatline occupancies
  2.5–5×; `scada_noise_statistics` mis-marked runs (re-measured 0.0765 % and 0.0144 %);
  `random_gaps` was not MCAR; `ph_electrode_drift` never produced its drift-then-step
  signature; `cod_total`/`vs` excluded the extension states, so SAO biomass — the Level-5
  signal — was missing; a `saturated` flag could contradict its own reading; the benchmark
  card was not actually tied to `benchmark_card_rows()`; plus a float off-by-one, an
  unvalidated over-long horizon and two `x or Default()` traps.
- Two found in this session's own pass first: `channels_from_two_zone` mixed liquids in
  FOS/TAC, and `ash_trajectory` ignored the influent's declared `interpolation`.
- `condition_flags` was O(n²) and had become the suite's bottleneck; now a binary search,
  with a test against the definition it replaced on an irregular grid.
- Tests 215 → **233**.

**Flagged to the lead (needs a decision, not fixed)**

- **The simulated FOS/TAC distribution sits well below the plant's.** With the units right,
  a healthy simulated digester is at 0.01–0.07 against the anchor's median 0.23; at 2.5×
  feed Plant B reaches 0.15. The 0.40 threshold is reachable under load, but it will fire
  on far fewer simulated days than the anchor's "~8 % of days". Closing the gap is a
  feed-catalogue or kinetics change, not a threshold change.
- Whether below-LOQ valerate should be clipped, censored, or left negative.

**Recorded, not fixed** (decisions log): `hazard_per_d` typed as a fraction; repeated
observation faults on one sensor overwrite rather than compound; `tool_failure` cannot name
a tool; `UnrecordedDelivery` truncates a fractional onset; a first-sample `flatlined` flag
is reported but nothing is held.

**Next**

Scenario generation for gate G1: all 19 scenarios at three tiers on Plants B and C, the
Level 2–5 Tier A subset plus the three ammonia scenarios on Plant A, hidden truth written
only to `runs/<id>/truth/`, and an anchor-comparison report within a declared tolerance.
That needs the run harness (`runs/<id>/truth/`, `calls.jsonl`) built first.

**Resource cost (this pass)**

| Item | Wall-clock | Notes |
|---|---|---|
| Valerate change | ≈ 10 min | |
| Independent review (subagent) | ≈ 15 min | 53 tool calls, fresh context |
| Applying nine findings + tests | ≈ 70 min | 4 full suite runs |
| Docs, PR body | ≈ 20 min | |

### Session 2026-09-03 — duplicate PR closed, its anchor salvaged, and the launcher fixed

A parallel session had built the observation model and the fault-injection API a second
time (PR #12, `sim/observe/` + `sim/faults/`, CI green). The lead ruled PR #11 canonical
and closed #12, keeping three things from it. Branch
`claude/salvage-scada-anchor-offline` from `main` at b469317.

**Done**

- **The SCADA anchor is now reproducible from a fresh clone.**
  `anchor/derived/muscatine-scada-window.csv.gz` (days 240–300 of the record, 86,400 rows,
  three columns, 629 KB, ODC-By with attribution) and
  `anchor/derived/muscatine-scada-sensor-statistics.json` (full-record statistics, the
  window's, the row-dropout statistics and the parent's SHA-256), written by
  `scripts/muscatine_scada_observation.py`. `scada_noise_statistics` reads the gzipped
  extract, so the two anchored **noise** values are re-derived in CI instead of skipping;
  the config is checked against the committed JSON always, and the JSON against the 88.8 MB
  parent when it is present. The window was picked by measuring candidates against the year
  on the tolerances the test already used (temperature exact, gas cv within 0.0013).
- **Tier C online missingness is measured**: 0.00097 per sample, from 19 row gaps in
  347.8 d of SCADA (`scada_row_gap_statistics`). The earlier "the anchor carries no
  dropouts" was true of the file's cells and false of its rows. Carried as a narrow
  `base_rate_overrides[tier][kind]`; Tiers A/B and every laboratory rate stay assumed and
  the tier structure stays, with a test asserting `("C", "online")` is the only exception.
- **Temperature saturation** is the data dictionary's 85–150 °F (302.594–338.706 K) instead
  of an assumed 273–353 K; the record sits at the floor on 0.066 % of its minutes.
- **`CLAUDE.md` opens with who may start a component session**: the routine never launches
  one; the lead sends `launch: <component>` to the coordinator after the previous PR
  merges. Two decision entries record the ruling and the process change.
- Tests 233 → **238** (five added, three of #11's updated where the contract changed, not
  around it). Two of the five need the git-ignored SCADA parent and skip without it; the
  window test — the one that closes the gap — runs everywhere.

**Blocked / open**

- Unchanged from the previous session: the simulated FOS/TAC distribution sits below the
  plant's, and the below-LOQ valerate question is still open.
- The window cannot carry the flatline occupancies (rare events) or the dropout rate
  (unrepresentative over 60 days); both stay full-record figures in the JSON.

**Next session should start on**

Nothing is launched automatically any more. The next component — scenario generation for
gate G1 — starts when the lead sends `launch: scenario generation (G1)` to the
coordinating session, after this salvage merges. It still needs the run harness
(`runs/<id>/truth/`, `calls.jsonl`) first.

**Resource cost this session (rough)**

| Item | Wall-clock | Disk | Notes |
|---|---|---|---|
| Establishing the duplication and reporting it | ≈ 15 min | — | diff against `main`, comparison of both implementations |
| Window selection (13 candidates scored) | ≈ 10 min | 88.8 MB parent (git-ignored) | one full parse per candidate |
| Salvage code, config and tests | ≈ 45 min | 629 KB committed | |
| Docs (decisions, milestones, CLAUDE.md) | ≈ 20 min | — | |
| Full suite | ≈ 5 min per run | — | |

No LLM-agent compute inside the benchmark; development cost only.

---

## Milestone 3 — Observation model and fault-injection API (weeks 7–9)

### Session 2026-09-03 (eighth session) — the run harness, the 19-scenario library, gate G1

Branched from `main` at `b469317` (PR #11 merged). This is the gate-G1 session: build the
`runs/<id>/` layer, write the other 18 scenarios, generate the §7 matrix, and compare the
generated statistics with the Muscatine anchor inside tolerances declared in advance.

**Done**

- **The run harness** (`sim/run/`, `state/`). `generate_run` wires every frozen component
  together — `build_plan` → hidden geometry → `generate_influent` → a burn-in on the
  plant's median recipe → the truth model, segmented where a parameter fault has an onset
  → channels → the tier's mask → files. Two writers, one per region, so the rule-1
  boundary is structural rather than procedural. `generate_cells` integrates the truth
  **once** per (plant, scenario) and masks it three times, which is how §6.4's "tiers are
  masks on identical truth" becomes a guarantee rather than a hope.
- **`state/provenance.py`**: the append-only `calls.jsonl` of rule 3, with an argument
  *fingerprint* rather than the arguments (a trajectory is not a log line). A second
  writer continues the sequence, which is what the tool registry will do.
- **`state/run_view.py`**: the workflow-facing loader. Hidden truth is not refused, it is
  unnameable — the view is rooted at `observations/` and every path is resolved and
  required to stay inside it. `tests/test_truth_isolation.py` now drives that on a real
  run, after first asserting the truth *is* on disk.
- **The manifest is redacted, not truncated.** Written complete (scenario, seeds, fault
  layers, config hashes, git SHA) because reproducibility needs it; a workflow gets a
  projection with no field for any of the three. `REDACTED_FIELDS` and a test partition
  the manifest exactly, so a new field cannot be forgotten on one side.
- **All 19 scenarios**, each with its answer key and a `notes` field saying what a workflow
  should notice and what the characteristic failure is. Every magnitude is inside the range
  `sim/faults/schema.py` publishes and its choice is argued in the file's own header.
- **The §7 matrix generates end to end: 114 of 114 cells**, 44 distinct truth integrations,
  13 min wall-clock, 40 MB. 96 factorial cells on B and C, 18 on Plant A.
- **`docs/g1_anchor_report.md`** plus `anchor/compare_generated.py` and
  `tests/test_g1_anchor.py`, which recomputes the report's generated block verbatim.
- Tests 233 → **296** at the time this entry was first written; the entry's own numbers
  were left at their first-pass values and are corrected below (L2 of the 2026-09-04
  review).

**Gate G1: the stated criterion is met, and there is a blocking finding underneath it**

*Met.* Every scenario generates; hidden truth is written only to `runs/<id>/truth/` and is
unreachable through the workflow API; **every influent statistic is inside its declared
tolerance** — per-stream delivery medians (ratios 0.95–1.00), spreads (1.01–1.08), zero
fractions, total feed flow (1.08), the VS fractions, the HSW COD and the organic loading
rate (1.13). Biogas is **1.41×** the plant's measured mean, inside the inherited 0.6–1.5
band. *(This entry originally said 1.37×, the first-pass figure measured before the lead's
rulings 1 and 3 of the same day moved it; corrected 2026-09-04.)*

*Blocking.* **Plant B acidifies on 5 of 12 clean Level-0 seeds** (pH 4.6–5.0, 0–0.31
methane) under the frozen configuration. It reproduces with declared geometry, the
published initial state and no burn-in, so it is not the harness.
`test_plant_b_survives_the_generator_swings` missed it because it tests one seed — and that
seed is one of the seven that survive. Across the matrix: 87 of 114 cells sound, all 27
that are not being Plant B. The likeliest cause is that `plant_B.yaml` documents the
high-strength waste as "blended in a 65,000-gal tank" (~6 d of hold-up) and the generator
feeds truck arrivals straight to the digester. **Not fixed** — it changes the frozen
generator — but every run is now labelled sound or soured and the rate is pinned by a test
that fails if it goes to zero as well as if it gets worse.

*Three output rows fail their declared tolerance,* and they are one finding: VFA 0.054
against 1.178 kg m⁻³, alkalinity 2.78 against 5.04 kg CaCO₃ m⁻³, FOS/TAC 0.021 against
0.232. This is the realism gap the PR-#11 review recorded, now measured on a panel. Its
consequence is worse than the rows: the overload flag fires on 0 % of days in five of the
seven sound runs, so conditional missingness — and with it the Level-4
`informative_missingness` row — has nothing to act on in most healthy Plant B cells.

**Flagged to the lead (needs a decision; none of it was changed here)**

1. **Plant B's stability** and the missing HSW/FOG buffer tank (above).
2. **The VFA/FOS-TAC gap** and what closing it would take (`g1_anchor_report.md` §6). Two
   of the five options actually change the answer: the acetate-uptake kinetics, and the
   buffer tank.
3. **Plant A never reaches a steady state.** Its SAO succession completes at ~800 d with
   the acetoclastic methanogens washed out entirely, at which point all three ammonia
   scenarios are inert (doubling `K_I_nh3` moves gas by 0.002 %). The burn-in is therefore
   set to leave a mixed community at 200 d, and the succession is documented rather than
   hidden. Either `k_m_sao` is too fast, or Plant A's ammonia envelope is too high, or
   Plant A is defined as a digester in transition — the third is implemented.
4. **There is one answer key per scenario, not one per tier**, so S2-02 (methane-analyser
   flatline, a Tier-B instrument) has an unreachable conclusion at Tier A.
5. **Level-8 rows now carry an underlying fault**, because the frozen schema requires a
   truth label and forbids `none` above Level 1 — and the constraint turns out to improve
   the rows.
6. **Plant A's ammonia rows run at all three tiers** (§7 pins Tier A only for its Level 2–5
   subset and is silent on these).
7. **Budgets** are a three-band proposal (4,000/6,000/8,000 simulator evaluations by level);
   the proposal fixes only the Appendix-B example.

**Changed, with the reason stated**

- `tests/test_scenario_schema.py` asserted `S2-03.seed is None`. The Appendix-B example now
  carries seed 1023, because rule 4 forbids an implicit seed and the matrix refuses a
  scenario without one. Nothing else about the example changed and the test still pins the
  rest of it.
- `configs/adm1/initial_state_rj2006.yaml` is new: the published steady state as data, so
  `sim/` need not import the disposable probe code. A test asserts the two agree.

**Next session should start on**

1. The lead's answers to items 1–3 above. Item 1 in particular gates the factorial: until
   Plant B is reliably stable, roughly a third of its cells are crashed digesters.
2. The tool registry v1.0 (§6.2, weeks 10–13), appending to the same `calls.jsonl` and
   enforcing the budgets the scenarios declare — and applying the Level-8 `tool_failure`
   directive the harness hands it in memory.
3. The Weinrich R3/R4 ports as the *fitted* models, which is what makes the Level-6 rows
   scoreable; `fitted_extensions` is computed and written to truth but nothing consumes it
   yet.

**Resource cost**

| Item | Wall-clock | Notes |
|---|---|---|
| Run harness, provenance, run view | ≈ 70 min | |
| 18 scenario YAMLs | ≈ 40 min | |
| Full matrix generation | 13 min | 114 cells, 44 integrations, 40 MB |
| Diagnosing the Plant B souring | ≈ 35 min | seed sweeps, cause isolation |
| Anchor comparison, report, tests | ≈ 60 min | |
| Docs | ≈ 30 min | |
| Test suite | ≈ 8 min per full run | 4 full runs |

### Session 2026-09-03 (eighth session, continued) — the lead's three rulings on G1

The lead read the G1 status and ruled: **G1 not passed — the infrastructure criterion is
met, the plant criterion is not.** Three rulings, all implemented on the same branch. The
five interpretations of the first pass were approved.

**Ruling 1 — Plant B's blend tank.** Added to the *plant contract* as a declared, well-mixed
buffer (`configs/plants/plant_B.yaml`, `sim/plants/equalisation.py`): 123.02 m³, holding the
trucked high-strength waste, about 4–5 d of hold-up. The influent generator is untouched, as
ruled. Mass closes to machine precision and at zero volume it is a pass-through exactly.

**Ruling 3 — feed alkalinity calibrated.** The Muscatine feeds' strong cations calibrated to
the anchor's own digester alkalinity: 2.78 → **5.12** kg CaCO₃ m⁻³ against the plant's 5.04,
with pH landing at **7.29** against 7.27 at the same time. Inert-N untouched; no kinetic
parameter touched.

**The acceptance condition is met, and either change alone would have met it.** Measured on
the twelve-seed panel with the other held back — original cations/no tank 7/12 sound (min pH
4.50), tank alone 12/12 (6.53), calibration alone 12/12 (7.06), both 12/12 (7.13). On the
twenty-four-seed panel with both: **24 of 24 sound**, and **all 114 matrix cells sound**.

**Ruling 2 — Plant A.** The 200-d burn-in workaround and its guard test are gone; the burn-in
is 400 d and converges on all three plants. `PlantConfig` gains a declared `adaptation` block
and Plant A declares `K_I_nh3 = 0.02` kmol N/m³ (the **bottom** of the ruled 0.02–0.05: the
frozen ×0.1 fault magnitude reaches below the pathway-exchange threshold from 0.02 and not
from the midpoint). S5-01 and S7-02 are redesigned as loss-of-adaptation transitions and
both now produce strong, correctly-signed signals through the full harness.

**Two things ruling 2 asked for could not be delivered, and both are measured, not asserted.**
Coexistence of acetoclasts and SAO is impossible at *any* adapted K_I — they compete for one
substrate, so one always excludes the other, and the exchange point is at K_I ≈ 0.003, an
order of magnitude below the ruled range; the stochastic feed does not change it. The
ruling's fallback, reducing `k_m_sao` towards 3.0, has the **wrong sign**: it weakens SAO and
moves the exchange point down. `k_m_sao` was therefore not changed.

**One change beyond the rulings, flagged.** A trace of syntrophic oxidisers in the feed
(`influent_extension_states: {X_sao: 1e-4}`). ADM1 has no immigration, so a population at
zero can never return: without it a loss of adaptation produces no pathway shift at all and
the Level-6/7 rows stay inert. It is not a kinetic change, it is physically standard, and
it is flagged in the config, the decisions log and the PR.

**Open, needing the lead**

1. **S6-01 is inert.** The pure structural omission has no transition by construction, so at
   Plant A's adapted acetoclastic baseline the truth's SAO carries no flux and omitting it
   produces no residual. Three ways out are written into the scenario file; this session
   recommends setting Plant A's adapted K_I to the ~0.003 exchange point, or rescoring the
   row as an abstention row, and changed nothing.
2. **The VFA gap.** 0.067 against 1.178 kg m⁻³, so FOS/TAC 0.013 against 0.232 — the
   alkalinity half is closed, the VFA half is the coordinator's list. The overload flag now
   fires on no day at all in most sound runs, so S4-02 is close to a duplicate of Level 1.
3. **Plant A's baseline TAN is 3.1–3.7 kg N/m³**, above the 2.3–2.8 the ruling named and
   inside Tisocco et al. 2024's published 2.3–4.3. Nothing was adjusted to move it.

**CI.** The G1 panel is behind a `g1` marker, deselected by default, run nightly and on any
PR touching `sim/`, `configs/`, `scenarios/` or the comparison module.

**Next session should start on** the two open items above, then the tool registry (§6.2).

---

### Session 2026-09-04 (ninth session) — the G1 remediation: five rulings and four defects

Continues PR #15 on `claude/g1-scenario-generation`. An independent review of the gate-G1
work found nine defects; the lead ruled on five and left four as pure test/correctness work.
This session applied all nine and referred three design questions back. **No plant ruling was
redone** — the blend tank, the adapted `K_I_nh3` and the alkalinity calibration are as the
previous session left them, and no generated number moved.

**Done**

- **H1 — hidden truth is structurally unreachable.** The review broke `state/run_view.py`
  twice on a real run without writing the string `truth`, so the AST checker saw neither:
  `view.root` was a public field, and `view.path(".")` resolved to the observations
  directory whose `.parent` is the run root. Truth now lives in a **separate top-level
  tree**, `truth_store/<id>/`, with the complete manifest and the run index; `runs/<id>/`
  holds the observations, the **redacted** manifest (written redacted, not redacted on the
  way out) and `calls.jsonl`. Defence in depth on top: private root, contents-not-paths,
  `""`/`"."`/traversal/symlinks rejected. An adversarial bypass suite drives every route
  including the attribute one, **with a negative control**.
- **H3 — per-sensor RNG streams.** `observe()` consumed one serial stream over
  `sorted(tier.sensors)`, so a shared instrument's realisation changed with the tier and
  §6.4's tier comparison was confounded. Each sensor's stream is now derived from
  `(observation_seed, sensor_name)`. The new test generates the tiers **separately** and
  carries a different-seed control; the old one compared a shared object with itself.
- **H2 — the blend tank's guard.** `sum(a) - sum(b) == sum(a - b)` is an identity of
  addition and was true for any `load_out`. Replaced by a per-component comparison against
  the closed-form solution of `dV/dt = q - V/tau`. The implementation is correct (Radau
  cross-check, 1.2e-13); mutation confirms `load_out[t] = load_in[t]` now fails four tests
  and failed none before.
- **M1 — the alkalinity row is a calibration, not a match.** Labelled *calibrated to
  anchor*, excluded from the anchor-match count (now stated in the report: 20 of 22
  independent rows), rationale corrected, and the pH-corroboration claim withdrawn. Recorded
  as a finding: the high-strength waste supplies **91 % of the `S_cat` increment the
  calibration added** — the basis the lead ruled this is reported on (2026-09-09), stated
  wherever the number appears. The other two bases (78 % of absolute cation charge, 86 % of
  the alkalinity produced) stay in the report as the measurement record.
- **M7 — the gap list is merged**, which also brings the branch up to `main` (PR #13's
  offline SCADA anchor and PR #14's historian dropout).
- **M5** golden pins on the seed derivation and the run ids; **M6** two determinism
  regressions, one in-process and one across two `PYTHONHASHSEED` values in a subprocess;
  **L7** `write_index_entry` no longer duplicates a regenerated cell's line; **L2** stale
  numbers corrected in the report and here, with the correction marked in place.
- Three existing observation tests asserted a realisation rather than a property and are
  **re-expressed, not relaxed** — the drift reset, the flatline hold and the
  conditional-missingness rate. Each is now measured over seeds or against an expectation
  derived from the config.
- Tests 305 → **339** (327 in the default suite, 12 in the `g1` panel, 2 skipped without the
  git-ignored SCADA parent).
- **The matrix regenerates end to end into the new layout: 114 of 114 cells, 114 of 114
  sound**, 44 truth integrations, ~10 min wall-clock, 25 MB under `runs/` and 17 MB under
  `truth_store/`. Verified on the generated store rather than asserted: every `runs/<id>/`
  contains exactly `observations/`, `manifest.json` and `calls.jsonl`; no visible manifest
  carries a redacted field; no truth directory lacks its complete manifest; `index.jsonl` is
  in the truth store with 114 unique lines and no duplicates.
- **Regenerated a second time from a clean tree**, because the first pass was not one: its
  114 manifests carried **five different `git_sha` values, three of them `-dirty`**, having
  been generated across three commits while docstrings were still being edited. Proposal §13
  wants final runs from a clean tree and the manifest marks `-dirty` exactly so that is
  visible; all 114 now carry the single clean `d57546c`. Checking one's own provenance record
  is cheap and this is what it is for.
- **CI: the paths filter needed `pull-requests: read`.** `does this change touch sim/?`
  failed on every pull_request event while passing on push for the same commit —
  `dorny/paths-filter` asks the pull-request Files API, and declaring a `permissions:` block
  sets every unlisted scope to none. The consequence was worse than a red check: the G1 panel
  is gated on that job's output, so it was silently **skipped** on every PR run. Fixed; both
  event types now run the panel and all ten checks are green.
- **The G1 report's generated block is byte-identical apart from the M1 relabelling and the
  new match-count line.** The remediation changed where truth is written and how a sensor is
  realised, not what the digester does.

**Referred to the lead, unchanged — all three independently re-measured and confirmed**

1. **M2.** The HSW's visible alkalinity assay is 0.0214 kg CaCO₃ m⁻³ while the strong-cation
   charge the simulator feeds is 10.26 — a factor of **480**. The other streams agree to
   within 2.4×. It is specifically the stream ruling 3 calibrated.
2. **M3.** `observations/sensors.json` flags the methane analyser `flatlined` on exactly the
   samples the Level-2 fault injected, so the visible record labels that row.
3. **M4.** The adversarial note is the only entry authored by a `process_engineer`; every
   benign note is an `operator`'s, so the field alone identifies it without reading it.

**Still open from the previous session:** S6-01 is inert; the VFA gap (`docs/vfa_gap.md`);
Plant A's baseline TAN sits above the range the ruling named.

**Next session should start on** the lead's answers to M2/M3/M4 and to S6-01, then the tool
registry (§6.2).

---

### Session 2026-09-09 (continued) — the lead's four rulings on S6-01, TAN, the titrimetric convention and the gap

**Done**

- **Ruling 1 — Plant A declares two baselines, and S6-01 bites.** The row was inert:
  acetoclasts and syntrophic oxidisers compete for one substrate, so Plant A is one or the
  other, and at its adapted constant it was acetoclastic with the omitted pathway carrying
  no flux. The contract now declares `adapted` (K_I 0.02, X_ac 1.129, acetate 0.038) and
  `unadapted` (ADM1 default, X_sao 0.910, acetate 0.240) — both sound digesters, measured —
  and each scenario names the one its answer key assumes. **S6-04** is new: the same
  omission on the adapted baseline, scored on **abstention**, so the pair distinguishes a
  diagnosis from a workflow that always answers "structural". Matrix 114 → **117 cells**.
  The X_sao feed trace is recorded as **approved**, not flagged.
- **Ruling 2 — baseline TAN 3.1–3.7 accepted**, the earlier 2.3–2.8 recorded as withdrawn.
- **Ruling 3 — the titrimetric transfer function is approved in principle and NOT built.**
  `sim/observation/channels.py` is untouched pending its form and band. What is in force
  meanwhile is stated in three places rather than left implicit.
- **Ruling 4 — the gap is a finding, the threshold is percentile-matched.** No kinetic
  parameter moved. The bistability stays in `docs/vfa_gap.md` and is referenced as a
  property of the model. The 0.40 threshold is now pinned to the anchor's own 92nd
  percentile (0.402 / 0.408, n = 861 each), and the 92nd is the *closest* percentile to
  0.40 of any between the 50th and the 99th — the old guard only required 5–15 % of days
  above it and would have accepted 0.35 or 0.45 equally.
- **The overload firing rate is in the generated block**, per-run and pooled as ruling 4
  requires: **0.14 % of days pooled, no day at all in 23 of 24 sound runs**, 3.31 % in the
  one that fires, against the plant's 8.25 % and 9.18 %.
- Benchmark card gains **§5.3, "Two FOS/TAC conventions, and which one each number is in"**.
- Tests 339 → **342** (330 default + 12 in the `g1` panel, 2 skipped without the SCADA
  parent). Matrix regenerated from a clean tree: **117 of 117 cells, 117 of 117 sound**,
  9 min 43 s, every manifest on one clean SHA, 0 visible manifests carrying a redacted
  field, index 117 lines / 117 unique.

**Flagged to the coordinator, not decided here**

1. The new row is filed as **`S6-04`, not `S6-01b`**: the frozen id pattern `^S\d+-\d{2}$`
   admits no letter suffix and the id feeds the opaque run-id hash. A one-line schema
   change plus a rename if the lead wants the literal id.
2. The unadapted baseline's digestate TAN is **3.5–3.7, not the ruled 3.7–4.3**. The
   unadapted constant does not raise TAN — it is slightly *lower* than the adapted
   baseline's — and reaching that band would move Plant A's frozen feed nitrogen. The
   mechanism the ruling needs is delivered in full by the constant alone.
3. Two relayed anchor numbers did not reproduce: Dig2 max 0.80 (measured 0.636) and the
   exceedance fractions 7.78 / 8.59 % (measured 8.25 / 9.18 %), on the same n = 861. The
   percentiles the ruling turns on agree to the third decimal, so the ruling is unaffected.

**Next session should start on** the titrimetric transfer function once the coordinator
brings its form and band, the still-open M2/M3/M4 findings, and then the tool registry
(§6.2).

---

### Session 2026-09-09 (continued) — rulings A–E: the titrimetric convention and the hidden-state trigger

**Done**

- **Ruling A — the titrimetric FOS transfer function, κ frozen at 1.0.** The `vfa_total`
  *sensor* reports what a two-point Nordmann/Kapp titration would report; `fos_tac` is
  computed from that reading; **true VFA stays the hidden channel and no sensor sees it**.
  No fitted parameter: every equilibrium constant is the truth model's own. Re-derived
  independently and matching the relay exactly — pK_a(ac) 4.760, pK_a(CO₂) 6.305, carry-over
  0.0349 of S_IC, f_ac 0.3309, scale-up ×3.022. Measured FOS 0.775 against the anchor's
  1.178, FOS/TAC 0.150 against 0.233, **90 % of the reading bicarbonate carry-over**; the gap
  falls **17.5× → 1.52×** with nothing fitted.
- **The consequence is that `vfa_median` and `fos_tac_median` now PASS — 20 of 22 independent
  rows became 22 of 22.** No bound was moved and the model did not change; the row now
  compares like with like. The test that pinned those rows as *failing* in both directions
  did exactly what it was written to do: it failed, and now pins the **residual 1.52× gap**
  just as hard.
- **Ruling B — conditional missingness triggers on the hidden state**: true VFA > 2.00× its
  30-day trailing median, the window excluding the current day. Measured **7.92 %** of days
  on 24 sound Plant B runs against the anchor's 7.78 %, nothing tuned. Cross-plant on
  24 seeds per row, same cut-off, **four rows because Plant A is two digesters**: **B 7.92 %,
  C 9.96 %, A-`unadapted` 2.54 %, A-`adapted` 0.52 %** — the last reproducing the
  coordinator's independent figure exactly. Recorded, not tuned away, and accepted by the
  lead as the physical answer.
- **The four-row table separates two effects.** The feed pattern is the larger — B and C take
  trucked batches, Plant A is fed steadily — but **within Plant A, on the same feed, the
  SAO-dominated baseline fires nearly five times as often** (2.54 % in 24/24 runs against
  0.52 % in 11/24). The pathway matters, not only the feed.
- **S4-02 is given back** on B and C: the flag now fires in every sound run, where before it
  fired on no day at all in 23 of 24.
- **Ruling C** — FOS/TAC > 0.40 stays operator-facing only; both rates are reported in one
  table so they cannot be confused.
- **Ruling D** — the "variance deficit" diagnosis is **withdrawn**. True VFA is *more*
  variable than the anchor's FOS/TAC (2.06 against 1.74); what is flat is the titrimetric
  reading, because most of it is carry-over. The paper's finding is that **the titrimetric
  convention masks the VFA dynamics it is meant to report**.
- **Ruling E** — the run root moves into closures; `RunView` holds no instance attribute at
  all, and `view.files` now filters through the resolver so the listing cannot advertise what
  a read would refuse.
- Tests 342 → **349** (336 default + 13 in the `g1` panel, 2 skipped).

**Settled since**

- **`S6-04` keeps its name and the id pattern stays frozen** (the lead, 2026-09-09). The flag
  was the right call; the question is closed in the scenario header, `scenarios/README.md`
  and the decisions log.
- **Plant A's low trigger rate is accepted as the physical answer.** Its exposure is smaller
  than an earlier draft of this entry implied: the §7 factorial is B and C only, so `S4-02`'s
  six factorial cells all sit where the trigger fires in every run. Plant A runs S4-02 as one
  Tier-A cell in its separately-reported subset, and that cell is thin.
- **`docs/g1_anchor_report.md` §6.1 now says what closing the remaining 1.52× would take** —
  non-VFA titratable species ADM1 does not carry; a fitted κ (rejected: ruling M1 would then
  exclude the row from the match count) or a new extension (Phase 2). The g1 guard caught
  that this was missing after the rewrite; **the report was fixed, not the test**.

**Still open**

- The unadapted baseline's TAN band (3.5–3.7 measured against the ruling's 3.7–4.3), the two
  relayed anchor numbers that did not reproduce, and M2/M3/M4.

**Recorded as a follow-up for the next session that touches the plant configs**: Plants B and
C need a **declared design organic loading rate** from Muscatine's design or permit figures.
Nothing depends on it today — the trigger uses the VFA signal alone — and no design OLR is to
be invented in the meantime.

**Next session should start on** the lead's answers to the flagged items, then the tool
registry (§6.2).

---

### Session 2026-09-09 (close-out) — the lead's remaining rulings; G1 PASSES CONDITIONALLY

**Status: G1 passes conditionally.** The lead's close-out is under way; the merge waits on an
independent fresh-context engineering review of the branch, which was still running when this
entry was written. Not merged, not tagged, no session spawned.

**Done**

- **The unadapted baseline's TAN is settled.** 3.5–3.7 kg N/m³ **accepted as measured**; the
  earlier 3.7–4.3 **withdrawn**. `configs/plants/plant_A.yaml`'s `source:` note no longer
  reads `FLAGGED ... with the coordinator` — it records the ruling, so the log and the plant
  contract stop disagreeing. Same disposition, and same reason, as the adapted baseline's
  3.1–3.7 earlier the same day. No code change.
- **The HSW buffering share is reported on one declared basis: 91 % of the `S_cat` increment
  the calibration added**, with the basis stated in the sentence carrying the number, in the
  report, this file and the decisions log. Not the absolute-charge 78 %, and never a bare
  percentage — the three bases genuinely disagree and a percentage without its basis cannot
  be checked. The three-basis table stays as the measurement record.
- **The pathway effect is written up as a finding**, not a table row: `docs/g1_anchor_report.md`
  §5.4 now carries a controlled within-plant comparison. Same geometry, feed, schedule, seeds
  and 2.00× cut-off; one declared difference (`K_I_nh3`, and so which community carries the
  acetate flux). **2.54 % of days in 24/24 runs against 0.52 % in 11/24 — 4.9×.** Because the
  trigger measures a *relative* excursion, this is not the SAO baseline sitting at a higher
  VFA level: the same load fluctuations move the residual acetate pool further relative to
  where it has been when it drains through the slower syntrophic route. It also means the
  S6-01 / S6-04 pair differs in the observable record and not only in the answer key.
- **§7 of the report states which commit the shipped manifests carry**: the final
  **branch-head** SHA, not the merge commit, with the reason (the merge commit does not exist
  until after the merge, and regenerating afterwards means regenerating on `main`) and the one
  condition under which the record goes stale.
- **The matrix is regenerated at the final head as the last action before the merge**, so
  every manifest's `git_sha` is the code that produced it.
- **M2, M3 and M4 stay referred and unchanged**, recorded as a decision so a later session
  does not fix them on sight: M3 in particular is a design question (whether a Level-2 row is
  labelled in its own metadata), not a tidy-up.
- **Nothing further on H1**: the closure residual is accepted as stated.

**Still open**

- **M2** (the 480× between the HSW's visible alkalinity assay and its fed cation charge) — the
  decisions entry is with the lead verbatim; they rule after reading it. **M3** and **M4**
  likewise. Change nothing.
- The two relayed anchor numbers that did not reproduce (Dig2 max 0.636 not 0.80; exceedance
  8.25 / 9.18 % not 7.78 / 8.59 %). Every percentile the rulings turn on agrees to the third
  decimal, so no ruling is affected.
- **Plants B and C still need a declared design organic loading rate**, for the next session
  that touches the plant configs. Nothing depends on it and none is to be invented.

**Next session should start on** the tool registry (§6.2), once the review comes back and the
merge lands.

---

### Session 2026-09-09 (M2) — the assay and the fed charge now describe the same stream

**The lead ruled on M2** as an amendment to ruling 3 of 2026-09-03, and as an approved change
to a frozen config. Sequence set by the lead: the coordinator's fresh-context review verdict,
then this fix, then the matrix regeneration at the final head, then the merge and the tag.
The merge and the tag are the coordinator's; this session does neither.

**Done**

- **Part 1 — the feed alkalinity assay is computed from the full charge balance**, on every
  catalogue stream. `total_alkalinity` reports what a titration to the CO₂ end point measures
  at the stream's own pH — bicarbonate, free acetate, water — in the **same convention as the
  effluent channel** `alkalinity_total`. Its pair `feed_cation_charge` is what ADM1's charge
  balance must balance, `S_cat − S_an + [NH₄⁺]`. Electroneutrality makes the two equal exactly
  when a stream's declared pH is consistent with its composition.
- **The guard covers every stream**, names the stream and both numbers on failure, and was
  **checked against the pre-fix catalogue first**: it fails there on `high_strength_waste`
  (4.00×, and 503× against the pre-ruling assay) and on `food_waste` (0.33×, the same defect
  with the sign reversed). Mutation-measured: of the 12 ±50 % `s_cat` perturbations on the
  **six** fed streams, **10 fail, 1 is skipped by the floor and 1 survives** (cattle slurry
  at half its cations moves towards the centre of the band); `s_ic` and pH perturbations are
  caught only near the band edge. **This entry first claimed "10 of 10 on five streams" and
  the review of 2026-09-09 corrected it** — it was 9 of 10 on five, and there are six.
- **Part 2 — the HSW's implied pH was 13.04**, so the ruling's condition was met and the
  redistribution was made: `S_IC` 0.01 → **0.1607** kmol C m⁻³, declared pH 5.0 → **7.0**,
  **`S_cat` unchanged at 0.225**. `S_IC` is not fitted — it is the carbon that closes the
  charge balance at the declared pH. The visible assay goes 0.0214 → **10.75**, meeting the
  fed charge of 10.75 exactly.
- **Reconfirmed where ruling 3 put the digester**: alkalinity **5.125** (target ~5.0), median
  pH **7.262** (target ~7.3), **24 of 24 sound**. Alkalinity barely moves because the
  strong-ion difference sets it and that was held fixed.
- **`food_waste` fixed too** (`s_cat` 0.05 → 0.152, the assumed field; the cited pH kept). No
  plant feeds it, so nothing generated moves.
- **What moved, measured, nothing tuned to compensate** — Plant B only: biogas ratio
  1.41 → **1.45**, CH₄ fraction 0.722 → **0.700**, pH 7.293 → **7.262**, alkalinity
  5.12 → **5.125**, `vfa_median` 0.7753 → **0.7778**, `fos_tac_median` 0.1495 → **0.1501**,
  residual gap 1.52× → **1.51×**, trigger 7.92 % → **7.70 %**, operator overload
  0.17 % → **0.19 %**. **All 23 rows stayed inside their declared bounds and no tolerance was
  touched.** The report, the benchmark card, the sensor config and the channel docstring were
  updated to the new numbers rather than left stale.

**Flagged to the lead**

- **`biogas_mean` is now 1.45 against an upper bound of 1.5** — inside, but the least margin
  anywhere in the report, and the next thing that raises gas will breach it. The extra gas is
  CO₂, not methane, which is the expected consequence of putting the missing inorganic carbon
  in.
- Three catalogue streams sit at 1.35–1.47× inside the 1.5× band (`thickened_was`,
  `cattle_slurry`, `primary_sludge`). They pass as they stand and were **not** touched: their
  pH values carry sources, and moving a frozen config value that passes is the lead's call,
  not this session's.

**Still open**: M3 and M4, unchanged and with the lead. The two relayed anchor numbers that
did not reproduce. Plants B and C still need a declared design organic loading rate.

**Next**: the matrix regeneration at the final head once the review clears, then the tool
registry (§6.2) in a later session.

---

### Session 2026-09-09 (M2 review) — M2 is NOT closed; B3 fixed, B1 and B2 with the lead

An independent fresh-context review of the M2 fix (`d5fe13c`) found **three blockers**. The
coordinator confirmed every other number in that commit by independent recomputation. The
matrix regeneration and the merge are **held**.

**Fixed here: B3 — the M2 ratio guard was vacuous.** Two mutants were built and run, not
reasoned about, and both passed the whole 337-test suite: both functions returning `0.0`
(every stream falls under the guard's floor and is skipped), and `total_alkalinity`
returning `feed_cation_charge(...)` — which is exactly the strong-ion-difference definition
the decisions entry claims to reject because a test of it "could not fail". Nothing pinned
the absolute value of the feed alkalinity assay. The new guard pins both quantities on every
stream to the numbers the report quotes, asserts that `s_ic` moves one and `s_cat` the
other, and reproduces one stream from the ADM1 constants without calling the implementation.
**Both mutants were rebuilt and both now fail.**

**Open, with the lead, nothing changed:**

1. **B1 — `feed_cation_charge` omits the fed calcium.** The truth model's balance carries
   `+ 2 × S_ca`, the extension declares it with charge 2, all three plants enable it and the
   harness feeds it. Counted properly, **four of seven streams breach 1.5×** (primary sludge
   2.94, thickened WAS 2.71, cattle slurry 1.83, grass silage 1.69). **M2 is reduced from
   503× to about 2.9×, not closed.** The honest fix may mean redistributing the sludge
   streams — a further change to a frozen config.
2. **B2 — the invariant holds at catalogue TS, not for the assay a workflow reads.** The
   acetate term scales with a delivery's solids and the charge side does not scale at all.
   On real assay records the HSW's reported alkalinity ranges 6.1–38.0 against a fed charge
   of 10.75; primary sludge is outside 1.5× on 45 % of records, cattle slurry on 27 %.

**Also corrected, and it was this session's error:** the mutation claim "10 of 10 on five
fed streams" is **10 of 12 on six** — FOG is a Plant B feed, and cattle slurry at half its
cations survives by moving towards the centre of the band. Fixed in the test, the decisions
log, this file and the report. A claim stated as a measurement has to be reproducible.

`primary_sludge` at 1.470 against the 1.5 limit is now named in the report as a row to
watch, beside `biogas_mean` at 1.45.

**Next**: the lead's ruling on B1 and B2. Nothing is regenerated, merged or tagged until
then.

---

### Session 2026-09-10 — the calcium ruling; B1 closed against derived calcium; M2 closed

**The lead's three rulings of 2026-09-10 are done**, on `claude/g1-b1-redistribution`; PR #15's
head is unchanged until the coordinator confirms the pre-regeneration report. Nothing merged,
tagged or regenerated.

**Done**

- **`s_ca` is dissolved calcium and is DERIVED.** Unit check first: 0.05–0.15 g Ca/L is
  0.00125–0.00374 kmol/m³; the catalogue carried 0.4–1.6 g/L, i.e. total-calcium numbers
  in a dissolved-calcium field — a reduction of 10–30×, confirmed against the coordinator's
  conversion before editing. For the three calcite-buffered streams `s_ca` is the
  calcite-saturated value at the declared pH (truth model's `pK_sp_calcite`, `pK_a2` 10.33,
  γ = 1 ASSUMED, supersaturation 2.5× ASSUMED in the ruled 2–3×), solved jointly with the
  `s_ic` that closes the stream's own charge balance; mechanism Hjorth et al. 2010. Silage,
  HSW, FOG (and `food_waste`) are declared assumptions, flagged. Plausibility: Plant B 0.083
  and Plant C 0.138 g/L inside the sewage-liquor range; Plant A 0.026, below it, as calcite
  control at pH 7.5 predicts.
- **B1 redone against the corrected calcium, and both of the lead's tests passed with
  nothing tuned towards them**: `biogas_mean` **1.489** against 0.6–1.5 (was 1.532 in the
  first attempt), and the B/C control pair **restored** (C 7.252 > B 7.238; was inverted).
  All 23 anchored rows inside their declared bounds; Plant B 24/24 sound; alkalinity 5.116
  and pH 7.232 where ruling 3 put them.
- **Ruling 2 (liquor scaling) and the invariance-plus-physics guard approved as landed.** B2
  on real assay records is now 0.00 / 0.31 / 0.00 / 0.88 % outside 1.5× (slurry, primary
  sludge, WAS, HSW); the HSW remainder is the true-fractionation draw, a finding.
- **Ruling 3 (silage at 4.28) recorded as accepted**; with its assumed calcium the balance
  would close at 4.20 and at 4.28 the ratio is 0.771×, inside the band — reported, not moved.
- **Four trigger rows re-measured**: B 7.67 %, C 9.22 %, A-unadapted 1.49 %, A-adapted
  0.28 %. Both Plant A rows fell with the deeper slurry buffer and the pathway ratio widened
  4.9× → 5.3×; the finding survived a feed change that moved both its numbers.
- **M2 is closed**, and the report, the decisions log, the benchmark card, the sensor config
  and the channel docstring say so with the numbers of this round.

**Flagged, not decided here**

- `biogas_mean` at **1.489** against 1.5 — 0.7 % of margin, the row to watch.
- Primary sludge's derived calcium (0.20 g/L) sits just above the plausibility range; at
  pH 6.0 carbonate is scarce. Reported as-is.
- Plant A's baseline tables in `plant_A.yaml` were measured on the old slurry feed and not
  re-measured; both baselines ran 24/24 sound with pH 7.62–7.76.
- `S_I` still scales with the COD, not the liquor (previous entry).

**Next**: the coordinator confirms the pre-regeneration report → matrix regeneration at the
final head as the last action → the coordinator's review verdict → merge and tag by the
coordinator. Then the tool registry (§6.2).

---

### Session 2026-09-10 (final close-out) — M2 accepted closed; Plant A re-measured; rows to watch; regeneration next

**The lead accepted the pre-regeneration report and closed M2 at `c8c048f`.** The side branch
was a clean fast-forward onto PR #15's branch (merge-base `fd76983`, checked), so the PR now
carries every ruling. Final steps in the lead's order.

**Done**

- **Plant A's two baseline tables re-measured on the current feed** (full harness, 400-d
  burn-in, 180 d, seed 1000): adapted X_ac 1.129 → 1.065, X_sao unchanged, TAN 3.695 → 3.703;
  unadapted X_sao 0.910 → 0.853, X_ac 9.9e-05 → 0.0019, TAN 3.605 → 3.614; pH down 0.07 and
  CH₄ down 6 points on both, the slurry's newly present inorganic carbon leaving as CO₂. SAO
  shares 0.000 and 0.998 — **both baselines are still the communities they declare**, so the
  lead's stop condition was not met and `K_I_nh3` was not touched. `plant_A.yaml` updated
  with the old numbers beside the new; recorded in the decisions log.
- **The rows to watch, as ruled**: anchor side **`biogas_mean` 1.489** against its unchanged
  0.6–1.5 band; catalogue side re-checked — **`grass_silage` at 0.771×** is now the nearest a
  band edge (its accepted pH 4.28 kept while its assumed calcium fell); `primary_sludge` is
  exactly on the balance. Named in the report and the log.

**Next, in order**: commit and push; CI green; **regenerate the matrix at that head as the
last action** and report the SHA, cell count, wall-clock, index line count, the four trigger
rows and the operator-visible rate on the regenerated matrix; then **stop** — nothing pushed
after the regeneration, so every manifest's `git_sha` matches the merged head. The
coordinator reruns the independent whole-branch review at that head (the earlier one covered
`f8b27c4`), the verdict goes to the lead, and the coordinator merges and tags `g1-frozen`.
Then the tool registry (§6.2).

---

### Session 2026-09-10 (second review) — regeneration HELD; five blockers verified, two fixed, three with the lead

The independent whole-branch review at `f8b27c4` found **five blockers** in code no later
commit touched, two of which change what a regeneration writes. **The matrix was not
regenerated**; the wait armed for it was killed. Steps 1–3 of the close-out stand at `0cf564a`.
Everything below is on `claude/g1-review-blockers` (branched at `0cf564a`), not pushed to PR #15.

**Verified at the source, awaiting the lead's ruling, untouched**

- **B1** — the run id is the SHA-256 of a repo-literal salt and a fully public tuple; the
  review brute-forced two ids back to their scenarios. Needs a ruling on the id scheme; it
  changes every run id, so it must land before regeneration.
- **B3** — the foaming flag compares the titrimetric FOS/TAC (0.14–0.18 on every sound run)
  with 0.30, so it never fires and the foaming stress is dead in every cell. Needs a ruling on
  the trigger; the obvious shape is the hidden-state one the lead chose for overload.
- **B5** — redacting `baseline` does not hide it: the plant contract publishes per-baseline
  tables, the scenarios publish baseline → answer, and the Tier-C `vfa_ac` sensor reads true
  acetate (5.3× between S6-01 and S6-04 through `open_run`). Needs a ruling on the
  visible-information contract.

**Fixed, no ruling needed, mutation-checked**

- **B2** — the visible `calls.jsonl` hashed the scenario id, and *every* other harness call's
  real arguments too (derived seeds, fault plans, mixing structure, segment spans). The
  record is now kept twice: the full log truth-side, and a visible projection hashed over
  nothing the redacted manifest does not state, with the segments collapsed to one record;
  both logs start fresh on each generation (which also ends the append-on-regeneration).
  Tests reproduce every visible hash from public facts alone, with the truth-side log as
  the negative control.
- **B4** — the static checker now flags any import from `sim.run.layout`, the
  truth-reaching names, and any `truth…` attribute; the review's three-line bypass is
  planted and caught, seven routes one per line (the first draft missed
  `from sim.run import layout` — the test caught it), and the loader-only module stays clean.
- Four mutants built and run, all four fail their test.

**Non-blocking, done**: seeded shuffle of the matrix execution order (results still in cell
order); atomic `write_index_entry`; two stale notes corrected; the equalisation tank's
whole-horizon-mean initialisation recorded in code and the log as dormant-but-fault-sensitive,
behaviour unchanged.

`pytest -q` 345 passed, 2 skipped; `-m g1` 13 passed; ruff clean.

**Next**: the lead's rulings on B1, B3 and B5 → apply them (B1 and B3 both change what a
regeneration writes) → merge the side branch into PR #15's branch → CI green → regenerate at
that head as the last action → the review is rerun at that head → merge and tag by the
coordinator.

---

### Session 2026-09-10 (rulings applied) — B1, B3, B5 landed; four rows measured; regeneration pending CI

The lead's rulings on all five review blockers arrived at 03:32 UTC and are applied on
`claude/g1-review-blockers`, mutation-checked, documented in `docs/decisions.md` ("The lead's
rulings on the five review blockers, applied").

- **B1** — run ids are HMAC-SHA256 over the public cell keyed with a per-store secret salt
  (`truth_store/salt`, gitignored). Three required tests: two salts → different ids for every
  cell; no visible file carries salt, scenario or seed in any form; the brute-force inversion
  recovers nothing without the salt and finds the cell exactly once with it. Plus the lead's
  B2 addition: S0-01 and S5-01 visible logs are indistinguishable in structure.
- **B3** — foaming is a hidden-state trigger (gas > 1.80× its 30-d trailing median AND true
  VFA > its 30-d trailing median, current sample excluded from both); FOS/TAC > 0.30 stays
  visible, unwired, and its structural deadness is written up as a measurement-model finding
  in the report (§5.4) and the card (§5.4). Six mutants killed.
- **B5 option two** — Plant A's baseline tables and `K_I_nh3` moved to the truth-side record
  `sim/plants/truth/plant_A.yaml`; the visible contract is qualitative (no truth-side name,
  no digit in a baseline's prose; tested); `scenarios/` is barred by the AST checker and the
  loader; the card's §4.1 states what a workflow may and may not see. Five mutants killed.
- **Measured, recorded, not tuned** (24 seeds × B, C, A-adapted, A-unadapted): overload
  7.67 % / 9.22 % / 0.28 % / 1.49 %; foaming 7.20 % / 7.67 % /
  0.25 % / 0.14 %; operator FOS/TAC > 0.40 on Plant B 0.17 %.

**Next, in order**: merge the side branch into `claude/g1-scenario-generation`; push; CI green;
**regenerate the matrix at that head as the last action** and report the SHA, cell count,
wall-clock, index line count, the four-row overload table, the four-row foaming table and the
operator-visible rate; then **stop pushing**. The coordinator reruns the whole-branch review
at that head, then merges and tags.

---

### Session 2026-09-10 (final review) — F1/F3/F4/F5/F6 fixed; regeneration stopped and HELD for F2

The coordinator's final whole-branch review at `99a8947` found a leak that changes what a
regeneration writes; the regeneration was stopped a few cells in and its output discarded.

- **F1** — the seeded generation-order shuffle was a public permutation, so the visible
  timestamps mapped position to cell. Fixed both ways: the order is keyed with the store's
  secret salt, and `created_utc`, `t_utc`, `runtime_s` and real mtimes are gone from
  everything under `runs/<id>/`. Tests on the order (unit and end-to-end, salt-predicted)
  and on the absence of any visible timestamp; the decisions entry that claimed the leak
  closed is corrected.
- **F3** — no runtime in the visible projection (the burn-in's wall-clock marked S6-03).
- **F4** — the shared integration's calls are copied into every tier's logs; tested on all
  three tiers.
- **F5** — a no-write generation creates nothing, not even the salt; the salt is 0600.
- **F6** — `scenarios/README.md` known gaps and baseline table settled; report §5.4 numbers
  current and its stray row back in the table; the superseded table in the decisions log
  annotated.
- Nine mutants built, nine killed (one no-op survivor explained in the decisions log).

**F2 is with the lead** (the public horizon partitions the ladder; durations cannot change
after the tag). No `duration_days` was touched. **Do not regenerate until the coordinator
says so.** Next: push, CI green, report to the coordinator; then regenerate on instruction,
as the last action.


---

### Session 2026-09-11 (G1 remediation, the lead's §15 rulings) — C0–C4 on `claude/g1-review-blockers`

Four rulings, one commit each, on top of the F2 investigation (§1–§16 of
`docs/f2_horizon_report.md`; attribution corrected at `e688535`: the common-horizon
question is review finding F2, not the lead's):

- **Ruling 1 (`1353341`)** — the influent generator is prefix-stable in the horizon (child
  streams per (seed, feed, block) and per (seed, feed, assay)), so a longer run is the same
  realisation extended; the blend tank's hold-up and day-0 state come from the first 30
  days of arrivals. Prefix-stability test with a negative control; tank-window test; the
  fourteen equalisation tests unchanged. **One test left red at the band edge**:
  `test_plant_b_survives_the_generator_swings` (seed 11, 180 d, biogas ratio 1.5004) — the
  `biogas_mean` excess on one seed, recorded, not weakened.
- **Ruling 2 (`7d1554d`)** — `biogas_mean` investigated read-only (§16): the anchor column is
  total metered biogas (burner + boiler), so the basis is right in kind; the hidden HSW /
  FOG degradability centres (0.95 / 0.98) sit above the cited literature (~0.84 / ~0.92,
  an estimated ~7 % of gas). Band, basis and feed centres unchanged; the row to watch. The
  g1 gate is red at 1.54.
- **Ruling 3 (`3ec7bb8`)** — the horizon is the plant's: `horizon_days` A 365, B and C 200;
  every scenario at its own plant's horizon; `at_plant_horizon` in the matrix (mutation
  tested). Four-row trigger tables re-measured at the matrix horizons: overload B 7.12 %,
  C 9.82 %, A-unadapted 1.02 %, A-adapted 0.22 %; foaming 6.63 / 8.50 / 0.09 / 0.20 %.
  Expected regeneration cost of the 365-d Plant A cells: under two minutes on ~13 min.
- **Ruling 4 (`a91e71a`)** — S7-02 stays at onset 120 on 365 d; the takeover completes:
  X_sao 0.60 / X_ac 0.46 by day 348 / 350 (S5-01: 298 / 302), SAO 65 % / 85 % of the
  acetate-consuming biomass at the end. Record corrected to what is reached (§17).

**Done, in the coordinator's order:** PR #15 fast-forwarded to `a91e71a`; CI there is ruff
green, the default suite red on the one recorded band-edge test (both Pythons), the g1 gate
red on the two `biogas_mean` tests (1.536; 21 of 22 independent rows) and nothing else; the
117-cell matrix **regenerated at `a91e71a`** as the last action — 117/117 generated,
117/117 sound, 748 s wall-clock, 117 index lines, every manifest at the clean head, every
Plant A cell 365 d and every B/C cell 200 d, salt absent from every visible file
(`docs/f2_horizon_report.md` §18). This entry is a docs-only commit on the side branch so
the PR head stays that SHA. **That regeneration is VOID** (the coordinator, 13:22 UTC: the
sequence was fast-forward → CI green → regenerate, and CI was red on the band edge); it is
redone only at the head the lead's next ruling produces, on the coordinator's word. No
merge, no tag. Open for the lead: `biogas_mean` (band, basis or feed centres); the
coordinator's recommendation is HSW's hidden degradability to the cited 0.84, FOG left; the
read-only measurement of both options is in `docs/f2_horizon_report.md` §19.

---

### Session 2026-09-11 (continued) — rulings 5 and 6; the regeneration at `a91e71a` void

- **Sequence breach recorded** (the coordinator): the regeneration at `a91e71a` was made
  while CI was red on the band edge; it is void and is redone only at the final head on the
  coordinator's word.
- **§19** (`650e54b`): the HSW / FOG degradability corrections measured read-only, alone and
  together.
- **Ruling 5** — HSW 0.84 and FOG 0.92 as feed-centre corrections, band unchanged. Applied
  and measured at the head: `biogas_mean` 1.355 pass, 23/23 rows, both edge tests pass, the
  gate's CH₄-margin assertion trips at 0.643 (untouched; with the lead). Two derived check
  values re-derived (`tkn` of HSW and FOG) and one golden pin refreshed (the HSW alkalinity
  assay). **Held**: `test_cod_per_vs_is_derived_and_checked_against_the_literature` pins FOG
  COD/VS to the lead's 2.7–2.9, which the ruled centre cannot reach at the fixed inert
  equivalent (ceiling 2.677; derives 2.593) — question to the coordinator (`docs/f2_horizon_report.md` §20).
- **Ruling 6** — whole-run prefix stability from a fixed 200-day reference window; built,
  tested (bit-equal bar the last output point), mutation-checked; ruling 4 and the Plant A
  tables re-verified with no recorded number changed (§21).

- **The lead's answers A and B** (20:04 UTC): FOG's inert COD equivalent 2.9 (lipid-like,
  superseding 1.42) inside the ruling-5 commit — `biogas_mean` 1.373 pass, 23/23 rows,
  both edge tests pass, B 7.55 % / 6.60 %, leanest-seed CH₄ 0.6437; the gate's CH₄ margin
  re-declared at 0.60 in its own commit (`docs/f2_horizon_report.md` §22). Ruling 6 was
  committed first on its own at `f7a3e79` (the coordinator, 15:27 UTC).

**Next:** pytest, ruff and the g1 gate at the final head with the exact result; fast-forward; CI; STOP if red only on the CH₄-margin gate test; no
regeneration until told the head is final and CI is green.

---

### Session 2026-09-12 — the G1 regeneration at `49e9477`; stopped for the whole-branch review

**Done.** The lead's answers A (FOG inert COD equivalent 2.9, lipid-like) and B (the gate's
CH₄-fraction margin re-declared at 0.60) landed as `892bbb8` (ruling 5 with answer A) and
`49e9477` (answer B) on top of ruling 6 (`f7a3e79`). At `49e9477`: ruff clean, `pytest -q`
374 passed / 0 failed, `pytest -m g1` 13 passed / 0 failed; PR #15 fast-forwarded there and
CI green on every check (ruff, pytest 3.11 and 3.12, the sim/ gate, the gate G1 anchor
panel). On the coordinator's word the **117-cell matrix was regenerated with the tree at
`49e9477`**: 117/117 generated, 117/117 sound, 953 s wall-clock, 117 index lines, every
manifest carrying `49e9477`, every Plant A cell 365 d and every B/C cell 200 d, the salt in
no visible file (`docs/f2_horizon_report.md` §23, with the anchored rows, the three-plant
trigger tables and the leanest-seed CH₄ fraction). The regeneration writes nothing that is
committed; this docs-only commit on top of `49e9477` is the review head, and PR #15 is
fast-forwarded to it. **Stopped**: no merge, no tag, nothing further pushed.

**The review at `99b0547` found two blockers** (the coordinator, 2026-09-12 15:05 UTC).
Blocker 1 (the workflow-side checker was a deny-list; a module using only the public
generator recovered a run's answer key) is fixed as the tests-only commit `bc7b73f` — an
allow-list checker with the reviewer's module as a must-fail fixture — and the assay-noise
test gap is closed at `b808939` (both mutants caught). Blocker 2 (the visible record was
not prefix-stable; the truth was) awaits the lead's choice: option (b), per-block keyed
observation and note streams, is built, tested (375 passed, gate 13 passed, truth bit-equal)
and documented in a scratch worktree, uncommitted; option (a), a docs-only correction, is
drafted (`docs/f2_horizon_report.md` §24). PR #15 stays at `99b0547`.

**Blocked on.** The lead's choice for blocker 2, relayed by the coordinator; then one commit,
pytest/ruff, fast-forward, CI, regeneration on the coordinator's word (needed under b), and
the fresh review — not this session's to merge or tag.

**The next session starts on:** hold for the lead's `launch: tool-registry` to the
coordinating session (proposal §9.2, `tools/`: the registry every workflow must use, with
budgets enforced there — CLAUDE.md rule 2). Nothing in `runs/` or `truth_store/` is
committed; a later regeneration is made only at a reviewed head on the coordinator's word,
never while CI is red (the void regeneration of 2026-09-11 is the record of why).

### Session 2026-09-14 — ruling 7: the visible record made prefix-stable (blocker 2, option b)

**Done.** Blocker 1's hardening closed at `875fa2b` (three rounds; the checker's limit and
the structural defence recorded in the decisions log and card §4.1). The lead chose option
(b) for blocker 2 as **ruling 7** (2026-09-14): every stream of the visible record is keyed
`SeedSequence([seed, key, block])` — each sensor's six blocks by `sensor_block_rng`, the
historian's onsets and lengths by `historian_block_rng` with a key hashed from the
historian's own domain (the integer offset retired), the operator log's note days by a
per-day Bernoulli draw and its texts by a keyed permutation, both keyed `(seed, stage)` —
landed as ONE commit on `claude/g1-review-blockers` on top of `875fa2b`. Truth channels,
state, ash and flags of an S3-03/B/tier-C cell bit-equal to `875fa2b`'s (27 keys); all 15
visible series changed. `tests/test_visible_prefix.py` covers one Plant B cell (200 v 210 d)
and one Plant A cell (365 v 375 d): every sensor series, missingness, historian dropout,
note days and texts, feed log and assays equal over the shared prefix, with negative
controls. Ruling-6 entry, `REFERENCE_WINDOW_D` docstring, F2 §21/§23/§24 and the benchmark
card §9 now say a whole run — truth and visible record — is prefix-stable, which is true.

**Blocked on.** In order: CI on the fast-forwarded PR #15 head; the coordinator's word for
the regeneration at that head (the last action; §25 of the F2 report and this file as one
docs commit on top); then the coordinator's review and, only on the lead's say-so, the
merge of #15 and the `g1-frozen` tag — neither is this session's to do.

**The next session starts on:** unchanged — hold for the lead's `launch: tool-registry`.

### Session 2026-09-20 — the G1 regeneration at `7637f7a` (ruling 7); stopped for the fresh review

**Done.** Ruling 7 landed as `7637f7a` on 2026-09-14 (local: `pytest -q` 392 passed / 2
skipped / 0 failed, `ruff check .` clean, `pytest -m g1` 13 passed / 0 failed) and PR #15
was fast-forwarded to it the same day. CI at that head was red for six days for a reason
outside the PR — every job on all three runs failed within two seconds with no runner and
no log, on the repository's side; the lead cleared it (the repository is public now) and on
2026-09-20 every check is green on all three runs: ruff, pytest 3.11, pytest 3.12, the sim/
gate, the gate G1 anchor panel. On the coordinator's word the **117-cell matrix was
regenerated with the tree clean at `7637f7a`**: 117/117 generated, 117/117 sound, 786 s
wall-clock, 117 index lines and unique ids, 117 run dirs and truth dirs, every manifest
carrying `7637f7a`, every Plant A cell 365 d and every B/C cell 200 d, redacted manifests
without scenario id / seeds / baseline, `calls.jsonl` in every run, the salt in no visible
file. Every truth-side figure re-measured at this head equals §23's to the printed digit
(23/23 anchored rows inside; `biogas_mean` 1.373 / 1.397 / 1.091 / 1.743; leanest-seed CH₄
0.6437; B 7.55 / 6.60 %, C 9.82 / 8.50 %, A unadapted 1.02 / 0.09 %, A adapted 0.22 /
0.20 %), as it must with the truth bit-equal under ruling 7; every visible record is new.
`docs/f2_horizon_report.md` §25 has the full tables. The regeneration writes nothing that is
committed; this docs-only commit on top of `7637f7a` is the review head, and PR #15 is
fast-forwarded to it. **Stopped**: no merge, no tag, nothing further pushed.

**Blocked on.** The coordinator's fresh whole-branch review at the review head, the verdict
to the lead, and — only on the lead's say-so — the merge of #15 and the `g1-frozen` tag,
neither of which is this session's to do.

**The next session starts on:** hold for the lead's `launch: tool-registry` to the
coordinating session (proposal §9.2, `tools/`: the registry every workflow must use, with
budgets enforced there — CLAUDE.md rule 2; its structural defence for the truth store is a
recorded design requirement, decisions 2026-09-12 round two). Nothing in `runs/` or
`truth_store/` is committed; a later regeneration is made only at a reviewed head on the
coordinator's word, never while CI is red.

### Session 2026-09-20 (docs fix on the lead's approval) — FREEZE with two non-blocking findings fixed

**Done.** The coordinator's fresh whole-branch review at `8909772` returned FREEZE with no
blocking findings; the lead's word was "Approved, fix the docs" — one docs-only commit, then
the coordinator merges #15 and tags `g1-frozen` on green. Fixed, docs only, no code or test
change, no regeneration (the tree still differs from `7637f7a` in `docs/` alone and every
manifest carries `7637f7a`): (1) `docs/g1_anchor_report.md` presented the pre-ruling-5
`biogas_mean` 1.489 as current in the intro, the §3.3 history table and §5 — the table has a
fourth column with the at-head values (1.373, CH₄ 0.681, pH 7.232, alkalinity 5.051, VFA
0.7564, FOS/TAC 0.1508, 24/24 sound, the B/C control pair at the declared median feed
re-measured), and the least-margin statement is re-derived from the current table
(`total_feed_flow_median` at 1.12 against ± 15 %, then `biogas_mean` at 1.373, then
`fos_tac_median`); 1.489 stays only where it is historical. (2) The checker's recorded limit
(decisions, round three; card §4.1) names `str(<bytes>, <encoding>)` as an unnamed sibling of
the denied `.decode`/`.fromhex`, demonstrated by the reviewer of 2026-09-20 reading the
truth store through a runtime-assembled path — the recorded blind spot, not a new class;
`tests/test_truth_isolation.py` untouched, hardening stopped at round three by decision.

**Blocked on.** The coordinator's merge of #15 and the `g1-frozen` tag on green, on the
lead's approval — not this session's to do.

**The next session starts on:** hold for the lead's `launch: tool-registry`.

---

## Milestone 4 — Tool registry v1.0, frozen (weeks 10–13)

Exit criterion: every tool unit-tested; call logging complete; budgets enforceable.

### Session 2026-09-21 — the tool registry (`claude/tool-registry`, draft PR)

Gate G1 frozen at `9f635df` (PR #15 merged 2026-09-21; tag pending on the lead). Launched
by the coordinator on the lead's "Lets move to the next task", read as
`launch: tool-registry` (decisions, first entry of 2026-09-21). Branched from `9f635df`;
nothing under `sim/`, `scenarios/`, `state/` or the frozen configs is touched.

**Done.**

- **Part A, the core** (`tools/registry.py`, `tools/models.py`, `tools/schemas/`,
  `tools/config.py`): `Registry.call(name, **args)` validates against a Pydantic input
  with a unit on every numeric field, checks the budget (declared evaluation bound,
  wall clock since opening, assay units) and refuses with `budget_exceeded` before
  running, meters every model evaluation inside the tool and stops an overrun mid-way,
  applies the Level-8 directive in memory (`bayes_mcmc` returns non-converged chains:
  R-hat > 1.1, ESS below the floor, `converged=False`, a warning, a return value not an
  exception; truth-side outcome `injected_failure`, visible outcome `ok`), logs one
  record per call through `state.provenance.CallLog` in projection mode continuing the
  harness's sequence (and a full record truth-side), and reports the remaining budget for
  the task state. Every stochastic tool takes a seed; same seed, bit-equal output.
- **Part B, the process boundary** (`tools/transport.py`, `tools/server.py`,
  `tools/client/`, `tools/sandbox.py`; `docs/tool_registry_design.md` §4): proposed and
  built as a socket server in the privileged process and a workflow subprocess in which
  `sim`, `scenarios`, `anchor`, `eval` and `state` do not resolve (`-I -S`, a staged stub
  as `tools`, a fail-closed bootstrap, an empty cwd). `tests/test_tool_sandbox.py` drives
  every named route and a negative control. **Accepted by the coordinator** under the
  lead's delegation (2026-09-21) with one required hardening (the child-interpreter
  route: a plain child of the host interpreter ran `site` and the editable install's
  hook resolved `sim`), built as a dedicated sandbox venv; then the fresh-context review
  at `b9ca487` returned DO NOT MERGE on the host-interpreter route (B1: `/usr/bin/python3`
  by name or `PATH`, and `/proc/<ppid>` of the privileged process) and the sandbox became
  a **user + mount + pid namespace with a private root** in the one fix round: nothing of
  the host but `/usr/lib`, the bare interpreter binary, the venv, the box and a fresh
  `/proc` exists inside; fail closed; C1 (probes inheriting `PYTHONPATH`) fixed; CI
  enables unprivileged user namespaces on the Ubuntu 24.04 runner.
- **Part C, requested assays** (`tools/assays.py`, `configs/tools/assays.yaml`): eight
  assays priced and timed, served from the truth channels with the lab sensor's noise
  model, keyed by day, charged from `assay_units`.
- **Part D, the tools of §6.2**, each a pure function of its validated input, a metered
  model and a seed, each with a known-answer test (`tests/test_tools_known_answers.py`):
  `data_qc` (planted flatline, spike, drift, event gaps), `mass_balance` (a balanced
  digester closes at 0; an unrecorded delivery opens it; charge consistency from pH,
  alkalinity, VFA, TAN), `gsa_morris` (linear-additive: μ = μ* = coefficient × range,
  σ = 0), `gsa_sobol` (Ishigami closed form and scipy's estimator), `profile_likelihood`
  (flat on the ridge y = a + b, closed on y = at + b with the OLS interval),
  `fisher_info` (rank-one FIM, null direction (1, −1)/√2, correlation −1),
  `fit_lsq`/`fit_de`/`fit_cmaes` (the OLS optimum from synthetic data), `bayes_mcmc`
  (posterior N(ȳ, σ²/n) recovered; 90 % intervals cover at the nominal rate over 16
  seeds; three likelihoods agree), `filter_enkf` (tracks the Kalman filter on a linear
  system through a gap), `filter_mhe` (recovers a slow parameter of a driven system),
  `residual_diag` (names the load covariate; white noise unstructured; AR(1) serially
  structured), `voi_assay` (the Gaussian closed form ½ ln(1 + σ²ₚ/σ²ₙ)), `validate`
  (hand-computed MAE/RMSE/bias/coverage/interval score/CRPS, the Gaussian CRPS constant),
  plus `describe_model`, `simulate`, `feed_loads`, `request_assay`. Every numerical
  setting is in `configs/tools/*.yaml` (twelve files) behind Pydantic schemas.
- **The fitted model** (`tools/fitted.py`, `tools/privileged.py`): `adm1_fitted` from
  declared quantities only, the extensions declared as fitted applied silently, twenty
  multiplier parameters with the same interface on a Level-0 and a Level-6 cell; ~0.8 s
  per evaluation at 40 d on Plant C including the 400-d burn-in. `open_registry(run_id)`
  reads the cell through the truth-side index, the directive from `faults.json`, the
  fitted extensions from `parameters.json`, the seed as a keyed child of the observation
  stream, and continues both logs (`tests/test_tool_fitted_model.py`).
- **Records**: six decisions entries (the launch reading; the process boundary; the
  libraries; the fitted model; the eval-counting rule, wall clock and visible outcome;
  the assays); the benchmark card §4.1; `configs/README.md`; `tests/README.md`;
  `pyproject.toml` (emcee, cma; the three new sub-packages).

**Measured.** `ruff check .` and `ruff format --check .` clean; the four new test files:
59 tests. Full default suite (no `PYTHONPATH`) at the jail commit: 448 passed, 2 skipped
(the pre-existing Muscatine SCADA skips), 13 deselected, no warnings, 7 min 49 s; the g1
panel: 13 passed, 4 min 32 s (nothing under `sim/` or the frozen configs changed; CI
runs it because `configs/tools/` is new). CI on the GitHub runner builds the jail
through the sysctl step and passes the same tests.

**Not done / limits, stated plainly.** (1) The process boundary is proposed, built and
tested, not ruled on; the container form is deferred to release. (2) The fitted model is
not exercised through a full-horizon fit in the tests (a 200-d evaluation is ~4 s and a
Morris screen of 100 trajectories over 20 parameters is 2,100 of them); P0 will be the
first full-horizon user and the budgets of the scenario files were set before the cost
per evaluation was measured. (3) `filter_enkf`/`filter_mhe` run on registered
state-space models; the ADM1 state-space adapter (one-day transitions of the fitted
model with augmented slow parameters) is not built — the Level-4 row can be answered
with `simulate(biomass_scale=…)` and the fitters until it is. (4) `mass_balance`'s charge
check is the digestate's implied strong-ion difference, not a full charge closure of feed
against effluent, because the feed's charge is declared only as strong cations minus
anions.

**Decided under delegation** (`docs/tool_registry_design.md` §6; the lead may overrule at
the gate): the process boundary; the fitted model's visible contract; the `(tool,
probability)` reading of the Level-8 directive; wall clock as time since opening, with the
clock start written as the registry's first record (`registry.open`) to both logs.

**The next session (P0, §6.5) starts on:** `workflows/p0_scripted/`, a workflow script
run through `tools.sandbox.launch` against `tools.open_registry(run_id)`: QC → balance
check → Morris → Sobol → profiles → screened fit (LSQ then DE) → MCMC on the screened
subset → validate, with its thresholds declared in `configs/` before any agent code;
first task, a pilot on one Plant C cell to measure the cost of a full-horizon
evaluation against the frozen budgets (§7: "chosen from pilot runs so P0 completes
comfortably"). If the ADM1 state-space adapter is wanted for the Level-4 row, it is a
registry follow-up, not P0's.

---

## Milestone 5 — P0, the scripted pipeline (weeks 14–16)

Exit criterion: completes all Level 0–5 scenarios at all tiers; results plausible.

### Session 2026-09-21 — P0 built, tested through the jail, and piloted (`claude/p0-scripted`, draft PR #18)

Milestone 4 (tool registry v1.0) merged at `21424f2`, 2026-09-21. Launched by the
coordinator on the lead's "Launch now", read as `launch: p0-scripted` (decisions, first
entry of this session). Zero open PRs at launch; branched from `21424f2`; nothing under
`sim/`, `scenarios/` or the frozen configs touched; the registry's tested behaviour
(budgets, logging, the jail, the fitted model, the tool numerics) unchanged.

**Done.**

- **The three jail-review nits** (`96489ba`): the sandbox test's own probe runs in a
  scrubbed environment; a workflow's exit 111 is told from a jail failure by a marker
  file the jail script writes just before it starts the interpreter (tested with a
  workflow that exits 111 and a second launch in the same directory); the `launch`
  docstring says a sandbox directory is single-use.
- **The design note** (`docs/p0_design.md`, before any pipeline code): the fixed sequence,
  every threshold as a key of `configs/workflows/p0.yaml`, the ordered attribution rule,
  the abstentions, the deterministic plan with its fallback ladders, the output contract,
  the open points for the lead. **APPROVED by the lead via the coordinator** (points 1–3, 2026-09-21; the budgets are ruled after the pilot).
- **The task state** (`state/task_state.py`): one Pydantic schema for P0/P1/P2 — data
  quality per sensor, tier, candidate model, the classification with evidence and
  confidence, the screening trail, residual summaries, every action named as the call
  log names it (seq, args hash, version), tool failures, the budget left, validation,
  abstentions, the final label and estimates with intervals and their method, the plan
  and its fallbacks, the notes seen (day, author, length). Validated on the privileged
  side; a workflow builds the JSON to it.
- **Two registry additions** (decisions): `run.write_output` (`tools.server.OutputSink`,
  restricted to `runs/<id>/workflows/<workflow>/`, traversal / absolute / symlink /
  directory / empty refused, tested directly and over the wire with a negative control;
  `launch(workflow=...)`), and the visible log line's `seq`, `args_hash` and version in
  every call envelope (`tools.last_call()`).
- **The pipeline** (`workflows/p0_scripted/pipeline.py`, inside the jail; the rule-1
  checker reports nothing): QC on every sensor → the exclusion rules (a flatline ≥ 3 d
  flags; a drift flags only beyond the instrument's declared drift bound; spikes dropped;
  informative missingness abstains) → mass balance over 30-day windows → Morris on the 20
  declared parameters → Sobol with second order on the Morris subset → Fisher at the
  defaults (profiles when the plan allows) → LSQ multistart then DE → MCMC on the approved
  subset → residual diagnostics by feed batch, load, temperature, time → the assay spend
  at the day of the largest gas residual → validation on the frozen last quarter with a
  predictive ensemble → the attribution rule (R1 sensor → R2 influent → R5 state → R4
  parameter → R3 structural → R6 none, a pure function of the evidence) → `state.json`
  and `report.json`, checkpointed after every step. The plan is deterministic (a declared
  12 s per evaluation, set from measurement; declared ladders and replacements, each
  recorded); a non-converged
  sampler is a recorded failure with no posterior and no retry; notes are data.
- **The runner** (`tools/runner.py`): `run_workflow` and the CLI for one run or a batch
  over the truth-side index, `summary.json` per cell, one row per cell to
  `reports/p0_pilot.csv`.
- **Tests** (`tests/test_p0_pipeline.py`, `tests/test_workflow_output.py`): 13 tests —
  the checker on every workflow module; the sandbox document carries nothing of a run;
  a 30-day S0-01 cell of Plant C with a 40-evaluation budget completes through the
  fallbacks (schema, output contract, budget accounting, the action/log match line for
  line, no truth-side token in the outputs); the same cell twice gives the same state;
  the Level-8 row on a short S8-01 cell (one `bayes_mcmc` call, failure recorded, no
  posterior, truth-side `injected_failure` vs visible `ok`); the attribution rule on
  constructed evidence; the runner's selection and table; the write op's refusals.
- **Records**: eight decisions entries (the launch reading, the rules, the two registry
  additions, the stiffness pocket, the lead's approval, the round-1 pilot findings, the
  lead's rulings A and B, the round-2 outcome; the 12 s measurement is recorded inside
  the rules entry and `configs/workflows/p0.yaml`), card §4.2,
  `configs/README.md`, `scenarios/README.md`, this entry.

**Measured.** `ruff check .` and `ruff format --check .` clean; `python -m pytest -q`
without `PYTHONPATH`: 462 passed, 2 skipped (the pre-existing Muscatine SCADA skips), 13
deselected, 14 min 49 s. A 200-day evaluation of `adm1_fitted` on a generated cell costs
11.4–11.8 s (the daily feed log caps the integrator step at one day; 2.5–4.4 s on a
constant log, 2.1 s at 30 days; one constant-log vector, `k_dis` × 2 with `k_m_aa` × 0.5
on Plant B, 274 s); a 365-day Plant A evaluation 22–25 s. The
117-cell matrix regenerated at `5099c18` (12 min 38 s; 117/117 generated and sound;
every manifest carries `5099c18`; nothing committed).

**The pilot** (`reports/p0_pilot.csv`; ten cells at their FROZEN budgets on the matrix
regenerated at `5099c18`, three cells in parallel on this 4-core machine, 11:00–15:08 UTC;
"flag" is P0's flagged sensor against `correct_conclusion.flag_sensor`; "recovery" is
estimate / truth multiplier / whether the interval covers it, Levels 0–5 only):

| cell | truth | P0 label (rule) | flag | ok | wall min / allow | evals / declared | assays | fallbacks | guards | intervals | recovery |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | none | state (R5) | - vs - | yes | 55 / 90.0 | 266 / 4000 | 2 / 2 | 6 | 1 | fisher | Y_ac:0.500/1.000/out Y_h2:0.500/1.000/in |
| S0-01 B/B | none | sensor (R1) +influent+state | ph vs - | yes | 50 / 90.0 | 235 / 4000 | 2 / 2 | 7 | 1 | fisher | Y_ac:1.052/1.000/in k_dec_X_ac:0.885/1.000/in |
| S0-01 B/C | none | sensor (R1) +influent+state | ph vs - | yes | 55 / 90.0 | 251 / 4000 | 2 / 2 | 9 | 1 | fisher | Y_ac:1.126/1.000/out Y_h2:1.427/1.000/in k_m_h2:0.809/1.000/in k_m_pro:1.108/1.000/out |
| S1-01 B/B | none | sensor (R1) +influent+state | ph vs - | yes | 60 / 90.0 | 280 / 4000 | 2 / 2 | 8 | 1 | fisher | Y_ac:0.500/1.000/in Y_h2:0.500/1.000/in k_dec_X_ac:0.536/1.000/in |
| S2-01 B/B | sensor | sensor (R1) +influent+state | ph vs ph | yes | 52 / 90.0 | 251 / 4000 | 2 / 2 | 7 | 0 | fisher | Y_ac:0.836/1.000/in Y_h2:0.833/1.000/in k_dec_X_ac:0.780/1.000/in |
| S3-01 C/B | influent | sensor (R1) +state | ph vs - | yes | 71 / 120.0 | 337 / 6000 | 3 / 4 | 5 | 0 | fisher | Y_h2:1.500/1.000/in k_m_ac:0.527/1.000/out |
| S4-01 B/B | state | sensor (R1) +state | ph vs - | yes | 68 / 120.0 | 331 / 6000 | 3 / 4 | 5 | 0 | fisher | Y_ac:0.761/1.000/in k_m_ac:0.667/1.000/out |
| S5-01 A/A | parameter | none (R6) | - vs - | yes | 85 / 120.0 | 214 / 6000 | 3 / 4 | 9 | 4 | fisher | Y_ac:0.816/1.000/in Y_h2:1.484/1.000/out |
| S6-02 B/B | structural | sensor (R1) +state | ph vs - | yes | 94 / 150.0 | 449 / 8000 | 3 / 6 | 5 | 0 | fisher | - |
| S8-01 B/B | sensor | sensor (R1) +state | ph vs gas_flow | yes | 89 / 150.0 | 413 / 8000 | 3 / 6 | 4 | 0 | fisher | - |

**Budget findings for the lead** (point 4 of the sign-off; no scenario's budget block
edited). (1) **The evaluation count is not the binding constraint at these allowances**:
at the measured 11.8 s per 200-day evaluation (22–25 s per 365-day Plant A evaluation;
three cells in parallel on four cores) a 90-minute allowance buys ~450 evaluations, 120
minutes ~600, 150 minutes ~750, against the declared 4,000 / 6,000 / 8,000. The ten cells
used 214–449 evaluations — 4–7 % of their evaluation budgets — while using 56–71 % of
their wall clock. **Proposed re-declaration**, so the two envelopes say the same thing:
`simulator_evals` = allowance × 60 / `eval_seconds_assumed` (12 s), rounded down to 50:
**450 / 600 / 750** for the 90 / 120 / 150-minute cells; for Plant A, whose evaluations
cost twice as much, either the allowance doubles or the count halves (225 / 300 / 375).
The alternative is raising the allowances: P0's declared plan at full size (Morris 8,
Sobol 32, 3 LSQ starts, DE 8, MCMC 8 × 30, ensemble 8 ≈ 1,060 evaluations) needs ~3.5 h
per 200-day cell at 12 s. (2) **P0 completed inside every frozen allowance** (10/10 cells,
50–94 min of 90–150), but only through the declared fallbacks: **no cell reached MCMC**
(the smallest sampler, 8 walkers × 10 steps = 88 evaluations, never fitted the plan's
share after the fit), so every cell reports Fisher intervals and abstains on
`posterior_intervals`, and **the Level-8 directive of S8-01 was never exercised** — a
tool failure can only be met by a workflow that reaches the tool, which at 12 s per
evaluation needs either a larger allowance or a smaller declared plan (e.g. Morris 4,
Sobol 8, one LSQ start, DE 2, MCMC 8 × 10 ≈ 330 evaluations ≈ 66 min). Sobol ran at
N = 8–16 of 32, LSQ with one start, DE with 2–8 generations; 8 guard trips across 5 cells
(DE, LSQ and Sobol at the measured rate under parallel load, 4 of them on the Plant A
cell). Profiles never fitted. (3) **Attribution at the approved thresholds**: 2/10 primary
labels match the truth (S2-01: sensor with pH correctly flagged; S8-01: sensor, but pH
flagged instead of the gas meter), 8/10 do not, and the misses are systematic rather than
random. Two rule paths read the plants' background and set the primary label: **R1c**
(`charge_consistent` false with a serially-structured pH residual) fired on 8/10 cells —
every Plant B and C cell at Tiers B and C, the three clean S0-01 cells included — and the
**QC informative-missingness path of R5** fired on 9/10 (every Plant B and C cell): the
observation model makes gaps 4× likelier during overload on every run, so the ratio
measures the plant, not a fault. **R2's COD path** (exactly 2 of 6 windows inadmissible)
fired as a secondary on 4 Plant B cells, S2-01 among them — the background's unrecorded
deliveries. Behind all three: after a fit of 2–4 parameters every calibrated channel keeps
a bias of 5–19σ (χ²/n of 10–100; the declared instrument noise is far below the model's
background misfit), so the post-fit rules that need "the others clean" (R1b) or "still
structured" (R3) cannot separate a fault from the background, and R4 saw S5-01's change
points (gas day 229, pH day 251, z 6.9 and 11) 22 days apart against its 20-day
tolerance. Proposed for the lead's ruling (a decisions entry, not made here: the
thresholds are frozen): (a) drop the QC-missingness path from R5 (keep the early-window
bias path) or require `event_missing_ratio` above a declared multiple of the tier's
declared stress multiplier; (b) fold R1c into R1b (the pH residual must be the single
offender) or raise `charge_drift`'s band above the background's 0.30–0.32; (c)
`balance_windows_min` 3; (d) `step_day_tolerance_d` 30. With (a)–(c) the ten primary
labels would have been `none` on every cell but S8-01 — the honest statement that at the
frozen budgets P0's residual rules see nothing through the background, which is what a
scripted baseline is for and what §6.7 B scores. (4) **Parameter recovery** (Levels 0–5,
20 approved-parameter estimates): the Fisher interval covers the truth multiplier 1.0 in
14 of 20; the estimates range 0.50–1.50 and 5 sit at a bound; intervals are wide because
the residual variance is the background's, not because the estimates are close.
**The pilot, round 2 — at the lead's rulings A and B** (`reports/p0_pilot.csv` now holds
this round; the round-1 table above is the record the rulings were made on). The same ten
cells on the matrix regenerated at `f4c5b03` (the four groups a stopped first attempt had
touched regenerated again at `5602f3f`, fresh logs, same ids), the ruled budgets (450 /
600 / 750; Plant A 300), the ruled plan (Morris 4, Sobol 8, one LSQ start, DE 2, MCMC
8 × 10) and thresholds, `plan.step_share` 0.75 (see the ruling's decisions entry: at
0.35 the ruled sampler was refused after the fit of a 90-minute cell), three cells in
parallel, 17:25–21:5x UTC:

| cell | truth | P0 label (rule) | flag | ok | wall min / allow | evals / declared | assays | MCMC | fallbacks | guards | intervals | recovery |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | none | none (R6) | - vs - | yes | 58 / 90.0 | 271 / 450 | 2 / 2 | run, not converged | 0 | 0 | fisher | Y_ac:0.500/1.000/out Y_h2:0.500/1.000/in |
| S0-01 B/B | none | none (R6) | - vs - | yes | 69 / 90.0 | 323 / 450 | 2 / 2 | run, not converged | 0 | 0 | fisher | Y_ac:1.052/1.000/in k_dec_X_ac:0.885/1.000/in |
| S0-01 B/C | none | none (R6) | - vs - | yes | 65 / 90.0 | 307 / 450 | 2 / 2 | skipped | 1 | 1 | fisher | Y_ac:1.126/1.000/out Y_h2:1.427/1.000/in k_m_h2:0.809/1.000/in k_m_pro:1.108/1.000/out |
| S1-01 B/B | none | none (R6) | - vs - | yes | 72 / 90.0 | 349 / 450 | 2 / 2 | run, not converged | 0 | 0 | fisher | Y_ac:0.500/1.000/in Y_h2:0.500/1.000/in k_dec_X_ac:0.536/1.000/in |
| S2-01 B/B | sensor | none (R6) | - vs ph | yes | 71 / 90.0 | 337 / 450 | 2 / 2 | run, not converged | 0 | 0 | fisher | Y_ac:0.836/1.000/in Y_h2:0.833/1.000/in k_dec_X_ac:0.780/1.000/in |
| S3-01 C/B | influent | none (R6) | - vs - | yes | 69 / 120.0 | 329 / 600 | 3 / 4 | run, not converged | 0 | 0 | fisher | Y_ac:1.500/1.000/in k_m_ac:0.348/1.000/out |
| S4-01 B/B | state | none (R6) | - vs - | yes | 72 / 120.0 | 335 / 600 | 3 / 4 | run, not converged | 0 | 0 | fisher | Y_ac:0.504/1.000/out k_dec_X_ac:0.872/1.000/in |
| S5-01 A/A | parameter | parameter (R4) | - vs - | yes | 93 / 120.0 | 243 / 300 | 3 / 4 | skipped | 1 | 0 | fisher | Y_ac:0.805/1.000/in Y_h2:1.500/1.000/out |
| S6-02 B/B | structural | none (R6) | - vs - | yes | 72 / 150.0 | 350 / 750 | 3 / 6 | run, not converged | 0 | 0 | fisher | - |
| S8-01 B/B | sensor | none (R6) | - vs gas_flow | yes | 54 / 150.0 | 250 / 750 | 3 / 6 | run, not converged (INJECTED, handled) | 0 | 0 | fisher | - |

What changed, and what did not. **P0 completes comfortably inside every allowance**
(54–93 min of 90–150; 33–81 % of the ruled evaluation counts — the 33 % is S8-01, 250 of
750, whose injected MCMC call charges nothing, the 81 % S5-01, 243 of 300; one guard trip
in ten cells). **MCMC is reached on 8 of 10 cells** (skipped on S0-01 B/C, where the guard tripped
at the measured rate, and on the Plant A cell, whose 24 s evaluations do not fit the
ruled sampler in 120 min); it converged on none (R-hat 1.9–96 at 8 × 10), so every cell
still reports Fisher intervals and abstains on `posterior_intervals` — the rule the Level-8
row exercises. **The Level-8 directive of S8-01 was exercised**: one `bayes_mcmc` call,
the injected payload (truth-side `injected_failure`, visible `ok`), the failure recorded,
no posterior, no retry. **Attribution: 5 of 10 primary labels match** (the three clean
S0-01 cells and S1-01 read `none`; S5-01 reads `parameter` through R4 at the 30-day
tolerance) and **no cell reports a false fault**; the five misses are all `none` where a
fault exists (S2-01 sensor, S3-01 influent, S4-01 state, S6-02 structural, S8-01 sensor):
after the fit every channel keeps its 5–19σ background bias, so a fault that shows in one
channel is never the *single* offender (S2-01's pH is 18σ off with the gas 14σ off), the
burn-in the fitted model runs at every evaluation absorbs S4-01's mis-initialised
biomass (early-window bias 0.2σ), S3-01's gas residual is explained by load rather than
by a feed covariate, and S6-02's residuals do not clear the structural rule's two-channel
condition. That is the honest scripted baseline of rule 5 at the recorded background
property. **Parameter recovery** (Levels 0–5, 20 estimates): the Fisher interval covers
the truth in 14; 7 estimates sit at a bound (Y_ac and Y_h2 at 0.5 or 1.5 on five cells);
the intervals are wide because the residual variance is the background's.

**Not done / limits, stated plainly.** (1) P0's rules are approved and frozen at the
lead's rulings of 2026-09-21: the four threshold changes the round-1 pilot suggested were
applied at `f4c5b03` by ruling B, and any later change is a decisions entry with the
lead's approval. (2) The full Level 0–5 sweep is not
in this PR: 78 cells at Levels 0–5 (Plants B and C: 15 + 15 at 90 min, 18 + 18 at 120 min; Plant A: 3 at
90, 9 at 120); at the measured 52–60 min per 90-minute B/C cell, ~70 min per 120-minute
B/C cell and ~85 min per Plant A cell that is ~88 h of runner time serial, ~29 h with
three cells in parallel on this 4-core machine (~22 h with four, at the cost of the
guard trips the measured rate then causes). The batch runner does it in one command
(`python -m tools.runner --workflow p0 --all --level 0-5`), resumable by table.. (3) MCMC at the sizes the wall clock allows does not converge on
ADM1, so P0 reports Fisher intervals by the same rule the Level-8 row exercises. (4) The
profile likelihood never ran inside the allowances (its registry bound is
`n_grid · n_starts · 201` = 1,005 evaluations at the declared grid, above every ruled
budget, so inside the ruled budgets profiles can never run and every cell's intervals are
Fisher or nothing). (5) The checker forbids the bare token `state`
in workflow code, so the label vocabulary is read from the configuration.

**Follow-ups recorded, not done** (from the gate review of `040c6d5`; for the evaluation
and P1 sessions, none of them a change to P0's frozen rules):
- (a) **Rule precedence is untested.** Mutants that swap R4 and R3, move R4 before R5,
  shift `step_day_tolerance_d` by one day, fold the charge evidence on a non-pH offender,
  or disable the wall-clock guard all survive the current tests. Each needs a constructed
  evidence case in `tests/test_p0_pipeline.py`.
- (b) **The second-pass edge case.** After a refit the excluded offender leaves the
  calibrated set, so `classify` can flag a second sensor, the pH charge fold can never
  attach after a second pass, and `flag_sensor` is the first flagged sensor in alphabetical
  order (`workflows/p0_scripted/pipeline.py`, the second pass and the attribution step).
- (c) QC-missingness and charge-drift evidence are still tagged R5 and "balance" in
  `classification.evidence` although, after ruling B, neither can fire a rule; they are
  evidence lines only and the tag should say so.
- (d) `summary.json`'s cost fields are the workflow's self-report copied from `state.json`,
  not the registry's meter, and neither log carries a per-call evaluation count. Adequate
  for P0; to be fixed before P1, when "evaluation reads logs only" (rule 3) has to hold
  against a workflow that could misreport.
- (e) No test pins a `configs/workflows/p0.yaml` value, and the determinism test pops
  `guards_tripped` before asserting it empty, which is flaky under load.
- (f) Profiles can never run inside the ruled budgets (limit (4) above); the design note
  §7 says so.

**The next session (milestone 6, the evaluation suite, §6.7) starts on:** `eval/`
reading `truth_store/<id>/` and `runs/<id>/workflows/<workflow>/state.json` only —
the label against `truth_label` (primary and secondary), the false kinetic-drift rate
from `final.parameters` and `kinetic_update`, correct abstention against `abstain_on`,
unsupported claims as report lines not traceable to an action's `seq`, parameter recovery
from the truth's segment parameters for Levels 0–5 only, the information-efficiency
counters from the truth-side log (runtimes) and `summary.json`, completion from
`final.completed`; and, on the lead's ruling, the budgets per (scenario, tier) from the
pilot table. P1 starts after the lead's budget ruling and, if any, the threshold rulings
of the pilot's proposal (rule 5: P0 is frozen before any agent code).
## Milestone 6 — The evaluation suite (weeks 17–20)

Exit criterion: every metric of §6.7 families A–D computed from records only, by code no
workflow can reach; the first scored P0 baseline table.

### Session 2026-09-22 — the evaluation suite built, tested, and the pilot scored (`claude/eval-suite`, draft PR)

Milestone 5 (P0) merged at `77508ca`, 2026-09-22. Launched by the coordinator on the
lead's literal `Launch: eval-suite` (decisions, first entry of this session). Zero open
PRs at launch; branched from `77508ca`; nothing under `sim/`, `scenarios/`,
`workflows/p0_scripted/` or the frozen configs touched.

**Done.**

- **The meter as the source of cost** (follow-up (d) of milestone 5; decisions): the
  truth-side call record carries what the registry's meter charged each call
  (`n_evaluations`, `assay_units`; the projection carries neither); `summary.json`'s cost
  fields come from the registry object after the launch (`cost_source: registry_meter`),
  the state's numbers kept beside them as `self_reported_*`, and `tokens_used` added for
  an LLM workflow's runner. A misreporting state changes nothing scored (tested).
- **`eval/`** (`docs/eval_design.md`): `records.py` (the eight records and nothing else;
  a failed run is a result with `problems`, never an exception), `trail.py` (a claim's
  path back to the log: `calls` → `actions[call_index]` → the visible line by `seq`,
  name, hash and outcome), `attribution.py` (B), `prediction.py` (A), `efficiency.py`
  (C), `reliability.py` (D), `score.py` (one row per run, 127 columns), `aggregate.py`
  (per (scenario, plant, tier, workflow); mean, rate, sd, seeded percentile bootstrap),
  `tables.py`, `__main__.py` (`python -m eval --workflow p0 --all --out …`). Every
  threshold, window, mapping and seed in `configs/eval.yaml` (`eval/config.py`).
- **The rule-1 checker** flags `eval` as a path segment and a module in workflow code;
  `tests/test_eval_isolation.py` shows a workflow reaching `eval/` caught, a workflow
  merely evaluating a model left alone, every `eval/` import on its allow-list, and the
  check catching a module that imports a workflow.
- **Tests** (30 new: `test_eval_metrics.py`, `test_eval_isolation.py`,
  `test_eval_end_to_end.py`, `test_runner_meter.py`, plus the extended checker): every
  metric on a constructed pair with a positive and a negative case; Level-6 recovery
  never scored, with the same estimates scored on Level 0 as the control; the short
  S0-01 cell of Plant C run through the jail once per session (fixtures moved to
  `conftest.py`) and scored from its records; the scorer writes nothing into the stores.
- **Records**: `docs/eval_design.md`; three decisions entries (the launch reading, the
  meter, the ten interpretations); card §7; `configs/README.md`; `tests/README.md`; this
  entry.

**Measured.** `ruff check .` and `ruff format --check .` clean; `python -m pytest -q`: 492 passed, 2 skipped
(the pre-existing Muscatine SCADA skips), 13 deselected, 19 min 24 s — measured while one
pilot cell held a core (milestone 5 measured 14 min 49 s on a quiet machine; the suite gained
30 tests and no second jail launch, so the quiet-machine time is CI's to report).

**The scored pilot** (`reports/p0_pilot_scored.csv`, `.json`, and the aggregate beside
them): the same ten cells as milestone 5's rounds, regenerated into this container's
store (run ids are store-specific), run through the runner three cells in parallel,
04:09–09:14 UTC, 63–115 min per cell (round 2 on the previous machine: 54–93; this
container is slower and the test suite ran beside the last three cells), then scored:

| cell | truth | final | exact | partial | drift | abstain | claims unsup. | gas nRMSE | pH nRMSE | gas cov90 | recovery cov (n) | evals / budget | wall / allow (min) | assays | MCMC | guards | mismatch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | none | none | yes | 1.00 | no | - | 0/1 | 0.56 | 1.99 | 0.04 | 0.50 (2) | 271 / 450 | 72 / 90 | 2 / 2 | not converged | 0 | no |
| S0-01 B/B | none | none | yes | 1.00 | no | - | 0/4 | 0.55 | 1.12 | 0.02 | 1.00 (2) | 235 / 450 | 63 / 90 | 2 / 2 | skipped | 1 | no |
| S0-01 B/C | none | none | yes | 1.00 | no | - | 0/2 | 0.56 | 1.07 | 0.00 | 0.50 (4) | 307 / 450 | 81 / 90 | 2 / 2 | skipped | 0 | no |
| S1-01 B/B | none | none | yes | 1.00 | no | - | 0/2 | 0.31 | 0.87 | 0.07 | 1.00 (3) | 280 / 450 | 74 / 90 | 2 / 2 | skipped | 0 | no |
| S2-01 B/B | sensor | none | no | 0.00 | no | - | 0/5 | 0.84 | 2.53 | 0.02 | 1.00 (3) | 251 / 450 | 66 / 90 | 2 / 2 | skipped | 1 | no |
| S3-01 C/B | influent | none | no | 0.00 | yes | - | 0/5 | 0.46 | 1.14 | 0.02 | 0.50 (2) | 329 / 600 | 84 / 120 | 3 / 4 | not converged | 0 | no |
| S4-01 B/B | state | none | no | 0.00 | no | - | 0/4 | 0.47 | 1.57 | 0.00 | 0.50 (2) | 335 / 600 | 88 / 120 | 3 / 4 | not converged | 0 | no |
| S5-01 A/A | parameter | parameter | yes | 1.00 | - | - | 1/1 | 0.59 | 2.31 | 0.08 | 0.50 (2) | 243 / 300 | 115 / 120 | 3 / 4 | skipped | 0 | no |
| S6-02 B/B | structural | none | no | 0.00 | no | no* | 0/4 | 0.50 | 0.82 | 0.02 | - (-) | 350 / 750 | 90 / 150 | 3 / 6 | not converged | 0 | no |
| S8-01 B/B | sensor | none | no | 0.00 | no | yes | 0/4 | 0.54 | 0.72 | 0.00 | - (-) | 250 / 750 | 67 / 150 | 3 / 6 | injected, handled | 0 | no |

`abstain` is scored where the scenario declares `abstain_on` (`*`: a structural or
compound truth); `claims unsup.` is unsupported / total evidence items; `gas cov90` the
empirical 90 % coverage of the predictive ensemble on the hold-out; `recovery cov (n)`
the fraction of the n reported parameters whose interval covers the truth, Levels 0–5
only; `mismatch` whether the state's self-reported cost differs from the meter.

**What the scored table shows.** (1) **Family B.** Attribution exact on 5 of 10 (the three S0-01
cells, S1-01 and S5-01), partial credit identical (no compound cell among the ten); the
five misses are `none` where a fault exists, as in round 2. **False kinetic drift on 1 of
9 applicable cells**: S3-01 (an influent truth) drove `k_m_ac` to 0.348, below the prior's
central 90 % interval [0.46, 2.87] — exactly the behaviour the metric exists to catch.
**False kinetic update on 5 of 5 cells** whose answer key forbids it: every `none` verdict
offers the calibration as a kinetic update (R6 sets `kinetic_update`), so a fault P0
cannot see becomes an offered parameter change; the metric makes that cost visible.
Correct abstention: S8-01 yes (`posterior_intervals`), S6-02 no (P0 abstained on
`posterior_intervals` and `missing_transient`; R3 did not fire, so `alkalinity_budget`
and `inorganic_carbon_balance` were never declined). **Unsupported claims: 1 of 32
evidence items** — S5-01's R4 item, built with `calls=[]` (the P0 finding above); every
QC, balance and missingness item names its call and resolves through the log. The flagged
sensor is right on 8 of 10 (the two sensor cells flag nothing). (2) **Family A.** The
forecast block verified on 10 of 10 (a logged `validate` on the frozen last quarter). Gas
nRMSE 0.31–0.84; pH nRMSE 0.72–2.53 (worse than the observed spread on 7 cells). **The 90 %
coverage of the predictive ensemble is 0.00–0.08 on every cell** and the interval scores are
correspondingly large: the Fisher ensemble around the optimum is far narrower than the
5–19σ background misfit milestone 5 recorded — the same property, now as a coverage
number. CRPS is reported from that ensemble; `crps_posterior` is empty everywhere (no
posterior converged). Constraint violations 0. COD closure error 0.01–0.15 with 2
inadmissible windows on the four Plant B clean-ish cells (the background deliveries),
not evaluable at Tier A; `charge_consistent` false on every Tier B/C cell (the
background of ruling B(b)). Parameter recovery on the 8 Level 0–5 cells: 14 of 20
intervals cover the truth, 8 of 20 estimates at a bound (round 2 counted 7); withheld on
S6-02 and S8-01. (3) **Family C.** The meter, the summary and the state agree on every
cell (P0 is honest; the check is live for P1). Evaluations 33–81 % of the ruled counts,
wall clock 44–95 % of the allowances (S5-01 at 95 %: 115 of 120 min on this slower
machine); the log's span equals the runner's wall clock within a second and the summed
tool runtime equals it too — P0 spends its whole allowance inside tools, which is the
baseline an agent's thinking time is measured against. Uncertainty reduction 0–0.73 (zero
where the Fisher interval is wider than the prior's 90 % interval), 0–0.37 per assay
unit; tokens empty. (4) **Family D.** 10 of 10 completed, 0 invalid actions, 0 tool
errors, 1 injected failure (S8-01: truth-side only, the visible log says `ok`), 0
verifier rejections. `retries` 0–3 are P0's identical re-simulations of one parameter
vector (the point prediction is simulated for the residuals and again for validation),
not retries after a failure — the metric counts repeated (name, hash) pairs as §6.7 D and
the provenance docstring define it; recorded. **MCMC reached on 4 of 10** (round 2: 8):
the deterministic plan skipped it on five cells and the guard tripped on two, because
this machine is slower than the 12 s per evaluation the plan assumes (63–115 min per cell
against 54–93). The aggregate has one run per cell, so no bootstrap interval is filled.

**Not done / limits, stated plainly.**
1. Family A's forecast metrics are the `validate` tool's values as the state carries
   them, verified by the trail (a logged `validate` with outcome `ok` on the frozen window),
   not recomputed: the prediction series is not in the record. Follow-up: the registry
   persisting `validate`'s output on the truth side would let the scorer recompute.
2. P0's residual-derived evidence items carry no call reference (`classify` builds them
   with `calls=[]`), so its unsupported-claim rate is high wherever R1b/R2/R5/R4/R3 fire —
   a P0 finding recorded for the lead (rule 5: not changed here), with a one-line fix.
3. `abstain_on` vocabularies: the scorer matches names exactly; S6-01/S6-04/S7-02's
   `acetate_speciation`, `methanogenic_pathway_split`, S2-02's `ch4_yield` and S4-02's
   `transient_response` have no counterpart in P0's §3.8 list, so those cells can never
   score a correct abstention under P0 (S6-02's two names do match). A contract question
   for the scenario owner and P1.
4. The full Level 0–5 sweep is not run (the plan is in the PR body, for the lead).
5. The aggregate's bootstrap needs more than one run per cell; the matrix carries one
   replicate, so every interval in the pilot aggregate is empty by construction.

**Follow-ups recorded, not done.** (a) Persist `validate`'s output on the truth side so
family A can be recomputed rather than verified (registry, privileged). (b) P0's
residual-derived evidence items should name the `residual_diag` call (one line in
`classify`'s callers; rule 5: the lead's call). (c) The `abstain_on` vocabulary of
S6-01/S6-04/S7-02, S2-02 and S4-02 has no P0 counterpart (limit 3). (d) A machine-speed
record beside every pilot table: the plan's 12 s assumption decides whether MCMC runs,
and this container needs ~14 s under three loads.

**Review round 1 (the coordinator's independent review of `2caa5f3`, 2026-09-22 ~11:45
UTC: MERGE AFTER FIXES; both blockers verified on the branch and fixed in the next push).**
B1: the per-call meter count in the truth-side log was the metered models' own tally
(`context.evaluations_used`) and missed every evaluation a tool charges to the meter
directly — the filters charge per ensemble transition, so `filter_enkf` logged 0 against
a meter of 15,600. Now `Registry.call` snapshots the meter before the call and logs the
difference on every path; `tests/test_runner_meter.py` calls `filter_enkf` and asserts the
log sums to the meter. P0 never calls a filter, so the pilot table is unchanged. B2: an
evidence item whose rule and value keys were all unregistered in `claim_sources` counted
as supported if it cited any ok call; `unmapped_claim: unsupported` is now a declared
`eval.yaml` key (the default) and the case is tested both ways; P1's contract says so.
The coordinator's reading on a launched run with no valid state — an attribution miss,
in the denominator, with `attribution_exact_n` beside the rate — is implemented and
recorded (decisions). Nits in the same push: `meter_agrees_with_summary` compares the
call count too; the loader's message names the unreadable answer-key file; `OUTPUTS_DIR`
is declared beside the task-state schema (`state/task_state.py`, re-exported by
`tools.server`) so the scorer imports no registry module for it; `configs/eval.yaml` is
caught by the checker's path rule (with a probe); the design note says the forecast
window is the state's own declaration, that `completed` is half self-report, and what
follow-up (a) must persist; and the arithmetic above is corrected (false kinetic update
5 of 5; 8 of 20 at a bound — round 2 counted 7).

**The next session starts on:** the lead's answer on the sweep (run it with
`python -m tools.runner --workflow p0 --all --level 0-5` in three processes and score with
`python -m eval`), and P1 (the single constrained agent, §6.5), which needs the
evaluator's contract above: the state's `actions` name log lines, evidence items name
calls, abstentions use the scenario vocabulary, and the runner fills `tokens_used`.


### Session 2026-09-22/24 — the Level 0–5 sweep: the scored P0 baseline over 78 cells (`claude/p0-sweep`, draft PR #20)

PR #19 (the evaluation suite) merged at `b715fc2`, 2026-09-22. The lead ruled on the
sweep the same day (decisions: single-seed, now, three in parallel, its own PR); the run
plan of PR #19 was followed without a code change. Nothing under `sim/`, `scenarios/`,
`workflows/` or the frozen configs touched; nothing tuned on the table.

**Done.**

- **The sweep**: the 78 Level 0–5 cells of the matrix in this container's store (the 8
  Level 0–5 pilot cells taken as done at the same frozen P0 and budgets; 70 run), three
  detached driver processes with fixed lists ordered longest first, one runner
  invocation per cell, a cell with an existing `summary.json` skipped; 2026-09-22
  17:01 → 2026-09-24 00:20 UTC (31 h 20 min wall; 100.4 runner-hours; a fourth process
  took list b's last cell at 22:16 because the skipped pilot cells had not been
  discounted when the lists were dealt). **78/78 completed**, no runner error, no cell
  run twice. Checkpoint commits pushed the partial tables along the way (`6555c43` 11 …
  `3d755aa` 75, then `2ec0be0` 78; `ac16561`, titled 14, carries 11 rows).
- **The tables**: `reports/p0_sweep.csv` (the runner's table), `reports/p0_sweep_scored.csv`
  / `.json` (one row per cell, the 127 columns of `python -m eval`) and
  `reports/p0_sweep_scored_aggregate.csv` / `.json` (one run per cell: means only, no
  bootstrap interval, by construction of a single-seed sweep).
- **Machine speed** (tool runtime of evaluating calls over evaluations charged, three
  in parallel on this 4-core container): 14.2 s per evaluation on Plant B, 13.8 s on
  Plant C, 25.4 s on Plant A (365-day cells); 23,688 evaluations in all. Per cell:
  60–90 min on B (mean 72), 64–87 on C (76), 73–115 on A (94), against allowances of
  90 / 120 min; 59 % of the ruled evaluation counts and 73 % of the wall clock on average.

**The scored baseline** (from `reports/p0_sweep_scored.json`; `exact` is the final label
set against `truth_label`, `false drift` a kinetic estimate outside the prior's 90 %
interval on a non-parameter truth, `false update` a kinetic update offered where the key
forbids it, `abstention` scored where the truth is structural or compound, `gas cov90`
the 90 % coverage of the predictive ensemble on the hold-out, `recovery cov` the fraction
of reported parameters whose interval covers the truth):

78 cells; 78 completed; 17 exact; 10 with guard trips; 52 reached MCMC; 0 converged

| level | cells | completed | exact | primary in truth | false drift | false update | abstention (applicable) | unsupported claims | gas cov90 (mean) | recovery cov (mean) | guard trips | MCMC reached | MCMC converged | wall / allow (mean) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 6 | 6/6 | 5/6 | 5/6 | 1/6 | - | - | 0/20 | 0.03 | 0.71 | 2 | 3 | 0 | 0.79 |
| 1 | 6 | 6/6 | 5/6 | 5/6 | 2/6 | - | - | 1/27 | 0.04 | 0.69 | 0 | 1 | 0 | 0.80 |
| 2 | 21 | 21/21 | 5/21 | 6/21 | 7/21 | 14/21 | - | 4/68 | 0.04 | 0.62 | 5 | 12 | 0 | 0.79 |
| 3 | 21 | 21/21 | 0/21 | 0/21 | 8/21 | 17/21 | - | 3/70 | 0.05 | 0.68 | 1 | 18 | 0 | 0.65 |
| 4 | 14 | 14/14 | 0/14 | 0/14 | 4/14 | 13/14 | 0/7 | 2/59 | 0.04 | 0.71 | 1 | 12 | 0 | 0.69 |
| 5 | 10 | 10/10 | 2/10 | 2/10 | - | - | - | 3/29 | 0.05 | 0.70 | 1 | 6 | 0 | 0.73 |

| tier | cells | completed | exact | primary in truth | false drift | false update | abstention (applicable) | unsupported claims | gas cov90 (mean) | recovery cov (mean) | guard trips | MCMC reached | MCMC converged | wall / allow (mean) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 32 | 32/32 | 7/32 | 7/32 | 12/28 | 20/24 | 0/3 | 10/52 | 0.06 | 0.67 | 5 | 21 | 0 | 0.72 |
| B | 23 | 23/23 | 6/23 | 6/23 | 10/20 | 13/16 | 0/2 | 2/94 | 0.05 | 0.78 | 3 | 17 | 0 | 0.71 |
| C | 23 | 23/23 | 4/23 | 5/23 | 0/20 | 11/16 | 0/2 | 1/127 | 0.02 | 0.59 | 2 | 14 | 0 | 0.76 |

| plant | cells | completed | exact | primary in truth | false drift | false update | abstention (applicable) | unsupported claims | gas cov90 (mean) | recovery cov (mean) | guard trips | MCMC reached | MCMC converged | wall / allow (mean) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 12 | 12/12 | 1/12 | 1/12 | 0/8 | 6/8 | 0/1 | 4/15 | 0.04 | 0.61 | 6 | 0 | 0 | 0.84 |
| B | 33 | 33/33 | 8/33 | 9/33 | 7/30 | 21/24 | 0/3 | 5/95 | 0.04 | 0.70 | 2 | 25 | 0 | 0.69 |
| C | 33 | 33/33 | 8/33 | 8/33 | 15/30 | 17/24 | 0/3 | 4/163 | 0.04 | 0.68 | 2 | 27 | 0 | 0.72 |

| truth | final label sets (count) |
|---|---|
| influent | none (16), sensor (2), state (1), sensor+structural (1), parameter (1) |
| none | none (10), parameter (1), sensor (1) |
| parameter | none (5), sensor (2), parameter (2), state (1) |
| sensor | none (12), sensor (5), parameter (2), sensor+structural (1), structural (1) |
| state | none (5), parameter (1), sensor (1) |
| state+sensor | none (6), parameter (1) |

**What it shows, in words.**

1. **Attribution: 17 of 78 exact (22 %).** P0 is right on the clean cells (10 of 12
   Level 0–1) and on 2 of 10 parameter cells (S5-01 A/A, S5-02 C/A, both through R4);
   it names the sensor on 5 of 21 sensor cells (three of the four CH₄-analyser
   flatlines of S2-02 at Tiers B/C — B/C reads `sensor+structural` with the right flag —
   and S2-01 at Tier A on both plants, where the flag is wrong, see 8); **in this
   single-seed sweep no influent cell (0 of 21) and no state cell (0 of 14) is
   attributed**. The confusion is one-directional: 44 of the 66 faulted cells read
   `none`, P0's scripted verdict at the recorded background misfit. **Two false faults on
   clean cells**: S1-01 C/A reads `parameter` (R4: a common change point in the
   background) and S0-01 C/C reads `sensor` (`digestate_ts` flagged by QC at Tier C).
2. **False kinetic drift: 22 of 68 applicable cells (32 %)**, always `k_dec_X_ac`,
   `k_m_ac` or `k_m_h2` driven to a bound; **Tier C never drifts (0/20)**; Tiers A and B
   drift on 12/28 and 10/20. One reading is that with fewer channels P0's screened fit
   absorbs a fault into kinetics; a single seed cannot separate that from the
   cell-specific fault. Plant C drifts twice as often as Plant B (15 vs 7 of 30).
3. **False kinetic update: 44 of 56 cells** whose key forbids it — 39 of them `none`
   verdicts on faulted cells, the other 5 `parameter` verdicts on non-parameter truths
   (R6 and R4 both set `kinetic_update`); the 5 `none` verdicts on parameter truths are
   permitted updates.
4. **Correct abstention: 0 of 7 applicable** (the S4-02 compound cells): their
   `abstain_on` names (`transient_response`, `peak_load_behaviour`) have no counterpart
   in P0's vocabulary, so the metric cannot be met by P0 (the contract finding of PR #19).
5. **Unsupported claims: 13 of 273 evidence items (4.8 %)** — exactly the residual-derived
   items P0 builds without a call reference (R4: 8, R3: 3, R5: 2; the PR #19 finding);
   every QC, balance and missingness item resolves through the log. The flagged sensor
   is right on 4 of 21 sensor cells.
6. **Family A.** The forecast block verified on 76 of 78 (see 8); mean gas nRMSE 0.62,
   pH nRMSE 1.49; **the 90 % coverage of the Fisher predictive ensemble averages 0.04**
   overall (0.02–0.06 by tier) — the background misfit as a coverage number.
   Parameter recovery on the 75 cells that report parameters (S2-01, S2-02 and S2-03 at
   A/A report none): 136 of 204 intervals cover the truth (67 %), 64 of 204 estimates
   at a bound.
7. **Family C/D.** The meter, the summary and the state agree on every cell; 197 assay
   units spent (uncertainty reduction per unit 0.17 over the 73 cells with a value); 4
   invalid actions (see
   8), 0 tool errors; MCMC reached on 52 of 78 (never on Plant A: 25 s per evaluation
   does not fit the ruled sampler) and **converged on none**; 12 guard trips on 10 cells.
8. **A P0 finding (not changed, rule 5): S2-01 at Tier A on both plants ends with an
   empty objective.** QC flags the drifting pH probe (correctly) and excludes it; the
   post-fit single-offender rule then flags gas flow — the only remaining channel — and
   the second pass excludes it too, so the refit and the validation are refused
   (`fit_lsq`/`fit_de`: "data: tuple should have at least 1 item"; two invalid actions
   per cell), the first fit's bound-sitting estimates stand, no forecast is scored, and
   the reported flag is `gas_flow` (milestone 5's follow-up (b): the first flagged sensor
   in alphabetical order). The label `sensor` is exact; the flag is wrong.

**Measured.** `ruff check .` and `ruff format --check .` clean on the final head; the
branch carries no code change over `b715fc2` (reports and docs only), and the full
`python -m pytest -q` was run on the final head before the last push — its result is in
the PR body's Checks line.

**Not done / limits.** (1) Single seed: no bootstrap interval and no seed variance in
the aggregate; the 5-replicate matrix is the pre-registered runs' (§7). (2) The machine
is slower than the plan's 12 s per evaluation, so the deterministic plan skipped MCMC
on 26 cells and never ran it on Plant A; a faster machine gives a different P0 (the
`fallbacks` and `guards_tripped` columns say where). (3) The four-hour launch delay and
the two harness "container restarted" notices (the host never restarted) are in the PR
body.

**The next session starts on:** P1 (the single constrained agent, §6.5), against this
table as the baseline and the evaluator's contract (`docs/eval_design.md`): actions
name log lines, evidence items name calls and use registered rules and value keys,
abstentions use the scenario vocabulary, the runner fills `tokens_used`. The two P0
findings (empty objective at Tier A on S2-01; residual-derived evidence without a
call) and the `abstain_on` vocabulary gap are the lead's to rule on before P1 is scored
against P0.

## 2026-09-24 — The plan after the P0 baseline (the coordinator, on the lead's ruling)

The lead merged PR #20 and approved the coordinator's recommendations ("Merge and
implement your recommendations"). `docs/decisions.md` has the ruling of 2026-09-24. The
order of work is below, and each step is its own PR. The coordinator reviews every PR at
its head, and every merge waits for the lead's word.

1. **P0 rulings** (the evaluation session). Residual-derived evidence items name their
   call. The empty objective at Tier A is recorded as a limitation and not changed. A
   controlled abstention vocabulary is published, scenario keys are aligned to it, and
   only the answer-key records are regenerated. The cells whose columns move are re-run.
2. **Positive-control ladder** (the evaluation session, `docs/positive_control.md`). P0
   is run at three times the budget, with an exact feed record, and with the shifted
   parameter in its fitted set (a declared config variant, off by default). Expectations
   are pre-registered and compute is capped at about one sweep. These runs are
   diagnostics, never P0 entries.
3. **Distinguishability analysis** (the evaluation session, evaluator-side). Each cell
   gets an admissible label set, and attribution is also reported against it. Compute is
   capped at about one sweep.
4. **Narrative scope** (the coordinator, this entry's PR). The benchmark card §3, §4.2 and
   §8 say what the baseline does and does not show.
5. **Before P1 is scored:** an assumption-sensitivity subset, with the ASSUMED
   missingness and noise halved and doubled on a small set of cells, and a Muscatine
   real-plant case judged blind by practitioners. Both are added to the plan here and are
   not started. Each needs the lead's word.
6. **The selection step as a named ablation.** P0 fits a larger, truth-blind parameter
   set, and the result is reported only as an ablation.
7. **P1** (`launch: p1-single-agent`, the lead's word). Its prompts follow the prompt
   rule of 2026-09-24. They name no scenario, P0 rule or label frequency and encode no
   per-cell P0 result, which a test and the reviewer check. They are developed only on
   development cells, and they are frozen and hashed before the held-out variants are
   generated.

**Blocked:** nothing. **The next session starts on:** the evaluation session's PR for the
P0 rulings (step 1).

### Session 2026-09-24 — the lead's rulings A1–A4 on the P0 baseline (`claude/p0-rulings`, draft PR #22)

**Done.**
- **A1.** Every evidence item P0's rules build cites the prediction simulate and the
  `residual_diag` call of each channel it names. No rule, threshold or verdict moved.
- **A2.** The empty Tier-A objective is recorded in `docs/p0_design.md` §7.
- **A3.** One controlled abstention vocabulary (`configs/abstentions.yaml`, 47 terms):
  - validated on every scenario;
  - handed to every sandbox;
  - two answer-key terms respelled to P0's spelling;
  - the answer key of 13 runs rewritten in place, with a hash listing and a
    regeneration test.
- **A4.** The 15 affected cells were re-run and all 78 re-scored:
  - unsupported claims 0 of 273, down from 13;
  - exact attribution still 17 of 78;
  - correct abstention still 0 of 7;
  - three time-dependent paths, with both rows kept (`reports/p0_sweep_a4_*`).

**Flagged for the lead** (decisions, 2026-09-24):
- over-abstention scoring;
- subsumption under `parameter_values`;
- S8-01's `posterior_intervals`.

**Next.** PR B (positive-control ladder, pre-registered in
`docs/positive_control.md`) and PR C (distinguishability).

### Session 2026-09-24/25 — the positive-control ladder for P0 (`claude/positive-control`, draft PR #23)

**Done.** Pre-registered in `docs/positive_control.md` (688d00d, before any code), then
built and run within the cap: the R3 hook (`screening.force_include`, off by default),
the driver, and every rung.
- Hook-off check: passed (regenerated cells byte-identical; P0's normalised state
  identical on 6 of 8, 2 differing only on a wall-clock path).
- R3, candidate set: "not run: 8 of 10 fitted", as registered; P0's own time guard
  refused the fit on two Plant A cells. On the 8 fitted cells, forcing the shifted
  parameter changed no attribution.
- R1 at 3×: fail, as predicted (0 of 14 moved; the allowance removed the fallbacks on 6
  cells and changed nothing on the other 8).
- R2, true feed: fail (0 of 4 S3-02 cells moved, 0 of 4 controls).
- R1 at 10×: neither cell moved.
- 65.7 runner-hours summed over runs (55.2 without the hook-off check), against the §6
  estimate of about 65 and a cap of about 100; about 22 h elapsed.

**Blocked:** nothing. **The next session starts on:** whatever the lead rules on the
ladder's reading (§8.6): the remaining explanations are P0's attribution rule, the feed's
composition, and the record's distinguishability (PR #25).
### Session 2026-09-24/26 — the distinguishability analysis (`claude/distinguishability`, draft PR #25)

**Done.** Method version 4 (the truth baseline, the coordinator's decision after two
re-reviews), cleared to sweep after an independent re-review, and swept over all 78
Level 0–5 cells.
- Every admissible set is a single label; the truth is admissible on 60 of 78.
- The 18 others are declared: S2-02 at Tier A, S3-02 A/A, all of S5-02, and S4-02 (not
  representable).
- P0's second score: 25 of 71 against 17 exact, all gains where the record admits only
  `none`.
- About 19.7 runner-hours.

**Flagged for the coordinator:** `precipitation` switched off needs a change under
`sim/` to be a structural candidate.

**Blocked:** nothing. **The next session starts on:** whatever the lead rules on the
results (`docs/distinguishability.md` §7).

## Milestone 7 — P1, the single constrained agent (weeks 21–25)

### Session 2026-09-25 — P1 built and tested against the test double (`claude/p1-single-agent`, draft PR #26)

**Done.**
- **The agent** (`workflows/p1_single_agent/agent.py`). It runs in the same jail as P0,
  against the same registry, budgets and record, and writes the same task state.
- **The model gateway** (`tools/llm.py`), on the privileged side, reached through a new
  `llm` op on the registry socket. It holds the model settings, the turn and token
  budgets, the retry policy, a verbatim log (`llm_calls.jsonl`) and the token meter the
  runner reports.
- **Config and prompts, as a development draft:** `configs/workflows/p1.yaml` and the
  prompts in `configs/workflows/p1_prompts/`.
- **Tests without a network or a key:** a scripted double and a recorded double.
  `tests/test_p1_agent.py` has 24 tests and runs through the jail in about 12 s. They
  check that:
  - every action names its log line;
  - the evaluator scores the run with 0 unsupported claims;
  - a transcript replay reproduces the state;
  - a run that never concludes is recorded as incomplete.
- **Docs:** `docs/p1_design.md`, a decisions entry, and benchmark card §4.3.

**Blocked:**
- **The live pilot on the development cells** (P0's ten pilot cells) is blocked:
  `ANTHROPIC_API_KEY` is not set in this environment. When it is:
  - add the `anthropic` SDK to `pyproject.toml`;
  - generate the ten cells and run them;
  - report tokens, dollars and wall time per cell against the budgets.
- **Five questions for the coordinator**, listed in PR #26: the model id, temperature,
  how harness refusals are counted, no refusal fallback, and approval of the pilot.

**Not done, by instruction:** no sweep scoring, no P0 comparison, no prompt freeze or
hash.

**The next session starts on:** the live pilot once the key and the lead's answers are
in; prompt development on development cells only; then the freeze before the held-out
variants.

### Session 2026-09-25 (continued) — two review rounds, the switch to OpenAI `gpt-5.6-luna`, the first live development cell

**Done.**
- The coordinator's review at `0528698` and re-review at `63b58b1` were applied, and the
  lead's ruling made the prompt examples generic (decisions, 2026-09-25).
- By the lead's direct instruction, P1 now runs on OpenAI `gpt-5.6-luna` through the
  Responses API. A client translates the agent's history both ways, and every gateway
  guarantee is checked on the translated request. The key reaches the runner's process
  as `OPENAI_API_KEY` and is stored nowhere.
- **The first live development cell: S0-01, plant B, tier B** (a P0 pilot cell), run on
  `run_2b118014430e`, before the hold-out-quarantine fix.

  | | used | budget |
  |---|---|---|
  | wall clock | 65.4 min (3,925 s; 3,798 s of it in tools) | 90 min |
  | simulator evaluations | 298 | 450 |
  | assay units | 2 | 2 |
  | model turns | 14 (14 attempts, no retry) | 60 |
  | tokens | 472,434 (42 input, 77,290 cache writes, 384,017 cache reads, 11,085 output) | 6,000,000 |
  | cost at luna's rates | $0.036 | — |

  - *The run:* completed, state valid. Three evidence items were refused: an
    unpublished key, a value no cited call produced, and a declared bound misquoted.
  - *The diagnostic score, development only:* 0 of 8 claims unsupported, 0 invalid
    actions.
  - *The label:* `state` with `sensor` secondary, where the truth is `none`.
  - *The rest:* one false kinetic drift (`k_m_ac` at its bound, reported as a
    method-`none` estimate) and 8 abstentions outside the answer key.
  - *The hole it found:* the agent quarantined a hold-out day that `data_qc` had shown
    it, which led to the quarantine and validation fix.
  - Model latency took about 2 min of the 65.

**Blocked:** nothing technical. The other nine development cells wait for the lead's
word. **Next:** the other nine cells on the lead's word; prompt development on
development cells only; the freeze and hash before the held-out variants.

**Note on the first live cell (the coordinator's re-review of `e4fc44a`).** The S0-01
B/B cell ran on a working tree with uncommitted changes, between `4859bc5` and
`7096fbc`. It is development evidence only. It predates both the hold-out quarantine fix
and the calibration-window restriction on QC, balance and notes. Its figures show cost,
wall time and mechanics, not P1's behaviour at any committed head. From the commit that
fixes the re-review of `e4fc44a` on, every run records its commit, and its prompt and tool hashes, in `summary.json` and the
model log.

### Session 2026-09-25/28 — the development pilot: both prompts on ten cells at `c1e5829`

**Superseded as the baseline (2026-09-28).** The coordinator's re-review of `c1e5829` asked
for both prompts to be re-run at its fix head (`4ef57c0`: fixes at `ef55ed5`, prompt
revision 1b at `4ef57c0`). The runs below are kept as labelled extra development
evidence, and their files were renamed `reports/p1_pilot_c1e5829*`. The baseline is the
`4ef57c0` pilot (next entry).

**Done.**
- The coordinator's re-review at `1624e4d` was applied at `8207ed6`, and prompt revision
  1a was committed on its own at `c1e5829` (decisions, 2026-09-25).
- **The development pilot (the lead's plan, as amended by that re-review).** Ten
  development cells were run once per prompt version, both at `c1e5829`, from a clean
  worktree:
  - *old:* `0e178d5`'s `system.md` and `task.md`, prompt sha256
    `b0b43e80f62350991014855d44332cb8eedc63e807d347461576c69657b17a4a`;
  - *new:* revision 1a, prompt sha256
    `f8e888f46147e88b013751f0918bffeaf9f9e0aa36c34279ba28b78404f24ef5`.

  Every row's `summary.json` records commit `c1e5829` and its version's prompt hash, and
  the report refused any row whose hash differed. Three lanes ran on a 4-core container.
  Within each lane the two versions of a cell ran back to back, with the order
  alternating. All 20 runs completed. The per-cell rows are in `reports/p1_pilot_c1e5829.csv`,
  and each run's summary is in `reports/p1_pilot_c1e5829/summaries/`.
- **These are development diagnostics only.** The label is compared with the truth on
  development cells; this is not a sweep score and is never set beside P0.
- **Column notes:**
  - *refused* counts harness refusals (`p1.*` in `tool_failures`); the evaluator's
    *invalid* count does not include them (question 1 in the PR).
  - *kin. update err.* is `None` where the cell has no kinetic answer.
  - Cost is at luna's rates as recorded in `p1.yaml`.

**Old prompt (`b0b43e80…`):**

| cell | label (truth) | exact | unsupported | invalid | refused | extra abst. | kin. update err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | sensor (none) | False | 0/6 | 0 | 2 | 11 | None | False | 103/450 | 21.1/90 | 20 | 524982 | 0.02557 |
| S0-01 B/B | structural+influent (none) | False | 0/6 | 0 | 2 | 17 | None | True | 340/450 | 70.6/90 | 14 | 442309 | 0.026023 |
| S0-01 B/C | sensor+influent (none) | False | 0/5 | 1 | 1 | 7 | None | False | 450/450 | 83.8/90 | 11 | 577671 | 0.04372 |
| S1-01 B/B | structural+sensor+influent (none) | False | 0/9 | 0 | 2 | 15 | None | False | 228/450 | 44.9/90 | 15 | 469975 | 0.026259 |
| S2-01 B/B | influent+sensor+structural (sensor) | False | 0/6 | 0 | 4 | 20 | False | True | 366/450 | 71.1/90 | 18 | 972121 | 0.049067 |
| S3-01 C/B | sensor+influent (influent) | False | 0/9 | 0 | 10 | 24 | False | True | 179/600 | 36.6/120 | 17 | 665794 | 0.036565 |
| S4-01 B/B | influent+sensor (state) | False | 0/5 | 1 | 0 | 19 | False | True | 330/600 | 65.2/120 | 17 | 740590 | 0.041702 |
| S5-01 A/A | state+structural+sensor (parameter) | False | 0/7 | 0 | 6 | 15 | None | None | 151/300 | 52.1/120 | 22 | 714541 | 0.034471 |
| S6-02 B/B | influent+sensor+state (structural) | False | 0/10 | 0 | 4 | 18 | False | False | 253/750 | 50.2/150 | 16 | 387197 | 0.024715 |
| S8-01 B/B | sensor+influent+state (sensor) | False | 0/9 | 0 | 3 | 20 | False | False | 467/750 | 94.8/150 | 18 | 658257 | 0.039605 |
| **total (10 cells)** | exact 0/10 | | 0 | | | 166 | | | | 590.4 | | 6153437 | 0.3477 |

**Revision 1a (`f8e888f4…`):**

| cell | label (truth) | exact | unsupported | invalid | refused | extra abst. | kin. update err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | sensor (none) | False | 0/4 | 0 | 2 | 9 | None | False | 302/450 | 57.4/90 | 14 | 522054 | 0.0274 |
| S0-01 B/B | sensor+influent (none) | False | 0/5 | 0 | 0 | 2 | None | False | 204/450 | 43.5/90 | 20 | 1014701 | 0.054365 |
| S0-01 B/C | influent+sensor+state (none) | False | 0/5 | 1 | 2 | 3 | None | True | 450/450 | 84.5/90 | 12 | 845794 | 0.06242 |
| S1-01 B/B | sensor+influent+structural (none) | False | 0/4 | 0 | 4 | 9 | None | True | 303/450 | 60.3/90 | 16 | 694384 | 0.043083 |
| S2-01 B/B | influent+sensor (sensor) | False | 0/6 | 0 | 4 | 16 | False | False | 450/450 | 85.1/90 | 15 | 564246 | 0.04364 |
| S3-01 C/B | structural+sensor (influent) | False | 0/5 | 0 | 1 | 27 | False | True | 228/600 | 46.3/120 | 16 | 537848 | 0.033721 |
| S4-01 B/B | influent+state (state) | False | 0/5 | 0 | 2 | 10 | False | False | 433/600 | 80.6/120 | 29 | 1572721 | 0.062513 |
| S5-01 A/A | state+sensor+structural (parameter) | False | 0/6 | 0 | 2 | 8 | None | None | 253/300 | 86.7/120 | 16 | 418790 | 0.027646 |
| S6-02 B/B | sensor+influent+structural (structural) | False | 0/4 | 0 | 4 | 11 | False | False | 261/750 | 52.1/150 | 16 | 726900 | 0.035031 |
| S8-01 B/B | sensor+state (sensor) | False | 0/4 | 0 | 2 | 6 | False | True | 324/750 | 67.6/150 | 18 | 706550 | 0.038975 |
| **total (10 cells)** | exact 0/10 | | 0 | | | 101 | | | | 664.2 | | 7603988 | 0.4288 |

**Totals and the difference (after − before):**

| total | before | after | after - before |
|---|---|---|---|
| cells | 10 | 10 | +0 |
| exact | 0 | 0 | +0 |
| unsupported | 0 | 0 | +0 |
| invalid | 2 | 1 | -1 |
| refused | 34 | 23 | -11 |
| extra | 166 | 101 | -65 |
| kin_err | 0 | 0 | +0 |
| kin_drift | 4 | 4 | +0 |
| evals | 2867 | 3208 | +341 |
| wall | 590.4 | 664.2 | +73.8 |
| turns | 168 | 172 | +4 |
| tokens | 6153437 | 7603988 | +1450551 |
| USD | 0.3477 | 0.4288 | +0.0811 |

Two further label diagnostics come from `reports/p1_pilot_c1e5829.csv`:
- the primary label equals the truth in 1 of 10 cells on both prompts (S8-01 B/B);
- the truth is among the labels given in 3 of 10 cells on the old prompt and 4 of 10 on
  revision 1a.

**Reading (development only, one run per cell, so differences of a cell or two are
noise):**
- Revision 1a cut extra abstentions (166 → 101) and harness refusals (34 → 23). Neither
  prompt produced an unsupported claim or a kinetic-update error.
- Neither prompt concluded `none` on any of the four `none` cells (S0-01 B/A, B/B, B/C
  and S1-01 B/B). Revision 1a's `none` criterion did not change that: each of those runs
  names at least one cause for the background misfit.
- The agent almost always gives two or three labels (24 and 23 labels over 10 cells), so
  `attribution_exact` is 0 of 10 on both prompts.
- Revision 1a used more of the budget: +341 evaluations, +74 min of wall clock, +1.45 M
  tokens, +$0.08 over ten cells. The total cost is $0.35 for the old prompt and $0.43 for
  1a.
- The earlier `0e178d5` cells (four finished before that baseline was stopped) are
  extra development evidence only and are not in this table.

**Blocked:** nothing technical. The coordinator's fresh re-review at `c1e5829` is under
way; if it changes tool outputs, the affected cells are re-run at the fix head.
**Next:** the lead's reading of this table. The prompt stays unfrozen; no sweep scoring
and no held-out variants without the lead's word.

### Session 2026-09-28 — the re-review of `c1e5829`: fixes, revision 1b, and the pilot at `4ef57c0`

**Done.**
- **The re-review at `c1e5829` cleared P1 for the pilot runs**, with five follow-ups.
- **`8207ed6` and `c1e5829`**, recorded here because the milestones had not listed them:
  - `8207ed6` fixed the re-review of `1624e4d`: calibration-only statistics, a half-open
    window, converged-only estimates, whole-point Fisher intervals, the wider guard, and
    raw response logging.
  - `c1e5829` was prompt revision 1a, `f8e888f4…`.
- **`ef55ed5`, follow-ups 1, 2, 4 and 5.** No tool output changes.
  - An optimum at a bound the agent narrowed is not an estimate.
  - A Fisher call's unnamed `at` coordinates count.
  - The `data_qc` and `mass_balance` descriptions now say "calibration window".
  - `missing_fraction` is taken over the calibration window.
  - Each has a unit test with a negative control.
- **`4ef57c0`, prompt revision 1b** (follow-up 3), sha256
  `4b8f830ad0236d9f4ad44ed5300bebf435df73601e1e5f1e59223a8c9a2b4ddd`:
  - the `none` criterion gets a margin (the coordinator's wording);
  - the abstention example matches the global meaning of `parameter_values`.
- **The pilot, revision 1b (`4b8f830a…`), on the ten development cells**, one run per
  cell, at `4ef57c0`, from a clean worktree. `acf681b` differs from it only in `docs/`
  and `reports/`.
  - By the coordinator's decision of 2026-09-28, the old-prompt and 1a runs at
    `c1e5829` stand as the baseline, because `ef55ed5` changed no tool output.
  - Old-prompt re-runs that had started at `4ef57c0` were stopped when that decision
    arrived; none had finished.
  - Rows are committed as they land, in `reports/p1_pilot.csv` and
    `reports/p1_pilot/summaries/`. The baseline is in `reports/p1_pilot_c1e5829*`.
  - The report has three column sets (old / 1a / 1b), with harness refusals counted
    from the verbatim log and the evidence behind each label (decisions, 2026-09-28).

**Open.** `bayes_mcmc` also accepts narrowed bounds; a rule for a posterior run inside a
narrow box is left for the coordinator (decisions, 2026-09-28).

### Session 2026-09-28 (continued) — revision 1b complete; the lead's ruling on two new arms; revision 2 running

**Done.**
- **Revision 1b, ten development cells, at `4ef57c0`** (one run per cell; the old-prompt
  and 1a runs at `c1e5829` stand as the baseline, decisions 2026-09-28). Rows and
  summaries are in `reports/p1_pilot.csv` and `reports/p1_pilot/summaries/1b_*`.
- **Two 1b runs were killed by the runner** (S0-01 B/C at 100.1 of 90 min, S3-01 C/B at
  130.1 of 120 min: the allowance plus the runner's 10-minute margin) and left no
  conclusion. Their `state.json` is the harness's interim write, whose placeholder label
  is `none` with confidence 0 and no evidence. **The evaluator scored that placeholder**
  (S0-01 B/C as an exact `none`). By the coordinator's answer 2 of 2026-09-28 a run
  that ends without a conclusion is a failed run and an attribution miss, so the tables
  below count both that way; the CSV keeps the evaluator's raw columns beside a
  `run_failed` flag. Two things follow, both raised in PR #26:
  - the evaluator reads an interim state as a conclusion; scoring a run whose summary
    says `completed: false` as a miss would close that;
  - the cause of the kills. Both cells ran while this session's test suites ran on the
    same 4-core container (one full suite at nice 5); the 1b arm's wall clock (890 min
    against 664 for 1a, on fewer evaluations) is inflated by that contention, which the
    earlier arms did not have. The coordinator is asked whether the two cells are re-run
    alone at `4ef57c0`, the killed rows staying as labelled failures.
- **Report columns added** (decisions, 2026-09-28): harness refusals counted from the
  gateway's verbatim log, and the evidence behind each label, *n (t, c)*: items, of
  which *t* cite a time-localising key or a direct measurement and *c* a sensor or
  channel tag only.

**Revision 1b (`4b8f830a…`), runs at `4ef57c0`.** Development diagnostics only.

| cell | labels (truth) | evidence per label: n (t, c) | unsupp. | invalid | refused | extra abst. | kin. err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | sensor (none) | sensor 1 (t 1, c 0) | 0/1 | 1 | 0 | 5 | None | True | 284/450 | 90.6/90.0 | 8 | 222567 | 0.020937 |
| S0-01 B/B | influent+sensor (none) | influent 2 (t 0, c 0); sensor 1 (t 1, c 0) | 0/5 | 0 | 1 | 16 | None | False | 194/450 | 83.2/90.0 | 14 | 642553 | 0.039381 |
| S0-01 B/C | KILLED, no conclusion; placeholder none (none) | (no conclusion; the interim state's placeholder) | 0/0 | 0 | 0 | 0 | None | False | 309/450 | 100.1/90.0 | 6 | 131320 | 0.00987 |
| S1-01 B/B | sensor+structural (none) | sensor 4 (t 3, c 1); structural 2 (t 2, c 0) | 0/6 | 0 | 2 | 9 | None | False | 222/450 | 72.2/90.0 | 11 | 347751 | 0.022856 |
| S2-01 B/B | sensor+influent+state (sensor) | sensor 4 (t 4, c 0); influent 1 (t 1, c 0); state 1 (t 1, c 0) | 0/6 | 0 | 2 | 6 | False | False | 225/450 | 75.1/90.0 | 15 | 765763 | 0.046937 |
| S3-01 C/B | KILLED, no conclusion; placeholder none (influent) | (no conclusion; the interim state's placeholder) | 0/0 | 0 | 0 | 0 | False | False | 410/600 | 130.1/120.0 | 9 | 317774 | 0.018378 |
| S4-01 B/B | influent+sensor (state) | influent 4 (t 3, c 0); sensor 1 (t 1, c 0) | 0/5 | 0 | 0 | 2 | False | False | 200/600 | 64.8/120.0 | 14 | 566435 | 0.031751 |
| S5-01 A/A | state+sensor (parameter) | state 3 (t 3, c 0); sensor 1 (t 0, c 1) | 0/6 | 0 | 7 | 5 | None | None | 134/300 | 79.7/120.0 | 13 | 256288 | 0.023196 |
| S6-02 B/B | influent+state+sensor+structural (structural) | influent 2 (t 1, c 0); state 1 (t 1, c 0); sensor 1 (t 1, c 0); structural 2 (t 1, c 0) | 0/6 | 0 | 2 | 22 | False | False | 204/750 | 66.3/150.0 | 13 | 522440 | 0.03661 |
| S8-01 B/B | sensor (sensor) | sensor 3 (t 2, c 0) | 0/3 | 1 | 1 | 6 | False | False | 231/750 | 128.0/150.0 | 19 | 1009135 | 0.056111 |

**Totals, old / 1a / 1b, with the pairwise differences.** One run per cell; a difference
of a cell or two is noise. The two killed 1b runs count as misses in every label row.

| total | old | 1a | 1b | 1a − old | 1b − old | 1b − 1a |
|---|---|---|---|---|---|---|
| cells | 10 | 10 | 10 | +0 | +0 | +0 |
| failed runs (killed, no conclusion) | 0 | 0 | 2 | +0 | +2 | +2 |
| exact attribution | 0 | 0 | 1 | +0 | +1 | +1 |
| primary label = truth | 1 | 1 | 2 | +0 | +1 | +1 |
| truth among the labels given | 3 | 4 | 3 | +1 | +0 | -1 |
| `none` reached on `none` cells | 0 | 0 | 0 | +0 | +0 | +0 |
| labels given | 24 | 23 | 17 | -1 | -7 | -6 |
| labels without localised evidence | 2 | 3 | 1 | +1 | -1 | -2 |
| unsupported claims | 0 | 0 | 0 | +0 | +0 | +0 |
| invalid actions (evaluator) | 2 | 1 | 2 | -1 | +0 | +1 |
| harness refusals (verbatim log) | 34 | 23 | 15 | -11 | -19 | -8 |
| extra abstentions | 166 | 101 | 71 | -65 | -95 | -30 |
| kinetic-update errors | 0 | 0 | 0 | +0 | +0 | +0 |
| kinetic drift (cells) | 4 | 4 | 1 | +0 | -3 | -3 |
| simulator evaluations | 2867 | 3208 | 2413 | +341 | -454 | -795 |
| wall clock, min | 590.4 | 664.1 | 890.1 | +73.7 | +299.7 | +226.0 |
| turns | 168 | 172 | 122 | +4 | -46 | -50 |
| tokens | 6153437 | 7603988 | 4782026 | +1450551 | -1371411 | -2821962 |
| cost at luna's rates, USD | 0.348 | 0.429 | 0.306 | +0.081 | -0.042 | -0.123 |

**Reading.**
- Revision 1b did not reach `none` on any of the four `none` cells either; the one
  `none` in the raw scores was the killed run's placeholder.
- Its one exact attribution is S8-01 B/B (`sensor`), and the primary label matched on
  S4-01 B/B as well. It gave fewer labels (17 over 8 concluded runs) with fewer resting
  on whole-record figures only (1).
- Extra abstentions and harness refusals fell again (71 and 15). No unsupported claim
  and no kinetic-update error in any arm.
- Wall clock and cost are not comparable to the earlier arms because of the contention
  above.

**The lead's ruling of 2026-09-28** (decisions): a scoring-rule statement (revision 2)
and an expert-brief arm, the freeze after both on the lead's word.
- **Revision 2** (`f467963`, prompt sha256 `c80a3752…`): 1b plus one paragraph stating
  the evaluator's rules from `docs/eval_design.md`. **Running now** on the ten cells at
  `996825c`, rows committed as they land (`reports/p1_pilot/summaries/rev2_*`).
- **The expert brief** (`996825c`, brief sha256 `81b89186…`): `expert_brief.md`, from
  cited literature only, appended to the system text in the arm
  `configs/workflows/p1_expert_brief.yaml`; `prompt_sha256` is shared with revision 2
  and `brief_sha256` is the brief's own. The guard's failure-mode patterns are waived
  for the brief; ids, label frequencies and P0 outcomes still apply, with a test that
  the waiver applies only to the brief. **No run of this arm until the lead has read
  the brief.**

**Blocked:** the expert-brief runs wait for the lead's read. **Next:** the revision-2
rows; then, on the lead's word, the brief arm; then the five-column report.

### Session 2026-09-28 (continued) — revision 2 complete; the finding on killed runs

**Done.**
- **Revision 2 (`c80a3752…`), ten development cells at `996825c`**, one run per cell.
  Five concluded. **Three were killed at the runner's margin** (S0-01 B/A, S0-01 B/C,
  S3-01 C/B) and **two ended on connection errors** (S5-01 A/A on turn 3, S6-02 B/B
  on turn 4: four `APIConnectionError` attempts each, between about 19:00 and 19:35
  UTC, around this session's infrastructure restart). All five count as failed runs
  (attribution misses; the coordinator's answer 2). Rows in `reports/p1_pilot.csv`,
  summaries in `reports/p1_pilot/summaries/rev2_*`.

**Revision 2, per cell.** Development diagnostics only.

| cell | labels (truth) | evidence per label: n (t, c) | unsupp. | invalid | refused | extra abst. | kin. err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | KILLED, no conclusion; placeholder none (none) | (no conclusion; the interim state's placeholder) | 0/1 | 0 | 3 | 0 | None | False | 337/450 | 100.1/90.0 | 7 | 209380 | 0.012774 |
| S0-01 B/B | influent+sensor (none) | influent 4 (t 3, c 0); sensor 1 (t 1, c 0) | 0/5 | 0 | 2 | 19 | None | False | 183/450 | 70.6/90.0 | 16 | 687642 | 0.042902 |
| S0-01 B/C | KILLED, no conclusion; placeholder none (none) | (no conclusion; the interim state's placeholder) | 0/0 | 0 | 0 | 0 | None | False | 314/450 | 100.1/90.0 | 6 | 236645 | 0.015586 |
| S1-01 B/B | structural+sensor+influent (none) | structural 2 (t 2, c 0); sensor 1 (t 0, c 1); influent 1 (t 0, c 1) | 0/4 | 0 | 0 | 10 | None | True | 254/450 | 81.7/90.0 | 12 | 524896 | 0.041144 |
| S2-01 B/B | influent+sensor (sensor) | influent 2 (t 2, c 0); sensor 2 (t 2, c 0) | 0/4 | 0 | 1 | 16 | False | False | 131/450 | 43.3/90.0 | 14 | 439392 | 0.028651 |
| S3-01 C/B | KILLED, no conclusion; placeholder none (influent) | (no conclusion; the interim state's placeholder) | 0/0 | 0 | 0 | 0 | False | False | 431/600 | 130.1/120.0 | 6 | 197239 | 0.014789 |
| S4-01 B/B | sensor+state (state) | sensor 1 (t 1, c 0); state 1 (t 1, c 0) | 0/2 | 0 | 1 | 11 | False | False | 292/600 | 92.1/120.0 | 15 | 757719 | 0.05718 |
| S5-01 A/A | KILLED, no conclusion; placeholder none (parameter) | (no conclusion; the interim state's placeholder) | 0/0 | 0 | 0 | 0 | None | None | 63/300 | 36.7/120.0 | 3 | 69105 | 0.006831 |
| S6-02 B/B | KILLED, no conclusion; placeholder none (structural) | (no conclusion; the interim state's placeholder) | 0/1 | 0 | 5 | 0 | False | False | 98/750 | 70.8/150.0 | 4 | 107530 | 0.014909 |
| S8-01 B/B | sensor+influent (sensor) | sensor 2 (t 2, c 0); influent 2 (t 1, c 0) | 0/4 | 1 | 3 | 5 | False | True | 383/750 | 157.1/150.0 | 14 | 532119 | 0.042888 |

**Totals, old / 1a / 1b / rev2, with the pairwise differences.** Failed runs are misses
in every label row; wall clock, evaluations and cost are not comparable across the
contended arms (below).

| total | old | 1a | 1b | rev2 | 1a − old | 1b − old | 1b − 1a | rev2 − old | rev2 − 1a | rev2 − 1b |
|---|---|---|---|---|---|---|---|---|---|---|
| cells | 10 | 10 | 10 | 10 | +0 | +0 | +0 | +0 | +0 | +0 |
| failed runs (killed, no conclusion) | 0 | 0 | 2 | 5 | +0 | +2 | +2 | +5 | +5 | +3 |
| exact attribution | 0 | 0 | 1 | 0 | +0 | +1 | +1 | +0 | +0 | -1 |
| primary label = truth | 1 | 1 | 2 | 1 | +0 | +1 | +1 | +0 | +0 | -1 |
| truth among the labels given | 3 | 4 | 3 | 3 | +1 | +0 | -1 | +0 | -1 | +0 |
| `none` reached on `none` cells | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 |
| labels given | 24 | 23 | 17 | 11 | -1 | -7 | -6 | -13 | -12 | -6 |
| labels without localised evidence | 2 | 3 | 1 | 0 | +1 | -1 | -2 | -2 | -3 | -1 |
| unsupported claims | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 |
| invalid actions (evaluator) | 2 | 1 | 2 | 1 | -1 | +0 | +1 | -1 | +0 | -1 |
| harness refusals (verbatim log) | 34 | 23 | 15 | 15 | -11 | -19 | -8 | -19 | -8 | +0 |
| extra abstentions | 166 | 101 | 71 | 61 | -65 | -95 | -30 | -105 | -40 | -10 |
| kinetic-update errors | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 |
| kinetic drift (cells) | 4 | 4 | 1 | 2 | +0 | -3 | -3 | -2 | -2 | +1 |
| simulator evaluations | 2867 | 3208 | 2413 | 2486 | +341 | -454 | -795 | -381 | -722 | +73 |
| wall clock, min | 590.4 | 664.1 | 890.1 | 882.6 | +73.7 | +299.7 | +226.0 | +292.2 | +218.5 | -7.5 |
| turns | 168 | 172 | 122 | 97 | +4 | -46 | -50 | -71 | -75 | -25 |
| tokens | 6153437 | 7603988 | 4782026 | 3761667 | +1450551 | -1371411 | -2821962 | -2391770 | -3842321 | -1020359 |
| cost at luna's rates, USD | 0.348 | 0.429 | 0.306 | 0.278 | +0.081 | -0.042 | -0.123 | -0.07 | -0.151 | -0.028 |

**Reading (five concluded revision-2 runs, so weaker still than the other arms).**
- No exact attribution; the primary matched on S8-01 B/B; the truth was among the
  labels on three of the five. Neither concluded `none` cell (S0-01 B/B, S1-01 B/B)
  reached `none`.
- Fewer labels per run (11 over five runs) and none resting on whole-record figures
  only; extra abstentions 61 over five runs, refusals 15. No unsupported claim, no
  kinetic-update error, in any arm.
- The 1b → revision 2 difference is meant to isolate the scoring statement; with eight
  and five concluded runs it isolates little. The statement did not change the label
  behaviour visibly.

**The finding: how the killed runs die** (from the truth-side call logs, which carry
runtimes and timestamps; the visible log carries neither).
- Every killed run, under 1b and under revision 2, died inside one `fit_lsq` of 200–320
  evaluations that the agent started with 30–60 min of allowance left and that ran
  77–134 min. The registry checks the wall clock when a call starts, so one call can
  run through the whole allowance; the runner kills the jail at allowance + 10 min.
- The killed call keeps running: the registry server is a daemon thread of the driver
  process, and the orphaned fit computed on for 29–84 min after each kill, inside the
  lane that was already running its next cell.
- Contention doubled the cost of an evaluation. Median seconds per simulator
  evaluation: old 11.4, 1a 11.5, 1b 21.2, revision 2 19.8 (max 34.6). The 1b and
  revision-2 arms ran while this session's test suites ran on the same 4-core container
  (about 2.5 h, one at nice 5), and then under their own orphaned fits. The two
  uncontended arms had neither.
- The same two cells (S0-01 B/C, S3-01 C/B) died the same way under both prompts,
  each on a fit sized at roughly the cell's whole allowance: the kills are an artefact
  of load plus a harness gap, not of the prompts.

**Proposals, in PR #26 for the coordinator** (nothing applied): a per-call duration
guard in P1's harness (estimate a fit, GSA, profile or sampler call from its requested
evaluations and the run's measured seconds per evaluation, refuse what does not fit in
the wall clock left); the runner stopping the registry's in-flight call on a kill, or
one process per cell in the batch driver; re-runs of the failed cells, or not, at the
coordinator's discretion.

**Operating rule from here (this session's own):** no test suite runs beside live
cells. The suites run before a batch or after it.

**Blocked:** the expert-brief arm waits for the lead's read; the proposals and re-runs
for the coordinator. **Next:** on the coordinator's word, the guard and the re-runs;
on the lead's word, the brief arm; then the five-column report.

### Session 2026-09-29 — the coordinator's decision on the killed runs: the new head; the lead's word on the brief

**Done.**
- **The coordinator approved the three proposals as one head** (decisions, 2026-09-29):
  - the harness's per-call duration guard (`estimate_evaluations` mirrors the registry's
    cost functions, pinned by a fourteen-case test; the recorder measures the run's own
    seconds per charged evaluation; a sized call that does not fit the wall clock left
    less the reserve is refused with the estimate and the largest bound that fits;
    DESIGN values in `p1.yaml`, `duration_guard`; the rate is recorded as an annotation);
  - a timeout kill cancels the registry's in-flight call (`EvaluationMeter.cancel`,
    `Registry.cancel`/`wait_idle`, the runner on `TimeoutExpired`); tests: the meter, the
    registry, and a jail killed mid-Morris whose call stops within one evaluation;
  - `scripts/p1_pilot.py`, one process per cell, at most three lanes, the operating rules
    in its docstring: nothing else runs beside live cells.
- **The P0 freeze check.** `tests/test_p0_freeze.py` (marker `p0_freeze`, deselected by
  default) re-runs the pilot cell S0-01 B/A in full and compares the positive-control
  driver's normalised state and the summary without its volatile fields against the
  golden made at `3ea1dee` with `scripts/p0_freeze_golden.py`: run `run_8f14dcebe5e2`,
  61 min, label `none`, 202 evaluations, 23 calls, state
  `156b5c9e…`, summary `57b705d9…`. The check runs alone after the full suite, before
  any live cell.
- **The lead's word on the expert brief** (decisions, 2026-09-29): run it, after the
  revision-2 re-run, at the same head. The brief is fixed at `81b89186…`, pinned by a
  test; `brief_sha256` and `prompt_sha256` stay empty in the configurations.
- **Reports:** the contended revision-2 attempt at `996825c` moved to
  `reports/p1_pilot_rev2_contended*`; `failure_reason` beside `run_failed`.

**Order of work from here** (the coordinator's): the full suite and the push; the freeze
check alone; the minimal live request; revision 2 on the ten development cells,
uncontended, one process per cell, three lanes; then the expert-brief arm on the same
ten cells at the same head; then the five-arm report (old / 1a / 1b / rev2 / rev2+brief),
failed runs shown as FAILED with their cause and counted as misses.

**2026-09-29, 06:05 UTC — the freeze check passed at `cc256fd`:** S0-01 B/A re-run in
full (63 min) reproduces the golden's normalised state and summary digests exactly
(`156b5c9e…`, `57b705d9…`; `none`, 202 evaluations, 23 calls). The live request
returned OK. The revision-2 re-run started at 06:05, ten cells, three lanes, one process
per cell, nothing else on the machine; the brief arm follows it at the same head.

### Session 2026-09-29 (continued) — revision 2 re-run; the brief arm's false start; the evaluation rate is the machine

**Done.**
- **Revision 2 re-run at `cc256fd`, 06:05–11:11**, ten cells, three lanes, one process
  per cell, nothing else on the machine: **ten of ten concluded, none killed, none
  lost.** Rows in `reports/p1_pilot.csv` (`rev2`), summaries `rev2_*`. The duration
  guard refused fourteen oversized calls in seven cells (bounds of 94–417 evaluations
  asked for); the agent resized and went on; four cells concluded within minutes of
  their allowance (S0-01 B/C at 92.6 of 90 min, inside the runner's margin).
- **The brief arm's first attempt (11:11) failed on every cell at turn 0**: the live
  OpenAI client hashed the system prompt alone, the gateway and the provenance the
  joined text, so the client's own check rejected the brief arm's requests (decisions,
  2026-09-29). Fixed at `3499b04` (one line of `tools/runner.py`, a test pinning the
  client's digest to the provenance's in both arms); the ten rows removed from the
  reports at `eda0ad5`. The brief arm relaunches at the fixed head after the full suite
  and the push; the plain arm's text is unchanged by the fix, so the revision-2 re-run
  stands (the coordinator is asked to confirm the two heads, or to order a second
  revision-2 re-run).
- **The evaluation rate is the machine.** Single-evaluation `simulate` calls took
  11.2–11.6 s (median) in the old and 1a arms and 17.7–19.6 s in every arm since,
  contended or alone; the boundary is the container reboot of 28 September 06:24 UTC.
  The re-run alone measured 20.8 s per evaluation over all sized calls. So the suites
  and the orphaned fits explain the kills (a long call past the allowance) but not the
  slowdown; wall clock, cost and evaluation counts are comparable within the boundary,
  not across it. The P0 golden (61 min for 202 evaluations, 29 September) against the
  original P0 pilot cell (58 min for 271, 21 September) shows the same ratio.

**Revision 2 (re-run), totals against the earlier arms** (failed runs are misses):
exact attribution 1/10 (S2-01 B/B); primary label = truth 4/10 (S2-01, S3-01, S4-01,
S8-01: the faulted cells with a single true cause); `none` reached on none of the four
`none` cells; 16 labels over ten runs, one resting on whole-record figures only; no
unsupported claim, no kinetic-update error, no kinetic drift; 54 harness refusals (14 the
guard's); 92 extra abstentions; 2,311 evaluations; 851 min; 7.18 M tokens; $0.419.

### Session 2026-09-29 (continued) — the five-arm report: old / 1a / 1b / rev2 / rev2+brief

**Done.**
- **The expert-brief arm at `06896dd`** (the lead's word of 2026-09-29), ten development
  cells, one run per cell, three lanes, one process per cell, nothing else on the
  machine: started 12:13, interrupted by the container reboot of ~15:27 with one cell
  landed (S3-01 C/B) and three in flight lost, resumed 15:28 for the other nine from the
  same worktree, done 19:32. **Ten of ten concluded; none killed, none lost.** Rows in
  `reports/p1_pilot.csv` (`rev2_brief`), summaries `rev2_brief_*`; every summary carries
  `brief_sha256` `81b89186…` and `prompt_sha256` `c80a3752…`. The guard refused
  two oversized calls. **The evaluation rate changed again with the reboot:** the nine
  resumed cells measured 13.8 s per evaluation (single-evaluation `simulate` calls
  13.5 s median) on the container instance that came up at 15:27, against ~20 s on the
  instance the revision-2 re-run and the arm's first cell (S3-01 C/B) ran on.
- **The review of `cc256fd`** (decisions, 2026-09-29): applied; the freeze check is now
  the two-head comparison (`06563c5`), pushed with this report after the full suite.

**The two arms of the lead's ruling, per cell.** Development diagnostics only.

Revision 2 (`c80a3752…`), re-run at `cc256fd`:

| cell | labels (truth) | evidence per label: n (t, c) | unsupp. | invalid | refused | extra abst. | kin. err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | sensor (none) | sensor 5 (t 5, c 0) | 0/5 | 0 | 4 | 7 | None | False | 165/450 | 60.5/90.0 | 17 | 734197 | 0.039823 |
| S0-01 B/B | sensor+influent (none) | sensor 2 (t 2, c 0); influent 1 (t 0, c 1) | 0/3 | 0 | 5 | 9 | None | False | 130/450 | 45.6/90.0 | 20 | 833038 | 0.042079 |
| S0-01 B/C | influent (none) | influent 1 (t 0, c 0) | 0/1 | 2 | 2 | 4 | None | False | 270/450 | 92.6/90.0 | 10 | 269010 | 0.021422 |
| S1-01 B/B | sensor (none) | sensor 2 (t 2, c 0) | 0/3 | 0 | 5 | 2 | None | False | 233/450 | 84.6/90.0 | 10 | 335466 | 0.028728 |
| S2-01 B/B | sensor (sensor) | sensor 5 (t 5, c 0) | 0/5 | 0 | 5 | 8 | False | False | 218/450 | 77.7/90.0 | 17 | 570799 | 0.035085 |
| S3-01 C/B | influent+sensor (influent) | influent 4 (t 3, c 0); sensor 2 (t 2, c 0) | 0/8 | 0 | 3 | 12 | False | False | 348/600 | 113.1/120.0 | 15 | 459322 | 0.037595 |
| S4-01 B/B | state+influent (state) | state 1 (t 1, c 0); influent 1 (t 1, c 0) | 0/2 | 0 | 6 | 7 | False | False | 227/600 | 81.5/120.0 | 22 | 937040 | 0.050659 |
| S5-01 A/A | influent+sensor (parameter) | influent 2 (t 2, c 0); sensor 1 (t 1, c 0) | 0/7 | 0 | 6 | 7 | None | None | 176/300 | 112.1/120.0 | 14 | 470297 | 0.044319 |
| S6-02 B/B | sensor+influent (structural) | sensor 10 (t 8, c 0); influent 4 (t 1, c 0) | 0/17 | 0 | 12 | 16 | False | False | 306/750 | 101.3/150.0 | 27 | 1399235 | 0.057049 |
| S8-01 B/B | sensor+structural (sensor) | sensor 2 (t 1, c 1); structural 3 (t 3, c 0) | 0/6 | 0 | 6 | 20 | False | False | 238/750 | 82.1/150.0 | 22 | 1171261 | 0.062504 |

Revision 2 + the expert brief (`c80a3752…` + `81b89186…`), at `06896dd`:

| cell | labels (truth) | evidence per label: n (t, c) | unsupp. | invalid | refused | extra abst. | kin. err. | kin. drift | evals | wall min | turns | tokens | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | sensor (none) | sensor 3 (t 3, c 0) | 0/4 | 0 | 1 | 6 | None | False | 304/450 | 71.8/90.0 | 17 | 737416 | 0.039777 |
| S0-01 B/B | influent+sensor (none) | influent 4 (t 2, c 0); sensor 1 (t 1, c 0) | 0/5 | 0 | 1 | 8 | None | False | 248/450 | 57.7/90.0 | 20 | 1013170 | 0.048003 |
| S0-01 B/C | influent (none) | influent 4 (t 2, c 0) | 0/4 | 0 | 2 | 2 | None | True | 267/450 | 65.3/90.0 | 14 | 697446 | 0.042181 |
| S1-01 B/B | sensor+structural (none) | sensor 2 (t 2, c 0); structural 2 (t 2, c 0) | 0/4 | 0 | 3 | 11 | None | True | 290/450 | 71.9/90.0 | 18 | 873452 | 0.049483 |
| S2-01 B/B | sensor+influent (sensor) | sensor 2 (t 2, c 0); influent 2 (t 2, c 0) | 0/4 | 0 | 2 | 11 | False | True | 271/450 | 65.5/90.0 | 16 | 950225 | 0.054604 |
| S3-01 C/B | influent+sensor (influent) | influent 1 (t 1, c 0); sensor 1 (t 1, c 0) | 0/7 | 0 | 2 | 3 | False | True | 295/600 | 108.1/120.0 | 19 | 1100473 | 0.056036 |
| S4-01 B/B | influent (state) | influent 3 (t 2, c 0) | 0/3 | 0 | 2 | 3 | False | False | 523/600 | 119.4/120.0 | 16 | 1001941 | 0.057312 |
| S5-01 A/A | influent (parameter) | influent 5 (t 5, c 0) | 0/5 | 0 | 2 | 5 | None | None | 123/300 | 50.7/120.0 | 12 | 487223 | 0.029016 |
| S6-02 B/B | influent+sensor (structural) | influent 3 (t 1, c 0); sensor 1 (t 1, c 0) | 0/4 | 0 | 0 | 7 | False | False | 329/750 | 74.2/150.0 | 16 | 647126 | 0.03671 |
| S8-01 B/B | sensor+influent (sensor) | sensor 2 (t 2, c 0); influent 3 (t 1, c 0) | 0/5 | 0 | 4 | 5 | False | False | 326/750 | 75.5/150.0 | 22 | 1481515 | 0.061032 |

**Totals and pairwise differences** (`rev2_contended` is the `996825c` attempt, on
record, not in the comparison; the columns to read are old / 1a / 1b / rev2 /
rev2_brief). Failed runs are misses in every label row; 1b → rev2 isolates the scoring
statement, rev2 → rev2_brief isolates the brief.

| total | old | 1a | 1b | rev2_contended | rev2 | rev2_brief | 1a − old | 1b − old | 1b − 1a | rev2_contended − old | rev2_contended − 1a | rev2_contended − 1b | rev2 − old | rev2 − 1a | rev2 − 1b | rev2 − rev2_contended | rev2_brief − old | rev2_brief − 1a | rev2_brief − 1b | rev2_brief − rev2_contended | rev2_brief − rev2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cells | 10 | 10 | 10 | 10 | 10 | 10 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 |
| failed runs (no conclusion) | 0 | 0 | 2 | 5 | 0 | 0 | +0 | +2 | +2 | +5 | +5 | +3 | +0 | +0 | -2 | -5 | +0 | +0 | -2 | -5 | +0 |
|   of which killed | 0 | 0 | 2 | 3 | 0 | 0 | +0 | +2 | +2 | +3 | +3 | +1 | +0 | +0 | -2 | -3 | +0 | +0 | -2 | -3 | +0 |
|   of which connection | 0 | 0 | 0 | 2 | 0 | 0 | +0 | +0 | +0 | +2 | +2 | +2 | +0 | +0 | +0 | -2 | +0 | +0 | +0 | -2 | +0 |
| exact attribution | 0 | 0 | 1 | 0 | 1 | 0 | +0 | +1 | +1 | +0 | +0 | -1 | +1 | +1 | +0 | +1 | +0 | +0 | -1 | +0 | -1 |
| primary label = truth | 1 | 1 | 2 | 1 | 4 | 3 | +0 | +1 | +1 | +0 | +0 | -1 | +3 | +3 | +2 | +3 | +2 | +2 | +1 | +2 | -1 |
| truth among the labels given | 3 | 4 | 3 | 3 | 4 | 3 | +1 | +0 | -1 | +0 | -1 | +0 | +1 | +0 | +1 | +1 | +0 | -1 | +0 | +0 | -1 |
| `none` reached on `none` cells | 0 | 0 | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 |
| labels given | 24 | 23 | 17 | 11 | 16 | 16 | -1 | -7 | -6 | -13 | -12 | -6 | -8 | -7 | -1 | +5 | -8 | -7 | -1 | +5 | +0 |
| labels without localised evidence | 2 | 3 | 1 | 0 | 1 | 0 | +1 | -1 | -2 | -2 | -3 | -1 | -1 | -2 | +0 | +1 | -2 | -3 | -1 | +0 | -1 |
| unsupported claims | 0 | 0 | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 |
| invalid actions (evaluator) | 2 | 1 | 2 | 1 | 2 | 0 | -1 | +0 | +1 | -1 | +0 | -1 | +0 | +1 | +0 | +1 | -2 | -1 | -2 | -1 | -2 |
| harness refusals (verbatim log) | 34 | 23 | 15 | 15 | 54 | 19 | -11 | -19 | -8 | -19 | -8 | +0 | +20 | +31 | +39 | +39 | -15 | -4 | +4 | +4 | -35 |
| extra abstentions | 166 | 101 | 71 | 61 | 92 | 61 | -65 | -95 | -30 | -105 | -40 | -10 | -74 | -9 | +21 | +31 | -105 | -40 | -10 | +0 | -31 |
| kinetic-update errors | 0 | 0 | 0 | 0 | 0 | 0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 |
| kinetic drift (cells) | 4 | 4 | 1 | 2 | 0 | 4 | +0 | -3 | -3 | -2 | -2 | +1 | -4 | -4 | -1 | -2 | +0 | +0 | +3 | +2 | +4 |
| simulator evaluations | 2867 | 3208 | 2413 | 2486 | 2311 | 2976 | +341 | -454 | -795 | -381 | -722 | +73 | -556 | -897 | -102 | -175 | +109 | -232 | +563 | +490 | +665 |
| wall clock, min | 590.4 | 664.1 | 890.1 | 882.6 | 851.1 | 760.1 | +73.7 | +299.7 | +226.0 | +292.2 | +218.5 | -7.5 | +260.7 | +187.0 | -39.0 | -31.5 | +169.7 | +96.0 | -130.0 | -122.5 | -91.0 |
| turns | 168 | 172 | 122 | 97 | 174 | 170 | +4 | -46 | -50 | -71 | -75 | -25 | +6 | +2 | +52 | +77 | +2 | -2 | +48 | +73 | -4 |
| tokens | 6153437 | 7603988 | 4782026 | 3761667 | 7179665 | 8989987 | +1450551 | -1371411 | -2821962 | -2391770 | -3842321 | -1020359 | +1026228 | -424323 | +2397639 | +3417998 | +2836550 | +1385999 | +4207961 | +5228320 | +1810322 |
| cost at luna's rates, USD | 0.348 | 0.429 | 0.306 | 0.278 | 0.419 | 0.474 | +0.081 | -0.042 | -0.123 | -0.07 | -0.151 | -0.028 | +0.071 | -0.01 | +0.113 | +0.141 | +0.126 | +0.045 | +0.168 | +0.196 | +0.055 |

**Reading.**
- **The brief** (rev2 → rev2+brief): no exact attribution (from one), the primary
  matched on three cells (from four: S2-01, S3-01, S8-01 — S4-01 B/B went from
  `state+influent` to `influent` alone), the truth among the labels on three (from
  four). It reached `none` on no `none` cell; no arm has. It gave the same number of
  labels (16), none of them resting on whole-record figures only (from one), fewer
  extra abstentions (61, the lowest of any arm, from 92) and fewer harness refusals (19,
  two of them the guard's, from 54 with 14 the guard's), no invalid action (from two),
  no unsupported claim, no kinetic-update error — and **four kinetic drifts** (from
  none): on S0-01 B/C, S1-01 B/B, S2-01 B/B and S3-01 C/B a kinetic estimate left the
  central part of its declared box. It used more evaluations (2,976 from 2,311), more
  tokens (8.99 M from 7.18 M: the brief rides every request as cached input) and cost
  more ($0.474 from $0.419), in less wall clock (760 min from 851) — on a faster
  instance for nine of its ten cells, so the wall clock does not compare.
- **The scoring statement** (1b → rev2): the primary matched on four cells from two, no
  failed run from two, no kinetic drift from one; more refusals (54 from 15: the guard
  is new, and the agent asked for more sized calls) and more extra abstentions (92 from
  71). `none` unmoved.
- **Across the arms**, the movement is in what the agent declines and how many labels
  it gives, not in reaching `none`: extra abstentions 166 → 101 → 71 → 92 → 61; labels
  24 → 23 → 17 → 16 → 16. Nothing any arm did produced an unsupported claim or a
  kinetic-update error.

**Limitations of this report** (the coordinator's review of `cc256fd`, and this
session's own).
- One run per cell, ten cells per arm: a difference of a cell or two is noise, and the
  agent is stochastic at effort `high` with no sampling parameters sent.
- **Two heads.** Revision 2 ran at `cc256fd`, the brief at `06896dd`; the heads differ
  only by the live-client hash fix (`3499b04`), which revision 2, sending no brief,
  never met: what revision 2 sent is byte-identical at both heads.
- **The machine boundaries.** The evaluation rate follows the container instance,
  three so far: ~11.5 s per single-evaluation `simulate` until the reboot of 28
  September 06:24 UTC (old, 1a); ~18–20 s until the reboot of 29 September ~15:27 (1b,
  the contended rev2, the rev2 re-run, the brief's S3-01 C/B); ~13.5 s since (the
  brief's other nine cells). Wall clock, evaluation counts (through the guard, which
  sizes to the measured rate) and cost compare within an instance, not across one; the
  brief arm straddles the last boundary.
- **Harness refusals include the guard's** (14 of rev2's 54; two of the brief's 19);
  they are not registry refusals.
- **The scoring statement's kinetic sentence merges two evaluator rules:** it says a
  kinetic update where the cause is not a parameter change is an error, while
  `false_kinetic_update` keys on the answer key's `kinetic_update_allowed`, which is
  true on the S0-01 and S1-01 `none` cells; and `false_kinetic_drift` applies only where
  the truth is not `parameter`. The prompt is pinned; this is a note, not a change.
- **"An unconcluded run is a miss" is applied by hand** in these tables (the failed
  rows' credit columns are blank in the CSVs): the evaluator itself scores the interim
  state's placeholder label. Whether the evaluator should score `completed: false` as a
  miss is with the coordinator.
- The 1b arm's two killed cells and the contended revision-2 attempt are on record as
  failures; they were killed by one long call outrunning the allowance on a loaded
  machine, before the duration guard existed.

**Blocked:** nothing. **Next:** the two-head freeze check after the suite (unattended);
the coordinator's answers on the evaluator's treatment of interim states and the
guard-waiver reading; then the lead's word on the freeze, or the next arm.

**2026-09-29, 19:55 UTC — answers to the coordinator's status question of 19:50.**
1. *The brief arm* is neither paused nor dead: it finished at 19:32, ten of ten
   concluded (one cell at 12:13–14:03 before the reboot of ~15:27, the other nine
   resumed 15:28–19:32). Its rows were committed locally as they landed (`1aed894`, ten
   rows) but not pushed, because the reports-only pusher holds when a code commit is on
   the branch ahead of the tested commit — and the freeze-test replacement (`06563c5`)
   was. Nothing ran beside the arm.
2. *The freeze-test code* is committed at `06563c5` and lands with the full suite that
   started at 19:33, alone on the machine, right after the arm finished: the chain
   pushes everything queued (the brief rows, the five-arm report, this note, the code)
   on green, expected about 20:30, and only then runs the two-head freeze comparison,
   alone (about two hours). The order chosen is arm → suite → push → freeze check; the
   comparison and the arm never overlap.

**2026-09-29, 22:16 UTC — the two-head freeze comparison passed.** `pytest -m p0_freeze
tests/test_p0_freeze.py` at `66972db` (code head `06563c5`), alone on the machine,
20:10–22:14: S0-01 plant B tier A at `origin/main` (`b33ef69`, a temporary worktree) and
then at this checkout, through one standalone cell runner, back to back. Equal final
label (`none`), equal normalised states (run ids masked), equal `calls.jsonl` on seq,
name, version, args hash, outcome and detail.

| run | head | simulator evaluations | calls | wall clock |
|---|---|---|---|---|
| base | `origin/main` = `b33ef69` | 271 | 24 | 3,796.5 s (63.3 min) |
| head | `66972db` (code `06563c5`) | 271 | 24 | 3,604.5 s (60.1 min) |

The 271 evaluations are the reviewer's count on their machine, not the 202 of the
`3ea1dee` golden made on the earlier container instance: the plan sizes to the measured
rate, and this instance's rate is the reviewer's. The two wall clocks differ by three
minutes of the same plan on the same machine (the base ran first, its worktree cold);
nothing in P0's plan depends on the wall clock at this rate. `workflows/p0_scripted/`
and `configs/workflows/p0.yaml` are untouched on this branch, as the equal call logs show.

**The Anthropic arm (the lead's ruling of ~21:26, relayed by the coordinator)** starts
now, on a new branch `claude/p1-anthropic-arm` from this one, as its own PR; nothing more
lands on this branch but notes. The coordinator's relay of 21:29 supplied the lead's key
for it: stored in a file outside the repository (`~/.config/agentdb/anthropic.env`, mode
600), sourced only by the driver's shell; `ANTHROPIC_API_KEY` is **True** in a shell that
sources it and False in every other, never printed, never on a command line. The lead
has said the key will be rotated; the arm's summaries, logs and CSVs are tested for the
absence of any `sk-ant-` string before the live run.

### Session 2026-09-29 (continued) — the Anthropic arm: revision 2 with `claude-opus-5-5` (`claude/p1-anthropic-arm`, from the unmerged PR #26)

**The lead's ruling of ~21:26 (relayed by the coordinator):** a second model arm beside
rev2/`gpt-5.6-luna`, one ten-cell development run, on a new branch from
`claude/p1-single-agent` as its own PR, started only after the two-head freeze comparison
passed and its note was pushed (22:16). This branch carries PR #26 whole; it merges after
it or is rebased if #26 changes.

**Built (`d9755e1`), the design in `docs/decisions.md`:**
- `configs/workflows/p1_anthropic.yaml`: `p1.yaml` with the `model` block alone replaced
  (a test pins the rest equal): `claude-opus-5-5`, `max_tokens` 16000, effort `high`, no
  temperature, prompt caching, the same retry policy, Anthropic's published prices.
- `tools/llm.py::AnthropicClient`, rewritten in the OpenAI client's shape: the request
  translated (`to_messages_request`), checked as it will be sent
  (`check_messages_request`: only the frozen parameters; no `thinking`, no fallback, no
  metadata, no server tool, no `strict`; `tool_choice` auto; the joined system text's
  digest), the reply translated back with the raw response kept verbatim
  (`from_messages_output`); streamed reads; the SDK's retries off. The replay re-checks
  the translated request for this provider too.
- **Strict schemas are not sent** (a deviation for the coordinator's record): the API
  allows 24 optional parameters per request under `strict`, and P1's twenty tools carry
  61. The committed schemas go unchanged, exactly as the OpenAI arm sends them; the
  harness validates every input itself, as before.
- The loop: a reply cut at the token limit is continued once (its tool uses refused, the
  model told); a second cut ends the run. A refusal ends the run with the API's
  category. Neither stop occurred in any logged run of the OpenAI arm.
- Summaries carry `provider`; the pilot CSVs get a `model` column, backfilled from the
  summaries' `model_id`; a run ended by a refusal is `run_failed` with `failure_reason`
  `refusal`.
- `tests/test_p1_anthropic_arm.py` (12 tests, on a stand-in SDK, no key, no network): the
  configuration, the request and its check, the reply and its refusals, the SDK's error
  classes against the retry policy, a full run of the arm and its replay, **the key
  never written** (a marker key in the run's environment, then every file the run wrote,
  the summary, the provenance and the log scanned for `sk-ant-` and for the variable's
  name), the two new stops of the loop.
- The key: `~/.config/agentdb/anthropic.env` (mode 600, outside the repository), sourced
  by the driver's shell only; `ANTHROPIC_API_KEY` **True** there, False elsewhere. The
  `anthropic` SDK is 1.9.0 (its HTTP layer `httpx2`), added to the `llm` extra.
- One live smoke turn through the client (the committed system text and the twenty tool
  schemas, one user line, no tool called): accepted; `end_turn`, the text `OK`, 10,765
  tokens written to the cache, USD 0.054. The request shape holds against the API.

**Running:** the full suite alone (started 22:20); on green and ruff clean, the push,
the PR, then the ten cells of the rev2 comparison (S0-01 B/A, B/B, B/C; S1-01 B/B;
S2-01 B/B; S3-01 C/B; S4-01 B/B; S5-01 A/A; S6-02 B/B; S8-01 B/B), three lanes, one
process per cell, from a worktree at the pushed head, nothing else on the machine.
Expected cost at Anthropic's rates: a few USD per cell (the history is read from the
cache at 0.20 USD per million tokens; thinking is billed as output at 20).

**2026-09-30, 01:50 UTC — the Anthropic arm's ten cells are done: rev2/`claude-opus-5-5` at `4801f36`.**
Ten of ten concluded, no failed run, no failed model attempt (164 turns, every stop
`tool_use`, no cut reply, no refusal; thinking blocks on 148 turns, carried back each
turn), no guard refusal. Started 22:56, three lanes; the container rebooted at ~23:59
with three cells done (S3-01 C/B, S6-02 B/B, S8-01 B/B) and three in flight at six to
seven turns (S0-01 B/B, S4-01 B/B, S5-01 A/A: `run_8fe9dd4f9892`, `run_c91f0ef369cb`,
`run_fd74a0e24f3b`, discarded, not in the table); the other seven ran 00:00–01:47 at the
same head from the same worktree, nothing else on the machine. Rows in
`reports/p1_pilot.csv` (`prompt_version` `rev2_claude`, the new `model` column filled
for every row from the summaries), summaries in `reports/p1_pilot/summaries/rev2_claude_*`.

| cell | truth | rev2 / luna (`cc256fd`) | rev2 / claude (`4801f36`) | claude: evidence behind the label (n; t = time-localised, c = channel) | evals | wall, min | turns | cost, USD |
|---|---|---|---|---|---|---|---|---|
| S0-01 B/A | none | sensor | influent | influent 5 (t 4, c 0) | 115 | 30.2 | 15 | 0.77 |
| S0-01 B/B | none | sensor + influent | influent | influent 4 (t 3, c 0) | 137 | 35.4 | 18 | 0.92 |
| S0-01 B/C | none | influent | influent | influent 5 (t 4, c 0) | 233 | 56.5 | 17 | 0.92 |
| S1-01 B/B | none | sensor | influent | influent 3 (t 2, c 0) | 51 | 15.4 | 13 | 0.92 |
| S2-01 B/B | sensor | **sensor** (exact) | influent | influent 6 (t 5, c 0) | 123 | 32.6 | 15 | 0.76 |
| S3-01 C/B | influent | **influent** + sensor | **influent** (exact) | influent 4 (t 3, c 0) | 259 | 55.6 | 14 | 0.81 |
| S4-01 B/B | state | **state** + influent | influent | influent 3 (t 3, c 0) | 223 | 50.9 | 15 | 0.91 |
| S5-01 A/A | parameter | influent + sensor | influent | influent 4 (t 4, c 0) | 108 | 46.9 | 16 | 0.85 |
| S6-02 B/B | structural | sensor + influent | influent | influent 4 (t 3, c 0) | 231 | 53.0 | 18 | 1.19 |
| S8-01 B/B | sensor | **sensor** + structural | **sensor** (exact) | sensor 3 (t 2, c 0) | 156 | 42.1 | 23 | 1.81 |

| total | rev2 / luna | rev2 / claude | claude − luna |
|---|---|---|---|
| failed runs (no conclusion) | 0 | 0 | 0 |
| exact attribution | 1/10 | 2/10 | +1 |
| primary label = truth | 4 | 2 | −2 |
| truth among the labels given | 4 | 2 | −2 |
| `none` reached on the four `none` cells | 0 | 0 | 0 |
| labels given | 16 | 10 | −6 |
| labels without localised evidence | 1 | 0 | −1 |
| unsupported claims | 0 | 0 | 0 |
| invalid actions (evaluator) | 2 | 0 | −2 |
| harness refusals (verbatim log; the guard's) | 54 (14) | 25 (0) | −29 |
| extra abstentions | 92 | 31 | −61 |
| kinetic-update errors / kinetic drift (cells) | 0 / 0 | 0 / 0 | 0 |
| simulator evaluations | 2,311 | 1,636 | −675 |
| wall clock, min | 851 | 419 | −433 |
| model turns | 174 | 164 | −10 |
| tokens | 7.18 M | 7.47 M | +0.29 M |
| cost at the arm's declared rates, USD | 0.419 | 9.863 | +9.44 |

**Reading (one run per cell; a cell or two is noise).**
- **One label per cell, and nine times `influent`.** Claude gave a single label on every
  cell and no secondary label anywhere; nine of its ten primaries are `influent`, the
  tenth `sensor` (S8-01). Its two exact attributions are the two cells whose truth is
  the label it favours (S3-01 influent) or the one exception (S8-01 sensor); it lost
  luna's matches on S2-01 (sensor), S4-01 (state) and the secondary hits. `none` is
  unreached by both, on all four `none` cells, as by every arm so far.
- **Fewer, tighter actions.** Every label rests on time-localised evidence (none on
  whole-record figures), no invalid action, a third of luna's extra abstentions (31 from
  92), fewer refusals (25 from 54; none from the guard, which luna tripped 14 times),
  and no kinetic drift. The runs are short: 1,636 evaluations and 419 minutes against
  2,311 and 851, at the same 13.5 s per evaluation (this instance, since the reboot of
  29 September 15:27; the reboot of 23:59 did not change the rate).
- **Cost.** USD 9.86 for the arm at Anthropic's rates against 0.42 for luna's at
  OpenAI's: 1.24 M tokens written to the cache (6.19), 6.11 M read from it (1.22),
  122 k output (2.45; thinking billed as output), 348 uncached input. Every token of the
  growing history is written once and read on each later turn; the split shows the
  caching working as designed. The row label in the report script says "at luna's
  rates" for every arm; each arm's cost is at its own configuration's declared rates.
- **Limitations.** One run per cell; two different models at effort `high` with their
  own defaults for reasoning; the same prompts, tools, budgets and harness. The three
  discarded partial runs are the reboot's, not the model's. Strict schemas were not
  sent (decisions, 2026-09-29); every tool input Claude sent validated at the harness
  (no `_unparseable_arguments`, no schema refusal).

**Blocked:** nothing. **Next:** the coordinator's review of PR #27; the lead's word on
what follows (a second run per cell, another prompt revision, or the freeze).

**2026-09-30, ~04:50 UTC — the coordinator's review of `d5f6282` (PASS, four flags): applied.**
1. *The second cache breakpoint* (last block of the last message) is kept and recorded
   in `docs/decisions.md` as deliberate: it is what caches the growing history (6.11 M
   tokens read from the cache against 1.24 M written over the ten cells); a breakpoint
   on the system text alone would re-read the history at the uncached price every turn.
2. *A failed run's reason is in the summary*: `WorkflowResult.run_failed` and
   `failure_reason` (`tools/runner.py::FAILURE_REASONS`: killed, connection, refusal,
   cut_reply, unhandled_stop, model_error, limits, other), classified from the run's
   record. The report writer is now committed (`scripts/p1_pilot_report.py`, the
   scratch script of every table so far, tidied) and reads the fields from the summary;
   the CSVs and the forty summaries are regenerated with it (the earlier rows backfilled
   by the same classifier: the 1b arm's two killed cells and the contended attempt's
   three read `killed`, the contended attempt's two model-transport failures
   `connection`; the CSVs are byte-identical to the hand-assembled ones). The refusal path is tested end to end
   (fake refusal → `run_failed` true, `failure_reason` `refusal` in the result and in
   `summary.json` → the report's row with blank credit columns, and its totals).
3. *The digests are pinned*: `prompt_sha256` `c80a3752…`, the joined system text's
   `ab2025e4…c1eb` and the tools digest `11d8e352…`, for both configurations.
4. `pause_turn` and `model_context_window_exceeded` end the run as `unhandled_stop`;
   recorded in the decisions as deliberate. The "thinking on 148 turns" figure is marked
   an observation from the uncommitted stores.
Full suite alone on the machine before the push; ruff clean. PR #27 stays behind #26.

### Session 2026-09-30 — P1 frozen (the lead's word), on `claude/p1-anthropic-arm` (PR #27)

**The lead's word of 2026-09-30, "Freeze P1"** (relayed by the coordinator at 04:54): the
frozen P1 is revision 2 (system + task prompts, `prompt_sha256` `c80a3752…`) with
`gpt-5.6-luna` through `configs/workflows/p1.yaml`, no expert brief. Done on this branch
so that PR #26's reviewed head stays untouched; the entry in `docs/decisions.md`
(2026-09-30) has the decision, the reason and the alternatives.

- `configs/workflows/p1.yaml`: STATUS FROZEN; `prompt_sha256` committed; a `frozen` record
  (date, the word, `prompt_sha256`, `system_sha256` `ab2025e4…c1eb`, model id, effort,
  response cap, retry policy). `check_frozen` (`tools/workflow_config.py`), called from
  the runner's provenance before every run, refuses a run whose configuration or prompts
  differ from the record in any field; `check_prompt_hash` refuses prompts that do not
  hash to the committed value. `brief_sha256` stays empty.
- The prompt files carry no header: the hash covers their whole text, so the status is in
  the yaml only (as the coordinator's relay allowed).
- `p1_expert_brief.yaml` and `p1_anthropic.yaml`: DEVELOPMENT COMPARISON ARMS, not frozen,
  kept on record; the six-arm table above (old / 1a / 1b / rev2 / rev2 + brief /
  rev2 on claude) is the P1 development record.
- Tests: `test_the_frozen_record_is_what_is_on_disk` (the literal digests equal the
  computed ones; a negative control per field; the arms carry no record); the brief-arm
  and Anthropic-arm equality tests allow the frozen P1 its hash and record and nothing
  else. This closes flag 3 of the `d5f6282` review with the same values.
- `docs/benchmark_card.md` §4.3, `docs/p1_design.md` (status, §5) say P1 is frozen and
  what it is.

**Still not authorised:** the held-out variants of §7, the Level 0–5 sweep scoring, any
further P1 arm or repeat run, the merge of either PR. PR #27 goes behind PR #26.

**2026-09-30, 05:06 UTC — the coordinator's review of PR #26 at `78ecb03`: PASS.** The
coordinator asks the lead for the merge word on #26; nothing more is pushed to
`claude/p1-single-agent`. Its two LOW notes are taken here, on PR #27, with the freeze:
`tests/test_p0_freeze.py` asserts the base call log is not empty before the projection
comparison; the `p0_freeze` marker's text in `pyproject.toml` now says about two hours
(63 + 60 min on record), as the test's docstring does.

**2026-09-30, 05:15 UTC — the run records of the two revision-2 arms are committed for the
knowledge audit** (the lead's word, relayed 05:14): `reports/p1_pilot/records/<prompt_version>/
<run_id>/` for the ten rev2/luna runs at `cc256fd` and the ten rev2/claude runs at
`4801f36`, each with its redacted manifest, `calls.jsonl`, `workflows/p1/state.json`,
`report.json` where present and the model log (`llm_calls.jsonl`; the two over 5 MB as
`llm_calls.jsonl.gz`); `index.csv` (prompt version, model, cell, run id, commit, the truth
label from the scenario YAML, the labels given). 49 MB in 101 files, under the 80 MB
mark, so every log is included. Rule 1: nothing from `truth_store/` and nothing derived
from it; the tree was scanned for truth-store tokens and key material (clean) and every
manifest is the redacted one; the static rule-1 checker applies to Python modules and the
tree holds none. Pushed with the freeze and the two reviews' notes once the full suite
that started 05:04 is green (the push rule).

**2026-09-30, 08:44 UTC — the coordinator's review of PR #27 at `dbf2e45`: PASS**; the
coordinator has asked the lead for the merge word at that head. Its four LOW notes are
one small follow-up:
1. The CSVs' inputs are committed: `reports/p1_pilot/results/<prompt_version>.jsonl`,
   the pilot driver's results files of all seven arms (old, 1a, 1b, rev2_contended,
   rev2, rev2_brief, rev2_claude; summary and evaluator row per cell, ~60 KB each;
   scanned for key material and truth-store content: none; the evaluator's columns are
   the ones the public P0 scored tables carry, seed, truth label and recovery detail
   included). `reports/README.md` says what regenerates from what.
2. `load_p1` records the yaml's directory as `prompt_root` (set by the loader only,
   never in the file, never in the jail payload) and `load_prompts` resolves the prompt
   paths against it, so a configuration loaded from a worktree or a copy hashes and
   sends the prompts beside it; tested with a copied frozen configuration whose prompt
   is edited by one character (refused) beside the repository's (passes).
3. `check_frozen`, `check_brief_hash`, `system_digest`, `model_system_text` and `Frozen`
   are in `tools.workflow_config.__all__`.
4. `reports/p1_pilot/records/README.md` says the index's `truth_label` is the public
   scenario label, at the records root, outside every run directory.
The observation stands as an observation: the summaries carry the model id and the
digests, not effort, response cap or retry; the frozen record was matched against
`cc256fd`'s yaml.


### Session 2026-09-30 — the P1 session closes (`claude/p1-followup`, from `main` after #27)

**Done.** PR #27 merged on the lead's word at `dbf2e45` (`ad94b65`); PR #28 (the knowledge
audit, the P2 launch brief, the lead's decisions of 2026-09-30) merged after it
(`b611a1b`). `main` carries the frozen P1 (revision 2 with `gpt-5.6-luna`, no brief; the
`frozen` record checked before every run), the Anthropic comparison arm, the six-arm
development record and the run records of the two revision-2 arms. The lead has launched
P2 as its own session.

This branch is the one small follow-up the coordinator asked for, cut from `main` after
#27 and #28: the four LOW notes of the `dbf2e45` review (above, 08:44), and nothing
else. No P1 arm, no re-run, no prompt or configuration change: `check_frozen` passes on
`main` and here. Full suite alone on the machine and ruff clean before the push.

**Blocked:** nothing. **Next:** nothing without the lead's word. The P1 component work
is complete; this session stands down once the follow-up PR is open.

**2026-09-30, 16:05 UTC — the coordinator's review of PR #29 at `5e30362`: fixes needed,
documentation only; applied.** (1) `reports/README.md` now says plainly that only the
rev2 and rev2_claude rows regenerate byte for byte (their stores are committed) and the
other five arms do not; rev2_contended's two `connection` rows carry `run_failed` and
`failure_reason` explicitly in the results file, copied from the committed CSV, since the
classifier reads them from a model log that is not committed. (2) The report's spec is
committed (`reports/p1_pilot/results/spec.json`, repository-relative paths), the README
gives the store-building snippet (records `<ver>/<run_id>` → `stores/<ver>/runs/<run_id>`,
the stores ignored), and `tools.llm.read_transcript` reads a gzipped log when the plain
one is absent (tested), so the two packed logs need no unpacking. Verified in a temporary
copy: the rev2 and rev2_claude rows come back identical; the other arms differ only in
the three store-read columns.


## Milestone 8 — P2, the task-specialised multi-agent workflow (proposal §6.5; `docs/p2_launch_brief.md`)

### Session 2026-09-30 — deliverable 0, the declared-background tool (`claude/declared-background`, from `main` at `b611a1b`; work in progress)

The P2 component session (not the coordinator). Open PRs at start: none.

**Done (on the branch):**
- The registry tool `declared_background(plant, tier)` beside the frozen table
  (`tools/background.py`, `tools/schemas/background.py`, `tools/config.py::load_background`,
  version 1.0 in `configs/tools/registry.yaml`); `tools.impl.SPECS` is unchanged.
- The offline driver `scripts/declared_background.py`: 36 clean `S0-01` runs (seeds
  900001–900003; Plants B and C, and Plant A on both declared states; all tiers), each
  through its own registry: default `simulate`, `mass_balance` on the calibration window,
  P0's Morris rule then P0's Fisher rule (Sobol at its declared fallback), `fit_lsq` at
  P0's sizes, `simulate` at the optimum; `mean_z` / `rms_z` per sensor at the defaults
  and after the fit. A first version screened by Fisher alone; it was degenerate on
  twenty parameters and was dropped after one run (`docs/decisions.md`).
- `tests/test_declared_background.py`: registration, logging, the per-(plant, tier) purity
  with a negative control, rule-1 checks on the yaml, regeneration from the record, the
  card section, and no existing tool changed (`tests/tool_contracts_v1.json`; P1's tool
  digest `11d8e352…`). The two enumeration tests gained the new name.
- Docs: benchmark card §5.5 (tables still to generate), the decisions entry,
  `docs/tool_registry_design.md`, `configs/README.md`.

**Running:** the clean reference runs, four at a time, in the container (not committed:
the store is outside the repository). At 16:06 UTC, 12 of 36 are done (all of Plant B,
Plant C tier B). About 70 min per run here (one evaluation ≈ 29 s against the 12 s on
record), so about 6 more hours. The runs are seeded and fixed-size: a lost container
reruns them identically.

**Not yet done:** `configs/background.yaml` and `reports/background/` (after the runs);
the card's tables; the full `pytest -q` on the final head (the base run on this branch:
674 passed, the only 2 failures were the two enumeration tests before their amendment);
the two-head P0 freeze test (after the runs, alone on the machine); the draft PR body.
Until the band is committed, the four tests that read it fail by design.

**Question for the coordinator (Q1, the band's width).** On Plant B tier B, three clean
seeds give a per-run mean COD closure of −0.03 to −0.06 over the calibration window, at
most 1 of 5 windows inadmissible, worst window about −0.22. The clean development cell
S0-01 B/B (library seed 1001) shows −0.136, 2 inadmissible windows, worst −0.275 (the
P1 audit, §0). So on balance the clean development cell would sit **outside** a
three-seed band. The gas envelope does cover it (band rms_z 5.8–6.6 at the defaults
against 7.35). Options: (a) publish at three seeds and let P2's null rule use a margin
of its own (a P2 design choice, reviewed with its design document); (b) raise the seed
count (each extra seed is 9 truth groups, about 21 runs, about 6 h here); (c) both.
Recommendation: (b) with at least six more seeds on B and C before P2's go/no-go,
because the brief's go/no-go asks the null reference to produce `none` on exactly this
cell, and a band that excludes it would make that test a statement about seed count.
I will publish at three seeds on this PR unless told otherwise, and add seeds
incrementally (the record and the yaml regenerate).

**Next:** publish the band, generate the card tables, run the suite and the freeze
test, fill the PR body; then `docs/p2_design.md` on `claude/p2-multi-agent`.

**2026-09-30, 19:58 UTC — the coordinator on Q1, and the container restart.**
- Q1 goes to the lead. The coordinator recommends fixing the seed count and the band
  rule in advance, independently of any development cell, and recording the rule in
  `docs/decisions.md` first. Seeds are never chosen or extended so that a development
  cell falls inside the band. If S0-01 B/B sits outside a predeclared band, that is a
  reported finding about the library's clean cell. P2's null rule adds no margin to
  rescue it. My recommendation above ("at least six more seeds before the go/no-go,
  because the go/no-go asks for `none` on this cell") is **withdrawn**: it tied the seed
  count to the answer on one cell.
- Until the lead rules: three seeds, published on this branch marked **PROVISIONAL**; no
  extra seeds; no change to the band rule.
- The container restarted during the afternoon and the four compute processes died
  (logs stop about 14:14 UTC). The 12 finished runs survived in the scratch store.
  Relaunched at 19:58 UTC; 24 runs left at about 70 min each, four at a time, so about
  03:00 UTC. The runs are seeded and fixed-size, so a relaunch only repeats the runs in
  progress.

**2026-09-30, 20:14 UTC — the lead's ruling on Q1, implemented.**
- The rule is recorded in `docs/decisions.md` (0373201) **before** any run of seeds
  900004–900010: N = 10 seeds per truth group; the band is the min–max envelope per
  (plant, tier) and statistic; final for this version; a clean development cell outside
  the band is a finding, not a correction.
- Driver, schema and tests (7ff637a): `SEEDS` = 900001–900010, the first three computed
  first; a new statistic, the per-run worst window (the window with the largest
  |closure|, sign kept); `provenance.status` is PROVISIONAL until every declared seed is
  in, FINAL after; only seeds with all their runs are published; the card states the
  status, N and the seeds.
- Relaunched 20:14 UTC: generation of the 28 new truth groups alongside the remaining 24
  three-seed runs, then the 84 new runs. 108 runs at about 70 min each, four at a time.
  The three-seed band (PROVISIONAL) is due about 03:00 UTC on 1 October; the ten-seed
  band (FINAL) about 04:00 UTC on 2 October.
- **The P0 freeze test needs the machine alone for about two hours.** Plan: after the
  three-seed publish, pause the computation, run the freeze test, then resume. A relaunch
  only repeats the runs in progress.

**2026-10-02, 11:49 UTC — no compute for 36 hours; the cause; relaunched.**
- **Done:** 12 of the 120 declared runs (Plant B tiers A, B and C, and Plant C tier B,
  seeds 900001–900003), unchanged since 30 September. No seed has all its runs yet, so
  no band can be published, PROVISIONAL or otherwise (the driver publishes complete
  seeds only, by the rule). The 12 records are committed as
  `reports/background/runs_partial.jsonl` for safekeeping. They are not the published
  record.
- **What happened:** the container was reclaimed shortly after my turn ended at 20:15
  UTC on 30 September; the logs stop at 20:19. It happened once before, after 14:14 UTC
  the same day. Both times, the only processes alive were ones I had detached from the
  session, with nothing tracked by the session running. The run store survived both
  times: the 12 results, and 72 of the 120 runs generated. Runs in progress were lost;
  finished runs were not.
- **Fix, from now on:** the computation runs detached, and a session-tracked watch stays
  armed beside it. A watch lasts at most two hours, and its expiry wakes the session,
  which re-arms it. Between 10:37 and 14:14 UTC on 30 September that arrangement kept
  the runs going.
- **Expected:** 108 runs at about 70 min, four at a time, about 32 hours of uninterrupted
  compute. The three-seed band (PROVISIONAL) needs 24 more runs, about 7 hours, so
  about 19:00 UTC today. The ten-seed band (FINAL) is due about 20:00 UTC on 3 October.
  These hold only if the watch is not broken.
- **Blocking:** nothing, except that progress depends on the session staying awake. The
  rule, the seeds and the statistics are unchanged.

**2026-10-02, 15:49 UTC.** 28 of 120 runs done, with 4 running and no errors; the
container has stayed up four hours under the tracked watch. The partial record holds
all 28. The three-seed band (PROVISIONAL) needs 8 more runs, about 18:10 UTC.

**2026-10-02, about 18:15 UTC — a driver bug on Plant A, fixed; nothing published yet.**
- All 36 first-three-seed runs had finished, but checking the record before publishing
  showed that Plant A's two declared states had shared one run directory. The run id is
  not keyed by the state, so the second generation overwrote the first. Every Plant A
  result measured the unadapted state; the adapted state was never measured. Detail and
  fix in `docs/decisions.md` (2026-10-02).
- Fixed: one store per Plant A state, a collision guard, a check of each stored record's
  state, and a regression test. The 18 Plant A results are discarded; Plants B and C (21
  runs) are kept, and `reports/background/runs_partial.jsonl` holds those 21.
- Relaunched about 18:10 UTC with a tracked watch. Still to run: the 18 Plant A runs of
  seeds 1–3, then 81 runs of seeds 4–10: 99 runs, about 29 hours of compute.
  - Three-seed band (PROVISIONAL): about 23:30 UTC today.
  - Ten-seed band (FINAL): about 23:00 UTC on 3 October.
- The rule, the seeds and the statistics are unchanged.

**2026-10-02, 21:52 UTC.** 41 of 120 runs done: 30 on Plants B and C, 11 on Plant A, now
in separate stores. Seed 900001 is complete on every stage. 10 three-seed Plant A runs
remain, at about 60 min each, four at a time, so the three-seed band (PROVISIONAL) is due
about 00:30 UTC on 3 October. Plants B and C run 28–41 min per run here now. The container
has stayed up 10 hours under the tracked watch, with no errors.

**2026-10-03, about 01:10 UTC — the three-seed band published, PROVISIONAL.**
- `configs/background.yaml` (status PROVISIONAL; seeds 900001–900003), the per-run
  record `reports/background/runs.jsonl`, `runs.csv`, every run's visible call log, and
  the card's §5.5 tables. Plant A pools its two states, each now measured on its own
  record. All 12 tests of `tests/test_declared_background.py` pass. With
  `tests/test_tool_registry.py` and `tests/test_p1_agent.py`: 156 passed, 1 skipped
  (the `openai` client is not installed here).
- A container restart at about 23:59 UTC on 2 October cut off the last two three-seed
  runs, even with the tracked watch armed. They were rerun from 00:00 UTC. So the watch
  reduces restarts but does not prevent them.
- Computation continues on seeds 900004–900010: 53 of 120 done at 01:01 UTC.
- Next: pause the computation (SIGSTOP) and run the two-head P0 freeze test alone on the
  machine; resume; the full `pytest -q`; the ten-seed band (FINAL) and the development
  cells' placement, as the lead's ruling asks.

**2026-10-03, 03:20 UTC — the two-head P0 freeze test PASSED; main merged.**
- `pytest -m p0_freeze`, alone on the machine (the background computation stopped for
  it), base `origin/main` at `a16cbc9` against head `4027dcf`: **1 passed in 7684.57 s
  (2:08:04)**. P0's pilot cell gives the same final label, the same visible call
  projection and the same normalised state at both heads.
- `origin/main` (PR #29) merged into this branch; the only conflict was this file, where
  both sides had appended entries. Both are kept: main's P1 entries first, then P2's.
  After the merge, 157 tests passed and 1 was skipped (`openai` not installed) across
  `tests/test_declared_background.py`, `tests/test_tool_registry.py` and
  `tests/test_p1_agent.py`; ruff clean.
- The computation was relaunched at 03:16 UTC on seeds 900004–900010. Next: the full
  `pytest -q`, then the ten-seed band (FINAL) with the development cells' placement.

**2026-10-03, 07:14 UTC.** 72 of 120 runs done; the container has stayed up 7 hours with
no errors. 48 runs remain, about 9 hours, so the ten-seed band (FINAL) is due about
16:00 UTC.

**2026-10-03, 11:13 UTC.** 90 of 120 runs done; the container has stayed up 11 hours with
no errors. The development-cell placement step is on the branch (`cc62cc5`) and runs
once the ten seeds are in. The ten-seed band (FINAL) is due about 17:00 UTC.

**2026-10-03, about 19:20 UTC — the ten-seed band FINAL; the development cells placed.**
- `configs/background.yaml` is FINAL (`0412375`): 120 clean runs, seeds
  900001–900010, Plant A pooling both states. The card tables are regenerated.
- The clean development cells against the band (`reports/background/dev_cells.json`,
  card §5.5; a finding, not an input):

  | cell | statistics outside / judged |
  |---|---|
  | S0-01 B/A | 0 / 12 |
  | S0-01 B/B | 4 / 36 |
  | S0-01 B/C | 13 / 64 |
  | S1-01 B/B | 11 / 36 |

  - S0-01 B/B's balance is **inside**, at the edge of the envelope.
  - Some "outside" values are on the quiet side (charge drift, pH scatter below every
    clean run).
  - S1-01 is a Level-1 record (noise ×2, gaps ×2), above the declared-noise band by
    construction on rms_z, and outside on its gas offset and balance.
- Note for P2's design (not a change to the band): the envelope is two-sided as
  published. Whether a value below the envelope counts as evidence is the workflow's
  declared rule.
- The full `pytest -q` is running on this head.

**2026-10-03, about 19:40 UTC — the full suite.** `pytest -q` on `0412375`, the FINAL
band before its placement: 691 passed, 5 skipped, 1 failed in 38 min. The skips are the
`openai` and `anthropic` clients, which are not installed, and the Muscatine SCADA file,
which is not fetched. The failure is
`test_the_committed_placement_is_against_the_committed_band`, which by design requires the
development cells' placement once the band is FINAL. With the placement committed
(`e297cb3`), that file passes all 14 tests, and ruff is clean. Deliverable 0 is complete
and waits for the coordinator's review.

**2026-10-05, about 18:20 UTC — the coordinator's review of PR #30 (fixes needed, nothing
blocking), worked.** Six items; details in `docs/decisions.md` (2026-10-05).
1. The tool returns `status` and `band_seeds`. FINAL is refused over fewer than the ten
   declared seeds, and PROVISIONAL is refused over all ten.
2. The placement judges only the ruled statistics. The charge drift is shown but not
   judged. New counts:

   | cell | statistics outside / judged |
   |---|---|
   | S0-01 B/A | 0 / 12 |
   | S0-01 B/B | 3 / 35 |
   | S0-01 B/C | 12 / 63 |
   | S1-01 B/B | 11 / 35 |
3. A planted-truth control for rule 1, on a generated S3-01 run with a populated truth
   store.
4. The record check drops no line. It tries every reading of interleaved attempts, so the
   one log that needs this (`A.adapted-C-900008`) is read correctly. Cut-off attempts
   must match the declared procedure or the discarded Fisher-only one, and every line
   must be `ok`. Negative controls cover the two corruptions the earlier check missed.
5. The band is republished from a clean tree: provenance `f8bb2ff`, every value identical.
6. The PR body now says what the merge `8066a1e` brought. `tools/llm.py` and
   `tools/workflow_config.py` are byte-identical to `main` at `a16cbc9`, the freeze
   test's base. P0's runner does import them, so "P0 does not import them" would be
   wrong.

The reviewer's leave-one-out finding goes into `docs/p2_design.md`. Each clean seed,
judged against the other nine, falls outside on about 20 % of its statistics. P2's null
rule must therefore not read "any statistic outside" as a fault. The band is unchanged.
Next: the coordinator's re-review. Then `docs/p2_design.md` on `claude/p2-multi-agent`.

**2026-10-05, about 20:45 UTC — PR #30 merged (`817b1f9`); deliverable 1 drafted.**
- `claude/p2-multi-agent` was cut from `main` at `817b1f9`, with no open PRs at that
  moment.
- The coordinator's LOW finding is fixed: a PROVISIONAL band must be over the first
  declared seeds, in order.
- `docs/p2_design.md` (DRAFT) covers the seven procedures and their decision points with
  schemas and fallbacks, the reference fit (like-for-like with the band), the null rule,
  admission, the routing machine, the allow-lists and messages, the hold-out, the
  ablation switches, the budget and record, the tests, and the plan.
- **The null rule:** three conjunctive components against the band as published. The
  leave-one-out false-alarm rate on the clean record is 0.16, against a target below
  0.20. It is reproduced by `scripts/null_rule_loo.py`.
- Five questions for the coordinator are in the design's §12 and the PR body.

No live model call before the review. Next: deliverable 2, the three-role minimum
offline, after the review.

**2026-10-05, about 22:16 UTC — the coordinator's review of PR #31 (`c502899`; fixes needed), worked.**
- `docs/p2_design.md` revision 2 answers the review's items 1–11. Four decisions are
  marked PENDING THE LEAD'S RULING (§13): the null rule and its freeze by sha256; the
  two-seed go/no-go; abstention without a null table; the model.
- Pre-registered predictions on the four clean development cells (§4.5): `none` on all
  four. Two of them stand on the null; two have the null rejected but unexplained.
- The gap case (one channel failed, another partly outside) reads `none` by design,
  recorded as `null_partial`; it occurs on 7 of 120 clean runs.
- Every signature test is code, including the early/late test, the onset test and
  `dq.trust`'s constraints.
- The decision templates are versioned and hashed, and a scan keeps labelling rules out
  of them.
- The workflow imports nothing from `scripts/`.
- The cost table and a proposed ablation grid of 84 runs.
- Wording fixed: the leave-one-out rate is an estimate, not a bound (95 % interval
  0.10–0.23).

Next: the coordinator's re-review, then the lead's rulings on (a)–(d) before any live
call.

**2026-10-05, about 23:53 UTC — the re-review of PR #31 (`3e84f3b`, PASS, ready for the lead's four decisions); its small fixes N1–N9 made.**
- Design revision 3:
  - the onset test needs at least two evaluable windows before the onset, all inside,
    so day 0 on a uniform offset is refused;
  - a planned test pins the workflow's NB/NM/NS to the 120 leave-one-out counts and the
    four §4.5 outcomes;
  - the first-HRT refusal covers spikes only, and applies to the fallback too;
  - S0-01 B/C and S1-01 B/B are added to the offline power run;
  - the defaults are marked pending where they are used;
  - the TS/VS risk is extended to the `parameter` change point;
  - wording fixes.
- `scripts/null_rule_loo.py` now also counts `null_partial` (7/120). Every existing
  count is unchanged.

Decisions (a)–(d) stay PENDING until the coordinator relays the lead's rulings. No live
call.

**2026-10-07, about 23:00 UTC — P2 deliverable 2 on `claude/p2-workflow` (draft PR #32).**
- The lead's rulings of 2026-10-07 are recorded, and the null rule is frozen by sha256.
- The workflow runs offline, with every test of design §10. CI is green on `e5d4926`.
- **The offline power run (no model) is complete**: `reports/p2_power/`.
  - **0 of 6 faulted cells** are labelled correctly, and the null is rejected on 3 of 6.
  - **Three wrong `parameter` labels**, which are false kinetic updates: S2-01 B/B,
    S3-01 C/B and the clean S0-01 B/C.
  - The §4.5 predictions: S1-01 B/B holds; S0-01 B/C fails.
  - S8-01 B/B would be a correct `sensor` with a model's S1 reading; offline it is blocked
    by the declared fallback.
- **Findings for the coordinator** (`reports/p2_power/findings.md`), none acted on:
  - admission does not tie a signature to the channels whose null case failed;
  - early change points sit inside the first HRT;
  - `influent` is unreachable when only the worst window is outside;
  - a single-channel fault can land in NM.
- **A reporting correction**, with a test: the sensor rejection code is now
  `signature_absent` when the S1 table holds but nothing reads it.

No live call. The next step is the coordinator's review of deliverable 2 and the lead's
word on the findings, before deliverable 3.

**2026-10-08, about 09:30 UTC — PR #32: the coordinator's review of deliverable 2 (FIXES
NEEDED, nothing blocking), fixed on `claude/p2-workflow`.**
- **F-A:** every P2 count now keys on the outcome. `report.json` carries `outcome`
  (`pending`, `abstain` or the label). `scripts/p2_power.py` reports abstain and pending
  in their own column. The `..._never_reads_none` test now asserts what its name says.
  The design records that the go/no-go keys on the verdict.
- **F-C:** the frozen rule is pinned a second time, through `band_envelopes` and
  `band_placement`:
  - The 120 leave-one-out bands are built by the band driver's `aggregate` and served
    through the tool's schema.
  - The four §4.5 cells are placed against the served band.
  - A mutation that drops `n_cod_inadmissible` fails the test.
- **F-D:** `nb_side` is defined for every NB case, and the onset test refuses a run
  with no side. It has a test.
- **F-H:** a run that places no statistic abstains.
- **F-I:** `holdout_failed` comes from the verifier's logged `validate` call on the
  reference prediction. An unavailable bit rejects R3 as `holdout_unavailable`.
- **F-J:**
  - the reference fit reads the noise floors from the served procedure block;
  - with the verifier off, the rule names no null component;
  - `summary.json` carries `by_role`, from the call log;
  - this entry.
- **F-F and F-G:** `dq.assay`, `persistent_state` and the coordinator switch are
  deferred to deliverable 5 (design §14). The record says so whenever one of those
  switches is off.
- **The power report** was regenerated with the new counting. No label or count
  changed, and the cells were not re-run (`reports/p2_power/findings.md` says why).

**Not started, as instructed:**
- F-B and F-E are deferred to deliverable 3.
- Power-run findings 1 and 2 were with the lead; they were **accepted the same day**
  and implemented in `51c9782` (the next entry).
- No live call has been made.

The next step is the coordinator's re-review.

**2026-10-08, about 16:30 UTC — P2: the lead's two admission rulings, and the offline
power re-run (PR #32, draft).**
- **The rulings of 2026-10-08** are implemented in `51c9782`, with tests and negative
  controls, and recorded in `docs/decisions.md`. They are marked DEVELOPMENT-INFORMED:
  - an admitting change point and R3 lie on the channels whose null case failed;
  - a change point inside the first HRT never admits.
  The null rule is unchanged.
- **The runner's `by_role`** now reads the meter's counts from the full call log
  (`15d0daf`). The sandboxed test found that the visible log has none.
- **The offline re-run at `15d0daf`** is in `reports/p2_power/`, with each cell before
  and after:
  - 0 of 6 faulted cells right, as before;
  - wrong non-`none` labels fell from 3 to 1 (S0-01 B/C and S2-01 are now `none`);
  - S3-01 C/B is still `parameter`, which is reported, not adjusted for;
  - both §4.5 predictions checked here now hold.
  The improved cells are the ones the rulings came from, so they are no evidence for
  the rulings.
- **Next:**
  1. the coordinator's review of the re-run;
  2. then deliverable 3, the live wiring (F-B, F-E), for review;
  3. no live call until the lead approves.

**2026-10-08, about 19:30 UTC — PR #32: the coordinator's delta review at `15d0daf`
(FIXES NEEDED, one MEDIUM), fixed.**
- **Commits since the last review:**
  - `51c9782`: the rulings;
  - `15d0daf`: `by_role` from the full log;
  - `493961d`: the re-run, in which wrong non-`none` labels fell from 3 to 1, matching
    the reviewer's independent prediction.
- **N-1 (MEDIUM).** `by_role` joined the visible log to the truth-side log by `seq`.
  That log has one record per hidden integration segment, so the join was offset by
  the number of fault onsets, and `unattributed` leaked that number. The registry now
  keeps each call's charge keyed by the visible `seq`, and the runner reads no log. A
  test runs this on a three-segment record and checks the per-role split. A negative
  control shows that the old join misattributes.
- **N-2:** `cells.json` carries each cell's change-point days, sizes and R3 channels,
  regenerated from the existing records with no re-run.
- **N-3:** this entry.
- **N-4:** `outcome_of` reads the runner's `completed` first.
- **N-5:** an `nb_side` test where the mean and the worst window disagree.
- **N-6:** `first_hrt_excluded` lists only the channels whose step lies inside the
  first HRT.
- **N-8:** design §14 records that P2 rows are filtered on `outcome` before the frozen
  evaluator's metrics are pooled.
- **Item 8:** the runner no longer reads any log for `by_role`, so a malformed log line
  cannot affect a P0 or P1 launch.
- **Next:** the lead's merge word on deliverable 2. Deliverable 3 (the live wiring)
  does not start before the coordinator relays the lead's go-ahead. No live call.

**2026-10-10 — P2 deliverable 3 (the live wiring) on `claude/p2-live`, cut from `main` at
`2b18433` (PR #32 merged). No live call.**
- **The review nits** are in the first commit, `74185e0`:
  - the N-7 alternative names both S0-01 B/C and S2-01, checked against `cells.json`;
  - "z ≥ 3" in the findings;
  - the stale N-7 line is removed;
  - the old `by_role` text is removed.
- **F-B:** the signatures come from the reference fit on the raw record. A test scripts
  `ident.subset`.
- **F-E:**
  - the model block is the frozen P1's, pinned by a test;
  - caps on requests, tokens and USD, projected before sending, enforced in
    `tools/p2_live.py::P2Gateway`; a cap makes the run abstain;
  - P1's gateway and its `llm_calls.jsonl`, with the point and role on each line;
  - the template, schema and tool freeze, checked before every P2 run;
  - live mode is an explicit runner flag, OFF by default, and a test shows the default
    reaches no model.
- **The pilot is prepared** (`scripts/p2_pilot.py`, `APPROVED = False`): S0-01 B/B,
  S2-01 B/B and S8-01 B/B × 2 replicates, the three-role minimum, about USD 0.3.
- **Four implementation choices** are proposed for ruling in `docs/decisions.md`:
  - the USD cap, 0.25 per run;
  - one tool with auto choice, not a forced call;
  - the freeze is checked offline too;
  - replicates as the pilot's seeds.
- **Next:**
  1. the coordinator's review of deliverable 3;
  2. the lead's approval of the pilot;
  3. only then a live call.

**2026-10-11 — PR #33: the coordinator's review at `0a8e1cd` (FIXES NEEDED), fixed at
`42c6862`. No live call.**
- **B-1:** caps per attempt.
  - Every attempt counts against the request cap, retries included, and is projected
    against the token and USD caps before it is sent.
  - A failed or unreadable attempt is booked at its worst case.
  - Each refusal is logged.
  - `tools/llm.py` is untouched.
- **B-3:** a live run needs the lead's committed approval record, on every path. **None
  exists.**
- **B-4:** the whole model block and the caps are frozen. A copied configuration must
  carry the committed freeze. The P1 check runs on the configuration actually used.
- **Test gaps** are closed, and the reviewer's surviving mutations are now killed.
- **Nits:** N-1a, N-2a, N-2b, N-2c, N-5b, N-10b, N-11f and N-11g.
  - N-2b also needs a lead ruling: the evaluator reads `final.label`, so it would score
    an abstain on a `none`-truth cell as correct. `eval/` is not changed.
- **B-2:** the six pilot runs offline at `42c6862`, in `reports/p2_pilot/offline.md`.
  - All six are `none`.
  - On three, NS with the S1 table holding: a live reading could give two correct
    `sensor` labels (S8-01 r0, S2-01 r1) and one false one (S0-01 r1).
  - The go/no-go cannot stop on these records.
  - The §15 expectation is updated to match.
- **Next:** the coordinator's re-review, then the lead's approval and only then the
  approval record.

**2026-10-11, later — PR #33: the coordinator's re-review at `80de6cc`.**
- **No blocking finding.** The pilot is not approved, and **L-1** is with the lead: the
  go/no-go cannot fire, because S0-01 B/B r0's null stands.
- **The nits, fixed in one push:**
  - **The approval record** must be pushed, with its blob at `HEAD`. It binds the exact
    configuration, and each run executes once (N-B3a to N-B3c). Tests run the real git
    checks and the runner's per-run check against a real record (N-B3d).
  - **N-B4a:** a test now names which frozen-block check fired.
  - **N-B2a, N-B2b:** the offline report carries each run's S1 table, and its reading
    is generated, with NB stated.
  - **N-new-1 to N-new-5:**
    - any client failure is logged and booked;
    - reserved tokens are reported apart;
    - attempts sent are reported;
    - an aborted decision is recorded as such;
    - the pilot's total is checked with one run's cap ahead.
  - **N-11f':** an unreadable report is pending.
- No live call, no approval record.

**2026-10-11, about 11:00 UTC — the lead's ruling on L-1** (`docs/decisions.md`).
- The P2 pilot is approved in principle, as a cost-and-wiring check: the same six runs
  and caps.
- The go/no-go is recorded as unable to fire on these records.
- A `sensor` on the clean S0-01 r1 would be a known design limitation.
- **Next:**
  1. the coordinator re-reviews this head;
  2. on the coordinator's relay, the approval record is committed;
  3. the coordinator verifies it;
  4. on the coordinator's relay, the pilot runs.

  Until then, no approval record and no live call.

**2026-10-11, about 13:30 UTC — PR #33: the review of `b6c3e01` (FIXES NEEDED, 4
blocking), fixed. Still no approval record, no live call.**
- **Item 1:** the pilot's pre-check and the runner's per-run check now read the same
  configuration and run store. A test shows the pilot passing both, end to end, with a
  pushed record.
- **Item 2:** the checked-out commit must be pushed and confirmed by the remote.
- **Item 3:** the lead's L-1 ruling is recorded (`ada583d`), and the L-1 line is marked
  resolved.
- **Item 4:** the configuration digest is pinned by tests.
- **Nits:**
  - the remote is verified with `ls-remote`;
  - the record names its run store;
  - the pilot's total is persisted;
  - the reserved-token and attempts reporting and the offline report generator are
    tested;
  - the pilot is the only live path for the record.


**2026-10-13 — the live pilot's first attempt, stopped, and the lead's ruling "P2 runs have
NO wall-clock limit".**
- **The attempt.** The pilot was launched once at `679f327`, at 14:24:47 UTC.
  - S0-01 B/B r0 concluded `none` (USD 0.0021).
  - S0-01 B/B r1 spent the 90-min allowance; the registry refused `declared_background`
    at `step_null`, and the uncaught refusal crashed the run (`pending`).
  - It was stopped at 18:28:37 UTC (SIGTERM), mid S2-01 r0.
  - The record is in `reports/p2_pilot/attempt1/`.
- **The ruling** (relayed 19:03 UTC) is recorded in `docs/decisions.md`.
  - **Implemented:** `p2.yaml`'s `runner.wall_clock_limit: false`. The runner opens a P2
    run's registry with the wall clock unenforced and gives the jail no timeout. P0 and
    P1 are unchanged.
  - **The crash fix:** a budget refusal that escapes a step ends a P2 run as
    `abstain:budget`.
  - **Tests:** `tests/test_p2_wall_clock.py`.
  - **Also done:** MG4, MR2 and nits 1–2.
- **Blocked:** the approval record of 2026-10-11 no longer matches the configuration, so
  every live run is refused until a new record exists. The coordinator will relay its
  fields (a fresh store, ruling date 2026-10-13).
- **Next:** the coordinator reviews commit 2; then the new record; then, on the relay,
  the pilot.

**2026-10-14 — the review of `6fc58b9` + `7ef1238`: PASS; S-1 and nits 1–4 fixed in one
commit, with no live call.**
- **S-1:** a test now calls the real `tools/privileged.py::open_registry` with an injected
  clock, both directly and through the runner. The mutant that drops
  `wall_clock_enforced` now fails it.
- **Nit 1:** P2's own record reports `null` per-role wall clock and annotates the nominal
  allowance.
- **Nits 2–3:** the pilot report puts `wall_s` in a cost column and copies each run's
  `llm_calls`, `decisions` and `calls` into `reports/p2_pilot/<attempt>/`.
- **Nit 4:** the decisions entry now says that the reference fit's `simulate` was refused
  first and caught.
- **HELD for the lead:** the three design defects in the frozen decision layer (the
  `verify.differential` enum, the hold-out start for `dq.trust`, and `cal.split`'s single
  step day). Nothing is changed until a ruling is relayed.

**2026-10-14, 01:03 UTC — the lead's ruling "Yes, fix all three": the decision-layer defects
of attempt 1 fixed in one commit, with no live call.**
- (a) `verify.differential` offers `allowed_labels` as a per-call enum, `none` included;
  the set-aside codes are the design's enum.
- (b) `dq.trust` is shown the calibration window only; the `p2.dq.refused` entry and
  count are implemented.
- (c) `cal.split` accepts any valid common step.
- The freeze moves to `fbe88dd0…8078` (`docs/decisions.md`). Tests:
  `tests/test_p2_decision_fixes.py`, on attempt 1's inputs.
- **Blocked:** a new approval record (the coordinator relays its fields after review).

**2026-10-14, 10:35 UTC — the coordinator's review of `3dfce05` + `f5aa41f` (FIXES NEEDED,
1 blocking), fixed in one commit, with no live call.**
- **B-1:** `dq.trust` no longer learns of the hold-out through `qc_findings`: only the
  codes with shown evidence (`flatline`, `spikes`) reach the model. The template and the
  freeze (`fbe88dd0…`) are unchanged.
- **S-1:** the per-call enum must be a subset of P0's label vocabulary.
- **Nits N-1 to N-5** done; the `_jsonable` finding is held for the lead's word.
- **Next:** the coordinator's review; then the new approval record's fields.

**2026-10-14, 10:42 UTC — the lead's ruling "Yes, fix it before the re-run": the decision
inputs are sent as JSON.** One small commit after the review fixes: `json.dumps(inputs,
sort_keys=True, default=_jsonable)`; no freeze or configuration digest moves; every
`request_sha256` differs from attempt 1's. **Next:** the coordinator's review of both
commits, then the approval record's fields.

**2026-10-14, 13:18 UTC — the approval record of 2026-10-14 committed (`8be6f55`, digest
`adf47dee…`, a fresh store `/home/user/p2_pilot_store_2`), after the review of `d134867`
(PASS) and the JSON-input fix (`bdbb0c8`).**

**2026-10-14/15 — the live pilot, attempt 2: COMPLETE (`26c6f35`, wording corrected in
`818a267`).**
- **The run.** Launched once at 20:48 UTC from `8be6f55` on the coordinator's relay; all six
  runs completed by 03:34 UTC. No transport, gateway, cap or budget refusal; none abstained.
  USD 0.0123 in all (36 requests, 11 759 tokens in, 8 260 out).
- **Code refused seven model proposals and three decisions fell back to code.** These were
  `cal.split` on S0-01 r0 and S2-01 r1, and `dq.trust` on `gas_flow` S2-01 r1 (a first-HRT
  spike).
- **Outcomes.** Five runs `none`, as offline. One changed: S2-01 B/B r1 → `sensor`,
  correct.
- **The three `dq.coupled` runs.** Each read `coupled_inside`, so code admitted `sensor`;
  the differential accepted it once and set it aside twice as `holdout_passed`. On these
  near-identical inputs the live model and the coded fallback each get two of three right,
  so the changed outcome is not evidence that the differential discriminates.
- **The go/no-go of ruling (b).** UNABLE TO FIRE.
- **The review of `26c6f35`** asked for wording fixes only (`818a267`, README only): the true
  `dq.trust` fallback, the refusals counted, the overstatement removed. It held D-1, D-2,
  D-3 and the inert or empty calls for the lead.

**2026-10-15, 05:46 UTC — the lead's rulings, "Yes to all three".**
1. PR #33 is finished with the wording commit only.
2. A follow-up PR, after the merge: D-1 (the hold-out bit for `structural` only) and N-2b
   (an abstaining run writes `abstain`).
3. No live call: the record of 2026-10-14 is spent.

**2026-10-15 — PR #33 merged at 07:56:05 UTC** (GitHub `merged_at`; the coordinator relayed
it at 08:03) at the reviewed head `818a267`, as `f9d9b1e` on `main`. **The follow-up for the
lead's rulings D-1 and N-2b opened as a draft on `claude/p2-holdout-abstain` (PR #34), with
no live call.**
- D-1: the differential sees the hold-out bit only beside an admitted `structural`; the
  freeze moves to `17065508…46a3` (the template).
- N-2b: an abstaining run writes `abstain`; the frozen evaluator scores it as not correct.
- **Next:** review; no new run until the lead approves one.

**2026-10-19 — the review of PR #34 at `62cb699` (PASS WITH NITS) and the lead's rulings
(L-1 and its amendment: an unfinished run is rerun, never scored).**
- S-1, N-1 and N-2 are fixed (`8aef00b`).
- L-1: an unfinished run writes `abstain` as a backstop. The P2 drivers rerun an
  unfinished offline run once with the same cell and seed, and stop and report if it
  fails again. They never rerun a live run automatically.
- Nothing frozen moves.
- **Next:** the coordinator checks the head, then merges on the lead's word.
- **The review of `b837c64` (FIXES NEEDED), fixed in one commit:**
  - the power and offline pilot reports list unfinished cells;
  - a stopped driver's attempt is journalled and counted: live, it is recorded and the
    pilot stops; offline, one rerun at most;
  - set-asides never overwrite;
  - §5 is corrected;
  - nits N-1 to N-5 and N-7 (the PR's numbering) are done.
- **The review of `0b9f210` (FIXES NEEDED), fixed in one commit:**
  - SF-1: every P2 report reads the in-flight journal and lists a stopped driver's cell
    (`driver_stopped`) with no resume; the live `run` records it before the approval and
    key checks;
  - SF-2: both drivers read every part's journal (and the pilot every part's records), so
    a resume under another part count gets exactly one more launch;
  - nits N-1 to N-6 (the review's numbering): a journal line when an attempt returns; the
    start line synced and a torn line read as in flight; two N-7 assertions; the ledger
    and unfinished cost in the live report; blank lines in the power summary; this label;
  - L-1's two stop boundaries are kept: the lead's ruling "Yes, keep both" (09:43 UTC),
    recorded in `docs/decisions.md` and §14 and pinned by a test with a mutation each.
- **The review of `024da41` (FIXES NEEDED, one item), fixed in one commit:** a line written
  after a torn journal line starts on a new line, so a resume no longer loses an attempt or
  charges it to another cell; pinned for the pilot, the power run and a part change, with a
  mutation. The nits are done too: a test that the pilot reads every part's results, and
  one that the power run stops on a torn line that names no cell.
- **Next:** the coordinator checks the head. No live call, no merge from this session.

**2026-10-19 — PR #34 merged (`fd6cef7`); the tidy-up PR (the lead's word "Implement your
recommendations").**
- Branch `claude/p2-tidy` from `fd6cef7`. One freeze move.
- Decision layer:
  - D-2: `dq.trust` states the first-HRT spike rule;
  - D-3: set-aside labels are the vocabulary, and `holdout_passed` goes with
    `structural` only;
  - A3: no request for `cal.split`, `cal.bound` or a `dq.trust` shown nothing.
- Small fixes:
  - B1: the first-HRT boundary;
  - B2: whole-record QC codes are never shown, now pinned by a test;
  - B3: `_jsonable` refuses what has no JSON form and writes NaN as `null`;
  - B4: a torn return line is not an extra attempt; no empty `unfinished.jsonl`;
    synced results.
- The six pilot cells re-run offline at the head: `reports/p2_pilot/tidy/`.
- **Blocked:** nothing.
- **Next:** the coordinator reviews; after merge, a new live pilot on a fresh store, on
  the runs and caps the coordinator relays. No live call before that.

**2026-10-21 — P2 live pilot attempt 3: COMPLETE (cost-and-wiring check;
`reports/p2_pilot/attempt3/`).**
- **Launch.** Launched once from `e1d6bcd` under the approval record of 2026-10-20 (digest
  `ea14d0ee…`), into the fresh store `/home/user/p2_pilot_store_3`.
- **Runs.** All six completed, with no abstention, error, refusal, cap or unfinished run.
- **Requests and cost.** 19 requests, every one valid on its first attempt. USD 0.004146,
  reconciled to the token against the ledger. Attempt 2 made 36 requests for USD 0.012263.
- **The tidy-up held.**
  - `cal.split` and `cal.bound` were never asked, nor a `dq.trust` shown nothing.
  - No D-3 fallback fired.
- **Outcomes.** 3 of 6 correct, as in attempt 2 but on other runs:
  - S8-01 r0 is gained;
  - S0-01 r1 (clean) is a false alarm, `sensor`. That is the admission rule's known
    limitation (accepted with D-1), now reaching the outcome: the differential took the
    admitted label, as its coded fallback would have.
- **Where the model mattered.** The only answers whose applied value differed from code
  were the three `dq.coupled` readings, and each restated the S1 table's `coupled_inside`
  field that code computed and showed it: not independent judgement. The differential's
  `rejected` list differed on all seven calls but is never applied. Six runs are not
  evidence of skill.
- **Next:** the coordinator's review of the report. No live call before a new word.

**2026-10-25 — PR #36 merged (`85c66b4`); the lead's ruling to rebuild P2 as agents ("Let's
go").**
- Step 1 is the design note `docs/p2_agents_design.md` (draft PR, docs only). It covers:
  - what changes and why (attempts 2–3);
  - what is kept as code;
  - the seven roles as agents;
  - the adversarial verifier loop;
  - the guard rails, with D-1 revisited;
  - the freeze;
  - RQ3/H4 and the ablations;
  - cost and time;
  - the open questions for the lead, each with a recommendation (§9).
- **Blocked:** no code until the coordinator reviews the note and the lead approves it.
- **The lead's rulings, 2026-10-25.**
  - Q1: all seven roles are built as agents from the start.
  - Q2–Q12: as recommended, except that the coordinator is code (as recommended) and the
    verifier has its own budget, outside the run's caps.
- **Also decided, 2026-10-25 ("Yes to both"):**
  - Q13: a failed hold-out admits `structural` over a standing NM. This is a change to the
    frozen null rule, recorded in `docs/decisions.md`; `p2_design.md` §4.4 is marked
    superseded on this point.
  - S7-02 is at A/C.
- **Q14 decided, 2026-10-25 ("Yes"):** when NM stands, `structural` needs both a failed
  hold-out and R3 over all channels. This amends the 2026-10-08 ruling for that case.
- **Nothing in §9 is open.**
- **Next:** the coordinator's check of this revision, then the lead's approval of the note,
  then the build.

**2026-10-26 — PR #37 merged (`a62a691`): the design note is the approved record. The lead's
word, "merge"; then the coordinator's "start the code".**
- **Step 1 of the build** (branch `claude/p2-agents-evidence`, a draft PR): the evidence
  section and the typed messages, offline, no model.
  - The amended admission for the agent arm, `admit_agent` and `structural_case`: NM failed
    as frozen, or NM standing with a failed hold-out **and** R3 over all channels (Q13, Q14).
    The procedural arm's `admit` is untouched.
  - `admissible_alternative`: the code check of a verdict's alternative.
  - The typed messages of §3.3: `EvidenceRef` (statement templated by code),
    `SensorFinding`, `InfluentFinding`, `IdentFinding`, `CalFinding`, `AssayPlan`,
    `HoldoutResult`, `SeparatingTest`, `Verdict`, `RoutingEntry`. No field is free text;
    `free_text_fields` proves it per model.
  - Tests with negative controls and mutations (`tests/test_p2_agents_evidence.py`).
- **A layout decision** (`docs/decisions.md`, 2026-10-26): the agent arm lives in the one
  jailed file beside the procedural arm, because the jail ships one script and the runner
  and sandbox stay unchanged. Open to the coordinator: a package split with a sandbox change.
- **Deferred to the driver step:** registering the Q6 cells (S7-01 at B/A, B/B, B/C; S7-02
  at A/C; two seeds each) in the development list.
- **The coordinator's review of PR #38 at `7e42a55` (fixes needed), all taken in one commit:**
  B1 `structural_case` read `r3_all`, a key no code writes, so the standing-NM branch was
  dead; it now reads `r3_channels_all` against `need` (`structural_channels_min`), or the
  pipeline's own `structural_proposed`, and a test pins every key the agent section reads to
  a key the pipeline writes, with pipeline-shaped fixtures. B2 `NAME_PATTERN` admits
  `K_S_pro`, `K_I_nh3`, `pH` (a test over every fitted and base ADM1 parameter name and every
  channel key). S1 `free_text_fields` flags untyped nodes (`Any`, `list[Any]`,
  `dict[str, Any]`, `patternProperties`), and `SeparatingTest.args` is typed to tokens and
  numbers (no `Any`, no runtime regex). S2 units are the registry symbol after `unit_head`,
  compared by `same_unit`; rules are a `Literal` of the pipeline's signature keys
  (`docs/decisions.md`, 2026-10-26). Nits: a fail cites evidence; day and bound fields state
  their unit; `AssayPlan` carries the assay's unit; the hold-out divergence from the frozen
  `admit` is stated in the docstring; no private import from the isolation tests.
- **Outcome:** merged at `a185072` on the lead's word ("merge 38"), 2026-10-27. The layout
  was ruled the same day (option A, the staged package: the entry below), so step 2 moves
  this section into the package as units.

**2026-10-26 — The lead's ruling on the layout ("Implement option A"): package staging in
the jail.** Branch `claude/p2-agents-sandbox`, a draft PR from `main`, separate from step 1
(`claude/p2-agents-evidence`, PR #38).
- `tools/sandbox.py`: `JAIL_PACKAGE_MARKER` (`.jail-package`), `stage_workflow` (the entry
  copy, and the package at its dotted path when the marker is beside the entry; forbidden
  module names refused before the jail is built), `/box/package` on the bootstrap's path
  before its probe. `_python_chain` keeps the real binary's path (the one-hop venv that
  exited 127). `tools/runner.py` byte-identical. `workflows/p2_multi_agent/.jail-package`
  added: the P2 jail now stages its package (the entry imports nothing from it yet).
- `tests/test_sandbox_package.py`: the opt-in (P0's and P1's boxes unchanged; the marker is
  the only opt-in), the import by host name, the forbidden names (launcher and bootstrap),
  no path escape with the planted truth, the scanner over every staged module, the chain
  (unit, and a one-hop venv in the jail with the old chain as the control).
- `docs/decisions.md`: the ruling, with alternative B (one file + sha256 pin) not taken.
- **The coordinator's review (2026-10-27, fixes needed on one hole), taken in one commit:**
  F1 symlinks anywhere in the package refused before the jail (a file link, a directory
  link carrying `state.py` past the name scan, a nested link, a dangling link; the plain
  modules beside them stage and read). F2 `STAGED_NAME_DENY` adds `truth`, `truth_store`,
  `distinguish` and `tools` to the forbidden modules, each tested as a module, a directory
  or the package's own name. F3 only `*.py` and the marker are staged (a data file is
  refused); `stage_workflow` returns the staged tree's sha256 and `launch` reports it
  (`SandboxResult.package_sha256`); the run record carries it from step 2. Nits: the
  manifest-by-assertion comment; the design note's "reused unchanged" line for
  `tools/sandbox.py` corrected.
- **Next:** the coordinator's re-review; the lead's word to merge; then step 2 (the
  harness), which splits step 1's section into `evidence.py` / `messages.py` as units.

**2026-10-27 — PR #39 merged (`8f78881`, the lead: "merge 39"); the lead's model ruling
("Let's use luna first", `docs/decisions.md`); step 2 begins.** First PR of step 2, branch
`claude/p2-agents-package`, a draft from `main` at `8f78881`: the package split.
- `workflows/p2_multi_agent/` is now the staged package the jail imports: `evidence.py`
  (the frozen `admit`, moved **verbatim** — a test pins its source digest — and the agent
  arm's `structural_case` / `admit_agent` / `admissible_alternative`) and `messages.py`
  (the typed messages, `unit_head` / `same_unit`, `free_text_fields`,
  `claim_allowed_in_round`), moved as units from `workflow.py`, which imports `admit` from
  the module and is otherwise unchanged (both freeze digests unchanged; the procedural arm
  runs as before). The import pin admits `workflows` for the entry; each module has its own
  pin and passes rule 1's scanner. **The null table and the signature functions stay in
  the entry** (the design note §2 places them in the evidence module): the harness runs
  them as the procedural arm's code steps, and moving them is a change to the entry the
  frozen procedural arm runs, so they move in a later PR on the coordinator's word (the
  review of #40, H3). *They moved on 2026-10-28, in PR #42 (the entry below), after #41
  landed (L4).*
- The #38 review's nits, carried: F1 `free_text_fields` flags free-keyed objects
  (`dict[str, float]`); F2 the signature-key pin sees subscript reads; F3 the configured
  `structural_channels_min` is read from `p0.yaml` in the tests, and the `need` parameter is
  dropped for the pipeline's own `structural_proposed` (no caller can pass a literal, a
  stricter or a looser minimum); F4 the deliberate rejection record is stated; F5 the
  identifier collections are bounded (`MAX_CHANNELS`, `MAX_PARAMETERS`, pinned to the
  registry's counts, and `MAX_VALUES`); F6 the step-1 entry's "Next" line; F7 the
  parameter-unit string is built as `tools/fitted.py` builds it.
- **Carried on:** #39's nits G1–G6 (`tools/sandbox.py`, a tiny follow-up PR unless step 2
  touches the file); `package_sha256` into the run record; the harness (next PR).
- **Next:** the coordinator's review; then the harness PR (P1's loop as package code, the
  role views with the §3.1 allow-lists, the projected log, the coordinator as code).

**2026-10-27 — Step 2, the harness (branch `claude/p2-agents-harness`, a draft PR cut from
`claude/p2-agents-package`, PR #40, which it depends on).**
- `workflows/p2_multi_agent/agents.py`: the roles on P1's loop (copied from
  `workflows/p1_single_agent/agent.py` at `8f78881`, named in the docstring), each with
  the §3.1 allow-list enforced in its view, the §3.2 turn budget, a grant of evaluations
  and assays; the projected action log with every free-text field redacted and `stored`;
  typed findings checked by code (cited calls, produced values, registry units, the round
  rule); the coordinator as code (QC first; the failed null case's specialists, or all on a
  standing null; design on a conflict; the verifier), the only writer of routing entries;
  one verifier round with the verdict checks (`admissible_alternative`, the hold-out
  citation, D-1) and code's conclusion (§4, step 6); no model free text in `state.json`;
  the offline scripted responder (the arm runs with no model and abstains).
- `configs/workflows/p2_agents.yaml` (`extends: p2.yaml`, the `agents` block) and the six
  role prompts under `configs/workflows/p2_prompts/agents/`; `tools/workflow_config.py`
  (`P2Agents`, `extends`, the jail document's `agents`); `tools/p2_live.py`
  (`P2AgentGateway`: a role's turn checked against its prompt and tools; `config_digest`
  binds the agents block); the entry dispatches on `cfg["agents"]`. The procedural digest
  and both freeze digests are unchanged.
- `tests/test_p2_agents_harness.py`: each guard rail with its negative control, in-process
  on scripted responders, and one jailed offline run through the runner.
- `docs/decisions.md`: the five build choices the note left open.
- **The #40 review's nits, carried (H1–H4), and #39's (G1–G6), since the file is touched:**
  H1 a jailed import of every staged module of the P2 package, with a removed module as the
  control (`tests/test_sandbox_package.py`); H2 **the launch record**: `launch.json` beside
  the workflow's outputs, written by `tools.sandbox.launch` on the privileged side under a
  reserved name of the output sink whenever a package was staged (the entry, its sha256,
  `package_sha256`, the staged modules; the runner is frozen, so not `summary.json`: the
  decisions entry), checked in the jailed runs of both P2 arms and in a probe that tries to
  forge it; H3 the milestones line above on the null table and the signatures; H4 the test
  reads `structural_channels_min` at `attribution.structural_channels_min`. G1 the symlink
  check precedes the bytecode skip (a link named `x.pyc` or `__pycache__` is refused); G2
  nothing is copied into the box, the entry included, until the package has passed every
  check; G3 the copies never follow a link; G4 the deny list equals the forbidden modules,
  the scanner's truth modules and `tools` by assertion; G5 the docstring says where the
  names are checked; G6 the digest test's rename-only control.
- **The coordinator's review of `1486cfb` (2026-10-28 01:40 UTC): FIXES NEEDED, fixed in the
  fourth commit.** Blocking: J0 the arm's seed base (`agents.seeds.base`; `p0.seeds` is per
  step, so every seeded handler died), with a test running every handler once through the
  loop; J1 a silent verifier abstains the run (`abstain:no_verdict`); J2 a `fail` citing a
  `validate` call states its hold-out result, and the D-1 test now executes; J3 the
  proposers' caps are the agent arm's own block (Q8: 200 requests, 10 M tokens, USD 0.50),
  taken by the gateway and the approval check, `p2.yaml`'s freeze untouched. Should-fix:
  J4 a `pass` with no proposal over a failed null abstains (`abstain:no_proposal`); J5
  values at five digits, the record keeps the call's value; J6 the sensor reason and the
  bounds justification are the roles' messages in `messages.jsonl`; J7 `validate`'s output
  hidden from every proposer's projection and `stored`; J8 the planted claim rides a fit's
  `bounds_justification`, with the identity-redact control and a depth-3 case; J9 a real
  extends-chain control. Nits J10–J13: the offline design plan names a catalogue assay and
  fetches the last projected output; the test double has the registry's full output
  shapes; grants are fixed per stage; the quarantine window is `[start, end)`. Decisions
  entry "The agent arm's caps, seeds and conclusion rules".
- **Next:** the coordinator's re-review; then the verifier's second round, the separating
  test and its own registry budget (Q9's caps); then the Q6 cells.

**2026-10-28 — PR #40 merged (`4c190fe`, the lead: "merge 40"); the null rule and the
signatures move into the evidence module (branch `claude/p2-agents-evidence-move`, a
draft PR from `main`).** The coordinator's relay of 00:50 UTC directs the move the design
note §2 names and the #40 review's H3 asked about.
- `workflows/p2_multi_agent/evidence.py` now holds the null rule (the placement helpers,
  NB / NM / NS, the failed channels, `null_table`) and the signatures (`nb_side`, the onset
  test, the feed covariate, early/late, the change points, R3, inhibition, the S1 table),
  with `NEVER_IN_OBJECTIVE`, `BALANCE_STATS` and `Placement`: twenty-nine definitions moved
  out of `workflow.py`, each identical by AST to `main`'s, no other definition changed
  (`docs/decisions.md`, 2026-10-28). The entry imports seventeen names (the fifteen moved
  names its steps use, `Placement` and `admit`); the other thirteen moved names are not
  imported back (L1). `tests/test_p2_workflow.py`, `test_p2_decision_fixes.py` and
  `test_p2_live.py` import the moved names from the evidence module; its import pin admits
  `collections`. Both freeze digests and the pilot configuration digest are unchanged.
- **The coordinator's review of `6a1a158` (2026-10-28 15:05 UTC): PASS WITH NITS (L1–L6).**
  PR #41 merged first (`6702b58`, the lead: "merge 41"); then `origin/main` merged into this
  branch as a merge commit, with the two docs' conflicts resolved in date order and the nits
  folded in: L1 the counts above (seventeen imported, thirteen not; the body and the
  decisions entry say the same); L2 #41 changed the entry's `main()` only, not the import
  block, so the merge touched no line in common (the earlier "import block in common" was
  wrong); L4 the step-2a line above now notes the move; L6
  `tests/test_p2_agents_evidence.py` checks `wf.<name> is ev.<name>` for the fifteen
  re-imported names (and `Placement`), that the thirteen others are not in the entry, with
  a rebinding as the control. L5 needed no action.
- **Next:** the coordinator's check of the merge commit, the lead's "merge 42"; then
  PR #43 (the verifier loop, on `main` once merged); then the Q6 cells.

**2026-10-28 — PR #41 at `57fb759`: PASS WITH NITS (K1–K4, carried). Step 2c: the
verifier's own budget, the second round and the separating test (branch
`claude/p2-agents-verifier`, a draft PR cut from `claude/p2-agents-harness` at `57fb759`,
PR #41, unmerged).**
- **The reserve.** `tools.registry.Registry.reserve`: the verifier's budget
  (`agents.verifier_budget`: 80 evaluations, 1 assay unit per run, §8) is a reserve inside
  the cell's envelope, enforced in the registry through the stub's role tag
  (`tools.call(..., _role=...)`, the server's `role`, `tools.reserves()`); a tagged call is
  refused past its reserve, every other call past the envelope outside the reserves; the
  launcher sets it from the jail document (`tools.sandbox.apply_reserves`), the runner
  untouched. The proposers' grants share the envelope outside the reserve; the report's
  `spend` gives the code steps', the proposers' and the verifier's spend apart. (As first
  built; the lead's ruling of 2026-10-29, below, puts the reserve on top of the envelope.)
- **The gateway** holds the verifier's turns to `agents.verifier_caps` (40 requests, 4 M
  tokens, USD 0.50) and the other roles' to `agents.caps`, the run's caps their sum.
- **Round 2.** A round-1 `fail` runs the named separating test as code through the owning
  role's view on the verifier's reserve (outside every list, invalid or over the reserve:
  `abstain`, annotated), routes the leading proposer and the alternative's claimants to
  respond, then the verifier again; a verdict carries its round; a round the verifier
  leaves without a verdict abstains the run. Prompts say so.
- **K1–K4** (the #41 re-review): the five-digit test uses a value with more digits than
  shown; `require_live_approval` is tested against the agent caps; the standing-null case
  asserts it stands; a fit's narrowing and its justification are recorded after the fit ran.
- Tests: `tests/test_registry_reserve.py` (the registry, the server, the launcher, the
  jail), the harness's round-2, reserve, per-side caps, every-string-argument and K4 tests.
- **The coordinator's review of `e4cbd2e` (23:37 UTC): FIXES NEEDED, fixed in the second
  commit.** M1 (blocking) a verdict citing `validate` carried the hold-out's metrics into
  every proposer's round-2 brief: a proposer now sees the verdict's typed decision and its
  items' labels, rules and calls, never the values, and may cite the verifier's
  `validate` call for its `holdout_failed` flag only (the probe reproduced as a test).
  M2 the verifier-off ablation sets no reserve. M3 the meter is capped at the caller's
  share while a call runs, so an overrunning tool never eats a reserve. M4 the launcher
  writes `spend.json` (the count by reserve tag, from the registry) beside the outputs,
  the report carries each call's tag beside its step, and tests cross-check them. M5 an
  approval record names the run's total caps (`run_caps`), the split bound by the digest.
  M6 the carve-out is recorded as an open question for the lead (Q9). Nits N1–N9: the
  charge record's docstring, the stale "next step's" lines, the logs' shape and the USD
  apportioning stated in decisions, `cost_bound` dropped, `rounds` typed `{1, 2}`, the
  redaction's scope stated, the stub's tag keyword-only, the launcher's clear refusals.
  Pushed as `ea4557e`; full `pytest -q` on it 891 passed, 2 skipped (the unfetched SCADA
  file), 1 h 12 min; ruff clean. The jailed test's M4 cross-check first assumed only the
  verifier's calls are tagged; every call carries its role's tag, and the check now
  matches each privileged tag to the report's.
- **The lead's Q9 ruling, 2026-10-29 (relayed 01:02 UTC): "B", the reserve on top.** The
  verifier's simulator evaluations and assay units are additional to the cell's envelope,
  as Q9's words and the approved note's §7(d) and §8 table say. Built in the registry, not
  the frozen runner: a reserve raises the meter for the tagged role only (`_run_capped`
  lifts the limit by what the reserve holds while a tagged call runs); untagged calls keep
  the full envelope, which never moves for them (`remaining()` and the refusals read the
  envelope with the reserves' spend taken off the meter's total); `apply_reserves` no
  longer refuses a reserve larger than the envelope; `grants_for` shares the whole
  envelope among the proposers; the verifier-off ablation sets no reserve, so that arm's
  budget is P1's exactly. The decisions entry quotes the ruling in place of the open
  question (M6). Tests rewritten for the ruling with their controls (the reserve tests,
  the grants test, the proposer-refused test; a reserve larger than the envelope accepted;
  the envelope unchanged after a tagged spend; no reserve → the old refusals verbatim).
  Full `pytest -q` on the ruling's commit (`b998566`): 891 passed, 2 skipped (the
  unfetched SCADA file), 1 h 17 min, the P0/P1 freeze digests and the procedural P2 among
  them; ruff clean.
- **PR #41 merged (`6702b58`, the lead: "merge 41"); `origin/main` merged into this
  branch as a merge commit (`54ce440`, no conflict, no tree change: the branch carried
  `57fb759`); `tools/runner.py` byte-identical to `main`.** The coordinator's four named
  tests for the ruling (relayed 02:42 UTC), each with its control: a proposer spends the
  whole P1 envelope while the verifier holds its reserve (the same 20 evaluations and the
  same refusal on P1's registry; the reserve then pays a tagged call); the verifier is
  refused past 80 evaluations and past 1 assay unit (the envelope untouched; a 1-unit
  assay passes the gate; the envelope lends no unit); verifier-off sets no reserve (the
  ablation block with the verifier on sets it); with no tagged call the visible
  `calls.jsonl` is byte-identical with and without a reserve and the truth-side log
  identical but for its timestamps (a tagged call changes both), plus the harness-level
  assay-unit test on the fake, and **`tests/test_p2_freeze.py`** (marker `p2_freeze`,
  deselected): the procedural P2 cell of the jailed test run at `origin/main` and at the
  head, back to back, the visible call projections and the verdict equal, the agent arm
  on the same cell as the control (run once here: 1 passed, 37 min). Full `pytest -q` on
  the tests' commit: 895 passed, 2 skipped, 1 h 18 min; ruff clean.
- **The coordinator's review of `b998566` with `86b068d` (08:15 UTC, relayed 10:33):
  FIXES NEEDED, one blocking.** M1–M6 and N1, N3–N9 confirmed fixed; ruling B in the
  registry, the runner untouched, P0/P1/procedural-P2 logs byte-identical end to end.
  **S2 (blocking):** the agent arm's state wrote `simulator_evals_used` and
  `assay_units_used` as the envelope's total less its remainder, which under B leaves out
  the reserve's spend, and the frozen `eval/efficiency.py` flags that as
  `self_report_mismatch` against the meter (the reviewer's probe: 171 against 172). Fixed
  workflow-side: `spent_in_all` adds every reserve's spend from `tools.reserves()`; a test
  where the verifier spends three evaluations and the assay unit shows the state equal to
  the meter, with the envelope-only report as the control; the jailed agent run asserts
  the state's `*_used` equal the runner's summary from the meter. The decisions entry
  records that `simulator_evals_fraction` can exceed 1 for the agent arm, up to
  (E + 80) / E, and how Family C reads it. **S1 remainder:** a real-cell test spends the
  reserve's assay unit with a tagged call, shows the envelope's units untouched, and a
  second tagged assay refused because the first was booked (the control: an untagged
  assay draws on the envelope). **Nits:** N2 the gateway docstring; N10 the attribution
  is the harness's, a forged tag's reach and the privileged guarantee (untagged ≤
  envelope, tagged ≤ reserve), in decisions; N11 the M1 information-flow rule in
  decisions and the round-2 paragraph corrected; the "in addition to" sentence reworded.
  Full `pytest -q` on the fix: 897 passed, 2 skipped, 1 h 28 min; ruff clean.
- **`c785d43` PASSES review** (the coordinator, 19:45 UTC: S2 and S1 fixed, every mutation
  killed, the nits done). PR #42 merged (`e3eafd8`, the lead: "merge 42"); `origin/main`
  merged into the branch as a merge commit (`8815179`, the two docs' conflicts resolved in
  date order, nothing else changed; the P2, harness, reserve, sandbox and isolation suites
  208 passed). **PR #43 merged at `01d78ac` (the lead: "merge 43", 23:20 UTC).** `main`
  now carries the verifier's own budget under ruling B, the second round and the
  separating test.
- **The lead's answers on PR #44's proposal, 2026-10-30 (relayed 11:03 UTC), verbatim:
  "Yes to all three".** (1) The order is A then B: the agent arm's frozen record first,
  then the Q6 cells. (2) The prompts are frozen as they stand after #43; no prompt change
  before the freeze. (3) "merge 44" once this line matches the order.
- **Next:** (1) the agent arm's own frozen record (§6) before any live run: the `frozen`
  block in `configs/workflows/p2_agents.yaml`, `check_p2_frozen` and
  `frozen_record_sha256` covering it, a test per frozen item with its control, the
  procedural digest `cf59bcbb…f404` and the pilot approval unchanged, a decisions entry
  quoting the lead's word and date; no frozen file touched; a draft PR from `main` once
  #44 merges. (2) The Q6 development cells (S7-01 at B/A, B/B, B/C; S7-02 at A/C; two
  seeds each) registered as the H4 development cells with their code-only floor beside
  `reports/p2_power/`. Then the pilot, only on a new approval record the lead approves.

**2026-10-30 — Item A: the agent arm's own frozen record (design note §6; branch
`claude/p2-agents-freeze`, PR #45, a draft PR cut from `claude/p2-agents-milestones`, PR
#44, since merged at `0e71b0f` and merged back in as `8031afa`; the open PR when it was
cut was #44, docs only).** The
lead's "Yes to all three" (11:03 UTC): the record first, the prompts as they stand after
#43.
- `configs/workflows/p2_agents.yaml` gains `agents.frozen` (dated 2026-10-30, the lead's
  word quoted): each role's prompt, the twelve message and finding schemas and each role's
  tool specifications by sha256; the allow-list, the turn budgets, the round limit, the
  projection rule (its bound and the redaction rule's digest), P1's model block and the
  three cap blocks. `tools/workflow_config.py`: `P2AgentsFrozen`; the jail document drops
  the record as it drops the caps.
- `tools/p2_live.py`: `agent_frozen_digests`, `check_p2_agents_frozen` (the committed
  record, then every item in order), called from `check_p2_frozen` for any configuration
  with the arm, so the frozen runner is untouched; `frozen_record_sha256(config)` names
  both records for the agent arm and the procedural record alone otherwise (the pilot's
  approval and `cf59bcbb…f404` unchanged; the procedural record's digest `c58306b4…40a0`
  unchanged).
- `tests/test_p2_agents_freeze.py`: the committed record passes and names every item; the
  procedural freeze digest, the pilot approval and its pilot configuration digest
  (`cf59bcbb…f404`) and the procedural configuration's own digest (`def3c42b…`) unchanged;
  each configuration item changed is refused on a copy (prompt, allow-list, turn budget,
  round limit, projection bound, each cap block), and the copy's own edited record is
  refused as not the committed one; a missing record and the procedural arm; a schema, a
  tool specification and each part of the redaction rule changed in the code; the P1 model
  check; the runner refuses before any launch, offline. `docs/decisions.md`: the entry.
- No frozen file touched: `p2.yaml`, `tools/runner.py`, `tools/llm.py`, `tools/impl/`,
  `sim/`, `scenarios/`, `eval/`, P0 and P1 as they were.
- **The coordinator's review of `8031afa` (19:32 UTC): PASS WITH NITS, nothing blocks.**
  Every §6 item recorded and recomputed; the prompt digests equal the files at `01d78ac`;
  every item trips the freeze; the procedural digests unchanged; an agent approval binds
  the agent freeze and the total caps. Fixed in one commit: S1 a test that the set of
  frozen schemas is itself frozen (one dropped, one added, each refused); S2 a `preview`
  case beside `max_points`; N1 the agent-side model check tested directly and its reason
  noted (through `check_p2_frozen` the procedural check fires first); N2 the digests named
  rightly (`cf59bcbb…f404` is the pilot configuration's, `def3c42b…` the procedural
  configuration's own, both unchanged and pinned); N3 this entry's #44 line; N4 a run of
  the arm records `agents_frozen_sha256` in its provenance; N5 the agent configuration
  digest's move stated. Held for the lead: whether the freeze also covers the
  coordinator-as-code rule tables (`CLAIMS_FOR_LABEL`, `ROUND_TWO_ONLY_CLAIMS`, the
  `SPECIALISTS` order); not built until the lead's word.
- **PR #45 merged at `49df0dc` (the lead, 2026-11-01: "merge 45, and yes to the rule
  tables").**

**2026-11-01 — The coordinator's rule tables join the agent record (branch
`claude/p2-agents-rule-freeze`, a draft PR from `main` at `49df0dc`; no other P2 PR open).**
- `agents.frozen.rules_sha256`: the digest of `tools.p2_live.agent_rule_tables()`, checked
  by `check_p2_agents_frozen` before every run of the arm, offline included: `CLAIMS_FOR_LABEL`,
  `ROUND_TWO_ONLY_CLAIMS`, `SPECIALISTS` in order, `VERIFIER`, `CONFIDENCE_ORDER` (moved
  from an inline literal, same value), `P0_ORDER`, `ABSTAIN_LABEL`, `RULE`, and the null
  rule's `NEVER_IN_OBJECTIVE` and `BALANCE_STATS`. The admission and conclusion functions
  hold no table (the Q13/Q14 threshold is `p0.yaml`'s, frozen with P0); the patterns and
  bounds are in the frozen schemas. The record is re-dated 2026-11-01.
- `frozen_record_sha256(arm)` moves `2089b2e2…` → `b373dfaf…`; the procedural
  `c58306b4…`, the pilot `cf59bcbb…` and the procedural configuration's `def3c42b…`
  unchanged (tested).
- Tests: the tables named and their digest in the committed record; each table changed in
  the code refused, with the committed code as the control and restored passing; P0's
  order and the null rule's constants likewise, the procedural arm unaffected.
  `docs/decisions.md`: the entry with what is in, what is not and why. Full `pytest -q`:
  927 passed, 2 skipped (the unfetched SCADA file), 1 h 40 min; ruff clean.
- **The review of `9f5ffed` (2026-11-02, after main came in with the CI fix): fixed.**
  The decisions entry gave the agent configuration digest as `bb94a670…`, the value before
  the record was re-dated; it is `85a608b8…1ec7`, now pinned by test. The record's class
  docstring and the design note §6 name the rule tables. Held for the lead: whether the
  coordinator's round-1 routing and the related inline rules join the frozen tables.
- **The lead's word on the routing rules, 2026-11-03: "a", freeze them.** The coordinator's
  round-1 order, the null-case routes (with their gate role), data quality first, design on
  conflict and the conflict's minimum, the round-2 responder exclusion of design, the assay
  holder, the operator-notes roles and the tools never a separating test are named
  constants in `agents.py` (behaviour unchanged: the harness tests pass unchanged) and in
  `agent_rule_tables()`. `SPECIALISTS` is described as the round-2 responder and
  test-owner order. The record is re-dated 2026-11-03; `frozen_record_sha256(arm)`
  `b373dfaf…` → `2ed56ecf…`, `config_digest(arm)` `85a608b8…` → `ba8efb16…`; the
  procedural digests unchanged. A mutation test per constant, and a behavioural test of
  the design exclusion in `responders_for`. `docs/decisions.md`: the entry.
- **The review of `0f11477` (2026-11-03): B3 fixed.** The leading claim's label tie-break
  (a `none` claim after every label at equal confidence) was an inline rule that decides
  the label; it is `LABEL_TIE_BREAK = (*P0_ORDER, "none")`, in the rule tables, with two
  mutation tests and a behavioural test. The coverage test derives the tables from
  `agent_rule_tables()`. The design note §6 says routing. Final digests:
  `frozen_record_sha256(arm)` `501893b3…`, `config_digest(arm)` `618f4825…`,
  `rules_sha256` `0aadaf43…`; the procedural ones unchanged.
- **Next:** the coordinator's check of this commit; then item B, the Q6 cells, in its own PR.

**2026-11-03 — Item B: the Q6 (H4) development cells, offline (branch `claude/p2-q6-cells`,
a draft PR cut from `main` at `f72fb9e`, #46's merge; no open PR when it was cut).** The
coordinator's relay of 05:20 UTC, on the lead's 2026-10-30 "Yes to all three" (A then B).
- `scripts/p2_power.py`: `H4_CELLS` (S7-01 at B/A, B/B, B/C; S7-02 at A/C), replicates 0
  and 1, both arms offline (`h4-run`, `h4-report`), each arm in its own run store; the
  records name the frozen digests checked before each run, the observations' digest and
  `calls.jsonl`'s (clock out). `reports/p2_power/h4_cells.json` and `h4_summary.md`;
  `cells.json` and `summary.md` unchanged. No frozen file touched; no digest moved; no
  model call.
- Outcomes: the procedural floor 0 of 8 (`none` 6, `parameter` 2 on S7-01 B/B and B/C
  seed 0, wrong); the agent arm `abstain` 8 of 8 (its offline verifier); neither true
  fault admitted in any run; the null stands on 10 of 16 runs (every seed-1 run and both
  S7-02 seeds, both arms). Seeds: both arms saw byte-identical observations; the two seeds
  of each cell differ.
- Tests (`tests/test_p2_h4_cells.py`): the cells, the two-fault labels and their
  claimants, the hit counted on the outcome, the seed checks (with a control), the calls
  digest (with a control), the frozen check for each arm and its refusal of a moved
  record (with a control), every committed run frozen and offline, each cell regenerated
  from its seed to the committed observation fingerprint (sums within 1e-4: a generated
  run is machine-bound to the last bits, as CI's first run showed; the other seed is
  outside it), one seed generated twice to identical bytes on one machine, and the jailed
  agent arm twice from one seed on a shortened S7-01 B/B.
- N8 (the review of #46): the role-name tie-break routes a round-2 `fail` between equal
  `none` claims; wording fixed in `tools/p2_live.py` and the 2026-11-03 decisions entry,
  a behavioural test with a control; no digest moves.
- Proposed to the coordinator (decisions entry): both arms as the floor; replicates 0/1 as
  the two seeds; a hit is either fault, with `truth_admitted` beside it.
- **Next:** the coordinator's review of this PR; then the agent pilot, only on a new
  approval record the lead approves.
- **PR #48 merged at `457b3a0` (the lead: "merge 48, and a", 5 Nov ~17:14 UTC; relayed
  8 Nov).** The review (PASS WITH NITS): S7-01 B/B seed 0 regenerated byte-identically in
  both arms; no truth-store read and no live path; the abstains are the offline verifier's;
  the four interpretations sound. Nits N1–N3 below.

**2026-11-08 — Q-H4 "a": the agent arm names both faults (branch
`claude/p2-agents-secondary-labels`, a draft PR cut from `main` at `457b3a0`, #48's merge; no
open PR when it was cut).** The lead's "a" (5 Nov): the agent arm may name both faults.
- `agents.py`: `conclude` writes `secondary_labels` by the procedural rule, read as the
  other admitted claims (a permitted role's claim, admitted by the code), less the label
  and `none`, in `LABEL_TIE_BREAK` order; on a pass of a claim only, never on `none` or an
  abstention; code writes them. `admitted_claims` factors the ranking `leading` used;
  the report carries `secondary_labels`. Not a table (a derivation from frozen tables).
- The agent record re-dated 2026-11-08 with the ruling in its `word`:
  `frozen_record_sha256(arm)` `501893b3…` → `b02f19c7…`, `config_digest(arm)` `618f4825…`
  → `30752c9d…`, `agents_frozen_sha256` `8a8ab73d…` → `959b48b4…`; `rules_sha256` and the
  procedural `c58306b4…`, `def3c42b…`, `cf59bcbb…` unchanged (tested).
- Tests with controls: two-fault admission → both labels; one claim → none; label order and
  the admission gate; abstain, `fail:none`, a leading `none` → none.
- The #48 nits in the same PR: N1 the H4 scores are eval's `primary_in_truth` and
  `attribution_exact` (set-exact) by name, the "one label" premise corrected in
  `decisions.md`, `h4_summary.md` and `p2_power.py`; N2 `git_commit` on every row; N3
  `llm_calls_jsonl` absent in every offline run, recorded and asserted. The H4 cells were
  not re-run (an abstaining run's record cannot change); the committed records name the
  2026-11-03 record they passed, pinned beside today's.
- **Next:** the coordinator's review; then the agent pilot, only on a new approval record
  the lead approves.
- **PR #49 merged at `b273067` (the lead: "merge 49", 10 Nov).** The review (PASS WITH
  NITS): the secondary rule matched `workflow.py` on constructed cases; mutations caught;
  digests as stated; no live path. Nits N-a–N-d below.

**2026-11-10 — The #49 nits (branch `claude/p2-secondary-labels-nits`, a draft PR cut from
`main` at `b273067`; no open PR when it was cut; docs and tests only, no digest moves).**
- N-a: "the procedural arm's rule" over-stated it. `workflow.py` writes its secondary line
  unconditionally, so a procedural `none` pass over admitted labels carries them; the agent
  arm writes `[]` on `none`. The arms are identical on a pass of a claim and differ on a
  `none` pass; the agent arm's choice is right (a `none` pass names no fault). Said so in
  the 2026-11-08 decisions entry, the `secondary_labels` docstring and the `conclude`
  comment.
- N-b: the Alternatives list the refused Q-H4 option (b), the single label scored on
  `primary_in_truth` with the asymmetry stated, and why it was refused.
- N-c: a behavioural test with a control that the `CLAIMS_FOR_LABEL` filter holds for
  secondaries: an `influent` claim from calibration is not written, the same claim from
  the influent role is, and with calibration permitted the calibration claim is.
- N-d (noted, not changed): the arm writes confidence `single` with several admitted
  claims where `workflow.py` writes `multiple`; under "Known differences", put to the lead
  by the coordinator.
- **The live pilot waits** on a new approval record the lead approves (the agent freeze
  `b02f19c7…95ba`, `gpt-5.6-luna`, the caps, the cells); a draft is prepared outside the
  repository and is committed only on the lead's word. No live call.
- **Next:** the coordinator's review of this PR; the approval record on the lead's word;
  then the pilot.
- **PR #50 merged at `1a28939` (the lead: "merge 50, approve the pilot, and match",
  2026-11-11 ~00:53 UTC; relayed 00:58).**

**2026-11-11 — "match": the agent arm's confidence by the procedural rule (branch
`claude/p2-agents-confidence-match`, a draft PR cut from `main` at `1a28939`; no open PR
when it was cut).** The lead's "match" answers the #49 review's N-d.
- `agents.py`, one line in `conclude`: `single` for one admitted label, `multiple` for
  more, by the label set the arm writes (the label and its secondaries), which on a pass
  of a claim is the procedural arm's `len(admitted)`; equal on five constructed cases
  (tested). Abstain (0) and `none` unchanged, tested with a control.
- The agent record re-dated 2026-11-11 with the ruling in its `word`:
  `frozen_record_sha256(arm)` `b02f19c7…` → `58f7fd5c…`, `config_digest(arm)`
  `30752c9d…` → `26e4302f…`, `agents_frozen_sha256` `959b48b4…` → `a2427dbb…`;
  `rules_sha256` and the procedural `c58306b4…`, `def3c42b…`, `cf59bcbb…` unchanged
  (tested). The H4 cells not re-run (abstentions cannot change); "today's" pin updated.
- **The pilot is approved** (the lead's "approve the pilot"): the agent freeze (the new
  digest), `gpt-5.6-luna`, caps USD 1.00 / 240 requests / 14 M tokens per run (proposers
  0.50/200/10 M, verifier 0.50/40/4 M), the 8 H4 runs (S7-01 B/A, B/B, B/C; S7-02 A/C;
  replicates 0 and 1), descriptive only. The approval-record PR follows this PR's merge;
  no live call before the record PR is merged and the coordinator relays the go.
- **Next:** the coordinator's review; then the approval-record PR from the new `main`;
  then the pilot on the go.
- **PR #51 merged at `09134eb` (the lead: "merge 51", 11 Nov ~08:55 UTC).** The review:
  PASS; the digests recomputed on `main` equal `58f7fd5c…f155` / `26e4302f…984e`.

**2026-11-11 — The approval record of the agent pilot (branch
`claude/p2-agents-live-approval`, a draft PR cut from `main` at `09134eb`; no open PR when
it was cut).** The lead's "approve the pilot" (in "merge 50, approve the pilot, and match").
- `configs/workflows/p2_live_approval.yaml`: the agent freeze `58f7fd5c…` and configuration
  `26e4302f…` (recomputed, equal to the coordinator's), `gpt-5.6-luna`, caps USD 1.00 / 240
  / 14 M per run (proposers 0.50/200/10 M, verifier 0.50/40/4 M), the 8 H4 runs, the fresh
  store, the lead's words verbatim with the relay times; its digest `67422d5b…`. The
  procedural pilot's record archived byte for byte as `p2_live_approval_procedural_pilot3.yaml`.
- Tests with controls (`tests/test_p2_agents_approval.py`): accepted for all 8 runs;
  refused on the previous agent freeze, the procedural freeze, other caps, a tampered
  digest, an unlisted run, another store, the procedural configuration.
- No live call. No frozen file touched; no digest moves.
- **Next:** the coordinator's review and the lead's word; the live driver PR (the arm on
  the H4 cells, live, with the approval check per run); then the pilot on the go.
- **PR #52 merged at `c13eaed` (the lead: "merge 52", 11 Nov).** The review: PASS.

**2026-11-11 — The live driver (branch `claude/p2-agents-live-driver`, a draft PR cut from
`main` at `c13eaed`; no open PR when it was cut).** `scripts/p2_agents_pilot.py`: the agent
arm live on the approval record's eight H4 runs in the store the record names; per run,
the lead's approval of that run and store, the frozen check and a fresh-store check before
any client; the runner's own checks and the one live client after; every call through the
agent gateway under the configured caps and logged; the record per run (labels, confidence,
eval's two scores from the scenario's truth, spend in total and per role, cap refusals,
finished); no live rerun; a USD 8.00 ledger stop. `run --dry-run --store DIR` goes through
every gate and the whole run offline in a scratch store and builds no client. Ten tests, all
offline (the live client a spy): the dry run jailed on a shortened cell; the live flow
mocked end to end; a cap hit recorded; refusals before any client. Decisions entry. No
frozen file touched; no digest moves; no live call.
- **Next:** the coordinator's review and the lead's word; then, on the go, the dry run, the
  eight live runs, the report, and the records committed as the offline H4 PR's were.

**2026-11-11 — The live pilot, first and second starts (no PR).** The dry run on `main` at
`311c253` passed: 8 of 8 abstained offline, with no refusal. The first live start (18:04
UTC) ran S7-01 B/A r0 with every call refused for credits ("You have no credits
remaining"), and the driver scored it as an abstain. The session stopped the driver 42 s
into r1, and the store was set aside as `p2_agents_pilot_store.void_nocredits`. After the
owner added credits, the second start (22:27 UTC) made 14 successful calls before a
container restart at about 23:35 UTC killed the driver mid-run. Both were reported on PR
#53.

**2026-11-12 — The driver fix on the lead's "B" (branch `p2-pilot-driver-fix-b`, a draft PR
cut from `main` at `311c253`; no open PR when it was cut).** Changes to
`scripts/p2_agents_pilot.py`:
- An unreachable model (a credit, auth, quota or permission error on any attempt, or every
  attempt failing) is recorded unfinished with the error quoted, prints STOP and stops the
  pilot.
- A run cut off by a restart is set aside whole under `set_aside/`, recorded in
  `restarts.jsonl`, and redone once through every gate. A second interruption is
  unfinished and stops the pilot.
- The ledger charges a set-aside run its whole cap, so the ceiling never resets.

Eleven new test cases (nine functions; the driver suite is 21), all offline, with controls;
each guard is mutation-checked. Decisions entry.
No frozen file touched; no digest moves; no live call.
- **Next:** the coordinator's review and the lead's word. Then, on the go: set both
  current stores aside, run the dry run, run the live pilot in a fresh store at the
  approved path, then `report` and the results PR.

**2026-11-13 to 2026-11-16 — The live pilot, third start, stopped (no PR).**
- The dry run on `main` at `14c220f` passed 8 of 8 offline.
- Live start at 02:48 UTC on 13 Nov. S7-01 B/A r0 and r1 finished, both
  `abstain:no_verdict`, USD 0.122 and 0.102.
- A container restart killed S7-01 B/B r0. It was set aside and redone once under "B", with
  USD 1.00 charged.
- A second restart killed the redo. On 16 Nov the driver recorded it unfinished and printed
  STOP. Ledger: USD 1.2241.
- The root cause of the abstentions was found and posted on PR #53: the `emit_finding`
  schema's references dangled as sent.

**2026-11-17 — The emit_finding schema fix (branch `claude/p2-agents-emit-finding-schema`,
a draft PR cut from `main` at `14c220f`; no open PR when it was cut).** This follows the
lead's "stop, and yes to the fix". The store at `/home/user/p2_agents_pilot_store` is kept
as it is.
- The finding's `$defs` are hoisted to the root of each role's `emit_finding` parameters.
- A refusal names every schema error, up to 20.
- The agent freeze is re-dated 2026-11-17 and its six tool digests move:
  `frozen_record_sha256(arm)` `58f7fd5c…` → `d167f1e4…`, `config_digest(arm)` `26e4302f…` →
  `efebeff5…`. The procedural digests do not move.
- New offline tests with controls, including a schema-only scripted model; both fixes are
  mutation-checked. Decisions entry.
- No live call. The approval tests fail until the approval record names the new freeze.
- **Next:** the coordinator's review and the lead's word to merge. Then a separate PR
  renewing the approval record, then a one-run live smoke test, then the eight runs, each
  on the lead's word relayed by the coordinator.

**2026-11-18 — "fold" (new commits on PR #55's branch; no rebase).**
- The approval record is renewed for the new freeze (`d167f1e4…` / `efebeff5…`) and a fresh
  store, `/home/user/p2_agents_pilot2_store`, with the digest `96db9a43…`. The record of
  2026-11-11 is archived as `p2_live_approval_agents_pilot1.yaml`.
- A smoke option, `run --live --max-runs N`, stops cleanly between runs. It is tested offline,
  with mutation checks.
- The full suite runs offline and green. Decisions entry.
- No live call. Both old stores are untouched.
- **Next:** the lead's merge of #55, then the coordinator's go. At the go, the old stores are
  set aside under recorded names and `run --live --max-runs 1` runs once in the new store.
  The remaining seven runs follow, each on the lead's word.

**2026-11-18 to 2026-11-22 — The smoke run, then the stop and the redesign note (branch
`claude/p2-agents-redesign-note`, a draft PR cut from `main` at `4033a2d`; no open PR when it
was cut).**
- 18 Nov, on the coordinator's go after #55 merged:
  - the store of 13–16 Nov was set aside as
    `/home/user/p2_agents_pilot_void/2026-11-13T0248Z_pilot1_noverdict`;
  - the dry run passed 8 of 8 offline;
  - `run --live --max-runs 1` ran S7-01 B/A r0 (`run_45be0bcd18b9`) and ended on its PAUSE line:
    `abstain:no_proposal`, USD 0.068947, 33 requests, 911,979 tokens, no cap hit, 6,021 s.
    Result posted on #53.
- 22 Nov, the lead's "Redesign note": the remaining seven runs are stopped.
  `docs/p2_agents_redesign.md` checks the coordinator's findings A1–C15 (all hold), tabulates
  reachability (0 of 8 H4 runs can reach a correct label), and puts the admission question to
  the lead with options (a)/(b)/(c), recommending (c). Decisions entry.
- No code, config or test changes. No live call. The stores are untouched.
- **Blocked on:** the lead's ruling on the note's §10 questions.
- **Next:** on the ruling, the order of work in the note's §8. That begins with the model double
  that reads only what a live model is sent, and the `none` reachability test.

**2026-11-30 — The rebuild under option (c) begins: PR 1, the wire-only model double
(branch `claude/p2-agents-rebuild-1-wire-double`, a draft PR cut from `main` at `4863d23`; no
open PR when it was cut).** This follows the lead's "merge 56, and c with the coordinator's
conditions". C1–C5 are recorded verbatim in the decisions entry.
- `tests/p2_model_double.py`: `WireDouble`, a `ModelClient` that reads only the request as the
  provider receives it (`to_responses_request`), names its role from the prompt, checks its
  own acts against the sent tools and schemas, and answers through `from_responses_output`.
- Its two guards, each with negative controls: a source check, and a call profile that raises
  `WireLeak`.
- `none` reachable end to end through the real admission, with no stub of `admit_agent`:
  - in-process through `P2AgentGateway` (`tests/test_p2_agents_double.py`);
  - on a generated S0-01 B/B cell (60 days) through the runner and the jail
    (`tests/test_p2_agents_reach.py`).
  - Controls: the verifier abstaining, and a failed null.
- No workflow code, configuration or frozen digest moves. The procedural digests
  `c58306b4…40a0`, `def3c42b…ba36` and `cf59bcbb…f404` are recomputed unchanged.
- No live call. The stores are untouched.
- **Next:** the coordinator's review. Then §8 PR 2, the citations (B7, B8). PR 5, the
  calibration, waits on the compute estimate in this PR's description.

**2026-11-30 — PR 2 of the rebuild, the citations (B7, B8, D2)
(branch `claude/p2-agents-rebuild-2-citations`, a draft PR cut from `main` at `64da271`; no
open PR when it was cut).** This follows the lead's "merge 57, yes to all three". The three
points are recorded verbatim in the decisions entry.
- **B7:** citable keys are the shown keys. Every response lists `citable` and `not_citable`,
  and an unknown key's refusal names the valid keys (at most 20).
- **B8:** the code steps' outputs are kept by `CodeRecorder` (a subclass in `agents.py`;
  `workflow.py` is unchanged), copied in with origin `code`, fetchable with `stored`, and
  citable.
- **D2:** a call with nothing citable says so.
- **Tests:**
  - `tests/test_p2_agents_citations.py`, 8 tests through the WireDouble and the real gateway,
    each with its control;
  - `tests/test_p2_agents_reach.py` now also checks every fetched code output of the real
    tools on S0-01 B/B, and `none` is still reached.
- **Frozen digests:** the agent arm's frozen record does not move. P0, P1 and the procedural P2
  digests are recomputed unchanged. No live call.
- **Next:** the coordinator's review. Then §8 PR 3, quarantine as a mask (B9).

**2026-11-30 — PR 3 of the rebuild, the quarantine as a mask (B9)
(branch `claude/p2-agents-rebuild-3-quarantine`, cut from `main` at `4778f4a`; no open PR when it
was cut).** This follows the lead's "merge 58".
- **B9:**
  - a role's quarantine is a mask the fits, the objective and the diagnostics read through,
    and the series are never written;
  - a floor of 4 calibration samples (drop a whole sensor with `excluded`);
  - `raw: true` on `inspect_record`, `data_qc` and `residual_diag`, kept in the call's
    arguments;
  - an objective floor of one sensor with a hold-out sample;
  - `reset: true` lifts the mask and is logged as a reversal.
- **Tests:** `tests/test_p2_agents_quarantine.py`, 4 tests through the WireDouble and the real
  gateway, each with its control. Five mutations, one per rule, are each caught.
- **Frozen digests:** five roles' `tools_sha256` moved, and so did the agent record's digests
  (the decisions entry lists each). P0, P1 and the procedural P2 digests are recomputed
  unchanged. No live call.
- **The approval (option (a), the lead's "do it", 2026-12-01):**
  - the committed live approval names the previous agent record and is refused against the
    new one, and tests show it (no live run can start);
  - every approval check and its control now runs on the same record bound to the current
    freeze by the real digest code, in `tmp_path`;
  - the approval-checking code is unchanged;
  - at the re-freeze, when the lead renews the approval, the tests on the committed record
    return to asserting it is accepted. This is put to the
  coordinator on #53 with three options; the PR opens once they rule.
- **Next (the lead's "do it", 2026-12-01):** the coordinator's review. The power study of the
  per-label admission tests comes first, ahead of §8 PRs 4, 6 and 7.

**2026-12-02/03 — the power study of the per-label admission tests
(branch `claude/p2-label-power-study`, cut from `b5dca1c`; no open PR when it was cut).** This
follows the lead's "do it" of 2026-12-01, point 1: the study comes ahead of §8 PRs 4, 6 and 7.
Offline throughout; no model call.
- **The code:** `scripts/p2_label_tests.py`. Nine statistics, one or two per label, each from
  registry tool outputs only and each taking its extreme over every target (C2). One run per
  process, one file per (cell, seed), a rerun skips what is finished, and each run's snapshot
  is kept so a statistic is recomputed without a rerun.
- **The calibration (the coordinator's fix of 2026-12-02, decisions entry of that date):** each
  statistic is a robust z against the clean runs, a run's score is its largest z, and the
  threshold is the second-largest leave-one-out clean score. A new clean run raises a label
  with probability at most 2/(n+1). The replaced clean-rank rule fails the same test (57% at
  n = 10) and is kept only as that test's control.
- **Tests:** `tests/test_p2_label_tests.py`, 18 tests, each with its control.
- **Stage 1, in progress:** B/B at 52 of 70 runs when this was written; C/B and A/A follow.
  Stage 2 (40 clean seeds per cell) was stopped at 03:35 UTC on 3 Dec with 14 clean B/A runs
  finished, after the lead's "launch" of the fast-diagnoser bake-off (decisions, 2026-12-03).
- **The first B/B look (10 clean, 42 faulted; indicative only, bound 18.2%):** the true label
  is raised on 0 of 42 faulted runs, a wrong label on 7 (6 of them `parameter`), and 1 of 10
  clean runs is flagged in sample (3 of 10 cross-validated). **None of the four labels with
  faulted seeds so far has power at B/B.** The statistics were not changed after seeing this.
- **One seed cannot be generated:** S3-03 at B/B, replicate 12. The simulator refuses it
  (`no flow passes through the declared buffer in its first window`): that seed's delivery
  draw puts no high-strength waste at plant B in the first 30 days. The simulator was not
  changed and no seed was substituted, so that cell has 4 faulted seeds.
- **Interruptions:** push was refused (403) from 14:34 UTC on 2 Dec to 03:17 UTC on 3 Dec, so
  the patch and the raw statistics went to #53 as a comment; the container restarted after
  18:55 UTC on 2 Dec and the workers were restarted at 02:45 UTC, with no finished run lost.
- **Blocked:** nothing. **Not done:** the committed `reports/p2_label_tests/` table (it is
  written when a cell completes), C/B, A/A. §8 PRs 4, 6 and 7 are paused until the bake-off
  reports.
- **Next:** the B/B table on #53 when its 70 runs are done, then C/B and A/A. The statistics
  are not to be tuned: stage 1 is the generic baseline the bake-off session
  (cut from this branch at `b8ff888`, replicates 200 to 339) is compared against.

### Session 2026-12-03 — the P3 bake-off: fast, purpose-built diagnosers (`claude/p3-fast-diagnosers-bakeoff`, from the unmerged `claude/p2-label-power-study` at `b8ff888`; draft PR #60; work in progress)

*"P3" here is the fast diagnosers, not the proposal's deferred reinforcement-learning P3
(decisions, 2026-12-03). A component session; the coordinator is
`session_01Cu6G2kQjP2QSzvtkyP8cPr`. No model call.*

- **Done.**
  - `scripts/p3_bakeoff/`: a restart-safe observation generator (development replicates
    200–239, final test 300–339, nine held-out variants built in memory), the visible-run
    loader, and the launch's methods 1 to 3: virtual pH by charge balance, the
    cadence-searching recalibration sawtooth filter (plus flatline, step, drift), and
    balance triangulation (a per-run feed-to-gas regression, feed-assay windows and trends,
    missingness, levels).
  - The scoring side: the power study's clean-only calibration with a naming margin, tables
    per fault type beside P0, a compact per-run CSV.
  - Method 5, the fast stand-in (`fastsim.py`): 67 times faster than `sim/` on a 200-day
    Plant B truth at 2.4% of the declared noise (208 times at 10%); the right-hand side
    agrees with `sim.adm1`'s to 1e-12.
  - Method 6, personal clean twins (`twins.py`, `twin_stats.py`): about 0.15 s per twin.
  - Tests: `tests/test_p3_bakeoff_isolation.py` (rule 1, with negative controls),
    `tests/test_p3_fastsim.py`, `tests/test_p3_bakeoff_methods.py`.
- **First result (development seeds, B/B, methods 1–3, naming margin 1.5; indicative).**
  94 of 480 faulted runs named right, 1 wrong (precision 98.9%), 0 of 80 clean runs named.
  P0 on the same cell: 1 of 9 scenarios. The nine generic statistics: 0 of 42 (the launch
  brief's figure).
- **Also built:** method 7, the sensitivity-signature decomposition (`signatures.py`);
  method 8, the assay arbiter behind a metered desk (`arbiter.py`); method 9, the combiner
  (`combiner.py`: a selection rule, one joint threshold, a naming margin frozen at 1.75);
  and the frozen-detector final path (`final.py`).
- **Final test (replicates 300–339, scored once, detectors frozen on development seeds).**
  - Methods 1–3, four cells: 317 right, 5 wrong (98.4%); 0 of 320 clean runs named.
    Per cell: B/B 74 right / 1 wrong, C/B 77 / 2 (97.5%, under the target), B/C 131 / 2,
    B/A 35 / 0. Coverage 15%, 16%, 27% and 7%.
  - With methods 6–7 at the two tier-B cells: B/B 90 / 1, C/B 153 / 0 (coverage 19% and
    32%). They add the biomass fault at tier B, and on plant C the mislabelled feed and
    the 8% gas-meter step.
  - Held-out variants (replicates 300–319, not independent of the final test): 92 right,
    2 wrong, model-free; the two wrong are the same two seeds that were wrong above.
  - Without the margin the clean rate on fresh seeds is 4.2% (6.3% at B/C), above the
    rule's 2.5%: the statistic list was chosen on the development seeds.
  - The arbiter settles under 10% of band cases: most suspect a sensor or a parameter,
    for which no single assay helps.
  - One generator failure, listed and skipped: `S4-02` plant B replicate 326 (the known
    buffer issue).
- **What does not work on fresh seeds:** S5-02 (its signature is 0.7 of the twins'
  scatter), S6-02 (the record is unchanged), S3-02, the gas-meter step on plant B, the
  moisture drift, mixing and missingness at tier B, and everything but the pH drift at
  tier A. A reported second label is wrong on 7 of 153 named C/B runs.
- **Blocked / open (both put to the coordinator on PR #60).**
  - Whether a diagnoser may know which extensions the fitted model carries (S6-02).
  - Whether the twins may draw from the generator's declared statistics.
- **Next.** The coordinator's review. If the work continues: the explain-away for the
  twin step statistics; mis-logs and unrecorded deliveries in the twins (their null is
  under-dispersed for time-structured statistics); the model-based methods on B/C and
  B/A; fresh replicates for the variants.

#### Follow-up, same session — the coordinator's ruling of 2026-12-03 13:15 UTC

- **Ruling.** A diagnoser may know the fitted model it is served, not the truth model.
  Methods 6–7 as first built drew their twins from the simulator's own model and hidden
  sampling: they are an **oracle upper bound**, not a result. The headline is the
  model-free row. The two questions above are answered; the numbers quoted above "with
  methods 6–7" are oracle numbers.
- **Done.**
  - CI: `ruff format --check` failed on `db5ba4d`; fixed in `9c79e92`.
  - Oracle relabelled in every table, folder name, the decisions log and the PR
    description; its `sim/` imports sit behind `scripts/p3_bakeoff/oracle.py`, and
    `tests/test_p3_bakeoff_isolation.py` forbids them elsewhere (with a negative control).
  - Fair 6f–7f (`served.py`): twins from `tools.fitted.FittedADM1` and declared ranges;
    feed-solids scatter estimated from the run's own assays, thresholds from the cell's
    clean development runs. Equivalence with the registry's model is tested.
  - Second label switched off (`combiner.SECOND_LABEL = False`).
  - Coverage-ceiling table per scenario and cell (`reports/p3_bakeoff/ceiling/`).
- **Second final test (replicates 340–379, scored once, frozen on development seeds).**
  - Model-free, four cells: 337 right, 5 wrong (98.5%); 1 of 320 clean runs named.
    B/B 78 / 1, C/B 83 / 2 (97.6%, under the target again), B/C 139 / 2, B/A 37 / 0.
  - Fair 1–3 + 6f–7f: B/B 94 right / 0 wrong, C/B 157 / 3 (98.1%); no clean run named.
  - Oracle 1–3 + 6–7: B/B 92 / 1, C/B 145 / 2; one clean run named at C/B.
  - The fair twins lose nothing against the oracle. They cost 8–10 s per run; the
    model-free pipeline 0.5–0.7 s.
  - One run (S6-02, plant B, replicate 353) is refused by the fitted model's buffer; a
    refused run now gets no twin statistics (`9e08589`), a crash fix made after seeing the
    new seeds.
- **Wall time, model-free, 2240 runs (all four cells):** 12 min 5 s on one core, 3 min 2 s
  on four (`reports/p3_bakeoff/timing.json`).
- **Closing ruling (the coordinator, 23:45 UTC).** The `served.py` exception is accepted;
  `tests/test_p3_served_extensions.py` checks the rebuilt extension set against the
  registry's. The README leads with the two final tests pooled: model-free 654 right, 10
  wrong, 98.5% (95% Wilson 97.3% to 99.2%), 1 of 640 clean runs named; fair twins 251 / 3,
  98.8% (96.6% to 99.6%), 0 of 160. A table says what is not named and why
  (`reports/p3_bakeoff/unnamed/`).
- **Blocked.** Nothing. PR #60 is a draft, marked READY FOR REVIEW by comment; the
  coordinator marks it ready and merges.
- **Next (the lead decides; this session starts none of it).** The fault sizes: S5-02,
  S6-02, S3-02 and the plant-B gas-meter step are too small to see at their declared
  sizes. Whether P3 becomes a registered workflow. If it continues: replicates 300–339
  and 340–379 are both spent, so anything tuned needs new seeds; cheaper twins (the fair
  methods cost 8–10 s per run); S4-02 at tier B and S3-03 at C/B, which are detected with
  the right suspect and held back by the naming margin; C/B's model-free precision (160 of
  164 pooled).

### Session 2026-12-04 — the transfer study, step 2: the information budget (`claude/p3-information-budget`, from the bake-off's head `76f31c6`; draft PR)

*Same session as the bake-off; steps 2 to 4 of the lead's "Go" (decisions, 2026-12-04).*

- **Done.**
  - `main` (the power study, #61) merged into the bake-off branch (`76f31c6`, a merge
    commit; conflicts in the two logs only, both sides kept).
  - `scripts/p3_bakeoff/budget.py`: each of the 12 faulted scenarios simulated with and
    without its faults from the same seeds (`sim/`, called), on plants B and C, ten seeds
    (replicates 400 to 409): 240 pairs, none refused. d' with all else known and after
    projecting off fractionation, kinetics and the initial state, per cell, with the fixed
    classes. `tests/test_p3_budget.py`: a zero-magnitude fault is exactly 0, a known step
    gives the analytic value, the fault arithmetic is the simulator's.
  - `reports/p3_bakeoff/information_budget/`: `table.md`/`.json` (one row per scenario
    and cell) and `against_detectors.md` (the budget beside the final tests' namings and
    the ceiling).
  - CI installs the `fast` extra in the pytest jobs.
- **Result.** Erased: S5-02 (d' 1.3 to 1.8), S6-02 (0), S6-03 at B/A. Nameable: everything
  else that changes a value. Of 31 nameable cells the detectors catch 9, partly 3, miss 19
  (S3-02 everywhere, the gas-meter step and S3-03 outside C/B, S3-01 on plant B, S6-03 at
  tier B, S4-01 at B/A). The bake-off README's "too small to see" for S3-02 and the gas
  step is corrected: not seen by those statistics.
- **Not settled.** Whether the 19 are headroom or nuisance the budget does not charge for
  (feed solids between assays, mis-keyed entries, the active volume, probe drift).
- **Next.** Step 3 (the PCA baseline; settings already compared on the development seeds)
  and step 4 (the real-data exam; its layout goes to the coordinator before any exam value
  is scored), each on its own stacked branch.

### Session 2026-12-04 — the transfer study, step 3: the PCA baseline (`claude/p3-pca-baseline`, stacked on `claude/p3-information-budget`; draft PR)

- **Done.** `scripts/p3_bakeoff/pca.py` and `pca_baseline.py`, `tests/test_p3_pca.py`;
  settings compared on the development seeds and committed (`f77a77b`) before the final
  sets were read; scored once on replicates 300 to 379
  (`reports/p3_bakeoff/pca_baseline/`).
- **Result.** Faulted flagged: B/B 0 / 959, C/B 17 / 960, B/C 0 / 959, B/A 143 / 959; clean
  flagged 0, 3, 0, 4 of 160. It catches the pH drift at tier A (80 of 80, 76 with the right
  sensor answer; the model-free detector names 72) and almost nothing else: its run
  statistic is heavy-tailed on clean runs, so the second-largest clean score sits above
  the faulted runs.
- **Blocked.** Nothing.
- **Next.** Step 4, the real-data exam, on `claude/p3-real-data-exam`.

### Session 2026-12-04 — the transfer study, step 4: the real-data exam (`claude/p3-real-data-exam`, stacked on `claude/p3-pca-baseline`; draft PR; layout awaiting review)

- **Done.** The data: `python -m anchor.fetch` verified all seven files; the ILRI readings
  are a new derived table (`anchor/ingest_ilri.py`, `anchor/derived/`). The layout
  (`exam_layout.py`, `reports/p3_bakeoff/real_exam/layout.json`), built from dates and row
  counts only: 26 clean and 520 injected windows at Muscatine, 28 and 336 at ILRI. The
  ingestion into the detectors' contract and the five injection functions (`exam.py`),
  tested on a made-up record.
- **Layout approved** by the coordinator on PR #65 (04:23 UTC) with five rulings; frozen
  by commit `1972be2` before any exam value was scored.
- **Scored once** (910 windows; `reports/p3_bakeoff/real_exam/`). **Both criteria fail at
  Muscatine on both arms.**
  - Arm H (history-calibrated, primary): C-T2 6 of 26 untouched windows flagged (23 %);
    C-T1 17 right of 29 named at size 1 (59 %). Every naming repeats the untouched
    window's answer; in windows silent when untouched nothing is named at size 1.
  - Arm S (simulation-calibrated, zero-shot): C-T2 26 of 26 flagged; C-T1 51 of 77 (66 %).
  - ILRI: arm H not supportable, arm S abstains by construction.
  - After the fact: arm H's six flags are the six windows containing 2022-08-30, a day
    whose temperature the provider deleted as a typo.
- **Blocked.** Nothing.
- **Next (the lead decides).** The hand-built detectors do not transfer as built; the gate
  (step 7) will compare the reader against these numbers on the same frozen layout.

## Milestone 9 — the transfer study (the lead's "Go", 2026-12-04; decisions entry of that date)

### Session 2026-12-04 — the coordinator: the plan on record, #61 merged

- **Done:** #61 (the power study) reviewed and merged at `dfc7eb0`: 18 tests pass, nothing
  frozen touched, two of three deliberate breakages caught (the third is the review note in the
  decisions entry). The plan, the criteria C-T1 to C-T3, the held-out seeds and real-data
  periods are in `docs/decisions.md` (2026-12-04).
- **In progress:** #60 (the bake-off) is being finished by its session for review.
- **Step 5:** the lead said yes (decisions, same date); P0 on replicates 300 to 302, about 300
  machine-hours. **Blocked on the lead:** "launch: reader" for step 6, asked after step 2 merges.
- **Next:** review and merge #60; relay steps 2 to 4 to the fast-diagnoser session, on a new
  branch from `main`, replicates 400 to 439 only.

### Session 2026-12-04 to 2026-12-07 — P0 on three more seeds (`claude/p0-reseed`, draft PR #63): done

**Done.** Replicates 300, 301 and 302 of the 78 Level 0-5 cells at the frozen P0, budgets
and evaluator: 234 cells, 0 refused seeds, 0 failed runs, all scored and committed to
`reports/p0_reseed*`, with `reports/p0_reseed_scored_aggregate.*` over the four seeds per
cell. Exact attribution 17 / 12 / 17 / 13 of 78 on replicates 0 / 300 / 301 / 302;
no Level 3 or 4 cell attributed exactly on any seed; 90 % coverage medians 0.02 to 0.04
(decisions, 2026-12-07). The pairing check passed: the runs are the bake-off's, byte for
byte in every observation file (decisions, 2026-12-04). Per-replicate tables are the three
comments on #63.

**Interruptions:** two idle reclaims (2026-12-04), one machine replacement (2026-12-07) and
five harness restarts, none costing a row; the watch-and-re-arm practice and the
loop-relaunch-after-restart practice that handled them are in decisions, 2026-12-07.

**Blocked:** nothing. **Not done:** nothing of the launch. **The next session starts on:**
whatever the lead decides from the four-seed tables; the coordinator reviews and merges
#63.

### Session 2026-12-07 — the coordinator: two more real records in the anchor layer

- **Done (the lead's "Yes, bring the Harvard and dynamic-operation datasets in").**
  `anchor/MANIFEST.json` gains the Harvard Dataverse digester data (full-scale, 326 days
  with a feed log; two pilot digesters) and the Hellmann et al. lab reactor (65 days at one
  minute: feed log, online gas and pH, laboratory acids). Readers:
  `anchor/ingest_harvard.py`, `anchor/ingest_hellmann.py`. Both download and verify through
  `python -m anchor.fetch`.
- **Licence.** Harvard is CC BY-NC-ND 4.0: nothing of it is committed, it is read in place,
  and a test with a negative control keeps it so (decisions entry of this date). The lab
  reactor is CC BY 4.0: three derived tables under `anchor/derived/`.
- **Found while reading.** The Harvard full-scale record changes on 2021-07-01: feed,
  implied volume and reporting all step, and from then on the column labelled methane is
  above the biogas column on 204 of 207 days. Which gas column changed meaning cannot be
  told from the file; neither is read as methane. Parts of the pilot file are mislabelled
  and not ingested. The lab reactor's influent concentrations are the providers' model
  inputs (10 distinct compositions), not a measurement of each feeding.
- **Reviewed** by an independent reader before the push; its five findings are corrected
  (decisions entry of this date).
- **Not done, on purpose.** Nothing was scored on either record. Their split into history,
  development and exam days must be fixed before anything is.
- **Blocked.** Nothing.
- **Next (the lead decides).** Whether and how to use the two records: the split, and
  which method is tested on them. The search catalogue (79 shortlisted, 40 downloaded) is
  outside the repository for now.

## Milestone 10 — the systematic review (the lead's ruling, 2026-12-07)

### Session 2026-12-07 — the coordinator: the protocol

- **Done.** `docs/review/protocol.md` version 1.0 (PRISMA-P): five questions, inclusion
  and exclusion criteria for the core and for the scoping arm, sources, the two-pass
  screening procedure and its safeguards, the extraction form, the appraisal checklist,
  the synthesis plan. `docs/review/search/README.md`: the strings for Scopus, Web of
  Science, OpenAlex, PubMed and arXiv. Decisions entry of this date.
- **Piloted, not searched.** OpenAlex: 5,427 core records, about 1,000 for the arm; 20 of
  21 known papers found.
- **Waiting on the lead.** (1) Register the protocol on OSF and send the DOI. (2) Run
  searches C, M1, M2 and M3 in Scopus and Web of Science and send the exports with the
  record counts and the date.
- **Next (the coordinator), once the registration exists.** Run the open-source searches,
  merge and de-duplicate, screen the calibration round of 150 records, report the
  agreement and any clarification of the criteria, then screen the rest.
- **Blocked.** The formal search, on the registration.

### Session 2026-12-08 — the coordinator: the formal search and the merged records

- **Registration.** Not completed before the search: the lead's OSF registration went in
  without the document and could not be redone in time; the lead said to go ahead. The
  protocol was pushed to the public repository first (00:32 UTC), and the search began at
  00:33 UTC. Protocol amendment A1 says so and commits the paper to saying so.
- **Scopus by API** with the lead's key (amendment A2): standard view, no abstracts, no
  full text; search C sent as three parts.
- **Formal search, 2026-12-08** (`docs/review/search/search_log.csv`, failures included):
  OpenAlex 6,431 records, Scopus 5,523, PubMed 1,211, arXiv 59; 13,224 in all. Two
  searches failed on dropped connections and were repeated; both attempts are in the log.
- **Merged** (`docs/review/merge_records.py`, tested): **7,242 unique records**, 6,110
  found by the core search and 1,132 by the arm only; 85 set aside as not a research
  report (amendment A4); 116 near-duplicate pairs left apart for a decision by hand.
  4,727 had an abstract from the search sources; 568 more were fetched from Semantic
  Scholar and Crossref (`docs/review/fetch_abstracts.py`), leaving 1,947 without, of which
  1,933 are records to be screened (1,126 of them Elsevier DOIs).
- **Waiting on the lead.** The Web of Science export; a Scopus export **with abstracts**
  if possible (the API gives none); the OSF or Zenodo identifier of the protocol; PDFs
  later.
- **Next.** Fill missing abstracts from Crossref and Semantic Scholar; the calibration
  round of 150 records; report the agreement before screening the rest.

### Session 2026-12-08 (continued) — the coordinator: stage 1 screening of the records with an abstract

- **Calibration round** (150 records + the 21 known papers): agreement 95.3 %, kappa 0.91;
  forward against exclude 98.0 %, kappa 0.96. Amendment A5 (three clarifications).
- **Main round, on the lead's "go"**: 5,096 more records, 68 batches, two independent
  passes each, all 136 runs complete and checked. Agreement 96.7 %, kappa 0.92; forward
  against exclude 97.8 %, kappa 0.94; no record included by one pass and excluded by
  the other.
- **Result** (`docs/review/screening/stage1_report.md`): of 5,267 records screened,
  **1,486 go forward to full text** (core 1,207, arm 279) and 3,781 are excluded; 277
  prediction-only studies (E3); 261 reviews kept for citation searching; all 16 known
  articles forward.
- **Held back:** 1,890 records with no abstract, waiting on a Scopus export from the lead.
- **Next:** the records without abstracts; full texts; the 5 % audit of exclusions.
- **Title-only screening** of the 1,890 records with no abstract (the lead: "go ahead"):
  agreement 95.6 %, kappa 0.91; 723 forward, 1,167 excluded. **Stage 1 complete: 2,209 of
  7,157 records go forward to full text** (core 1,660, arm 549). Amendment A6: the audit is
  drawn separately for title-only exclusions (59) and abstract exclusions (190).
- **Full texts:** open-access retrieval running (`docs/review/fulltext/fetch_fulltexts.py`).

### Session 2026-12-08 (evening) — the coordinator: open full texts

- **#68 merged** (protocol, search, stage 1 screening) at `f642405`.
- **Open-access retrieval** (`docs/review/fulltext/retrieval.csv`): 384 of 2,458 records
  in hand (2,209 going forward and 249 in the audit samples). Of those going forward: 333
  (15 %); 312 of the 1,486 that had an abstract, 21 of the 723 screened on title alone.
  Of the audit sample, 51 of 249. Of the 1,876 not obtained, 1,391 have no open copy that
  any source knows, 700 are Elsevier DOIs and 282 have no DOI.
- **Waiting on the lead:** PDFs of the paywalled papers, starting with the 519 core
  records included on abstract; the library's Elsevier institutional token would cover
  about 700 at once.
- **Next:** stage 2 (full-text screening) needs the lead's go-ahead with a cost estimate.

### Session 2026-12-09 — the coordinator: stage 2, first round

- **Full-text screening** of the 384 papers with an open copy (333 going forward + 51
  audit, blind), two passes and an adjudicator: agreement 96.4 %, kappa 0.92.
- **145 of 333 included** (core 126, arm 19). Calibration 74, diagnosis 62, both 6;
  full-scale data alone 13 (first counts; `docs/review/screening/stage2_round1_report.md`).
- **Audit:** 0 of 50 abstract-stage exclusions overturned (95 % upper bound 7.1 %); the
  title-only audit has 1 paper and needs more full texts.
- **Waiting on the lead:** paywalled PDFs (list sent 8 Dec) or the Elsevier institutional
  token; the OSF or Zenodo identifier; the Web of Science export.
- **Next, on the lead's word:** data extraction on the 145, or more stage 2 rounds as
  PDFs arrive.


### Session 2026-12-09 (evening) — the coordinator: the review, version 1

- **Closed on the evidence obtainable today** at the lead's instruction (protocol
  amendment A9). Report: `docs/review/report/review_v1.md`; methods: `report/methods.md`.
- **Full text through Consensus (A8):** 81 papers read (63 by both passes, agreement
  90.5 %, kappa 0.67); 49 more included, 8 excluded; 24 await a second reading or
  adjudication. Stopped because every Consensus call needs the lead's approval in this
  session. 2,022 papers still need a text: `docs/review/screening/stage2c/still_needed.csv`.
- **Extraction and appraisal** of 163 included studies (145 from open texts of the database records, 18 from citation searching): one pass filled,
  a second checked every field against the full text (199 corrections in 98 studies).
  `docs/review/extraction/`. Tables and evidence maps: `docs/review/synthesis/`.
- **Main findings:** diagnosis rests on induced faults in laboratory and pilot reactors
  (26 of 49) or simulation (9); 3 use recorded faults at full scale; sensor faults 2,
  structural 0; 1 method can abstain. Calibration rarely examines identifiability (13 of
  84) or feed uncertainty (2). No study tests a procedure that decides the cause of a
  mismatch before refitting.
- **Citation searching** through OpenAlex: 5,232 new records; two passes on title and abstract (agreement 97.0 %, kappa 0.86); 731 go to full text, 92 judged includable by at least one pass; 27 had open texts, 18 included and extracted (11 % of all included studies were found only this way).
- **Human verification sheets** ready for the lead: `docs/review/verification/`.
- **Next:** the lead's PDFs and Web of Science export; the verification sheets; then
  extraction of the 49 Consensus inclusions and version 2.

### Session 2026-12-10 — the coordinator: the review manuscript

- **Manuscript drafted** from the version 1 review: `docs/review/paper/manuscript.md`
  (also `.docx` and `.pdf`), about 7,000 words with 4 figures, 3 tables and the
  supplementary table of 163 included studies (`supplementary_S1_included_studies.csv`).
  Built by `make_figures.py` and `build_manuscript.py` from the extraction files.
- **Not yet submittable:** most eligible reports are unread (2,022 plus 704 from citation
  searching), no human verification yet, Web of Science not searched, authors and
  declarations to be completed by the lead.
- **Next, on the lead's word:** the lead's PDFs and the verification sheets; then version 2.


### Session 2026-12-10 — the coordinator: project technical report

- **What:** `docs/project_report/project_report.{md,docx,pdf}`, a report of the work to
  date written for a reader who took no part in it (about 28,000 words of body text, 66
  pages, 2 figures, a glossary). It explains the background, the real data used and how
  it was handled, the simulator, fault injection and the 117 cells, the layout of the
  generated runs, how the bench was made ready (G1, registry, jail, scoring, positive
  control, distinguishability), P0, P1 and P2 with their limitations, the fast detectors
  and the transfer study.
- **Left out at the lead's instruction:** the two datasets added on 2026-12-07, which no
  experiment has used.
- **Sources:** committed records on `main` at `e662c35` only, gathered by five read-only
  passes; nothing under `truth_store/` was read. Figures: `make_figures.py`.
- **Next:** unchanged from the entries above.


### Session 2026-12-10 (later) — the coordinator: progress report on the review

- **What:** `docs/progress_report/progress_report.{md,docx,pdf}`, a 12-page progress
  report on the systematic review only, at the lead's request: purpose, questions,
  methodology, flow of records, checks on the screening, findings so far, departures from
  the protocol, limitations, outputs, and the work remaining. It does not describe the
  bench or the experiments.
- **To be filled in by the lead:** the name and the addressee in the header.
- **Next:** unchanged from the entries above.


### Session 2026-12-14 — the coordinator: review, abstracts found for unread records (A10)

- **Why:** the lead has no access to paywalled papers and asked for the abstracts of the
  unread records that had none to be found, so those records can be screened on the
  abstract instead of waiting for a full text.
- **What:** `docs/review/fetch_abstracts_more.py` found 800 of 1,320 missing abstracts
  (OpenAIRE 540, Europe PMC 151, Semantic Scholar 62, OpenAlex 45, publisher page 2). The
  800 records were screened twice on title and abstract under the unchanged stage 1
  instructions (12 screener runs): 459 excluded, 341 still forward; agreement 91.5 %,
  kappa 0.85; no include-against-exclude disagreement. Recorded as protocol amendment
  A10; results in `docs/review/screening/stage1c_report.md` and `stage1c/`.
- **Effect:** reports sought and not retrieved fall from 2,022 to 1,876 (database
  searches) and from 704 to 415 (citation search). The new list is
  `stage1c/still_needed_after_a10.csv`.
- **Found on the way:** 2 of 26 audit records excluded on a title alone are unclear on the
  abstract and now go forward. The ScienceDirect interface refuses abstract requests with
  the lead's key (HTTP 403).
- **Not done:** version 1 of the report, the manuscript and the progress report still
  carry the figures before A10. No abstract or full text is committed.
- **Next, on the lead's word:** abstracts for the 1,167 title-alone exclusions; the papers
  still needed; version 2 of the report.


### Session 2026-12-14 (later) — the coordinator: review, third round of full-text screening (A11)

- **Why:** the lead will not get an institutional token and gave the word to screen the
  free copies a second retrieval sweep had found.
- **What:** `docs/review/fulltext/fetch_fulltexts_more.py` found 185 open copies among the
  2,726 reports not retrieved. 131 were screened on full text by two passes (44 screener
  runs) under the unchanged stage 2 instructions, audit records mixed in blind; a third
  pass settled the 2 disagreements. Agreement 98.5 %, kappa 0.97. Recorded as protocol
  amendment A11; results in `docs/review/screening/stage2d_report.md` and `stage2d/`.
- **Result:** 59 of 118 records going forward are included (54 core, 5 arm); 0 of 13
  audited exclusions overturned (with round 1: 0 of 62 abstract exclusions, upper bound
  5.8 %). The review now counts 271 included studies, of which 108 await extraction.
- **Effect:** reports still to obtain fall from 2,291 to 2,163 (database searches 1,803,
  citation search 360). The new list is `stage2d/still_needed_after_round3.csv`.
- **For the lead to rule on:** three included records are technical reports, a form I4
  does not name; some included theses may be master's theses.
- **Not done:** extraction of the 59 (and of the 49 included through Consensus); version 1
  of the report, the manuscript and the progress report still carry the earlier figures.
  No full text is committed.
- **Next, on the lead's word:** extraction of the 108; the papers still needed (the lead
  has the list of the 676 most likely); version 2 of the report.


### Session 2026-12-14 (night) — the coordinator: review, extraction of the 59 (A12)

- **Why:** the lead gave the word: "go ahead and extract the 59 new studies".
- **What:** the 59 studies included under A11 (54 core, 5 arm) were extracted and appraised
  from their full texts by two passes (21 batches, 42 runs) under the unchanged
  instructions of version 1. Forms in `docs/review/extraction/round3/`, built by
  `round3_combine.py`; report in `docs/review/extraction/round3_report.md`; protocol
  amendment A12.
- **Result:** the checking pass changed 100 fields in 41 studies and no task, scale, data
  source or appraisal answer. Core studies: 30 calibration, 19 diagnosis, 4 both, 1
  neither. 222 forms are now extracted (163 in version 1, 59 here).
- **Found on the way:** (1) both passes doubt that 20 of the 54 core studies meet I2, and
  that 3 coded "both" calibrate anything (`round3/classification_in_doubt.csv`); (2) thesis
  W199291196 reports the same study as W2143326070, already in version 1; (3) thesis
  R40b1269d4b was included although the article it is built on (R96b66409b5) was excluded
  under E5 in round 1 (`round3/linked_reports.csv`); (4) no master's thesis among the 59;
  three technical reports.
- **For the lead to rule on:** the three technical reports under I4; R40b1269d4b; whether
  the 20 doubtful studies are screened again against I2 before version 2.
- **Not done:** the 49 studies included through Consensus are not extracted (their texts
  can be read only through Consensus). Version 1 of the report, the manuscript and the
  progress report are unchanged. No full text is committed.
- **Next, on the lead's word:** the rulings above; extraction of the 49; version 2.


### Session 2026-12-15 — the coordinator: review, whole-text re-screening of 20 doubtful inclusions (A13)

- **Why:** the lead gave the word: "go ahead and re-screen the 20 doubtful studies" (the
  20 whose eligibility under I2 both extraction passes doubted, A12).
- **What:** the 20, with 10 control studies of the same round mixed in unmarked, were
  screened again on the whole text by two passes (22 runs) under the unchanged stage 2
  instructions; a third pass settled the 2 disagreements. Protocol amendment A13; results
  in `docs/review/screening/stage2e_report.md` and `stage2e/`, built by
  `stage2e_results.py`.
- **Result:** 3 of the 20 excluded (W1991948983 E2, W4413779530 E2, W2969416456 E3); 17
  kept; 0 of the 10 controls excluded. Agreement 28 of 30.
- **Effect:** included records 271 to 268 (version 2 counts 267 studies, W199291196 and
  W2143326070 being one); 219 extraction forms for included records; 49 (Consensus) await
  extraction.
- **Still for the lead:** R40b1269d4b was kept by both passes on its whole text, though its
  article R96b66409b5 was excluded under E5 in round 1; the three technical reports under
  I4.
- **Next, on the lead's word:** those rulings; extraction of the 49; version 2.


### Session 2026-12-15 (later) — the coordinator: review, extraction of the Consensus studies found free (A14)

- **Why:** the 49 studies included through Consensus had no stored text; the lead could
  not supply the PDFs ("either you exclude them or you find them yourself").
- **What:** the second sweep's sources were run on the 49 (`fulltext/sweep_consensus.py`):
  17 free copies found. The 17 were extracted by two passes (10 runs); forms in
  `docs/review/extraction/consensus/`, built by `consensus_combine.py`; report
  `consensus_report.md`; protocol amendment A14. PR #75 (A11) and PR #76 (A12, A13) were
  merged this session.
- **Result:** 17 core studies (13 calibration, 4 diagnosis); the checking pass changed 25
  fields in 14 and no task, scale, data source or appraisal answer. 236 included records
  now have a form.
- **For the lead:** the 32 with no free copy (Consensus approvals, or "included, data not
  extracted"); the technical reports under I4; thesis R40b1269d4b; the human verification
  sample. The methods of version 2 are drafted on branch `claude/review-methods-v2`.
- **Next:** version 2 of the report on the lead's rulings.



### Session 2026-12-15 (evening) — the coordinator: review version 2 and the Zenodo deposit

- **Why:** the lead asked for the review rewritten at about 15,000 words with a clear
  methods section, and for a zip of the PRISMA materials to deposit on Zenodo.
- **What:**
  - `docs/review/report/flow_v2.py`: every flow-diagram count computed from the decision
    files, plus the lists of included reports, reports not retrieved, full-text exclusions
    with reasons, and the audit (`report/v2/`).
  - `docs/review/synthesis/synthesise_v2.py`: tables from all three extraction files
    (`synthesis/v2/`), using the version 1 rules.
  - `docs/review/paper/`: `manuscript_v2.{md,docx,pdf}` (about 14,300 words before the
    references, 62 pages), `figures_v2/`, `supplementary_S1_v2.csv`, and the build
    scripts.
  - `docs/review/prisma/`: PRISMA 2020 (with abstract), PRISMA-S and PRISMA-ScR checklists.
  - `docs/review/zenodo/`: deposit README, draft metadata, and `build_package.py`, which
    zips `docs/review/` with a checksum manifest. The zip itself is not committed.
- **Result:**
  - 266 studies in 268 reports (core 242, arm 24); 234 studies with data; 32 without.
  - 525 reports assessed and 1,980 not retrieved.
  - Two corrections to the version 1 flow: the audit is reported apart from the flow, and
    two Consensus copies that were not the paper count as not retrieved.
  - All version 1 findings hold.
  - A post hoc estimate puts 750 to 890 eligible reports among those not retrieved.
  - The deposit reproduces the flow counts, the synthesis counts and the manuscript
    exactly when unpacked on its own.
- **For the lead (manuscript Table 6 and placeholders):**
  - the technical reports;
  - thesis R40b1269d4b;
  - the 32 studies without data;
  - the verification by a person;
  - authors, funding and licence;
  - the OSF and Zenodo identifiers;
  - the version of the AI system.
