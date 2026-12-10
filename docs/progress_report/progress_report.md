---
title: "Progress report: systematic review of fault diagnosis and model calibration for anaerobic digestion"
subtitle: "Status at 10 December 2026"
---

| | |
|---|---|
| **Title of the review** | Fault diagnosis and model calibration for anaerobic digestion: a systematic review, with a scoping review of transferable methods |
| **Prepared by** | [name] |
| **Prepared for** | [supervisor or committee] |
| **Date** | 10 December 2026 |

# 1. Summary

**What the review is about.** A mathematical model of an anaerobic digester often stops
matching the plant it describes. The cause can be a faulty sensor, a wrong feed record,
a change in the condition of the microbes, a change in a rate constant of the biology,
or a process the model leaves out. Only one of these is corrected by refitting the
model. The review asks how faults in digesters have been diagnosed, how digester models
have been calibrated, how well each was tested, and whether any study connects the two.

**Where it stands.** A first version of the review is complete. It is based on the
papers that could be read without a subscription. A manuscript has been drafted from it.
The review is not yet ready to submit, mainly because most of the eligible papers are
behind paywalls and have not been read.

**Main numbers.**

- 13,224 records were found in four databases, and 7,242 remained after duplicates were
  removed.
- 2,209 were judged worth reading in full. Of these, 465 full texts have been read so
  far.
- 163 studies are included and fully extracted.

**Main finding so far.** Fault diagnosis has been demonstrated mostly on small
laboratory reactors that were deliberately overloaded, and rarely on real faults at
full-scale plants. Calibration studies seldom check whether their parameters can be
determined from the data. No study tests a procedure that decides the cause of a
mismatch before the model is refitted.

**Status of each stage.**

| Stage | Status |
|---|---|
| Protocol | Complete (version 1.0, 7 December 2026), with nine dated amendments |
| Database search | Complete for four databases; Web of Science still to do |
| Removal of duplicates | Complete |
| Screening on title and abstract | Complete |
| Retrieval of full texts | Partly complete: 465 read, 2,022 still to obtain |
| Screening on full text | Complete for the texts obtained |
| Citation searching | Run once; most of its records still to read |
| Data extraction and quality appraisal | Complete for 163 studies; 49 more waiting |
| Synthesis | Complete for version 1 |
| Checking by a person | Not started; the sheets are prepared |
| Registration of the protocol | Started after the search; identifier still to add |
| Manuscript | Drafted (about 7,000 words); not ready to submit |

# 2. Background and purpose

Two bodies of literature bear on keeping a digester model useful in operation. One is
about monitoring digesters and diagnosing faults: warning indicators, statistical
monitoring, estimators of unmeasured quantities, and learned classifiers. The other is
about calibrating models against plant data. They are usually reviewed separately.

They meet at one practical question. When a model no longer matches its plant, is the
plant different from what the model assumes, or are the data wrong? The answer decides
what should be done, and refitting the model is the right action in only one case.

The review was undertaken to establish what is already known before further research is
designed. It has three purposes:

- to describe what methods exist and what data they need;
- to judge how well those methods were tested;
- to find out whether the question above has been answered by a tested method.

# 3. Review questions

The protocol sets five questions.

- **Q1.** What methods have been used to detect and diagnose faults and abnormal
  conditions in anaerobic digesters?
- **Q2.** What data do these methods need, and how were they tested?
- **Q3.** How are dynamic models of anaerobic digestion calibrated and recalibrated
  against plant data?
- **Q4.** Which studies connect the two, by deciding what kind of problem a mismatch is
  before the model is refitted?
- **Q5.** In wastewater treatment and the process industries, what approaches exist that
  are trained on simulated data and tested on real data, are built on a pretrained
  general model, or are tested on a second plant?

Q1 to Q4 form the main systematic review. Q5 is a smaller **scoping review**, which
maps a neighbouring field without appraising each study in the same depth.

# 4. Methodology

## 4.1 Protocol and reporting standards

A protocol was written before the search (version 1.0, 7 December 2026). It fixes the
questions, the eligibility rules, the databases, the search strings, the screening
procedure, the extraction form, the appraisal checklist and the plan for synthesis.

The review is reported to the PRISMA 2020 standard for systematic reviews, PRISMA-S for
the search, and PRISMA-ScR for the scoping review.

The protocol was made public in the project's repository before the formal search was
run. Its registration on the Open Science Framework was started but not completed before
the search. The review is therefore not described as prospectively registered.

Every later change to the protocol is recorded as a numbered amendment with its date and
reason. There are nine (Section 7).

## 4.2 Eligibility

**Included in the main review.** A study had to meet all four conditions:

1. it concerns anaerobic digestion, at any scale, with real or simulated data;
2. it either detects or diagnoses faults, abnormal conditions or sensor errors, or it
   calibrates a dynamic model against time-series data;
3. it is primary research that reports a result;
4. it is in English and its full text can be obtained.

**Excluded.** Ten exclusion rules were defined, and the first that applied was recorded
for each excluded paper. The main ones are:

- another process, or another task;
- forecasting of gas production alone, with no diagnosis or calibration;
- curve fitting to batch tests;
- development of an instrument, with no use for diagnosis or calibration;
- papers with no data;
- reviews;
- duplicates.

Studies that only forecast gas production were excluded but counted, because they are
numerous and are often presented as monitoring.

**No date limit** was applied. A pilot found about 220 relevant records from before
2002, including work that later methods build on.

**Simulation-only studies were included and flagged**, since how much of the evidence
rests on simulation is itself a result of the review.

**Scoping review.** Studies from wastewater treatment, bioprocesses and the process
industries were included if they addressed the same tasks with one of the three
approaches named in Q5.

## 4.3 Information sources and search

Four sources were searched on 8 December 2026:

| Source | Records |
|---|---|
| OpenAlex | 6,431 |
| Scopus | 5,523 |
| PubMed | 1,211 |
| arXiv | 59 |
| **Total** | **13,224** |

The search combined terms for the process with terms for diagnosis, calibration or
learned models. Only titles, abstracts and authors' keywords were searched. Every search
string and its count is logged.

Before the formal search, the search string was piloted against 21 papers already known
to be relevant. The final string finds 20 of them.

**Citation searching.** The reference lists of the included studies, and the papers that
cite them, were searched once through OpenAlex. This was done for the 131 included
studies that have a DOI.

**Not yet done.** A search of Web of Science was planned and has not been run.

## 4.4 Handling of records

- Records were merged by DOI, and then by title and year. This removed 5,982
  duplicates.
- 85 records that their source classed as data sets, corrections and similar were set
  aside as not research reports.
- Where a record had no abstract, one was looked up by DOI from other open sources.
  1,890 records still had none and were screened on the title alone. On a title alone, a
  record was excluded only if the title itself met an exclusion rule.

## 4.5 Selection of studies

Screening was carried out by an AI system (a large language model) working under the
protocol, not by two human reviewers. The procedure has six safeguards for that reason.

- **Two independent passes.** Every record was screened twice. The second pass was given
  the criteria in a different order and was told to argue for inclusion when in doubt.
- **A calibration round first.** The two passes were first run on 150 records and their
  disagreements examined. Three clarifications to the wording of the criteria followed.
  The criteria themselves did not change.
- **Disagreements go forward.** At the title and abstract stage, a record on which the
  passes disagreed went forward to full text.
- **Adjudication at full text.** Disagreements at full text were settled by a third
  pass.
- **An audit of exclusions.** A random 5 % of the records excluded on title and abstract
  was re-read on full text, mixed in unmarked among the others, to check whether eligible
  studies were being lost.
- **Every decision is recorded with its reason.**

## 4.6 Obtaining full texts

Open-access copies were located through OpenAlex, Semantic Scholar, Europe PMC and
arXiv. This yielded 384 full texts. A further 81 were read through the Consensus
service, which supplies open copies it holds. Texts read that way were not stored.

No abstract or full text is kept in the repository, under the publishers' terms. Only
the decisions and the extracted data are kept.

## 4.7 Data extraction

One form was completed for each included study. It records:

- the study's identity, the process and the scale;
- the data: which variables, how often measured, for how long, and whether the data and
  code are open;
- for diagnosis: the task, which of the five causes were considered, how the true cause
  was known, the method, the test design, the measures of performance, behaviour on
  fault-free data, and whether the method can decline to answer;
- for calibration: the model, the parameters fitted, the method, whether identifiability
  was examined, how the feed and the starting condition were treated, uncertainty,
  validation and recalibration;
- any link the study makes between diagnosis and calibration;
- the limitations the authors state.

A first pass filled the form from the full text. A second, independent pass checked
every field against the full text, corrected it and recorded each correction. The second
pass made 199 corrections in 98 studies.

## 4.8 Quality appraisal

No validated tool exists for judging engineering studies of this kind. A checklist was
therefore written for the review and fixed in the protocol. Its items are adapted from
two established tools, PROBAST and QUADAS-2. It has seven items for diagnosis studies
and seven for calibration studies. Each is answered yes, partly, no or unclear, with the
supporting passage from the paper.

Examples of the items:

- for diagnosis: whether the test data were separate from the data used to build the
  method, whether behaviour on fault-free data was reported, and whether the method was
  compared with a simpler one;
- for calibration: whether identifiability was examined, whether the model was tested on
  data not used for fitting, and whether uncertainty was reported.

