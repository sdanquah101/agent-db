# Fault diagnosis and model calibration for anaerobic digestion: a systematic review, with a scoping review of transferable methods

**Version 1 (9 December 2026): the open-access evidence.** This version was closed on the
lead's instruction on the evidence that could be read on 9 December 2026 (protocol
amendment A9). Most eligible reports were sought but not retrieved; they are listed, and
the review will be reissued as version 2 when they are supplied. Read every count below
with that in mind.

## Abstract

**Background.** A dynamic model of an anaerobic digester drifts away from its plant for
one of five reasons: a sensor is wrong, the feed is not what the model assumes, the
reactor's state has moved, a parameter has changed, or the model's structure is wrong.
Only the fourth calls for recalibrating kinetics. We asked how fault diagnosis and model
calibration of anaerobic digestion have been done, on what data, and how well they were
tested, and whether any study connects the two.

**Methods.** Protocol written before the search and made public before it (registration
completed afterwards). OpenAlex, PubMed, arXiv and Scopus searched on 8 December 2026;
backward and forward citation searching through OpenAlex (5,232 further records). Two independent screening
passes by an AI system at each stage, adjudication of disagreements, an audit of
exclusions; extraction and appraisal (a checklist adapted from PROBAST and QUADAS-2) by
one pass, checked field by field against the full text by a second. Narrative synthesis
with evidence maps; no meta-analysis.

**Results.** 13,224 records, 7,242 after deduplication; 2,209 went to full text. Of the
2,458 reports sought (including audit samples), 384 open-access texts were obtained and 63
more were read in full through Consensus; 2,022 remain to be retrieved or finished. Citation searching added 5,232 records; 731 went
to full text, of which the 27 openly available among the 92 most likely were read and 18
included. 163 studies were included and fully extracted (144 core, 19 scoping arm), and 49
more were included through Consensus and await extraction. Of the 144 core studies, 53
diagnose faults and 98 calibrate models; only 10 do both. **Diagnosis rests on laboratory
and pilot reactors with induced overloads (27 of 53 studies) or on simulation (11); only 4
studies use recorded faults at full scale, and none injects faults into full-scale data.**
Sensor faults are considered by 4 studies and structural error by none. 45 of 53 diagnosis
methods need measurements beyond routine plant instrumentation; 18 report any result on
fault-free data and 2 can decline to answer. Calibration (ADM1 28, reduced ADM1 24, AM2
9, other models 37) rarely examines identifiability (15 yes, 23 partly, of 98), reports
parameter uncertainty (14 yes) or treats uncertainty in feed composition (2 yes); 30 of 98
test the model on data not used for fitting (18 more partly). Data are open in 8 and code
in 10 calibration studies. No study attributes a model–plant mismatch to one of the five causes
by a tested procedure before deciding to refit; attributions are almost always made after
the fact and in words. The scoping arm finds a young literature (most from 2025 to 2026)
on pretrained language and time-series models for process monitoring, mostly on the
Tennessee Eastman benchmark, with mixed results against simple baselines.

**Conclusions.** The evidence for diagnosing digester faults from routine full-scale data
is thin, and the step that would tell a sensor, feed or state problem from a parameter
change before refitting is missing from the literature. Benchmarks with known causes, on
routine variables, with fault-free periods and a way to abstain, are what the field lacks.

## 1. Introduction

Two literatures bear on keeping a digester model useful in operation. One monitors
digesters and diagnoses faults: early-warning indicators, statistical process monitoring,
observers and soft sensors, learned classifiers. The other calibrates models, mostly ADM1
and its reductions, against plant data. They are usually reviewed apart. A model that no
longer matches its plant may be wrong because the plant has changed or because the data
or the feed description are wrong, and only one of these is fixed by refitting kinetics.
This review asks what has been done in each literature, how it was tested, and whether
any study joins them (questions Q1 to Q4 of the protocol); and, as a scoping review,
which methods from wastewater treatment and the process industries train on simulation,
use pretrained general models, or test transfer between plants (Q5).

