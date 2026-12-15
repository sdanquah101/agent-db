# Fault diagnosis and model calibration for anaerobic digestion from routine plant data

**Protocol for a systematic review, with a scoping arm on transferable methods**

| | |
|---|---|
| Version | 1.0, 2026-12-07. Frozen by the commit that adds this file; no formal search had been run when it was written (section 7.6 records the pilot). |
| Reporting standards | PRISMA-P 2015 for this protocol; PRISMA 2020 and PRISMA-S for the review; PRISMA-ScR for the scoping arm. Section 16 maps the PRISMA-P items to sections. |
| Registration | To be registered on the Open Science Framework (OSF) by the lead **before the first formal search**. The registration DOI is recorded here as amendment A1. PROSPERO does not accept reviews without a health outcome. |
| Authors | The lead (guarantor) and co-authors, to be named at registration. |
| Amendments | Section 15. Any change after freezing is dated, described and justified there; the frozen text is never edited silently. |

## 1. Why this review

A model of an anaerobic digester stops matching its plant for one of five reasons: a
**sensor** is wrong, the **feed** is not what the model was told, the reactor's **state**
is not where the model thinks it is, a **parameter** has changed, or the model's
**structure** is wrong. Each calls for a different response, and only one of them calls
for recalibrating kinetics. Two literatures bear on this and are usually read apart:
process monitoring and fault diagnosis of digesters, and calibration of digestion models.
The project this review belongs to builds a system that names which of the five happened
from routine plant data, recalibrates only when a parameter changed, and says so when the
data cannot support an answer. Before building it we need to know, by a documented and
repeatable method, what has been done, on what data, and how well it was tested.

Existing reviews cover monitoring of digesters, modelling and identification, and
machine learning for digestion. As far as we know none is a systematic review with a
registered protocol, and none asks how diagnosis and calibration are connected. This will
be checked: reviews are retrieved by the search and listed in the report.

## 2. Questions

**Core review (anaerobic digestion).**

- **Q1.** What methods have been used to detect and diagnose faults and abnormal
  conditions in anaerobic digestion, and which kinds of cause do they tell apart
  (sensor, feed, process state, parameter, structure)?
- **Q2.** What data do these methods need (variables, sampling frequency, record length,
  instrumentation beyond what a working plant routinely has), and how were they tested:
  on simulated, laboratory, pilot or full-scale data; with real faults whose cause was
  recorded, or with injected ones; with what false-alarm rate on fault-free data; and
  can they decline to answer?
- **Q3.** How are dynamic models of anaerobic digestion calibrated and recalibrated
  against plant data: which parameters, by what method, with what treatment of
  identifiability, of uncertainty and of uncertain feed composition, with what test on
  data not used for fitting, and what triggers a recalibration?
- **Q4.** Which studies connect the two: decide whether a mismatch is a sensor, feed or
  parameter problem before refitting, or test a method on a plant other than the one it
  was developed on? Which studies publish their data or code?

**Scoping arm (methods from neighbouring fields).**

- **Q5.** In wastewater treatment and the process industries, what approaches exist to
  fault diagnosis or model calibration that are (a) trained wholly or partly on simulated
  data and tested on real data, (b) built on a pretrained general-purpose model such as a
  language model, or (c) tested across plants; and what evidence do they give that the
  approach transfers?

The arm is a scoping review: it maps what exists and is not appraised study by study. It
is reported separately from the core and its studies are never counted with the core's.

## 3. Eligibility: core review

A study is included if it meets **all** of I1 to I4 and **none** of E1 to E10.

| | Inclusion |
|---|---|
| **I1 Process** | Anaerobic digestion for biogas production or waste or wastewater treatment, at any scale (laboratory, pilot, full), in continuous, semi-continuous or fed-batch operation; real or simulated. |
| **I2 Task** | At least one of: **(a)** detecting, isolating or diagnosing a fault, anomaly, instability or sensor error, including early-warning indicators, and including soft sensors and state estimators **when they are used for or evaluated on monitoring or diagnosis**; **(b)** calibrating, identifying, or recalibrating a dynamic mechanistic or hybrid model of the process against time-series data, including identifiability and uncertainty analysis of such a calibration and data assimilation. |
| **I3 Evidence** | Primary research that reports a method and a result obtained with data (measured or simulated). |
| **I4 Form** | Journal article, full conference paper, preprint or doctoral thesis, in English, with a full text. |