No study was excluded on the basis of its appraisal.

## 4.9 Synthesis

The findings are brought together in a narrative with structured tables:

- an **evidence map** of which causes have been studied, at which level of testing;
- a map of calibration practice by type of model;
- counts over time, and counts of open data and code.

No meta-analysis was carried out, because the studies use different plants, faults and
measures of performance. The tables are produced by a script from the checked
extraction file, so they can be regenerated.

# 5. Progress to date

## 5.1 Timeline

| Date (2026) | Work done |
|---|---|
| 7 December | Decision to carry out the review; protocol written and made public |
| 8 December | Formal search; merging of records; calibration round; screening on title and abstract; retrieval of open full texts |
| 9 December | Full-text screening; reading through Consensus; data extraction and appraisal; citation searching; synthesis; version 1 of the report |
| 10 December | Version 1 filed in the repository; manuscript drafted |

## 5.2 Flow of records

![Figure 1. Flow of records through the review, version 1.](figures/fig_review_flow.png)

| Step | Count |
|---|---|
| Records identified | 13,224 |
| Duplicates removed | 5,982 |
| Set aside as not research reports | 85 |
| Screened on title and abstract | 7,157 |
| Excluded at title and abstract | 4,948 |
| Going forward to full text | 2,209 |
| Reports sought, including 249 audit records | 2,458 |
| Full texts obtained openly | 384 |
| Read through Consensus | 81 |
| Sought but not yet retrieved or finished | 2,022 |
| Excluded at full text | 196 |
| Included and extracted, from the database search | 145 |
| Included through Consensus, extraction still to do | 49 |
| New records from citation searching | 5,232 |
| of which going forward to full text | 731 |
| of which read so far | 27 |
| Included and extracted, from citation searching | 18 |
| **Included and extracted in total** | **163** |

Of the 163 studies, 144 belong to the main review and 19 to the scoping review.

## 5.3 Checks on the screening

**Agreement between the two passes.**

| Stage | Agreement | Kappa |
|---|---|---|
| Title and abstract | 95.6 to 97.8 % | 0.91 to 0.94 |
| Full text, open copies (384 papers) | 96.4 % | 0.92 |
| Full text, through Consensus (63 papers) | 90.5 % | 0.67 |
| Citation searching, title and abstract | 97.0 % | 0.86 |

Kappa is a measure of agreement that allows for agreement by chance. Values above 0.8
are conventionally read as very good. Both passes are the same AI model, so these
figures measure consistency and not correctness.

**Audit of exclusions.** Of 50 records that were excluded on their abstract and then
re-read on full text, none proved eligible. The 95 % upper limit on the share of
eligible studies being lost at that stage is 7.1 %. Only one of the records excluded on
title alone had an open full text. It was correctly excluded, but one record is too few
to conclude anything.

**What the database search missed.** 18 of the 163 included studies (11 %) were found
only by citation searching. This is the protocol's measure of how much the database
search missed. The true share is likely to be higher, because most of the records from
citation searching have not yet been read.

# 6. Findings so far

These findings rest on the open-access evidence and may change when the remaining papers
are read.

## 6.1 The included studies

Of the 144 studies in the main review:

- 53 diagnose faults, 98 calibrate models, and 10 do both;
- 70 use laboratory reactors, 18 pilot plants, 14 full-scale plants, 22 a mixture, and
  18 simulation only;
- more than a third were published from 2023 onwards.

![Figure 2. Studies in the main review by period of publication and
type.](figures/fig_over_time.png)

## 6.2 Fault diagnosis (Q1 and Q2)

![Figure 3. Diagnosis studies by the cause considered and the level at which the method
was tested. A study is counted once for each cause it
considers.](figures/fig_evidence_map.png)

- **Where methods were tested.** 27 of the 53 studies rest on laboratory or pilot
  reactors with deliberately induced faults, and 11 on simulation alone. Only 4 use
  faults recorded at full-scale plants. None injects known faults into full-scale data.
- **Which causes were studied.** Almost every study concerns a feed event or the
  condition of the tank, typically acidification after overloading. Sensor faults are
  considered in 4 studies. No study treats a wrong model structure as something to be
  diagnosed.
- **Methods used.** Model-based estimators 13, rule-based and expert systems 9, neural
  networks 7, principal component analysis and related monitoring 6, other machine
  learning 6, and other indicators 12.
- **Data needed.** 45 of the 53 need measurements beyond what a working plant routinely
  records, most often frequent measurement of volatile fatty acids.
- **Quality of testing.**
  - Test data were clearly separate from the data used to build the method in 5
    studies, and partly in 17.
  - Behaviour on fault-free data was reported fully in 2, and partly in 23.
  - 21 compared the method with a simpler one.
  - 2 methods can decline to give an answer.
