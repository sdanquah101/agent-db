---
title: "Fault diagnosis and model calibration of anaerobic digesters from plant data: a systematic review with a scoping review of transferable methods"
author: "[Authors and affiliations to be added]"
date: "Draft of 15 December 2026 (review version 2)"
---

# Abstract

**Background.** Dynamic process models are used more and more to run anaerobic digesters.
When such a model stops matching its plant, there are five possible causes:

- a sensor reports a wrong value;
- the feed is not what the model was told;
- the state of the reactor has drifted;
- a kinetic parameter has changed;
- the structure of the model is wrong.

Only the fourth cause is cured by recalibrating kinetics. Detecting and diagnosing faults
and calibrating models are usually studied in separate literatures. This review asks how
each has been done, on what data and with what tests, and whether any study links the
two.

**Methods.** This is a systematic review with a scoping arm. It followed a protocol made
public before the search and is reported to PRISMA 2020, PRISMA-S and PRISMA-ScR.

- **Searches.** OpenAlex, Scopus, PubMed and arXiv were searched on 8 December 2026. The
  reference lists of the included studies, and the works citing them, were then searched.
- **Screening, extraction and appraisal.** An AI system did these in two independent passes
  at every stage, under written instructions. Disagreements at full text were settled by a
  third pass. A random sample of exclusions was audited.
- **Full texts.** These came from open sources, and from the Consensus service.
- **Appraisal checklist.** Adapted from PROBAST and QUADAS-2.
- **Synthesis.** Narrative, with evidence maps.

Version 2 adds the following to version 1:

- abstracts found later for records first screened on their title alone;
- a second sweep for open full texts;
- extraction of all studies whose texts could be obtained;
- a whole-text re-screen of doubtful inclusions.

**Results.** The flow of records was as follows:

- The database searches returned 13,224 records. After duplicates and non-research
  records were removed, 7,157 were screened.
- Citation searching added 5,232 records.
- Of the 2,505 reports sought, 525 were assessed in full and 1,980 could not be retrieved.
- 266 studies (268 reports) were included: 242 in the core review and 24 in the scoping
  arm. 41 reports were found only by citation searching.
- Data were extracted for 234 studies. 32 reports were read only through Consensus and
  could not be extracted.

**Diagnosis (77 core studies).**

- Testing was mostly on laboratory or pilot reactors with faults induced on purpose (42),
  or in simulation (15). Six studies used faults recorded at full scale, and none injected
  known faults into full-scale data.
- Six studies considered sensor faults, and none treated a wrong model structure as a
  fault.
- 57 of the 77 methods need measurements beyond routine plant instruments.
- Four fully reported behaviour on fault-free data, seven kept test data fully separate,
  and two could decline to answer.

**Calibration (144 studies).**

- 16 studies fully examined identifiability, and 38 partly.
- 19 reported parameter uncertainty.
- 5 fully addressed uncertainty in feed composition.
- 41 tested the model on data not used for fitting.
- Eight studies did the first, second and fourth of these together.

**The link between them.** Several studies attribute a mismatch to a cause by hand before
refitting. None tests a procedure that decides between sensor, feed, state, parameter and
structure before recalibration.

**Scoping arm (23 studies with data).** Pretrained language and time-series models for
process diagnosis are new, and the results against simple baselines are mixed.

**Conclusions.** Evidence for diagnosing digester faults from routine full-scale data is
thin. The step that would separate sensor, feed and state problems from a real change in
kinetics before recalibration is missing. The field needs test data with known fault
causes, built from routine plant variables. Methods should be scored on fault-free periods
and allowed to abstain.

These conclusions rest on the openly accessible part of the literature. A post hoc
estimate suggests that the reports not retrieved contain more eligible studies than were
included.

**Keywords:** anaerobic digestion; ADM1; fault detection and diagnosis; model calibration;
identifiability; soft sensors; systematic review

**Protocol and data.** The protocol is `docs/review/protocol.md` in the project
repository. It was made public on 7 December 2026, before the search, and registered on
the Open Science Framework afterwards. Every record, decision, extraction form and script
is deposited with this review [Zenodo DOI to be added].

# 1. Introduction

## 1.1 Anaerobic digestion and its models

Anaerobic digestion is the breakdown of organic matter by microorganisms in the absence of
oxygen. It treats sewage sludge, manure, food waste, energy crops and industrial
wastewater. It produces biogas, which is mostly methane and carbon dioxide, and a
stabilised residue called digestate.

The process is a chain of steps, each carried out by different microbial groups:

1. Particulate matter disintegrates, and the large molecules it releases are hydrolysed.
2. The products are fermented to volatile fatty acids (VFA), such as acetate, propionate
   and butyrate, and to hydrogen.
3. Acids longer than acetate are oxidised to acetate and hydrogen.
4. Methanogenic archaea convert acetate and hydrogen to methane.

The steps run at different speeds and respond differently to disturbances. When the
methane-forming steps fall behind, acids accumulate. They consume the alkalinity, which
is the reactor's capacity to absorb acid. The pH then falls, and the reactor can sour and
stop producing gas. Avoiding this, and recovering from it, is much of the work of running
a digester.

Mathematical models describe these steps as differential equations: one for each
dissolved or particulate component and for each microbial group, changing over time.

- **ADM1.** The IWA Anaerobic Digestion Model No. 1 [1] is the most used. It has about two
  dozen state variables and many kinetic and stoichiometric parameters.
- **Reduced models.** AM2 [2] keeps two reactions and a handful of parameters. Reduced
  versions of ADM1 keep the chemistry that matters for a given substrate.
- **Other models.** Many studies use simpler kinetic models, or mixtures of mechanistic
  and learned parts.

Such models are used to design digesters, plan feeding and train operators. More and more,
they are also used for model-based monitoring, in which the model's prediction is compared
with what the plant measures, and as the core of so-called digital twins.

## 1.2 Why a model stops matching its plant

A model calibrated once does not stay calibrated. Over weeks and months its predictions
drift away from the plant's measurements. The usual response is to recalibrate: adjust
kinetic parameters until the predictions match again. That is the right response only if
the plant's kinetics have actually changed. A mismatch has at least five possible causes,
and each calls for a different response (Table 1).

| Cause | What has gone wrong | Example | Right response |
|---|---|---|---|
| Sensor | A measurement is wrong | A drifting pH probe or a blocked gas meter | Correct or replace the sensor; do not refit |
| Feed | The input is not what the model was told | The share of fat in the substrate has changed | Correct the description of the feed |
| State | The reactor has moved to another condition | Acids have built up after an overload | Update the model's state, not its parameters |
| Parameter | The process itself has changed | The microbial community has adapted to ammonia | Recalibrate the affected parameters |
| Structure | The model lacks a mechanism that now matters | Foaming, settling, or an inhibition not in the model | Extend or change the model |

: Table 1. Five causes of a mismatch between a digester model and its plant.

Suppose the kinetics are refitted to absorb a sensor fault, a change of feed or a change of
state. The model then fits the recent past for the wrong reason and predicts the future
badly. The new parameter values also carry false information about the biology.

So a system that keeps a digester model useful in operation must first decide which cause
it faces, and only then decide whether to recalibrate. When the data cannot tell the
causes apart, it must say so.

## 1.3 Two literatures that rarely meet

Two bodies of work bear on this decision.

The first is **process monitoring and fault diagnosis** of digesters. It covers:

- early-warning indicators, such as the ratio of VFA to alkalinity, hydrogen in the gas,
  or shifts in the microbial community;
- statistical process monitoring, which learns the normal pattern of correlation among
  measured variables and flags departures from it;
- state observers and soft sensors. An observer is a model continuously corrected by
  measurements, to estimate quantities that are not measured. A soft sensor estimates a
  hard-to-measure variable from easy-to-measure ones;
- rule-based and expert systems;
- machine learning, applied more and more.

The second is the **calibration and identification** of digestion models:

- choosing which parameters to estimate;
- estimating them from data;
- asking whether the data contain enough information to pin them down. This is the
  question of identifiability, distinct from sensitivity: a parameter can strongly affect
  the output and still not be identifiable when other parameters compensate for it;
- quantifying the uncertainty that remains;
- testing the calibrated model on data not used to fit it.

Reviews exist of digester monitoring, of digestion modelling and of machine learning for
digestion. As far as we know, none is a systematic review with a protocol made public in
advance, and none asks whether the two literatures are connected: does any method decide
what kind of mismatch it faces before it recalibrates, and test that decision?

## 1.4 Aims and questions

Four questions concern anaerobic digestion:

- **Q1.** Which methods have been used to detect and diagnose faults and abnormal
  conditions? Which kinds of cause (sensor, feed, state, parameter, structure) do they tell
  apart?
- **Q2.** What data do these methods need, and how were they tested?
  - Data needed: which variables, how often sampled, how long the record is, and what
    instruments beyond those a working plant routinely has.
  - Testing: on simulated, laboratory, pilot or full-scale data; with real faults whose
    cause was recorded, or with injected ones; what false-alarm rate on fault-free data;
    and whether the method can decline to answer.
- **Q3.** How are dynamic models calibrated and recalibrated against plant data? Which
  parameters are estimated, by what method, and how are identifiability, uncertainty and
  uncertain feed composition handled? What test is made on data not used for fitting, and
  what triggers a recalibration?
- **Q4.** Which studies connect diagnosis and calibration, by deciding whether a mismatch
  is a sensor, feed or parameter problem before refitting? Which test a method on a plant
  other than the one it was developed on? Which publish their data or code?

The fifth is a scoping question about neighbouring fields:

- **Q5.** In wastewater treatment and the process industries, which approaches to fault
  diagnosis or calibration fall into any of three groups?
  - (a) Trained wholly or partly on simulated data and tested on real data.
  - (b) Built on a pretrained general-purpose model, such as a large language model.
  - (c) Tested across plants.

  And what evidence do they give that the approach transfers?

Version 1 of this review was closed on 10 December 2026 on the evidence then readable: 163
included reports. This is version 2. It adds the following:

- screening on abstracts found later for records first screened on their title alone;
- a second sweep for open full texts;
- extraction of every included study whose text could be obtained;
- a whole-text re-screen of inclusions that extraction had put in doubt.

It also corrects the flow diagram of version 1 in two places (Section 2.14).

# 2. Methods

This section describes what was done, in the order it was done. It also says where the
practice departed from the protocol. Every file named is in the deposited package (Section
2.15), under `docs/review/`.

## 2.1 Protocol, registration, reporting and amendments

**Protocol and registration.**

- The protocol (version 1.0, `protocol.md`) was written on 7 December 2026 to PRISMA-P
  [6]. Its section 16 maps the PRISMA-P items.
- It was pushed to the project's public repository at 23:37 UTC on 7 December, before the
  formal search.
- The lead author began a registration on the Open Science Framework on 7–8 December. It
  could not be completed with the protocol attached before the search, so the review is
  not described as prospectively registered (amendment A1).

**Reporting.** The review is reported to PRISMA 2020 [3] and PRISMA-S [4], and to
PRISMA-ScR [5] for the scoping arm. The completed checklists are in the deposited package.

**Amendments.** Fourteen amendments, A1 to A14, were made during the review. Each is dated
and justified in section 15 of the protocol, and Table 2 summarises them. Each was made
at the lead author's word before the step it governs. None changed an eligibility
criterion. A5 clarified three boundaries of the criteria after the calibration round; the
rest concern sources, procedures and timing.

| No. | Date | What changed |
|---|---|---|
| A1 | 8 Dec | Registration completed after the search began; the protocol was made public before it |
| A2 | 8 Dec | Scopus searched by script through its Search API, not exported by hand; search C sent as three parts |
| A3 | 8 Dec | Trial runs before the formal search disclosed; no trial record screened |
| A4 | 8 Dec | 85 records that are not research reports (data sets, errata and the like) set aside before screening |
| A5 | 8 Dec | Three clarifications after the calibration round (what a fault is; analytical calibration against monitoring; E1 on a title) |
| A6 | 8 Dec | 1,890 records without an abstract screened on title alone; audit drawn separately for them |
| A7 | 9 Dec | Full-text screening started with the texts in hand; audit records screened blind among them; three working rules |
| A8 | 9 Dec | Full texts read in place through the Consensus service |
| A9 | 9 Dec | Version 1 closed on the evidence obtainable on 9 December; Web of Science not searched; two-pass extraction |
| A10 | 14 Dec | Records that went forward on title alone screened again when an abstract was found (800 of 1,320) |
| A11 | 14 Dec | Second sweep of open sources for full texts; third full-text round on the 131 copies found |
| A12 | 14 Dec | Extraction of the round-3 studies; rules for theses, reports and linked reports |
| A13 | 15 Dec | Whole-text re-screen of 20 inclusions that extraction doubted, with 10 controls |
| A14 | 15 Dec | Free copies sought for the 49 studies included through Consensus; 17 found and extracted |

: Table 2. Amendments to the protocol (all 2026). The full text of each, with its reason, is in section 15 of the protocol.

## 2.2 Who did what

**The lead author:**

- set the question;
- approved the protocol and every amendment;
- made every ruling that the protocol reserves to a person, and each decision to go on to
  a further stage;
- provided the access used for Scopus and for the Consensus service;
- is responsible for the review.

**The AI system.** Under section 13 of the protocol, an AI system (Claude, a large
language model made by Anthropic; version [to be stated at submission]) carried out the
following steps, working to written instructions that restate the protocol:

- searching the open sources and Scopus;
- merging the records;
- screening;
- retrieving open copies;
- extracting data;
- appraising the studies;
- writing the analysis scripts;
- drafting this report.

Each screening, extraction or appraisal step was run as separate, independent sessions of
the system, called *passes*. A pass worked on a batch of records and could not see what
any other pass had decided.

[Authors: if the lead author screened, extracted or checked decisions independently,
state here how many, at which stage and with what agreement. The repository does not yet
hold such decisions; see Section 2.9.6.]

**What agreement between passes means.** Two passes of one model are not two independent
reviewers. Their errors are correlated, so agreement between them measures consistency,
not correctness. The checks on correctness are the known-paper check, the audit of
exclusions and the controls of the whole-text re-screen (Sections 2.7.1, 2.7.6 and 2.7.5).

## 2.3 Eligibility criteria

**Core review.** A study was included if it met all four inclusion criteria:

- **I1 Process.** Anaerobic digestion for biogas or for waste or wastewater treatment, at
  any scale (laboratory, pilot or full). Continuous, semi-continuous or fed-batch
  operation, real or simulated.
- **I2 Task.** At least one of two tasks:
  - **(a) Diagnosis.** Detecting, isolating or diagnosing a fault, anomaly, instability
    or sensor error. This includes early-warning indicators, and soft sensors and state
    estimators when they are used for, or evaluated on, monitoring or diagnosis.
  - **(b) Calibration.** Calibrating, identifying or recalibrating a dynamic mechanistic
    or hybrid model of the process against time-series data. This includes
    identifiability and uncertainty analysis of such a calibration, and data
    assimilation.
- **I3 Evidence.** Primary research reporting a method and a result obtained with data,
  measured or simulated.
- **I4 Form.** A journal article, full conference paper, preprint or doctoral thesis, in
  English, with a full text.

A study was excluded if any of ten exclusion criteria applied. They were applied in order,
and the first that applied was recorded:

- **E1** not anaerobic digestion;
- **E2** anaerobic digestion, but neither task;
- **E3** prediction only: a model that forecasts gas or an effluent quantity, with no
  monitoring, diagnosis or calibration question;
