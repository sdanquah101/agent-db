---
title: "Fault diagnosis and model calibration of anaerobic digesters from plant data: a systematic review with a scoping review of transferable methods"
author: "[Authors and affiliations to be added]"
date: "Draft of 10 December 2026 (review version 1)"
---

# Abstract

**Background.** When a dynamic model of an anaerobic digester stops matching its plant, the
cause may be a faulty sensor, a feed that differs from the one assumed, a reactor state
that has drifted, a changed kinetic parameter, or a wrong model structure. Only the fourth
calls for recalibrating kinetics. Fault diagnosis and model calibration are usually
studied apart. We reviewed how each has been done, on what data and with what tests, and
whether any study links the two.

**Methods.** Systematic review with a scoping arm, following a protocol made public before
the search (PRISMA 2020, PRISMA-S, PRISMA-ScR). OpenAlex, Scopus, PubMed and arXiv were
searched on 8 December 2026, with backward and forward citation searching. Screening,
extraction and appraisal were done by an AI system in two independent passes with
adjudication and an audit of exclusions. Appraisal used a checklist adapted from PROBAST
and QUADAS-2. Synthesis was narrative, with evidence maps.

**Results.** Of 13,224 records (7,242 after deduplication, 7,157 screened), 2,209 went to full text.
Full texts could be obtained for 465 of the 2,458 reports sought; 2,022 remain to be
retrieved. Citation searching added 5,232 records. We included and extracted 163 studies:
144 in the core review (53 on diagnosis, 98 on calibration, 10 on both) and 19 reports in
the scoping arm. Diagnosis was tested mostly on laboratory or pilot reactors with induced
overloads (27 of 53) or in simulation (11). Four studies used recorded faults at full
scale, and none injected faults into full-scale data. Four studies considered sensor
faults, and none treated model structure as a fault. 45 of 53 methods
needed measurements beyond routine plant instrumentation, 18 reported any result on
fault-free data and 2 could decline to answer. Of 98 calibration studies, 15 examined
identifiability, 14 reported parameter uncertainty, 2 treated uncertainty in feed
composition, and 30 validated on data not used for fitting. No study tested a procedure
that decides the cause of a mismatch before refitting. The scoping arm found recent,
mixed evidence for pretrained general models in process monitoring, mostly on the
Tennessee Eastman simulation.

**Conclusions.** Evidence for diagnosing digester faults from routine full-scale data is
thin, and the step that would separate sensor, feed and state problems from parameter
change before recalibration is missing. The field needs benchmarks with known fault
causes, routine variables, scored fault-free periods and the option to abstain. These
findings rest on the openly accessible part of the literature; most eligible reports
could not yet be read.

**Keywords:** anaerobic digestion; ADM1; fault detection and diagnosis; model calibration;
identifiability; systematic review

**Registration.** Protocol: `docs/review/protocol.md` in the project repository, made public on
7 December 2026 before the search; Open Science Framework registration completed afterwards.

# 1. Introduction

Mechanistic models of anaerobic digestion, above all the IWA Anaerobic Digestion Model No. 1
(ADM1) [1] and reduced models such as AM2 [2], are used to design digesters, to train
operators and increasingly as the core of model-based monitoring. A model fitted once does
not stay fitted. Over months, its predictions drift from the plant's measurements, and the
modeller must decide what to do. The usual response is to recalibrate kinetic parameters.
That is correct only if the plant's kinetics have changed. A mismatch can equally come
from a drifting or failed sensor, from a feed whose composition differs from the one the
model was given, from a reactor state that has moved (accumulated acids, lost alkalinity,
washed-out biomass), or from a model structure that does not represent what is happening.
Refitting kinetics to a sensor fault produces a model that is wrong in a new way.

Two bodies of work bear on this decision. One is process monitoring and fault diagnosis of
digesters: early-warning indicators, statistical process monitoring, observers and soft
sensors, expert systems and, recently, machine learning. The other is calibration and
identification of digestion models. Reviews exist of each, but as far as we know none is a
systematic review with a public protocol, and none asks whether the two are connected: does
any method decide what kind of mismatch it faces before recalibrating?