- **Openness.** Data are open in 7 studies and code in 4.

## 6.3 Model calibration (Q3)

The 98 calibration studies use ADM1 (28), a reduced form of ADM1 (24), the AM2 model (9)
or another model (37).

| Practice | Yes | Partly |
|---|---|---|
| Identifiability of the parameters examined | 15 | 23 |
| Model tested on data not used for fitting | 30 | 18 |
| Uncertainty of the parameters reported | 14 | 13 |
| Uncertainty in feed composition treated | 2 | 32 |
| Compared with the uncalibrated model | 19 | 15 |

33 studies recalibrate their model or describe when they would. Data are open in 8
studies and code in 10.

## 6.4 The link between diagnosis and calibration (Q4)

63 of the 144 studies say something about where a mismatch between model and plant came
from. Read one by one, almost all of these are explanations offered afterwards, in
words.

A handful of studies act on such an explanation before refitting. Examples are a
stepwise check after maintenance that found a heating fault, and a table of symptoms
that points to one sensor.

**No study tests a procedure that decides between the five causes before the model is
recalibrated.**

## 6.5 The scoping review (Q5)

19 reports, describing 18 studies, were included. Ten use pretrained general models
(large language models or general time-series models), three transfer from simulation to
real data, and two transfer between plants. Most date from 2025 and 2026, and most are
tested on one standard simulated chemical process. Results are mixed, and simple methods
often do as well or better. None is applied to anaerobic digestion.

## 6.6 What the findings point to

- The evidence that digester faults can be diagnosed from routine full-scale data is
  thin.
- Sensor faults and structural errors are almost unstudied.
- The step that would tell a data problem from a real change in the plant, before
  refitting, is missing from the literature.

# 7. Departures from the protocol

Nine amendments are recorded in the protocol. In brief:

| No. | Amendment |
|---|---|
| A1 | The protocol was made public before the search, but registration was completed afterwards |
| A2 | Scopus was searched through its programming interface, not exported by hand |
| A3 | Trial runs made before the formal search are disclosed; no record from them was screened |
| A4 | Records that are not research reports were set aside before screening |
| A5 | Three clarifications to the wording of the criteria, after the calibration round |
| A6 | Records with no abstract were screened on title alone, and audited separately |
| A7 | Full-text screening started with the texts in hand, with audit records mixed in unmarked |
| A8 | Further full texts were read through the Consensus service |
| A9 | Version 1 was closed on the evidence obtainable on 9 December 2026 |

A9 is the most important. It means that every count in this report describes the
open-access evidence only.

# 8. Limitations of the review as it stands

1. **Most eligible papers have not been read.** 2,022 of the 2,458 reports sought have
   not been retrieved, and 704 of the 731 records sent forward by citation searching are
   unread. Open-access papers tend to be newer and are not a random sample.
2. **Screening, extraction and appraisal were done by one AI model**, in independent
   passes, and not by two people. No person has yet checked a sample.
3. **Web of Science has not been searched.**
4. **The protocol was registered after the search began.**
5. **The appraisal checklist is the review's own**, and "partly" answers dominate some
   items.
6. **Assigning each study's faults to one of five causes is the review's judgement.**

# 9. Outputs so far

- **Protocol**, version 1.0, with nine amendments.
- **Search log**: every query and its count.
- **Screening records**: both passes' decision and reason for every record.
- **Extraction file**: one checked record for each of the 163 included studies.
- **Table of study characteristics** and appraisal answers, one row per study.
- **Summary tables and evidence maps**, with the script that produces them.
- **Version 1 report** and its methods section.
- **Draft manuscript**: about 7,000 words, 4 figures, 3 tables, and a supplementary
  table of the included studies.
- **Checking sheets** for a person to verify a sample of the screening and extraction
  decisions.

# 10. Work remaining and plan

**To complete the review.**

1. **Obtain the unread papers.** The list of 2,022 is prepared. The PDFs, or an
   institutional access token, are needed.
2. **Screen and extract them** by the same two-pass procedure.
3. **Extract the 49 studies** already included through Consensus.
4. **Read the remaining records from citation searching.**
5. **Run the Web of Science search** and screen any new records.
6. **Have a person check a sample** of the screening and extraction decisions, using the
   prepared sheets, and report the result.
7. **Complete the registration** and add its identifier to the protocol.
8. **Issue version 2** of the report, and revise the manuscript.
9. **Add authors, affiliations and declarations**, and submit.

**What is needed from others.**

| Need | From |
|---|---|
| Access to paywalled papers | Library or supervisor |
| Web of Science export | Library |
| A second person to check a sample of decisions | Supervisor or colleague |
| Agreement on authorship and target journal | Supervisor |
