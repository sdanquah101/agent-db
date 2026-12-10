---
title: "Progress report: diagnosing the cause of mismatch between digester models and plant data"
subtitle: "Reporting period: 2 September to 10 December 2026"
---

| | |
|---|---|
| **Project** | AD-AgentBench: an open benchmark for diagnosing why a model of an anaerobic digester disagrees with its plant |
| **Prepared by** | [name] |
| **Prepared for** | [supervisor or committee] |
| **Date** | 10 December 2026 |

# 1. Summary

**The research problem.** A mathematical model of an anaerobic digester often stops
matching the plant's measurements. The cause can lie in one of five places: a faulty
sensor, a wrong feed record, an unexpected condition of the microbes in the tank, a
changed rate constant of the biology, or a process the model leaves out. The usual
response is to refit the rate constants, which is right for only one of the five. This
project asks whether software, including AI agents, can work out the true cause first.

**What was done in this period.** There were three strands of work.

1. **A test bench was built.** It simulates digester plants in which the true cause of
   a mismatch is known and hidden, so that any diagnosis method can be marked right or
   wrong.
2. **Diagnosis methods were tested on it.** Three were tested: a fixed script, a single
   AI agent and a team of AI agents. A set of fast purpose-built detectors was added
   later and tried on real plant data.
3. **A systematic review of the literature was carried out**, to establish what has
   already been published. A first version is complete and a manuscript is drafted.

**The main results.**

- **The bench works and is realistic.** All 22 independent comparisons with a real
  municipal plant fall inside limits that were set in advance.
- **None of the three methods diagnoses reliably.** The script gets 17 of 78 test cases
  exactly right and never identifies a feed fault. The AI agent reports a fault on every
  healthy plant.
- **The reason is the same for all three.** A fitted model never matches even a healthy
  plant closely, and the methods cannot tell this normal mismatch from a fault.
- **Purpose-built detectors are accurate but mostly silent.** They are right 98.5 % of
  the time when they name a fault on simulated plants, but they name only 16 to 29 % of
  the faults. Their settings did not carry over to a real plant.
- **The literature has the same gap.** Among 163 studies reviewed, none tests a
  procedure that decides the cause of a mismatch before refitting the model.

**Status at a glance.**

| Work package | Status |
|---|---|
| Design document (proposal, version 0.3) | Complete |
| Real plant data: search, download, checking | Complete for this phase |
| Simulator: model, three plants, feed generator, sensor model | Complete and frozen |
| Fault scenarios (20) and test cases (117) | Complete and frozen |
| Tools, budgets, sandbox, scoring program | Complete and frozen |
| Method 1: fixed script (P0) | Complete; run on 78 cases, repeated four times |
| Method 2: single AI agent (P1) | Developed and frozen; full testing not yet run |
| Method 3: team of AI agents (P2) | Three designs tried; none works yet; paused |
| Fast detectors (P3) | Built and tested on simulated plants |
| Test on real plant data (transfer study) | Five of ten steps done |
| Systematic review | Version 1 complete; manuscript drafted; not yet ready to submit |

# 2. Aim and research questions

The aim is an open, reproducible benchmark on which methods for diagnosing model–plant
mismatch can be compared fairly, and a first comparison of a scripted method with
AI-agent methods on it.

The five research questions, from the design document:

1. What can be diagnosed from the data at each level of plant instrumentation?
2. Does an AI agent that chooses its own steps diagnose better than a fixed script?
3. Does a team of agents do better than a single agent, given the same tools and budget?
4. Does choosing laboratory tests by their expected usefulness beat a fixed schedule?
5. What does each approach cost?

# 3. The systematic review

## 3.1 Purpose

On 7 December it was decided that a systematic review should come before any further
building, to establish what has been done on two questions that are usually reviewed
separately: how faults in digesters are diagnosed, and how digester models are
calibrated. The review also asks whether any study links the two. A smaller scoping
review covers related methods from wastewater treatment and the process industries.

## 3.2 Methodology

**Protocol.** A written protocol (version 1.0, 7 December 2026) fixed the questions,
the eligibility rules, the search and the method of appraisal before the search was run.
It follows the PRISMA 2020 reporting standard. Nine later amendments are recorded with
dates and reasons.