- **E4** curve fitting to batch assays only, such as first-order, Gompertz or Cone fits to
  cumulative gas. Estimating the parameters of a dynamic mechanistic model from batch
  experiments was included;
- **E5** instrument work only;
- **E6** no data;
- **E7** a review, a chapter without original results, a patent, or an abstract only;
- **E8** not in English;
- **E9** full text not obtained;
- **E10** a duplicate report.

Simulation-only studies were included and flagged. How much of the evidence rests on
simulation is one of the findings (Q2). There was no date limit.

**Clarifications and working rules.** After the calibration round, three clarifications
were added (A5):

1. A fault is a fault of the digestion process or of its measurements. Hygiene, safety
   and leak surveys are E2.
2. A study that shows an instrument can measure a concentration is E5, unless the
   measurement is used in the study to detect a disturbance or to calibrate a process
   model.
3. E1 may be applied on a title alone only when the title names another process.

At full text, three working rules applied (A7):

1. There is no "unclear" decision. A paper that cannot be decided from a readable text is
   included, with a note.
2. E9 covers a text that is not the record's paper, or that cannot be read.
3. I2(b) requires parameters or states of a dynamic model to be estimated against
   time-series data.

In the third round (A11), three more rules applied:

1. A whole volume was screened on the one paper in scope, cut out of the volume.
2. A copy that is a different work (for example a master's dissertation of the same title
   in place of the article) is E9, and the record stays on the list of reports to obtain.
3. A preprint of the record's paper is accepted as the paper.

**Scoping arm.** A study was included under four conditions:

- **S1** The process is a wastewater, bioprocess or process-industry plant.
- **S2** The task is fault detection or diagnosis, soft sensing for monitoring, or model
  calibration.
- **S3** At least one of the following holds:
  - it was trained wholly or partly on simulated data and tested on real plant data;
  - it is built on a pretrained general-purpose or foundation model;
  - it was tested on a plant other than the one used to develop it.
- **S4** Primary research with a result, in English, with a full text.

Exclusions in the arm are coded X1 to X5, which mirror S1 to S4, with X5 for reviews.
Digestion studies that meet the core criteria belong to the core. Arm studies are reported
separately and never counted with the core.

## 2.4 Information sources

| Source | Interface | Date (UTC) | Records |
|---|---|---|---|
| OpenAlex [7] | public API, title and abstract | 8 Dec 2026, 00:33 | 6,431 |
| Scopus | Search API with the lead author's key (A2), title, abstract and author keywords | 8 Dec 2026, 00:34–00:40 | 5,523 |
| PubMed | E-utilities, title and abstract | 8 Dec 2026, 00:33–00:37 | 1,211 |
| arXiv | public API, all fields | 8 Dec 2026, 00:33 | 59 |
| Citation searching | OpenAlex references and citing works | 9 Dec 2026 | 5,232 |

: Table 3. Information sources. Record counts are summed over the four searches of each source and are taken from `search/search_log.csv`.

Two runs failed and were repeated within minutes: the PubMed core search (a broken
transfer) and the second Scopus part of the core search (a closed connection). Both
failures and both reruns are in the log.

**Departures from the planned sources.**

- **Web of Science.** The protocol planned an export by the lead author. None was run (A9).
- **Consensus.** The protocol listed Consensus as a supplementary search. It was not used
  to search. It was used only to read full texts (A8).

There was no grey literature beyond preprints and theses, and authors were not contacted.

## 2.5 Search strategy

The core search (C) joined three concept blocks as A AND (B1 OR B2 OR B3):

- **A, the process:** for example "anaerobic digest\*", "biogas plant\*", "ADM1", UASB.
- **B1, diagnosis:** for example "fault detect\*", "sensor fault\*", "early warning",
  "process monitoring", "soft sensor\*", "state estimat\*", observer\*.
- **B2, calibration:** for example calibrat\*, "parameter estimat\*", identifiab\*,
  "uncertainty quantif\*", bayesian, "Kalman filter\*", "digital twin\*".
- **B3, learned models:** "machine learning", "deep learning", "neural network\*",
  "artificial intelligence", "data-driven".

Three searches served the scoping arm:

- **M1:** wastewater AND fault detection.
- **M2:** process AND foundation model AND diagnosis or calibration, from 2017.
- **M3:** process AND simulation-to-real or transfer AND diagnosis or calibration.

**Fields and limits.** Titles, abstracts and author keywords were searched. Keywords
assigned by the databases were not, because they attach words such as "calibration" to
papers that are not about it. Results were limited to English, and to articles, conference
papers, reviews and preprints. Reviews were retrieved for citation searching only.

**Scopus.** Search C is longer than the Scopus interface accepts, so it was sent as three
parts: A AND B1, A AND B2 and A AND B3. The script checked that the parts rebuilt the
written-out string before sending anything (A2).

**Where the strings are.** The full strings in each source's syntax are in
`search/README.md` and Appendix A, and the exact string sent in each run is in the search
log.

**Pilot and trial runs.**

- **Pilot.** On 7 December the strings were piloted on OpenAlex only. They were checked
  against 21 known papers, and no record was screened.
- **Trial runs.** At 00:08 UTC on 8 December a trial run of the open sources was made, and
  access tests were made on Scopus. The trial was incomplete on OpenAlex and was discarded.
  No trial record was screened (A3).

## 2.6 Records, duplicates and abstracts

**Merging and duplicates.**

- Records from the four sources were merged by DOI, then by normalised title and year
  (`merge_records.py`). Near matches were listed for checking.
- The merge left 7,242 records from 13,224 (5,982 duplicates).
- 85 records that their source classed as data sets, errata, peer reviews, front matter
  and the like were set aside before screening (A4).

**Abstracts.** Scopus returns no abstracts at the API level used, so abstracts were taken
from OpenAlex, PubMed and Crossref by DOI. 1,890 records still had no abstract and were
screened on their title alone (A6).

After version 1, abstracts were sought again for every record that had gone forward on
its title alone and had never been read in full (A10; `fetch_abstracts_more.py`):

- **Sources tried, in order:** Europe PMC, OpenAlex, Crossref, Semantic Scholar, OpenAIRE
  and the publisher's page, by the record's DOI or OpenAlex identifier.
- **Result:** 800 abstracts were found for 1,320 records.
- **Check:** each abstract was compared word by word with its record's title, and the 21
  weakest matches were read.

Abstracts and full texts are not stored in the repository or the deposit, under the
publishers' terms. Only identifiers, decisions and reasons are.

## 2.7 Selection process

### 2.7.1 Title and abstract (stage 1)

**How each record was screened.**

- Every record was screened twice, by two independent passes.
- Each pass gave one of three decisions: include, exclude (with the criterion), or
  unclear, each with a one-sentence reason.
- **The two passes differed.** Pass 1 used `instructions_pass1.md`. Pass 2 used
  `instructions_pass2.md`, which presents the criteria in a different order and tells the
  screener to argue for inclusion when in doubt.
- **Batches.** Records were screened in batches of 71 to 75, in a fixed random order
  (`order.csv`).
- **Checks on the files.** Every decision file was checked to hold each record of its
  batch exactly once, with an allowed decision and a reason.

**The decision rule.** A record was excluded only when both passes excluded it. Any other
pair of decisions sent it forward. At this stage a remaining doubt means include
(protocol 8.1), so no adjudicating pass was needed.

**Calibration round.** Before the rest, the first 150 records of the fixed order were
screened, mixed with the 21 known papers. The disagreements were read, and the three
clarifications of A5 were written from them (`calibration_report.md`).

**Known-paper check.** All 16 known research articles had to go forward in both passes,
and the 5 known reviews had to be set aside under E7 and nothing else. Any other outcome
would have stopped screening.

**Records with no abstract.** The 1,890 records with no abstract were screened in 13
batches by the same two-pass procedure. Each pass was told that the batch had no
abstracts. A record could be excluded on its title only when the title alone met a
criterion (protocol 7.3).

**Abstracts found later (A10).** The 800 records whose abstract was found later were
screened again by the same procedure and instructions, in 12 batches.

- **Who screened which batch.** Each of 12 screeners did pass 1 on one batch and pass 2 on
  another, so no screener saw a batch twice.
- **Which records.**
  - 361 database records that had gone forward on their title alone;
  - 26 audit records that had been excluded on their title alone;
  - 413 citation-search records that had gone forward on their title alone.
- **Decision rule.** A record both passes excluded was excluded at title and abstract.
  Any other pair left it going forward. An audit record whose exclusion the abstract did
  not confirm went forward.

### 2.7.2 Full texts: where they came from

The protocol's routes were, in order:

1. an open copy located through OpenAlex;
2. the publisher's open page;
3. a preprint or repository copy;
4. a PDF supplied by the lead author.

The lead author had no access to most paywalled papers, so the review used the following
routes. No access control was circumvented.

- **Round 1 (9 December).** Open copies located through OpenAlex, Semantic Scholar,
  Europe PMC and arXiv (`fulltext/fetch_fulltexts.py`): 384 texts.
- **Consensus (A8, 9 December).**
  - **Which records.** The 2,079 records still without a text.
  - **How the texts were read.** The screeners asked the Consensus service, on the lead
    author's account, for the paper's full text. Consensus supplies open copies that it
    holds. Each text was read in place and not stored, so the second pass re-read it from
    the same source.
  - **How it ended.** The round was stopped at a fixed time (A9). By then 81 papers had
    been read: 63 by both passes and 18 by one. 579 records had been found unavailable,
    and 1,419 had not been reached.
- **Citation search (9 December).** Open copies for 27 of the 92 citation-search records
  that at least one pass had judged includable.
- **Round 3 (A11, 14 December).** A second sweep of open sources for every report still
  sought (`fulltext/fetch_fulltexts_more.py`).
  - **Sources:** OpenAlex locations, Semantic Scholar, Europe PMC, Crossref full-text
    links, OpenAIRE, HAL and the PDF link on the publisher's page. No key or personal
    identifier was sent.
  - **What it found:** 185 copies. 53 belonged to records that A10 had just excluded, and
    1 was a scan with no text. The other 131 were screened.
- **Consensus inclusions (A14, 15 December).** The 49 studies included through Consensus
  had no stored text. The same sources were run on them, and 17 copies were found.

### 2.7.3 Full text (stage 2)

**How each text was screened.**

- Each text was read by two independent passes, under `instructions_stage2_pass1.md` and
  `instructions_stage2_pass2.md`, in batches of up to six papers.
- Each pass decided include or exclude. An exclusion gave the first criterion that
  applied, in the order E1 to E10 (or X1 to X5), and a reason.
- Each disagreement was settled by a third, adjudicating pass. It saw both reasons and had
  to name the criterion it applied (A7).

**Texts were cut at 100,000 characters for screening.** This affected 25 of the 131 texts
of round 3, mostly theses and reports. Extraction later read the whole text (Section
2.10).

**The Consensus round.**

- The 6 disagreements among the 63 papers read by both passes were not adjudicated before
  the round was closed. The 18 papers read by one pass were not completed.
- These 24 reports are counted as *read, assessment not completed*. Seven of them later
  had an open copy screened in round 3, which settled them.

**Audit records.** In round 1 and round 3, records of the audit sample (Section 2.7.6)
were mixed in among the others, in a fixed random order and unmarked. The screeners
therefore applied the same criteria to them without knowing they had been excluded before
(A7).

### 2.7.4 Records and reports in the flow diagram

The flow counts are computed by a script (`report/flow_v2.py`) from the decision files of
every stage, and none is typed by hand (protocol 7.5).

- **How a record's outcome is fixed.** The script follows each record through the stages
  in the order they ran, and keeps the last decision made on it. An exclusion on a
  whole-text re-screen (Section 2.7.5) overrides an earlier inclusion.
- **Not retrieved.** A report for which no stage reached an include-or-exclude decision is
  reported as not retrieved. The script says why: no copy obtained; read, but assessment
  not completed; or the copy was unusable or a different work.
- **Audit records** are reported apart from the flow.

The script also writes the list of included reports, the list of reports not retrieved,
and the outcome of every audit record.

### 2.7.5 Whole-text re-screen of doubtful inclusions (A13)

**Why.** When the round-3 studies were extracted, both extraction passes read the whole
text. For 20 of the 54 core inclusions, both doubted that the study met I2: they found no
diagnostic method and no calibration in the protocol's sense. The screening passes had
read at most the first 100,000 characters.

**How.** The 20 were screened again by the stage 2 procedure on the whole text, a thesis
or report being judged on its relevant part.

**The control.** Ten other core inclusions of the same round were mixed in unmarked. If
the passes excluded these too, the re-screen would be harsher than the first screening
rather than better informed.

**What happened to the forms.** A study excluded on re-screening left the review. Its
extraction form was kept and marked excluded.

### 2.7.6 Audit of exclusions at title and abstract

**The sample.** A random 5 % of the stage 1 exclusions was drawn, separately for the two
kinds of evidence (A6):

- 190 of the 3,781 records excluded with an abstract;
- 59 of the 1,167 records excluded on their title alone.

**How it was read.** Each audit record was screened on its full text, where an open copy
could be obtained, blind among the other texts (A7). Audit records excluded on their
title alone whose abstract was found later were also screened on that abstract (A10).

**How it is reported.** As the share of audited exclusions found to be eligible, with a
95 % Wilson score interval [9]. This interval behaves well with small counts and
proportions near zero.

### 2.7.7 Citation searching

**Which studies were searched.** Citation searching ran once, on 9 December, through
OpenAlex (`citation/citation_search.py`). It covered the 131 studies included in round 1
that had a DOI: their reference lists (backward searching) and the works citing them
(forward searching). Works already among the records were removed. The protocol also
names the reference lists of the retrieved reviews. These were not searched (Section
2.13).

**Arm.** Every citation-search record was screened against the core criteria. A
non-digestion record that might meet the scoping arm was flagged, not added to the arm.

**Screening on title and abstract.** The 5,232 new records were screened by the same
two-pass procedure (`citation/task_citscreen.md`). One record was screened by one pass
only. Citation-search records that went forward on their title alone were screened again
when an abstract was found (A10).

**Full texts.** Open copies were sought first for the 92 records that at least one pass
judged includable, and found for 27. These were screened by two passes with
adjudication. The rest were sought in the second sweep (round 3).

**Studies included later.** Citation searching was not repeated for the studies included
after round 1, so their references and citing works are not covered (Section 4.6).

### 2.7.8 Agreement between passes

**What is reported.** For each stage: raw agreement between the two passes and Cohen's
kappa [8]. Kappa is agreement beyond what chance would give; 0 means chance level and 1
means perfect agreement.

**The two versions of agreement at stage 1.**

- On the three decisions (include, unclear, exclude).
- On the decision that matters: going forward against being excluded.

## 2.8 Unit of inclusion: reports and studies

The protocol includes studies and lists their reports (E10). Two studies in this review
have two reports each:

- a doctoral thesis and the journal article drawn from its digester example
  ([S144], [S145]);
- a preprint and the published article of one scoping-arm study ([S252],
  [S222]).

Both reports of each pair are kept and listed. Each study is counted once, under the
published article. Other theses that stand for an article not among the records are
listed in `extraction/round3/linked_reports.csv`.

## 2.9 Data collection

### 2.9.1 The form

One form per study was filled from the full text (protocol section 10;
`extraction/instructions_extraction.md`). The form recorded the following, with numbers
in their reported units:

- **Identity:** the country of the plant or laboratory, and funding and competing
  interests as stated.