| | Exclusion (the first that applies is recorded) |
|---|---|
| **E1** | Not anaerobic digestion (aerobic treatment only, other fermentations, landfill gas, biogas upgrading or use downstream of the digester). |
| **E2** | Anaerobic digestion, but neither task of I2: process optimisation, substrate or yield studies, microbiology, plant design, life-cycle or economic assessment, control design with no estimation or diagnosis component. |
| **E3** | Prediction only: a model that forecasts gas production or an effluent quantity (statistical, machine-learned or mechanistic) with no monitoring, diagnosis or calibration question. *These are counted at the screening stage and reported as a group, because they are numerous and are often presented as monitoring.* |
| **E4** | Curve fitting to batch assays only (first-order, Gompertz, Cone and similar fits to cumulative gas from biochemical methane potential tests). Estimation of the parameters of a dynamic mechanistic model from batch experiments **is** included. |
| **E5** | Instrument work only: a new sensor or analytical method, or the calibration of an instrument (for example a spectroscopic calibration model for a concentration), with no use for process diagnosis or model calibration. |
| **E6** | No data: a method proposed without any result, a position paper, an editorial. |
| **E7** | Review, book chapter without original results, patent, abstract-only record. *Reviews are kept in a separate list for citation searching (section 8.4).* |
| **E8** | Not in English. |
| **E9** | Full text not obtained after the steps of section 9. *Listed in the report.* |
| **E10** | Duplicate report of an included study. *The reports are merged; the most complete is the unit.* |

Simulation-only studies are **included** and flagged: how much of the evidence rests on
simulated plants is one of the review's results (Q2), not a reason to drop a study.
No date limit: the pilot found about 220 records before 2002, among them the work that
later methods build on.

## 4. Eligibility: scoping arm

Included if all hold: **(S1)** the process is wastewater treatment, a bioprocess or a
process-industry plant (anaerobic digestion studies meeting section 3 belong to the core
and are not repeated); **(S2)** the task is fault detection or diagnosis, soft sensing for
monitoring, or model calibration; **(S3)** at least one of (a) trained wholly or partly on
simulated data **and** evaluated on real plant data, (b) built on a pretrained
general-purpose or foundation model, (c) evaluated on a plant other than the one used for
development; **(S4)** primary research with a result, in English, with a full text.
Reviews of fault diagnosis in wastewater treatment are kept as mapping sources and for
citation searching.

## 5. Information sources

| Source | Run by | Why |
|---|---|---|
| Scopus | the lead (institutional access); export sent to the reviewer | Broadest coverage of engineering journals and proceedings |
| Web of Science Core Collection | the lead; export sent to the reviewer | Second curated index; standard pairing with Scopus |
| OpenAlex | the reviewer, by API | Open, reproducible by anyone, includes preprints and open-access links |
| PubMed | the reviewer, by API | Microbiology- and health-adjacent journals |
| arXiv | the reviewer, by API | Preprints in control and machine learning, where the scoping arm lives |
| Citation searching | the reviewer, through OpenAlex | References of, and citations to, every included study and every retrieved review |
| Consensus (semantic search over Semantic Scholar, OpenAlex, PubMed) | the reviewer | Supplementary only; anything found this way is labelled as such in the flow diagram |

No grey literature beyond preprints and theses. Authors are not contacted for unpublished
studies. The date each search was run is recorded; searches are re-run before submission
if more than six months have passed.

## 6. Search strategy

Three concept blocks for the core (the process; the task, as diagnosis or as calibration;
learned models) and four small searches for the arm. The exact strings for every source
are in [`search/README.md`](search/README.md) and are part of this protocol.

- Core: **process AND (diagnosis OR calibration OR learned-model)**, searched in title,
  abstract and author keywords. Database-assigned keywords are not searched: they attach
  words such as "calibration" and "monitoring" to papers that are not about them.
- English; articles, conference papers, reviews and preprints; no date limit, except the
  foundation-model search of the arm, which starts in 2017.

## 7. Records