## 2. Methods

See [`methods.md`](methods.md); the protocol and its nine amendments are in
[`../protocol.md`](../protocol.md).

## 3. Results

### 3.1 Search and selection (PRISMA 2020 flow)

| Step | Count |
|---|---|
| Records identified (OpenAlex 6,431; Scopus 5,523; PubMed 1,211; arXiv 59; core and arm searches together, failed runs not counted; `search/search_log.csv`) | 13,224 |
| Duplicates removed | 5,982 |
| Records set aside as not research reports (A4) | 85 |
| Records screened on title and abstract (1,890 on title alone) | 7,157 |
| Excluded at title and abstract | 4,948 |
| Records going to full text | 2,209 |
| Reports sought, including 249 audit-sample records | 2,458 |
| Full text obtained open access (round 1) | 384 |
| Read in full through Consensus | 63 by both passes, 18 by one |
| **Sought but not retrieved, or not yet finished** (listed in `screening/stage2c/still_needed.csv`) | **2,022** |
| Excluded at full text, round 1 (E2 86, E3 10, E4 10, E5 8, E1 6, E9 5, E6 4, E7 4, E8 3; arm X3 38, X1 9, X2 4, X4 1) | 188 |
| Excluded at full text, through Consensus (E2 3, E3 2, E9 2, X3 1) | 8 |
| **Included, extracted, from the database searches** (126 core, 19 scoping arm; two arm reports are one study) | **145** |
| Included through Consensus, extraction pending (48 core, 1 arm) | 49 |
| Citation searching (OpenAlex, 131 included studies with a DOI): new records not already found | 5,232 |
| of which excluded on title and abstract | 4,501 |
| of which going to full text (64 included by both passes, 28 by one, 639 unclear; 588 from reference lists, 143 from citing works) | 731 |
| of the 92 judged includable by a pass, open full text obtained | 27 |
| excluded at full text (E2 6, E4 2; two disagreements adjudicated, one each way) | 9 |
| **Included, extracted, from citation searching** (all core) | **18** |
| **Included and extracted in total** (144 core, 19 scoping arm) | **163** |

**Agreement.** Title and abstract: 95.6 to 97.8 % agreement, kappa 0.91 to 0.94 on
forward against exclude (`screening/stage1_report.md`). Full text, open texts: 96.4 %,
kappa 0.92 on 384 papers, 14 disagreements adjudicated. Full text through Consensus:
90.5 %, kappa 0.67 on 63 papers read by both passes; 6 disagreements are not yet
adjudicated because the adjudicator would need to re-read the text through Consensus.
Both passes are the same model, so these figures measure consistency, not correctness.

**Citation searching.** Two passes screened the 5,232 new records on title and
abstract with 97.0 % agreement (kappa 0.86 on forward against exclude); 731 go to full
text, and 213 were flagged as possible scoping-arm studies. 92 were judged includable by
at least one pass. Open full texts were found for 27 of them; read by two passes (25 agreed,
2 adjudicated), 18 were included and extracted like the others. **18 of 163 included
studies (11 %) were found only by citation searching**, which is the protocol's measure of
what the database searches missed (section 8.4); the true share is higher, because 65 of
the 92 and the 639 unclear records are not yet read.

**Audit of exclusions.** Of 50 records excluded on their abstract and re-read on full
text, none was eligible (95 % interval 0 % to 7.1 %). Only one of the 59 records excluded
on title alone had an open text; it was correctly excluded (interval 0 % to 79 %).

### 3.2 The included studies

Core studies (144): laboratory 70, pilot 18, full scale 14, mixed 22, simulation only 18;
measured data 89, simulated 16, both 39; mesophilic 84, thermophilic 10. 55 of the 144 were
published from 2023 on. Tables: [`../synthesis/tables.md`](../synthesis/tables.md); one row
per study with the appraisal answers: [`../synthesis/characteristics.csv`](../synthesis/characteristics.csv).