- **Process:** scale (laboratory, pilot, full, simulation only, or mixed), reactor volume
  and type, temperature regime, substrate, and mode of operation.
- **Data:**
  - measured or simulated, and which simulator;
  - the variables used, the sampling interval, the record length, and the number of
    reactors or plants;
  - which variables go beyond routine full-scale instrumentation. We counted as routine:
    flows; pH; temperature; biogas flow and composition; level; and occasional laboratory
    analyses of chemical oxygen demand (COD), solids, VFA and alkalinity;
  - whether data and code are openly available.
- **Diagnosis:**
  - the task (detect, isolate, diagnose or estimate);
  - the causes considered, mapped to sensor, feed, state, parameter or structure;
  - how the true cause of each fault was known: a recorded real event, a deliberately
    induced fault, faults injected into real data, or simulation;
  - the method family and method;
  - the training and test data, and how they were separated;
  - the reported metrics, the behaviour on fault-free data, whether the method can
    abstain, and the comparison methods.
- **Calibration:**
  - the model, the parameters estimated and how they were chosen, and the estimation
    method;
  - any identifiability analysis;
  - how the feed composition and the initial state were handled;
  - the uncertainty reported, the fit and validation metrics, and whether the model was
    tested on data not used for fitting;
  - whether and when the model was recalibrated.
- **Link (Q4):** any step that attributes a mismatch to a cause before refitting, and any
  test on a second plant.
- **Limits:** the authors' stated limitations, and whether any negative result is
  reported.
- **Scoping arm:** approach, domain, source of training data, kind of transfer tested,
  and result.

### 2.9.2 Two passes

- **Filling.** A first pass filled the form from the full text.
- **Checking.** A second, independent pass checked every field against the full text. It
  corrected fields where needed and recorded each correction, with the old value, the new
  value and the reason, in the form's `corrections` list. It could also keep a field and
  mark it as unsure.
- **No third pass.** The protocol planned to settle disagreements by quoting the passage.
  Under A9 the checking pass's version stands, and the correction record shows every
  change.
- **Validation.** Every form was checked by script for its fields and allowed values.
  The combining scripts (`extraction/round3_combine.py`,
  `extraction/consensus_combine.py`) refuse to run unless every included study has one
  line from each pass.
- **Quotations.** Short quotations of 20 words or fewer were used only to support
  appraisal answers.

### 2.9.3 The three rounds of extraction

| Round | Studies | Forms | What differed |
|---|---|---|---|
| Version 1 (A9) | Included in round 1 and by citation searching | 163 | — |
| Round 3 (A12) | Included in round 3 | 59 (3 later excluded under A13) | Whole text read; thesis or report extracted on its relevant part, chapters named |
| Consensus copies (A14) | Included through Consensus, free copy found | 17 | As round 3 |

: Table 4. Rounds of extraction. The instructions and the form were the same in all three.

### 2.9.4 Studies included without extracted data

**The 32 studies.** These were included on texts read in place through Consensus, and no
free copy was found for them. They are counted as included in the flow diagram and listed
in Supplementary Table S1, but they are not in the synthesis tables. Their screening
passes recorded 24 as calibration, 7 as diagnosis and 1 as both. 16 used laboratory data
(`extraction/consensus/not_retrieved.csv`).

**Why they were not dropped.** Dropping them would misreport studies that met the
criteria as ineligible. Reading them again through Consensus needs one to three approvals
by the lead author for each paper, and remains possible for a later version.

### 2.9.5 Kind of document

The checking pass recorded the kind of document. The round-3 inclusions comprise:

- 40 journal articles or conference papers;
- 8 doctoral theses;
- 8 preprints;
- 3 technical reports.

Criterion I4 does not name technical reports, and the screening passes included the
three on their content. The lead author's ruling on them is recorded in Section 2.14.

### 2.9.6 Verification by a person

The protocol provides that the lead author receives the lists of included and excluded
studies and the audit result, and may overrule any decision.

Verification sheets were prepared for a random sample of decisions at each stage
(`verification/`): stage 1, stage 2 and extraction, with answer keys held apart. At the
date of this draft no verification has been recorded in the repository, and no decision
has been overruled.