7.1 **Storage.** Every record gets one row in `docs/review/records/records.csv` with a stable
identifier, its source or sources, DOI, title, year and venue. Abstracts exported from
Scopus and Web of Science are used for screening but not committed.

7.2 **Duplicates.** Removed by DOI, then by normalised title with year; near matches
(same title, year differing by one, typically a preprint and its article) are merged by
hand and the merge recorded.

7.3 **Missing abstracts.** A record with no abstract in any source is not excluded on its
title unless the title alone meets an exclusion criterion; otherwise it goes to full-text
screening.

7.4 **Decisions.** Every screening decision, at both stages and from both passes, is
kept with its criterion and a one-sentence reason in `docs/review/screening/`. Nothing is
overwritten; the adjudicated decision is a third column.

7.5 **Counts** for the PRISMA flow diagram are computed from these files by a script, not
typed.

7.6 **Pilot.** On 2026-12-07 the strings were piloted on OpenAlex only (counts and a
check against 21 known papers; `search/README.md`). No record was screened.

## 8. Selection

8.1 **Who screens.** Screening is done by an AI system (a large language model working
under this protocol), not by two human reviewers. This is a deviation from the two-human
standard, made for capacity, and it is reported as a limitation. What replaces the second
human:

- **Two independent passes.** Each record is screened twice, in separate sessions that
  cannot see each other's decisions, the second with the criteria presented in a different
  order and with an instruction to argue for inclusion when in doubt.
- **Disagreements** are resolved by a third pass that sees both reasons and the criteria
  and must cite the criterion it applies. At the title-and-abstract stage any remaining
  doubt means **include**.