**Eligibility.** A study was included if it concerned anaerobic digestion, at any scale
and with real or simulated data, and either diagnosed faults or calibrated a dynamic
model against time-series data. Studies that only forecast gas production, reviews, and
papers without data were excluded. Ten exclusion rules were defined, and the first that
applied was recorded for each excluded paper.

**Search.** Four databases were searched on 8 December 2026: OpenAlex, Scopus, PubMed and
arXiv. Every search string and its count is logged. The reference lists of the included
studies, and the papers that cite them, were then searched once.

**Screening.** Each record was screened twice, independently, by an AI system working
under the protocol. The second pass saw the criteria in a different order and was told
to argue for inclusion when in doubt. Disagreements were settled by a third pass on the
full text. A calibration round on 150 records came first. As a check, a random 5 % of
the excluded records was re-read on full text.

**Data extraction.** One form was completed for each included study. It records the
process, the data, the method, how it was tested, and which of the five causes it
considered. A first pass filled the form from the full text. A second pass checked every
field against the full text and recorded each correction.

**Quality appraisal.** Each study was assessed on a checklist written for this review
and adapted from two established tools (PROBAST and QUADAS-2). It has seven items for
diagnosis studies and seven for calibration studies.

**Synthesis.** The findings are summarised in tables and evidence maps. No
meta-analysis was done, because the studies use different plants, faults and measures.

## 3.3 Progress in numbers

![Figure 1. Flow of records through the review, version 1.](figures/fig_review_flow.png)

| Step | Count |
|---|---|
| Records found in the four databases | 13,224 |
| After removing duplicates | 7,242 |
| Screened on title and abstract | 7,157 |
| Sent forward to full-text reading | 2,209 |
| Full texts obtained and read | 465 |
| Full texts sought but not yet obtained | 2,022 |
| Extra records from citation searching | 5,232 |
| **Studies included and fully extracted** | **163** |

Of the 163, 144 belong to the main review and 19 to the scoping review. Among the 144,
53 diagnose faults, 98 calibrate models and 10 do both.

**Consistency of screening.** The two passes agreed on 96 to 98 % of records (kappa 0.91
to 0.94). In the audit, none of 50 excluded records proved eligible when re-read.

## 3.4 Main findings of the review

**On fault diagnosis (53 studies).**

- 27 rest on laboratory or pilot reactors that were deliberately overloaded, and 11 on
  simulation alone.
- Only 4 use faults recorded at a full-scale plant. None injects known faults into
  full-scale data.
- 4 consider sensor faults. None treats a wrong model structure as a fault to diagnose.
- 45 need measurements beyond what a normal plant records.
- Only 2 methods can decline to give an answer.

**On model calibration (98 studies).**

- 15 examine whether the fitted parameters can be determined from the data at all.
- 30 test the fitted model on data not used for fitting.
- 14 report uncertainty in the parameters, and 2 treat uncertainty in the feed
  composition.

**On the link between the two.** No study tests a procedure that decides between the
five causes before refitting. Where a cause is named, it is almost always suggested
afterwards, in words.

**What this means for the project.** The gap the project addresses is real and is not
filled in the published literature. The review also shows what a useful benchmark must
offer: known causes, routine measurements only, periods with no fault, and a way for a
method to abstain. The bench described in Section 4 has all four.

## 3.5 What remains for the review

Version 1 rests on the papers that could be read freely. It is not yet ready for
submission to a journal. Four things are outstanding:

- **Unread papers.** 2,022 reports behind paywalls have not been read. The PDFs, or an
  institutional access token, are needed.
- **Human checking.** Screening and extraction were done by an AI system. Two passes of
  one system are not two independent reviewers. Sheets for a person to check a sample of
  the decisions are prepared and waiting.
- **Web of Science.** The planned search of this database has not been run.
- **Registration and authorship.** The protocol's registration number, the author list
  and the declarations are to be added.

# 4. The test bench

## 4.1 Methodology

![Figure 2. How the parts of the bench fit together.](figures/fig_bench_overview.png)

**Real data as a reference.** Open data from real plants was searched for and
downloaded with checksums. The main source is three years of daily records, and eleven
months of one-minute sensor records, from the municipal plant at Muscatine, Iowa. No open
daily record was found for a farm digester, so that plant type rests on published
summary figures.