### 3.3 Fault diagnosis (Q1, Q2)

**What is tested, and where.** Evidence map, diagnosis studies (a study counts once per
cause it considers):

| Level of test | sensor | feed | state | parameter | structure | studies |
|---|---|---|---|---|---|---|
| Simulated only | 1 | 3 | 10 | 1 | 0 | 11 |
| Laboratory or pilot, induced faults | 0 | 22 | 13 | 2 | 0 | 27 |
| Full scale, injected faults | 0 | 0 | 0 | 0 | 0 | **0** |
| Full scale, recorded real faults | 1 | 2 | 3 | 0 | 0 | **4** |
| Other or unclear | 2 | 1 | 8 | 0 | 0 | 11 |

The typical diagnosis study overloads a laboratory or pilot reactor (organic or hydraulic
load, a feed change, an inhibitor) and shows that an indicator or a model detects the
resulting acidification. The fault is a **feed** or **state** event in almost every case.
Four studies address **sensor** faults: an interval observer for instrument faults (2011),
condition-based maintenance with a neural network (2023), an observer that estimates sensor
faults on a simulated reactor (2015, found by citation searching), and one full-scale study.
No study treats a wrong **model structure** as a fault class to be diagnosed. The four
studies with recorded faults at full scale are a machine-learning study of infrequent
adverse events at a biogas plant (2020), a thesis on agricultural biogas plants with
learned soft sensors (2013), a thesis using statistical process monitoring on limited plant
data (2020), and a thesis that monitored pH remotely on about ten small field digesters and
traced the instability episodes to feeding (2019).

**Methods.** Observer or model-based 13, rule-based or expert systems 9, neural networks
7, principal component analysis and related monitoring 6, other machine learning 6,
other indicators and indices 12.

**How they were tested** (appraisal, 53 studies): test data separate from the data used to
build or tune the method in time or by plant, yes in 5 and partly in 17 (D1); false alarms
or other fault-free behaviour reported, yes in 2 and partly in 23 (D3); comparison with a
simpler baseline on the same data, yes in 21 (D5); variability over repeated runs or events
reported, yes in 5 (D6). **Two methods can decline to answer**, and in one of them the
answer is a person's. 45 of 53 need variables beyond routine full-scale instrumentation,
most often volatile fatty acids at high frequency, microbial community data or special
probes; eight work from routine variables only. Data are open in 7 and code in 4.

### 3.4 Model calibration (Q3)

98 core studies calibrate a model: ADM1 28, a reduced ADM1 24, AM2 9, other models 37.

| Model | Studies | C1 identifiability | C2 independent validation | C3 parameter uncertainty | C4 feed uncertainty | C6 compared with default model |
|---|---|---|---|---|---|---|
| ADM1 | 28 | 13 | 15 | 10 | 11 | 17 |
| Reduced ADM1 | 24 | 9 | 14 | 6 | 12 | 9 |
| AM2 | 9 | 6 | 4 | 3 | 3 | 0 |
| Other | 37 | 10 | 15 | 8 | 8 | 8 |

(Number answering yes or partly.) Across the 98: identifiability examined in 15 (partly
23), validation on data not used for fitting in 30 (partly 18), parameter uncertainty in 14
(partly 13), uncertainty of feed characterisation in 2 (partly 32), comparison with the
default or uncalibrated model in 19 (partly 15). 33 recalibrate or describe when they
would. Data are open in 8, code in 10.

### 3.5 The link between diagnosis and calibration (Q4)