- **Agreement** between the two passes is reported (Cohen's kappa, and the raw table)
  for each stage.
- **Calibration first.** The first 150 records are screened, the disagreements read, and
  the criteria's wording clarified if needed **before** the rest is screened. Any
  clarification is an amendment (section 15).
- **Known-paper check.** Each of the 20 known papers that the piloted search retrieves
  must be carried forward at title and abstract, or be set aside only because it is a
  review (E7). Any other outcome stops the screening until the cause is found.
- **Audit sample.** A random 5 per cent of the records excluded at title and abstract is
  re-read against the full text where one is openly available; the number wrongly
  excluded is reported with its confidence interval.
- **Human oversight.** The lead receives the list of included studies, the list excluded
  at full text with reasons, and the audit result, and may overrule any decision; every
  overruling is recorded.

The two passes share one underlying model, so their errors are not independent in the
way two people's are. The agreement statistic will therefore overstate reliability, and
the report will say so.

8.2 **Stage 1: title and abstract.** Decision: include, exclude (with the criterion), or
unclear. Unclear goes forward.

8.3 **Stage 2: full text.** The same two-pass procedure on the full text. One reason for
exclusion is recorded per study, the first applicable in the order E1 to E10.

8.4 **Citation searching.** After stage 2, the reference lists of the included studies
and of the retrieved reviews, and the works citing the included studies, are screened in
the same way. The share of included studies found only this way is reported: it is the
independent measure of what the database searches missed.

## 9. Obtaining full texts

In order: an open-access copy located through OpenAlex; the publisher's open page; a
preprint or repository copy of the same work (recorded as such, and the differences from
the published version noted if the extraction depends on them); a PDF supplied by the
lead through institutional access. A study whose full text cannot be obtained is
excluded under E9 and listed. No access control is circumvented.

## 10. Data extraction

One form per study, in `docs/review/extraction/`, filled from the full text. Each form is
filled by one pass and checked field by field against the full text by a second,
independent pass; a disagreement is settled by quoting the passage.

| Group | Items |
|---|---|
| Identity | Citation, DOI, year, country of the plant or laboratory, funding and competing interests as stated |
| Process | Scale (laboratory, pilot, full; volume), reactor type, temperature regime, substrate, mode of operation |
| Data | Measured or simulated (and the simulator); variables used; sampling frequency; record length; number of plants or reactors; which variables go beyond routine plant instrumentation; data and code availability |
| Diagnosis (I2a) | Task (detect, isolate, diagnose, estimate); causes considered, mapped to sensor / feed / state / parameter / structure; how a fault's true cause was known (recorded real event, deliberately induced, injected into data, simulated); method family and model; training data; test data and how separated from training; metrics as reported (detection rate, false-alarm rate, delay, accuracy by class); behaviour on fault-free data; whether the method can abstain; comparison methods |
| Calibration (I2b) | Model (ADM1, a reduction, other); parameters estimated and how chosen; estimation method; identifiability analysis; treatment of feed composition and of initial state; uncertainty reported; fit and validation metrics; validation on data not used for fitting; whether and when the model was recalibrated |
| Link (Q4) | Any step that attributes a mismatch to a cause before refitting; any test on a second plant |
| Authors' stated limits | As written |

Numbers are extracted with their units as reported; conversions are done in the analysis
and recorded. Where a paper reports several methods, each is a row.

## 11. Appraisal of the included studies

There is no validated risk-of-bias tool for engineering studies of this kind. The review
uses a fixed checklist written for it, with items adapted from PROBAST (risk of bias in
prediction-model studies) and QUADAS-2 (diagnostic accuracy studies) where they carry
over. Each item is answered yes, partly, no or unclear, with the supporting passage.

**Diagnosis studies.** (D1) Is the test data separate from the data used to build or tune
the method, in time or by plant? (D2) Is the true cause of each fault established
independently of the method under test? (D3) Is performance on fault-free data reported
(false alarms)? (D4) Are the faults of a realistic size and kind for a working plant, or
is this argued? (D5) Is the method compared with a simpler baseline on the same data?
(D6) Is variability reported (repeated runs, several events, intervals)? (D7) Could the
result be reproduced (data, code, or a complete description)?

**Calibration studies.** (C1) Is identifiability of the estimated parameters examined?
(C2) Is the model tested on data not used for fitting? (C3) Is parameter uncertainty
reported? (C4) Is the uncertainty of the feed characterisation addressed? (C5) Are
measurement errors, units and reference conditions stated? (C6) Is the fitted model
compared with the uncalibrated or default model? (C7) Could the result be reproduced?

No study is excluded on appraisal and no summary score is computed. The answers are
reported per study and used in the synthesis (section 12). Appraisal uses the same
two-pass procedure as extraction.

## 12. Synthesis

- **Narrative synthesis with structured tables**, organised by question. A meta-analysis
  is not planned: the studies use different plants, faults and metrics.
- **An evidence map** for Q1 and Q2: cause considered (five classes) against level of
  test (simulated only; laboratory or pilot with induced faults; full scale with injected
  faults; full scale with recorded real faults), with the number of studies in each cell.
  Empty cells are the gaps.
- **A second map** for Q3: model against the calibration practices of items C1 to C6.
- **Counts over time** by method family, and the share of studies with open data or code.
- **Where at least five studies report the same metric on the same benchmark**, the
  values are tabulated side by side with their appraisal answers; they are not pooled.
- **Planned comparisons:** by scale; by whether the data are routine; simulated-only
  against real-data studies; before and after 2015.
- **The scoping arm** is charted (approach, domain, source of training data, kind of
  transfer tested, result) and summarised narratively.

**Confidence in the findings.** GRADE does not fit. For each main statement the report
says how many studies support it, at what level of test, and with what appraisal answers,
and separates statements that rest on real plant data from those that rest on simulation.

**Reporting bias.** Studies of methods that failed are unlikely to be published; the
report will say what share of studies report any negative result, and will not interpret
the absence of failures as evidence of success.

## 13. Use of AI, and what the humans do

Searching the open sources, screening, extraction and appraisal are carried out by an AI
system following this protocol, as described in sections 8, 10 and 11, with every
decision recorded with its reason. The lead runs the two subscription databases, supplies
full texts that are not open, receives the lists and audit of section 8.1, may overrule
any decision, and is responsible for the review. The report will describe this in its
methods and limitations in these terms, and will name the system and its version.

## 14. Availability

The protocol, search strings, search log, record identifiers, every screening decision
with its reason, the extraction forms, the appraisal answers and the analysis scripts are
kept in this repository under `docs/review/` and released with the review. Publishers' abstracts
and full texts are not redistributed.

## 15. Amendments

| No. | Date | Change | Reason |
|---|---|---|---|
| A1 | 2026-12-08 | **The protocol was not registered before the formal search; it was made public another way first.** The lead created an OSF registration on 7 to 8 December 2026 without the protocol document attached, and reported a problem at their end when redoing it with the document. The lead instructed that the review proceed and the registration be completed afterwards. Before the formal search was run, version 1.0 was pushed to the project's public repository (`github.com/sdanquah101/agent-db`, branch `claude/systematic-review`, commit `73923dc`; the three files under `docs/review/` are byte for byte those first committed at 23:37 UTC on 7 December). The repository host's record of that push is the evidence that the protocol preceded the search. The identifier of the OSF registration, or of a deposit of the same PDF, will be added here when it exists. | The registry could not be completed in time and the lead chose not to wait. **The review will report that registration was completed after the search began**, and will not describe the review as prospectively registered. |
| A2 | 2026-12-08 | **Scopus is searched by the reviewer through the Scopus Search API** with the lead's API key, not exported by hand by the lead. Three consequences. (i) The API returns its standard view at this key's level: identifier, DOI, title, source, date, document type; no abstract and no keywords. Abstracts are taken from OpenAlex, PubMed and Crossref by DOI. (ii) Search C is longer than the service accepts and is sent as three searches, A AND B1, A AND B2, A AND B3, whose union is search C; the script checks that the parts rebuild the written-out string before sending anything. (iii) The service returns at most 5,000 records per search; each of the six is under that. Web of Science is unchanged: the lead exports it. | The key became available on 8 December; a search run by script is logged exactly and can be repeated. |
| A3 | 2026-12-08 | **Trial runs before the formal search, disclosed.** At 00:08 UTC on 8 December the open-source searches were run once, on the belief that the registration was complete. The run was incomplete on OpenAlex (first page only, the fault since corrected in the script) and is discarded. Access tests were made on Scopus the same night (record counts for the searches and two requests for full text, both refused). **No record from any trial was screened or read for eligibility.** The formal search is the one logged in `docs/review/search/search_log.csv`, run after the push named in A1. | Stated so that the order of events can be checked against the logs. |
| A4 | 2026-12-08 | **Records that are not a research report are set aside before screening.** A record whose source classifies it as a data set, software, erratum, peer review, front matter, reference entry or study registration is marked `not_a_report` when the sources are merged and is excluded under I4 without being screened (85 of 7,242 records). Books, book chapters, reports and conference abstracts are **not** set aside this way, because sources mislabel proceedings papers; they are screened. | Found when the first merge was inspected; such records cannot meet I4 and screening them twice adds nothing. They are counted in the flow diagram as excluded by document type. |
| A5 | 2026-12-08 | **Three clarifications after the calibration round**, as section 8.1 provides; the criteria themselves are unchanged. (1) A fault under I2(a) is a fault of the digestion process or of its measurements; hygiene, occupational safety and gas-leak or emission surveys are E2. (2) A study showing that an instrument or calibration model can measure a concentration is E5 unless the measurement is used in the study to detect or diagnose a process disturbance or to calibrate a process model. (3) E1 may be applied on a title alone only when the title names a process other than anaerobic digestion. | The three disagreements between the passes that would have changed a record's fate (`docs/review/screening/calibration_report.md`). Agreement on the 150 records: 95.3 %, kappa 0.91 on three decisions; 98.0 %, kappa 0.96 on forward against exclude. |
| A6 | 2026-12-08 | **Records without an abstract, and the audit.** No export with abstracts was available; on the lead's word the 1,890 records with no abstract were screened on title alone under section 7.3 (exclude only when the title alone meets a criterion). Because exclusions on a title are weaker evidence, the audit of section 8.1 is drawn separately for them: 5 per cent of the 1,167 excluded on title, rounded up (59), in addition to the 190 drawn from the 3,781 excluded with an abstract. The two audits are reported separately. | Section 7.3 allowed title-only exclusion but the audit as written did not distinguish the two kinds of evidence. |
| A7 | 2026-12-09 | **Stage 2 starts with the full texts in hand; audit records are screened blind among them.** On the lead's word, the first round of full-text screening covers the 333 records going forward whose open copy was obtained and the 51 audit-sample records whose open copy was obtained, mixed in a fixed random order and not marked, so the screeners apply the same criteria to both. The rest follow as PDFs arrive. The stage 2 instructions (`screening/instructions_stage2_pass1.md`, `_pass2.md`) apply the criteria of sections 3 and 4 with three working rules: there is no "unclear" at full text (a paper that cannot be decided from a readable text is included with a note); E9 covers a text that is not the record's paper or cannot be read; and the clarification that I2(b) requires parameters or states of a dynamic model to be estimated against time-series data (which restates I2(b) and E4). | Only 16 % of the full texts are openly available; waiting for all would hold up the review, and screening the audit records blind removes the chance that knowing a record was excluded colours its re-reading. |
| A8 | 2026-12-09 | **Full texts read through Consensus.** For the 2,079 records still without a full text (the 2,074 not obtained openly and the 5 whose text was unreadable in round 1), the screeners ask the Consensus service (the lead's account) for the paper's full text, which it supplies for open-access copies it holds that the retrieval of section 9 missed. A paper Consensus does not supply is recorded as not available and waits for a PDF from the lead. The text is read in place by the screener and not stored, so the repository keeps the decision, its reason and how many parts were read, but not the text; the second pass re-reads the paper from the same source. Screening is otherwise as in A7. | The lead has no access to most paywalled papers and asked that Consensus be used; a pilot of 12 papers found 2 supplied. Copying the texts out of the service would double the cost and risk transcription errors. |
| A9 | 2026-12-09 | **The review is closed on the evidence obtainable on 9 December 2026, as version 1 of the report.** On the lead's instruction ("finish the entire review in the next hour"): (i) full-text screening through Consensus (A8) stops at a fixed time; every record not read by then, and every record Consensus did not supply, is reported as *sought but not retrieved* (PRISMA 2020) and listed, and is excluded under E9 for this version; (ii) the Web of Science export (section 5) is not run for this version, and citation searching (section 8.4) is run once, through OpenAlex, with its records screened on title and abstract and the open full texts of those judged includable by a pass screened and extracted; (iii) extraction and appraisal (sections 10 and 11) use the two-pass procedure, with the checking pass correcting the extracting pass field by field and recording each correction, and no third pass; (iv) studies whose two Consensus screening passes disagree are settled by one adjudicating pass. The report states these as limitations. When the lead supplies the texts not retrieved, they are screened and extracted the same way and the report is reissued as version 2. | The lead set a one-hour limit. Most papers are behind paywalls the review cannot open; reporting them as not retrieved, rather than waiting, is the PRISMA 2020 treatment and keeps the gap visible. |
| A10 | 2026-12-14 | **Records that went forward on their title alone are screened again on the abstract when one is found.** After version 1, the lead having no access to the papers behind paywalls, abstracts were sought again for the records never read that had none, from sources not used before (OpenAIRE, Europe PMC, Semantic Scholar, the publisher's page; `fetch_abstracts_more.py`): 800 of 1,320 were found, each from the record's DOI or OpenAlex identifier. Those 800 were screened on title and abstract by the two-pass procedure of section 8.1 under the unchanged stage 1 instructions: 387 records of the database searches (361 that had gone forward on title alone and 26 of the audit sample that had been excluded on title alone, none of them obtained in full) and 413 records of the citation search that had gone forward on title alone. A record both passes exclude is excluded at title and abstract and leaves the list of reports sought; any other pair of decisions leaves it going forward. An audit record whose exclusion the abstract does not confirm goes forward. Records for which no abstract was found (520) are unchanged. Results: `screening/stage1c_report.md`; they enter version 2 of the report, not version 1. | Section 7.3 allowed title-only screening only for want of an abstract. Screening on the abstract is the protocol's own first stage, and it removes from the list of reports not retrieved those that would have been excluded had the abstract been in hand at the start. |
| A11 | 2026-12-14 | **A second retrieval sweep for open copies, and a third round of full-text screening on what it found.** The reports still sought (the 2,022 of the database searches and the 704 of the citation search) were looked for once more in open sources: OpenAlex locations, Semantic Scholar, Europe PMC, Crossref full-text links, OpenAIRE, HAL and the publisher page's own PDF link (`fulltext/fetch_fulltexts_more.py`; no key and no personal identifier is sent). 185 copies were found. 53 belong to records that amendment A10 then excluded on the abstract and are not screened; 1 has no extractable text. The other 131 (61 database records going forward, 57 citation-search records going forward, and 13 audit-sample records mixed in and not marked) were screened on full text by two independent passes under the unchanged stage 2 instructions, with a third pass adjudicating disagreements, as in A7. Three working rules: (1) a record that is a whole volume is screened on the one paper of the volume that is in scope, cut out of the volume's text and read again by both passes (`screening/stage2d/volumes.csv`); (2) a copy that is a different work from the record (a master's thesis or a conference paper in place of the journal article of the same title) is E9 and the record stays on the list of reports to obtain; (3) a preprint of the record's paper is accepted as the paper. Results: `screening/stage2d_report.md`. The studies included in this round await extraction and enter version 2 of the report. | The lead cannot obtain paywalled papers through the institution and gave the word to screen the free copies found ("go ahead and screen the 128 free full texts"). The sweep uses sources and link types the first retrieval (section 9) did not try, and the citation-search records had not been looked for beyond the 92 most likely. |
| A12 | 2026-12-14 | **Extraction of the studies included under A11, and three working rules for it.** The 59 studies are extracted and appraised by the two-pass procedure of A9 (iii), with the instructions and the form of version 1 unchanged; the forms are kept in `extraction/round3/`, apart from those of version 1, and enter version 2. (1) Extraction reads the whole text; the 100,000-character limit applies to screening only. (2) From a thesis or a report the part that calibrates or diagnoses is extracted, and the form's note names the chapters and the kind of document. (3) Where two records are reports of one study (a thesis and the article drawn from it), both forms are kept, the pair is listed in `extraction/round3/linked_reports.csv`, and the study is counted once in version 2. Nothing is excluded at extraction: where a pass doubts that a study meets I2, the doubt is written in the form and listed in `extraction/round3/classification_in_doubt.csv` for the lead. | The lead gave the word to extract the 59. Long theses and reports, which the first extraction had few of, need rules (1) and (2); rule (3) is the PRISMA treatment of multiple reports of one study. |
| A13 | 2026-12-15 | **Whole-text re-screening of inclusions that extraction put in doubt.** The 20 studies of `extraction/round3/classification_in_doubt.csv` whose eligibility under I2 both extraction passes doubted are screened again by the stage 2 procedure (two independent passes, a third on disagreement) on the **whole** text, not the first 100,000 characters, a thesis or report being judged on its relevant part. Ten other core studies of the same round are mixed in unmarked as a control. A study excluded on re-screening leaves the review; its extraction form is kept and marked excluded. Results in `screening/stage2e_report.md` and `screening/stage2e/`. | The lead gave the word. The screening passes of A11 decided long texts on their first part; the extraction passes, reading the whole, found the task criterion doubtful for 20. The control tests that a second look is not merely stricter. |
| A14 | 2026-12-15 | **Free copies sought for the studies included through Consensus, and extraction of those found.** The 49 studies included on texts read in place through Consensus (A8) had no stored text and could not be extracted. The sources of the second sweep (A11) are run on them (`fulltext/sweep_consensus.py`); the copies found are extracted by the procedure of A9 (iii) and A12, the forms kept in `extraction/consensus/`. A study with no copy stays included and is listed in `extraction/consensus/not_retrieved.csv`; whether it is read again through Consensus or reported as included with data not extracted is the lead's choice. | The lead could not supply the PDFs. Dropping included studies for want of their data would misreport them as ineligible. |

## 16. PRISMA-P 2015 items

| Item | Section | Item | Section |
|---|---|---|---|
| 1 Title | head | 10 Search strategy | 6, `search/README.md` |
| 2 Registration | head, 15 | 11a Data management | 7 |
| 3 Authors, contributions | head, 13 | 11b Selection process | 8 |
| 4 Amendments | 15 | 11c Data collection process | 10 |
| 5 Support | to be stated at registration | 12 Data items | 10 |
| 6 Rationale | 1 | 13 Outcomes and prioritisation | 2, 10 |
| 7 Objectives | 2 | 14 Risk of bias in individual studies | 11 |
| 8 Eligibility criteria | 3, 4 | 15 Data synthesis | 12 |
| 9 Information sources | 5 | 16 Meta-bias; 17 Confidence in cumulative evidence | 12 |