**A simulated plant with a known truth.** The simulator is built on ADM1, the standard
model of anaerobic digestion, with four extensions. It has three plants: a farm digester
and two municipal digesters that differ only in their feed. A feed generator produces
irregular deliveries and an imperfect feed log. A sensor model adds noise, drift, stuck
readings, gaps and reporting delays. Each plant is observed at three levels of
instrumentation, from basic to research grade.

**Injected faults.** Seventeen types of fault can be injected, each at one layer of the
simulator: sensors, feed, starting condition, rate constants or model structure. The
layer is the correct answer. Twenty scenarios were defined in nine levels of difficulty,
from a healthy plant to two faults at once. Combined with the plants and instrument
levels, they give 117 test cases.

**Keeping the answer hidden.** Each simulated run is written in two separate places:
what an operator would see, and the hidden truth. Methods under test run in a sandbox
that cannot reach the hidden part. Independent reviews found several subtle leaks, such
as file names, the order in which files were created and the time each computation took.
Each was closed.

**Equal conditions.** Every method must use the same 19 numerical tools through one
gateway. The gateway enforces the same limits on computing time, number of simulations
and laboratory tests, and logs every call.

**Scoring.** A scoring program marks each run from the logs alone, on 127 measures. They
cover whether the cause was named correctly, whether the method abstained when it should
have, whether its claims are backed by logged evidence, how good its forecasts are, and
what it cost. A key measure is how often a method wrongly changes a rate constant when
the fault lay elsewhere.

## 4.2 Checking the bench

**Realism.** Twenty-four healthy simulated runs were compared with the Muscatine record.
The limits were written down before the comparison. All 22 independent comparisons pass.
The comparison exposed three errors in the first version of the simulator, which were
corrected: the grease feed was assumed too concentrated, the buffering capacity was too
low, and the plant's acid measurement was a titration and not a chemical analysis.

**Is a poor result the method's fault or the bench's?** Two studies addressed this.

- When the script was given three and ten times the computing budget, or the true feed
  record, none of its wrong answers changed. Its failures are not caused by those
  handicaps.
- An analysis using full knowledge of the simulator showed that on about a quarter of
  the cases the record does not contain enough information for any method to name the
  cause. On those cases the right response is to abstain.

# 5. Results from the methods tested

## 5.1 The fixed script (P0)

The script follows twelve fixed steps: check the sensors, check the mass balance, screen
the parameters, fit, estimate uncertainty, examine what the fit could not explain, and
apply ordered rules to name the cause.

![Figure 3. Exact answers of the script by type of fault, on 78 test
cases.](figures/fig_p0_by_level.png)

- **17 of 78 cases exactly right (22 %).** On four repeats with different random draws
  the score was 17, 12, 17 and 13.
- **No feed fault and no state fault was identified**, on any repeat.
- **On 44 of the 66 faulty cases it reported that nothing was wrong.**
- **It wrongly changed a rate constant on 22 of 68 cases** where the fault was not in the
  biology.
- **Its uncertainty ranges are far too narrow.** Ranges claimed to hold the true value
  90 % of the time held it 4 % of the time.

## 5.2 The single AI agent (P1)

A large language model chooses each step itself, under the same limits as the script.
It was developed on ten cases and then frozen. These are development figures, not a
formal test.

- The main label was right on 4 of 10 cases.
- **It never concluded that a healthy plant was healthy.**
- It made no claim that its logged evidence did not support, which shows the safeguards
  work.
- A detailed audit of its reasoning found that it had the relevant process knowledge but
  applied it to the wrong situation. It read the normal mismatch of a healthy plant as a
  fault, because nothing told it what normal looks like on that plant.

## 5.3 The team of AI agents (P2)

Three designs were tried over two months.

- The first, mostly code with a model consulted at fixed points, got 3 of 6 runs right.
  The model added nothing beyond the code.
- The second used seven tool-using agents. Its live trials produced no usable answer. A
  review showed that, as designed, it could not have reached a correct answer on any
  faulty case.
- The third relies on one statistical test per type of fault. A preliminary study found
  that such tests identified the true fault on 0 of 42 faulty runs. The work was paused.