This review answers four questions for anaerobic digestion. Q1: which methods detect and
diagnose faults and abnormal conditions, and which kinds of cause do they distinguish?
Q2: what data do they need, and how were they tested? Q3: how are dynamic models
calibrated and recalibrated against plant data, with what treatment of identifiability,
uncertainty and feed composition? Q4: which studies connect diagnosis and calibration?
A scoping arm (Q5) maps methods from wastewater treatment and the process industries that
train on simulated data, build on pretrained general models, or test transfer between
plants, because these are candidate ingredients for a system that diagnoses digesters
from routine data.

# 2. Methods

## 2.1 Protocol and reporting

The review followed a protocol written before the search and made public in the
project's repository on 7 December 2026, before the formal search on 8 December. Open
Science Framework registration was completed after the search began, so the review is not
described as prospectively registered. Reporting follows PRISMA 2020 [3] and PRISMA-S [4],
and PRISMA-ScR [5] for the scoping arm; the protocol followed PRISMA-P [6]. Nine
amendments (A1 to A9) are listed with dates and reasons in the protocol. The most
consequential is A9: on the lead author's instruction, this version was closed on the
evidence that could be read on 9 to 10 December 2026, and reports not obtained are
reported as sought but not retrieved.

## 2.2 Eligibility

**Core review.** Included were studies of anaerobic digestion at any scale, real or
simulated (I1). They had to detect, isolate or diagnose faults, anomalies, instability or
sensor errors, or calibrate, identify or recalibrate a dynamic mechanistic or hybrid model
against time-series data (I2). They had to be primary research with a result (I3), in
English with a full text (I4). The first applicable of ten exclusion criteria was
recorded: other process (E1); neither task (E2); prediction only (E3); curve fitting to
batch assays only (E4); instrument work only (E5); no data (E6); review or abstract only
(E7); not in English (E8); full text not obtained (E9); duplicate report (E10).

**Scoping arm.** Included were studies of wastewater, bioprocess or process-industry plants
doing fault diagnosis, soft sensing for monitoring or model calibration. They had to use
at least one of: training on simulated data with testing on real data; a pretrained
general-purpose model; or testing on a plant other than the development plant.

## 2.3 Information sources and search

OpenAlex, PubMed and arXiv were searched through their public interfaces, and Scopus
through its search API, on 8 December 2026. The core search combined a process block with
diagnosis, calibration and learned-model blocks, in titles, abstracts and author keywords.
Four smaller searches served the scoping arm. Full strings and counts are in the
repository (`docs/review/search/`). Web of Science, planned in the protocol, was not
searched for this version. Backward and forward citation searching of the included studies
was done through OpenAlex [7].

## 2.4 Selection

Screening was done by an AI system (Claude, Anthropic) working under the protocol, in two
independent passes per record. The second pass saw the criteria in a different order and
was told to argue for inclusion when in doubt. At title and abstract, any doubt sent a
record forward. At full text, disagreements were settled by a third, adjudicating pass
that had to cite a criterion. A calibration round of 150 records preceded screening.
Records without an abstract were screened on title alone and excluded only when the title
itself met a criterion. A random 5 % of exclusions was re-read blind at full text as an
audit, drawn separately for exclusions on title alone. Agreement is reported as raw
agreement and Cohen's kappa [8]; audit results carry Wilson score intervals [9].

Full texts were obtained from open-access copies found through OpenAlex, Semantic Scholar,
Europe PMC and arXiv. Open copies held by the Consensus service were read in place and
not stored.

## 2.5 Data extraction and appraisal

One form per study recorded:

- identity;
- process and scale;
- data, including which variables go beyond routine full-scale instrumentation and whether
  data and code are open;
- diagnosis: task; causes considered, mapped to sensor, feed, state, parameter or
  structure; how the true cause was known; method; test design; metrics; behaviour on
  fault-free data; ability to abstain;
- calibration: model, parameters, method, identifiability, feed and initial state,
  uncertainty, validation, recalibration;
- any link between the two;
- the authors' stated limits.