[Authors: report the verification here when it is done: the number of decisions checked
at each stage, the agreement with the AI system's decisions, and any decision changed.]

## 2.10 Appraisal of the included studies

**The checklist.** There is no validated tool for appraising engineering studies of this
kind. A checklist written for this review was used. Its items are adapted from PROBAST
[10], for prediction-model studies, and QUADAS-2 [11], for diagnostic accuracy studies,
where they carry over (Table 5).

**How it was applied.**

- Each item was answered yes, partly, no or unclear, with the supporting passage, by the
  two-pass procedure of extraction.
- Items that do not apply, such as fault-free behaviour for a state estimator tested
  without faults, were answered "n/a" by the passes and are reported as such.
- No study was excluded on appraisal, and no summary score was computed.
- Scoping-arm studies were charted but not appraised, as is usual for scoping reviews.

| Item | Question |
|---|---|
| D1 | Is the test data separate, in time or by plant, from the data used to build or tune the method? |
| D2 | Is the true cause of each fault established independently of the method under test? |
| D3 | Is performance on fault-free data (false alarms) reported? |
| D4 | Are the faults of a realistic size and kind for a working plant, or is this argued? |
| D5 | Is the method compared with a simpler baseline on the same data? |
| D6 | Is variability reported (repeated runs, several events, intervals)? |
| D7 | Could the result be reproduced from the data, code or description given? |
| C1 | Is the identifiability of the estimated parameters examined? |
| C2 | Is the model tested on data not used for fitting? |
| C3 | Is parameter uncertainty reported? |
| C4 | Is the uncertainty of the feed characterisation addressed? |
| C5 | Are measurement errors, units and reference conditions stated? |
| C6 | Is the fitted model compared with the uncalibrated or default model? |
| C7 | Could the result be reproduced from the data, code or description given? |

: Table 5. Appraisal items for diagnosis studies (D1 to D7) and calibration studies (C1 to C7).

## 2.11 Synthesis methods

**What is synthesised.** Synthesis was narrative, organised by question and supported by
tables. A meta-analysis was not planned, because the studies use different plants, faults
and metrics. No benchmark had five or more studies reporting the same metric, so the
protocol's side-by-side table of metrics was not needed.

Every table and figure is generated from the checked extraction forms by scripts:

- `synthesis/synthesise_v2.py` for the tables;
- `paper/make_figures_v2.py` for the figures.

The scripts use the classification rules of version 1 unchanged, so the two versions can
be compared. The rules are as follows.

**Level of test of a diagnosis study.** This is the protocol's four levels, plus one for
the rest:

1. Simulated only.
2. Laboratory or pilot, with faults induced on purpose (or recorded at that scale).
3. Full scale, with known faults injected into the data.
4. Full scale, with recorded real faults.
5. Other or unclear.

It is decided from the extracted fields "how the true cause was known" and "scale".

**Causes.** The five classes, read from the extracted field "causes considered". A study
counts once for each cause it names.

**Model class of a calibration study.** "ADM1" when the extracted model starts with ADM1.
"Reduced or modified ADM1" when it names ADM1 otherwise. Then AM2, and "other".

**Free-text groupings are approximate.** Variables used, parameters estimated, estimation
methods and feed handling were grouped by keyword. A study counts in every group whose
keywords it names, and the keywords are listed in the script. These counts are reported
as approximate. Where a keyword misclassifies a study we know of, the text says so.

**Planned comparisons (protocol 12).**

- Simulated-only against real-data diagnosis studies.
- Routine variables only against extra measurements.
- Calibration practice by scale.
- Studies before against from 2015.

**Added in version 2.**

- A comparison of the studies added in version 2 with those of version 1, to show whether
  the larger set changes the picture.
- A post hoc estimate of how many eligible reports the reports not retrieved may contain
  (Section 3.2). This estimate was not planned in the protocol and is reported as post
  hoc.

**Confidence in the findings.** GRADE does not fit studies of this kind. For each main
statement, Table 12 gives the number of studies it rests on, the level of test, and the
relevant appraisal answers, as the protocol requires.

**Reporting bias.** We report the share of studies that report any negative result. The
absence of reported failures is not read as evidence of success.

## 2.12 Software

**For the review:**

- Python 3.11 scripts that use only the standard library;
- matplotlib for the figures;
- pdftotext for text extraction.

**For the manuscript:** pandoc.

The scripts that orchestrated the passes are kept in `docs/review/screening/` and
`docs/review/extraction/`.

## 2.13 Data items not collected, and planned analyses not done

These were planned in the protocol but not collected or done:

- **Record length** of the data was extracted (it is in the forms) but is not summarised
  in this version.
- **Counts over time by method family** are reported for diagnosis against calibration
  only. The families are too many, and the counts too small, to cross with time.
- **Reference lists of the retrieved reviews** (protocol 8.4) were not searched.
- **Citation searching of the studies included after round 1** was not done. These are
  the 49 included through Consensus and the 56 of round 3.

## 2.14 Corrections to version 1, and the lead author's rulings

**Two corrections to the flow diagram of version 1.**

1. **The audit records are reported apart.** Version 1 counted the 249 audit records
   among the reports sought (2,458). Version 2 reports the 2,063 database reports and 442
   citation reports sought, and the audit beside the flow. This follows PRISMA 2020,
   which counts only records sent forward.
2. **Two copies supplied by Consensus are now "not retrieved".** One copy was a different
   paper, and the other was the abstract only. Version 1 counted them as excluded under
   E9. Version 2 counts them as not retrieved, in line with working rule 2 of A11.

**Rulings that the protocol reserves to the lead author.** These are recorded in Table 6.

| Question | Ruling | Effect |
|---|---|---|
| Three included technical reports (I4 names no reports) | [Lead author's ruling to be recorded; counted as included in this draft] | [S132], [S103], [S136] |
| Thesis [S140] included on its whole text, while the article it is built on was excluded under E5 in round 1 | [Ruling to be recorded; counted as included in this draft] | One study |
| The 32 studies read through Consensus with no free copy | [Ruling to be recorded; reported as included, data not extracted, in this draft] | 32 reports |

: Table 6. Decisions reserved to the lead author. Until they are recorded, this draft follows the treatment shown.

## 2.15 Availability

The deposit holds every file that this review produced:

- the protocol;
- the search strings and log;
- the record list with identifiers;
- every screening decision of every pass, with its reason;
- the adjudications;
- the audit;
- the extraction forms with their correction records, and the appraisal answers;
- the analysis scripts, the flow counts, the figures and the PRISMA checklists.

It is available from the project repository (`docs/review/`) and as a Zenodo deposit
[DOI to be added]. Abstracts and full texts are not redistributed.


# 3. Results

## 3.1 Study selection

Figure 1 shows the flow of records and reports. All of its counts come from
`report/v2/flow_counts.csv`.

![Figure 1. PRISMA 2020 flow diagram, version 2. Counts are computed from the decision files by `report/flow_v2.py`. Exclusion codes are defined in Section 2.3.](figures_v2/fig1_prisma.png){width=100%}

### Title and abstract

**Database searches.**

- The searches returned 13,224 records. Removing 5,982 duplicates left 7,242. Setting
  aside 85 that were not research reports left 7,157 to screen, 1,890 of them on title
  alone.
- At first screening 4,948 were excluded and 2,209 went forward.
- Abstracts were found later for 387 records (A10):
  - 361 had gone forward on their title alone. 146 of these were excluded on the
    abstract.
  - 26 were audit records excluded on their title alone. 24 were excluded again on the
    abstract and 2 went forward.
- In all, 5,092 records were excluded at title and abstract, and 2,063 reports were sought
  from the database searches. The 2 audit records that went forward are counted with the
  audit.

**Exclusion reasons at first screening, core review.** Taken from the records screened
with an abstract and those screened on title alone:

| Criterion | Records |
|---|---|
| E2: digestion, but neither task | 2,364 |
| E1: not anaerobic digestion | 986 |
| E3: prediction only | 389 |
| E7: review or similar | 303 |
| E5: instrument work only | 215 |
| E4: batch curve fitting only | 98 |

The **389 prediction-only studies** (E3) are reported as a group, as the protocol
requires, because they are often presented as monitoring.

**Exclusions in the scoping arm:**

| Criterion | Records |
|---|---|
| X3: no simulation-to-real, pretrained or cross-plant element | 340 |
| X5: review | 85 |
| X1: not a wastewater, bioprocess or process-industry plant | 73 |

**Citation searching.**

- Backward searching found 3,709 new records and forward searching 1,523: 5,232 in all.
- 4,501 were excluded at title and abstract. 731 went forward, 588 of them by backward
  and 143 by forward searching.
- Abstracts found later excluded 289 of the 413 citation records that had gone forward on
  their title alone. This left 442 reports sought.

### Full text

**Readings.** 623 full-text readings were made, of 612 distinct reports:

- 384 open copies in round 1;
- 81 papers read through Consensus;
- 27 citation-search open copies;
- 131 copies found by the second sweep in round 3.

Eleven reports were read twice: their first copy was unusable, or their Consensus reading
was incomplete, and a later copy settled them.

**Assessed and decided.** 525 reports were assessed for eligibility and decided:

- 443 database reports: 227 included, 216 excluded;
- 82 citation reports: 41 included, 41 excluded.

**Full-text exclusions, database reports (216):**

| Criterion | Reports |
|---|---|
| E2 | 101 |
| X3 | 45 |
| E3 | 15 |
| E4 | 13 |
| E5 | 9 |
| X1 | 9 |
| E1 | 8 |
| E6, E7, X2 | 4 each |
| E8 | 3 |
| X4 | 1 |

**Full-text exclusions, citation reports (41):**

| Criterion | Reports |
|---|---|
| E2 | 22 |
| E1 | 8 |
| E3 | 6 |
| E4 | 4 |
| E5 | 1 |

Excluded reports, each with its reason, are listed in the deposit.

**Reports not retrieved: 1,980.** 1,620 from the database searches and 360 from citation
searching:

- **No copy obtained:** 1,957.
- **Read through Consensus, assessment not completed:** 17 (one pass only, or passes
  disagreeing without adjudication).
- **Copy unusable or a different work:** 6. These are a different paper, an abstract
  only, master's dissertations, and an earlier conference paper in place of the article.

The list, with DOIs, is `report/v2/reports_not_retrieved.csv`. Section 3.2 describes it.

**Whole-text re-screen (A13).**

- **Doubtful inclusions:** of the 20, the passes kept 17 and excluded 3. Both passes
  excluded a foaming experiment with no detection method (E2), (record `W1991948983`). The
  adjudicator excluded a loading ramp to collapse in which rising acids were reported but
  not proposed as an indicator (E2), (record `W4413779530`). It also excluded a simulation in
  which, by the authors' statement, no parameter was adjusted (E3), (record `W2969416456`).
- **Controls:** all 10 were kept.
- **Agreement:** the passes agreed on 28 of the 30.
- **Borderline inclusions:** most of the 17 kept were called borderline by the passes.
  They are induced-failure experiments whose indicators are watched rather than tested,
  state estimators shown in simulation, and models adjusted by hand. The criteria admit
  them, and their appraisal answers record the weakness.

**Included.** 268 reports of 266 studies:

| | Studies | Reports |
|---|---|---|
| Core review | 242 | 243 |
| Scoping arm | 24 | 25 |
| **Total** | **266** | **268** |

- **Found only by citation searching:** 41 reports. That is 15 % of the reports, all in
  the core review. This is the protocol's measure of what the database searches missed,
  and the true share is higher (Section 4.6).
- **Data extracted:** 234 studies in 236 reports (211 core studies and 23 scoping-arm
  studies).
- **Included without extracted data:** 32 reports read through Consensus (31 core, 1 arm).

**Known papers.** All 16 known research articles went forward at title and abstract in
both passes, and the 5 known reviews were set aside under E7.

### Agreement between passes and the audit

Table 7 gives the agreement at each stage.

| Stage | Records | Agreement | Kappa | Note |
|---|---|---|---|---|
| Calibration round, three decisions | 150 | 95.3 % | 0.91 | forward vs exclude: 98.0 %, 0.96 |
| Stage 1 with abstract, three decisions | 5,267 | 96.6 % | 0.92 | forward vs exclude: 97.8 %, 0.95 |
| Stage 1 title alone, three decisions | 1,890 | 95.6 % | 0.91 | forward vs exclude: 96.8 %, 0.93 |
| Abstracts found later (A10), three decisions | 800 | 91.5 % | 0.85 | forward vs exclude: 94.5 %, 0.89 |
| Citation search, forward vs exclude | 5,231 | 97.0 % | 0.86 | one record screened by one pass |
| Full text, round 1 | 384 | 96.4 % | 0.92 | 14 adjudicated |
| Full text, through Consensus | 63 | 90.5 % | 0.67 | 6 not adjudicated; 18 more read by one pass |
| Full text, citation search | 27 | 92.6 % | 0.83 | 2 adjudicated |
| Full text, round 3 | 131 | 98.5 % | 0.97 | 2 adjudicated |
| Whole-text re-screen (A13) | 30 | 93.3 % | — | 2 adjudicated |

: Table 7. Agreement between the two passes at each stage. Kappa is Cohen's kappa. Both passes are the same AI model, so these figures measure consistency, not correctness.

At stage 1 no record was included by one pass and excluded by the other.

**The audit.** No audited exclusion was found to be eligible:

- **Excluded with an abstract:** 62 of 190 were read in full, and none was eligible. This
  bounds the rate of wrong exclusions on abstracts at 0 % to 5.8 % (95 % Wilson interval).
- **Excluded on title alone:**
  - Only 2 of 59 had a copy that could be read in full, and neither was eligible (95 %
    interval 0 % to 66 %).
  - 26 were screened again on an abstract found later. The abstract confirmed 24
    exclusions and did not confirm 2.

The audit of title-only exclusions therefore says little. Two of 26 not confirmed
suggests that some of the 1,167 exclusions made on a title alone would have gone forward
had their abstracts been read.

## 3.2 The reports not retrieved

The 1,980 reports not retrieved are the main limit of this review, so they are described
here.

- **Date of publication:**
  - 740 from 2020 onwards;
  - 654 from 2010 to 2019;
  - 393 from 2000 to 2009;
  - 193 before 2000.
- **DOI:** 1,667 have one.

**What earlier screening said of them.** 773 were judged includable by at least one pass
at title and abstract, and 1,207 were unclear. In detail:

- **Database reports:**
  - with an abstract: 486 includable, 572 unclear;
  - on their title alone: 64 includable, 285 unclear;
  - on an abstract found later: 122 includable, 91 unclear.
- **Citation reports:** 101 includable, 259 unclear.

**How many eligible studies they may hold (post hoc).** In the full-text rounds, inclusion
depended strongly on what the earlier screening had said:

- **Judged includable earlier:** 145 of 178 were included (81 %), pooled over round 1,
  round 3 and the citation search.
- **Unclear earlier:** 59 of 273 were included (22 %). The rate was 10 % in round 1 and
  higher in round 3, which had more theses.

Applied to the reports not retrieved, these rates suggest about 630 includable reports,
plus 120 to 260 of the unclear ones: roughly 750 to 890 eligible reports in all.

This is an estimate, not a finding, and its main source of error is known. Open copies
are not a random sample of the literature. The papers behind paywalls may differ, in
eligibility and in what they report.

Even so, the estimate means the included studies are likely a minority of the eligible
literature, perhaps a quarter to a third. Section 4.6 weighs what this does to the
conclusions.

## 3.3 Characteristics of the included studies

Table 8 summarises the 211 core studies with extracted data. Supplementary Table S1 lists
every included report with its characteristics and appraisal answers.

| Characteristic | Studies (of 211) |
|---|---|
| **Task** | diagnosis 77 · calibration 144 · both 14 · neither 4 |
| **Scale** | laboratory 110 · mixed 28 · full 24 · pilot 23 · simulation only 23 · not reported 3 |
| **Source of data** | measured 138 · measured and simulated 53 · simulated only 20 |
| **Temperature** | mesophilic 123 · thermophilic 21 · other 22 · not reported 45 |
| **Operation** | semi-continuous 75 · continuous 72 · batch 36 · fed-batch or mixed 7 · not reported 21 |
| **Sampling interval** (approximate) | online or sub-daily 70 · daily 61 · less than daily 8 · other 10 · not reported 62 |
| **Period of publication** | to 2004: 5 · 2005–09: 4 · 2010–14: 21 · 2015–19: 59 · 2020–22: 44 · 2023–26: 78 |
| **Country** (first named) | Germany 23 · United Kingdom 18 · Italy 15 · Spain 14 · Mexico 14 · Denmark 13 · USA 9 · Norway 8 · Japan 7 · 33 others · not reported 18 |
| **Open data** (yes) | 25 |
| **Open code** (yes) | 21 |

: Table 8. Characteristics of the 211 core studies with extracted data. Batch-operated studies are those that estimate a dynamic model from batch experiments (E4 excludes batch curve fitting only).

**Studies coded "neither".** Four core studies are coded "neither" by their checking pass
([S100], [S30], [S216], [S19]). The screening passes
included them, and the extraction passes found neither task clearly. They stay included,
as the protocol leaves inclusion to screening, and they add nothing to the task-specific
tables.

**The literature is recent and growing.** 78 of the 211 core studies appeared from 2023
onwards (Figure 4).

![Figure 4. Core studies with extracted data by period of publication and task.](figures_v2/fig4_over_time.png){width=80%}

## 3.4 Fault detection and diagnosis (Q1, Q2)

### What the methods do

77 core studies diagnose. A study counts once for each part of the task it names:

| Task | Studies |
|---|---|
| Detect that something is wrong | 57 (33 of them detect only) |
| Estimate an unmeasured quantity (an acid concentration, a fault's size or a state) | 27 |
| Diagnose the cause | 10 |
| Isolate the faulty part | 9 |

The methods fall into these families, approximately:

| Family | Studies | What it does |
|---|---|---|
| Observers and model-based methods | 17 | Compare a model's output with measurements and interpret the difference |
| Rule-based, threshold and expert systems | 16 | Fuzzy logic, decision rules, fixed alarm limits |
| Indicators and indices | 14 | Acid-to-alkalinity ratios, kinetic or mass-balance indices, ratios to calcium or inorganic carbon, judged against a threshold |
| Statistical process monitoring | 8 | Principal component analysis, Hotelling's T², control charts |
| Neural networks | 8 | |
| Other machine learning | 7 | |
| Microbial-community or isotope indicators | 6 | |
| Nonlinear early-warning signals | 2 | From time-series analysis |

**Examples of the most common design:**

- a fixed alert limit on acetate, the propionate-to-acetate ratio or partial alkalinity
  ([S81]);
- a screen of single and ratio indicators for the one that changes first before a failure
  ([S47], [S242]);
- a dissolved-hydrogen sensor whose ratio to inorganic carbon is compared with the
  VFA-to-alkalinity ratio ([S184], [S183]);
- the ratio of VFA to dissolved calcium, carried from a laboratory to a full-scale foaming
  episode ([S129], [S130], [S137]).

### Which causes, and how the truth was known

Figure 2 crosses the cause each diagnosis study considers with the level at which it was
tested.

![Figure 2. Diagnosis studies by cause considered and level of test (n = 77). A study is counted once for each cause it considers.](figures_v2/fig2_evidence_map.png){width=90%}

**Causes considered:**

- state of the process: 56 studies;
- feed: 43;
- sensor: 6;
- parameter: 4;
- structure: 0;
- no cause stated: 1.

**How the true cause of the faults was known:**

- **Induced on purpose** in 30 studies, and in 9 more together with recorded or simulated
  events. The fault was mostly an overload, a change of feed or an added inhibitor.
- **No fault defined** in 19 studies. These show that a method tracks the process.
- **Recorded real events only** in 10.
- **Simulation only** in 8.
- **Known faults injected into data** in one study ([S151]). The keyword count
  also catches a report in which air was injected into a test bottle ([S103]);
  that is not an injected data fault.

**Level of test:**

| Level | Studies |
|---|---|
| Laboratory or pilot, induced faults | 42 |
| Simulated only | 15 |
| Full scale, recorded real faults | 6 |
| Full scale, injected faults | 0 |
| Other or unclear | 14 |

**The typical study** runs a small reactor and overloads it, changes its feed or adds an
inhibitor. It then shows that an indicator or a model reacts before the gas fails. The
cells for sensor faults and for structural error are almost empty at every level (Figure
2).

**Sensor faults (6 studies):**

- an interval observer with a structured symptom matrix that names the faulty instrument
  ([S151]);
- an observer that estimates the size of three sensor faults on a simulated reactor, in
  an article and the thesis it comes from ([S145], [S144]);
- condition-based maintenance in which neural-network virtual sensors flag a failed COD
  sensor ([S113]);
- a field-monitoring study that judged two low pH readings to be misreads
  ([S165]);
- a full-scale daily index that checks metering accuracy before any change of feed
  ([S65]);
- an Internet-of-Things platform whose authors note, without testing it, that a methane
  sensor may drift with temperature ([S14]).

**Parameter faults (4 studies):**

- after maintenance, an implausible fall in the fitted hydrolysis constant led to the
  discovery of a heating fault ([S71]);
- daily rate constants fitted from online gas data locate a disturbance in methanogenesis
  rather than hydrolysis ([S159]);
- two simulated joint state-and-parameter estimators ([S1], [S12]).

**Structural error.** No study treats it as a fault class to be diagnosed. One
simulation study shows the opposite: a nominally tuned observer did not detect a
stoichiometric mismatch between plant and model, and its estimate kept tracking while
the true biomass departed ([S83]).

**Studies at full scale with recorded faults (6):**

- machine learning on warning labels from a biogas plant's sensor log ([S258]);
- a thesis on agricultural plants with spectroscopic soft sensors and a retrospective
  analysis of a process failure ([S241]);
- principal component monitoring of a plant with limited data ([S243]);
- remote pH monitoring of about ten small field digesters, with each instability traced
  to feeding ([S165]);
- an empirical "foaming potential" ratio compared between a foaming and a non-foaming
  digester ([S117]);
- foaming and a floating layer at a full-scale plant after an agitator breakdown, traced
  to overloading and poor mixing ([S137]).

None of these reports a false-alarm rate on normal operation.

### Data needed

The diagnosis methods use these variables, approximately (a study counts in each group it
names):

| Variable | Studies |
|---|---|
| pH | 53 |
| VFA | 52 |
| Methane or carbon dioxide content | 48 |
| Biogas or methane flow | 44 |
| COD or solids | 36 |
| Alkalinity or the ratio of acid to alkalinity | 23 |
| Ammonia or nitrogen | 18 |
| Hydrogen | 15 |
| Microbial community data | 9 |
| Redox potential | 6 |

**Most methods need more than a plant routinely measures.** 57 of the 77 need at least one
measurement beyond routine full-scale instrumentation. The extras are typically:

- individual VFA, or VFA measured daily or more often rather than occasionally;
- dissolved or gaseous hydrogen;
- 16S rRNA or metagenomic sequencing;
- stable isotopes of the biogas;
- an electronic nose, a spectroscopic probe or an online COD analyser;
- dissolved calcium.

20 methods work from routine variables alone.

### How well they were tested

Figure 3 summarises the appraisal and Table 9 gives the counts.

![Figure 3. Appraisal answers per item as a share of the diagnosis (D1 to D7, n = 77) and calibration (C1 to C7, n = 144) studies. Shares may not reach 100 % where an item was not applicable.](figures_v2/fig3_appraisal.png){width=95%}

| Item | Yes | Partly | No | Unclear | n/a |
|---|---|---|---|---|---|
| D1 separate test data | 7 | 23 | 41 | 5 | 1 |
| D2 true cause independent | 43 | 19 | 8 | 2 | 5 |
| D3 fault-free data reported | 4 | 35 | 27 | 0 | 11 |
| D4 realistic faults | 26 | 32 | 6 | 3 | 10 |
| D5 simpler baseline | 26 | 25 | 26 | 0 | 0 |
| D6 variability reported | 6 | 41 | 30 | 0 | 0 |
| D7 reproducible | 4 | 69 | 4 | 0 | 0 |

: Table 9. Appraisal of the 77 diagnosis studies.

**Separate test data (D1).** Seven studies kept their test data fully separate, in time
or by plant, from the data used to build the method. Some examples:

- metagenomic classifiers tested on reactors of other studies ([S27]);
- microbial signatures tested on two external studies ([S187]);
- convolutional networks tested on held-out simulated digesters ([S96]).

**Fault-free behaviour (D3).** This is what an operator most needs to know: a method that
raises an alarm every week will be switched off.

- Four studies reported it fully.
- 35 reported it partly, usually as a qualitative statement that indicators "stayed
  stable" in a control reactor.
- In any form, 30 of 77 said something about it.

The clearest case is a simulation study that counts false alarms per digester per 30
days, with heating faults and pH-probe drift included as nuisances ([S96]).

**Baselines, variability and openness.**

- 26 studies compared the method with a simpler baseline on the same data (D5).
- 6 reported variability across repeated runs or events (D6).
- Data are open in 8 diagnosis studies and code in 7.

**Abstaining.** Two methods can decline to answer:

- a framework whose decision rules return "data insufficient" when data completeness
  falls below a threshold ([S226]);
- a field-monitoring scheme in which a person makes the diagnosis after an automatic
  alarm ([S165]).

**The two strongest designs.** Only two studies answered yes to both D1 and D3
([S96], [S187]). One is in simulation and the other uses community
sequencing.

## 3.5 Model calibration (Q3)

### Models, scale and what is estimated

**Models.** 144 core studies calibrate a dynamic model:

- 42 use the full ADM1;
- 34 a reduced or modified ADM1;
- 12 AM2 or a close relative;
- 56 another model. These are often simple kinetic models of one to three steps, the
  BioModel of Angelidaki and co-workers, or wastewater models extended for anaerobic
  conditions.

**Scale.** 80 calibrations are at laboratory scale, 22 at mixed scales, 17 at pilot
scale, 17 at full scale and 8 in simulation.

**What is estimated.** Approximate counts:

| Parameters | Studies |
|---|---|
| Maximum uptake or growth rates | 57 |
| Hydrolysis or disintegration constants | 53 |
| Inhibition constants | 52 |
| Yields or substrate fractions | 49 |
| Half-saturation constants | 48 |
| Decay rates | 27 |
| Gas–liquid transfer coefficients | 20 |

Most studies estimate a handful of parameters chosen by sensitivity analysis or by
experience, and take the rest from the literature, usually the ADM1 defaults. At the
other extreme, one study estimates all 187 parameters of an extended model by
gradient-based optimisation ([S122]).

### How the parameters are estimated

Approximate counts; a study can use several methods:

| Method | Studies |
|---|---|
| Numerical optimisation of a fit criterion, usually least squares | 106 |
| Manual or trial-and-error adjustment | 38 |
| Evolutionary or swarm search | 15 |
| Recursive or filter-based estimation | 8 |
| Bayesian methods | about 5 |
| None of these named | 21 |

The keyword count gives 6 Bayesian studies, but one of them uses a neural-network
surrogate rather than a Bayesian method ([S90]).

**Manual adjustment is common.** It remains common in recent studies. In many, the methods
section says only that parameters were "adjusted" ([S94], [S29],
[S102]).

### Feed and initial state

**How the feed was characterised.** Approximately:

- measured, for example by fractionating its organic content: 74 studies;
- taken from the literature or assumed: 55;
- partly estimated from the data: 44.

The feed is often the least known input, and a change in it can look like a change in
kinetics.

**Feed uncertainty.** Only 5 studies addressed it fully (C4), and 47 partly. Some
examples:

- One study separated the sources of uncertainty by scenario. It found that feed
  measurement uncertainty was the main source of parameter uncertainty ([S62]).
- Another estimated the biodegradable and active fractions of the feed as parameters,
  with confidence intervals ([S141]).
- At the other extreme, one design fits the digester's feed composition and keeps all
  kinetics at their defaults. Any mismatch is then assigned to the feed by construction
  ([S193]).

**Initial state.** How each study set the initial state is recorded in its form. No
appraisal item covers it, so it is not summarised here.

### Identifiability, uncertainty and validation

Table 10 gives the appraisal of the calibration studies, and Table 11 crosses it with the
model.

| Item | Yes | Partly | No | Unclear |
|---|---|---|---|---|
| C1 identifiability examined | 16 | 38 | 90 | 0 |
| C2 tested on data not used for fitting | 41 | 28 | 66 | 9 |
| C3 parameter uncertainty reported | 19 | 18 | 107 | 0 |
| C4 feed uncertainty addressed | 5 | 47 | 91 | 0 |
| C5 measurement errors, units, conditions stated | 6 | 129 | 9 | 0 |
| C6 compared with the default model | 24 | 24 | 96 | 0 |
| C7 reproducible | 9 | 124 | 11 | 0 |

: Table 10. Appraisal of the 144 calibration studies (one C4 answer is n/a).

| Model | Studies | C1 | C2 | C3 | C4 | C6 |
|---|---|---|---|---|---|---|
| ADM1 | 42 | 7 (18) | 13 (19) | 9 (10) | 2 (17) | 10 (22) |
| Reduced or modified ADM1 | 34 | 5 (12) | 11 (19) | 5 (8) | 1 (16) | 6 (11) |
| AM2 | 12 | 1 (7) | 2 (4) | 2 (3) | 0 (5) | 1 (1) |
| Other | 56 | 3 (17) | 15 (27) | 3 (16) | 2 (14) | 7 (14) |

: Table 11. Calibration practice by model: studies answering yes, with yes or partly in brackets.

**Partial examination is the norm.**

- Identifiability was most often examined partly: a local or global sensitivity analysis
  used to choose which parameters to estimate. Sensitivity is not identifiability. A
  parameter to which the output is sensitive can still be unidentifiable when it
  correlates with another.
- 51 calibration studies answered neither yes nor partly to any of C1 to C3. They
  examined no identifiability, made no independent test and reported no parameter
  uncertainty.

**Eight studies answered yes to all three** (identifiability, independent test and
parameter uncertainty):

- a Bayesian treatment of ADM1 ([S181]);
- Bayesian calibration of ADM1 for continuous digestion ([S139]);
- global identification with maximum likelihood and uncertainty quantification of a
  reduced ADM1 ([S101]);
- a calibration tool designed to maximise identifiability ([S42]);
- full-scale co-digestion modelling with Fisher-information confidence intervals and
  re-estimation over time windows ([S37]);
- substrate characterisation for ADM1 ([S186]);
- a thesis modifying ADM1 for demand-driven digestion of solid waste ([S261]);
- long-term inhibition by impurities in crude glycerol ([S225]).

Most of the eight appeared from 2023 onwards.

**Why identifiability matters.** A study of the mechanism of methanogenesis inhibition
found, by sensitivity and collinearity analysis, that the three parameters of one
inhibition model could not be estimated together from its data. It estimated one
([S172]). Several others note that hydrolysis and disintegration, or maximum
rates and biomass concentrations, cannot be separated, and report lumped values
([S112], [S198]).

**What passes for validation.** In many studies the section called "validation" compares
the model with the same data used to fit it ([S97], [S17],
[S94]). The appraisal counts such cases as "no" on C2. Genuine independent tests
include:

- a second year of a full-scale reactor ([S77], [S122]);
- a later period of the same reactor ([S36], [S220]);
- a parallel reactor ([S163], [S228]);
- other published experiments ([S131], [S121]).

### Recalibration

31 of 144 studies recalibrate their model or say when they would. In most, recalibration
means refitting separately for each experimental period, feed or operating condition. That
reveals how much the estimates move:

- **Repeated calibration over time.** Calibration every five feeding cycles showed the
  hydrolysis constant varying by up to a factor of four ([S261]).
- **Refitting at each change of feed.** At full scale, two parameters were readjusted for
  each of four feeding periods as the substrate mix changed ([S9]). In a
  granular reactor, several parameters were re-estimated between two periods, the
  inhibition constant by an order of magnitude ([S79]).
- **Correcting the feed instead.** After a change of substrate, a mismatch was resolved
  by changing the feed characterisation rather than the kinetics ([S41]).

Almost no study states in advance what should trigger a recalibration. Most recalibrate
whenever a new experimental period begins.

**Openness.** Data are open in 18 calibration studies and code in 16.

## 3.6 The link between diagnosis and calibration (Q4)

**No linked procedure.** 14 core studies do both diagnosis and calibration, but they treat
them as parallel tasks rather than as one procedure.

**Attributions after the fact.** 85 of the 211 core studies wrote something in the link
field. Read one by one, nearly all are attributions made after the fact, in words. Typical
examples:

- remaining deviations put down to an inaccurate initial state and an unmodelled change
  of substrate ([S102]);
- a lower fit put down to poorly characterised feedstocks ([S220]);
- a transient mismatch put down to the lumped hydrolysis of the model ([S176]).

**Studies that act on an attribution before refitting.** A smaller group does. They are
the closest the literature comes to the decision this review is about:

- **Checking the cause step by step.** After scheduled maintenance, one study used the
  predicted pH to rule out acidification and adjusted initial conditions and retention
  before touching kinetics. The kinetic change that remained was implausible, and an
  inspection found faulty heating ([S71]).
- **Ruling out the feed first.** A model fitted to manure was first run unchanged on the
  co-digestion period. Its misfit was attributed to the different composition and
  biodegradability of the added fibres, and only the hydrolysis constants were then
  re-estimated ([S112]).
- **Ruling out alternatives by measurement.** Before modelling, higher resilience under
  discontinuous feeding was tested against alternative causes (biomass concentration, pH,
  the bacterial community) with measured data ([S29]). Hydrogen sulphide peaks
  were checked against inlet sulphate before being attributed to a missing mechanism
  ([S70]).
- **Structure before parameters.** One study tried refitting the uptake rates first. This
  failed to reproduce the accumulation of soluble COD and produced spurious acid
  accumulation in the controls. Only then did the authors change the model structure
  ([S94]). Others attributed the failure of the default model to a missing
  mechanism before comparing structures ([S50], [S74],
  [S206]).
- **Excluding suspect data rather than absorbing it.** Periods with measurement drift or
  unmeasured changes of substrate were excluded from evaluation rather than refitted
  ([S241]). Under-prediction outside the confidence limits of feed-yield
  uncertainty was judged to have another cause ([S243]).
- **Attribution without a model.** Methane shortfall at a full-scale plant was split
  between ammonia toxicity and other causes using dilution tests ([S115]). A
  framework attributes low product recovery to one of three causes before choosing an
  intervention ([S167]). A full-scale daily index orders its checks (equipment
  availability and metering first, then gas holder and conversion) before any change of
  feed ([S65]).
- **Attribution with a confirmation step.** In simulation, attribution groups alarms into
  loading and thermal triggers, and pairs each with a confirmation test before corrective
  action. Probe drift is included as a nuisance ([S96]).

These are the right instincts. But they are applied by hand, case by case, or in
simulation, and none is evaluated as a procedure against faults of known cause.

**No study tests a procedure that decides between sensor, feed, state, parameter and
structure before recalibration.**

**Tests beyond the development plant.** These are few, and mostly between laboratory
reactors:

- Metagenomic classifiers trained on one study's reactors did poorly on two other studies'
  reactors ([S27]).
- A microbial signature trained on two in-house studies predicted 2 of 15 clearly
  non-inhibited external samples as inhibited ([S187]).
- A parameter set averaged over several experiments was applied without refitting to
  three other published experiments ([S131]).
- Calibrations were checked on a parallel reactor of the same design ([S163],
  [S228]).
- A neural-network soft sensor built on one year of a digester was only moderately
  successful for another year after a restart ([S67]).

No diagnosis or calibration method was tested on a second full-scale plant.

**Openness.** 37 of the 211 core studies share either data or code.

## 3.7 Planned comparisons

**Simulated against real data (diagnosis).**

- 15 studies were tested on simulation alone and 62 on real data.
- Fault-free behaviour was fully reported in 1 of 15 and 3 of 62.
- A simpler baseline was used more often in simulation (10 of 15) than on real data (16
  of 62). A simulator makes repeated comparisons cheap.
- Separate test data: 3 of 15 against 4 of 62.

**Routine variables only against extra measurements (diagnosis).**

- The 20 methods that use routine variables only were no better tested than the 57 that
  need more:
  - separate test data in 2 of 20 against 5 of 57;
  - fault-free behaviour fully reported in 0 of 20 against 4 of 57.
- Of the 20 routine-data methods, 8 are observers, most of them tested in simulation.
  Four are among the six full-scale studies with recorded faults.

**By scale (calibration).**

| Scale | Studies | Identifiability (C1 yes) | Independent test (C2 yes) | Parameter uncertainty (C3 yes) |
|---|---|---|---|---|
| Laboratory | 80 | 7 | 26 | 12 |
| Pilot | 17 | 3 | 4 | 2 |
| Full | 17 | 1 | 7 | 1 |
| Mixed | 22 | 2 | 2 | 2 |
| Simulation | 8 | 3 | 2 | 2 |

Practice is weakest where it matters most to operators: at full scale, one study examined
identifiability and one reported parameter uncertainty.

**Before against from 2015.**

| Practice | Before 2015 | From 2015 |
|---|---|---|
| Calibration studies | 20 | 124 |
| Identifiability examined (C1 yes) | 1 | 15 |
| Tested on held-out data (C2 yes) | 6 | 35 |
| Parameter uncertainty reported (C3 yes) | 1 | 18 |
| Compared with the default model (C6 yes) | 1 | 23 |
| Diagnosis studies | 14 | 63 |
| Separate test data (D1 yes) | 2 | 5 |
| Fault-free behaviour fully reported (D3 yes) | 0 | 4 |
| Simpler baseline (D5 yes) | 6 | 20 |

**Calibration has improved since 2015, from a low base:** identifiability examined in 12 %
of recent studies against 5 % before. Diagnosis has not improved on the items that matter
most (D1, D3).

## 3.8 Did the studies added in version 2 change the picture?

Version 1 had 98 calibration and 53 diagnosis studies. Version 2 adds 46 calibration and 24
diagnosis studies:

| | Version 1 | Round 3 | Consensus copies |
|---|---|---|---|
| Calibration studies | 98 | 33 | 13 |
| Identifiability examined (C1 yes) | 15 | 1 | 0 |
| Tested on held-out data (C2 yes) | 30 | 8 | 3 |
| Parameter uncertainty (C3 yes) | 14 | 5 | 0 |
| Diagnosis studies | 53 | 20 | 4 |
| Separate test data (D1 yes) | 5 | 1 | 1 |
| Fault-free behaviour fully reported (D3 yes) | 2 | 1 | 1 |

The added studies are, if anything, weaker on identifiability and uncertainty. That fits
their character: more theses, technical reports and older studies, found by the second
sweep and by citation searching. Every main finding of version 1 holds in version 2:

- no structural faults;
- almost no sensor faults;
- no full-scale injected faults;
- rare reporting of fault-free behaviour;
- rare identifiability analysis;
- no tested link.

Some counts have grown:

- full-scale diagnosis with recorded faults: from 4 to 6;
- sensor faults: from 4 to 6;
- calibration studies answering yes to C1, C2 and C3: 8.

## 3.9 Scoping arm (Q5)

**What the arm contains.** 24 studies were included in the arm, 23 of them with extracted
data. Most are recent: 17 of the 23 appeared in 2025 or 2026.

- **Domain:** process industries 16 (most of them tested on the Tennessee Eastman process
  [12], a simulated chemical plant with a standard set of faults); wastewater 2; other 5,
  including a blast furnace, a microbial fuel cell and an incident-response benchmark.
- **Transfer element:**
  - a pretrained general-purpose model: 13;
  - simulation to real data: 4;
  - testing across plants: 4;
  - none beyond the arm criteria as extracted: 3. These were included at screening on
    their transfer design, and their checking pass recorded no transfer tested.

**Pretrained general-purpose models.** Large language models were used as assistants that
read monitoring output and propose causes. They were also used as layers that coordinate
specialised diagnostic tools, as writers of physical models, and as the core of soft
sensors. Time-series foundation models were used for anomaly detection. The results are
mixed:

- **Not better than simple baselines.**
  - A zero-shot time-series foundation model was not competitive with simple baselines
    for anomaly detection (F1 0.48 against 0.83) ([S224]). F1 combines the share
    of real faults found with the share of alarms that are real.
  - A language model placed above a fitted diagnostic specialist improved on the language
    model alone by 12.8 percentage points, but stayed 5.9 points below the specialist
    ([S126]).
  - Language-model agents scored 0.94 on the synthetic episodes of an incident-response
    benchmark but 0.36 on external traces. That is below simple threshold and topology
    heuristics ([S109]).
- **Useful under conditions.**
  - Language models reading the variables that contribute most to a principal-component
    alarm named the correct fault among their top three in 7 to 9 of 11 cases
    ([S125]).
  - A vision-language model writing diagnostic models from plant diagrams worked for a
    one-tank system (74 % of generated models isolated all faults), but poorly for larger
    ones ([S156]).
  - Giving a language model explicit attribution scores from a calibrated classifier with
    an abstain option made its explanations follow the evidence almost always
    ([S245]). This is the only arm study whose method can abstain.

**Transfer from simulation or between plants.**

- **Simulation to plant.** Pretraining soft sensors on a dynamic process simulator and
  fine-tuning them on plant data helped most when plant data were scarce
  ([S106]).
- **Between plants, without retuning.** In small wastewater plants, a soft sensor based on
  pH transferred between plants with 79 % to 94 % accuracy. One based on dissolved oxygen
  needed retuning ([S203]).
- **Between plants, with adaptation.**
  - Domain adaptation between two blast furnaces detected faults on the target furnace at
    94 % and 97 %, against 34 % to 78 % for PCA-type monitoring ([S267]).
  - Recurrent soft sensors transferred to a second unit lost 11 % to 38 % of their
    correlation, and fine-tuning recovered most of it ([S56]).
  - An autoencoder control chart fell to 69 % of its source performance across domains
    ([S152]).

**Calibration with language models.** Two arm studies use them:

- one recommends the direction of parameter updates for a bioreactor model
  ([S127]);
- one proposes model structures for a synthetic reactor ([S16]).

Both were tested on one system.

None of these methods has been applied to anaerobic digestion.

## 3.10 Negative results and reporting bias

99 of the 211 core studies report at least one negative result, for example:

- a model that failed to predict a recovery;
- a method that missed some events;
- parameters that could not be identified;
- a default model that failed before modification.

Negative results are reported mostly as limits of a method that otherwise succeeds.
Methods that fail outright are seldom published. The scarcity of reported failures in
diagnosis is therefore not evidence that the methods work.


# 4. Discussion

## 4.1 Principal findings

Version 2 rests on 234 studies with extracted data, against 162 (in 163 reports) in
version 1. It
reaches the same three findings, now on a larger base.

**First, fault diagnosis of digesters has been demonstrated many times, but rarely tested
in operation.**

- **What has been shown.** Detecting acidification after a deliberate overload of a
  small, richly instrumented reactor. It has been shown with indicators, observers,
  statistical monitoring, community sequencing and learned models: 42 studies at
  laboratory or pilot scale.
- **What has hardly been shown.** Detection on routine full-scale data with real faults:
  six studies, none with a false-alarm rate.
- **What operators most need is almost missing.** Only four studies report fully how a
  method behaves on fault-free data, and seven test on data fully separate from the data
  used to build the method.
- **Sensor faults,** the commonest practical reason for a model to receive a wrong input,
  are considered by six studies.
- **Structural error** is considered by none.

**Second, calibration is common, but rigour is not.**

- ADM1 and its relatives are calibrated in 76 studies, and other dynamic models in 68.
- Fewer than one study in eight fully examines identifiability. Most use a sensitivity
  analysis in its place.
- Fewer than one in three tests the calibrated model on data not used for fitting.
- Uncertainty in the feed composition is treated fully by five studies, though it is
  often the least known input and can mimic a change in kinetics.
- Practice has improved since 2015, but from a low base, and it is weakest at full scale.

**Third, the decision this review started from is missing.**

- Many papers explain, after the fact, why their model and plant disagree.
- A handful act on such an explanation before refitting: by ruling out a sensor or the
  feed, by excluding suspect periods, or by changing the structure only after a refit has
  failed.
- None tests a procedure that decides, before refitting, whether the disagreement comes
  from a sensor, the feed, the reactor's state, a parameter or the model's structure.
- None measures how often such a decision is right on faults of known cause.

## 4.2 How confident are these findings?

Table 12 gives, for each main statement, the evidence it rests on. Four kinds of
statement carry different confidence:

- **Statements of absence** (no structural faults diagnosed, no full-scale injected
  faults, no tested link) are statements about the literature that was read. A single
  unread study could overturn them. Section 4.6 weighs this.
- **Statements of rarity** (sensor faults, fault-free reporting, identifiability) rest on
  counts that are unlikely to change much. They held from version 1 to version 2 although
  the added studies came from different routes.
- **Statements about practice** rest on the appraisal answers of one AI model in two
  passes. They have not yet been checked by a person.
- **The method families and variables** are approximate groupings of free text.

| Statement | Studies | Level of test | Appraisal basis | Changed from v1? |
|---|---|---|---|---|
| Diagnosis is tested mostly on laboratory or pilot reactors with induced faults | 42 of 77 | real data, small scale | D2 yes in 43 of 77 | No (27 of 53) |
| Full-scale diagnosis with recorded faults is rare | 6 of 77 | full scale | D3 not fully reported in any | No (4 of 53) |
| No study injects known faults into full-scale data | 0 of 77 | — | — | No |
| Sensor faults are rarely considered | 6 of 77 | mostly simulation or unclear | — | No (4 of 53) |
| Structural error is never treated as a fault class | 0 of 77 | — | — | No |
| Fault-free behaviour is seldom reported fully | 4 of 77 | 1 in simulation | D3 | No (2 of 53) |
| Most diagnosis methods need extra measurements | 57 of 77 | all levels | — | No (45 of 53) |
| Identifiability is seldom examined fully | 16 of 144 | all scales | C1 | No (15 of 98) |
| Independent validation is the exception | 41 of 144 | all scales | C2 | No (30 of 98) |
| Feed uncertainty is seldom addressed fully | 5 of 144 | all scales | C4 | No (2 of 98) |
| No study tests a cause-deciding procedure before recalibration | 0 of 211 | — | link field read one by one | No |
| No method has been tested on a second full-scale plant | 0 of 211 | — | link field read one by one | No |

: Table 12. Evidence behind the main statements. "Changed from v1?" asks whether the direction of the finding changed; the version 1 count is in brackets.

## 4.3 Why the gap exists

The review cannot establish why the gap exists, but the evidence suggests four reasons.

1. **Ground truth is scarce.** To evaluate a diagnosis, the true cause of each fault must
   be known.
   - At full scale it is rarely recorded. That pushes researchers to laboratory reactors,
     where they create the fault themselves.
   - Two routes would give ground truth at scale: injecting known faults into real plant
     data, or using a realistic simulator of the plant and its sensors. Only one study
     injected faults into data, and none did so at full scale.
2. **The two tasks are pursued for different ends.**
   - Diagnosis studies aim to keep a reactor stable. Calibration studies aim to predict
     its performance.
   - A study designed for one end seldom collects what the other needs: known fault
     causes, or held-out periods.
   - The 14 studies that do both treat them as parallel tasks.
3. **Success is easier to show than reliability.**
   - A method that detects an induced overload looks successful.
   - Measuring its false-alarm rate over months of normal operation, or its failure on a
     second plant, needs more data and effort, and is less attractive to report.
   - The scarcity of fault-free results (D3) and of separate test data (D1) is the trace
     of this.
4. **Recalibration is routine, not a decision.**
   - In the calibration literature, refitting at each new period or feed is the default.
   - The parameter shifts this produces are reported as findings about the biology
     ([S261], [S79], [S9]). They are seldom questioned as
     possible symptoms of a feed or sensor problem.
   - The few studies that do question them ([S71], [S112],
     [S41]) show that the alternative explanation is often the right one.

## 4.4 What a convincing study would look like

The findings point to six elements that would make a study of diagnosis before
recalibration convincing to an operator and to a reviewer:

1. **Known causes, of all five kinds.**
   - The true cause of every fault must be known independently of the method. This means
     injecting faults of all five kinds into real data, or using a simulator whose faults
     are known, with results confirmed on real data.
   - Structural faults are the hardest to construct. They can be made by simulating with
     a richer model than the one being diagnosed, for example with a mechanism such as an
     inhibition or settling switched on.
2. **Routine variables.**
   - The method should use only what a working plant records, at the frequency it
     records it.
   - Each extra measurement should be reported as an extra cost. 57 of 77 current
     methods would not pass this test.
3. **Fault-free periods.** Report the false-alarm rate on normal operation, and detection
   delay and accuracy on faults.
4. **The option to abstain.** When the data cannot separate the causes, the method should
   say so rather than guess. Its abstentions should be scored, with a cost, so that
   abstaining always is not a winning strategy.
5. **Recalibration only on a parameter diagnosis.**
   - Refit only when the diagnosis points to a parameter.
   - Examine identifiability before estimating, by profiles or the Fisher information,
     not by sensitivity alone.
   - Test the refitted model on data it was not fitted to.
   - Report the uncertainty of the feed with that of the parameters.
6. **A second plant, and simple baselines.**
   - Test on a plant other than the development plant.
   - Compare with simple, scripted baselines on the same data: a fixed threshold on the
     VFA-to-alkalinity ratio, a refit-everything rule, and a "no fault" rule.

None of these elements is standard in the literature reviewed, and no study combines
them.

## 4.5 Implications for pretrained and learned methods

The scoping arm shows a young, fast-growing literature. Large language models and
time-series foundation models are being tried for process diagnosis and, in two studies,
for calibration. Most of the work is on the Tennessee Eastman simulation. The results so
far:

- These models can help an operator interpret monitoring output, especially when given
  the evidence a classical method has already computed ([S125],
  [S245]).
- They have not beaten simple, well-tuned baselines ([S224], [S126]).
- Their performance on their own synthetic benchmarks did not transfer to external data
  ([S109]).
- Classical transfer learning between plants shows that adaptation helps, and that
  unadapted transfer loses much of the performance ([S267], [S56]).

Three lessons follow for anaerobic digestion:

- **Strong, simple baselines.** Any evaluation of such methods must include them, scored
  on the same data.
- **Test data with known causes is a precondition.** These methods are most promising
  where they are hardest to test: reasoning across several possible causes, using
  knowledge a narrow model lacks. The test data described in Section 4.4 is a
  precondition for evaluating them fairly.
- **Calibrated abstention.** The arm's one study with an abstain option ([S245])
  suggests that a pretrained model should be given calibrated evidence and allowed to
  abstain, not asked to diagnose from raw signals.

## 4.6 Strengths and limitations

**Strengths.**

- The review followed a protocol made public before the search. Each departure is dated
  and justified, and none changed an eligibility criterion.
- Every search, record and decision, with its reason, is public and deposited. The flow
  counts, tables and figures are computed by scripts, which reproduce this version from
  the files.
- Each stage used two independent passes. There was an audit of exclusions, a check of
  the known papers, and a controlled whole-text re-screen.
- Extraction was checked field by field against the full text. The checking pass changed:
  - 199 fields in 98 of the first 145 studies;
  - 100 fields in 41 of 59 in round 3;
  - 25 fields in 14 of 17 among the Consensus copies.
- In rounds 3 and Consensus it did not change any study's task, scale, data source or
  appraisal answer.
- Version 2 shows that the main findings are stable when 72 studies are added by
  different routes.

**Limitations.** These are serious, and readers should weigh the findings accordingly.

1. **Most eligible reports were not read.**
   - 1,980 reports sought could not be retrieved, against 525 assessed.
   - A post hoc estimate puts the eligible reports among them at roughly 750 to 890 (Section
     3.2). The included studies may therefore be a quarter to a third of the eligible
     literature.
   - The reports read are the openly accessible ones. These are on average newer, and
     from particular publishers and countries.
   - Statements of absence (Table 12) are the most exposed. The full-scale industrial
     literature, much of it in subscription journals, is where a counter-example is most
     likely.
2. **The decisions were made by one AI model,** in independent passes, rather than by two
   people.
   - Agreement between passes measures consistency, not correctness.
   - The checks on correctness bound the error of exclusions made on an abstract (0 of
     62 audited, upper bound 5.8 %). They say little about exclusions made on a title
     alone (2 read in full; 2 of 26 not confirmed by an abstract).
   - No person has yet checked a sample of the decisions. Verification sheets are prepared
     (Section 2.9.6).
3. **Full texts were cut at 100,000 characters for screening.**
   - Long theses and reports were decided on their first part. The whole-text re-screen
     of 20 doubtful inclusions excluded 3, and none of 10 controls.
   - The studies of version 1 were not re-screened this way, and some borderline
     inclusions remain. Their weakness is recorded in their appraisal.
4. **32 included studies have no extracted data.** They were read only through Consensus.
   Their screening passes classed 24 as calibration. Their absence from the tables is
   unlikely to change a direction, but it lowers the calibration counts.
5. **Searching was incomplete.**
   - The Web of Science was not searched.
   - Citation searching was done once, on the 131 round-1 inclusions with a DOI, and not
     on the reviews retrieved or on the 105 later inclusions.
   - 15 % of the included reports came only from citation searching, which shows that the
     database searches missed relevant work.
6. **The protocol was made public before the search, but registered only after it
   began.**
7. **The appraisal checklist is the review's own and has not been validated.** For C5 and
   C7 almost every answer is "partly", which limits what those items show.
8. **Classifying each study's faults into five causes and its test into four levels is
   our own scheme,** applied to the extracted fields by fixed rules. Some counts come from
   keyword groupings of free text and are approximate. Known misclassifications are noted
   where they occur.
9. **The scope is a judgement.** Soft sensors and observers count only when used for
   monitoring, and prediction-only studies are excluded. Others might draw these lines
   elsewhere. The 389 prediction-only studies excluded at title and abstract are a large
   neighbouring literature that this review does not describe.

## 4.7 Next steps for the review

Version 3, if made, would be produced the same way and would add:

- the reports not retrieved, as they become available through institutional access. They
  are listed with DOIs and ordered by how likely they are to be eligible;
- the Web of Science search;
- citation searching of all included studies and of the retrieved reviews;
- extraction of the 32 studies read through Consensus;
- verification of a random sample of decisions by a person, with agreement reported.

# 5. Conclusions

On the openly accessible evidence (266 studies, 234 with extracted data), four conclusions
follow:

- Diagnosis of anaerobic digester faults from routine full-scale data, with known causes
  and a measured false-alarm rate, is rarely tested.
- Sensor faults are seldom studied, and structural error is not studied as a fault at
  all.
- Calibration of digestion models is common. But examining identifiability, reporting
  the uncertainty of parameters and feed, and testing on held-out data remain the
  exception.
- No method decides what kind of mismatch it faces before recalibrating a model, and
  tests that decision.

What the field needs most is test data with known fault causes of all five kinds, built
from the variables a working plant records. Methods should be scored on fault-free
periods as well as on faults, compared with simple baselines, and allowed to say that
they cannot tell.

# Declarations

**Use of artificial intelligence.** Under the protocol, an AI system (Claude, Anthropic)
carried out the following steps, with every decision recorded with its reason:

- searching the open sources and Scopus;
- screening;
- retrieving open copies;
- data extraction;
- appraisal;
- the analysis scripts;
- the drafting of this manuscript.

The authors are responsible for the review and may overrule any decision. [Authors:
describe here the verification carried out by the authors and its result.]

**Data and code availability.** Everything needed to check or reproduce this review is in
the project repository under `docs/review/` and in the Zenodo deposit [DOI to be added]:

- search strings, the log and the record list;
- every screening decision with its reason;
- the adjudications and the audit;
- the extraction forms with their corrections, and the appraisal answers;
- the analysis scripts and the PRISMA checklists.

Abstracts and full texts are not redistributed, under the publishers' terms.

**Registration.** Open Science Framework [identifier to be added], completed after the
search began (amendment A1).

**Funding, competing interests and author contributions.** [To be completed by the
authors.]

# References

[1] Batstone DJ, Keller J, Angelidaki I, Kalyuzhnyi SV, Pavlostathis SG, Rozzi A, Sanders WTM, Siegrist H, Vavilin VA. The IWA Anaerobic Digestion Model No 1 (ADM1). Water Science and Technology. 2002;45(10):65–73.

[2] Bernard O, Hadj-Sadok Z, Dochain D, Genovesi A, Steyer JP. Dynamical model development and parameter identification for an anaerobic wastewater treatment process. Biotechnology and Bioengineering. 2001;75(4):424–438.

[3] Page MJ, McKenzie JE, Bossuyt PM, et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ. 2021;372:n71.

[4] Rethlefsen ML, Kirtley S, Waffenschmidt S, et al. PRISMA-S: an extension to the PRISMA statement for reporting literature searches in systematic reviews. Systematic Reviews. 2021;10:39.

[5] Tricco AC, Lillie E, Zarin W, et al. PRISMA extension for scoping reviews (PRISMA-ScR): checklist and explanation. Annals of Internal Medicine. 2018;169(7):467–473.

[6] Moher D, Shamseer L, Clarke M, et al. Preferred reporting items for systematic review and meta-analysis protocols (PRISMA-P) 2015 statement. Systematic Reviews. 2015;4:1.

[7] Priem J, Piwowar H, Orr R. OpenAlex: a fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833. 2022.

[8] Cohen J. A coefficient of agreement for nominal scales. Educational and Psychological Measurement. 1960;20(1):37–46.

[9] Wilson EB. Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association. 1927;22(158):209–212.

[10] Wolff RF, Moons KGM, Riley RD, et al. PROBAST: a tool to assess the risk of bias and applicability of prediction model studies. Annals of Internal Medicine. 2019;170(1):51–58.

[11] Whiting PF, Rutjes AWS, Westwood ME, et al. QUADAS-2: a revised tool for the quality assessment of diagnostic accuracy studies. Annals of Internal Medicine. 2011;155(8):529–536.

[12] Downs JJ, Vogel EF. A plant-wide industrial process control problem. Computers & Chemical Engineering. 1993;17(3):245–255.

## Included studies cited in the text

[S1] Bethlehem Abera, Mengesha Mamo, Getachew Bekele, et al. Joint state and parameter estimation for Anaerobic Digestion using PSO - tuned EKF based on the modified AMOCO model. Biomass and Bioenergy. 2026;213:109365-109365. doi:10.1016/j.biombioe.2026.109365

[S9] Arzate Salgado, Juan Antonio. Modeling and simulation of biogas production based on anaerobic digestion of energy crops and manure. DepositOnce. 2019. doi:10.14279/depositonce-8221

[S12] Shadi Attar, Finn Aakre Haugen. Comparison of different state estimator algorithms applied to a simulated anaerobic digestion reactor. Linköping electronic conference proceedings. 2018;153:118-125. doi:10.3384/ecp18153118

[S14] Omirlan Auelbekov, Айнур Козбакова, Kairat Yessentayev, et al. An Internet of Things-Based Multisensor Platform for Biogas Monitoring and Experimental Data Analysis. Inventions. 2026;11(5):92. doi:10.3390/inventions11050092

[S16] Erdal Aydın, Yaman Arkun. Autonomous structural discovery of bioprocess dynamics and kinetics via LLM-driven agents. Chemical Engineering Research and Design. 2026;236:732-749. doi:10.1016/j.cherd.2026.11.058

[S17] Sarafadeen Ayinde Azeez, Danshehu Bagudu Gwandangaji. Modeling Anaerobic Co-digestion of Food Wastes and Cattle Manure in an Industrial Plant: A System Dynamic Approach. Research Square. 2022. doi:10.21203/rs.3.rs-1167800/v2

[S19] Frederik Bade, Elliot Guerra-Blackmer, Alberto Meola, et al. Effect of increasing organic loading rate on hydrolytic enzyme activities and microbial communities during anaerobic digestion of energy crops. Frontiers in Microbiology. 2026;17:1894607-1894607. doi:10.3389/fmicb.2026.1894607

[S27] Dries Boers, Olivier Chapleur, Anders F. Andersson, et al. Comparing the performance of functional versus taxonomic metagenomics for detecting ammonia disturbances in the biogas system. FEMS Microbiology Ecology. 2026;102(5):fiag029. doi:10.1093/femsec/fiag029

[S29] Fabian Bonk, Denny Popp, Sören Weinrich, et al. Intermittent fasting for microbes: how discontinuous feeding increases functional stability in anaerobic digestion. Biotechnology for Biofuels. 2018;11(1):274-274. doi:10.1186/s13068-018-1279-5

[S30] Hanane Bouchareb, Samia Semcheddine, Mohamed Naguib Harmas, et al. Virtual Sensors to Drive Anaerobic Digestion under a Synergetic Controller. Energies. 2019;12(3):430. doi:10.3390/en12030430

[S36] Ernesto Luis Barrera Cardoso. Anaerobic digestion of a very high strength and sulfate-rich vinasse : from experiments to modeling and sustainability assessment. Ghent University Academic Bibliography (Ghent University). 2014.

[S37] Davide Carecci, Giulia Quarta, Arianna Catenacci, et al. Modelling of agro-zootechnical anaerobic co-digestion for full-scale applications. Systems and Control Transactions. 2025;4:2310-2315. doi:10.69997/sct.193145

[S41] Arianna Catenacci, Matteo Grana, Francesca Malpei, et al. Optimizing ADM1 Calibration and Input Characterization for Effective Co-Digestion Modelling. Water. 2021;13(21):3100. doi:10.3390/w13213100

[S42] Arianna Catenacci, Davide Carecci, Alberto Leva, et al. Towards maximization of parameters identifiability: Development of the CalOpt tool and its application to the anaerobic digestion model. Chemical Engineering Journal. 2024;499:155743-155743. doi:10.1016/j.cej.2024.155743

[S47] L. Chen, Tianlong Zheng, Q. CAO, et al. EARLY WARNING OF INSTABILITY DURING MESOPHILIC ANAEROBIC DIGESTION OF CHICKEN MANURE. Applied Ecology and Environmental Research. 2020;18(1):331-343. doi:10.15666/aeer/1801_331343

[S50] Jordi Palatsi Civit. Anaerobic digestion of slaughterhouse waste. Impact of the LCFA inhibition. RECERCAT (Consorci de Serveis Universitaris de Catalunya). 2010.

[S56] Francesco Curreri, Luca Patané, Maria Gabriella Xibilia. RNN- and LSTM-Based Soft Sensors Transferability for an Industrial Process. Sensors. 2021;21(3):823. doi:10.3390/s21030823

[S62] Félix Sylvestre Delory, Peter B. Neubauer, Sören Weinrich. Uncertainty analysis of a simplified anaerobic digestion model applied to dynamic agricultural experimental data. Water Science & Technology. 2025;92(4):610-634. doi:10.2166/wst.2025.104

[S65] Bohdan Derysh, Леся Дубчак, Carsten Wolff, et al. Mathematical model for integrated assessment of daily biogas plant operating modes using industrial production data. Innovative technologies and scientific solutions for industries. 2026. doi:10.30837/2522-9818.2026.3.176

[S67] M DIXON, Julian R. Gallop, S LAMBERT, et al. Experience with data mining for the anaerobic wastewater treatment process. Environmental Modelling & Software. 2006;22(3):315-322. doi:10.1016/j.envsoft.2005.07.031

[S70] Andrés Donoso‐Bravo, María Constanza Sadino-Riquelme, Israel Díaz, et al. Mathematical modelling of in-situ microaerobic desulfurization of biogas from sewage sludge digestion. Biotechnology Reports. 2018;20:e00293-e00293. doi:10.1016/j.btre.2018.e00293

[S71] Andrés Donoso‐Bravo, María Constanza Sadino-Riquelme, Martín Vicencio, et al. How Scheduled Maintenance Affects Anaerobic Digester Supervision Through Modelling: A Practical Approach. Methane. 2024;3(4):561-568. doi:10.3390/methane3040031

[S74] Freddy Durán, Ángel Robles, Juan Bautista Giménez, et al. Modeling the anaerobic treatment of sulfate-rich urban wastewater: Application to AnMBR technology. Water Research. 2020;184:116133-116133. doi:10.1016/j.watres.2020.116133

[S77] Marcelo Leite Conde Elaiuy, Aiduan Li Borrion, Davide Poggio, et al. ADM1 modelling of large-scale covered in-ground anaerobic reactor treating sugarcane vinasse. Water Science & Technology. 2018;77(5):1397-1409. doi:10.2166/wst.2018.013

[S79] Hannah Feldman, Xavier Flores‐Alsina, Pedram Ramin, et al. Modelling an industrial anaerobic granular reactor using a multi-scale approach. Water Research. 2017;126:488-500. doi:10.1016/j.watres.2017.09.033

[S81] Ivet Ferrer, Felícitas Vázquez, Xavier Font. Long term operation of a thermophilic anaerobic reactor: Process stability and efficiency at decreasing sludge retention time. Bioresource Technology. 2010;101(9):2972-2980. doi:10.1016/j.biortech.2009.12.006

[S83] René Alejandro Flores–Estrella, Rubén Fernando Gutiérrez-Hernández, Hugo Alejandro Nájera-Aguilar, et al. Anaerobic Digestion of the Soluble Organic Fraction of Municipal Solid Waste Under Inhibition Conditions: Biomass State Observer and Control. Fermentation. 2026;12(11):507. doi:10.3390/fermentation12110507

[S90] Parsa Ghadermazi, Jorge L. Rico, Ethan Rimmelman, et al. ADToolbox: Incorporating Metagenomics Data for Improved Prediction of Anaerobic Digestion Dynamics. bioRxiv (Cold Spring Harbor Laboratory). 2024. doi:10.1101/2024.07.16.603753

[S94] Silvia Greses, Julie Jimenez, Cristina González-Fernández, et al. Modelling of anaerobic digestion of microalgae biomass: Effect of overloading perturbation. Bioresource Technology. 2024;399:130625-130625. doi:10.1016/j.biortech.2024.130625

[S96] Abdul Hadi. Interpretable Deep Learning for Early Detection of Acidogenic Overload in Industrial Anaerobic Digesters: Moving CNN Models from Prediction to Operator Action. 2026. doi:10.13140/rg.2.2.33438.98882

[S97] Amine Hajji, Younes Louartassi, Mohammed Garoum, et al. Modification and extension of the anaerobic model N°2 (AM2) for the simulation of anaerobic digestion of municipal solid waste. International Journal of Renewable Energy Development. 2023;12(5):913-922. doi:10.14710/ijred.2023.52798

[S100] Simon Hellmann, Terrance Wilms, Stefan Streif, et al. A tutorial to multirate extended Kalman filter design for monitoring of agricultural anaerobic digestion plants. Journal of Process Control. 2026;162:103703-103703. doi:10.1016/j.jprocont.2026.103703

[S101] Simon Hellmann, Leander Lerch, Terrance Wilms, et al. Global Parameter Identification and Uncertainty Quantification of reduced-order ADM1 using Maximum Likelihood Estimation and Bayesian Inference. arXiv. 2026. doi:10.48550/arxiv.2610.19098

[S102] Patrick Hellwig, Ingolf Seick, Nicole Meinusch, et al. Molecular community data meets anaerobic digestion Model 1 (ADM1) – a study about the correlation between metagenome-centric metaproteomics data of a two-step full-scale anaerobic digester and its corresponding mathematical model. Water Research. 2025;292:125272-125272. doi:10.1016/j.watres.2025.125272

[S103] Robert F. Hickey. Early-warning process/control for anaerobic digestion and biological nitrogen transformation processes: Batch, semi-continuous, and/or chemostat experiments. Final report. OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information). 1992. doi:10.2172/10183440

[S106] Yu-Da Hsiao, Jia‐Lin Kang, David Shan‐Hill Wong. Development of Robust and Physically Interpretable Soft Sensor for Industrial Distillation Column Using Transfer Learning with Small Datasets. Processes. 2021;9(4):667. doi:10.3390/pr9040667

[S109] Sooyoung Jang, Taehyun Park, Hyunbean Yi, et al. CausalOpsBench: A Reproducible Interventional-Replay Benchmark for Topology-Aware Operational Incident Response. IEEE Access. 2026;14:107820-107838. doi:10.1109/access.2026.3710824

[S112] Esperanza Jurado, Γεωργία Αντωνοπούλου, Gérasimos Lyberatos, et al. Continuous anaerobic digestion of swine manure: ADM1-based modelling and effect of addition of swine manure fibers pretreated with aqueous ammonia soaking. Applied Energy. 2016;172:190-198. doi:10.1016/j.apenergy.2016.03.072

[S113] Isaías Juárez-Barojas, R. Posada, Alejandro Alvarado-Lassman, et al. Condition-Based Maintenance of an Anaerobic Reactor Using Artificial Intelligence. Electronics. 2023;12(4):799. doi:10.3390/electronics12040799

[S115] Sotirios D. Kalamaras, Georgios Vitoulis, Maria Lida Christou, et al. The Effect of Ammonia Toxicity on Methane Production of a Full-Scale Biogas Plant—An Estimation Method. Energies. 2021;14(16):5031. doi:10.3390/en14165031

[S117] Ifeyinwa Rita Kanu, Thomas J. Aspray, Adebayo J. Adeloye. Understanding And Predicting Foam In Anaerobic Digester. Zenodo (CERN European Organization for Nuclear Research). 2015;9(10):1129-1133. doi:10.5281/zenodo.1110208

[S121] Tina Kegl, Eloísa Torres-Jiménez. Modeling and optimization of biogas production in a batch bioreactor. Renewable Energy and Power Quality Journal. 2024;21(3). doi:10.24084/repqj21.319

[S122] Tina Kegl. Anaerobic digestion BioModel upgraded by various inhibition types. Renewable Energy. 2024;226:120427-120427. doi:10.1016/j.renene.2024.120427

[S125] Abdullah Khan, Rahul Nahar, Hao Chen, et al. FaultExplainer: Leveraging large language models for interpretable fault detection and diagnosis. Computers & Chemical Engineering. 2025;199:109152-109152. doi:10.1016/j.compchemeng.2025.109152

[S126] Donghwan Kim. When LLMs Sit Above Diagnostic Tools: Unrealized Complementarity in Industrial Fault Diagnosis. arXiv. 2026. doi:10.48550/arxiv.2610.05031

[S127] Han Bit Kim, Janghan Lee, Seoyeon Kim, et al. LLM‐Guided Parameter Optimization for Mechanistic CHO Cell Bioreactor Models. Biotechnology and Bioengineering. 2026;123(11):3175-3182. doi:10.1002/bit.70300

[S129] Anne Kleyböcker, Marietta Liebrich, Willy Verstraete, et al. Early warning indicators for process failure due to organic overloading by rapeseed oil in one-stage continuously stirred tank reactor, sewage sludge and waste digesters. Bioresource Technology. 2012;123:534-541. doi:10.1016/j.biortech.2012.07.089

[S130] Anne Kleyböcker, Tobias Lienen, Marietta Liebrich, et al. Application of an early warning indicator and CaO to maximize the time–space-yield of an completely mixed waste digester using rape seed oil as co-substrate. Waste Management. 2013;34(3):661-668. doi:10.1016/j.wasman.2013.11.011

[S131] Adam Kovalovszki, Merlin Alvarado-Morales, Ioannis A. Fotidis, et al. A systematic methodology to extend the applicability of a bioconversion model for the simulation of various co-digestion scenarios. Bioresource Technology. 2017;235:157-166. doi:10.1016/j.biortech.2017.03.101

[S132] D. D. Lee, Terry L. Donaldson. Anaerobic digestion of cellulosic wastes: laboratory tests. OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information). 1984. doi:10.2172/6361748

[S136] B. Liebowitz. Development of monitoring and control technology based on trace gas monitoring. Final report. OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information). 1997. doi:10.2172/527932