## 5.4 Fast purpose-built detectors (P3) and the test on real data

Since general methods failed, a separate small detector was built for each kind of
fault, designed around the particular mark that fault leaves in the data.

**On simulated plants, on runs never used in development:**

- 654 faults named correctly and 10 wrongly: 98.5 % correct;
- 1 of 640 healthy runs wrongly given a fault;
- under one second per run;
- but an answer on only 16 to 29 % of faulty runs.

**On real data.** Known faults were injected into the Muscatine record and into records
from four small farm digesters. With thresholds set from the plant's own history, the
detectors flagged 23 % of untouched periods, against a limit of 5 %, and 59 % of their
named faults were right, against a target of 95 %. With thresholds set from simulation
alone, they flagged every period. The detectors do not yet carry over to real plants.

# 6. What has been learned

1. **The central obstacle is the normal mismatch.** After fitting, a model still differs
   from a healthy simulated plant by 5 to 19 times the sensor noise. Every method tested
   fails at the same point: telling this background from a fault.
2. **How the work is organised matters less than detection.** A script, one agent and a
   team of agents fail in the same place.
3. **Some faults cannot be found by any method** from the available measurements. A
   sound method must recognise this and abstain.
4. **Accuracy is achievable when a method is allowed to stay silent**, as the fast
   detectors show.
5. **Methods built on simulated plants do not automatically work on real ones.** This is
   now the main open question of the project.
6. **The literature does not contain a tested answer** to the question the project asks.

# 7. Difficulties encountered

| Difficulty | What was done |
|---|---|
| Open data for farm digesters does not exist | That plant type was built from published summary figures and is reported separately |
| Early in the project, three components were each built twice by separate working sessions | A rule was introduced that a component starts only on explicit instruction; no repeat since |
| Reviews found ways for a method to read the hidden answers | The hidden data was moved to a separate location and a sandbox was built |
| Computing time, not the number of simulations, proved to be the binding limit | Budgets were reset from measured costs |
| Most eligible papers for the review are behind paywalls | Version 1 was closed on the open-access evidence; the remainder is listed |
| Live trials of the agent team failed for practical reasons (account credit, restarts, a programming error) | Each was fixed; the design itself was then reviewed and found unworkable |

# 8. Outputs of this period

- **Design document**, version 0.3.
- **The benchmark**, in a version-controlled repository: simulator, scenarios, tools,
  sandbox, scoring program, and 978 automatic test functions.
- **A log of every decision**, with its date, reason and the alternatives rejected.
- **Technical reports** on the realism check, the script's baseline, the two checks on
  the bench, the audit of the AI agent, the fast detectors and the real-data test.
- **A full project report** (66 pages) explaining the work for a new reader.
- **The systematic review, version 1**, with its protocol, search log, screening
  decisions and data extracted from 163 studies.
- **A draft manuscript of the review** (about 7,000 words, 4 figures, 3 tables).

# 9. Plan for the next period

**Systematic review.**

1. Obtain and read the paywalled papers.
2. Have a person check a sample of the screening and extraction decisions.
3. Run the Web of Science search.
4. Produce version 2 and complete the manuscript for submission.

**Transfer to real plants.**

5. Train a diagnosis model on a large number of invented plants with widely varied
   sizes, feeds and instruments, so that a real plant looks like one more variation.
6. Compare it with the hand-built detectors on the real records, against pass marks
   already fixed: at least 95 % of named faults correct, and at most 5 % of untouched
   periods flagged.
7. Run the final test once, on material held back for the purpose.
8. Draft the paper on the benchmark and its findings.

**Decisions needed.**

- Whether the fast detectors become a fourth registered method on the bench.
- When, and whether, to resume the team-of-agents method.
- Whether to run the full formal comparison of the script with the single agent.

# 10. Limitations to keep in view

- Every simulated plant shares one underlying model, so a method may be suited to that
  model and not to real plants in general.
- One real plant anchors two of the three simulated plants, and the third has no real
  time series behind it.
- Most results rest on one random draw per test case. Only the script has been repeated.
- The two AI methods have so far been run on ten cases or fewer.
- The real-data test covers one plant and one year.
- The review's screening and extraction have not yet been checked by a person, and most
  eligible papers are still unread.