A first pass filled the form from the full text. A second, independent pass checked every
field against the full text and recorded each correction. Appraisal used a checklist
written for the review with items adapted from PROBAST [10] and QUADAS-2 [11]. There were
seven items for diagnosis (D1 to D7) and seven for calibration (C1 to C7), answered yes,
partly, no or unclear, each with its supporting passage. No study was excluded on
appraisal and no summary score was computed.

## 2.6 Synthesis

Synthesis was narrative, with structured tables and two evidence maps. The first map
crosses the cause considered with the level of test: simulated only; laboratory or pilot
with induced faults; full scale with injected faults; full scale with recorded real
faults. The second crosses the calibrated model with calibration practice. There was no
meta-analysis, because the studies use different plants, faults and metrics. All tables
and figures are generated by scripts from the extraction file.

# 3. Results

## 3.1 Study selection

Figure 1 shows the flow of records.

- **Title and abstract.** The searches returned 13,224 records: 7,242 after removing
  duplicates, and 7,157 after setting aside 85 that were not research reports. Of these,
  2,209 went to full text. Agreement between the two passes was 95.6 % to 97.8 % (kappa
  0.91 to 0.94, forward against exclude).
- **Audit.** None of 50 abstract-stage exclusions re-read on full text was eligible (95 %
  interval 0 % to 7.1 %).
- **Full text.** Of 2,458 reports sought, including audit records, 384 were obtained open
  access and 81 were read through Consensus. Agreement on full text was 96.4 % (kappa
  0.92) for the open texts and 90.5 % (kappa 0.67) for those read through Consensus.
  2,022 reports could not yet be retrieved or read twice and are listed for the next
  version. Of the 465 reports read, 145 were included and extracted. Another 49 were
  included through Consensus but could not yet be extracted.
- **Citation searching.** Citation searching added 5,232 records (97.0 % agreement, kappa
  0.86), of which 731 went to full text. Open texts were found for 27 of the 92 judged
  includable by at least one pass, and 18 of them were included. So 18 of the 163
  extracted studies (11 %) were found only by citation searching.

![PRISMA 2020 flow diagram. Counts are computed from the screening files.](figures/fig1_prisma.png){width=95%}

## 3.2 Characteristics of the included studies

The 144 core studies were run at laboratory scale (70), pilot scale (18), full scale (14),
mixed scales (22) or in simulation only (18). 89 used measured data, 16 simulated data and
39 both. 84 were mesophilic and 10 thermophilic. More than a third (55) were published
from 2023 on (Figure 4). 53 diagnose faults, 98 calibrate models and 10 do both.
Supplementary Table S1 lists every included study with its appraisal answers.

## 3.3 Fault diagnosis (Q1, Q2)

**What is tested, and where.** Figure 2 crosses the cause each diagnosis study considers
with the level at which it was tested. The typical study overloads a laboratory or pilot
reactor (organic or hydraulic load, a feed change, an inhibitor) and shows that an
indicator or model detects the resulting acidification. In almost every case the fault
is a feed event or a change of state.

Four studies address sensor faults: an interval observer for instrument faults
{S:R1d360702b3}; condition-based maintenance with a neural network {S:R6ad1327ee6}; an
observer estimating sensor faults on a simulated reactor {S:W2143326070}; and the
field-monitoring thesis described below {S:W3003726546}. None treats a wrong model structure as a fault to be diagnosed.

Only four studies use recorded faults at full scale:

- a machine-learning study of infrequent adverse events at a biogas plant {S:R77fd1a9a8a};
- a thesis on agricultural biogas plants with learned soft sensors {S:Rb035bdf837};
- a thesis applying statistical process monitoring to limited plant data {S:Rd1a54a9e03};
- a thesis that monitored pH remotely on about ten small field digesters and traced the
  instability episodes to feeding {S:W3003726546}.

No study injects known faults into full-scale data, which is the cheapest way to obtain
ground truth at scale.

![Diagnosis studies by cause considered and level of test. A study counts once per cause it considers.](figures/fig2_evidence_map.png){width=90%}