[S137] Tobias Lienen, Anne Kleyböcker, Manuel Brehmer, et al. Floating layer formation, foaming, and microbial community structure change in full-scale biogas plant due to disruption of mixing and substrate overloading. Energy Sustainability and Society. 2013;3(1):20. doi:10.1186/2192-0567-3-20

[S139] Yanxin Liu, Ying Jiang, Nasreen Nasar, et al. Improving ADM1 predictions via Bayesian analysis for continuous anaerobic digestion. Journal of Environmental Management. 2026;398:128537-128537. doi:10.1016/j.jenvman.2025.128537

[S140] Marion Longis. Anaerobic digestion and dark fermentation flexibilization using a gradient-based monitoring strategy in a plug-flow reactor. DepositOnce. 2025. doi:10.14279/depositonce-24045

[S141] Antonio Giménez Lorang, José Ramón Vázquez-Padín, Cecilia Dorado-Barragán, et al. Treatment of the Supernatant of Anaerobically Digested Organic Fraction of Municipal Solid Waste in a Demo-Scale Mesophilic External Anaerobic Membrane Bioreactor. Frontiers in Bioengineering and Biotechnology. 2021;9:642747-642747. doi:10.3389/fbioe.2021.642747

[S144] Francisco‐Ronay López‐Estrada. Model-Based Fault Diagnosis Observer Design for Descriptor LPV System with Unmeasurable Gain Scheduling. HAL. 2014. doi:10.13140/2.1.1452.3200