Ten studies do both. 63 of 144 core studies say something about where a mismatch between
model and plant came from, but read one by one these are almost all **post-hoc, verbal
attributions** ("the misfit after day 75 is probably due to a pH drop not in the model").
A handful act on an attribution before refitting: a stepwise check after maintenance that
ruled out acidification and adjusted initial conditions before kinetics and so found a
heating fault (2024); a symptom matrix that points to one sensor (2011); attributing a
mismatch to settling and adding a clarifier rather than refitting rates; excluding periods
with measurement drift or unmeasured substrate change instead of refitting. **No study
tests a procedure that decides between sensor, feed, state, parameter and structure before
recalibration.** Tests on a second plant are rare: a cross-study test of learned models
(applied to two other studies' reactors, with generally poor results), and calibration on
one digester checked on a parallel one.

### 3.6 Scoping arm (Q5)

19 reports (18 studies; two are the same text-based soft-sensing study). Pretrained general
models 10 (large language models as diagnostic assistants or soft sensors, and time-series
foundation models), simulation-to-real transfer 3, cross-plant transfer 2. Most are from
2025 and 2026 and are tested on the Tennessee Eastman simulation. Results are mixed: a
zero-shot time-series foundation model lost to simple baselines (F1 0.48 against 0.83); a
language model on top of a fitted diagnostic specialist improved on the language model
alone but stayed below the specialist; language models reading principal-component
contributions identified 7 to 9 of 11 faults within their top three. In wastewater, a pH
soft sensor transferred between plants without retuning (79 to 94 % accuracy) while a
dissolved-oxygen one needed retuning; simulation pretraining helped soft sensors most when
real data were few. None is applied to anaerobic digestion.

### 3.7 Reporting bias

61 of 144 core studies report some negative result. Studies of methods that failed are
unlikely to be published; their absence is not evidence of success.

## 4. Discussion

**Main findings.** Digester fault diagnosis has been shown, again and again, to detect
acidification after a deliberate overload of a small reactor with rich measurements. It
has hardly been shown on routine full-scale data with real faults, and almost never with
the false-alarm rate on normal operation that an operator would need. Calibration of ADM1
and its relatives is common; examining identifiability, reporting uncertainty and testing
on held-out data are not. The question this project starts from, whether a mismatch is a
sensor, feed, state, parameter or structural problem before deciding to refit, is
discussed after the fact in many papers and answered by a tested method in none.

**What this means for the benchmark** (AD-AgentBench): the gap is a benchmark in which the
cause of each mismatch is known, the variables are those a working plant has, fault-free
periods are scored, a method may abstain, and calibration is judged on held-out data with
identifiability examined. The scoping arm says pretrained models are being tried for
process diagnosis, with mixed results against simple baselines, which argues for strong
scripted baselines in any comparison.

**Limitations.** (1) **Most eligible reports were not read**: 2,022 of 2,458 sought are not
retrieved or not finished, nor are 704 of the 731 records sent to full text by citation
searching. Open-access papers are newer and not a random sample; the
counts above may not hold for the rest. (2) **Screening, extraction and appraisal were done
by one AI model in independent passes**, not by two people; no human has yet verified a
sample (sheets are ready: `../verification/`). (3) **Web of Science was not searched**;
citation searching was done once, through OpenAlex, on the 131 included studies with a
DOI; 704 of its 731 records going to full text are not yet read. (7) The full-text
screening instructions repeat the amendment A5 clarifications twice, the first copy with
the title-only rule of stage 1; it cannot change a full-text decision and is left as used. (4) The protocol was made public before the search but registered after it. (5) The
appraisal checklist is the review's own; "partly" answers dominate some items. (6) The
mapping of each study's faults to five causes, and of its test to a level, is ours.

## 5. Conclusion

On the open-access evidence, routine-data fault diagnosis of full-scale digesters with
known causes is rare, sensor and structural faults are almost unstudied, and no method
decides what kind of mismatch it faces before recalibrating. Version 2 will add the
papers that could not be read today.

## Data and code

Every query, record, decision, extraction and table is in `docs/review/`; scripts
regenerate the tables. Abstracts and full texts are not stored, under the publishers'
terms.

## Use of AI

Searching the open sources, screening, extraction, appraisal and the drafting of this
report were carried out by Claude (Anthropic), an AI system, under the protocol, with every
decision recorded with its reason. The lead ran no screening; the lead is responsible for
the review and may overrule any decision.