**Methods.** The diagnosis methods were observers or other model-based methods (13), rule-based or expert
systems (9), neural networks (7), principal component analysis and related statistical
monitoring (6), other machine learning (6), and single indicators or indices (12).

**How they were tested.** Figure 3 summarises the appraisal. Test data were separate
from the data used to build or tune the method in only 5 studies (17 partly). Behaviour on
fault-free data was fully reported in 2 (23 partly). A simpler baseline on the same data
was used in 21, and variability over repeated runs or events reported in 5. Two methods
can decline to answer {S:R13c819b393}{S:W3003726546}; in the second, a person makes the
diagnosis after an alarm.
45 of 53 methods need measurements beyond routine full-scale instrumentation, most often
volatile fatty acids at high frequency, microbial community data or special probes. Data
are open in 7 studies and code in 4.

![Appraisal answers per item, as a share of the diagnosis (D1 to D7) and calibration (C1 to C7) studies. Shares may not reach 100 % where an item was not applicable.](figures/fig3_appraisal.png){width=95%}

## 3.4 Model calibration (Q3)

98 core studies calibrate a model: ADM1 (28), a reduced ADM1 (24), AM2 (9) or another
model (37). Most adjust a few parameters by least squares or by hand against
biogas, methane, volatile fatty acid or COD series.

| Model | Studies | Identifiability examined | Validated on held-out data | Parameter uncertainty | Feed uncertainty addressed | Compared with default model |
|---|---|---|---|---|---|---|
| ADM1 | 28 | 13 | 15 | 10 | 11 | 17 |
| Reduced ADM1 | 24 | 9 | 14 | 6 | 12 | 9 |
| AM2 | 9 | 6 | 4 | 3 | 3 | 0 |
| Other | 37 | 10 | 15 | 8 | 8 | 8 |

: Table 1. Calibration practice by model: number of studies answering yes or partly.

Across the 98 calibration studies, answered yes (with partly in brackets):

- identifiability was examined in 15 (23);
- the model was validated on data not used for fitting in 30 (18);
- parameter uncertainty was reported in 14 (13);
- uncertainty in the feed characterisation was addressed in 2 (32);
- the fitted model was compared with the default or uncalibrated model in 19 (15).

33 studies recalibrate, or say when they would. Data are open in 8 studies and code in
10. Calibration with identifiability analysis, uncertainty and held-out validation
together is rare. One example is a full-scale vinasse reactor in which two parameters
were estimated with standard errors and cross-validated on a second year of data
{S:W2783451976}.

## 3.5 Linking diagnosis and calibration (Q4)

Ten studies do both tasks, and 63 of 144 core studies say something about where a
model–plant mismatch came from. Read one by one, nearly all of these are attributions made
after the fact and in words, such as "the misfit after day 75 is probably due to a pH
drop not in the model". A few act on an attribution before refitting:

- a stepwise check after maintenance ruled out acidification and adjusted initial
  conditions before kinetics, and so found a heating fault {S:R466c61d2ca};
- a symptom matrix points to one sensor {S:R1d360702b3};
- a solids mismatch was attributed to settling and a clarifier added to the model rather
  than rates refitted {S:R935c864160};
- periods with measurement drift or unmeasured substrate change were excluded rather than
  refitted {S:Rb035bdf837}.

**No study tests a procedure that decides between sensor, feed, state, parameter and
structure before recalibration.** Tests on a second plant are rare. Learned models
applied across studies performed poorly {S:R5d93b50915}, and one calibration was checked
on a parallel digester {S:R86abf66e1a}.

## 3.6 Scoping arm (Q5)

The 19 reports cover 18 studies, mostly from 2025 and 2026 and mostly tested on the
Tennessee Eastman simulation [12]. Ten build on pretrained general models: language models
as diagnostic assistants or soft sensors, and time-series foundation models. Three
transfer from simulation to real data, and two test transfer across plants.

The results are mixed:

- A zero-shot time-series foundation model lost to simple baselines for anomaly detection
  (F1 0.48 against 0.83) {S:R5e442e90cd}.
- A language model placed above a fitted diagnostic specialist improved on the language
  model alone, but stayed below the specialist {S:R4bd78a6072}.
