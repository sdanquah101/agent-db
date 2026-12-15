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
  ({S:W199291196}, {S:W2143326070});
- a preprint and the published article of one scoping-arm study ({S:Ra6abc4ac0d},
  {S:Re6cfd6a838}).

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
| Three included technical reports (I4 names no reports) | [Lead author's ruling to be recorded; counted as included in this draft] | {S:Ra2a90232d5}, {S:R9b4fc484c5}, {S:Red465df7e1} |
| Thesis {S:R40b1269d4b} included on its whole text, while the article it is built on was excluded under E5 in round 1 | [Ruling to be recorded; counted as included in this draft] | One study |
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