[S145] Francisco‐Ronay López‐Estrada, Jean‐Christophe Ponsart, C.M. Astorga‐Zaragoza, et al. Robust sensor fault estimation for descriptor-LPV systems with unmeasurable gain scheduling functions: Application to an anaerobic bioreactor. International Journal of Applied Mathematics and Computer Science. 2015;25(2):233-244. doi:10.1515/amcs-2015-0018

[S151] Albino Martínez‐Sibaja, C.M. Astorga‐Zaragoza, Alejandro Alvarado-Lassman, et al. Simplified Interval Observer Scheme: A New Approach for Fault Diagnosis in Instruments. Sensors. 2011;11(1):612-622. doi:10.3390/s110100612

[S152] Mehedi Hassan Maruf, Mostafizur Rahman, Md. Mamunur Roshid. A Deep Autoencoder-based Adaptive Control Chart Framework under Weak Supervision for Industrial Anomaly Detection. Journal of Engineering Advancements. 2026. doi:10.38032/jea.2026.04.001

[S156] Silke Merkelbach, Alexander Diedrich, Anna Sztyber, et al. Using Multi-Modal LLMs to Create Models for Fault Diagnosis (Short Paper). DROPS (Schloss Dagstuhl – Leibniz Center for Informatics). 2024;125:31:1-31:15. doi:10.4230/oasics.dx.2024.31

