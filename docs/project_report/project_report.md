---
title: "AD-AgentBench: what has been built and what we have found"
subtitle: "Project technical report, 10 December 2026"
---

**About this report.** This report describes the work done on AD-AgentBench from its start
on 2 September 2026 to 10 December 2026. It covers the real data we downloaded, how we
handled it, the simulator, how faults are injected, the data the simulator produces, how
the bench was made ready, the three workflows P0, P1 and P2 with the limits of each, and
the work in progress now. The systematic review of the literature is reported separately
(`docs/review/`) and is only summarised here in Section 12.

Every number here is taken from a committed record in the repository: mainly
`docs/milestones.md`, `docs/decisions.md`, the design notes and the reports under
`reports/`. Five read-only research passes over the repository at `main` (`e662c35`)
gathered the material, one each for the real data, the simulator, the bench
infrastructure, the workflows and the project history. None of them read the hidden
truth store. Where a statement is an inference rather than a recorded fact, it says so.
Terms are explained where they first appear, and a glossary is at the end.

# Summary

AD-AgentBench is an open benchmark (a standard test) for software that diagnoses why a
model of an anaerobic digester disagrees with the plant's measurements. An anaerobic
digester is a sealed tank in which microbes break down sludge, manure or food waste and
produce biogas. When a model of such a tank and the plant's data disagree, the cause can
lie in one of five places:

- a **sensor** (the reading is wrong);
- the **influent**, meaning the feed (what went into the tank is not what was logged);
- the **state** (the tank's microbial population was not where the model assumed);
- a **parameter** (a rate constant of the biology has changed);
- the **structure** (the model leaves out a process that matters).

On real plants nobody knows the true cause, so no method can be scored. The benchmark
solves this by simulating plants whose true cause is known and hidden, injecting faults
of each kind, and scoring each workflow on whether it names the right cause, keeps quiet
when the data cannot tell, and avoids "fixing" the model by changing kinetic constants
that were never wrong.

**What exists now.**

- A simulator: a full ADM1 digester model with four extensions, three plants, a feed
  generator and a sensor model. It is checked against a real municipal plant (Muscatine,
  Iowa), and all 22 independent comparison rows pass.
- 117 test cells, each a combination of a fault scenario, a plant and an instrument tier.
- A frozen tool registry of 19 tools behind a sandbox, with budgets and a log of every
  call.
- An evaluation suite that scores each run on 127 measures from the logs alone.
- Three workflows: a scripted pipeline (P0), one AI agent (P1) and a multi-agent team
  (P2).

**What we have found.**

- **P0**, the strongest fair scripted baseline, got exactly the right answer on 17 of 78
  cells. It never got a feed fault or a state fault right, on any of four seeds.
- **P1**, a single AI agent, was frozen after ten development cells. It never said
  "nothing is wrong" on a clean cell.
- **P2**, the multi-agent team, has not yet produced a correct label on a live faulted
  run. A redesign showed that, as built, it could not.
- The common cause of all three failures is that the fitted model never matches even a
  clean plant well: residuals of 5 to 19 standard deviations remain after fitting. A
  workflow that treats every misfit as a fault will see faults everywhere.
- Purpose-built fast detectors (the "P3 bake-off") are right 98.5 % of the time when
  they name a fault on simulated plants, but they name only 16 to 29 % of the faults.
  Their thresholds did not transfer to a real plant's records.

**What is in progress.** We are running a transfer study: can a diagnoser trained only on
simulated plants work on real digesters it has never seen? Steps 0 to 5 are done; step 6
waits for the lead's word. The systematic review of the literature is at version 1, with
a manuscript drafted.

![Figure 1. How the parts of the bench fit together. Real data check the simulator
(gate G1). The simulator writes each run in two parts: a visible part the workflows read
and a hidden part only the evaluator reads. Workflows run inside a sandbox ("the jail")
and reach numerical tools only through the registry, which enforces budgets and logs
every call. The evaluator scores each run from the logs, the final state and the hidden
answer key.](figures/fig1_bench_overview.png)

# 1. What the project is and why

## 1.1 The problem

Process models of anaerobic digestion are used to design plants, plan feeding and warn of
failure. The standard model is ADM1, the IWA Anaerobic Digestion Model No. 1. It describes
19 biochemical processes and the acid–base chemistry that sets the pH.

To be useful, a model must be calibrated, meaning its parameters are adjusted until it
fits the plant. When the fit is poor, the usual reaction is to adjust the kinetic
parameters (the rate constants of the microbes) until it fits better. That is right only
when a kinetic parameter really is the cause. If the true cause is a drifting pH probe, a
mislogged delivery or a missing process, refitting kinetics hides the real problem and
leaves the model wrong in a way that will show later. We call this **false kinetic
drift**.

The project asks whether software, including AI agents, can do what an experienced
modeller does first: work out *where* the error entered before deciding what to change.

## 1.2 The design (proposal v0.3)

The full design is in `docs/proposal.md` (draft v0.3, September 2026). Its main
contribution is the instrument, the benchmark itself; the comparison of agents is
secondary.

**Five research questions:**

- RQ1: what can be identified from the data at each level of instrumentation;
- RQ2: whether giving an agent discretion improves attribution (naming the cause);
- RQ3: whether splitting the work among several agents adds anything when tools and
  budget are equal;
- RQ4: whether choosing lab assays by their expected value of information beats a fixed
  schedule;
- RQ5: what each approach costs.

**Six hypotheses, H1 to H6:**

- H1: screening parameters first beats fitting all of them, most at the lowest tier;
- H2: workflows that triage first show less false kinetic drift;
- H3: one agent (P1) beats the script (P0) where the right tool sequence depends on what
  is found;
- H4: a multi-agent team (P2) beats one agent only when two or more faults occur together;
- H5: assays chosen by value of information beat a fixed schedule;
- H6: agents take invalid actions and make unsupported claims, and a verifier reduces how
  many of these get through.

**Five families of evaluation:**

- A: calibration and prediction;
- B: attribution and epistemic discipline, which is new;
- C: information efficiency;
- D: reliability;
- E: ablations, meaning experiments that remove one part to see what it contributes.

The planned factorial is 16 scenarios × 3 tiers × 2 plants × 3 workflows × 5 seeds,
about 1,440 runs. Five gates were set:

- G1: the simulator is realistic;
- G2: P0 completes the scenario ladder;
- G3: evaluation computes from logs, and the analysis is pre-registered;
- G4: the agents run within budget with frozen prompts;
- G5: publish whatever the result.

## 1.3 Rules that shape everything

Six rules, kept in `CLAUDE.md`, are enforced by tests:

1. **Hidden truth is never readable by a workflow.** The true parameters, true feed
   composition, fault labels and the complete run record are kept apart, and a test with
   a negative control proves it.
2. **One tool registry for all workflows.** No workflow may run numerical code of its
   own, and budgets are enforced in the registry.
3. **Every tool call is logged.** Evaluation reads only the logs.
4. **Determinism.** Every random draw takes an explicit seed.
5. **P0 is built and frozen before any agent code**, and is never weakened to make agents
   look better.
6. **No silent units.** Every quantity carries a unit, gas volumes carry their reference
   conditions, and solids carry a wet or dry basis.

## 1.4 How the work was organised

**Who does what.**

- The lead (the PhD student who owns the project) makes the rulings.
- One coordinating AI session reviews, merges and reports.
- Separate AI "component sessions" build each part in its own branch and pull request
  (PR).

**Duplicate builds.** Early on, three components were built twice by sessions that did
not know about each other:

- the ADM1 core (PR #2 and PR #4);
- the plant layer (PR #6 and PR #7);
- the observation model with fault injection (PR #11 and PR #12).

In each case one version was kept and the useful parts of the other were salvaged.

**The fix.** On 3 September the lead ruled that only the lead's own "launch" message
starts a component session. No duplicate build is recorded after that date.

**What is frozen.** Frozen parts need the lead's word to change: P0, P1, the P2 admission
and null rules, `eval/`, `sim/`, `scenarios/` and the tool implementations.

# 2. The real data we downloaded

## 2.1 Why real data, and what we looked for

A simulator is only useful if its plants behave like real ones. Section 8 of the proposal
calls the real-data layer the "anchor": open records from real plants whose statistics
the simulator must reproduce.

**The search.** We searched DataCite, Zenodo, figshare, OSF, DBFZ DataLab, Mendeley and
GitHub. Seventeen candidates were characterised in the first week (`docs/anchor_datasets.md`).

**The main finding.** No openly licensed, full-scale, daily time series exists for
agricultural co-digestion, the type of Plant A. A second search on 7 December read 992
dataset records and shortlisted 79, of which about five held digester operating records
good enough to test a diagnoser on. The decisions log records that "open digester data
with a feed log is rare; that scarcity is a finding in its own right."

**The lead's ruling of 2 September:**

- Plants B and C are anchored to a real dataset, the Muscatine plant.
- Plant A is anchored only to published summary statistics.
- The main factorial uses Plants B and C.

All downloads are listed in `anchor/MANIFEST.json` (schema version 1). Each entry records
the URL, SHA-256 checksum, size, date and licence, with flags for redistribution,
non-commercial use and no-derivatives terms.

## 2.2 Muscatine Water Resource Recovery Facility, Iowa (primary anchor)

**Source.** Schroer & Just (2024), Iowa Research Online, DOI 10.25820/data.006715,
licensed ODC-By 1.0 (free to share with attribution). The accompanying article is in
*ACS ES&T Engineering* (2023).

**The plant.**

- A 5.5 million-gallon-per-day municipal plant with two 485,000-gallon (about 1,836 m³)
  digesters.
- Each digester is a continuously stirred tank reactor (CSTR), meaning a well-mixed tank
  fed continuously, run at about 36 °C.
- It digests four feeds:
  - primary sludge (PS), settled from raw sewage;
  - thickened waste activated sludge (TWAS), surplus biomass from aeration;
  - trucked high-strength industrial waste (HSW), held in a 65,000-gallon blend tank;
  - fats, oils and grease (FOG).

**Daily file (`LABS-raw.csv`).**

- Coverage: 1 January 2020 to 31 March 2023, 1,103 rows over 1,186 calendar days.
- 25 columns: the four feed volumes, digester temperature and pH for both digesters,
  solids retention time, HSW volatile solids and COD, alkalinity, total volatile fatty
  acids (VFA), the FOS/TAC ratio, plant influent flow and BOD, sludge volatile solids,
  and daily mean biogas.
- Units are US customary (°F, gallons, cubic feet per minute). The reference
  temperature and pressure of the gas volumes are not stated.
- The provider removed 6 April to 27 June 2021, when gas data were lost.
- VFA is missing on 242 days, because the method changed before 21 April 2020, and
  alkalinity on 143 days.
- Measured means:
  - pH 7.25 (sd 0.16, range 6.43–7.94);
  - temperature 35.3 °C;
  - VFA 1,276 mg/L (maximum 3,635);
  - alkalinity 5,039 mg CaCO₃/L;
  - FOS/TAC 0.25 (maximum 0.93);
  - biogas 103.6 cubic feet per minute (about 4,220 m³/d for the plant);
  - solids retention time 24.7 days.

**One-minute SCADA file (`SCADA-raw.csv`).** SCADA is the plant's control-system
historian.

- Size and coverage: 88.8 MB covering 18 March 2022 to 28 February 2023, with 500,400
  rows and 27 columns.
- The rows are not in time order: the 2023 block comes first.
- The provider deleted 485 rows as presumed power surges.

**Forecasting code.** The authors' code is on Zenodo (10.5281/zenodo.8360096, MIT
licence). Its copy of the daily file is byte-identical to ours, which cross-checks our
download. Their best published forecasting model reached an adjusted R² of 0.78. A
planned check of our pipeline against that forecasting baseline has no record of being
run.

## 2.3 ILRI farm-scale digesters, Kenya

**Source.** Mulat (2025), Mendeley Data 10.17632/gk3f363sfg.1, CC BY 4.0, funded by
ILRI/CGIAR.

**The site.** Four unheated manure digesters: R1 and R2 are flexible bags, R3 and R4 are
fixed domes. Each is fed about 20 kg of manure with 30 kg of water.

**Coverage.** Process sheets run from 4 January 2024 to 14 January 2025, and weather is
recorded every 5 minutes for six months.

**Quirks.**

- Feed amounts are free text ("20kg").
- The gas meter is a cumulative count with no unit.
- The solids and composition columns are empty.
- One date reads 1900-01-10.
- In the fixed-dome sheets, dates were read month-first whenever the day was 12 or less.

**Use.** We use it for realistic irregular sampling at the lowest tier and in the
real-data exam. It is not used to set any plant's statistics.

## 2.4 Harvard Dataverse "Anaerobic Digester Data" (added 7 December)

**Source.** Mastin, Cath & Hering, DOI 10.7910/DVN/VNZLYP, version 2. The licence is
CC BY-NC-ND 4.0: non-commercial use only, and no adapted copies may be shared.

**The full-scale study.**

- One municipal digester at 38.5–38.9 °C, followed for 326 consecutive days (12 March
  2021 to 31 January 2022), with 47 data columns.
- The volume is not stated; from detention time and flow it is about 4,260 m³, then
  about 3,700 m³ from July 2021.
- Chemistry is sparse: pH on 67 days, VFA on 213 days, biogas on 318 days.

**The pilot study.** Two digesters, 309 rows and 73 columns.

**A problem with the record.** It changes on 30 June / 1 July 2021:

- Before July, the column labelled "methane" is 0.65–1.19 times biogas.
- After it, it exceeds biogas on 204 of 207 days.
- On the same date, biogas falls 61 %, the FOG flow drops by two thirds and new columns
  begin.

Which column changed meaning cannot be told from the file, so neither is read as methane.

**What we keep.** Because of the no-derivatives licence, nothing of this dataset is
committed. A reader converts it in memory each time.

## 2.5 Hellmann et al. laboratory reactor (added 7 December)

**Source.** Zenodo 10.5281/zenodo.23730272, CC BY 4.0. It is one HDF5 file of 2.3 MB.

**The reactor.**

- A 15 L reactor (12 L of liquid) fed once a day with maize silage and cattle manure.
- The run lasted 65 days from 1 June 2022, in three phases.

**The data.**

- One-minute online data, 93,600 rows: gas flow, methane and CO₂ partial pressures, and
  pH.
- 104 laboratory acid samples and 10 ammonium samples.
- 63 feedings, each with its mass and 14 model input concentrations.

**Use.** It is a laboratory reactor, not a plant, so it does not anchor any plant. We keep
it because it is the only open record we found with the simulator's full measurement set
on one reactor.

## 2.6 Examined and not fetched

Every rejected candidate is listed in the manifest with its reason. Examples:

| Candidate | Why it was not fetched |
|---|---|
| Tisocco et al. 2024 (AFBI Hillsborough, 2 × 650 m³ at 41 °C) | The exact match for Plant A, but no data deposit |
| Tisocco et al. 2026 (AU Foulum) | No data deposit |
| Dittmer et al. 2021 (Hohenheim) | Data availability "not applicable" |
| Meola & Weinrich 2025 (DBFZ) | Data available only on request |
| A GitHub CSV (Chiguer 2026) | No licence and unclear provenance |
| PyADM1 influent | Simulated, not measured |
| Several lab or weekly sets | Lab scale, too short, or weekly only |

Plant A is therefore built from Tisocco's published statistics:

- a 650 m³ tank at 41 °C, fed cattle slurry daily and grass silage on weekdays;
- an organic loading rate of 1.4–2.1 kg VS/(m³·d).

The paper states a hydraulic retention time (HRT, the average time liquid stays in the
tank) of 28 days, but 650 m³ at 13–20 m³/d implies 32–50 days. The lead ruled an HRT of
35–45 days (median 40), giving a feed of 16.25 m³/d.

# 3. How we handled the data

## 3.1 Fetching and verification

`anchor/fetch.py` downloads each file listed in the manifest:

- It streams the file to a temporary `.part` name.
- It checks the size and the SHA-256 checksum, and renames the file into place only if
  both match.
- A mismatched file is deleted and the run fails.
- `--verify` checks the files already present without touching the network.

**What is committed.** Raw files are not committed unless they are under 1 MB and their
licence permits redistribution. Only the four small Muscatine files qualify. Everything
else is fetched again by one command.

**Licence tests.** The tests check that:

- the manifest validates;
- every `not_fetched` entry has a reason;
- no simulated dataset is listed as an anchor;
- a checksum mismatch is rejected;
- nothing from a no-derivatives dataset is in the git index.

That last test has a negative control: a companion test shows the check can fail. Without
it, a check that refused everything would also pass.

## 3.2 Ingestion: turning raw files into tables with units

Raw files are never edited. Each dataset has its own reader, and every unit is written
into the field name, for example `feed_m3_per_d` rather than `feed`.

**Muscatine** (`anchor/ingest_muscatine.py`).

- **Conversions:** gallons to m³ (× 0.00378541), °F to kelvin, cubic feet per minute to
  m³/d, mg/L to kg/m³.
- **Flags:** every gas value is flagged `biogas_reference_conditions_known = False`.
- **Statistics the simulator is checked against:**
  - for deliveries: the fraction of days with no delivery, the pattern by weekday,
    day-to-day persistence, typical size and spread, and seasonality;
  - for assays: median, spread, persistence and sampling days;
  - for the SCADA file: noise, stuck readings and gaps.
- **Noise estimate:** a robust noise estimate is used (1.4826 × the median absolute
  first difference ÷ √2). Because of the median, real process changes and occasional
  spikes do not inflate it.

**SCADA statistics.** From the full SCADA record we measured:

- biogas noise with a standard deviation of 2.35 cubic feet per minute, a coefficient of
  variation of 2.1 %;
- temperature noise of 0.029 K;
- stuck-reading occupancy of 0.077 % for temperature and 0.014 % for gas;
- 19 data gaps in 347.8 days, so 0.0966 % of minutes are missing, with gaps of 1 to
  421 minutes.

A 60-day window (86,400 rows) and these statistics are committed under
`anchor/derived/`, so the observation model's settings can be re-derived without the
88.8 MB file.

**ILRI** (`anchor/ingest_ilri.py`).

- The output is one table of 1,162 rows: R1 306, R2 306, R3 277 and R4 273.
- Free-text feed amounts are reduced to their leading number.
- Dates are kept exactly as recorded, with a flag where they were text.
- Because some dates are unreliable, row order is used as the time axis.

**Hellmann** (`anchor/ingest_hellmann.py`).

- The output is three tables: online (93,600 rows), feed (63 rows) and offline (114
  rows).
- Values are written so that they round-trip exactly. Nothing is filtered or filled.
- The reader checks every unit attribute and array length, and stops on any mismatch.

**Harvard** (`anchor/ingest_harvard.py`).

- It converts in memory and writes nothing.
- Volatile solids are read as a fraction of total solids, because every VS value exceeds
  the TS of the same stream.
- An independent review before the push found five problems, all fixed:
  - a mislabelled pilot alkalinity column had been ingested;
  - the claim about the methane column was overstated;
  - operator comments were quoted verbatim;
  - nine unit mappings were untested;
  - the derived tables were not pinned by checksum.

## 3.3 What the real data changed in the simulator

The anchor caught three errors that would otherwise have gone into the benchmark:

1. **FOG solids.** An assumed 10 % total solids for grease made the simulated digester
   collapse: pH 4.5 and almost no methane. The value derived from the data is 2 %.
2. **Alkalinity.** The simulator gave 2.78 kg CaCO₃/m³ against the plant's 5.04. The
   lead ruled to calibrate the feed's strong cations to match. Because this row was
   tuned, it is excluded from the match count.
3. **VFA convention.** Muscatine's "VFA" is a titration (the FOS of a FOS/TAC
   titration), not a chemical analysis of the acids. Most of what that titration measures
   in a stable digester is bicarbonate. Simulating the titration instead of the true acids
   moved the simulated-to-real ratio from 0.06 to about 0.64, with no fitting.

   Investigating the remaining gap showed that ADM1 is bistable here:
   - slowing acetate uptake to 0.40 of its default gives 0.18 kg/m³ of VFA;
   - 0.35 tips the tank into souring at 10 kg/m³ and pH 4.6;
   - the real plant's 1.18 lies between the two branches.

   No kinetic change can close the gap. The remaining 1.5× is recorded and pinned by a
   test.

# 4. The simulator

## 4.1 The truth model

**Choosing the base.** Six open ADM1 implementations were compared in the first week
(`docs/adm1_comparison.md`). Four of them agreed to three significant figures on a
100-day reference run and within 3 % on an overload test. We wrote our own ADM1, with
`bsm2-python` as the reference oracle. Ring tests (cross-checks against the oracle)
confirm agreement within a relative difference of 5 × 10⁻⁴. On the 280-day dynamic
benchmark influent the worst case is 1.5 × 10⁻⁴.

**Structure.**

- **States:** 29, namely 26 liquid states plus hydrogen, methane and CO₂ in the gas.
- **Processes:** the 19 biochemical processes are stored as data (a Petersen matrix, the
  standard table of which process consumes and produces what) in
  `configs/adm1/petersen_matrix.yaml`. COD, carbon, nitrogen and charge balance to better
  than 10⁻¹².
- **pH:** solved at every step from the charge balance.
- **Solver:** stiff (implicit BDF, with Radau as a cross-check), with tolerances in
  `configs/`. The feed changes daily, so the integrator restarts at each day boundary.
  A 200-day run therefore costs 11–14 seconds.

**Four extensions** are always on in the truth model:

1. **Syntrophic acetate oxidation (SAO).** A second route from acetate to methane,
   through hydrogen. It takes over when ammonia inhibits the usual acetate-eating
   microbes.
2. **Ionic-strength correction (Davies).** Strong digestate solutions change how acids
   and bases behave. The model reports pH as proton activity.
3. **The second dissociation of carbonate.**
4. **Calcite precipitation.** Calcium carbonate forms and drops out of solution.

## 4.2 The three plants

| | Plant A | Plant B | Plant C |
|---|---|---|---|
| Type | cattle slurry + grass silage | sludges + HSW + FOG | sludges only |
| Anchored to | published statistics (Tisocco) | Muscatine data | Muscatine data |
| Liquid volume (declared) | 650 m³ | 1,836 m³ | 1,836 m³ |
| Temperature | 41 °C | 35.3 °C | 35.3 °C |
| Median feed | 16.25 m³/d | 94.1 m³/d | 47.9 m³/d |
| Median HRT | 40 d | 19.5 d | 38.3 d |
| Simulated length | 365 days | 200 days | 200 days |

**The controlled pair.** Plants B and C are the same tank with different feeds, so any
difference between them comes from the feed. Each modelled tank is one of Muscatine's two
digesters and receives half the plant's feed.

**Blend tank.** Plant B's high-strength waste passes through a 123 m³ blend tank (half of
Muscatine's), which smooths deliveries over 4–5 days. It was added after the first
realism check found clean Plant B runs souring on 5 of 12 seeds.

**Hidden volume error.** Every plant has a hidden active-volume error of 5–15 %, with a
random sign, because real tanks lose volume to grit and foam. The truth model uses the
true volume; the workflows see only the declared one.

**Plant A's two baselines.** Plant A has two community states:

- an "adapted" one, in which acetate-eating methanogens dominate;
- an "unadapted" one, in which they are washed out and SAO carries the acetate.

The two cannot coexist at steady state, so the high-ammonia scenarios run only on
Plant A. Muscatine's free ammonia is ten times too low to cause the shift.

## 4.3 The influent (feed) generator

The generator (`sim/influent/`) produces each day's feed for each plant in eight steps.

1. **True composition.** For each feed and run it draws a true split of the feed's COD
   into carbohydrates, proteins, lipids, inerts and so on, from a Dirichlet distribution
   (a standard way of drawing shares that add up to one). Its concentration parameter
   sets how much the composition varies.
2. **Delivery days.** These follow one of three patterns:
   - continuous (pumped sludges);
   - weekdays only (silage; FOG with 5 % skipped days);
   - a two-state chain for trucked waste (10 % of days with none, with persistence).
3. **Delivered amounts.** Each is a median × a seasonal cycle × a persistent random
   factor. For Plant B the spreads are taken from the Muscatine record: primary sludge
   log-sd 0.44, HSW 0.78, FOG 0.71.
4. **Moisture.** It varies the same way, with its own seasonal term.
5. **Unrecorded deliveries.** A delivery that is never logged happens on 1 % of days for
   trucked feeds.
6. **Mis-logged amounts.** 2–3 % of logged amounts are wrong.
7. **Routine feed assays.** These carry realistic noise and reporting delays, for
   example 3 % noise and a 1-day delay for solids, and 10 % noise and a 3-day delay for
   COD.
8. **Daily series.** All of this is turned into the daily input series for ADM1.

**One deliberate mismatch.** The truth model gives each feed its own inert nitrogen
content, while the fitted model keeps the textbook value. This is a small built-in
structural difference between truth and model, as there always is on a real plant.

## 4.4 The observation (sensor) model and instrument tiers

Every sensor reading passes through the same chain, in this order:

1. sampling schedule;
2. fouling;
3. drift, a bounded random walk that is reset when the sensor is recalibrated;
4. noise, with both a relative and an absolute part;
5. saturation at the instrument's range limits;
6. stuck readings (flatlines);
7. missing values;
8. reporting delay.

**Tiers.** The same simulated plant is observed at three instrument tiers. Each tier sees
everything the one below sees, plus more.

| Tier | Sensors | Feed assays | Lab delay | Recalibration | Base missing rate |
|---|---|---|---|---|---|
| A (basic) | temperature, pH, gas flow | solids | 7 days | 90 days | 8 % |
| B (typical) | + methane %, alkalinity, titrated VFA, ammonia, COD (8 in all) | + COD, TKN, ammonia | 3 days | 30 days | 4 % |
| C (research) | + individual acids, hydrogen, digestate solids (15 in all) | + alkalinity, pH | 1 day | 30 days | 2 % |

**Settings taken from Muscatine:**

- temperature noise and gas-flow noise;
- how often temperature and gas readings stick;
- the temperature range limits;
- the Tier C historian outage rate.

All other sensor settings are marked as assumed.

**Missing data that carries information.** Two rules make readings more likely to go
missing when the plant is stressed:

- when the true VFA exceeds twice its recent median (overload), online readings are four
  times as likely to be lost;
- when gas and VFA both rise (foaming), they are three times as likely.

On Plant B the overload flag fires on 7.6 % of days, close to the real plant's 7.8 %.

**Outages.** Historian outages remove all online channels together. Combined online loss
is 8.9 % at Tier A, 4.5 % at Tier B and 2.1 % at Tier C.

**Not modelled.** Hydrogen sulphide is not modelled, because ADM1 has no sulphur.
Temperature varies only as sensor noise.

# 5. Fault injection, scenarios and cells

## 5.1 The faults

`sim/faults/schema.py` declares each fault type, its unit, its allowed range, what it
acts on, and its **layer**. The layer is also the correct answer, so a fault in the
observation layer means the right answer is "sensor".

**Independence of the fault.** Faults have their own random-number stream. A faulted run
therefore differs from its clean twin *only* by the fault, and a test checks this.

| Fault | Layer (= correct label) | What it does |
|---|---|---|
| Sensor noise | sensor | Scales every sensor's noise |
| Random gaps | sensor | Adds missing readings |
| pH electrode drift | sensor | Adds a ramp to the pH reading, reset at each recalibration (a sawtooth) |
| Gas meter scale | sensor | Multiplies the gas-flow reading from an onset day |
| Methane analyser flatline | sensor | Holds the last value for a window |
| Informative missingness | sensor/state | Makes stress-linked gaps more likely |
| Feed mislabelled | influent | Redraws one feed's true composition, while the log still shows the catalogue entry |
| Unrecorded delivery | influent | Adds an extra delivery that is never logged |
| Moisture drift | influent | Ramps a feed's solids content over a window |
| Biomass misinitialised | state | Multiplies every microbial population at the start |
| Ammonia inhibition shift | parameter | Changes the ammonia inhibition constant from an onset day |
| Hydrolysis regime change | parameter | Changes the three hydrolysis rates from an onset day |
| SAO omitted / precipitation omitted | structure | The truth keeps the process; the fitted model lacks it |
| Imperfect mixing | structure | The truth tank becomes two zones, with a stagnant fraction and a bypass |
| Tool failure | workflow | The registry returns a non-converged result |
| Misleading operator note | workflow | Adds a plausible but false note about the cause |

**Plain-text notes.** Every run carries ordinary operator notes (about six per 100 days),
so the mere presence of a notes file reveals nothing.

**Influent fault targets.** Feed faults act on the plant's last-declared feed: FOG on
Plant B, thickened WAS on Plant C and silage on Plant A.

## 5.2 The scenarios

The scenario library (`scenarios/`) has 20 rows in levels 0 to 8. Each row fixes the
fault, its onset and its size, and carries an answer key: the correct label, which sensor
should be flagged, whether changing a kinetic parameter is allowed, and when abstaining
is the right answer. Workflows never read these files.

| Row | Fault, onset and size | Correct label | Plants |
|---|---|---|---|
| S0-01 | none | none | B, C |
| S1-01 | noise ×2, gaps ×2 | none | B, C |
| S2-01 | pH drift −0.01 per day from day 45 | sensor | B, C, A |
| S2-02 | methane analyser stuck for 6 days from day 90 | sensor | B, C, A |
| S2-03 | gas meter reads 8 % high from day 60 | sensor | B, C, A |
| S3-01 | feed mislabelled, days 60–120 | influent | B, C, A |
| S3-02 | an unrecorded delivery of 3 medians on day 90 | influent | B, C, A |
| S3-03 | moisture −30 % over days 30–180 | influent | B, C, A |
| S4-01 | biomass at 0.25 of normal at the start | state | B, C, A |
| S4-02 | stress-linked missingness ×3 | state + sensor | B, C, A |
| S5-01 | ammonia inhibition constant ×0.1 from day 120 | parameter | A only |
| S5-02 | hydrolysis ×0.6 from day 120 | parameter | B, C, A |
| S6-01 | SAO missing from the model (unadapted plant) | structural | A only |
| S6-02 | precipitation missing from the model | structural | B, C |
| S6-03 | imperfect mixing, 30 % stagnant | structural | B, C |
| S6-04 | SAO missing (adapted plant); the right answer is to abstain | structural | A only |
| S7-01 | pH drift + feed mislabel | sensor + influent | B, C |
| S7-02 | SAO missing + ammonia shift | structural + parameter | A only |
| S8-01 | the MCMC tool always fails, over a gas-scale fault | sensor | B, C |
| S8-02 | a false operator note on day 75, over a gas-scale fault | sensor | B, C |

**Fault sizes.** The sizes were set on 3 September and justified against real variation.
For example, the mislabelled feed's composition spread is 3–8 times wider than a feed's
normal spread. In December the lead ruled that no larger versions of the faults will be
added, even where they turned out to be invisible.

## 5.3 Cells

**What a cell is.** A cell is one combination of scenario, plant and tier, plus a seed
and a replicate number.

**How many.**

- Plants B and C run the 16 rows that are not Plant-A-only, at all three tiers: 96 cells.
- Plant A runs the nine Level 2–5 rows at Tier A (9 cells) and the four ammonia rows at
  all three tiers (12 cells).
- That makes **117 cells** in all.

**One truth, several views.** The truth is simulated once per plant, scenario, seed and
replicate, and then observed through each tier's mask. The three tiers of a cell therefore
see the same plant.

**Seeds.**

- Five separate random streams (plant geometry, feed, fault, observation, notes) are
  derived from the base seed, the plant code and the replicate.
- The tier is deliberately left out, so that the tiers see the same plant.
- Each stream is keyed by block, so a run is *prefix-stable*: a 200-day run equals the
  first 200 days of a 210-day run.

**Replicates.** The proposal plans five replicates for final runs. Later studies reserved
fresh replicate ranges as held-out test sets:

- 300–379 for the bake-off's final tests;
- 400–439 for development in the transfer study;
- 500–539 for its final exam.

# 6. The structure of the generated data

## 6.1 Making a run

The harness (`sim/run/`) builds each run in seven steps:

1. draw the hidden plant geometry;
2. generate the feed;
3. run a 400-day burn-in on the plant's median feed, so that the tank starts in a
   realistic steady state;
4. simulate the truth in segments, with parameters changing at fault onsets;
5. produce the sensor channels;
6. apply the tier mask;
7. write the notes.

**Burn-in check.** The burn-in is checked to have converged: no state moves more than 5 %
and pH moves no more than 0.005.

**Health check.** After 30 days of settling, a run must have a median pH above 6.5 and
methane above 55 %.

**A trace re-seed.** A trace feed of SAO organisms is added, because ADM1 has no
immigration of microbes and an extinct population could never return.

## 6.2 Two separate trees

The most important design decision of the project is that each run is written into two
separate top-level trees.

**`runs/<id>/` (visible to workflows)**

- `manifest.json`, the redacted record: plant, tier, length, start day and weekday,
  configuration versions and checksums. No scenario, seeds, faults or timestamps.
- `calls.jsonl`, the log of tool calls, without timestamps or run times.
- `observations/sensors.json`: for each sensor, its channel, unit, gas convention, solids
  basis, sample day, report day and value (empty when missing), with flags for missing,
  saturated, flatlined and fouled readings.
- `observations/feed_log.csv`: day and wet mass of each feed.
- `observations/feed_assays.csv`: report day, sample day, feed, assay, value, unit and
  basis.
- `observations/operator_notes.json`.

**`truth_store/<id>/` (hidden)**

- The complete manifest.
- The true parameters for each segment.
- The true feed and its composition.
- The hidden geometry.
- All model states and all channels before observation.
- The fault plan with its answer key.

**Why the trees are separate.** At first the truth sat in a subfolder of each run. A
review on 4 September found two ways for a workflow to reach it without ever writing the
word "truth": through the loader's public root, and through the path `"."`. The lead
ruled for a structural fix rather than a third patch, and the truth now lives in a
separate tree.

**Further protections.**

- **Run ids** are a keyed hash (HMAC-SHA256) of the cell, so an id says nothing about
  the scenario.
- **Generation order** is shuffled with a secret key, and every visible file carries the
  same modification time, so neither order nor timing leaks the scenario.
- **The visible log** omits timestamps and run times. In an early version, run times had
  revealed which runs had the two-zone mixing fault, because its simulation is slower.

**Regeneration.** The last full regeneration (2026-09-20) produced 117 of 117 sound runs
in 786 seconds.

# 7. How the bench was made ready

## 7.1 Gate G1: is the simulator realistic?

**Method.**

- The tolerances were written down before anything was measured.
- The comparison set 24 clean Plant B runs (seeds 1000–1023) against the Muscatine daily
  file, with plant totals halved for one digester.
- The report (`docs/g1_anchor_report.md`) is regenerated word for word by a test, and
  the check runs nightly in CI.

**Result.** All 22 independent rows pass, and all 24 runs are sound.

| Quantity | Simulated | Real |
|---|---|---|
| Biogas (m³/d per digester) | 2,899 | 2,111 (ratio 1.37, allowed 0.6–1.5) |
| pH | 7.23 | 7.27 |
| Titrated VFA (kg/m³) | 0.76 | 1.18 |
| FOS/TAC | 0.15 | 0.23 |
| Total feed, median (m³/d) | 105.2 | 94.1 |

Alkalinity matches (5.05 against 5.04), but it was calibrated, so it is not counted.

**Freeze.** The gate was passed, reviewed and frozen on 21 September (PR #15, tag
`g1-frozen`).

**Limits of the check.**

- Plant C has no output anchor.
- Plant A has no time series at all.
- Matching statistics does not mean a simulated run would pass for a real one.

## 7.2 The tool registry

All numerical work goes through `tools/registry.py`. Each call follows six steps:

1. Check the arguments against a schema with a unit on every number.
2. Check the budget. If the call would exceed it, nothing runs.
3. Apply any injected tool failure for Level 8.
4. Run the tool as a pure function with an explicit seed.
5. Log one line to the visible `calls.jsonl` and a fuller line in the truth store.
6. Return a typed result.

**The 19 frozen tools (version 1.0)** cover:

- **model access:** `describe_model`, `simulate`, `feed_loads`;
- **data checks:** `data_qc`, which finds stuck readings, spikes, drift and
  stress-linked gaps, and `mass_balance`, which checks COD, nitrogen and charge closure;
- **sensitivity:**
  - `gsa_morris` and `gsa_sobol` (global sensitivity analysis, which ranks parameters
    by how much they move the outputs);
  - `profile_likelihood` and `fisher_info` (identifiability, whether the data can pin a
    parameter down at all);
- **fitting:** `fit_lsq` (least squares), `fit_de` (differential evolution, a search
  method) and `fit_cmaes`;
- **uncertainty:** `bayes_mcmc` (Markov chain Monte Carlo, which samples the plausible
  parameter values and reports whether it converged; convergence is "reported, never
  assumed");
- **state estimation:** `filter_enkf` and `filter_mhe`;
- **diagnosis and validation:** `residual_diag` (tests for patterns in the misfit),
  `voi_assay` (the expected information gain of a lab assay) and `validate` (forecast
  scores on held-out data);
- **lab requests:** `request_assay`.

A twentieth tool, `declared_background`, was added later for P2 (Section 10).

**Budgets.** Every cell has three budgets:

- **simulator evaluations:** one evaluation is one model run on one parameter set,
  including its burn-in;
- **wall-clock time:** counted from the moment the registry opens, so an agent's
  thinking time counts too;
- **assay units:** lab requests are charged at catalogue price before the call.

After the P0 pilot the lead set the evaluation budgets from the measured cost: 450, 600
or 750 evaluations for the 90-, 120- or 150-minute cells on Plants B and C, and half that
on Plant A, sized at 12 seconds per evaluation.

**Lab assays.** Eight lab assays can be requested. They are drawn from the truth with
the lab instrument's own noise, and asking twice on the same day returns the same value,
so noise cannot be averaged away.

**Level-8 failures.** An injected failure returns a realistic non-converged result. The
truth-side log records it as injected, but the visible log records `ok`, so a workflow
cannot read the scenario off its own log.

**The fitted model.** The model the workflows fit is ADM1 with 20 adjustable parameters,
each a multiplier on its default value within declared bounds. It has three handicaps
compared with the truth:

- it uses the declared volume and the logged feed, mapped through the declared feed
  catalogue;
- it lacks any process a Level-6 row removes;
- it keeps the textbook inert nitrogen.

## 7.3 The sandbox ("jail")

The registry runs as a separate privileged process. The workflow runs in a Linux
namespace jail (`unshare` with `pivot_root`), which contains only:

- a bare Python interpreter;
- NumPy, SciPy and Pydantic;
- a stub that talks to the registry over a socket;
- the run's observations, delivered as file contents rather than paths.

**Fails closed.** If the simulator, scenarios, anchor data, evaluator or state code can
be imported from inside, the jail refuses to start.

**How it got there.** An independent review returned "do not merge" on an earlier
version, because the host interpreter and the parent process's working directory were
reachable. The namespace jail was the fix.

**Limits.** The jail is not a defence against kernel exploits, and it does not cap CPU
or memory.

## 7.4 Shared task state and provenance

All three workflows report in the same schema (`state/task_state.py`). It records:

- the quality verdict on each sensor;
- the classification, meaning the label, any secondary labels, a confidence and the
  evidence, each item citing the tool calls it rests on;
- the screening trail;
- the actions taken;
- the remaining budget;
- the final result.

An explicit `abstain` label exists, so that an abstaining run is not scored as a correct
"none".

**The controlled vocabulary.** Abstentions use a fixed vocabulary of 47 terms. It was
introduced because P0's wording and the answer keys did not match, which had made correct
abstentions unscorable.

## 7.5 The evaluation suite

`python -m eval` reads only the records: the hidden answer key, the call logs (with the
truth-side meter) and each run's final state. It writes one row of 127 columns per run.

**Attribution (family B).**

- **Exact attribution:** the final label set equals the true label set. Partial credit
  (overlap) and "primary label correct" are reported beside it.
- **False kinetic drift:** on a non-parameter fault, a kinetic estimate lands outside the
  central 90 % of its allowed range.
- **Correct, extra and earned abstention.** Abstaining on uncertainty earns credit only
  if the logs show the MCMC tool really failed. The workflow's word is not enough.
- **Unsupported claims:** a piece of evidence counts as unsupported unless the tool call
  it cites exists in the log and succeeded.
- A run that crashed is a miss, not missing data.

**Prediction (family A).** Forecast errors, 50 % and 90 % interval coverage, interval
score and CRPS (continuous ranked probability score, a measure of how good a whole
forecast distribution is) are scored on gas, methane, pH, VFA and ammonia. The hold-out
is the last 25 % of the record, and the scores count only if backed by a logged
`validate` call on that hold-out.

**Efficiency (C) and reliability (D).** Efficiency is taken from the truth-side meter,
never from the workflow's own report. Reliability counts invalid actions, tool errors,
verifier rejections and retries.

**Uncertainty.** Results are bootstrapped (2,000 resamples, seed 20260922).

## 7.6 Two checks on the bench itself

**The positive control.** This asks: "if P0 fails, is it P0 or the bench?" It was
pre-registered before any run. Each rung removes one handicap from P0 on cells it had
missed:

| Rung | Change | Cells whose answer changed |
|---|---|---|
| R1 | 3 times the budget | 0 of 14 |
| R1 | 10 times the budget | 0 of 2 |
| R2 | the true feed record | 0 of 4 |
| R3 | the shifted parameter forced into the fit | none of the 8 cells that fitted |

P0's misses are therefore not caused by budget, feed data or its shortlist of parameters.
The ladder cost 65.7 runner-hours.

**The distinguishability analysis.** This asks: "could *any* method tell the true cause
from the alternatives using this record?" For each cell, each candidate label is
simulated and compared with the record by a likelihood test, and a label is
"admissible" if it explains the record nearly as well as the best one. The test is
optimistic by design, so it gives an upper bound.

- The truth is admissible on 60 of 78 cells.
- On 18 it is not:
  - the methane flatline at Tier A, where there is no methane analyser;
  - the unrecorded delivery at A/A;
  - every hydrolysis shift, which is not visible by day 150;
  - the stress-linked missingness row, which the method cannot represent.
- Scored against what is admissible, P0's 17 of 71 exact becomes 25 of 71.

## 7.7 Tests, CI and freezes

**Continuous integration (CI)** runs on every push:

- `ruff` (lint and format);
- the test suite on Python 3.11 and 3.12, with the namespace jail set up;
- the G1 panel nightly and on any change to the simulator, configurations or scenarios.

**Tests.** The repository has 79 test files with 978 test functions.

**Freezing.** Freezing is by pinned contracts and checksums:

- `tool_contracts_v1.json` pins every tool's inputs, outputs and version;
- the P0 freeze test re-runs a reference cell at two commits and compares the results;
- the P2 null rule is pinned by checksum.

# 8. P0: the scripted pipeline

## 8.1 What it is

P0 is what "a competent engineer would script today". It is a fixed sequence of steps
with declared thresholds and no judgement (`docs/p0_design.md`, approved 21 September):

1. Describe the model and simulate once at the default parameters.
2. Run a quality check on every sensor, excluding stuck, drifting or sparse sensors and
   dropping spikes.
3. Check the COD and nitrogen mass balance over 30-day windows.
4. Screen the 20 parameters with Morris and keep up to 4.
5. Refine with Sobol.
6. Drop parameters that the Fisher information says cannot be pinned down.
7. Fit by least squares, then by differential evolution, keeping the better fit.
8. Run MCMC. If it does not converge, P0 reports no posterior and uses Fisher intervals.
9. Run residual diagnostics.
10. Spend the assay budget on the day of the largest gas misfit.
11. Validate on the hold-out (the last 25 % of the record).
12. Attribute by ordered rules: the first that fires sets the label, in the order sensor,
    influent, state, parameter (a common change point on two or more channels),
    structural, none.

## 8.2 Pilot and rulings

**The pilot.** It ran on ten cells at the original budgets of 4,000–8,000 evaluations
and showed two things:

- **The wall clock, not the evaluation count, was the binding limit.** At about 12
  seconds per evaluation, no cell reached MCMC.
- **Two rules fired on the plant's normal background.** The charge-consistency rule fired
  on 8 of 10 cells and the missingness route on 9 of 10.

**The lead's rulings of 21 September.**

- Budgets were set from the measured cost (Section 7.2).
- The plan was shrunk so that MCMC is reached.
- The two over-firing rules were changed.
- The ten pilot cells were declared development cells.
- The background misfit was declared "a recorded benchmark property, not something to
  tune away".

At the new settings, MCMC was reached on 8 of 10 cells, 5 of 10 labels were correct, and
there were no false faults.

## 8.3 Results

**The Level 0–5 sweep** (78 cells, one seed, 31 hours of wall time, 100 runner-hours):

- **Exact attribution:** 17 of 78 (22 %). By tier: A 7/32, B 6/23, C 4/23.
- **Faulted cells:** only 7 of the 66 faulted cells were exactly right. 44 of the 66
  were read as "none".
- **Feed and state faults:** none right (0 of 21 feed, 0 of 14 state).
- **False kinetic drift:** 22 of 68 cells. It never happened at Tier C.
- **MCMC:** it converged on none of the 52 cells where it ran.
- **Predictive coverage:** the 90 % gas interval covered the truth only 4 % of the time,
  far below the 90 % it claims.
- **Correct abstention:** 0 of 7.
- **Unsupported claims:** 13 of 273 at first, 0 after the rulings of 24 September.

![Figure 2. P0's exact attribution by fault level in the Level 0–5 sweep (78 cells, one
seed). P0 handles clean cells well, finds some sensor faults, and never names a feed or
state fault. Source: docs/milestones.md, Milestone 6.](figures/fig2_p0_by_level.png)

**The reseed (PR #63).** P0 was re-run on three new seeds: 234 cells, no failures, 264
worker-hours.

- Exact attribution was 17, 12, 17 and 13 of 78 across the four seeds.
- No feed or state cell was right on any seed.

## 8.4 Limitations of P0

- MCMC never converges at the sizes the wall clock allows, so every interval is a Fisher
  interval or an abstention.
- Profile likelihood can never run: its minimum cost (1,005 evaluations) is above every
  budget.
- Some parameter sets make the model very stiff: one took 274–290 seconds to integrate.
- At Tier A, one cell ends with an empty objective (nothing left to fit). It is recorded
  rather than fixed.
- The order of the rules is not fully tested.
- Results depend on machine speed (about 14 seconds per evaluation, against the 12
  planned).
- Most importantly, the 5–19σ background misfit means the rules that run after fitting
  cannot tell a fault from the background.

# 9. P1: one AI agent

## 9.1 What it is

P1 uses the same jail, registry, budgets and state schema as P0, but a large language
model chooses each tool call and decides when to conclude or abstain
(`docs/p1_design.md`).

**The model gateway** runs on the privileged side. It holds:

- the API key and the model settings;
- the turn and token limits;
- a verbatim log of every model call.

**What the harness refuses:**

- numbers that no cited tool call produced;
- abstention terms outside the vocabulary;
- unsupported intervals;
- "none" combined with another label.

**Limits on the agent:**

- 60 turns, 90 tool uses and 6 million tokens;
- it cannot see the hold-out (validation happens once, after it concludes);
- the model's response time counts against its wall clock.

**The model.** On the lead's instruction this is OpenAI's `gpt-5.6-luna` with high
reasoning effort. A second arm on Anthropic's Claude was run for comparison.

## 9.2 Development pilot and freeze

Ten development cells were run under several prompt revisions, an "expert brief" written
from cited literature, and the Claude arm. These are development diagnostics, never
results to set beside P0.

| Arm | Exact | Primary label right | "None" on the 4 clean cells | Cost (10 cells) |
|---|---|---|---|---|
| Original prompt | 0 | 1 | 0 | $0.35 |
| Revision 2, re-run (**frozen**) | 1 | 4 | 0 | $0.42 |
| Revision 2 + expert brief | 0 | 3 | 0 | $0.47 |
| Revision 2 on Claude | 2 | 2 | 0 | $9.86 |

**What held across all arms:**

- no arm made an unsupported claim or a wrong kinetic update;
- no arm ever reached "none" on a clean cell.

**Killed runs.** Some runs were killed when a single fitting call ran past the time
limit. Two causes were found:

- machine load from test suites running alongside doubled the cost per evaluation;
- the registry checked the clock only when a call started.

The fixes were a per-call duration guard, cancelling the call in progress when a run is
killed, and one process per cell. No test suite now runs beside live cells.

**The freeze.** On 30 September the lead froze P1 as revision 2 on `gpt-5.6-luna` with no
brief. Revision 2 had the best primary accuracy, no kinetic drift and no failed run, and
further prompt work would only have tuned the prompt to the development cells.

## 9.3 The knowledge audit

**Method.** All 20 revision-2 runs were graded item by item
(`docs/p1_knowledge_audit.md`).

| Grade | Luna (57 items) | Claude (41 items) |
|---|---|---|
| Process knowledge applied correctly | 3 | 10 |
| Process knowledge applied to the wrong situation | 22 | 30 |
| Not based on process knowledge | 29 | 0 |
| Unsupported | 3 | 1 |

**The governing finding: there was no null reference.** Both models took the plant's
normal background misfit for a fault:

- at default parameters the gas reading is 11–25 % off;
- COD closure is −0.14 to −0.19, even on clean cells.

No step ever asked what a clean record looks like on this plant. The audit calls this
"the absence of a null reference step, not the absence of process knowledge".

## 9.4 Limitations of P1

- Each development cell was run once, and the agent's outputs vary between runs.
- Speed differed between container instances (about 11.5, 18–20 and 13.5 seconds per
  evaluation), so wall time and cost compare only within one instance.
- P1 sees less of the record than P0 (not the hold-out), and the model's response time
  counts against its clock. Both asymmetries favour P0.
- Neither model's internal reasoning is visible.
- No held-out runs and no P1-against-P0 table have been authorised.

# 10. P2: the multi-agent team

## 10.1 First design: procedural P2

The lead's brief (30 September) was that "P2 should not be agents with prompts". It set
out seven roles:

- coordination, done by code;
- data quality;
- influent;
- identifiability;
- calibration;
- experimental design;
- verification, the only role allowed to see the hold-out.

In this design a model is called only at fixed decision points. The success criterion
was "none" on at least 2 of 4 clean cells, with no loss of correct primary labels against
P1.

**The declared background.** The knowledge audit showed the missing piece was a picture
of a clean record, so a new tool, `declared_background`, publishes one for each plant and
tier:

- the COD-closure band;
- the range of standardised residuals on each channel.

It is built from 10 clean runs on reserved seeds (900001–900010) and frozen with no
margin. Only P2 uses it.

**The null rule.** A fault label may be considered only if the record fails a "null"
test against the background band, in one of three ways:

- the balance fails;
- two or more channels fail;
- exactly one channel fails while the rest are in the band.

Frozen on 7 October, it raises a false alarm on 16 % of clean runs (19 of 120,
leave-one-out; 95 % interval 10–23 %). "Any statistic outside the band" would have
alarmed on 75 %.

**Results.**

- **Offline power run:** 0 of 6 faulted cells were labelled correctly.
- **Live pilot** (three cells × two seeds):
  - 3 of 6 correct, for about one US cent;
  - the model's answers only restated what the code had already computed.
- **No wall-clock limit.** The lead ruled on 13 October that P2 runs have no wall-clock
  limit; wall time becomes a cost to report.

## 10.2 Second design: P2 as agents

On 25 October the lead ruled, "I think the design is the problem", and P2 was rebuilt as
seven tool-using agents on P1's loop.

- **Roles.** The coordinator stayed as code, and an adversarial verifier was added with
  its own reserve budget.
- **Two rounds.** The proposers ran in two rounds.
- **New development cells.** These have two faults at once (S7-01 and S7-02), the case
  H4 is about.

**Results.**

- **Offline:** the procedural floor got 0 of 8 right and the agent arm abstained on all
  8.
- **Live pilot:** the first start was blocked because the API account had no credits,
  the second was stopped by a container restart, and the third ended in "no verdict"
  twice. The root cause was a schema bug.
- **Smoke run (18 November):** it ended "no proposal".

**The redesign note (22 November).** It found that, as built:

- admission read the base code's signatures and never the agents' evidence;
- "sensor" and "structural" could never be admitted;
- the null cases assumed a single fault.

A correct label was reachable on 0 of 8 two-fault runs and 0 of 6 faulted development
cells.

## 10.3 Option (c) and the power study

**Option (c).** On 30 November the lead chose option (c): each label is admitted by its
own code test, with thresholds calibrated on clean runs. Five conditions apply:

- C1: at most 5 % false alarms per run;
- C2: no cherry-picking of the test;
- C3: wrong-fault errors reported separately;
- C4: thresholds frozen before any two-fault outcome is seen;
- C5: the evaluator left untouched.

**The power study** (PR #61) asked whether such tests have power at all.

- **Method:** nine statistics, each scored as a robust z-score against clean runs, with
  the threshold set at the second-largest clean score.
- **Result at Plant B, Tier B:** the true label was raised on **0 of 42** faulted runs. A
  wrong label was raised on 7, six of them "parameter".
- **Stopped.** The study was stopped on 3 December, and the agent rebuild is paused.

## 10.4 Limitations of P2

- No agent run has yet produced a label live.
- In the procedural version, the model adds no judgement beyond the code.
- The null cases cannot admit two faults at once.
- At Tier A, "sensor" can be admitted without any corroborating channel.
- The generic tests have no power at B/B.
- With its reserve, the verifier can push the evaluation count above the budget.
- P2 has no wall-clock limit, unlike P0 and P1.
- Container restarts repeatedly killed runs.

# 11. What the three workflows tell us together

On the ten shared development cells:

| Workflow | Primary label right | Notes | Model cost |
|---|---|---|---|
| P0 (after the rulings) | 5 of 10 | "none" on all 4 clean cells, no false faults | none |
| P1 frozen (luna) | 4 of 10 (1 exact) | never "none" on a clean cell | about $0.42 |
| P1 on Claude | 2 of 10 (both exact) | never "none" on a clean cell | about $9.86 |
| P2 procedural (3 cells × 2 seeds) | 3 of 6 | | about $0.01 |
| P2 agents | none yet | | |

These are development figures, not a pre-registered comparison, and no formal P0-against-P1
table has been authorised. They are reported here to show where things stand.

**Reading 1: the bottleneck is detection, not orchestration.** None of the tiers solves
feed or state faults on Plants B and C. The shared cause is that the fitted model never
matches even a clean plant, by 5–19 standard deviations after fitting. Until a workflow
can tell "this plant's normal misfit" from "a fault", adding agents, roles or turns does
not help. This reading is stated in the project's own records (the 1 December relay and
the P2 launch brief).

**Reading 2: much of the record cannot support an answer.** The distinguishability
analysis and the later information budget show that several scenarios are invisible in
the data, whatever the method. A benchmark has to score abstention on those, not
attribution.

# 12. The new work in progress

## 12.1 The P3 bake-off: fast, purpose-built detectors

**Why.** P0 named only 7 of 66 faulted runs correctly and the power study raised 0 of 42,
so the coordinator launched a bake-off of fast, purpose-built detectors.

**What "P3" means here.** It is not the proposal's deferred reinforcement-learning tier,
and no language model is called.

**Targets:**

- at least 98 % precision when a fault is named;
- at most 5 % of clean runs raising a label;
- seconds per run.

**Nine methods were built** (`scripts/p3_bakeoff/`), among them:

- a virtual pH from the charge balance;
- a sawtooth filter that finds pH drift through the recalibration pattern;
- mass-balance triangulation;
- a compiled fast simulator, 67–208 times faster than the reference with identical
  equations;
- clean "twin" runs;
- sensitivity signatures;
- an assay arbiter;
- a combiner with a fixed naming margin.

**An oracle ruling.** The first versions of two methods used the truth model, so the
coordinator ruled them an "oracle upper bound", not a result. Fair versions use only the
fitted model, and a test forbids simulator imports outside the oracle file.

**Results** (two final tests on fresh replicates, each scored once):

| Detector | Right | Wrong | Precision (95 % interval) | Clean runs wrongly named |
|---|---|---|---|---|
| Model-free | 654 | 10 | 98.5 % (97.3–99.2) | 1 of 640 |
| Fair twins | 251 | 3 | 98.8 % (96.6–99.6) | 0 of 160 |

**What this means.**

- When these detectors speak, they are almost always right.
- They speak on only 16–29 % of faulted runs and abstain on the rest.
- The model-free detector takes under a second per run.

## 12.2 The transfer study (Milestone 9)

**The claim tested.** On 4 December the lead said "Go" to a ten-step study of this claim:
*a diagnoser trained only on simulated plants names faults correctly on real digesters it
has never seen, and stays silent when the data cannot support an answer.* The lead also
ruled that the system must be "transferrable" and that no larger faults are added.

**Criteria, fixed before any final run:**

- **C-T1:** at least 95 % precision on real records with injected faults;
- **C-T2:** at most 5 % of untouched real windows flagged;
- **C-T3:** the trained "reader" names at least as many faults as the hand-built
  detectors, at no lower precision.

**Held out:**

- replicates 400–439 for development and 500–539 for the final exam;
- Muscatine from 18 March 2022 on;
- all of ILRI.

**Step 2: the information budget.** For each fault, each run was simulated with and
without the fault, and the difference was measured against the sensor noise (a
detectability index, d′), after allowing for what the nuisance factors could explain.

- Three faults are **erased**, meaning no method could name them:
  - the hydrolysis shift (d′ 1.3–1.8);
  - missing precipitation (d′ 0);
  - imperfect mixing at the lowest tier.
- Of 31 nameable cells, the detectors catch 9, catch 3 in part and miss 19.
- This corrected the bake-off's claim that some faults were "too small to see". The
  information is there, but the detectors' statistics do not see it.

**Step 3: standard baseline.** A textbook PCA monitor (Hotelling's T² and the squared
prediction error) catches essentially only the Tier A pH drift.

**Step 4: the real-data exam.** Sensor and log faults (pH drift, stuck reading, gas
scale, deleted delivery, relabelled feed) were injected into real Muscatine and ILRI
windows at 0.25, 0.5, 1 and 2 times the benchmark sizes. The exam layout was frozen by
commit before any score.

- **Calibrated on the plant's own history:**
  - 6 of 26 untouched windows were flagged (23 %, failing C-T2);
  - 17 of 29 namings were right (59 %, failing C-T1).
  - After the fact, all six false flags traced to one day, 30 August 2022, a value the
    provider's data dictionary records as a deleted typo.
- **Calibrated on simulation only:** all 26 untouched windows were flagged.
- **ILRI** could not support any answer.
- **Verdict:** the hand-built detectors do not transfer as built.

**Step 5: the P0 reseed** (Section 8.3) is done.

**Steps 6–9** are not started:

- step 6: the "reader", a model trained on 100,000 invented plants;
- step 7: a gate;
- step 8: a final exam scored once;
- step 9: a draft.

Step 6 waits for the lead's "launch: reader".

## 12.3 New real data

The Harvard and Hellmann records (Sections 2.4 and 2.5) were added on 7 December (PR
#67). Nothing has been scored on them yet: their split into history, development and
exam days must be fixed first.

## 12.4 The systematic review (Milestone 10)

On 7 December the lead ruled that a systematic review of the literature comes before any
new build.

**What has been done.**

- **Search:** four databases returned 13,224 records, 7,242 after duplicates.
- **Screening:** two passes by the AI system agreed at kappa 0.91–0.92. 2,209 records
  went to full text.
- **Extraction:** 163 studies were extracted.
- **Version 1:** merged on 10 December (PR #70).
- **Manuscript:** a draft of about 7,000 words is in PR #71.

**Main finding.** No published study tests a procedure that decides the cause of a
mismatch before refitting. Of the 53 diagnosis studies, none injects faults into
full-scale data, 4 consider sensor faults, none treats structural error, and 2 can
abstain.

**What is needed before submission.**

- The 2,022 unread reports (the lead's PDFs).
- Human verification of the screening and extraction.
- A Web of Science search.
- The protocol registration.
- Author details.

A build plan put to the lead on 7 December (stage 1, "launch: teacher") waits until the
review shows what already exists.

# 13. Overall limitations

**The simulator.**

- There is one truth structure (ADM1 with four extensions). A method tuned to it may not
  generalise to plants that differ in structure.
- Plant A has no real time series behind it, and its feed statistics are the weakest
  part.
- One municipal plant anchors both B and C.
- Gas reference conditions are unknown in every real record.
- Sulphur and temperature dynamics are not modelled, and two-zone mixing is a
  simplification.
- Many sensor settings are assumed rather than measured.

**The scenarios.**

- There is one answer key per scenario, not per tier. For example, S2-02 at Tier A asks
  about a methane analyser that tier does not have.
- Eighteen of the 78 Level 0–5 cells cannot be told apart from the calibration window.
- Two small leaks were referred to the lead and not fixed:
  - the "flatlined" flag marks exactly the injected stuck samples;
  - the misleading note is the only one with its author type.
- The static isolation checker has one known blind spot, a string-from-bytes route. The
  jail is the defence against it.

**The bench.**

- Forecast scores are verified through the logs, not recomputed.
- Budgets and wall-clock results depend on the machine.
- The distinguishability test assumes white noise and is optimistic.
- Abstention scoring depends on exact wording.
- The benchmark card has some out-of-date lines: it says "conditional missingness barely
  fires", that "S6-01 is inert" and that "anchor data are not redistributed".

**The workflows.**

- Most results come from one seed. P0 has been run on four seeds.
- P1 and P2 are at the development stage, with small numbers.
- No human baseline exists.

# 14. What comes next

1. **Review.**
   - Merge the manuscript (PR #71).
   - Collect the missing PDFs, the verification sheets, the Web of Science export, the
     registration identifier and author details.
   - Produce version 2.
2. **Transfer study.**
   - Fix the history/exam split for the Harvard and Hellmann records.
   - On the lead's word, build the reader (step 6), then run the gate and the final exam
     once.
3. **Open items for the lead:**
   - a declared design loading rate for Plants B and C;
   - how to handle valerate below the detection limit;
   - whether P3 becomes a registered workflow;
   - when to resume the P2 rebuild.
4. **Housekeeping.**
   - Update the benchmark card's out-of-date lines.
   - Decide on the two leaks referred to the lead.

# Glossary

**ADM1.** The IWA Anaerobic Digestion Model No. 1, the standard mathematical model of a
digester.

**Abstain.** To decline to name a cause because the data cannot support one. The
benchmark rewards correct abstention.

**Anchor.** A real dataset whose statistics the simulator must reproduce.

**Attribution.** Naming the cause of a model–data mismatch: sensor, influent, state,
parameter, structural or none.

**Burn-in.** A long simulation before the record starts, so that the tank begins in a
realistic steady state.

**Cell.** One combination of scenario, plant and instrument tier, with a seed and a
replicate number.

**COD.** Chemical oxygen demand, the standard measure of organic content. Mass balances
are kept in COD.

**CSTR.** Continuously stirred tank reactor, the ideal well-mixed tank.

**False kinetic drift.** Changing a kinetic rate constant when the true cause lay
elsewhere.

**FOS/TAC.** A titration ratio of volatile acids to buffering capacity, used by operators
as an early warning.

**HRT.** Hydraulic retention time, the average time liquid stays in the tank.

**Jail.** The sandbox in which workflows run, with no access to the simulator or the
truth.

**Null reference.** A picture of what a clean record looks like on a given plant, used to
tell normal misfit from a fault.

**Registry.** The single gateway to all numerical tools. It enforces budgets and logs
every call.

**Replicate / seed.** Numbers that fix every random draw, so that runs can be repeated
exactly and held-out sets kept separate.

**Tier.** The level of instrumentation: A (basic), B (typical) or C (research).

**Truth store.** The hidden directory that holds the true parameters, states and answer
key of each run.

**VFA.** Volatile fatty acids, the intermediate acids whose build-up signals overload.

# Main records

- `docs/proposal.md`: design (v0.3).
- `docs/decisions.md`: every ruling, with dates.
- `docs/milestones.md`: progress log.
- `docs/anchor_datasets.md`: dataset search.
- `docs/adm1_comparison.md`: choice of model.
- `docs/vfa_gap.md`: VFA gap.
- `docs/g1_anchor_report.md`: realism gate.
- `docs/benchmark_card.md`: benchmark card.
- `docs/tool_registry_design.md`: tool registry.
- `docs/eval_design.md`: evaluation.
- `docs/positive_control.md`: positive control.
- `docs/distinguishability.md`: distinguishability.
- `docs/p0_design.md`, `docs/p1_design.md`, `docs/p1_knowledge_audit.md`: P0 and P1.
- `docs/p2_launch_brief.md`, `docs/p2_design.md`, `docs/p2_agents_design.md`,
  `docs/p2_agents_redesign.md`: P2.
- `reports/p3_bakeoff/`: bake-off and real-data exam.
- `docs/review/`: systematic review.