- Language models reading principal-component contributions named 7 to 9 of 11 faults
  among their top three {S:Rd0d681235a}.
- In wastewater, a pH-based soft sensor transferred between plants without retuning (79 %
  to 94 % accuracy), while a dissolved-oxygen one needed retuning {S:Rdff94ada2e}.
- Pretraining on simulation helped soft sensors most when real data were scarce
  {S:R84f2ff6dd2}.

None of these methods has been applied to anaerobic digestion.

## 3.7 Reporting bias

61 of 144 core studies report some negative result. Failed methods are seldom published,
so the scarcity of reported failures is not evidence of success.

![Core studies with a diagnosis or calibration task by period of publication.](figures/fig4_over_time.png){width=80%}

# 4. Discussion

## 4.1 Principal findings

Digester fault diagnosis has been shown many times to detect acidification after a
deliberate overload of a small, richly instrumented reactor. It has hardly been shown on
routine full-scale data with real faults. Almost no study reports the false-alarm rate on
normal operation that an operator would need. Sensor faults, the most common practical
cause of a wrong model input, have four studies, and structural error none.

Calibration of ADM1 and its relatives is common. Examining identifiability, reporting
uncertainty and validating on held-out data are not, and uncertainty in feed composition
is almost never treated, even though the feed is often the least known input.

The decision this review started from is discussed after the fact in many papers and
answered by a tested method in none: whether a mismatch is a sensor, feed, state, parameter
or structural problem, settled before deciding to refit.

## 4.2 Implications

A credible test of a diagnosis-before-recalibration method needs:

- data whose fault causes are known, which full-scale data rarely provide unless faults
  are injected or simulated;
- variables a working plant actually records;
- scoring on fault-free periods;
- the option to abstain when the data cannot support an answer;
- for calibration, held-out evaluation with identifiability examined.

None of these is standard in the literature reviewed. The scoping arm shows that
pretrained models are being tried for process diagnosis with mixed results against simple
baselines. Any evaluation of such methods should therefore include strong, simple,
scripted baselines.

## 4.3 Strengths and limitations

The review has several strengths:

- It followed a protocol made public before the search.
- Every query, record and decision, with its reason, is public.
- Each stage used two independent passes, an audit of exclusions and field-by-field checking
  of extraction.

It also has serious limitations:

- **Most eligible reports were not read.** 2,022 of 2,458 reports sought are not yet
  retrieved or finished, nor are 704 of the 731 records sent to full text by citation
  searching. Open-access papers are newer and not a random sample, so the counts may not
  hold for the rest. That 11 % of included studies came only from citation searching shows
  the database searches also missed relevant work.
- **Screening, extraction and appraisal were done by one AI model** in independent passes,
  not by two people. Agreement between passes measures consistency, not correctness, and no
  human has yet re-checked a sample. Verification sheets are ready.
- **Web of Science was not searched**, and citation searching was done once.
- **The protocol was registered only after the search began.**
- **The appraisal checklist is the review's own.** "Partly" answers dominate some items.
- **The mapping of faults to five causes and of tests to levels is ours.**

## 4.4 Conclusions

On the openly accessible evidence:

- fault diagnosis of full-scale digesters from routine data with known causes is rare;
- sensor and structural faults are almost unstudied;
- no method decides what kind of mismatch it faces before recalibrating.

The next version of this review will add the reports that could not be read for this one.

# Declarations

**Use of AI.** Searching the open sources, screening, data extraction, appraisal and the
drafting of this manuscript were carried out by Claude (Anthropic), an AI system, under the
protocol, with every decision recorded with its reason. The authors are responsible for
the review, may overrule any decision, and will verify a random sample of decisions before
submission.

**Data and code availability.** All search strings, records, screening decisions,
extraction forms, analysis scripts and figures are in the project repository under
`docs/review/`. Abstracts and full texts are not redistributed.

**Funding, competing interests, author contributions.** [To be completed by the authors.]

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

{CITED_STUDIES}

Supplementary Table S1 (`supplementary_S1_included_studies.csv`) lists all 163 included
studies with their characteristics and appraisal answers.
