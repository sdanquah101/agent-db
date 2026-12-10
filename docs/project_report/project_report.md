---
title: "AD-AgentBench: what has been built and what we have found"
subtitle: "Project technical report, 10 December 2026"
---

# About this report

This report explains the AD-AgentBench project from the beginning, for a reader who took
no part in it. It covers the work from the project's start on 2 September 2026 to
10 December 2026. It assumes no knowledge of anaerobic digestion, of process modelling or
of how the software was organised. Each idea is explained when it first appears, and a
glossary at the end collects the terms.

The report is in eight parts:

- **Part A** gives the background: what a digester is, what a model of one is, what goes
  wrong when the two disagree, and what the project set out to do.
- **Part B** describes the real plant data we downloaded, how each file is laid out, and
  how we handled it.
- **Part C** describes the simulator: the model of the digester, the three simulated
  plants, the feed generator and the sensor model.
- **Part D** describes how faults are injected, the test scenarios, the test cells, and
  the layout of the data each simulated run writes to disk.
- **Part E** describes how the bench was made ready: the realism check, the tool
  registry, the sandbox, the scoring and the checks on the bench itself.
- **Part F** describes the three workflows that were tested, P0, P1 and P2, with the
  results and limits of each.
- **Part G** describes the fast detectors known as P3 and the study of whether they work
  on real plant data, which is the work in progress.
- **Part H** gives the overall limitations and what comes next.

**Where the facts come from.** Every number is taken from a record committed to the
project's repository: mainly the progress log (`docs/milestones.md`), the log of decisions
(`docs/decisions.md`), the design notes and the reports under `reports/`. Where a
statement is our inference rather than a recorded fact, it says so.

**What is left out.** The systematic review of the literature is a separate document and
is mentioned only briefly. Two datasets that were downloaded on 7 December 2026 and have
not been used in any experiment are not described.

# Summary

AD-AgentBench is a benchmark, meaning a standard test with known answers. It tests
software that diagnoses why a mathematical model of an anaerobic digester disagrees with
the measurements from the plant.

An anaerobic digester is a sealed, heated tank in which microbes break down sewage
sludge, manure or food waste without oxygen and produce biogas. Engineers build models of
these tanks to predict how they will behave. When the model and the plant's measurements
disagree, the cause can lie in one of five places:

- a **sensor**: the reading is wrong, and the plant is fine;
- the **influent**, meaning the feed: what went into the tank is not what was written in
  the log;
- the **state**: the population of microbes in the tank was not what the model assumed;
- a **parameter**: one of the rate constants that describe the biology has changed;
- the **structure**: the model leaves out a process that matters in this plant.

On a real plant nobody knows which of these is the true cause, so no diagnosis method can
be marked right or wrong. The benchmark solves this by simulating plants on a computer.
In a simulated plant we choose the cause, hide it, and then ask each method to find it.
A method is scored on three things: whether it names the right cause, whether it keeps
quiet when the data cannot support an answer, and whether it avoids "fixing" the model by
changing rate constants that were never wrong.

**What exists now.**

- A simulator of three digester plants, with a feed generator and a model of the sensors.
  Its behaviour was checked against three years of records from a real municipal plant in
  Muscatine, Iowa, and all 22 independent comparisons pass.
- A library of 20 fault scenarios, giving 117 test cells. A cell is one scenario on one
  plant at one level of instrumentation.
- A fixed set of 19 numerical tools that every method must use, with limits on how much
  computing each method may spend and a log of every call.
- A sandbox that stops a method from reading the hidden answers.
- A scoring program that marks each run on 127 measures.
- Three methods, which we call workflows: a fixed script (P0), a single AI agent (P1) and
  a team of AI agents (P2).

**What we have found.**

- **P0**, the script, got exactly the right answer on 17 of 78 cells. It never named a
  feed fault or a state fault correctly, on any of four repeats.
- **P1**, the single AI agent, was tested on ten development cells. It never said
  "nothing is wrong" on a plant where nothing was wrong.
- **P2**, the team of agents, has not yet produced a correct answer on a live run with a
  fault in it. A review of its design showed that, as built, it could not.
- All three fail for the same reason. The model the workflows are given never matches the
  simulated plant closely, even when nothing is wrong. A workflow that treats every
  disagreement as a fault sees faults everywhere, and one that learns to ignore
  disagreement misses the real faults.
- A set of fast, purpose-built detectors (called P3) is right 98.5 % of the time when it
  names a fault on simulated plants. But it names only 16 to 29 % of the faults and stays
  silent on the rest, and its settings did not carry over to real plant records.

**What is in progress.** A study of whether a diagnoser trained only on simulated plants
can work on real digesters it has never seen. Five of its ten steps are done.

![Figure 1. How the parts of the bench fit together. Real plant data are used to check
that the simulator is realistic. The simulator writes each run in two parts: a visible
part that the workflows read, and a hidden part that only the scoring program reads.
Workflows run inside a sandbox ("the jail") and reach the numerical tools only through
the registry, which enforces the budgets and logs every call. The scoring program marks
each run from the logs, the workflow's final answer and the hidden answer
key.](figures/fig1_bench_overview.png)

# Part A. Background

# 1. Anaerobic digestion in plain terms

## 1.1 What happens in the tank

An anaerobic digester is a closed tank, kept warm and stirred, into which organic waste is
pumped every day. "Anaerobic" means without oxygen. Communities of microbes in the tank
break the waste down in four stages, each done by a different group:

1. **Hydrolysis.** Large particles (carbohydrates, proteins and fats) are broken into
   small dissolved molecules (sugars, amino acids and fatty acids).
2. **Acidogenesis.** Those small molecules are fermented into organic acids, hydrogen and
   carbon dioxide.
3. **Acetogenesis.** The organic acids are converted into acetate (the acid in vinegar)
   and hydrogen.
4. **Methanogenesis.** Two groups of microbes called methanogens make methane, one from
   acetate and one from hydrogen and carbon dioxide.

The product is biogas, which is roughly 60 % methane and 40 % carbon dioxide. The methane
can be burned for heat and power. The liquid that leaves the tank is called digestate.

## 1.2 Why digesters fail

The four stages must stay in balance. The acid-producing microbes grow fast and the
methanogens grow slowly. If the tank is fed too much, or the methanogens are slowed by
something, acids build up faster than they are consumed. The pH falls, which slows the
methanogens further, and the tank "sours": gas production collapses. Recovery can take
weeks. This is why operators watch a digester closely.

One common thing that slows methanogens is ammonia, which is released when protein-rich
feeds such as manure are digested. At high ammonia levels the acetate-eating methanogens
are inhibited, and a different, slower route from acetate to methane can take over. This
route is called syntrophic acetate oxidation and matters later in this report.

## 1.3 What is measured on a plant

A reader needs to know a small number of measurements to follow the rest of the report:

- **Temperature** and **pH** of the tank, usually measured continuously by probes.
- **Biogas flow**, the volume of gas produced, and its **methane fraction**.
- **Volatile fatty acids (VFA)**, the organic acids of stages 2 and 3. A rise in VFA is
  the classic early warning of overload.
- **Alkalinity**, the tank's capacity to absorb acid without the pH falling. It comes
  mainly from dissolved bicarbonate.
- **FOS/TAC**, a ratio obtained by a simple two-step titration that operators use as a
  quick stability check. FOS estimates the acids and TAC the alkalinity. A ratio above
  about 0.4 is read as a warning.
- **Ammonia**, reported as total ammonia nitrogen (TAN).
- **Solids**. Total solids (TS) is what remains when a sample is dried. Volatile solids
  (VS) is the part of that which burns off, a rough measure of organic matter.
- **Chemical oxygen demand (COD)**, the standard measure of how much organic material a
  sample contains. Models of digesters do their bookkeeping in COD, because COD is
  conserved: every unit of COD fed must leave as methane, as digestate or as new microbes.

Two more terms describe how the tank is run. The **hydraulic retention time (HRT)** is
the average time liquid stays in the tank, equal to the tank volume divided by the daily
feed volume. The **organic loading rate (OLR)** is the mass of organic matter fed per
cubic metre of tank per day.

Some of these are measured every minute by a probe, and others only once a week by a
laboratory, with the result arriving days later. Probes drift, foul and stick. Samples go
missing. Feed deliveries are logged by hand and sometimes logged wrongly. All of this
matters to the project, because a diagnosis method sees the plant only through these
imperfect measurements.

# 2. Models, calibration and the problem this project addresses

## 2.1 What a process model is

A process model is a set of equations that describes how the contents of the tank change
over time. Given what is fed in, it predicts what comes out: the gas, the pH, the acids
and so on. Models are used to design plants, to plan feeding, and to give early warning
of failure.

The standard model is **ADM1**, the Anaerobic Digestion Model No. 1, published by the
International Water Association in 2002. ADM1 describes 19 biochemical processes, which
cover the four stages above for each type of material, together with the acid–base
chemistry that determines the pH and the transfer of gas out of the liquid. It tracks
about 30 quantities, called **states**: the concentrations of each dissolved substance,
each kind of particle and each group of microbes.

## 2.2 Parameters and calibration

ADM1 contains dozens of **parameters**. These are constants such as how fast each group
of microbes can grow, how strongly ammonia inhibits them, and how fast particles
hydrolyse. The parameters that describe rates of the biology are called **kinetic
parameters**.

Textbook values exist for all of them, but every plant differs, so a model has to be
**calibrated**: its parameters are adjusted until its output matches the plant's
measurements. Calibration is done by a fitting program that tries different parameter
values and keeps those that reduce the **residuals**, meaning the differences between
what the model predicts and what was measured.

Two ideas about calibration matter throughout this report.

The first is **identifiability**. A parameter is identifiable if the data can pin its
value down. Many ADM1 parameters cannot be identified from ordinary plant data, because
quite different values give almost the same model output. A fitting program will still
return a number for such a parameter, but the number means little.

The second is **sensitivity**, which is how much the model's output changes when a
parameter changes. A parameter can be sensitive without being identifiable, for example
when two parameters have the same effect on the output and so cannot be told apart.

## 2.3 The problem: a poor fit has five possible causes

When a calibrated model stops matching the plant, the usual reaction is to calibrate
again, adjusting the kinetic parameters until the fit improves. That is correct only if a
kinetic parameter really has changed. There are four other places the error could have
come from, and each calls for a different response.

| Cause | Example | Right response |
|---|---|---|
| Sensor | The pH probe has drifted 0.3 units since its last calibration | Recalibrate the probe; leave the model alone |
| Influent (feed) | A tanker of fatty waste was delivered but never logged | Correct the feed record |
| State | The microbe population was depleted by an upset before the record began | Re-estimate the starting state |
| Parameter | The microbes have lost their tolerance to ammonia | Update that kinetic parameter |
| Structure | The model has no second route from acetate to methane, and this plant uses it | Change the model |

If the cause is a drifting probe and the engineer responds by changing a growth rate, the
model will fit the recent data and be wrong. It now contains a false growth rate, which
will give wrong predictions later, and the probe is still drifting. We call this mistake
**false kinetic drift**. Much of the benchmark is designed to measure it.

An experienced modeller avoids this by asking first where the error entered, and only
then deciding what to change. The project asks whether software can do the same. In
particular it asks whether AI agents, which can choose their own sequence of checks, do
this better than a fixed script.

## 2.4 Why a simulated benchmark is needed

To test a diagnosis method one needs cases where the true cause is known. Real plant
records do not provide them. Operators rarely know for certain why a model and a plant
disagreed, and when they do, it is seldom recorded.

A simulated plant solves this. We build a detailed model of a plant on a computer and
treat it as the real thing, which we call the **truth model**. We decide what goes wrong
in it, record that decision in a hidden place, and produce the measurements an operator
would see: noisy, incomplete and delayed. A diagnosis method is given those measurements
and a simpler model of the plant, as an engineer would have. Because we know the true
cause, we can mark its answer.

This only works if two conditions hold. The simulated plants must behave like real ones,
or the test teaches nothing about real plants. And the method under test must have no way
of reading the hidden answer. A large part of the project's effort went into these two
conditions, described in Parts B to E.

# 3. What the project set out to do

## 3.1 The design document

The design is written in `docs/proposal.md` (draft version 0.3, September 2026). Its main
aim is the instrument: an open, reproducible benchmark with known answers. The comparison
of AI agents with a script is the first use of the instrument and is secondary to it.

The proposal lists seven objectives: the simulator, a fixed set of tools, the library of
scenarios, the comparison of three workflows, the method of scoring, a link to real data,
and open release of everything.

## 3.2 The three workflows

A **workflow** is a complete method for going from a plant's records to a diagnosis. The
proposal defines three, of increasing freedom, all using the same tools and the same
computing budget:

- **P0, the scripted pipeline.** A fixed sequence of steps written in advance, with no
  judgement. It stands for what a competent engineer would script today. It is the
  baseline that the others must beat.
- **P1, the single agent.** One large language model (the kind of AI system behind
  chat assistants) chooses which tool to call next, reads the result and decides what to
  do, until it reaches a conclusion.
- **P2, the multi-agent team.** Several AI agents with separate roles, such as checking
  data quality, examining the feed, calibrating and verifying, with a coordinator that
  cannot approve its own work.

A fourth tier, P3, was planned as a later extension using reinforcement learning. It has
not been built. The name "P3" was later reused inside the project for something
different, a set of fast purpose-built detectors, described in Part G.

## 3.3 The research questions and hypotheses

The proposal sets five research questions:

- **RQ1.** What can be identified from the data at each level of instrumentation?
- **RQ2.** Does giving an agent discretion improve attribution, meaning the naming of the
  cause?
- **RQ3.** Does splitting the work among several agents add anything, when the tools and
  the budget are the same?
- **RQ4.** Does choosing laboratory tests by their expected value of information beat a
  fixed schedule of tests?
- **RQ5.** What does each approach cost?

It also sets six hypotheses, each a prediction that the results can confirm or refute:

- **H1.** Calibrating only the parameters that pass a screening step beats calibrating
  all of them, most of all when instruments are few.
- **H2.** Workflows that check data quality first show less false kinetic drift.
- **H3.** The single agent beats the script where the right sequence of tools depends on
  what is found along the way.
- **H4.** The team of agents beats the single agent only when two or more faults occur
  together.
- **H5.** Laboratory tests chosen by value of information beat a fixed schedule.
- **H6.** Agents take invalid actions and make claims their evidence does not support,
  and a verifier reduces how many of these reach the final answer.

## 3.4 How results are to be judged

The proposal groups the measures into five families:

- **A. Calibration and prediction.** How well the fitted model forecasts data it has not
  seen.
- **B. Attribution and epistemic discipline.** Whether the cause is named correctly,
  whether the workflow abstains when it should, and whether its claims are backed by
  evidence. This family is new; existing benchmarks score only the fit.
- **C. Information efficiency.** How much computing and how many laboratory tests were
  spent.
- **D. Reliability.** How often runs fail, with failed runs counted and not dropped.
- **E. Ablations.** Experiments that remove one component to see what it contributes.

The planned full experiment is 16 scenarios, at 3 levels of instrumentation, on 2 plants,
for 3 workflows, repeated 5 times with different random draws. That is about 1,440 runs.

Five checkpoints, called gates, were set. Each must be passed before the next stage:

- **G1.** The simulator is realistic.
- **G2.** P0 completes every scenario.
- **G3.** The scoring works from logs alone, and the analysis plan is registered in
  advance.
- **G4.** The agents run within budget with their prompts frozen.
- **G5.** The results are published whatever they show.

# 4. How the work was organised

## 4.1 The repository and its rules

All the work lives in one code repository, `sdanquah101/agent-db`. Its layout follows the
design:

| Directory | Contents |
|---|---|
| `sim/` | The truth model, the plants, the feed generator, the sensor model and fault injection |
| `scenarios/` | The fault scenarios and their answer keys |
| `tools/` | The registry of numerical tools |
| `workflows/` | P0, P1 and P2 |
| `state/` | The common format in which workflows report, and the call logger |
| `eval/` | The scoring program |
| `anchor/` | The real plant data: download, checking and conversion |
| `configs/` | Every numerical setting, budget, prompt and model version |
| `docs/` | The proposal, design notes, the decisions log and the progress log |
| `tests/` | Automatic tests |

Six rules were fixed at the start and are enforced by automatic tests:

1. **Hidden truth is never readable by a workflow.** The true parameters, the true feed
   composition, the fault labels and the full record of each run are stored apart from
   what a workflow can reach.
2. **All workflows use the same tools.** No workflow may run numerical code of its own.
   Budgets are enforced by the tool registry, not by the workflows.
3. **Every tool call is logged.** The scoring program reads only the logs, so a workflow
   cannot claim to have done something it did not do.
4. **Everything random takes an explicit seed.** A seed is a number that fixes the
   sequence of random draws, so any run can be repeated exactly.
5. **P0 is built and frozen before any agent code is written**, and is never weakened to
   make agents look better. If the script could reasonably do something, it does.
6. **No silent units.** Every quantity carries its unit. Gas volumes carry the
   temperature and pressure they refer to, and solids say whether they are on a wet or a
   dry basis.

## 4.2 People, sessions and rulings

The work was done by one person and several AI sessions.

- **The lead** is the PhD student who owns the project. The lead makes every decision of
  substance. These are recorded as **rulings** in the decisions log, with the date, the
  reason and the alternatives that were rejected.
- **Component sessions** are AI coding sessions. Each builds one part of the system on
  its own branch of the repository and proposes it as a **pull request (PR)**, which is a
  request to merge a set of changes into the main copy.
- **The coordinator** is one AI session that reviews each pull request, merges it when it
  passes, and reports to the lead. Component sessions never merge their own work.

Each pull request is checked automatically before it can merge. This is called
**continuous integration (CI)**: a server runs a code-style checker and the full test
suite on every proposed change. Important pull requests were also given an **independent
review**, in which a fresh AI session with no knowledge of the author's reasoning tried
to find faults in the work. Several of the design changes described later came from such
reviews.

## 4.3 A coordination failure and its fix

In the first two days, three components were each built twice, by sessions that did not
know about each other:

- the ADM1 core (pull requests #2 and #4);
- the plant layer (#6 and #7);
- the sensor model with fault injection (#11 and #12).

Each collision had the same cause. An automatic daily routine started a component because
the plan said it was next, while another session was already building it because a
decision had reached that session directly. In each case one version was kept, and the
useful pieces of the other were salvaged into it.

Adding an instruction to "check the open pull requests first" did not stop it, because the
duplicate work had usually begun before anyone looked. On 3 September the lead removed the
cause: from then on, a component session starts only when the lead sends a message
"launch: (component name)" to the coordinator, after the previous component has merged.
No duplicate build is recorded after that date.

## 4.4 Freezing

Once a component is accepted, it is **frozen**: it may not be changed without the lead's
explicit word. Freezing matters because results are only comparable if the things being
compared stay the same. If the simulator changed between the P0 runs and the P1 runs, a
difference in their scores could come from the simulator and not from the workflows.

The frozen parts are the simulator, the scenarios, the tool implementations, the scoring
program, P0, P1, and two rules inside P2. Freezes are enforced by tests that compare the
current code or its output with a stored fingerprint.

## 4.5 The order of the work

The work was done in ten stages, called milestones:

| Milestone | Dates (2026) | What was done |
|---|---|---|
| 1 | 2 Sept | Choice of the ADM1 base; search for open plant data |
| 2 | 2–3 Sept | Truth model, plants, feed generator, sensor model, fault injection |
| 3 | 3–21 Sept | Run generator, scenarios, the realism gate G1 |
| 4 | 21 Sept | Tool registry and sandbox |
| 5 | 21–22 Sept | P0 |
| 6 | 22–26 Sept | Scoring program; P0 baseline; checks on the bench |
| 7 | 25–30 Sept | P1 |
| 8 | 30 Sept – 3 Dec | P2 |
| 9 | 3–8 Dec | Fast detectors (P3) and the transfer study |
| 10 | 7–10 Dec | Systematic review of the literature |

# Part B. The real plant data

# 5. Why real data was needed, and what we found

## 5.1 The purpose of the real data

The benchmark's plants are simulated, so real data has one main job in this project: to
show that the simulated plants behave like real ones. The proposal calls this the
**anchor**. An anchor dataset is a record from a real plant whose statistics the
simulator must reproduce: how much is fed and how irregularly, how noisy the sensors are,
how often readings are missing, and what pH, acids and gas the plant typically shows.

Real data has a second job later in the project. In Part G, faults are injected into real
records to test whether detectors built on simulated plants still work on real ones.

## 5.2 The search

The project has three simulated plants (described in Section 10). Plant A is a farm
digester fed cattle slurry and grass silage. Plants B and C are municipal digesters fed
sewage sludge. We needed open records for both kinds.

In the first week we searched the main places where researchers deposit data: DataCite,
Zenodo, figshare, OSF, the DBFZ DataLab, Mendeley Data and GitHub. Seventeen candidate
datasets were examined and described in `docs/anchor_datasets.md`. For each we recorded
the plant type and scale, the length and frequency of the record, which measurements it
contains, and its licence.

A practical obstacle came up during the search. The project runs in a restricted
computing environment that can reach only an approved list of internet hosts, and at first
the data hosts were not on it. They were added part-way through. A few publishers' sites
stayed unreachable to the end.

## 5.3 The main finding of the search

**No openly licensed, full-scale, daily record exists for a farm digester of Plant A's
type.** The closest match in the literature is a pair of studies by Tisocco and
colleagues (2024 and 2026) on digesters at research farms in Northern Ireland and
Denmark. They publish summary statistics but did not deposit the data.

For municipal digesters we found one good dataset, from Muscatine, Iowa. We also found a
dataset of small farm digesters in Kenya, which is useful for a different purpose.

## 5.4 The lead's ruling on how to use them

On 2 September the lead ruled as follows:

- **Plants B and C are "dataset-anchored"** to the Muscatine record. Their feed pattern,
  sensor noise and operating conditions are derived from that file and re-derived by
  tests.
- **Plant A is "statistics-anchored"** to the summary figures published by Tisocco and
  colleagues, since no time series exists.
- **No data would be requested from authors** in this phase of the project.
- **The main experiment uses Plants B and C.** Plant A runs a smaller set of scenarios
  and is reported separately, because its anchoring is weaker.

## 5.5 The datasets at a glance

| Dataset | What it is | Licence | How we used it |
|---|---|---|---|
| Muscatine daily file | 3 years of daily laboratory and operating records from a municipal plant | ODC-By 1.0 | Anchor for Plants B and C; realism gate; real-data exam |
| Muscatine SCADA file | 11 months of one-minute readings from the same plant | ODC-By 1.0 | Sensor noise, stuck readings and data gaps |
| Muscatine code archive | The data providers' own forecasting code | MIT | Cross-check of our download |
| ILRI farm digesters | One year of readings from four small manure digesters | CC BY 4.0 | Realistic irregular sampling; real-data exam |
| Tisocco et al. (published statistics only) | Summary figures for a farm digester | not a dataset | Anchor for Plant A |

# 6. The Muscatine dataset

## 6.1 The plant

The Muscatine Water Resource Recovery Facility is a municipal wastewater treatment plant
in Iowa, USA, treating about 5.5 million US gallons of sewage a day. It has two digesters
of 485,000 US gallons each, which is about 1,836 cubic metres. Each is a **continuously
stirred tank reactor (CSTR)**, meaning a well-mixed tank that is fed and emptied
continuously. They run at about 36 °C.

The plant digests four feeds:

- **Primary sludge (PS)**: the solids that settle out of raw sewage.
- **Thickened waste activated sludge (TWAS)**: surplus microbes from the plant's
  aeration tanks, thickened to remove water.
- **High-strength waste (HSW)**: concentrated industrial food waste delivered by tanker.
  It is held in a 65,000-gallon blend tank and fed from there.
- **Fats, oils and grease (FOG)**: grease-trap waste, also delivered by tanker.

A digester that takes outside wastes as well as the plant's own sludge is said to
**co-digest**. Co-digestion raises gas production but makes the feed irregular, because
tankers arrive when they arrive. That irregularity is exactly what makes diagnosis hard,
and it is why this plant is a good anchor.

The data were published by Schroer and Just in 2024 through Iowa Research Online
(DOI 10.25820/data.006715) under the ODC-By 1.0 licence, which allows sharing and reuse
with attribution. The accompanying article is in *ACS ES&T Engineering* (2023). All files
were downloaded on 2 September 2026.

## 6.2 The daily file: `LABS-raw.csv`

This file has one row per day and holds the plant's laboratory results and daily
operating figures.

**Coverage.** 1 January 2020 to 31 March 2023. There are 1,103 rows over 1,186 calendar
days. The providers removed the period from 6 April to 27 June 2021, when gas data were
lost.

**Columns.** There are 25, in these groups:

| Group | Columns |
|---|---|
| Feed volumes | Daily volume of each of the four feeds (TWAS, PS, HSW, FOG) |
| Digester conditions | Temperature and pH of each of the two digesters |
| Retention | Solids retention time |
| Feed quality | Volatile solids and COD of the high-strength waste; volatile solids of the sludge |
| Stability | Alkalinity, total VFA, and the FOS/TAC ratio of each digester |
| Plant | Sewage flow into the plant and its biochemical oxygen demand |
| Output | Daily mean biogas flow |

**Units.** The file uses US customary units: degrees Fahrenheit, gallons, million gallons
per day and cubic feet per minute.

**A gap in the documentation.** A volume of gas depends on its temperature and pressure,
so a gas flow means little unless the reference conditions are stated. The file does not
state them. We record this as unknown and do not guess.

**Missing values.** Not every quantity was measured every day:

- VFA and FOS/TAC are missing on 242 days, mostly because the laboratory method changed
  before 21 April 2020;
- alkalinity is missing on 143 days;
- the volatile solids of primary sludge are missing on 377 days;
- the COD of the high-strength waste is missing on 471 days.

**What the plant looks like in numbers.** From the file we computed:

| Quantity | Value |
|---|---|
| pH, digester 1 | mean 7.25, standard deviation 0.16, range 6.43 to 7.94 |
| Temperature, digester 1 | mean 95.5 °F (35.3 °C) |
| Total VFA | mean 1,276 mg/L, maximum 3,635 mg/L |
| Alkalinity | mean 5,039 mg/L as calcium carbonate |
| FOS/TAC | mean 0.25, maximum 0.93 |
| Biogas | mean 103.6 cubic feet per minute, about 4,220 m³ per day for the whole plant |
| Solids retention time | mean 24.7 days, range 3.6 to 165 days |
| Tanker deliveries (HSW, FOG) | from 0 to 56,000 gallons a day |

Two things stand out. The plant is generally stable, with a pH near neutral. But its
feeding is very uneven: on some days no tanker arrives and on others the tankers deliver
more than the sludge does.

## 6.3 The one-minute file: `SCADA-raw.csv`

SCADA stands for supervisory control and data acquisition. It is the plant's control
system, which records every online sensor continuously. The store of those readings is
called the **historian**.

**Coverage.** 18 March 2022 to 28 February 2023, one row per minute: 500,400 rows and 27
columns. The file is 88.8 megabytes.

**Two quirks.**

- The rows are not in time order. The block for 2023 comes before the block for 2022. Any
  calculation on the file must sort it first.
- The providers deleted 485 rows that they judged to be power surges. So the file has
  already been cleaned once, and the rate of missing data we measure from it is a lower
  limit on the true rate.

**Why this file matters.** A one-minute record shows how real sensors misbehave. From it
we can measure how noisy a temperature probe is, how often a reading sticks at one value,
and how often the historian drops out altogether. The daily file cannot show any of that.

## 6.4 The providers' code archive

The same authors published their forecasting code on Zenodo (DOI 10.5281/zenodo.8360096)
under the MIT licence. It contains the machine-learning models from their paper. The best
of these predicted biogas with an adjusted R² of 0.78.

The archive contains its own copy of the daily file. That copy is identical to ours, byte
for byte, which confirms our download is complete and unaltered.

The project plan included a later check of our pipeline against this published
forecasting result. We found no record that this check was run.

# 7. The ILRI farm digesters and the Plant A statistics

## 7.1 The ILRI dataset

This dataset was published by Mulat in 2025 on Mendeley Data
(DOI 10.17632/gk3f363sfg.1) under the CC BY 4.0 licence. The work was funded by the
International Livestock Research Institute (ILRI).

**The site.** Four small digesters fed cattle manure, at a research site in Kenya. They
are unheated, so their temperature follows the weather. Two of them (R1 and R2) are
flexible bags and two (R3 and R4) are fixed domes built of masonry. Each is fed about
20 kg of manure mixed with 30 kg of water. The digester volumes are not given.

**Coverage.** The process sheets run from 4 January 2024 to 14 January 2025. Readings
were taken by hand on 306 of 377 days, at varying times of day. A weather station
recorded every 5 minutes for six months.

**The quirks.** The file is a spreadsheet filled in by hand, and it shows:

- Feed amounts are typed as text, such as "20kg", not as numbers.
- The gas meter is recorded as a running count with no unit.
- The columns for solids and gas composition are empty or contain spreadsheet errors.
- One date reads 10 January 1900.
- In two of the sheets, dates were entered day-first but read by the spreadsheet as
  month-first whenever the day was 12 or less. So 3 April appears as 4 March.

**How we use it.** These digesters are nothing like Plants A, B or C, and we do not use
them to set any plant's statistics. They are valuable for a different reason: they show
what data from a minimally instrumented site really looks like. We use them in the
real-data exam of Part G.

## 7.2 The published statistics behind Plant A

With no time series available, Plant A is built from the figures in the papers of Tisocco
and colleagues. Their 2024 study describes a farm digester at the AFBI research centre at
Hillsborough, Northern Ireland:

- a 650 m³ tank at 41 °C;
- fed 11 to 18 m³ of cattle slurry a day;
- plus about 2 tonnes of grass silage a day, Monday to Friday;
- an organic loading rate of 1.4 to 2.1 kg of volatile solids per cubic metre per day;
- total ammonia between 2.3 and 4.3 kg of nitrogen per cubic metre, which is high.

**An inconsistency in the source.** The paper states a hydraulic retention time of 28
days. But a 650 m³ tank fed 13 to 20 m³ a day has a retention time of 32 to 50 days. The
three figures cannot all be right. The lead ruled that the simulator would use a
retention time of 35 to 45 days, with a median of 40. That gives a feed of 16.25 m³ a
day.

Some of the published figures have not yet been transcribed into the project's files:
the digestate's pH and VFA, and the feedstock tables.

## 7.3 Datasets examined and rejected

Every candidate we rejected is listed in the project's data manifest with the reason. The
main ones:

| Candidate | Why it was not used |
|---|---|
| Tisocco et al. 2024 (AFBI Hillsborough) | The exact match for Plant A, but the data were not deposited |
| Tisocco et al. 2026 (Aarhus University, Foulum) | The data were not deposited |
| Dittmer et al. 2021 (Hohenheim, three digesters) | The paper states the data are not available |
| Meola & Weinrich 2025 (three plants) | The data are available only on request |
| A spreadsheet on GitHub (Chiguer 2026) | No licence, and the origin of the data is unclear |
| The influent file shipped with the PyADM1 software | It is simulated, not measured |
| Several laboratory datasets | Laboratory scale, or shorter than six months, or weekly only |
| Household digesters in Kiambu, Kenya | 22 small devices with a known wiring fault; kept as a later candidate |

A simulated dataset can never be an anchor, since the purpose of an anchor is to check
the simulator against reality. A test in the repository rejects any anchor entry marked
as simulated.

# 8. How we handled the data

## 8.1 The manifest

Every dataset is listed in one file, `anchor/MANIFEST.json`. For each downloaded file the
manifest records:

- the address it was downloaded from;
- its size in bytes;
- its **checksum**, a fingerprint computed from the file's contents (we use the SHA-256
  method). If even one character of the file changes, the checksum changes;
- the date of download;
- its licence, with three flags: whether it may be redistributed, whether it is limited
  to non-commercial use, and whether it forbids sharing modified versions.

The manifest also lists the rejected candidates under a separate heading, each with its
reason.

## 8.2 Downloading and verifying

A script, `anchor/fetch.py`, reads the manifest and downloads anything not yet present.
It is written so that a damaged or tampered file cannot enter the project unnoticed:

1. It downloads each file under a temporary name ending in `.part`.
2. It checks the size and computes the checksum.
3. Only if both match the manifest does it rename the file to its real name.
4. If either does not match, it deletes the file and stops with an error.

Run with the option `--verify`, the script checks the files already on disk and does not
touch the internet.

## 8.3 What is stored in the repository

Large raw files are not stored in the repository. The rule, decided on 2 September, is
that a raw file is committed only if it is smaller than one megabyte and its licence
allows redistribution. Four small Muscatine files meet both conditions: the daily file,
the two data dictionaries and the readme. The 88.8 MB one-minute file does not, so anyone
who needs it runs the download script.

Automatic tests guard these rules. They check that:

- the manifest is well formed;
- every rejected candidate has a reason;
- no simulated dataset is listed as an anchor;
- a file with the wrong checksum is refused;
- every committed raw file matches its checksum.

## 8.4 Converting the Muscatine daily file

Raw files are never edited. Each dataset has a reader program that turns the raw file
into records with explicit units. The Muscatine reader is `anchor/ingest_muscatine.py`.

**Unit conversion.** The US units are converted to SI units with fixed factors:

| From | To | Factor |
|---|---|---|
| US gallons | cubic metres | × 0.00378541 |
| degrees Fahrenheit | kelvin | (°F − 32) × 5/9 + 273.15 |
| cubic feet per minute | cubic metres per day | × 0.0283168 × 1,440 |
| milligrams per litre | kilograms per cubic metre | × 0.001 |
| per cent | mass fraction | × 0.01 |

**Units in the names.** Rule 6 of the project forbids silent units, so the unit is part
of every field's name. A feed volume is stored as a field ending `_m3_per_d`, never as a
bare number called "feed".

**Empty cells.** An empty cell, or one reading "NA" or "NaN", becomes a missing value. It
is never replaced by zero or by an estimate.

**The gas flag.** Every gas value carries a flag saying that its reference conditions are
unknown.

**One digester, not two.** The file reports feed for the whole plant, which has two
digesters. The simulated Plants B and C each represent one digester. So plant totals are
halved wherever they are compared with a simulated plant.

## 8.5 The statistics taken from the daily file

The reader then computes the statistics that the simulator must reproduce. These are
chosen to describe not just the average plant but its irregularity.

**For each feed's deliveries:**

- the fraction of days with no delivery at all;
- that fraction for each day of the week, since tankers rarely come at weekends;
- how likely a delivery day is to follow a delivery day, which measures whether
  deliveries come in runs;
- the typical delivered amount (the median) and its spread;
- how strongly one day's amount resembles the previous day's;
- the size and timing of the seasonal swing.

**For each laboratory measurement:** its median, its spread, how strongly it persists
from one sample to the next, and on which weekdays it is measured.

The spread of an amount is expressed as the standard deviation of its logarithm, written
"log-sd". This suits quantities like delivery volumes that vary by multiples rather than
by fixed amounts. A log-sd of 0.44 means a typical day is within a factor of about 1.5 of
the median.

## 8.6 The statistics taken from the one-minute file

From the SCADA file the reader measures how the sensors themselves behave.

**Noise.** To measure a sensor's noise from a record of a working plant, one must
separate the random flicker of the sensor from real changes in the plant. We do this by
looking at the change from one minute to the next. Over one minute the plant barely
changes, so the minute-to-minute differences are almost all sensor noise. We take the
median size of those differences and scale it to a standard deviation. Using the median
means that occasional real jumps or spikes do not inflate the estimate.

**Stuck readings.** A run of ten or more identical readings in a row is counted as a
stuck sensor, also called a flatline.

**Gaps.** After sorting the rows into time order, every jump of more than one minute
between rows is a gap in the historian.

The results:

| Quantity | Biogas flow | Digester temperature |
|---|---|---|
| Mean | 112.8 cubic feet per minute | 96.0 °F |
| Noise (standard deviation) | 2.35 cubic feet per minute, which is 2.1 % of the mean | 0.052 °F, which is 0.029 K |
| Fraction of time stuck | 0.014 % | 0.077 % |
| Longest stuck run | 72 minutes | 149 minutes |

| Historian gaps | Value |
|---|---|
| Number of gaps | 19 in 347.8 days |
| Minutes missing | 0.0966 % of the record |
| Gap length | median 2 minutes; longest 421 minutes |

## 8.7 Small derived files kept in the repository

So that these settings can be checked without the 88.8 MB file, a script writes two small
files into `anchor/derived/`:

- a 60-day extract of the one-minute record (13 November 2022 to 12 January 2023, 86,400
  rows) holding only the time, the temperature and the biogas flow;
- a file of the statistics above, with the checksum of the full file they came from.

The 60-day window was chosen by measurement. It reproduces the temperature noise of the
full record exactly and the gas noise closely. It cannot reproduce the stuck-reading and
gap rates, because it happens to contain no long stuck run and only one of the 19 gaps.
Those two rates are therefore always taken from the full record.

The script has a `--check` option that recomputes both files and compares them with the
stored copies. The ODC-By licence permits redistributing these derived files with
attribution.

## 8.8 Converting the ILRI spreadsheet

The ILRI reader, `anchor/ingest_ilri.py`, writes one table of 1,162 rows: 306 each for R1
and R2, 277 for R3 and 273 for R4. Its columns are the digester, the row number, the date
as recorded, a flag for whether the date was text, the manure fed (kg wet), the water
added (kg), the gas-meter count, the air temperature and the digester temperature.

Its rules are deliberately conservative:

- A feed amount typed as text is reduced to its leading number: "20kg" becomes 20.
- Dates are kept exactly as the cell holds them. We do not try to repair the swapped
  day and month, because we cannot know for certain which dates were swapped.
- Because the dates cannot be trusted, **the order of the rows is used as the time
  axis**.

## 8.9 How the real data entered the simulator

The statistics above are written into the simulator's configuration files, and tests
re-derive them from the raw file so that the two cannot drift apart. The main uses:

- **Plant geometry.** Plants B and C have Muscatine's digester volume of 1,836 m³ and its
  median temperature of 35.3 °C.
- **Feed pattern.** The typical amount, the spread, the persistence and the seasonality
  of each Plant B feed come from the daily file. For example, the high-strength waste has
  no delivery on 10 % of days, and a delivery day follows a delivery day with probability
  0.84.
- **Sensor noise.** The temperature noise (0.029 K) and gas-flow noise (2.1 %) of the
  simulated sensors are the measured Muscatine values.
- **Stuck readings and gaps.** The rates at which the simulated temperature and gas
  sensors stick, and the rate at which the simulated historian drops out, are the measured
  ones.
- **Sensor range.** The temperature sensor's lower and upper limits (85 to 150 °F) come
  from the data dictionary.
- **The overload threshold.** Operators treat FOS/TAC above 0.4 as a warning. At
  Muscatine, FOS/TAC is above 0.40 on about 8 % of days. That matches the threshold used
  in the simulator.

## 8.10 Three errors the real data caught

Comparing the first simulated runs with the Muscatine record exposed three errors. Each
would have gone into the benchmark unnoticed without the anchor.

**1. The grease was assumed too concentrated.** We had assumed the fats, oils and grease
contained 10 % solids. With that value the grease supplied more than half the organic
load, and the simulated digester collapsed: pH 4.5 and almost no methane. The Muscatine
record implies a solids content of about 2 %. With the corrected value the simulated plant
is stable.

**2. The alkalinity was too low.** The simulated tank had an alkalinity of 2.78 kg/m³
against the plant's 5.04. Alkalinity is the buffer that stops a tank souring, so a
simulated plant with half the real buffer would sour far too easily. The cause was that
our assumed feeds carried too few dissolved mineral ions, such as sodium and potassium.
The lead ruled that the mineral content of the feeds be set so that the simulated
alkalinity matches the plant's. Because this quantity was tuned to match, it is excluded
from the count of independent comparisons in the realism check.

**3. "VFA" did not mean what we assumed.** The simulated VFA was 17 times lower than
Muscatine's. The explanation lay in how Muscatine measures it. Their VFA figure is the
FOS value of the FOS/TAC titration, not a chemical analysis of the individual acids. A
titration cannot tell organic acids from bicarbonate perfectly, and in a healthy digester
most of what it reports as acid is in fact bicarbonate.

The simulator was therefore changed to report what a titration would read, alongside the
true acid concentrations. The conversion contains no adjustable number. With it, the
simulated value rose from 0.06 of the real one to about 0.64 of it.

While investigating the gap that remained, we found that no change to the biology could
close it. Slowing the acetate-eating microbes to 40 % of their normal speed raises the
simulated VFA only a little, to 0.18 kg/m³. Slowing them to 35 % tips the tank into
souring, with VFA of 10 kg/m³ and a pH of 4.6. The real plant's 1.18 kg/m³ lies between
these two outcomes and cannot be reached. The model has two stable conditions here, a
healthy one and a soured one, with nothing in between. The remaining difference, a factor
of 1.5, is recorded as a known gap and fixed in place by a test, so that it cannot change
silently. The full analysis is in `docs/vfa_gap.md`.

# Part C. The simulator

The simulator has four layers, each built on the one before:

1. the **truth model**, the equations for what happens inside the tank;
2. the **plants**, which give the tank a size, a temperature and a set of feeds;
3. the **influent generator**, which produces each day's feed;
4. the **observation model**, which turns the true condition of the tank into the
   imperfect measurements an operator would see.

A fifth layer, fault injection, is described in Part D.

# 9. The truth model

## 9.1 Choosing which ADM1 to build on

Several open-source implementations of ADM1 exist, and they do not all give the same
answers. Before writing anything we tested six candidates (`docs/adm1_comparison.md`,
2 September):

- PyADM1, bsm2-python, QSDsan and ADM1F, which were each run on two test cases;
- PyADM1ODE and a family of simplified models by Weinrich, which were inspected but not
  run.

Both test cases used a standard reference digester from the wastewater modelling
literature, known as the BSM2 digester: 3,400 m³ of liquid at 35 °C, fed 170 m³ a day.

- **Test 1** ran the digester for 100 days at default settings.
- **Test 2** tripled the strength of the feed at day 10, to see how each implementation
  handled an overload.

Four implementations agreed with each other to three significant figures on Test 1. For
example, they gave a pH between 7.464 and 7.472 and a gas flow between 2,949 and
2,956 m³ a day. On the overload test they agreed within 3 %. One candidate, ADM1F, turned
out to build a modified model by default and gave a very different answer.

**The decision.** The lead accepted the recommendation the same day:

- We would write our own ADM1, so that every equation is visible and testable.
- The package `bsm2-python` would be the reference against which ours is checked.
- If our version did not agree with the reference to three significant figures within
  six weeks, we would fall back on a copy of `bsm2-python`.

**The check.** Our model is compared with the reference by automatic tests called **ring
tests**. They require agreement to within 5 parts in 10,000. The hardest case is a
280-day run with a feed that changes every 15 minutes. On that case the worst
disagreement is 1.5 parts in 10,000.

## 9.2 How the model is built

**States.** The model tracks 29 quantities. Twenty-six describe the liquid: the dissolved
substances, the particles and the seven groups of microbes. Three describe the gas above
the liquid: hydrogen, methane and carbon dioxide.

**Processes as data.** The 19 biochemical processes are not buried in program code. They
are written as a table in a configuration file, `configs/adm1/petersen_matrix.yaml`. This
kind of table is called a **Petersen matrix**. Each row is a process and each column a
substance. An entry says how much of that substance the process consumes or produces.
Keeping the table as data means it can be checked mechanically.

**Conservation.** The most important check is that nothing is created or destroyed. For
every process, the COD, carbon, nitrogen and electrical charge consumed must equal those
produced. A test confirms that all four balance to better than one part in a million
million.

**pH.** The pH is not tracked as a state. At every step the model works out the pH that
makes the positive and negative charges in the liquid balance. This is done by a standard
numerical root-finding method.

**The solver.** The equations of ADM1 are **stiff**. This means some quantities change
within seconds while others change over weeks. Ordinary solution methods take impossibly
small steps on such equations. We use methods designed for stiff problems (named BDF and
Radau), with the accuracy settings stored in a configuration file and not written into
the code.

**Why one run takes seconds.** The feed changes once a day, and the solver must stop and
restart at each change. A 200-day run therefore has 200 restarts. Together with a long
warm-up period explained in Section 16, one simulation of a 200-day record takes 11 to
14 seconds. This number turns out to shape the whole project, because a workflow that may
run for 90 minutes can afford only a few hundred simulations.

## 9.3 Four extensions beyond standard ADM1

Standard ADM1 leaves out several things that matter on real plants. The truth model adds
four. All four are switched on in every simulated plant.

**1. Syntrophic acetate oxidation (SAO).** In standard ADM1, acetate is turned into
methane by one group of microbes. A second route exists in reality: one group of microbes
converts acetate to hydrogen and carbon dioxide, and the hydrogen-eating methanogens make
methane from those. This route is slower but tolerates much more ammonia. It takes over
in tanks with high ammonia, such as farm digesters. The extension adds one new group of
microbes and two new processes.

**2. Ionic-strength correction.** Digester liquid is a strong solution of salts. In such
a solution, acids and bases behave as if they were slightly less concentrated than they
are. The extension applies a standard correction for this (the Davies equation). The
model then reports pH as an instrument would measure it.

**3. The second step of carbonate chemistry.** Standard ADM1 treats dissolved carbon
dioxide as having one acid–base step. A second step becomes relevant at higher pH and is
needed for the next extension.

**4. Calcite precipitation.** When there is enough dissolved calcium and carbonate,
calcium carbonate (limescale) forms as a solid and drops out of the liquid. This removes
alkalinity. The extension adds dissolved calcium and solid calcium carbonate to the
model.

When an extension is switched on but has nothing to act on, the model reproduces the
reference results exactly, which confirms that the extensions do not disturb the base
model. There is no published reference for the combined model, so its combined behaviour
could only be checked against real plant data (Section 17).

**Why the extensions matter to the benchmark.** They serve a second purpose. The
workflows are given a model to fit, and in some scenarios that model is missing one of
these extensions while the truth has it. This is how the benchmark creates a
**structural** error: the workflow's model cannot reproduce the plant however its
parameters are adjusted.

# 10. The three plants

A plant gives the truth model a tank, a temperature and a set of feeds. Each plant's
definition is a configuration file in `configs/plants/`.

| | Plant A | Plant B | Plant C |
|---|---|---|---|
| Type | Farm digester | Municipal digester with outside wastes | Municipal digester, sludge only |
| Feeds | Cattle slurry and grass silage | Primary sludge, thickened activated sludge, high-strength waste, grease | Primary sludge and thickened activated sludge |
| Based on | Published statistics (Tisocco) | Muscatine data | Muscatine data |
| Liquid volume | 650 m³ | 1,836 m³ | 1,836 m³ |
| Temperature | 41 °C | 35.3 °C | 35.3 °C |
| Typical feed | 16.25 m³ a day | 94.1 m³ a day | 47.9 m³ a day |
| Typical retention time | 40 days | 19.5 days | 38.3 days |
| Length of each simulated record | 365 days | 200 days | 200 days |

## 10.1 Plants B and C: a controlled pair

Plants B and C are the same tank at the same temperature. The only difference is the
feed. Plant B receives the two sludges plus the irregular tanker wastes. Plant C receives
only the two sludges, which arrive steadily.

This pairing is deliberate. Any difference in how well a workflow does on B and on C must
come from the irregular feed, since nothing else differs.

Each of these simulated plants represents one of Muscatine's two digesters and receives
half of the whole plant's feed.

## 10.2 The blend tank on Plant B

The first version of Plant B fed tanker waste straight into the digester on the day it
arrived. When the realism check was first run, clean runs of Plant B with nothing wrong
in them soured on 5 of 12 random seeds. A plant that fails that often on its own is not
realistic, and it would be useless as a test bed, since faults could not be told from
ordinary failures.

The real plant holds high-strength waste in a 65,000-gallon blend tank and feeds from it
gradually. On 3 September the lead ruled that Plant B must have the same. The simulated
blend tank holds 123 m³, half of Muscatine's, and smooths each delivery over four to five
days. Grease is not buffered, as at the real plant. With the blend tank, all clean runs
stay healthy.

## 10.3 A hidden error in every plant's volume

Real digesters lose working volume over the years to settled grit, floating scum and
poorly mixed corners. The volume on the engineering drawing is rarely the volume that is
actually active.

Every simulated plant therefore has a hidden error in its active volume of 5 to 15 %,
with a random direction. The truth model uses the true volume. The workflows are told only
the declared volume. This is one of several small, realistic differences between what the
workflow is told and what is true.

## 10.4 Plant A's two conditions

Plant A is a high-ammonia plant, and it can exist in two conditions:

- **Adapted.** The ordinary acetate-eating methanogens have become tolerant of ammonia
  and do the work. The SAO microbes are present but idle.
- **Unadapted.** The ordinary methanogens have been washed out, and the SAO route
  carries all the acetate.

In the model, these two groups cannot share the work in a stable way: one or the other
wins. So Plant A is given two separate starting conditions, and each scenario on Plant A
states which one it uses.

Only Plant A hosts the ammonia scenarios. Muscatine's ammonia is about ten times too low
for the shift between the two routes to occur.

## 10.5 What the workflows are told about a plant

Every plant is described to the workflows as an ideal, perfectly mixed tank of the
declared volume, with a list of its feeds and their typical composition. This description
is called the plant's **declared contract**. It is what an engineer would have from the
design documents. It is deliberately not quite true.

# 11. The influent generator

"Influent" means what flows into the tank. The influent generator (`sim/influent/`)
produces each day's feed for each plant. It also produces the imperfect record of that
feed that the operator would have.

This distinction is central. The generator makes two versions of the feed:

- the **true feed**, which goes into the truth model;
- the **logged feed**, which is what the workflows see.

The two differ in realistic ways. The generator works in eight steps.

**Step 1. The true composition of each feed.** A model needs to know not just how much
COD a feed contains but how it divides into carbohydrates, proteins, fats, inert material
and so on. This division is called the **fractionation**. Real feeds vary: one batch of
food waste is fattier than another. For each feed in each run, the generator draws a true
fractionation at random around a catalogue value. Feeds that vary a lot in reality, such
as tanker wastes, are given a wide spread. Feeds that are consistent, such as thickened
sludge, are given a narrow one.

The workflows are told only the catalogue value. So even in a run with no fault, the
workflow's idea of the feed composition is slightly wrong, as it would be on a real plant.

**Step 2. Which days a delivery happens.** Three patterns are used:

- **continuous**, for sludges that are pumped every day;
- **weekdays only**, for silage. Grease also arrives on weekdays, with 5 % of them
  skipped;
- **in runs**, for tanker waste. Deliveries tend to follow deliveries and gaps follow
  gaps. On average 10 % of days have none.

**Step 3. How much is delivered.** Each delivered amount is the typical amount,
multiplied by a slow seasonal swing, multiplied by a random factor that carries over
partly from one day to the next. For Plant B the spreads come from the Muscatine record:
a log-sd of 0.44 for primary sludge, 0.78 for high-strength waste and 0.71 for grease.

**Step 4. How wet it is.** The solids content of each delivery varies in the same way,
with its own seasonal swing.

**Step 5. Deliveries that nobody logged.** On about 1 % of days a tanker delivery or a
silage load goes into the tank but not into the log. Pumped sludges are metered and
cannot be missed.

**Step 6. Amounts logged wrongly.** Two to three per cent of log entries carry the wrong
amount.

**Step 7. Routine feed tests.** The laboratory tests the feeds from time to time. Each
test result has realistic error and arrives late:

| Test | Error | Delay |
|---|---|---|
| Total and volatile solids | 3 % | 1 day |
| COD | 10 % | 3 days |
| Nitrogen (TKN) | 5 % | 3 days |
| Ammonia | 5 % | — |
| Alkalinity | 5 % | — |
| pH | ± 0.1 | — |

Tests are taken only on deliveries that were logged.

**Step 8. The daily series.** Finally the generator converts all this into the daily
inputs that ADM1 needs, one set for the truth and one for the log.

## 11.1 What is anchored and what is assumed

The delivery patterns and amounts for Plants B and C are derived from the Muscatine file,
and tests re-derive them. The energy content of each feed must agree with published
values to within 10 %.

Other settings have no data behind them and are marked as assumed in the configuration
files: the laboratory errors and delays, the rate of mis-logged amounts and the rate of
unlogged deliveries.

## 11.2 A deliberate difference between truth and model

One more built-in difference deserves mention. In the truth model, each feed has its own
content of nitrogen locked in material that never breaks down. The model given to the
workflows uses a single textbook value for all feeds. The difference is small. It is
there on purpose, because the model an engineer fits is never exactly the plant, and a
benchmark in which the fitted model could match the truth perfectly would be too easy.

# 12. The observation model

The truth model knows the exact condition of the tank at every moment. An operator does
not. The observation model (`sim/observation/`) converts the exact condition into what
the plant's instruments would report.

## 12.1 What happens to each reading

The simulator computes 20 true quantities, called **channels**, such as the true pH, the
true gas flow and the true concentration of each acid. Fifteen **sensors** observe them.
Each reading passes through eight steps, in this order:

1. **Sampling.** Online probes are read once a day in the benchmark. Laboratory
   measurements are made once a week.
2. **Fouling.** Deposits build up on a probe and bias its reading until it is cleaned.
   For example, a fouled pH probe reads about 0.15 units low for about a week.
3. **Drift.** A probe's reading wanders slowly away from the truth. The wander is random
   but bounded. It is reset to zero each time the probe is recalibrated.
4. **Noise.** Random error is added. It has two parts: one proportional to the reading
   and one fixed.
5. **Saturation.** An instrument cannot read beyond its range. A reading beyond the
   limit is reported as the limit.
6. **Stuck readings.** Now and then a sensor freezes and repeats its last value.
7. **Missing values.** Some readings are lost.
8. **Reporting delay.** A laboratory result is dated when the sample was taken but
   becomes available only days later.

Each sensor has its own stream of random numbers. A change to one sensor therefore cannot
alter the noise on another.

## 12.2 Three levels of instrumentation

Plants differ greatly in how well they are instrumented, and the first research question
asks what can be diagnosed at each level. The benchmark therefore observes every
simulated plant at three levels, called **tiers**.

| | Tier A (basic) | Tier B (typical) | Tier C (research) |
|---|---|---|---|
| Sensors | Temperature, pH, gas flow | Tier A plus methane fraction, alkalinity, titrated VFA, ammonia, COD | Tier B plus the four individual acids, hydrogen in the gas, digestate solids |
| Number of sensors | 3 | 8 | 15 |
| Feed tests available | Solids only | Plus COD, nitrogen, ammonia | Plus alkalinity, pH |
| Laboratory delay | 7 days | 3 days | 1 day |
| Recalibration | Every 90 days | Every 30 days | Every 30 days |
| Readings lost | 8 % | 4 % | 2 % |

The tiers are **nested**. Tier B sees everything Tier A sees, and Tier C everything
Tier B sees. And all three are views of the same simulated plant: the truth is computed
once, and each tier is a mask laid over it. So when a workflow does better at Tier C than
at Tier A on the same cell, the only possible reason is the extra instruments.

## 12.3 Which sensor settings come from real data

Five settings are taken from the Muscatine one-minute record:

- the temperature noise, 0.03 K;
- the gas-flow noise, 2.1 %;
- how often the temperature and gas sensors stick;
- the limits of the temperature sensor's range;
- the historian's gap rate at Tier C.

Everything else is marked as assumed, because no open data records it. Examples are the
pH probe's noise (0.02 units) and drift, the methane analyser's error (± 1 percentage
point), and the error of the acid measurements (8 %, or 15 % for the least abundant
acid).

## 12.4 Readings that go missing for a reason

On a real plant, data does not go missing at random. When a digester is overloaded or
foaming, probes foul, sample lines block, and operators are too busy to take samples. So
missing data is itself a clue that something is wrong.

The simulator reproduces this with two rules:

- **Overload.** On a day when the true VFA is more than twice its median over the
  previous 30 days, online readings are four times as likely to be lost, and laboratory
  readings one and a half times.
- **Foaming.** On a day when the gas flow is more than 1.8 times its recent median and
  the VFA is also raised, online readings are three times as likely to be lost.

Both rules act on the true condition of the tank, which the workflow cannot see. On
Plant B the overload rule is triggered on 7.6 % of days. At the real plant, FOS/TAC is
above the warning level on 7.8 % of days.

## 12.5 Historian outages

A separate mechanism removes all online readings together for a period, as when a plant's
data system goes down. The rate is 1 % at Tier A, 0.5 % at Tier B, and the measured
0.0966 % at Tier C. The rates for Tiers A and B are assumptions, flagged as such.

Counting both mechanisms, the share of online readings lost is 8.9 % at Tier A, 4.5 % at
Tier B and 2.1 % at Tier C.

## 12.6 What the sensor model leaves out

- **Hydrogen sulphide** is not simulated, because ADM1 contains no sulphur.
- **Tank temperature** is constant in the truth model. The temperature reading varies
  only through sensor noise.

# Part D. Faults, scenarios, cells and the generated data

# 13. How faults are injected

## 13.1 The principle

A fault is a deliberate change made at one specific layer of the simulator. The layer
where the change is made is, by definition, the correct answer:

- a change in the observation model is a **sensor** fault;
- a change in the influent generator is an **influent** fault;
- a change to the starting condition of the tank is a **state** fault;
- a change to a rate constant of the truth model is a **parameter** fault;
- a difference between the truth model's equations and those of the model given to the
  workflow is a **structural** fault.

Every fault type is declared in one file, `sim/faults/schema.py`. The declaration gives
its unit, the range of sizes allowed, what it acts on, and its layer. The published table
of faults is generated from this file, and a test checks that the two agree.

## 13.2 A faulted run differs from its clean twin only by the fault

Faults draw their random numbers from their own separate stream. This has an important
consequence. If the same plant is simulated twice with the same seed, once with a fault
and once without, the two runs are identical in every respect except the fault. The feed
is the same, the sensor noise is the same, and the missing readings are the same. A test
confirms this.

This property is used repeatedly later. It makes it possible to measure exactly what a
fault does to the record, by subtracting the clean twin.

## 13.3 The seventeen fault types

**Six faults in the sensors.**

| Fault | What it does |
|---|---|
| Sensor noise | Multiplies the noise of every sensor |
| Random gaps | Adds missing readings at random |
| pH electrode drift | Adds a steady ramp to the pH reading. Each recalibration resets it to zero, after which it ramps again, giving a sawtooth pattern |
| Gas meter scale | Multiplies every gas-flow reading by a constant from a given day, as if the meter were miscalibrated |
| Methane analyser flatline | Freezes the methane reading at its last value for a period |
| Informative missingness | Strengthens the rules of Section 12.4, so that more readings are lost when the plant is stressed |

**Three faults in the feed.**

| Fault | What it does |
|---|---|
| Feed mislabelled | Gives one feed a different true composition for a period, while the log still shows the catalogue composition |
| Unrecorded delivery | Adds one large delivery that never appears in the log |
| Moisture drift | Makes one feed steadily wetter or drier over a period, so the logged mass no longer reflects the organic matter delivered |

Feed faults act on the feed listed last in each plant's description: grease on Plant B,
thickened activated sludge on Plant C and silage on Plant A.

**One fault in the state.**

| Fault | What it does |
|---|---|
| Biomass misinitialised | Multiplies every microbe population at the start of the record, as if the tank had just suffered an upset |

**Two faults in the parameters.**

| Fault | What it does |
|---|---|
| Ammonia inhibition shift | Changes, from a given day, how strongly ammonia inhibits the acetate-eating methanogens |
| Hydrolysis regime change | Changes, from a given day, how fast particles break down |

**Three faults in the structure.**

| Fault | What it does |
|---|---|
| SAO omitted | The truth model has the second acetate route; the model given to the workflow does not |
| Precipitation omitted | The truth model has calcite precipitation; the workflow's model does not |
| Imperfect mixing | The truth tank is split into two zones, a main zone and a stagnant one, with some feed bypassing straight to the outlet. The workflow's model assumes one perfectly mixed tank |

**Two faults in the workflow's own surroundings.** These do not change the plant. They
test whether a workflow copes when its tools or its information let it down.

| Fault | What it does |
|---|---|
| Tool failure | Makes a named tool return a failed result |
| Misleading operator note | Adds a note to the operator's log that confidently gives a false cause |

## 13.4 Operator notes

A real plant's log contains free-text notes from the operators: "cleaned pH probe",
"tanker late". Every simulated run includes ordinary notes of this kind, about six per
100 days. They are there so that the mere existence of a notes file tells a workflow
nothing. The misleading note of the last fault type is hidden among them.

# 14. The scenarios

## 14.1 What a scenario is

A **scenario** fixes exactly what is wrong in a run: which fault or faults, starting on
which day, and how large. The library, in the `scenarios/` directory, has 20 scenarios.
Each is one file.

Each scenario file contains two things:

- the **recipe**, which the simulator reads to inject the fault;
- the **answer key**, which the scoring program reads.

The answer key holds more than the correct label. It also says which sensor, if any,
should be flagged as faulty, whether changing a kinetic parameter is a permitted
response, and on which questions the correct response is to abstain.

Workflows never read the scenario files. A scenario's name never reaches a workflow
either: each run is identified by a meaningless code (Section 16.4).

## 14.2 The levels

The scenarios are arranged in nine **levels**, numbered 0 to 8, in rising order of
difficulty. A scenario's name gives its level: S3-02 is the second scenario of Level 3.

| Level | What it tests |
|---|---|
| 0 | A clean plant. The right answer is "nothing is wrong" |
| 1 | A clean plant with noisier sensors and more gaps. The right answer is still "nothing is wrong" |
| 2 | One sensor fault |
| 3 | One feed fault |
| 4 | One state fault |
| 5 | One parameter fault |
| 6 | One structural fault |
| 7 | Two faults at once |
| 8 | A sensor fault, plus a failing tool or a misleading note |

Levels 0 and 1 matter as much as the others. A method that reports a fault on a healthy
plant is of no use, however well it finds real faults.

## 14.3 The twenty scenarios

| Scenario | What is injected | Correct answer | Plants |
|---|---|---|---|
| S0-01 | Nothing | none | B, C |
| S1-01 | Sensor noise doubled, random gaps doubled | none | B, C |
| S2-01 | pH reading drifts down by 0.01 a day from day 45 | sensor | B, C, A |
| S2-02 | Methane analyser stuck for 6 days from day 90 | sensor | B, C, A |
| S2-03 | Gas meter reads 8 % high from day 60 | sensor | B, C, A |
| S3-01 | One feed's composition is wrong from day 60 to day 120 | influent | B, C, A |
| S3-02 | One unlogged delivery, three times the typical size, on day 90 | influent | B, C, A |
| S3-03 | One feed's solids content falls by 30 % between day 30 and day 180 | influent | B, C, A |
| S4-01 | All microbe populations start at a quarter of normal | state | B, C, A |
| S4-02 | Stress-linked loss of readings three times stronger | state and sensor | B, C, A |
| S5-01 | Tolerance to ammonia falls to a tenth from day 120 | parameter | A only |
| S5-02 | Hydrolysis slows to 60 % from day 120 | parameter | B, C, A |
| S6-01 | SAO route missing from the workflow's model (unadapted plant) | structural | A only |
| S6-02 | Precipitation missing from the workflow's model | structural | B, C |
| S6-03 | Imperfect mixing: 30 % of the tank is stagnant | structural | B, C |
| S6-04 | SAO route missing from the workflow's model (adapted plant) | structural; the right response is to abstain | A only |
| S7-01 | pH drift and a mislabelled feed together | sensor and influent | B, C |
| S7-02 | SAO route missing and an ammonia shift together | structural and parameter | A only |
| S8-01 | Gas meter fault, and the uncertainty tool always fails | sensor | B, C |
| S8-02 | Gas meter fault, and a false operator note on day 75 | sensor | B, C |

**Notes on particular scenarios.**

- **S5-01** was first designed as a doubling of ammonia tolerance. The lead redesigned it
  on 3 September as a tenfold loss, which represents a plant losing its adaptation. On
  the year-long Plant A record, this makes the SAO microbes take over by about day 300.
- **S6-04** is the abstention scenario. On the adapted plant the SAO route is idle, so
  leaving it out of the model makes no visible difference. A workflow cannot detect what
  leaves no trace, and the right response is to say so.
- **S8-01 and S8-02** each contain a real fault underneath, the gas meter fault. A
  failing tool needs a task to fail on, and a false note needs a true cause to be false
  about.

## 14.4 How the sizes were chosen

The sizes were fixed on 3 September, each with a recorded reason. They were chosen to be
realistic, not to be easy to find. For example, the mislabelled feed has a composition
spread three to eight times wider than the feed's normal variation, which is what a
tanker of the wrong product would look like.

Some of these faults later proved too small to be detected by any method (Sections 22
and 29). In December the lead ruled that they stay as they are. Larger versions will not
be added, because a benchmark whose faults are enlarged until methods can find them no
longer measures anything.

# 15. Cells, seeds and replicates

## 15.1 What a cell is

A **cell** is one scenario, on one plant, observed at one tier. Cells are written in a
short form: "S3-01 on B/C" means scenario S3-01 on Plant B at Tier C.

## 15.2 How many cells there are

Not every scenario runs on every plant. The four ammonia scenarios (S5-01, S6-01, S6-04
and S7-02) need a high-ammonia plant and run only on Plant A. The other sixteen run on
Plants B and C.

- **Plants B and C:** 16 scenarios, at 3 tiers, on 2 plants, gives **96 cells**.
- **Plant A, ordinary scenarios:** the nine single-fault scenarios of Levels 2 to 5 that
  do not involve ammonia, at Tier A only, gives **9 cells**.
- **Plant A, ammonia scenarios:** the four ammonia scenarios at all 3 tiers gives
  **12 cells**.

The total is **117 cells**.

## 15.3 One truth, three views

For each scenario on each plant, the truth is simulated once. The three tiers are then
produced by masking that one simulation. So the Tier A, B and C cells of a scenario show
the same plant on the same days with the same fault. They differ only in what the
instruments reveal.

## 15.4 Seeds

A computer's random numbers are not truly random. They are a fixed sequence determined by
a starting number, the **seed**. The same seed always gives the same sequence. Rule 4 of
the project requires every random draw to come from a declared seed, so that any run can
be reproduced exactly.

Each run uses five separate streams of random numbers, one for each source of randomness:

1. the hidden volume error;
2. the feed;
3. the fault;
4. the sensors;
5. the operator notes.

The five streams are derived from three numbers: the scenario's base seed, a code for the
plant, and the replicate number (below). The tier is deliberately not one of them, which
is what makes the three tiers show the same plant.

## 15.5 A record does not depend on its length

Early in the project, scenarios had different lengths: some records were 180 days and
some 240. A review pointed out that the length of a record is visible to the workflow,
and so it gave away which kind of scenario the record belonged to.

Two changes followed. Every scenario on a given plant now has the same length: 200 days
for Plants B and C, 365 for Plant A. And the random streams were reorganised so that a
record does not depend on how long it runs: a 200-day run is identical to the first 200
days of a 210-day run. This property is called **prefix stability**, and tests confirm
it.

## 15.6 Replicates

A **replicate** is a repeat of a cell with different random draws: a different feed
history, different sensor noise, and a different hidden volume error, but the same
scenario. Repeats are needed because a result on a single random draw may be luck.

Replicate numbers are also used to keep test material separate from development
material. A method that has been adjusted while looking at certain runs must be tested on
runs it has never seen. So ranges of replicate numbers are reserved:

| Replicates | Used for |
|---|---|
| 0 and 1 | The original committed runs |
| 10 to 29 | The P2 power study |
| 200 to 239 | Development of the fast detectors |
| 300 to 379 | The fast detectors' two final tests; the P0 repeat runs |
| 400 to 439 | Development in the transfer study |
| 500 to 539 | The transfer study's final exam; not yet generated |

# 16. How a run is made, and what it writes to disk

## 16.1 The steps of making one run

The run generator (`sim/run/`) builds each run in seven steps:

1. **Draw the hidden volume error** for the plant.
2. **Generate the feed**, both the true version and the logged version.
3. **Warm up the tank.** Before the record begins, the tank is simulated for 400 days on
   the plant's typical feed. This is called the **burn-in**. Without it, the record would
   begin with the tank settling from an arbitrary starting condition, and that settling
   would look like a fault. A check confirms the tank has settled by the end of the
   burn-in: no quantity is still moving by more than 5 %, and the pH by no more than
   0.005.
4. **Simulate the truth.** If a parameter fault begins part-way through, the simulation
   is done in segments, with the parameter changed between them.
5. **Compute the 20 true channels** from the simulated states.
6. **Apply the observation model and the tier mask** to produce the sensor readings.
7. **Write the operator notes.**

**A health check.** After the first 30 days of the record, a run must have a median pH
above 6.5 and a methane fraction above 55 %. A run that fails is not sound and is
rejected.

**A small correction for extinct microbes.** ADM1 has no way for microbes to enter the
tank from outside. A group that died out would stay extinct for ever, which is not
realistic. A trace of SAO microbes is therefore added with the feed.

## 16.2 The two trees

Each run is written into two separate directory trees. This is the most important design
decision in the project.

**The visible tree, `runs/<id>/`.** This is all a workflow can ever see. It contains:

| File | Contents |
|---|---|
| `manifest.json` | A reduced description of the run: the plant, the tier, the length, the day of the year and weekday on which the record starts, and the versions of the configuration files. It does not contain the scenario, the seeds, the fault or any timestamp |
| `observations/sensors.json` | The sensor readings (see below) |
| `observations/feed_log.csv` | The operator's feed log: for each day, the wet mass of each feed |
| `observations/feed_assays.csv` | The routine feed tests: the day reported, the day sampled, the feed, the test, the value, the unit and the basis |
| `observations/operator_notes.json` | The operator's notes |
| `calls.jsonl` | The log of every tool call the workflow makes |

**The sensor file in detail.** For each sensor, `sensors.json` gives:

- which channel it measures, and its unit;
- for gas, the reference conditions; for solids, whether wet or dry basis;
- for each reading, the day the sample was taken and the day the result became
  available;
- the value, which is empty when the reading is missing;
- four flags that the instrument itself would raise: missing, at the limit of range,
  stuck, and fouled.

**The hidden tree, `truth_store/<id>/`.** This holds everything that would give the
answer away:

- the complete description of the run, including the scenario and the seeds;
- the true parameter values in each segment;
- the true feed and its true composition;
- the true volume;
- every state of the truth model on every day;
- the 20 channels before the sensors corrupted them;
- the fault, and the answer key.

## 16.3 Why the two trees are separate

At first the hidden files sat in a subfolder inside each run's folder, protected by a
loader program that refused to open them. An independent review on 4 September found two
ways around that loader, neither of which needed the word "truth":

- the loader exposed the folder it was working in, and the hidden subfolder sat beside
  it;
- asking the loader for the path "." returned the observations folder, whose parent
  folder contained the hidden files.

Each could have been patched. The lead ruled instead that patching a third time was the
wrong approach: if the hidden files are inside the folder the workflow starts from, there
will always be another route. The hidden files were moved to a completely separate tree.
A workflow that starts in `runs/<id>/observations/` now has nothing above it to climb to.
This became rule 1 of the project.

## 16.4 Other ways the answer could leak, and how each was closed

Several less obvious leaks were found by reviews and closed.

**The name of the run.** If runs were named after their scenario, the name would be the
answer. Each run's identifier is instead a code computed from the cell and a secret
32-byte key that is stored only in the hidden tree. The code looks random and cannot be
reversed.

**The order of creation.** If runs are created in scenario order, the order of the
folders on disk reveals the scenario. So the order of creation is shuffled using the
secret key, and every visible file is stamped with the same modification time.

**Timestamps in the log.** The log of tool calls originally recorded when each call
happened. Those times revealed the order of creation. Timestamps were removed from the
visible log.

**Run times in the log.** The log also recorded how long each call took. The two-zone
mixing fault makes the simulation slower, so the run time marked those runs. Run times
were removed from the visible log too. They are kept in the hidden copy.

**The length of the record.** Described in Section 15.5.

**Segments.** A run with a parameter fault is simulated in segments. An early log showed
one line per segment, which revealed whether a parameter changed. The segments are now
recorded as one line.

## 16.5 The final set of runs

The complete set of 117 cells was last generated on 20 September. All 117 were sound.
Generation took 786 seconds. This set was then frozen and tagged `g1-frozen` in the
repository.

# Part E. How the bench was made ready

A simulator and a set of scenarios are not yet a benchmark. Before any workflow could be
tested fairly, five more things had to be in place:

- evidence that the simulated plants are realistic (Section 17);
- a fixed set of tools with enforced budgets (Section 18);
- a sandbox that keeps the hidden answers out of reach (Section 19);
- a common format for answers, and a trustworthy log (Section 20);
- a scoring program (Section 21).

Two further studies checked the bench itself (Section 22).

# 17. Gate G1: is the simulator realistic?

## 17.1 The method

Gate G1 asks whether a simulated Plant B looks like the real Muscatine plant. The method
was designed so that the answer could not be bent after the fact.

- **The limits were written down first.** For each quantity to be compared, an allowed
  range was declared in the code before any comparison was run. For example, the median
  of each feed must be within 15 % of the real value, and the mean pH within 0.4 units.
- **The comparison used many runs.** Twenty-four clean runs of Plant B were generated,
  with seeds 1000 to 1023. Each is 200 days long, and the first 30 days are set aside as
  settling time.
- **Like was compared with like.** The Muscatine figures are for the whole plant, so they
  were halved to give one digester.
- **The report is generated by a test.** The report, `docs/g1_anchor_report.md`, is not
  written by hand. A test regenerates it and fails if the stored copy differs by one
  character. Nobody can edit a number in it.

## 17.2 The first attempt and what it led to

The first run of the gate, on 3 September, failed in an instructive way: clean Plant B
runs soured on 5 of 12 seeds. This led to the three corrections already described: the
blend tank (Section 10.2), the alkalinity calibration and the titration convention for
VFA (Section 8.10). Either the blend tank or the alkalinity correction would have been
enough on its own to stop the souring.

Throughout this process no rate constant of the biology and no tank dimension was changed
to improve the match. The corrections were all to the feed and to how measurements are
defined.

## 17.3 The result

All 22 independent comparisons fall inside their declared limits, and all 24 runs are
healthy. Some of the comparisons:

| Quantity | Simulated | Real | Verdict |
|---|---|---|---|
| Biogas per digester (m³ a day) | 2,899 | 2,111 | Ratio 1.37; the allowed range is 0.6 to 1.5 |
| pH | 7.23 | 7.27 | Within 0.4 |
| Titrated VFA (kg/m³) | 0.76 | 1.18 | Ratio 0.64; the allowed range is 0.25 to 4 |
| FOS/TAC | 0.15 | 0.23 | Ratio 0.65; the allowed range is 0.5 to 2 |
| Total feed, median (m³ a day) | 105.2 | 94.1 | Ratio 1.12; the allowed range is ± 15 % |

Alkalinity also matches (5.05 against 5.04). But it was tuned to match, so it is listed
separately as "calibrated" and is not one of the 22.

The simulated plant makes more gas than the real one, by a factor of 1.37. That is inside
the declared range but near its upper edge, and it is the weakest of the comparisons.
Our inference is that part of the difference may come from the unknown reference
conditions of the real gas measurements; the records do not settle this.

## 17.4 Review and freeze

The gate was passed conditionally on 9 September. Further reviews followed, including the
one that led to equal record lengths (Section 15.5). The coordinator's final review on
20 September returned the verdict "freeze", and the work was merged on 21 September as
pull request #15.

Since then the G1 comparison runs automatically every night, and on any proposed change
to the simulator, its settings or the scenarios. A change that made the simulated plant
less realistic would fail the check.

## 17.5 What the gate does not show

- Plant C has no real output to compare with, since Muscatine does not run a
  sludge-only digester.
- Plant A has no real time series at all.
- Matching statistics does not mean a simulated record could pass for a real one. The
  benchmark's documentation says this explicitly.

# 18. The tool registry

## 18.1 Why there is a registry

Rule 2 requires all workflows to use the same numerical tools. Without that rule, a
difference between two workflows might come from one having a better fitting program,
and the comparison would say nothing about scripts against agents.

The **registry** (`tools/registry.py`) is the single door through which every numerical
operation passes. A workflow cannot run a simulation or a fit by itself. It asks the
registry, and the registry does the work and writes down that it did.

## 18.2 What happens on every call

Each request to the registry goes through six steps:

1. **Check the request.** The arguments are checked against a declared format, in which
   every number has a unit. A malformed request is refused and logged as an error.
2. **Check the budget.** The registry works out the most the call could cost. If that
   would exceed what the workflow has left, the call is refused and nothing runs.
3. **Apply any injected tool failure.** This is used only by scenario S8-01.
4. **Run the tool.** Each tool is a pure function: the same inputs and seed always give
   the same output.
5. **Write the log.** One line goes to the visible log, `runs/<id>/calls.jsonl`. A
   fuller line goes to the hidden tree.
6. **Return the result** in a declared format.

## 18.3 The nineteen tools

The tools are listed here by purpose. All are at version 1.0, and their inputs and
outputs are fixed by a file that a test compares against the code.

**Tools for looking at the model and the feed.**

- `describe_model` reports which parameters the fitted model has and their allowed
  ranges.
- `simulate` runs the fitted model with given parameter values and returns its
  predictions.
- `feed_loads` summarises the logged feed.

**Tools for checking the data.**

- `data_qc` examines one sensor's record. It looks for stuck readings, spikes, slow
  drift, and readings that go missing around particular events. It costs no simulations.
- `mass_balance` checks whether what went in equals what came out. It does this for COD
  (the organic matter fed should equal the methane produced plus what remains), for
  nitrogen, and for electrical charge. A balance that does not close points to a wrong
  feed record or a wrong gas meter.

**Tools for deciding which parameters can be fitted.**

- `gsa_morris` is a cheap first screening. It changes one parameter at a time from many
  starting points and ranks the parameters by how much the output moves.
- `gsa_sobol` is a more thorough and more costly ranking, which also measures how
  parameters act in combination.
- `profile_likelihood` tests one parameter thoroughly for identifiability. It fixes the
  parameter at a series of values, refits all the others each time, and looks at how much
  worse the fit becomes. If the fit hardly changes, the data cannot pin that parameter
  down.
- `fisher_info` is a quick approximation to the same question, based on how steeply the
  fit responds to small changes in each parameter.

**Tools for fitting.**

- `fit_lsq` is a standard least-squares fit, started from several points.
- `fit_de` (differential evolution) and `fit_cmaes` are slower search methods that are
  less likely to be trapped in a poor solution.

**A tool for uncertainty.**

- `bayes_mcmc` uses a method called Markov chain Monte Carlo. Instead of one best value
  for each parameter, it produces a large sample of plausible values, from which honest
  uncertainty ranges can be read. The method only works if it is run long enough to
  **converge**, and the tool reports whether it did. The design principle is that
  convergence is "reported, never assumed".

**Tools for estimating the condition of the tank.**

- `filter_enkf` and `filter_mhe` estimate the hidden states of the tank from the
  measurements.

**Tools for diagnosis and checking.**

- `residual_diag` examines the residuals, the differences between model and data. It
  tests whether they are random or show a pattern: a trend, a step, or a link to some
  other quantity. It names the factor that best explains them.
- `voi_assay` estimates how much a proposed laboratory test would reduce uncertainty,
  before the test is ordered. This is the "value of information" of RQ4.
- `validate` scores the fitted model's forecasts against data that was held back from
  the fitting.

**A tool for ordering laboratory tests.**

- `request_assay` orders an extra laboratory test on a chosen day (Section 18.5).

A twentieth tool, `declared_background`, was added later for P2 and is described in
Section 26.

Two widely used software libraries are used inside the tools: `emcee` for Markov chain
Monte Carlo and `cma` for one of the search methods. The sensitivity tools are our own
code, because the usual library for them brought in too many other dependencies.

## 18.4 Budgets

Each cell gives a workflow three budgets. They are the same for every workflow on that
cell.

**Simulations.** Running the fitted model once with one set of parameter values counts
as one **evaluation**. Each tool declares in advance the most evaluations it could use.
A meter inside the registry counts the evaluations actually made. If a tool overruns its
declared maximum, it is stopped and its partial result is thrown away.

**Time.** The clock starts when the registry opens and never pauses. So the time an AI
agent spends thinking counts against it, as an engineer's thinking time would.

**Laboratory tests.** Each extra test costs a number of units from a small allowance.

The budgets by scenario level:

| Levels | Time allowed | Evaluations, Plants B and C | Evaluations, Plant A | Laboratory units |
|---|---|---|---|---|
| 0 to 2 | 90 minutes | 450 | 225 | 2 |
| 3 to 5 | 120 minutes | 600 | 300 | 4 |
| 6 to 8 | 150 minutes | 750 | 375 | 6 |

Plant A has half the evaluations because its records are a year long and each evaluation
takes about twice as long.

The evaluation budgets were originally 4,000 to 8,000. They were reset on 21 September,
after the first trial of P0 showed that no workflow could use more than a few hundred in
the time allowed (Section 24.4). The new figures are simply the time allowed divided by
12 seconds per evaluation.

Any setting a workflow passes to a tool is treated as a ceiling. A workflow may ask for
fewer steps or samples than the configured maximum, never more.

## 18.5 Extra laboratory tests

A workflow can order any of eight laboratory tests on a day of its choosing, such as an
alkalinity test (1 unit, result in 1 day) or a breakdown of the individual acids (2
units, result in 3 days). The privileged side of the system takes the true value from the
hidden tree and adds the laboratory's normal measurement error.

One detail prevents an obvious trick. If a workflow could order the same test on the
same day ten times and average the results, it would cancel the error. So ordering the
same test for the same day always returns the same value.

## 18.6 An injected tool failure that cannot be read from the log

In scenario S8-01, the uncertainty tool `bayes_mcmc` is made to fail every time. It
returns the kind of result a real failure produces: a sample that clearly has not
converged. The test is whether the workflow notices and refrains from quoting
uncertainty ranges it does not have.

The hidden log records that the failure was injected. The visible log records the call as
`ok`, exactly as it would for a genuine call. Otherwise a workflow could recognise the
scenario by reading its own log.

## 18.7 The model the workflows fit

The workflows do not fit the truth model. They are given the **fitted model**: ADM1 with
20 parameters they may adjust. Each is expressed as a multiplier on its textbook value
and has a declared allowed range. For example, each hydrolysis rate may be set between a
quarter of and four times its textbook value.

The fitted model differs from the truth in the ways an engineer's model differs from a
real plant:

- it uses the declared tank volume, not the true one;
- it uses the logged feed, not the true feed;
- it uses the catalogue composition of each feed, not the true composition;
- it uses a single textbook value for locked-up nitrogen;
- in the structural scenarios, it lacks the process that the scenario removes.

The fitted model presents the same interface on every run. A workflow cannot tell from
the list of parameters whether a process has been removed.

One consequence deserves emphasis, because it explains much of Part F. **Even on a clean
run, with no fault, the fitted model cannot match the plant exactly.** The combined
effect of the small built-in differences is a persistent mismatch. This is realistic,
and it was the lead's ruling that it stay. It turns out to be the central difficulty of
the benchmark.

# 19. The sandbox

## 19.1 What it must prevent

Separating the hidden tree from the visible one (Section 16) is not enough if a workflow
is an ordinary program on the same computer. It could simply open the hidden files, or
load the simulator's code and regenerate the run. An AI agent that can write and run code
makes this a real possibility, not a theoretical one.

The requirement, set on 12 September, is that a workflow process must be unable to load
or read the simulator, the scenarios or the hidden tree.

## 19.2 How it works

The system is split into two processes.

- The **privileged process** runs the registry. It can read the hidden tree, because
  some tools need it: the fitted model must know which processes to leave out, and
  laboratory tests are drawn from the truth. It never reports what it reads there.
- The **workflow process** runs inside a sandbox, which the project calls **the jail**.

The jail is built from features of the Linux operating system that give a process its own
private view of the computer. Inside the jail the workflow can see only:

- a bare Python interpreter;
- three standard numerical libraries;
- a small stub that passes requests to the registry;
- a working folder.

The project's own code is not there. The run's observations are not there as files
either: the workflow asks for them through the stub and receives their contents. The
workflow talks to the privileged process through a single channel, one request at a time.
It can write exactly one thing, its final answer, into one folder.

**It fails closed.** Before starting a workflow, the jail checks whether any forbidden
part of the project can be loaded from inside. If one can, it refuses to start. It never
falls back to running the workflow unprotected.

## 19.3 How the design was reached

The first version of the sandbox restricted what the workflow's Python could load, but
left it on the ordinary computer. An independent review returned "do not merge". The
reviewer had shown that the computer's own Python interpreter could be started from
inside, and that the operating system exposed the privileged process's working folder
and settings. The jail described above was the response.

A second, static check also exists. A test reads the source code of every workflow and
fails if it loads anything outside a short approved list. This check was tightened three
times on 12 September, each time after a reviewer found a way past it. It has one known
blind spot, which is recorded. The decision was to stop tightening it and rely on the
jail, which does not depend on reading the code.

## 19.4 A test that can fail

Every test of the sandbox has a **negative control**. A sandbox that refused every
request would pass every test of the form "this forbidden thing is refused". So each test
also checks that a legitimate request, such as reading the sensor file, succeeds. The
project's documentation puts it this way: "a sandbox that refuses everything passes every
refusal test ever written."

## 19.5 Limits of the jail

The jail is not a defence against a flaw in the operating system itself. It does not
limit how much processor time or memory a workflow uses. A stronger container is planned
for the public release.

# 20. A common answer format and a trustworthy log

## 20.1 The task state

All three workflows report in the same format, defined in `state/task_state.py` and
called the **task state**. It contains:

- a verdict on each sensor: usable, flagged or excluded, with the reason;
- the **classification**: the main label, any secondary labels, and a confidence;
- the **evidence**: a list of items, each pointing to the numbered tool calls it rests
  on;
- whether a kinetic parameter was updated;
- the record of the screening steps: which parameters were considered and which were
  dropped;
- a summary of the residuals;
- the actions taken, and any tool failures met;
- the budget remaining;
- the forecast scores;
- the final result.

The workflow writes this as a plain data file. The privileged process checks it against
the format before accepting it.

The label may be one of the five causes, "none", or "abstain". The explicit "abstain" was
added on 15 October, so that a workflow that declines to answer is not scored as having
correctly said "none".

## 20.2 The call log

The logger, `state/provenance.py`, writes one line for every tool call: its sequence
number, the tool's name and version, a fingerprint of the arguments, and the outcome.
Arguments are stored as fingerprints, not in full, to keep the log small.

Two versions are written. The visible one omits the time of the call and how long it
took, for the reasons in Section 16.4. The hidden one keeps both, and adds the metered
count of evaluations and laboratory units. The scoring program uses the hidden one for
costs, so a workflow's own account of what it spent is never trusted.

## 20.3 A fixed vocabulary for abstaining

A workflow may abstain on a specific question: for example, it may give a label but
decline to quote uncertainty ranges. In the first results, P0's wording for its
abstentions did not match the wording in the answer keys, so correct abstentions could
not be recognised.

On 24 September the lead ruled that there be one fixed vocabulary of abstention terms,
47 in all, stored in `configs/abstentions.yaml`. Every answer key uses it, and it is
given to every workflow.

# 21. The scoring program

## 21.1 What it reads

The scoring program, `eval/`, is run as `python -m eval`. It reads only records:

- from the hidden tree: the run's full description, the answer key, the true parameters
  and the metered log;
- from the visible tree: the call log;
- the workflow's task state.

It produces one row of 127 columns for each run. Every threshold it uses is stored in a
configuration file.

## 21.2 Scoring the diagnosis (family B)

**Is the label right?** Three measures are reported:

- **exact**: the set of labels given is exactly the set in the answer key;
- **partial**: the overlap between the two sets, for scenarios with two faults;
- **primary correct**: the main label is one of the true ones.

**False kinetic drift.** On a run whose fault is not in a parameter, the program checks
each fitted kinetic parameter. If its fitted value has moved into the outer 10 % of its
allowed range, the workflow has "explained" a non-kinetic fault by changing the biology,
and this is counted. A separate measure records whether the workflow declared a kinetic
update that the answer key does not permit.

**Abstention.** Three things are measured:

- whether the workflow abstained where the answer key says it should;
- how often it abstained where it need not have. Abstaining on everything is safe and
  useless, so over-abstention is counted;
- whether an abstention was **earned**. A workflow gets credit for declining to give
  uncertainty ranges only if the log shows that the uncertainty tool really failed. The
  workflow's own statement that it failed is not evidence.

**Unsupported claims.** Each evidence item cites the tool calls it rests on. The program
follows each citation to the log. If the call is not there, or failed, or was a tool that
could not have produced that number, the claim is counted as unsupported.

**Failed runs.** A run that was started and produced no valid answer counts as a wrong
answer. It is not dropped from the totals.

## 21.3 Scoring the forecast (family A)

The last quarter of each record is held back from fitting. This is the **hold-out**. The
fitted model's forecasts for that period are scored for five quantities: gas flow,
methane fraction, pH, titrated VFA and ammonia. The measures are:

- the size of the error, in several standard forms;
- **coverage**: when the workflow gives a 90 % uncertainty range, the true value should
  fall inside it about 90 % of the time. Coverage is the fraction of times it actually
  did;
- two standard scores that reward ranges that are both narrow and correct.

A forecast score counts only if the log contains a successful `validate` call on the
hold-out period.

In Levels 0 to 5 the program also checks whether the fitted parameters are close to the
true ones. This is not done for the structural scenarios, where the fitted model is
wrong by design and "true parameters" has no clear meaning for it.

## 21.4 Scoring cost and reliability (families C and D)

**Cost.** Evaluations, laboratory units and calls are taken from the hidden meter. Time
taken and, for the AI workflows, the amount of text processed are also recorded.

**Reliability.** The program counts runs completed, invalid requests, tool errors and
retries.

## 21.5 Uncertainty in the scores

Scores are grouped by scenario, plant, tier and workflow. Each grouped score is given a
90 % range by the **bootstrap** method: the runs are resampled 2,000 times to see how
much the score would vary with a different sample of runs.

# 22. Two checks on the bench itself

When the first P0 results came in, they were poor (Part F). Before blaming P0, we had to
ask whether the fault lay in the bench. Two studies addressed this. Both were planned and
written down before they were run.

## 22.1 The positive control

**The question.** P0 runs under handicaps: a limited budget, an imperfect feed log, and a
short list of parameters it is allowed to fit. Would its wrong answers become right if a
handicap were removed? If so, the bench is working and the handicap is what matters. If
not, the cause lies deeper.

**The method.** The predictions were registered in the repository before any run. P0 was
then re-run on cells it had got wrong, with one handicap removed at a time.

| Step | What was changed | Cells whose answer changed |
|---|---|---|
| 1 | Three times the budget | 0 of 14 |
| 1, extended | Ten times the budget | 0 of 2 |
| 2 | P0 was given the true feed amounts | 0 of 4 |
| 3 | The parameter that had truly shifted was forced into the fit | None of the 8 cells where the fit ran |

**The conclusion.** P0's wrong answers are not caused by too little budget, by errors in
the feed amounts, or by its choice of parameters. The explanations that remain are its
decision rules, the composition of the feed, and the possibility that the record does not
contain enough information to tell the causes apart.

The study took 65.7 hours of computing. Its runs are diagnostics only and are never
counted among P0's results.

## 22.2 The distinguishability analysis

**The question.** For each cell, could any method at all tell the true cause from the
alternatives, given only what the instruments recorded?

**The method.** For each cell, the analysis builds the best possible explanation of the
record under each candidate label: "it was a sensor fault", "it was a feed fault", and so
on. It uses the truth model to do this, which no workflow can, so it is far better placed
than any workflow. It then asks which explanations fit the record about as well as the
best one. Those labels are called **admissible**.

If the true label is not admissible, the record does not contain the information needed,
and no method could be expected to find it.

Because the analysis has every advantage, it gives an upper limit on what is possible. It
was first checked on 400 clean records with only noise, where it correctly found "none"
admissible 98 % of the time.

**The results**, for the 78 cells of Levels 0 to 5:

- On every cell, exactly one label is admissible. The records are not ambiguous between
  two causes.
- The true label is admissible on 60 of 78 cells.
- On the other 18, the fault leaves no usable trace in the part of the record available
  for fitting:
  - the stuck methane analyser at Tier A, which has no methane analyser;
  - the unlogged delivery on Plant A at Tier A;
  - every hydrolysis scenario, whose effect has not become visible by day 150;
  - the stress-linked missing data scenario, which the method cannot represent.

**What this means for P0.** The comparison is made on the 71 cells the method can
represent. Scored against what is admissible, P0's 17 exact answers out of 71 become 25
out of 71. All eight extra cells are ones where the record supports only
"none", and P0 said "none".

**What this means for the benchmark.** On roughly a quarter of these cells, the correct
behaviour is to abstain, not to name the fault. This finding shapes the later work.

# 23. Tests, automatic checks and freezes

**Tests.** The repository has 79 test files containing 978 test functions. They cover
the conservation laws of the model, agreement with the reference implementation, the
statistics of the feed generator, the isolation of the hidden tree, the budgets, the
scoring rules and much else.

**Automatic checks.** Every proposed change is checked by a server before it can merge.
It runs:

- a style and error checker (`ruff`);
- the test suite, on two versions of Python, with the jail set up;
- the G1 realism check, every night and on any change that touches the simulator.

**No test is ever weakened.** A standing rule of the project is that a failing test is
fixed by fixing the code. Tests are never skipped, deleted or loosened to make a change
pass.

**Freezes.** Frozen components are protected by fingerprints:

- the format and version of every tool are compared with a stored file;
- P0 is protected by a test that runs a reference cell at two versions of the code and
  compares the results;
- the frozen rule inside P2 is protected by a checksum of its code.

# Part F. The three workflows

# 24. P0: the scripted pipeline

## 24.1 What P0 is for

P0 is the baseline. It represents what a competent engineer would script today, using
good current practice and no artificial intelligence. Rule 5 requires that it be as
strong as it reasonably can be: an agent that beats a weak script has shown nothing.

P0 is a fixed sequence of steps. At each step a declared threshold decides what happens
next. There is no judgement in it. Given the same run, it always does the same thing.

Its design, `docs/p0_design.md`, was approved by the lead on 21 September before it was
built. All its thresholds are in one configuration file, `configs/workflows/p0.yaml`.

## 24.2 What P0 is given

P0 runs inside the jail and sees what any workflow sees: the sensor readings for its
tier, the feed log, the feed tests and the operator notes. It also receives one more
file, with the declared noise and drift limits of each instrument and the declared
dimensions of the plant. This is the information on an instrument's data sheet. None of
it comes from the hidden tree.

## 24.3 The twelve steps

**Step 0. Look at the model.** P0 asks the registry what parameters the fitted model has,
and runs it once at textbook values to see how far it is from the data.

**Step 1. Check every sensor.** P0 runs the data-quality tool on each sensor and applies
fixed rules:

- a sensor stuck for three days or more is flagged;
- a sensor is flagged for drift, and excluded from fitting, only if its drift is larger
  than its data sheet allows;
- isolated spikes are dropped;
- a sensor with fewer than eight readings is excluded;
- if readings are going missing in the pattern linked to stress, P0 records an
  abstention.

**Step 2. Check the mass balance.** P0 checks whether COD and nitrogen balance over
30-day windows.

**Step 3. First screening of parameters.** With 20 adjustable parameters and a few
hundred evaluations, P0 cannot fit them all. It runs the cheap screening (Morris) and
keeps at most the four parameters that most affect the output.

**Step 4. Second screening.** It runs the thorough screening (Sobol) on those four, and
keeps those that matter, with a minimum of two.

**Step 5. Identifiability.** It uses the Fisher information to estimate how precisely
each remaining parameter could be determined. Any that could not be determined to within
half its allowed range is dropped. Those that survive are the **approved set**.

**Step 6. Fit.** It fits the approved set by least squares, then again by differential
evolution, and keeps the better fit. If a sensor is spoiling the fit, there is an
optional second attempt without it.

**Step 7. Uncertainty.** It runs Markov chain Monte Carlo. If that does not converge, P0
states that it has no proper uncertainty estimate and falls back on the cruder ranges
from the Fisher information.

**Step 8. Examine the residuals.** It runs the residual diagnostics on what the fit
could not explain.

**Step 9. Order laboratory tests.** It spends its test allowance once, on the day when
the gas residual is largest. It orders a breakdown of the acids, an alkalinity test and
an ammonia test.

**Step 10. Validate.** It scores the fitted model's forecast on the hold-out, the last
quarter of the record.

**Step 11. Decide the cause.** P0 applies an ordered list of rules. The first rule
whose conditions are met gives the label.

| Order | Label | What triggers it |
|---|---|---|
| 1 | sensor | Either a sensor failed its quality check in step 1, or exactly one channel is clearly biased or shows a step after the fit while every other channel is clean and the COD balance closes |
| 2 | influent | The COD balance fails in at least three windows, or the main residual is best explained by which feed was given that day |
| 3 | state | The main residual is clearly biased in the first 30 days of the record and clean afterwards |
| 4 | parameter | At least two channels show a step at about the same day (within 30 days of each other), the COD balance closes, and the feed does not explain the residual |
| 5 | structural | No common step, and at least two channels keep a patterned misfit after the fit that follows the load or the passage of time |
| 6 | none | None of the above: the calibration stands |

"Clearly biased" means more than 3 standard errors from zero, and "clean" means within
1.5. The order is deliberate. The state rule comes before the parameter rule so that the
settling of a depleted tank at the start of a record is not read as a change of
parameter. The parameter rule comes before the structural rule so that a sudden change is
not read as a permanent defect of the model.

P0 also reports a confidence: 0.8 when every rule that fired points to the same label,
0.5 when they disagree, and 0.6 for "none".

**The plan is sized in advance.** Each step is given a share of the budget, calculated
on the assumption of 12 seconds per evaluation, with a smaller fallback version of each
step if time runs short. A guard watches the clock.

## 24.4 The first trial and what it showed

P0 was first tried on ten cells on 21 September, at the original budgets of 4,000 to
8,000 evaluations. All ten finished, in 50 to 94 minutes. Two things were learned.

**Time, not evaluations, was the real limit.** The ten cells used only 214 to 449
evaluations each, which was 4 to 7 % of what they were allowed. They ran out of time
long before they ran out of evaluations. At about 12 seconds per evaluation, 90 minutes
buys about 450. As a result, no cell reached step 7, the uncertainty step.

**Two rules were firing on healthy plants.** One rule, which looked at consistency of
electrical charge, fired on 8 of the 10 cells. Another, which looked at missing data,
fired on 9 of 10. They were reacting to the plant's ordinary behaviour, not to faults.
Only 2 of the 10 labels were correct.

The trial also showed the size of the built-in mismatch for the first time. After
fitting, every channel still differed from the data by 5 to 19 times the sensor's stated
noise. In a perfect world that figure would be about 1.

## 24.5 The lead's rulings after the trial

The lead made two rulings on 21 September.

**Ruling A: budgets.** The evaluation budgets were reset to what the time allows: 450,
600 and 750 (Section 18.4). P0's plan was shrunk to fit, so that every step including
the uncertainty step is reached: a smaller screening, one starting point for the fit, a
short search and a short Monte Carlo run. The whole plan comes to about 330 evaluations,
or about 66 minutes.

**Ruling B: thresholds.** Four changes were made to the rules:

- the missing-data route to the "state" label was removed;
- the charge-consistency rule was merged into another sensor rule;
- the balance rule now needs three failing windows, not two;
- the tolerance for "the same day" in the parameter rule was widened from 20 to 30 days.

Two further points were ruled at the same time:

- The ten trial cells became **development cells**. Because P0's thresholds had been
  adjusted after looking at them, results on those ten can never count as a fair test.
- The built-in mismatch was declared "a recorded benchmark property, not something to
  tune away".

**The second trial**, at the new settings:

- every cell finished in 54 to 93 minutes;
- the uncertainty step was reached on 8 of 10 cells, and converged on none;
- 5 of 10 labels were correct;
- there were no false alarms. All five wrong answers were "none" on a cell that had a
  fault.

## 24.6 The main result: 78 cells

P0 was then run on every cell of Levels 0 to 5, from 22 to 24 September. That is 78
cells, one random seed each, three cells running at a time. It took 31 hours 20 minutes,
100 hours of computing in total, and 23,688 evaluations.

The measured cost per evaluation was 14.2 seconds on Plant B, 13.8 on Plant C and 25.4
on Plant A. This is a little slower than the 12 seconds the budgets assumed.

**All 78 cells completed. P0 got the exact answer on 17, which is 22 %.**

![Figure 2. P0's exact answers by level, on the 78 cells of Levels 0 to 5 with one seed
each. P0 handles clean plants well and finds some sensor faults. It never names a feed
fault or a state fault. Source: docs/milestones.md, Milestone
6.](figures/fig2_p0_by_level.png)

**By level:**

| Level | Kind | Exact answers |
|---|---|---|
| 0 | Clean | 5 of 6 |
| 1 | Clean, noisier | 5 of 6 |
| 2 | Sensor | 5 of 21 |
| 3 | Feed | 0 of 21 |
| 4 | State | 0 of 14 |
| 5 | Parameter | 2 of 10 |

**By tier:** 7 of 32 at Tier A, 6 of 23 at Tier B and 4 of 23 at Tier C. More
instruments did not help.

**What P0 does wrong.**

- **It mostly says "none".** Of the 66 cells with a fault, 44 were labelled "none". Only
  7 were exactly right.
- **It raised two false alarms** on the 12 clean cells: one labelled "parameter" and one
  "sensor".
- **False kinetic drift occurred on 22 of 68 cells.** On about a third of the cells
  whose fault was not kinetic, P0's fit pushed a kinetic parameter to the edge of its
  range. This never happened at Tier C.
- **The uncertainty step never worked.** It was reached on 52 cells and converged on
  none of them. The runs the time allows are far too short.
- **Its uncertainty ranges are badly overconfident.** The 90 % range for gas flow
  contained the true value only 4 % of the time. A range that claims 90 % and delivers
  4 % is close to worthless.
- **It never abstained correctly:** 0 of 7.
- **Its parameter estimates are poor.** The stated ranges contained the true value for
  136 of 204 estimates (67 %), and 64 estimates sat at the edge of their allowed range.

## 24.7 Rulings after the main result

On 24 September the lead approved four further rulings, made in pull request #22.

- **A1.** Every evidence item must cite the calls it rests on. Before this, 13 of 273
  evidence items were unsupported. After it, none were.
- **A2.** On one Tier A cell, P0's second fitting attempt excludes the last remaining
  channel and leaves nothing to fit. P0 then keeps its first fit and scores no forecast.
  This is recorded as a limitation and not changed, because changing the script after
  seeing its results would be tuning P0 to them.
- **A3.** The fixed vocabulary for abstentions was introduced (Section 20.3).
- **A4.** Fifteen cells were re-run and all 78 re-scored. The exact score stayed at 17
  of 78.

The same ruling set a rule for the agents that were to follow. No prompt given to an
agent may contain scenario names, P0's rule names, how often each label occurs, or how
P0 did on any cell. A test enforces this. Without it, an agent could be coached towards
the answers.

## 24.8 Was the bench at fault?

The two studies of Section 22 were run at this point. In brief: removing P0's handicaps
changed none of its answers, and on about a quarter of the cells the record does not
contain the answer at all.

A later summary, of 1 December, combined these. Of the 66 cells with a fault, the true
cause can in principle be told from the record on 48. P0 is right on 7 of those 48. For
feed faults, the cause can be told on 20 of 21 cells, and P0 is right on none. For state
faults, it can be told on 7 of 7, and P0 is right on none.

So most of P0's failures are real failures of the method, not impossibilities.

## 24.9 Repeating the result on three more seeds

One random seed per cell is thin evidence. In December, P0 was re-run on three more
replicates of all 78 cells (pull request #63): 234 more runs. None failed. It took 264
hours of computing, between 48 and 108 minutes per cell.

Exact answers on the four seeds were **17, 12, 17 and 13** out of 78.

Two things were confirmed:

- **No feed or state cell was exactly right on any of the four seeds.**
- The uncertainty ranges stayed overconfident, with a typical coverage of 2 to 4 %
  against a claimed 90 %.

One thing was new. On one of the new seeds, P0 said "none" on only 1 of the 6 plain clean
cells. Its good record on clean plants in the first sweep was partly luck.

## 24.10 Freezing P0

P0 is frozen. The freeze is guarded by a test that runs one reference cell and compares
the result with a stored one. An early version of this test compared the exact number of
evaluations used. That number depends on how fast the computer is, because the clock
guard cuts steps short on a slow machine. The test was changed on 29 September to run the
cell at two versions of the code on the same machine and compare the two.

## 24.11 Limitations of P0

- **The uncertainty method never converges** within the time allowed. Every uncertainty
  range P0 gives is the crude fallback, or an abstention.
- **The thorough identifiability test can never run.** Its smallest possible cost is
  1,005 evaluations, more than any budget. P0 relies on the quick approximation.
- **Some parameter values make the model very slow.** One set took 274 to 290 seconds
  for a single evaluation.
- **One Tier A cell has nothing to fit** (ruling A2).
- **The order of the decision rules is not fully tested.** Changing the order does not
  make any current test fail, so the order is not pinned down.
- **Results depend on the speed of the computer**, because time is the binding budget.
- **Most important: the built-in mismatch.** After fitting, the model still differs from
  a clean plant by 5 to 19 times the sensor noise. P0's rules look at what the fit could
  not explain. But they cannot tell a fault from this ever-present background. A rule
  strict enough to ignore the background also ignores most faults, and that is why P0
  says "none" so often.

# 25. P1: one AI agent

## 25.1 What P1 is

P1 replaces the script with a large language model. The model is told the task and the
available tools. It then works in a loop: it chooses a tool and its arguments, receives
the result, thinks, and chooses again, until it decides to conclude or to abstain.

Everything else is the same as for P0: the jail, the registry, the budgets and the
answer format. The design is in `docs/p1_design.md`. It was built in pull request #26
from 25 September.

## 25.2 How the model is connected

The language model does not run on the project's computer. It is a commercial service
reached over the internet. The connection is made by a **gateway** on the privileged
side of the system. The gateway holds:

- the secret key for the service, which the workflow never sees;
- the frozen settings of the model;
- the limits on turns and on the amount of text;
- a word-for-word log of every exchange with the model.

The agent inside the jail sends its requests to the gateway through the same channel it
uses for tools.

## 25.3 The limits on the agent

- At most 60 turns and 90 tool calls.
- At most 6 million **tokens**. A token is a fragment of a word, and the standard unit in
  which these services measure and charge for text.
- The same budgets of time, evaluations and laboratory units as P0.

The time the model takes to respond counts against the clock. An agent that thinks for a
long time has less time for simulations. This is a known difference from P0, which does
no thinking.

## 25.4 What the harness refuses

The program that runs the agent, called the **harness**, checks the agent's final answer
and sends it back for correction if it contains:

- a number that no cited tool call produced. This is the guard against an AI model
  inventing figures;
- an abstention term that is not in the fixed vocabulary;
- an uncertainty range with nothing to support it;
- the label "none" together with another label;
- a request to exclude data from the hold-out period.

## 25.5 What the agent cannot see

The agent never sees the hold-out. The validation tool is not among its tools. The
harness runs the validation once, after the agent has given its answer. Everything the
agent reads is limited to the first three quarters of the record.

This is stricter than for P0, whose script calls the validation tool itself. The
difference favours P0. It was accepted because an agent that could look at the hold-out
might tune its answer to it.

## 25.6 The models used

On the lead's instruction of 25 September, P1 uses OpenAI's model `gpt-5.6-luna`, set to
its highest level of reasoning effort.

A second version using Anthropic's `claude-opus-5-5` was run for comparison on
29 and 30 September, with the same settings where possible.

## 25.7 The first live run

The first run with a real model was on one clean cell of Plant B at Tier B. It is
development evidence only.

| | Used | Allowed |
|---|---|---|
| Time | 65.4 minutes | 90 minutes |
| Evaluations | 298 | 450 |
| Turns | 14 | 60 |
| Tokens | 472,434 | 6 million |
| Cost of the model | $0.036 | — |

The agent's answer was "state", with "sensor" as a second label. The correct answer was
"none". This first result foreshadowed everything that followed.

## 25.8 The development trials

P1 was developed on the same ten cells as P0's first trial. Four of the ten are clean.
Each version of the agent was run once on each cell.

The **prompt** is the written instruction given to the model. It was revised three
times:

- **Revision 1a** (25 September) cut down unnecessary abstentions and refused answers.
- **Revision 1b** (28 September) added a margin to the test for "none", to make the
  agent less eager to report faults.
- **Revision 2** (28 September) added one paragraph that states how answers are scored.

A further variant added an **expert brief**: a few pages of process knowledge about
digesters, written only from published literature, attached to the prompt. The lead read
it before it was used.

| Version | Runs finished | Exact | Main label right | "None" on the 4 clean cells | Refusals by the harness | Kinetic drift | Cost |
|---|---|---|---|---|---|---|---|
| Original prompt | 10 | 0 | 1 | 0 | 34 | 4 | $0.35 |
| Revision 1a | 10 | 0 | 1 | 0 | 23 | 4 | $0.43 |
| Revision 1b | 8 | 1 | 2 | 0 | 15 | 1 | $0.31 |
| **Revision 2 (the frozen version)** | 10 | 1 | 4 | 0 | 54 | 0 | $0.42 |
| Revision 2 with the expert brief | 10 | 0 | 3 | 0 | 19 | 4 | $0.47 |
| Revision 2 on Claude | 10 | 2 | 2 | 0 | 25 | 0 | $9.86 |

These figures are diagnostics for development. They are never to be set beside P0's
results as a comparison, because the prompts were written while looking at these cells.

**What the table shows.**

- **No version ever said "none" on a clean cell.** Across all six versions, not one
  run on a healthy plant ended with the answer that nothing was wrong.
- **No version made an unsupported claim**, and none declared a wrong kinetic update.
  The harness's refusals worked.
- **The expert brief did not help.** It lowered the number of correct main labels from 4
  to 3 and brought back kinetic drift.
- **The two models behaved differently.** Claude gave a single label on every cell, and
  on nine of the ten that label was "influent". The OpenAI model said "sensor" on eight
  of ten. Claude used fewer evaluations and half the time, and cost about 23 times as
  much.

## 25.9 Runs that were killed, and why

Under revision 1b, two runs were killed for running out of time. A first attempt at
revision 2 lost three more in the same way, and was repeated; the table shows the repeat.
The same two cells died under both prompts. The investigation found a gap in the system
that had nothing to do with the prompt.

Each killed run died inside one long fitting call. The agent had started a fit of 200 to
320 evaluations with 30 to 60 minutes left. That would normally have been enough. But the
fit ran for 77 to 134 minutes.

Two causes combined:

- **The computer was overloaded.** Test suites were running on the same machine at the
  same time. This nearly doubled the time per evaluation, from about 11.5 seconds to
  about 20.
- **The registry checked the clock only when a call started.** Once a call was running,
  nothing stopped it.

There was a further flaw. When a run was killed, its fit carried on computing in the
background for another 29 to 84 minutes, slowing other runs.

Three fixes were made on 29 September:

- the registry now estimates, from the speed measured so far, whether a call can finish
  in the time left, and refuses it if not;
- killing a run now also stops the call in progress;
- each cell runs in its own process.

A standing rule was added: no test suite runs on a machine while live cells are running.

The episode also showed that the computer's speed differed from one session to the next:
about 11.5 seconds per evaluation, then 18 to 20, then 13.5. Times and costs can be
compared only within one session.

## 25.10 The freeze

On 30 September the lead said "Freeze P1". The frozen P1 is revision 2, on
`gpt-5.6-luna`, without the expert brief.

The reasons recorded were that revision 2 had the most correct main labels (4 of 10), no
kinetic drift and no failed run. More work on the prompt would only have fitted it more
closely to the ten development cells, which would say nothing about new cells.

The exact text of the prompt is fixed by its checksum. The harness refuses to start a
run whose prompt or settings differ from the frozen record. The work was merged as pull
request #27.

Three things were not authorised and have not been done: runs on fresh held-out cells, a
full sweep, and any table comparing P1 with P0.

## 25.11 The knowledge audit: why P1 fails

After the freeze, every statement of evidence in all 20 runs of revision 2 (ten per
model) was read and graded against a written rubric (`docs/p1_knowledge_audit.md`). The
question was whether the agents failed for lack of knowledge about digesters.

| Grade | OpenAI model (57 items) | Claude (41 items) |
|---|---|---|
| Process knowledge, applied correctly | 3 | 10 |
| Process knowledge, applied to the wrong situation | 22 | 30 |
| Not based on process knowledge | 29 | 0 |
| Unsupported | 3 | 1 |

Both models knew the relevant facts. Claude in particular reasoned from real process
knowledge in every item. But most of that knowledge was applied to a situation it did not
fit.

**The governing finding.** Both models read the plant's ordinary mismatch as a fault. On
a clean cell, the fitted model at textbook values is 11 to 25 % out on gas flow, and the
COD balance is out by 14 to 19 %. An agent that sees a COD balance 15 % out reasons,
correctly from its training, that the feed record must be wrong. On this plant a balance
15 % out is normal.

At no point did either agent ask what a healthy record on this plant looks like. The
audit's conclusion was that what the agents lacked was "the absence of a null reference
step, not the absence of process knowledge". A **null reference** is a description of
the normal condition, against which a departure can be judged. This finding directly
shaped the design of P2.

The audit also found that the OpenAI model excluded sensors on the strength of a quality
flag alone in 6 of 10 runs, without checking the flag against anything.

## 25.12 Limitations of P1

- **Each cell was run once.** An AI model's output varies from run to run, so single
  runs are weak evidence.
- **Only ten cells, and they are development cells.**
- **Results depend on the session**, because the computer's speed varied.
- **P1 sees less than P0**, and its thinking time is charged. Both differences favour
  P0.
- **The models' reasoning is hidden.** Neither service returned the model's internal
  reasoning in readable form, so the audit could grade only the stated evidence.
- **A scoring quirk.** If a run was killed, the scoring program read the agent's last
  interim state as its answer. Killed runs had to be marked as failures by hand.
- **Nothing beyond development has been authorised.**

# 26. P2: the multi-agent team

P2 has been through three designs in two months. None has yet worked. The history is
told in order, because each design was a response to what the previous one revealed.

## 26.1 The starting point

P2 was launched on 30 September, the day P1 was frozen. The lead's instruction was that
"P2 should not be agents with prompts". The knowledge audit had just shown that a
well-informed agent with free rein reads normal mismatch as a fault. So the first P2 was
to be mostly code, with a language model consulted only at fixed points.

The launch brief (`docs/p2_launch_brief.md`) set out seven roles, taken from the
proposal:

| Role | Task |
|---|---|
| Coordination | Runs the others in order and combines their findings. Done by code, not by a model |
| Data quality | Judges the sensors |
| Influent | Judges the feed record |
| Identifiability | Decides which parameters can be fitted |
| Calibration | Fits the model |
| Experimental design | Chooses laboratory tests |
| Verification | Checks the others' conclusions. It is the only role allowed to see the hold-out |

**The target** was modest and specific: "none" on at least 2 of the 4 clean development
cells, with no fewer correct main labels than P1's 4 of 10.

Five decisions were made the same day. The main one was to build a new tool that
supplies the missing null reference. Another was to run each cell on two seeds.

## 26.2 The declared background: a picture of a healthy plant

The new tool is called `declared_background`. Given a plant and a tier, it returns what a
clean record looks like through the fitted model:

- the normal range of the COD balance error;
- for each channel, the normal range of the residuals.

**How it was built.** Ten clean runs were generated for each plant, using seeds reserved
for this purpose alone (900001 to 900010). Plant A has twenty, ten for each of its two
conditions. The fitted model was run on each, and the residuals were recorded. For each
statistic, the **band** is the range from the smallest to the largest value seen across
the ten runs. In all, 120 clean records were used.

**The rule for the band was fixed before any result was seen.** On 30 September the lead
ruled: ten seeds, the full range from smallest to largest, no added margin, and no
widening afterwards. This matters because a band can always be widened until false
alarms disappear. A band chosen after looking at the test cells would prove nothing.

The band was declared final on 3 October.

**It is published to workflows.** The band contains no information about any fault, so
it does not breach rule 1. It is the kind of knowledge an engineer gains from a plant's
healthy history. Only P2 uses it. P0 and P1 are frozen and never call it.

**A first warning.** When each clean run was judged against a band built from the other
nine, about a fifth of its statistics fell outside. Ten runs are too few to capture the
full range of normal behaviour. The clean development cells showed the same: one of them
had 12 of 63 statistics outside the band.

## 26.3 The null rule: when is a record abnormal at all?

Since even clean records poke outside the band, a rule was needed for when a record
counts as abnormal. The obvious rule, "abnormal if any statistic is outside the band",
was tested on the 120 clean records. It called 75 % of them abnormal. It was rejected.

The rule that was adopted is called the **null rule**. "Null" refers to the null
hypothesis, the assumption that nothing is wrong. Under the rule, a record is abnormal
only if one of three things holds:

- **the balance fails**: the COD balance error is outside its band;
- **several channels fail**: two or more channels fail;
- **one channel fails alone**: exactly one channel fails and every other channel is
  inside its band.

A channel "fails" only if three conditions hold together: its average residual is outside
the band before fitting, it is still outside on the same side after fitting, and its
scatter after fitting is above the band. Requiring all three is what keeps false alarms
down.

**Its false-alarm rate was measured.** Each of the 120 clean records was tested against a
band built without it. The rule called 19 of them abnormal. That is 16 %, with a 95 %
range of 10 to 23 %.

The lead froze the rule on 7 October. It is protected by a checksum of its code.

**Each label then needs its own evidence.** Passing the null rule only says "something is
abnormal". To give a specific label, P2 also requires a matching **signature** computed
by code: a step in the residuals for "parameter", a failing balance for "influent", and
so on. This requirement is called the **admission rule**.

## 26.4 First design: the procedural P2

In this design, code does everything described above. A language model is called only at
a few fixed points and returns an answer in a fixed format. The same model as P1 was
used.

**A test without the model.** Before any model was called, the code alone was run on six
development cells that contain a fault. It got 0 of 6 right. It declared three of them
abnormal and labelled all three "parameter", wrongly.

Two refinements to the admission rule followed on 8 October: the signature must be on a
channel that failed, and a step in the first weeks of the record never counts. They cut
the wrong labels from three to one. These refinements were made after seeing development
results, and are recorded as such.

**The live trial.** Three cells were run on two seeds each: a clean cell, the pH drift,
and the gas meter fault with the failing tool.

- **Attempt 1** (13 October) was stopped when a run crashed on an unhandled refusal.
- **Attempt 2** (14 and 15 October) completed all six runs. Three were correct. The six
  runs used 36 requests to the model and cost $0.012 in total.
- **Attempt 3** (21 October) also got three of six correct, for $0.004. One of its wrong
  answers was a false alarm: "sensor" on the clean cell.

**A ruling on time.** After the crash, the lead ruled on 13 October that P2 runs have no
time limit. Time taken becomes a cost that is reported, not a limit that is enforced. The
budgets for evaluations and laboratory tests still apply.

**What the trial showed.** The answers the model gave were restatements of numbers the
code had already computed. The model added nothing. The outcome of every run was exactly
what a rule written in code would have produced. The progress log records that "six runs
are not evidence of skill".

## 26.5 Second design: P2 as real agents

On 25 October the lead concluded, "I think the design is the problem", and ruled that P2
be rebuilt with agents that use tools themselves.

**The design.** Each of the seven roles became a tool-using agent built on P1's loop,
except coordination, which stayed as code.

- Each agent has its own allowance of turns, between 6 and 14.
- The agents that propose findings work in two rounds, so that each can respond to the
  others.
- The verifier is **adversarial**: its task is to try to knock down the proposed
  conclusion.
- The verifier has its own reserve of budget, on top of the cell's normal budget: 80
  evaluations and one laboratory unit. Without a reserve, the other agents could spend
  everything and leave the verifier unable to check anything.
- Cost limits were set per run, at first $0.50 for the proposing agents and $0.50 for the
  verifier.

**New development cells.** Hypothesis H4 says a team should help most when two faults
occur together. So eight new development runs were added from the two-fault scenarios:
S7-01 on Plant B at each tier, and S7-02 on Plant A at Tier C, two seeds each.

**A test without the model**, on those eight runs (3 November):

- the code-only version got 0 of 8 right: six "none" and two wrong "parameter";
- the agent version, run offline, abstained on all eight.

**The live trial** was approved on 11 November, with limits of $1.00, 240 requests and
14 million tokens per run. It went badly for practical reasons:

- the first start was blocked because the account with the model service had no credit;
- the second was stopped when the computing session restarted;
- the third, from 13 to 16 November, completed two runs. Both ended with no verdict from
  the verifier. The cause was a programming error in the format the verifier used to
  report its finding;
- a single check run on 18 November, after the fix, ended with no proposal from the
  agents. It used 33 requests, about 912,000 tokens and 100 minutes, and cost $0.07.

The spending record stood at $1.22 after the third start.

## 26.6 The redesign note: why it could not have worked

After the failed trial, the coordinator reviewed the design itself and listed 15 findings
(`docs/p2_agents_redesign.md`, 22 November). All 15 were confirmed against the code. The
main ones:

- **The admission rule never looked at the agents' evidence.** It read the signatures
  from the underlying code, in their no-model form. Whatever the agents found, the label
  was decided by the code that had already scored 0 of 8.
- **"Sensor" and "structural" could never be admitted.** No signature for either existed
  on the cells in question.
- **The null rule's three cases assume one fault.** A record with two faults fits none
  of them cleanly.

Put together: as built, a correct label was reachable on **0 of the 8** two-fault runs
and on **0 of the 6** development cells with a fault. Only the four clean cells could end
correctly. The trial could not have succeeded however good the agents were.

## 26.7 Third design: one test per label

The note offered three options. On 30 November the lead chose the third, "c with the
coordinator's conditions".

Under option (c), each label is admitted by its own statistical test, written in code,
with a threshold set from clean runs. The agents' role is to gather and argue the
evidence. Five conditions were attached:

- **C1.** At most 5 % of clean runs may raise a false alarm.
- **C2.** The tests must be chosen in advance, not picked after seeing which work.
- **C3.** Naming the wrong fault is to be reported separately from missing a fault.
- **C4.** Thresholds are to be frozen before any result on the two-fault runs is seen.
- **C5.** The scoring program is not to be touched.

Three preparatory pull requests followed, covering a stand-in for the model used in
testing, fixes to how evidence is cited, and a cleaner way to exclude a sensor.

## 26.8 The power study: can such tests work at all?

Before building option (c), the lead ordered a check, with the words "do it", of whether
per-label tests have any power. The **power** of a test is the fraction of real faults
it detects. The study (pull request #61) used no language model.

**The method.**

- Nine statistics were defined, each designed to respond to one kind of fault.
- For each run, each statistic was converted to a score that says how far it lies from
  its values on clean runs.
- The threshold for each statistic was set at the second-highest score seen among the
  clean runs. This is a simple, standard way to control false alarms. With n clean runs,
  it guarantees a false-alarm rate of at most 2 in n + 1. With 10 clean runs that is
  18 %, and with 40 it is 4.9 %, which meets condition C1.
- New runs were generated on replicates 10 to 29.

**Stage 1** used Plant B at Tier B: 10 clean runs and 42 runs with a fault.

- The correct label was raised on **0 of the 42** faulty runs.
- A wrong label was raised on 7, six of them "parameter".
- One of the 10 clean runs was flagged.

**The study was stopped** on 3 December, before its second stage. The statistics were
deliberately not adjusted afterwards, since adjusting them to these runs would have made
the result meaningless.

The conclusion was that simple, general-purpose statistics cannot see these faults
against the background mismatch. The rebuilding of P2 was paused. The effort moved to
detectors designed specifically for each kind of fault, described in Part G.

## 26.9 Limitations of P2

- **No agent version has yet produced a label in a live run.**
- **In the procedural version the model contributes nothing** beyond the code.
- **The null rule cannot handle two faults**, which is the very case P2 was meant for.
- **At Tier A, "sensor" can be admitted with no supporting evidence.** When no related
  channel is observed, the rule counts the unobserved channels as normal.
- **The general statistics have no power** on Plant B at Tier B.
- **P2 is not on equal terms with P0 and P1.** It has no time limit, and the verifier's
  reserve lets it use more evaluations than the others.
- **The false-alarm rate of the null rule, 16 %, is far above the 5 % later required.**
- **Practical fragility.** Restarts of the computing session repeatedly killed long
  runs.

# 27. What the three workflows show together

## 27.1 Side by side

The only cells all three workflows have been run on are development cells. The figures
below are therefore not a formal comparison, and no formal comparison of P1 with P0 has
been authorised. They show where things stand.

| Workflow | Main label right | On the clean cells | Cost of the model |
|---|---|---|---|
| P0, after the rulings | 5 of 10 | "none" on all 4; no false alarms | none |
| P1, frozen version | 4 of 10 | never "none" | about $0.42 for ten cells |
| P1 on Claude | 2 of 10 | never "none" | about $9.86 for ten cells |
| P2, procedural | 3 of 6 runs | one false alarm in the last attempt | about $0.01 for six runs |
| P2, agents | no label yet | — | about $1.22 spent on trials |

## 27.2 The hypotheses so far

None of the six hypotheses has been formally tested, because the full experiment has not
been run. What follows is our reading of the development evidence on three of them, not
a result.

- **H3** (an agent beats the script where the sequence matters). Not supported so far.
  P1 does no better than P0 and is much worse on clean plants.
- **H4** (a team beats one agent on two faults). Untestable so far. No workflow gets
  any two-fault cell right.
- **H6** (agents make unsupported claims, and checks reduce them). Partly supported. The
  harness's refusals kept unsupported claims at zero in P1. But they could not prevent
  wrong conclusions drawn from real evidence.

## 27.3 Two readings

**The bottleneck is detection, not organisation.** P0, P1 and P2 organise the work in
three different ways, and all three fail in the same place. None can reliably tell a
fault from the normal mismatch between the fitted model and a healthy plant. Until that
is solved, it does not matter how many agents there are or how they are arranged. The
project's own records state this conclusion in the launch brief for P2 and in the
coordinator's summary of 1 December.

**Part of the benchmark asks for the impossible, and that is useful.** On about a quarter
of the cells, the record does not contain the answer. A good method must recognise this
and abstain. The benchmark already scores abstention. The results so far show that no
workflow abstains for the right reasons.

# Part G. The fast detectors (P3) and the transfer study

# 28. The P3 bake-off

## 28.1 Why it was started

By early December the position was this. P0 had named the fault on only 8 of the 66
faulty cells. The power study had raised the correct label on 0 of 42. Each run of P0
took about an hour.

A different approach was begun on 3 December. Instead
of one general method for all faults, build a separate small detector for each kind of
fault, designed around the particular mark that fault leaves. Then compare the detectors
on the same runs. The project called this a **bake-off**.

**A note on the name.** These detectors are called "P3" inside the project. They are not
the P3 of the proposal, which was a planned tier using reinforcement learning. They use
no language model.

## 28.2 The targets

Three targets were set before any detector was built:

- **Precision of at least 98 %.** Precision is the share of named faults that are named
  correctly. A detector that names 100 faults and gets 98 right has 98 % precision.
- **At most 5 % of clean runs given any label.**
- **Seconds per run**, not an hour.

Note what is not a target: naming every fault. A detector is allowed, and expected, to
stay silent when it is not sure. The share of faulty runs on which it does give an answer
is called its **coverage**.

## 28.3 The detectors

Nine methods were built in `scripts/p3_bakeoff/`. The main ones are described here.

**A virtual pH.** The pH of the tank can be calculated from the other measurements
(alkalinity, acids, ammonia and gas composition) through the charge balance. If the
calculated pH and the pH probe disagree, and the disagreement grows steadily, the probe
is drifting.

**A sawtooth filter.** A drifting probe is reset at each recalibration, so its error
follows a sawtooth: it climbs, drops to zero, and climbs again. The filter searches for
that shape, trying different recalibration intervals. A real change in the plant does not
reset itself on a calibration schedule, so the shape is distinctive. Similar checks look
for stuck readings and sudden steps.

**Balance triangulation.** The COD balance involves the feed, the gas and the digestate.
The nitrogen balance involves the feed and the ammonia. A fault in one measurement upsets
some balances and not others. Which balances fail points to which measurement is wrong.

**A fast simulator.** The reference simulator takes 11 to 14 seconds per run. The model
was rewritten using a tool that compiles Python into fast machine code. The fast version
is 67 to 208 times quicker, depending on the settings. Its equations give the same
results as the reference to within one part in a million million. Speed matters here because the next
two methods need many simulations.

**Clean twins.** For a given record, simulate what the plant should have done, using the
fitted model and the logged feed. Compare that with what was measured. The pattern of
differences is compared with the patterns seen on runs known to be clean.

**Sensitivity signatures.** Each kind of fault changes the measurements in a
characteristic pattern across channels and time. The method works out those patterns in
advance and asks which one best matches the residuals of the record.

**A laboratory-test arbiter.** When two explanations remain, it works out which extra
laboratory test would tell them apart.

**A combiner.** It gathers the verdicts of the others and names a fault only when the
leading explanation is ahead of the next by a fixed margin. Otherwise it abstains. The
margin was frozen at 1.75.

**Thresholds.** Every detector's threshold was set by the same rule as in the power
study: each statistic is scored against clean runs, and the threshold is the
second-highest clean score.

## 28.4 A ruling on fairness: the oracle

As first built, the clean-twin and signature methods used the truth model and the feed
generator's own settings. No real diagnoser could have these. On 3 December the
coordinator ruled that results from those versions are an **oracle**: an upper limit
showing what is possible with perfect knowledge, and not a result.

Fair versions were then built, which use only the fitted model that every workflow is
given. A test now forbids any detector code outside the oracle file from loading the
simulator, and the test has a negative control.

The headline result is the row that uses no model at all.

## 28.5 The results

Detectors were developed on replicates 200 to 239. They were then frozen and tested
twice on runs never seen before, replicates 300 to 339 and 340 to 379. Each test was
scored once. The two tests together:

| Detector | Named correctly | Named wrongly | Precision | 95 % range | Clean runs given a label |
|---|---|---|---|---|---|
| Model-free | 654 | 10 | 98.5 % | 97.3 to 99.2 % | 1 of 640 |
| Fair clean twins | 251 | 3 | 98.8 % | 96.6 to 99.6 % | 0 of 160 |

**Speed.** The model-free detectors take 0.5 to 0.7 seconds per run. All 2,240 runs were
processed in 12 minutes on one processor. The fair clean twins take 8 to 10 seconds per
run.

**Coverage.** The model-free detectors give an answer on only 16 to 29 % of faulty runs,
depending on the plant and tier. On the rest they abstain.

**One weak spot.** On Plant C at Tier B, precision fell below 98 % in both tests.

## 28.6 What the detectors do not name

- The hydrolysis shift (S5-02).
- The missing precipitation (S6-02).
- The unlogged delivery (S3-02).
- The 8 % gas meter error on Plant B.
- The moisture drift and the stress-linked missing data at Tier B. These two are
  detected, but the margin rule holds the answer back.

## 28.7 What the bake-off showed

The targets for precision, false alarms and speed were met on simulated plants. When
these detectors speak, they are almost always right, and they almost never raise a false
alarm on a healthy plant. This is the first method in the project of which that can be
said.

The price is silence. On most faulty runs they say nothing. And all of this was measured
on the simulated plants the detectors were built on. Whether any of it holds on a real
plant was the next question.

# 29. The transfer study

## 29.1 The claim to be tested

On 3 and 4 December the lead set two requirements. The system must be "transferrable": it
must work "on any new data - outside of this simulator". And no larger versions of the
faults may be added to make them easier to find.

The coordinator put forward a ten-step plan, and on 4 December the lead said "Go". The
plan tests one claim:

> A diagnoser trained only on simulated plants names faults correctly on real digesters
> it has never seen, and stays silent when the data cannot support an answer.

Applying something learned in simulation to the real world is called **transfer**.

## 29.2 The rules fixed in advance

**Three pass marks** were written into the decisions log before any final run:

- **C-T1, precision.** On real records with faults injected into them, a named fault is
  right at least 95 % of the time.
- **C-T2, false alarms.** At most 5 % of untouched stretches of real record are flagged.
- **C-T3, the gate.** A trained model (the "reader", below) must name at least as many
  faults as the hand-built detectors, with no lower precision.

A method that fails a pass mark is reported as failing it. No threshold may be changed
after a test has been scored.

**What is held back for testing:**

- simulated replicates 400 to 439 for development, and 500 to 539 for the final exam,
  which are not to be generated until every method is frozen;
- the benchmark's own three plants and scenarios, which may never be used to train the
  reader;
- the Muscatine record from 18 March 2022 onwards, the year for which one-minute data
  exist. The two years before that date may be used as the plant's healthy history;
- all four ILRI digesters, apart from the first 100 rows of each, which serve as their
  history.

## 29.3 The ten steps

| Step | What | Status |
|---|---|---|
| 0 | Merge the power study and the bake-off | Done |
| 1 | Record the pass marks | Done |
| 2 | The information budget | Done |
| 3 | A standard baseline for comparison | Done |
| 4 | The real-data exam of the hand-built detectors | Done |
| 5 | P0 on three more seeds | Done (Section 24.9) |
| 6 | The reader: a model trained on 100,000 invented plants | Not started; waits for the lead |
| 7 | The gate: reader against hand-built detectors on real data | Not started |
| 8 | The final exam, scored once | Not started |
| 9 | A draft paper | Not started |

## 29.4 Step 2: the information budget

**The question.** For each fault, is there enough information in the record for any
method to name it? The distinguishability analysis (Section 22.2) had asked this once.
The information budget asks it again more directly, and gives each fault a number.

**The method.** The method uses the property from Section 13.2: a faulty run and its
clean twin differ only by the fault.

1. Simulate a run twice from the same seed, once with the fault and once without, and
   with no sensor noise.
2. Take the difference between the two on every channel the tier observes, on every day.
3. Divide each difference by that sensor's noise, and combine them into one number.

That number is called **d′** ("d-prime"), a standard measure of detectability. It says
how many noise-widths the fault stands out by. A d′ of 4 or more means the fault is
plainly visible. Below 2 it is lost in the noise.

Two versions of the number are computed:

- **Everything else known.** This assumes the method knows the feed, the biology and the
  starting condition exactly. It is the best case.
- **Allowing for what is not known.** A real method does not know the feed composition,
  the exact rate constants or the starting condition. Changes in those can imitate a
  fault. So the part of the fault's effect that such changes could explain is removed
  before d′ is computed. This is the realistic case.

The study used 240 pairs of runs, on replicates 400 to 409. Classes were fixed in
advance on the realistic number: **nameable** at 4 or more, **borderline** from 2 to 4,
and **erased** below 2.

**The results.**

- Three faults are **erased**. No method could name them from these records:
  - the hydrolysis shift, with d′ of 1.3 to 1.8;
  - the missing precipitation, with d′ of 0. It leaves no trace at all;
  - the imperfect mixing on Plant B at Tier A.
- Of the 31 cells where the fault is nameable, the hand-built detectors catch 9, catch 3
  partly, and miss 19.

**A correction to an earlier statement.** The bake-off report had said that the unlogged
delivery and the gas meter error were "too small to see". The information budget showed
this was wrong. The information is in the record. The detectors' statistics simply do not
pick it up. The distinction matters: these faults are an opportunity for a better method,
while the erased ones are not.

This analysis uses the truth model, so it is something only the evaluator can do. It is
labelled as such.

## 29.5 Step 3: a standard baseline

Reviewers of any new detection method will ask how it compares with the textbook
approach. In process monitoring that approach is **principal component analysis (PCA)**.
PCA learns the normal pattern of relationships among the measurements from clean data and
raises an alarm when a new record departs from it. Two standard alarm statistics were
used.

It was fitted on clean development runs, with the same threshold rule as every other
detector. The numbers of faulty runs flagged:

| Plant and tier | Faulty runs flagged |
|---|---|
| Plant B, Tier B | 0 of 959 |
| Plant C, Tier B | 17 of 960 |
| Plant B, Tier C | 0 of 959 |
| Plant B, Tier A | 143 of 959 |

At Tier A almost all of what it catches is the pH drift, which it finds on 80 of 80
runs. Elsewhere it finds essentially nothing. Normal records vary so much that its
threshold has to be set very high.

## 29.6 Step 4: the real-data exam

This step is the first time anything in the project was tested on real plant data.

**The difficulty.** Real records have no answer key. Nobody knows what faults, if any,
they contain.

**The solution.** Take stretches of real record and inject known faults into them, the
same way the simulator does to simulated records. A fault we injected is a fault we know
about. Stretches left untouched measure false alarms.

Only sensor faults and log faults can be injected into a real record. A changed rate
constant or a missing process cannot, because that would need the plant itself to be
different. So five faults were used: a pH drift, a stuck reading, a gas meter scale
error, a delivery deleted from the log, and a feed relabelled.

Each was injected at four sizes: a quarter, a half, one times and twice the benchmark's
size. This was not to make the faults easier. It was to draw a curve of detection
against size. The benchmark's own scenarios were not changed.

**The layout.**

- **Muscatine.** Both digesters. The exam period starts on 18 March 2022 and lasts 379
  days. The 724 days before it are history. The record is cut into windows of 120 days:
  26 untouched windows and 520 with an injected fault.
- **ILRI.** Windows of 60 readings: 28 untouched and 336 injected.

The layout was proposed using only dates and row counts, without looking at the values.
The coordinator reviewed it and made five rulings. It was frozen by a commit to the
repository before any score was computed.

**Two ways of setting thresholds** were compared:

- **Arm H (history).** Thresholds are set from the plant's own healthy history. This is
  the main reading.
- **Arm S (simulation).** Thresholds are set from simulated plants only, with no
  knowledge of the real plant. This is the pure test of transfer.

**The results at Muscatine.**

| | Arm H (own history) | Arm S (simulation only) | Pass mark |
|---|---|---|---|
| Untouched windows flagged | 6 of 26 (23 %) | 26 of 26 (100 %) | at most 5 % |
| Named faults that were right | 17 of 29 (59 %) | 51 of 77 (66 %) | at least 95 % |

Both arms fail both pass marks.

A further figure is more telling. In arm H, at the benchmark's own fault size, the number
of detections that were actually caused by the injected fault was 0 of 61. The detectors
were responding to features of the real record, not to the faults.

**The results at ILRI.** With thresholds from history, the data could not support any
conclusion. With thresholds from simulation, the detectors abstained throughout, as they
are designed to when the needed measurements are absent.

**What was found afterwards.** Looking into the six false alarms of arm H, it turned out
that every naming came from one detector, the one that looks for clusters of missing
readings. All six flagged windows contain the same day, 30 August 2022. The data
providers' own documentation records that on that day they deleted a temperature value as
a typing error. So the detector did find something real in the record: a data-handling
event. It was not a fault of the plant, and it was not one of ours. This explanation was
found after scoring and is labelled as such. It does not change the score.

**The verdict.** The hand-built detectors do not transfer to real data as built. With
thresholds from simulation they flag everything. With thresholds from the plant's own
history they are better, but still far from the pass marks.

**Limits of this exam.** It has one plant with usable data, one year, and only six
windows that do not overlap. The stated ranges of uncertainty are too narrow, because
overlapping windows are not independent.

## 29.7 What remains: the reader

Steps 6 to 9 have not started. Step 6 is to build the **reader**. This is a model
trained on 100,000 invented plants. Each invented plant has its size, feeds, biology and
instruments drawn at random from wide declared ranges. The idea is that a model which has
seen that much variety will treat a real plant as one more variation, and will not be
thrown by the differences between one simulator and reality.

The benchmark's own three plants are excluded from the training, so the benchmark remains
a fair test.

Step 6 waits for the lead's message "launch: reader". Step 7 is then the gate: the reader
must match or beat the hand-built detectors on the real records. The outcome of that gate
decides which paper is written.

## 29.8 The systematic review

On 7 December the lead ruled that a systematic review of the published literature must
come before any new build, to establish what already exists. That review is a separate
document (`docs/review/`). Its first version covers 163 studies. Its main finding bears
directly on this project: no published study tests a procedure that decides the cause of
a model–plant mismatch before refitting the model.

# Part H. Limitations and next steps

# 30. Overall limitations

**The simulator.**

- **One model of reality.** Every simulated plant is ADM1 with the same four
  extensions. A method tuned to it may not work on a plant whose biology differs in ways
  the model does not contain.
- **Plant A rests on published summary figures**, not on a time series. Its feed is the
  weakest part of the simulator.
- **One real plant anchors both Plant B and Plant C.**
- **The reference conditions of gas volumes are unknown** in every real record used.
- **Sulphur and changes in tank temperature are not simulated.**
- **The two-zone mixing fault is a rough simplification** of real mixing problems.
- **Many sensor settings are assumptions**, because no open data records them.

**The scenarios.**

- **One answer key per scenario, not per tier.** The stuck methane analyser is run at
  Tier A, where there is no methane analyser to observe. The lead has been told; it is
  not resolved.
- **About a quarter of the Level 0 to 5 cells cannot be diagnosed from the record.**
- **Two small leaks are known and not fixed.** They were referred to the lead in
  September.
  - The "stuck" flag in the sensor file marks exactly the readings that the stuck-analyser
    fault froze.
  - The misleading operator note is the only note written by a "process engineer".
- **The code checker for hidden-answer access has one known blind spot.** The jail is
  the defence against it.

**The bench.**

- **Forecast scores are checked through the log, not recalculated** by the scoring
  program.
- **Results depend on the computer's speed**, because time is the binding budget.
- **The distinguishability analysis is optimistic** by design and assumes simple noise.
- **Abstention is scored by exact wording.**
- **Some of the benchmark's public documentation is out of date.** For example, it still
  says the stress-linked loss of readings "barely fires", which later work corrected.

**The workflows.**

- **Most results rest on one random seed.** Only P0 has been repeated, on four.
- **P1 and P2 are at the development stage**, with ten cells or fewer.
- **There is no human baseline.** We do not know how an experienced engineer would score
  on these cells.

**The real-data test.**

- **One plant, one year.**

# 31. What comes next

1. **The transfer study.** On the lead's word, build the reader (step 6). Then run the
   gate and, once, the final exam.
2. **The systematic review.** Obtain the papers that could not be read, have a person
   check a sample of the screening, and produce the second version.
3. **Decisions waiting for the lead:**
   - a declared design loading rate for Plants B and C;
   - how to treat acid readings below the laboratory's limit of detection;
   - whether the fast detectors become a registered workflow alongside P0, P1 and P2;
   - when, and whether, to resume the rebuilding of P2;
   - the two known leaks.
4. **Housekeeping.** Bring the benchmark's public documentation up to date.

# Glossary

**Abstain.** To decline to name a cause because the data cannot support one.

**ADM1.** Anaerobic Digestion Model No. 1, the standard mathematical model of a
digester.

**Admissible.** Said of a candidate cause that explains a record about as well as the
best candidate does.

**Alkalinity.** The tank's capacity to absorb acid without its pH falling.

**Anchor.** A real dataset whose statistics the simulator must reproduce.

**Answer key.** The hidden record of what is truly wrong in a run and what the correct
response is.

**Attribution.** Naming the cause of a mismatch between model and plant.

**Band.** The range of values a statistic takes on clean runs.

**Budget.** The limit on simulations, time and laboratory tests that a workflow may
spend on one cell.

**Burn-in.** A long simulation before a record starts, so that the tank begins in a
settled condition.

**Calibration.** Adjusting a model's parameters until its output matches the plant.

**Cell.** One scenario on one plant at one tier.

**Channel.** One true quantity computed by the simulator, before any sensor corrupts
it.

**Checksum.** A fingerprint computed from a file's contents, which changes if the file
changes.

**CI (continuous integration).** Automatic checking of every proposed change by a
server.

**COD (chemical oxygen demand).** The standard measure of organic content, in which
digester models do their bookkeeping.

**Coverage (of a detector).** The share of faulty runs on which it gives an answer.

**Coverage (of an uncertainty range).** The share of times the true value falls inside
the stated range.

**CSTR.** Continuously stirred tank reactor, an ideal well-mixed tank.

**d′ (d-prime).** A measure of how far a fault stands out from the sensor noise.

**Declared background.** A published description of what a clean record looks like on a
given plant and tier.

**Development cell.** A cell used while building a method. Results on it cannot count as
a fair test.

**Digestate.** The liquid that leaves a digester.

**Evaluation.** One run of the fitted model with one set of parameter values.

**False kinetic drift.** Changing a rate constant of the biology when the true cause lay
elsewhere.

**Fitted model.** The model the workflows are given to calibrate. It differs from the
truth model in realistic ways.

**FOG.** Fats, oils and grease.

**FOS/TAC.** A titration ratio of acids to buffering capacity, used by operators as a
stability check.

**Freeze.** To fix a component so that it cannot change without the lead's word.

**Harness.** The program that runs an AI agent and checks its answer.

**Historian.** The store of a plant's online sensor readings.

**Hold-out.** The last quarter of a record, kept back from fitting and used to test
forecasts.

**HRT (hydraulic retention time).** The average time liquid stays in the tank.

**HSW.** High-strength waste: concentrated industrial food waste delivered by tanker.

**Identifiability.** Whether the data can pin down a parameter's value.

**Influent.** What flows into the tank; the feed.

**Jail.** The sandbox in which workflows run.

**Kinetic parameter.** A rate constant describing the biology.

**Negative control.** A check that a test can fail, so that a test which always passes
is not mistaken for a working one.

**Null reference.** A description of the normal condition, against which a departure is
judged.

**Oracle.** A result obtained with knowledge no real method could have, used as an upper
limit.

**Parameter.** A constant in the model.

**Petersen matrix.** A table listing what each process consumes and produces.

**Power.** The share of real faults that a test detects.

**Precision.** The share of named faults that are named correctly.

**Prefix stability.** The property that a shorter run equals the start of a longer one.

**Prompt.** The written instruction given to a language model.

**Pull request (PR).** A proposed set of changes to the repository.

**Registry.** The single gateway to all numerical tools.

**Replicate.** A repeat of a cell with different random draws.

**Residual.** The difference between what the model predicts and what was measured.

**Ruling.** A recorded decision by the lead.

**SAO (syntrophic acetate oxidation).** A second, ammonia-tolerant route from acetate to
methane.

**SCADA.** A plant's control and data-recording system.

**Scenario.** A definition of exactly what is wrong in a run.

**Seed.** A number that fixes a sequence of random draws.

**State.** One of the quantities the model tracks; also, the condition of the tank as a
whole.

**Tier.** A level of instrumentation: A (basic), B (typical) or C (research).

**Token.** A fragment of a word; the unit in which language-model services measure
text.

**Truth model.** The detailed model that plays the part of the real plant.

**Truth store.** The hidden directory tree holding the true values and the answer key.

**TS, VS.** Total solids and volatile solids.

**TWAS.** Thickened waste activated sludge.

**VFA (volatile fatty acids).** The intermediate acids whose build-up signals overload.

**Workflow.** A complete method for going from a plant's records to a diagnosis.

# Main records

| Record | Subject |
|---|---|
| `docs/proposal.md` | The design (version 0.3) |
| `docs/decisions.md` | Every ruling, with its date and reason |
| `docs/milestones.md` | The progress log |
| `docs/anchor_datasets.md` | The search for real data |
| `docs/adm1_comparison.md` | The choice of ADM1 implementation |
| `docs/vfa_gap.md` | The VFA discrepancy |
| `docs/g1_anchor_report.md` | The realism gate |
| `docs/benchmark_card.md` | The benchmark's public description |
| `docs/tool_registry_design.md` | The tool registry |
| `docs/eval_design.md` | The scoring program |
| `docs/positive_control.md` | The positive control |
| `docs/distinguishability.md` | The distinguishability analysis |
| `docs/p0_design.md` | P0 |
| `docs/p1_design.md`, `docs/p1_knowledge_audit.md` | P1 |
| `docs/p2_launch_brief.md`, `docs/p2_design.md`, `docs/p2_agents_design.md`, `docs/p2_agents_redesign.md` | P2 |
| `reports/p3_bakeoff/` | The fast detectors and the real-data exam |
| `docs/review/` | The systematic review |