[S159] Jan Moestedt, Jonas Malmborg, Erik Nordell. Determination of Methane and Carbon Dioxide Formation Rate Constants for Semi-Continuously Fed Anaerobic Digesters. Energies. 2015;8(1):645-655. doi:10.3390/en8010645

[S163] Rohit Murali, Benaissa Dekhici, Tao Chen, et al. Modelling anaerobic co-digestion with agricultural feedstock: model validation and cross-reactor verification. Energy Conversion and Management X. 2026;31:102135-102135. doi:10.1016/j.ecmx.2026.102135

[S165] L. Laxmana Naik. An investigation of the potential and the limitations of small-scale biogas in urban Africa. Open University of Cape Town (University of Cape Town). 2019.

[S167] Thu Huong Nguyen, Taira Hidaka. Anaerobic Digestion as an Electron Economy: An Objective-Oriented Electron Allocation Framework. Research Square. 2026. doi:10.21203/rs.3.rs-11526768/v1

[S172] Magela Odriozola, Edo Abraham, Maria Lousada-Ferreira, et al. Identification of the Methanogenesis Inhibition Mechanism Using Comparative Analysis of Mathematical Models. Frontiers in Bioengineering and Biotechnology. 2019;7:93-93. doi:10.3389/fbioe.2019.00093

[S176] Dimitra Theodosi Palimeri, F Mousouri, Κωνσταντίνα Παπαδοπούλου, et al. Anaerobic Treatment of Potato Processing Wastewater in an Upflow Anaerobic Sludge Blanket Reactor and Ex Situ Biomethanation in a Trickle Bed Reactor. Sustainability. 2026;18(18):9465. doi:10.3390/su18189465

[S181] Antoine Picard-Weibel, Gabriel Capson‐Tojo, Benjamin Guedj, et al. Bayesian uncertainty quantification for anaerobic digestion models. Bioresource Technology. 2023;394:130147-130147. doi:10.1016/j.biortech.2023.130147

[S183] Daniela Platošová, Jiří Rusín, Jan Platoš, et al. Case Study of Anaerobic Digestion Process Stability Detected by Dissolved Hydrogen Concentration. Processes. 2021;9(1):106. doi:10.3390/pr9010106

[S184] Daniela Platošová, Jiří Rusín, Radek Svoboda, et al. Will Dissolved Hydrogen Reveal the Instability of the Anaerobic Digestion Process?. Processes. 2025;13(1):126. doi:10.3390/pr13010126

[S186] Davide Poggio, Mark Walker, W. Nimmo, et al. Modelling the anaerobic digestion of solid organic waste – Substrate characterisation method for ADM1 using a combined biochemical and kinetic parameter estimation approach. Waste Management. 2016;53:40-54. doi:10.1016/j.wasman.2016.04.024

[S187] Simon Poirier, Sébastien Dejean, Cédric Midoux, et al. Integrating independent microbial studies to build predictive models of anaerobic digestion inhibition by ammonia and phenol. bioRxiv (Cold Spring Harbor Laboratory). 2020. doi:10.1101/2020.03.16.993220

[S193] Mariana Erthal Rocha, Thais Carvalho Lazarino, Gabriel Marcos Vieira Oliveira, et al. Analysis of biogas production from sewage sludge combining BMP experimental assays and the ADM1 model. PeerJ. 2024;12:e16720-e16720. doi:10.7717/peerj.16720

[S198] José Ángel Rubio, José Luis García Morales, L.I. Romero, et al. Modelization of anaerobic processes during co-digestion of slowly biodegradable substrates. Chemosphere. 2020;250:126222-126222. doi:10.1016/j.chemosphere.2020.126222

[S203] Mariane Yvonne Schneider, Viviane Furrer, Eleonora Sprenger, et al. Benchmarking Soft Sensors for Remote Monitoring of On-Site Wastewater Treatment Plants. Environmental Science & Technology. 2020;54(17):10840-10849. doi:10.1021/acs.est.9b07760

[S206] Justin Shih, Ato Fanyin-Martin, Edris Taher, et al. Implementation and process analysis of pilot scale multi-phase anaerobic fermentation and digestion of faecal sludge in Ghana. Gates Open Research. 2017;1:10-10. doi:10.12688/gatesopenres.12754.1

[S216] Ivan Francisco Yupanqui Tello, Daniel Coutinho, Alain Vande Wouwer. Extended Kalman Filter Design for Semilinear Distributed Parameter Systems with Application to Anaerobic Digestion. SYSTEM THEORY CONTROL AND COMPUTING JOURNAL. 2021;1(1):95-103. doi:10.52846/stccj.2021.1.1.18

[S220] Sofia Tisocco, Sören Weinrich, Henrik Bjarne Møller, et al. Machine learning vs. ADM1: Reliable biogas prediction with minimal data requirements in full-scale plants. Environmental Science and Ecotechnology. 2026;29:100662-100662. doi:10.25974/fhms-19940

[S222] Shuo Tong, Han Liu, Runyuan Guo, et al. A text-based knowledge-embedded soft sensing modeling approach for industrial process tasks based on large language model. Control Engineering Practice. 2026;177:107208-107208. doi:10.1016/j.conengprac.2026.107208

[S224] Martin Uray, Saverio Messineo, Roland Kwitt, et al. Exploring Zero-Shot Foundation Models for Multivariate Time Series Anomaly Detection. arXiv. 2026. doi:10.48550/arxiv.2607.12454

[S225] E Valdés, David Gabriel, Daniel González, et al. Modelling the long-term dynamics and inhibitory effects of crude glycerol impurities in a methanogenic and sulfidogenic UASB bioreactor. Water Research. 2025;274:123158-123158. doi:10.1016/j.watres.2025.123158

[S226] Rommel Angel Mayorga Vargas, Yoisdel Castillo Álvarez, Reinier Jiménez Borges, et al. Integrated Methodological Framework for Small-Scale Anaerobic Biodigesters: Traceability Between Design, Operation, and Sustainability. AgriEngineering. 2026;8(7):285. doi:10.3390/agriengineering8070285

[S228] G.E. Vera-Perez, Ricardo Domínguez-Puerto, Artemio Pérez-López, et al. Modelling the perturbation effects of the chicken litter overloading shocks on long-term semicontinuous anaerobic digesters. Revista Mexicana de Ingeniería Química. 2023;22(3):1-27. doi:10.24275/rmiq/ia23168

[S241] Christian Wolf. Simulation, optimization and instrumentation of agricultural biogas plants. Maynooth University ePrints and eTheses Archive (Maynooth University). 2013. doi:10.13140/2.1.4875.2641

[S242] Yiran Wu, Adam Kovalovszki, Jiahao Pan, et al. Early warning indicators for mesophilic anaerobic digestion of corn stalk: a combined experimental and simulation approach. Biotechnology for Biofuels. 2019;12(1):106-106. doi:10.1186/s13068-019-1442-7

[S243] Anthony Wu. Process modelling with limited data : application studies in waste treatment and pharmaceutical processes. University of Surrey Open Research repository. 2020. doi:10.15126/thesis.00851912

[S245] İlkay Yelmen, Metin Zontul, Halit Bakır, et al. Uncertainty-Calibrated Fault Diagnosis with XAI-Grounded LLM Explanations. Sensors. 2026;26(23):7478. doi:10.3390/s26237478

[S252] [no author listed]. A Text-Based Knowledge-Embedded Soft Sensing Modeling Approach for General Industrial Process Tasks Based on Large Language Model. arXiv. 2025.

[S258] [no author listed]. Infrequent adverse event prediction in low carbon energy production using machine learning. arXiv. 2020.

[S261] [no author listed]. Modification and experimental calibration of ADM1 for modelling the anaerobic digestion of solid wastes in demand driven applications. White Rose eTheses Online (University of Leeds, The University of Sheffield, University of York). 2015.

[S267] [no author listed]. THE APPLICATION OF BILINEAR COLLABORATIVE TRANSFER LEARNING IN BLAST FURNACE ANOMALY DETECTION. 2025. doi:10.24507/ijicic.21.06.1791


Supplementary Table S1 (`supplementary_S1_v2.csv`) lists all 268 included reports with
their characteristics, appraisal answers and whether their data were extracted.

# Appendix A. Search strings

The concept blocks, with the syntax of each source, are in `search/README.md`. The exact
string sent in each run, with its date, time, limits and count, is in
`search/search_log.csv`. Both are in the deposit.

**The four searches, written in Scopus syntax:**

- **C:** ( TITLE-ABS ( A ) OR AUTHKEY ( A ) ) AND ( TITLE-ABS ( B1 OR B2 OR B3 ) OR
  AUTHKEY ( B1 OR B2 OR B3 ) ) AND LANGUAGE ( english ) AND ( DOCTYPE ( ar ) OR DOCTYPE (
  cp ) OR DOCTYPE ( re ) ). It was sent to the Scopus API as three parts, A AND B1, A AND
  B2 and A AND B3.
- **M1:** W AND FDD.
- **M2:** P AND F AND D, from 2017.
- **M3:** P AND S2R AND D.

**The blocks:**

- **A:** "anaerobic digest\*" OR "anaerobic co-digest\*" OR "anaerobic codigest\*" OR
  "sludge digest\*" OR "biogas plant\*" OR "biogas production" OR "biogas reactor\*" OR
  "anaerobic reactor\*" OR "anaerobic treatment" OR "anaerobic process\*" OR "ADM1" OR
  "anaerobic digestion model\*" OR biomethanation OR UASB OR "upflow anaerobic sludge".
- **B1:** "fault detect\*" OR "fault diagnos\*" OR "fault isolat\*" OR "fault identif\*"
  OR "fault toleran\*" OR "sensor fault\*" OR "sensor failure\*" OR "sensor drift" OR
  "anomaly detect\*" OR "outlier detect\*" OR abnormal\* OR diagnos\* OR "process
  monitoring" OR "on-line monitoring" OR "online monitoring" OR "monitoring and control"
  OR "early warning" OR "warning indicator\*" OR "state indicator\*" OR "stability
  indicator\*" OR "instability detect\*" OR "process instabilit\*" OR "process
  imbalance\*" OR "process disturbance\*" OR "process upset\*" OR "process failure\*" OR
  "failure detect\*" OR supervision OR "soft sensor\*" OR "software sensor\*" OR "virtual
  sensor\*" OR "state estimat\*" OR observer\* OR "data reconciliation" OR "data
  validation".
- **B2:** calibrat\* OR recalibrat\* OR "parameter estimat\*" OR "parameter identif\*" OR
  identifiab\* OR "model identif\*" OR "system identif\*" OR "model validation" OR "model
  fitting" OR "kinetic parameter\*" OR "uncertainty quantif\*" OR "parameter
  uncertaint\*" OR "sensitivity analys\*" OR bayesian OR "data assimilation" OR "Kalman
  filter\*" OR "digital twin\*" OR "model updat\*" OR "inverse problem\*".
- **B3:** "machine learning" OR "deep learning" OR "neural network\*" OR "artificial
  intelligence" OR "data-driven".
- **W:** "wastewater treatment" OR "activated sludge" OR "water resource recovery" OR
  "sewage treatment" OR WWTP\* OR WRRF\*.
- **FDD:** "fault detect\*" OR "fault diagnos\*" OR "fault isolat\*" OR "anomaly
  detect\*" OR "sensor fault\*".
- **P:** "process industr\*" OR "chemical process\*" OR "industrial process\*" OR
  "process systems" OR "Tennessee Eastman" OR bioprocess\* OR bioreactor\* OR "wastewater
  treatment" OR "anaerobic digest\*".
- **F:** "foundation model\*" OR "large language model\*" OR LLM\* OR "pretrained
  transformer\*" OR "pre-trained transformer\*".
- **D:** "fault detect\*" OR "fault diagnos\*" OR "anomaly detect\*" OR "soft sensor\*"
  OR "parameter estimat\*" OR "model calibration" OR "system identif\*" OR "process
  monitoring".
- **S2R:** "sim-to-real" OR "simulation-to-real" OR "simulated data" OR "synthetic data"
  OR "simulation-based inference" OR "amortized inference" OR "trained on simulat\*" OR
  "domain adaptation" OR "transfer learning".

**Other sources.** OpenAlex has no wildcards, so its word forms are written out in full
(`search/blocks_openalex.py`; the string run is in the log). PubMed used [tiab] with
english[la]. arXiv searched all fields.

# Appendix B. Files of the deposit

| File | What it holds |
|---|---|
| `protocol.md` | Protocol version 1.0 with amendments A1–A14 |
| `search/` | Strings, search log, discarded trial log, search scripts |
| `records/records.csv` | The 7,242 merged records with identifiers and sources |
| `screening/` | Every pass's decision with its criterion and reason; adjudications; audit samples; stage reports |
| `citation/` | Citation-search candidates and decisions, both passes, full-text decisions |
| `fulltext/` | Retrieval status of every report sought, and the retrieval scripts |
| `extraction/` | The extraction forms of both passes, with corrections; round reports |
| `synthesis/` | Tables of versions 1 and 2 and the scripts that compute them |
| `report/v2/` | Flow counts, included reports, reports not retrieved, audit outcomes |
| `paper/` | Manuscript, figures, Supplementary Table S1, build scripts |
| `prisma/` | PRISMA 2020, PRISMA-S and PRISMA-ScR checklists completed for this review |

: Table 13. Contents of the deposit.
