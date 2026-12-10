---
title: "Fault diagnosis and model calibration of anaerobic digesters from plant data: a systematic review with a scoping review of transferable methods"
author: "[Authors and affiliations to be added]"
date: "Draft of 10 December 2026 (review version 1)"
---

# Abstract

**Background.** Anaerobic digesters are increasingly run with the help of dynamic process
models. When a model stops matching its plant, the cause may be one of five things:

- a faulty sensor;
- a feed that differs from the one the model assumes;
- a reactor state that has drifted;
- a changed kinetic parameter;
- a model structure that is wrong.

Only the fourth is cured by recalibrating kinetics. The detection and diagnosis of faults
and the calibration of models are usually studied separately. We reviewed how each has
been done, on what data and with what tests, and whether any study links the two.

**Methods.** We ran a systematic review with a scoping arm, following a protocol made
public before the search and reported to PRISMA 2020, PRISMA-S and PRISMA-ScR. We searched
OpenAlex, Scopus, PubMed and arXiv on 8 December 2026 and then searched the reference lists
of, and citations to, the included studies. An AI system screened the records, extracted the
data and appraised the studies in two independent passes, with adjudication of
disagreements and an audit of exclusions. The appraisal checklist was adapted from PROBAST
and QUADAS-2. Synthesis was narrative, supported by evidence maps.

**Results.** The searches returned 13,224 records; 7,242 remained after duplicates were
removed and 7,157 were screened. Of these, 2,209 went to full-text assessment. Full texts
were obtained for 465 of the 2,458 reports sought, and 2,022 remain to be retrieved.
Citation searching added 5,232 records.

We included and extracted 163 studies. The core review has 144 (53 on diagnosis, 98 on
calibration, 10 on both); the scoping arm has 19 reports.

- **Diagnosis** was tested mostly on laboratory or pilot reactors with deliberately induced
  overloads (27 of 53 studies) or in simulation only (11). Four studies used faults recorded
  at full scale, and none injected known faults into full-scale data. Four studies considered
  sensor faults, and none treated a wrong model structure as a fault. 45 of 53 methods needed
  measurements beyond routine plant instruments, 18 reported any result on fault-free data,
  and 2 could decline to give an answer.
- **Calibration**: of 98 studies, 15 examined whether their parameters could be identified
  from the data, 14 reported parameter uncertainty, 2 dealt with uncertainty in feed
  composition, and 30 tested the model on data not used for fitting.
- **The link between them**: no study tested a procedure that decides the cause of a
  model–plant mismatch before refitting.
- **The scoping arm** found recent and mixed evidence for pretrained general-purpose models
  in process monitoring, mostly on a simulated chemical plant.

**Conclusions.** The evidence for diagnosing digester faults from routine full-scale data
is thin. The step that would separate sensor, feed and state problems from a genuine change
in kinetics, before recalibration, is missing from the literature. The field needs test
data with known fault causes, built from the variables a working plant records, with
fault-free periods scored and with the option to abstain. These findings rest on the
openly accessible part of the literature; most eligible reports could not yet be read.

**Keywords:** anaerobic digestion; ADM1; fault detection and diagnosis; model calibration;
identifiability; soft sensors; systematic review

**Protocol.** `docs/review/protocol.md` in the project repository, made public on
7 December 2026 before the search. The Open Science Framework registration was completed
after the search began.

# 1. Introduction

## 1.1 Anaerobic digestion and its models

Anaerobic digestion is the breakdown of organic matter by microorganisms in the absence of
oxygen. It turns sewage sludge, manure, food waste and industrial wastewater into biogas
(mostly methane and carbon dioxide) and a stabilised residue, the digestate. The process
runs as a chain of steps carried out by different microbial groups:

1. Large organic molecules are broken down (disintegration and hydrolysis).
2. The products are fermented into volatile fatty acids (VFA) such as acetate and
   propionate.
3. Methanogenic archaea convert acetate and hydrogen into methane.

The steps run at different speeds and respond differently to disturbances. When the
methane-forming step falls behind, acids accumulate, alkalinity (the reactor's capacity to
absorb acid) is consumed, the pH falls, and the reactor can sour and stop producing gas.
Preventing this, and recovering from it, is a large part of operating a digester.

Mathematical models describe these steps as a set of differential equations, one for the
concentration of each substance and microbial group over time. The most widely used is the
IWA Anaerobic Digestion Model No. 1 (ADM1) [1]. It has about two dozen state variables and
many kinetic and stoichiometric parameters. Reduced models such as AM2 [2] keep two
reactions and a handful of parameters, which makes them easier to fit to data and to use
for monitoring and control. Models of this kind are used to design digesters, to plan
feeding, to train operators and, increasingly, as the core of model-based monitoring, in
which the model's prediction is compared with what the plant measures.

## 1.2 Why a model stops matching its plant

A model calibrated once does not stay calibrated. Over weeks and months its predictions
drift away from the plant's measurements. The common response is to recalibrate: adjust
kinetic parameters until the predictions match again. That response is correct only if the
plant's kinetics have actually changed. The mismatch can have at least five causes, and each
calls for a different response:

| Cause | What has gone wrong | Example | Appropriate response |
|---|---|---|---|
| Sensor | A measurement is wrong | A drifting pH probe or a blocked gas meter | Correct or replace the sensor; do not refit |
| Feed | The input is not what the model was told | The share of fat in the substrate has changed | Correct the feed description |
| State | The reactor's condition has moved | Acids have accumulated after an overload | Update the model's state, not its parameters |
| Parameter | The process itself has changed | The microbial community has adapted to ammonia | Recalibrate the affected parameters |
| Structure | The model lacks a mechanism that now matters | Foaming or an inhibition not in the model | Extend or change the model |

: Table 1. Five causes of a mismatch between a digester model and its plant.

Refitting kinetics to correct a sensor fault, a feed change or a state change produces a
model that fits the recent past for the wrong reason, and so predicts the future badly. A
system that keeps a digester model useful in operation must therefore decide which cause it
faces before it decides to recalibrate. It must also be able to say "the data cannot tell"
when that is the case.

## 1.3 Two literatures that rarely meet

Two bodies of work bear on this decision.

The first is **process monitoring and fault diagnosis** of digesters. It includes early-warning
indicators such as the ratio of volatile fatty acids to alkalinity, statistical process
monitoring, and state observers and soft sensors. A state observer is a model that is
continuously corrected by measurements to estimate quantities that are not measured
directly. A soft sensor is a model that estimates a hard-to-measure variable from
easy-to-measure ones. The literature also covers expert systems and, more recently,
machine learning.

The second is the **calibration and identification** of digestion models: choosing which
parameters to estimate, estimating them from data, and asking whether the data contain
enough information to pin them down. That last question is called identifiability.

Reviews of each literature exist. As far as we know, none is a systematic review with a
public protocol, and none asks whether the two are connected. That is, does any method
decide what kind of mismatch it faces before recalibrating, and test that decision?

## 1.4 Aims and questions

This review asks five questions. The first four concern anaerobic digestion:

- **Q1.** Which methods have been used to detect and diagnose faults and abnormal
  conditions, and which kinds of cause (sensor, feed, state, parameter, structure) do they
  distinguish?
- **Q2.** What data do these methods need, and how were they tested? We looked at the
  variables, sampling frequency and instruments beyond those a working plant routinely has.
  We also looked at whether tests used simulated, laboratory, pilot or full-scale data;
  whether faults were real or deliberately created; whether performance on fault-free data
  was reported; and whether the method could decline to answer.
- **Q3.** How are dynamic models calibrated and recalibrated against plant data? We asked
  which parameters are estimated, by what method, and with what treatment of
  identifiability, uncertainty and uncertain feed composition. We also asked what test is
  made on data not used for fitting, and what triggers a recalibration.
- **Q4.** Which studies connect diagnosis and calibration, and which test a method on a
  second plant?

The fifth is a scoping question about neighbouring fields:

- **Q5.** In wastewater treatment and the process industries, which approaches to fault
  diagnosis or calibration fall into any of three groups?
  1. They are trained partly on simulated data and tested on real data.
  2. They are built on a pretrained general-purpose model, such as a large language model.
  3. They are tested across plants.

  These are candidate ingredients for a system that diagnoses digesters from routine data.

# 2. Methods

## 2.1 Protocol, reporting and amendments

The review followed a protocol written before the search. It was made public in the
project's repository on 7 December 2026, before the formal search on 8 December.
Registration on the Open Science Framework was completed only after the search began, so the
review is not described as prospectively registered.

The protocol followed PRISMA-P [6]. The review is reported to PRISMA 2020 [3] and PRISMA-S
[4], the guidelines for reporting systematic reviews and their searches, and to PRISMA-ScR
[5] for the scoping arm.

Nine amendments (A1 to A9) were made during the review. Each is dated and justified in the
protocol. In short:

- **A1** records that registration followed the start of the search.
- **A2** records that Scopus was searched through its programming interface.
- **A3** discloses trial runs of the searches.
- **A4** sets aside records that are not research reports, such as datasets and errata.
- **A5** clarifies three criteria after the calibration round.
- **A6** covers screening on title alone and a separate audit.
- **A7** starts full-text screening with the texts in hand and screens audit records blind
  among them.
- **A8** allows reading full texts through the Consensus service.
- **A9** closes this version on the evidence that could be read on 9 and 10 December 2026,
  at the lead author's request.

## 2.2 Eligibility criteria

**Core review.** A study was included if it met all four inclusion criteria:

- **I1, process.** Anaerobic digestion at any scale, real or simulated.
- **I2, task.** At least one of two tasks:
  - detecting, isolating or diagnosing a fault, anomaly, instability or sensor error;
  - calibrating, identifying or recalibrating a dynamic mechanistic or hybrid model
    against time-series data.
- **I3, evidence.** Primary research reporting a method and a result.
- **I4, form.** In English, with a full text.

Soft sensors and observers counted under the first task only when they were used for, or
tested on, monitoring or diagnosis.

Ten exclusion criteria were applied in order, and the first that applied was recorded:

- **E1** another process;
- **E2** anaerobic digestion but neither task;
- **E3** prediction only, such as forecasting gas production with no monitoring or
  calibration question;
- **E4** curve fitting to batch tests only, such as a first-order or Gompertz fit to
  cumulative gas;
- **E5** instrument work only;
- **E6** no data;
- **E7** a review or an abstract only;
- **E8** not in English;
- **E9** full text not obtained;
- **E10** a duplicate report.

Simulation-only studies were included and flagged. How much of the evidence rests on
simulated plants is one of the review's findings, not a reason to drop studies.

**Scoping arm.** A study was included under three conditions:

- It concerned a wastewater, bioprocess or process-industry plant.
- Its task was fault diagnosis, soft sensing for monitoring, or model calibration.
- It used at least one of: training on simulated data with testing on real data; a
  pretrained general-purpose model; or testing on a plant other than the development plant.

## 2.3 Information sources and search strategy

On 8 December 2026 we searched OpenAlex [7], PubMed and arXiv through their public
interfaces, and Scopus through its search programming interface.

The core search had three blocks of terms joined as A AND (B1 OR B2 OR B3):

- **A, process:** for example "anaerobic digestion", "biogas plant", "ADM1", "UASB".
- **B1, diagnosis:** for example "fault detection", "sensor fault", "early warning",
  "process monitoring", "soft sensor", "state estimation".
- **B2, calibration:** for example "calibration", "parameter estimation",
  "identifiability", "uncertainty", "Kalman filter", "digital twin".
- **B3, learned models:** for example "machine learning", "neural network", "data-driven".

Terms were searched in titles, abstracts and author keywords. Database-assigned keywords
were not searched, because they attach words such as "calibration" to papers that are not
about it. Four smaller searches served the scoping arm.

The exact strings, the date and time of every run and every count are in the repository
(`docs/review/search/`). The Web of Science, planned in the protocol, was not searched for
this version.

After the included studies were known, we ran citation searching through OpenAlex. We took
the reference lists of the included studies (backward searching) and the works that cite them
(forward searching), and screened them in the same way.

## 2.4 Selection of studies

**Who screened.** Screening was carried out by an AI system, a large language model (Claude,
Anthropic), working to written instructions that restate the protocol's criteria. Two human
reviewers working independently are the usual standard; this deviation was made for
capacity. Four measures took the place of a second human reviewer:

1. **Two independent passes.** Each record was screened twice, in separate runs that could
   not see each other's decisions. The second run saw the criteria in a different order and
   was told to argue for inclusion when in doubt.
2. **Adjudication.** At title and abstract, any remaining doubt sent a record forward to
   full text. At full text, disagreements went to a third, adjudicating pass, which had to
   name the criterion it applied.
3. **A calibration round.** The first 150 records were screened and the disagreements read
   before the rest. Three wordings of the criteria were clarified as a result (amendment A5).
4. **An audit.** A random 5 % of the records excluded at title and abstract was re-read on
   full text where an open copy existed. The draw for records with an abstract was kept
   separate from the draw for records excluded on title alone.

Records with no abstract in any source were screened on their title alone. They were
excluded only when the title itself met a criterion, for example by naming another process.

**How agreement was measured.** We report raw agreement between the passes and Cohen's kappa
[8]. Kappa is the agreement beyond what chance alone would produce: 0 means chance level and 1
means perfect agreement. For the audit we report the share of exclusions found to be wrong,
with a 95 % Wilson score interval [9], a confidence interval suited to small counts and
proportions near zero. Because both passes are the same model, their errors are not
independent in the way two people's are, so agreement measures consistency rather than
correctness.

**Full texts.** Full texts were sought first as open-access copies located through OpenAlex,
Semantic Scholar, Europe PMC and arXiv. Copies held by the Consensus service were then read
in place without being stored. A report that could not be obtained by these routes is
reported as sought but not retrieved and is listed for the next version of the review.

## 2.5 Data extraction

For each included study, a first pass filled a structured form from the full text. A
second, independent pass then checked every field against the full text, corrected it where
needed and recorded each correction with its reason. The form recorded the following:

- **Identity:** the country of the plant or laboratory, and funding and competing interests
  as stated.
- **Process:** scale (laboratory, pilot, full, simulation only, mixed), reactor volume and
  type, temperature regime, substrate and mode of operation.
- **Data:** measured or simulated (and which simulator); the variables used; sampling
  interval; record length; number of reactors or plants; and which variables go beyond
  routine full-scale instrumentation. We counted as routine: flows, pH, temperature, biogas
  flow and composition, level, and occasional laboratory analyses of chemical oxygen demand,
  solids, VFA and alkalinity. We also recorded whether the data and the code are openly
  available.
- **Diagnosis:** the task (detect, isolate, diagnose or estimate), and the causes considered,
  mapped to sensor, feed, state, parameter or structure. Also how the true cause of each
  fault was known: a recorded real event, a deliberately induced fault, faults injected into
  real data, or simulation. We recorded the method family and method, the training and test
  data and how they were separated, the reported metrics, behaviour on fault-free data,
  whether the method can abstain, and what it was compared with.
- **Calibration:** the model (ADM1, a reduced ADM1, AM2 or another); the parameters
  estimated and how they were chosen; the estimation method; and any identifiability
  analysis. Also how feed composition and the initial state were handled, what uncertainty
  was reported, the fit and validation metrics, whether the model was tested on data not
  used for fitting, and whether and when it was recalibrated.
- **Link:** any step that attributes a mismatch to a cause before refitting, and any test on
  a second plant.
- **Limits:** the authors' stated limitations.

Numbers were recorded with their units as reported. Short quotations of no more than 20 words
were used only to support appraisal answers.

## 2.6 Appraisal of the included studies

There is no validated tool for appraising engineering studies of this kind. We therefore
used a checklist written for this review. Its items are adapted from PROBAST [10], a tool
for prediction-model studies, and QUADAS-2 [11], a tool for diagnostic accuracy studies,
wherever their items carry over. Each item was answered yes, partly, no or unclear, with
the supporting passage, using the same two-pass procedure as extraction. No study was
excluded on appraisal and no summary score was computed.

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

: Table 2. Appraisal items for diagnosis studies (D1 to D7) and calibration studies (C1 to C7).

Scoping-arm studies were charted but not appraised, as is usual for scoping reviews.

## 2.7 Synthesis

Synthesis was narrative, supported by structured tables. Two evidence maps were drawn.

The first map crosses the cause each diagnosis study considers with the level at which it was
tested. There are four levels:

1. Simulated only.
2. Laboratory or pilot reactor with faults induced on purpose.
3. Full-scale data into which known faults were injected.
4. Full-scale data with recorded real faults.

The second map crosses the calibrated model with calibration practice (items C1 to C6).

We also counted studies over time, the share with open data or code, and the share
reporting any negative result. We made the comparisons planned in the protocol: simulated
against real data, and before against after 2015.

We did not attempt a meta-analysis, because the studies use different plants, faults and
metrics. All tables and figures are generated by scripts from the extraction file and can be
regenerated from the repository. Where we report approximate counts from grouping the free
text of the extraction forms (for example, of estimation methods), we say so.

# 3. Results

## 3.1 Study selection

Figure 1 shows the flow of records through the review.

**Title and abstract stage.**

- The searches returned 13,224 records. Removing 5,982 duplicates left 7,242, and setting
  aside 85 that were not research reports left 7,157 to screen. Of these, 1,890 had no
  abstract and were screened on title alone.
- Agreement between the two passes was 95.6 % to 97.8 % for the decision "send forward or
  exclude" (kappa 0.91 to 0.94).
- No record was included by one pass and excluded by the other. 2,209 records went forward
  to full text, and 4,948 were excluded.
- Of 50 exclusions re-read on full text in the audit, none was eligible. This puts the rate
  of wrong exclusions at title and abstract below about 7 % (95 % interval 0 % to 7.1 %).
- Only one of the 59 records sampled from the title-only exclusions had an open full text,
  so that audit says little.

**Full-text stage.**

- With the 249 audit-sample records, 2,458 reports were sought. Open-access copies were
  obtained for 384, and 81 more were read through Consensus.
- Agreement on full text was 96.4 % (kappa 0.92) for the open-access papers, where the 14
  disagreements were adjudicated. For the papers read through Consensus it was 90.5 % (kappa
  0.67).
- 2,022 reports could not yet be retrieved or read twice. They are listed in the repository,
  ordered by how likely they are to be relevant.
- Of the 465 reports read, 145 were included and fully extracted, 247 were excluded (51 of
  them audit records whose exclusion was confirmed) and 24 await a second reading. Another
  49 were included through Consensus but could not yet be extracted.

**Citation searching.**

- Backward and forward searching of the included studies found 5,232 records not already
  known. Two passes screened them on title and abstract (97.0 % agreement, kappa 0.86), and
  731 went to full text.
- Open texts were found for 27 of the 92 records that at least one pass judged includable.
  Read by two passes, 18 of the 27 were included and extracted.
- So 18 of the 163 extracted studies (11 %) were found only by citation searching. This is
  the protocol's measure of what the database searches missed. The true share is higher,
  because most records from citation searching are not yet read.

![Figure 1. PRISMA 2020 flow diagram. Counts are computed from the screening files.](figures/fig1_prisma.png){width=95%}

## 3.2 Characteristics of the included studies

The 163 extracted studies comprise 144 in the core review and 19 reports in the scoping arm.
Two of the scoping-arm reports describe the same study.

Of the 144 core studies:

- **Scale:** 70 were run at laboratory scale, 18 at pilot scale and 14 at full scale; 22
  combined scales and 18 were simulation only.
- **Data:** 89 used measured data, 16 simulated data and 39 both.
- **Temperature:** 84 operated in the mesophilic range (around 35 °C) and 10 in the
  thermophilic range (around 55 °C); the rest did not say or used other temperatures.
- **Sampling:** about 65 used online or sub-daily measurements and about 37 daily ones; for
  the rest the interval was unclear or not reported.
- **Tasks:** 53 diagnose faults, 98 calibrate models and 10 do both.
- **Publication date:** the literature is recent and growing. 55 of the 144 studies appeared
  from 2023 onwards (Figure 4).

Supplementary Table S1 lists every included study with its characteristics and appraisal
answers.

## 3.3 Fault detection and diagnosis (Q1, Q2)

**Tasks.** Most diagnosis studies only detect that something is wrong (38 of 53). Fewer go
further:

- 19 estimate an unmeasured quantity, such as an acid concentration or a fault's size.
- 6 isolate which part of the system is faulty.
- 6 diagnose the cause of the problem.

**Faults studied and how the truth was known.** Figure 2 crosses the cause each study
considers with the level at which it was tested.

The typical study runs a laboratory or pilot reactor and disturbs it on purpose, by raising
the organic or hydraulic load, changing the feed or adding an inhibitor. It then shows that an
indicator or a model detects the resulting acidification. The fault is therefore almost always
a feed event (22 studies at laboratory or pilot scale) or a change in the reactor's state (13).

The true cause was known because the fault was induced deliberately in about 20 studies, and
because it was simulated in 7. A real event was recorded in about 10. In about 12 studies no
specific fault was defined at all: the method was shown to track the process.

Only one study injected known faults into real data. None did so at full scale, although
this is the cheapest way to obtain known causes on real plant data.

![Figure 2. Diagnosis studies by cause considered and level of test. A study is counted once for each cause it considers.](figures/fig2_evidence_map.png){width=90%}

**Sensor and structural faults.** Four studies address faults in the measurements themselves:

- an interval observer that flags faulty instruments [S79];
- condition-based maintenance of an anaerobic reactor with a neural network
  [S62];
- an observer that estimates the size of sensor faults on a simulated reactor
  [S76];
- a field-monitoring thesis that also considered measurement problems [S87].

No study treats a wrong model structure as a fault class to be diagnosed, although many
calibration studies blame unexplained misfit on missing mechanisms (Section 3.5).

**Studies at full scale.** Only four studies use faults recorded at full scale:

- a machine-learning study of infrequent adverse events at a biogas plant [S154];
- a thesis on agricultural biogas plants with learned soft sensors and a spectroscopic
  probe [S141];
- a thesis applying statistical process monitoring to limited plant data [S143];
- a thesis that monitored pH remotely on about ten small field digesters and traced the
  instability episodes to feeding [S87].

**Data needed.** The diagnosis methods most often use the following variables, in
approximate counts:

- methane or carbon dioxide content (44 studies);
- pH (37);
- volatile fatty acids (33);
- biogas flow (29);
- alkalinity or the ratio of acids to alkalinity (17);
- dissolved or gaseous hydrogen (9);
- microbial community data (8).

The difficulty is frequency. 45 of the 53 methods need at least one measurement beyond
routine full-scale instrumentation. Most often this is VFA measured more often than a plant
laboratory would, molecular data on the microbial community, or a special probe such as a
spectroscopic or hydrogen sensor. Only eight methods work from routine variables alone.

**Methods.** The methods fall into six families:

- **Observers and other model-based methods (13 studies).** These compare a model's output
  with measurements and interpret the difference.
- **Rule-based and expert systems (9).** These encode operators' knowledge as rules or fuzzy
  logic.
- **Neural networks (7).**
- **Principal component analysis and related statistical monitoring (6).** These learn the
  normal pattern of correlation among variables and flag departures from it.
- **Other machine learning (6).**
- **Indicators and indices (12).** These include acid-to-alkalinity ratios, microbial
  indicator taxa and kinetic indices, judged against a threshold.

**How well they were tested.** Figure 3 summarises the appraisal.

- **Separate test data (D1).** Only 5 studies tested their method on data separate, in time
  or by plant, from the data used to build or tune it; 17 did so partly.
- **False alarms (D3).** Only 2 fully reported how the method behaves on fault-free data, and
  23 did so partly. This is what an operator most needs to know: a method that raises an
  alarm every week will be switched off.
- **Baseline (D5).** 21 compared the method with a simpler baseline on the same data.
- **Variability (D6).** 5 reported variability across repeated runs or events.
- **Abstaining.** Two methods can decline to give an answer [S129][S87];
  in the second, a person makes the diagnosis after an automatic alarm.
- **Openness.** Data are openly available in 7 studies and code in 4.

![Figure 3. Appraisal answers per item, as a share of the diagnosis (D1 to D7) and calibration (C1 to C7) studies. Shares may not reach 100 % where an item was not applicable.](figures/fig3_appraisal.png){width=95%}

## 3.4 Model calibration (Q3)

**Models.** 98 core studies calibrate a dynamic model:

- 28 use the full ADM1;
- 24 use a reduced or modified ADM1;
- 9 use AM2 or a close relative;
- 37 use another model, often a simple kinetic model of one or two steps.

Most calibrations were done at laboratory scale (53 studies), then mixed scales (17), pilot
scale (12), full scale (10) and simulation only (6).

**What is estimated.** The parameters estimated most often were, in approximate counts:

- maximum uptake rates of the microbial groups (about 38 studies);
- hydrolysis or disintegration constants (34);
- half-saturation constants (28);
- inhibition constants (27);
- yields or substrate fractions (24);
- gas-liquid transfer coefficients (16).

Most studies estimate a handful of parameters chosen by sensitivity analysis or by
experience and take the rest from the literature, usually the ADM1 defaults.

**How they are estimated.** By an approximate grouping of the descriptions:

- about 61 studies minimise the squared difference between model and data with a standard
  optimisation routine;
- about 22 adjust parameters by hand until the curves match;
- about 8 use evolutionary or swarm optimisation;
- 6 use recursive or filter-based estimation;
- 5 use Bayesian methods.

In the Bayesian studies, prior knowledge and data are combined to give a probability
distribution for each parameter.

**Feed and initial state.** In about 61 studies the feed was characterised by measurement,
for example of its organic content or solids. In about 37 its composition was assumed from
the literature, and in about 25 part of the feed description was itself estimated from the
data. The feed is often the least known input, but its uncertainty was addressed fully in
only 2 studies and partly in 32.

**Identifiability, uncertainty and validation.** Table 3 and Figure 3 show how often good
practice was followed. Across the 98 calibration studies, with "partly" answers in brackets:

- identifiability was examined in 15 (23);
- the model was tested on data not used for fitting in 30 (18);
- parameter uncertainty was reported in 14 (13);
- the fitted model was compared with the default or uncalibrated model in 19 (15).

Few studies do all of these together. Two examples that do:

- On a full-scale reactor treating sugarcane vinasse, two parameters were estimated with
  their standard errors and the model was then tested on a second year of data
  [S45].
- A study on a continuously fed 12-litre reactor combined an identifiability analysis,
  confidence intervals from the Fisher information matrix and repeated re-estimation over
  time windows [S23].

One study shows why identifiability matters. Its sensitivity and collinearity analysis found
that the three parameters of an inhibition model could not be estimated together from the
data, and the authors therefore estimated only one [S94].

| Model | Studies | Identifiability examined | Tested on held-out data | Parameter uncertainty | Feed uncertainty addressed | Compared with default model |
|---|---|---|---|---|---|---|
| ADM1 | 28 | 13 | 15 | 10 | 11 | 17 |
| Reduced ADM1 | 24 | 9 | 14 | 6 | 12 | 9 |
| AM2 | 9 | 6 | 4 | 3 | 3 | 0 |
| Other | 37 | 10 | 15 | 8 | 8 | 8 |

: Table 3. Calibration practice by model: number of studies answering yes or partly to each appraisal item.

**Recalibration.** 33 studies recalibrate their model or say when they would. Most of these
refit parameters separately for each experimental period or operating condition. That
reveals how much the estimates move:

- In one study, repeated calibration every five feeding cycles showed the hydrolysis constant
  varying by up to a factor of four [S157].
- In another, a mismatch after a change of substrate was resolved by changing the feed
  characterisation rather than the kinetics [S25].

Few studies state in advance what should trigger a recalibration; most recalibrate whenever a new
experimental period begins.

**Openness.** Data are openly available in 8 calibration studies and code in 10.

## 3.5 The link between diagnosis and calibration (Q4)

Ten studies perform both diagnosis and calibration, but they treat them as parallel tasks
rather than linking them. More broadly, 63 of the 144 core studies say something about where
a model–plant mismatch came from.

Read one by one, nearly all of these are attributions made after the fact and in words. A
typical example is "the misfit after day 75 is probably due to a pH drop that is not in the
model". The authors offer an explanation, but do not test it or use it to decide what to
refit.

A few studies do act on an attribution before refitting:

- After scheduled maintenance, one study checked step by step whether acidification
  explained the mismatch, then adjusted initial conditions before touching kinetics. Because
  the kinetic change that remained was implausible, the authors found a heating fault
  [S43].
- A structured symptom matrix points to one faulty sensor [S79].
- A mismatch in solids was attributed to settling in unmixed reactors. The authors added a
  settling step to the model instead of refitting rates [S112].
- Periods with measurement drift or unmeasured changes in substrate were excluded from
  evaluation rather than absorbed by refitting [S141].

These are the right instincts. They are applied by hand, case by case, and none is evaluated
as a procedure.

**No study tests a procedure that decides between sensor, feed, state, parameter and
structure before recalibration.**

Tests on a second plant are equally rare:

- Learned models trained on one study's reactors performed poorly when applied to two other
  studies' reactors [S17].
- One calibration was checked on a parallel digester of the same design [S131].

## 3.6 Planned comparisons

**Simulated against real data.** Of the 53 diagnosis studies, 11 were tested on simulation
alone and 42 on real data at some scale. Reporting of fault-free behaviour was rare in both
groups (2 of 11 and 16 of 42). Comparison with a simpler baseline was more common in the
simulation studies (7 of 11) than in the real-data studies (14 of 42), probably because a
simulator makes repeated comparisons cheap.

**Before against after 2015.** Studies published from 2015 onwards follow good practice more
often than earlier ones. Among calibration studies:

| Practice | Before 2015 (15 studies) | From 2015 (83 studies) |
|---|---|---|
| Identifiability examined (C1) | 1 | 14 |
| Tested on held-out data (C2) | 4 | 26 |
| Parameter uncertainty reported (C3) | 0 | 14 |

Among diagnosis studies, the most important items have not improved:

| Practice | Before 2015 (7 studies) | From 2015 (46 studies) |
|---|---|---|
| Separate test data (D1) | 1 | 4 |
| Fault-free behaviour fully reported (D3) | 0 | 2 |

## 3.7 Scoping arm (Q5)

The 19 reports describe 18 studies. Most were published in 2025 and 2026, and most come
from the process industries (14), with two from wastewater treatment. Most of the
process-industry studies are tested on the Tennessee Eastman process [12], a widely used
simulation of a chemical plant with a standard set of faults.

**Pretrained general-purpose models (10 studies).** Large language models were used as
diagnostic assistants that read monitoring output and propose causes, as layers that
coordinate specialised diagnostic tools, or as the core of soft sensors. Time-series
foundation models, which are pretrained on many unrelated time series, were used for anomaly
detection. The results are mixed:

- A zero-shot time-series foundation model, used without any training on the target plant,
  was not competitive with simple baselines for anomaly detection (F1 score 0.48 against
  0.83). The F1 score combines the share of real faults found with the share of alarms that
  are real [S127].
- A language model placed above a fitted diagnostic specialist improved on the language
  model alone, but stayed below the specialist [S69].
- Language models reading the variables that contribute most to a principal-component alarm
  named the correct fault among their top three in 7 to 9 of 11 cases [S68].

**Transfer from simulation or between plants (5 studies).**

- Pretraining soft sensors on a dynamic process simulator and fine-tuning them on plant data
  helped most when plant data were scarce [S59].
- In small wastewater treatment plants, a soft sensor based on pH transferred between plants
  without retuning, with 79 % to 94 % accuracy, while one based on dissolved oxygen needed
  retuning [S110].

None of these methods has yet been applied to anaerobic digestion.

## 3.8 Negative results and reporting bias

61 of the 144 core studies report at least one negative result. Examples are a model that
failed to predict a recovery, a method that missed some events, or parameters that could not
be identified. Methods that fail entirely are seldom published, so the scarcity of reported
failures in diagnosis is not evidence that the methods work.

![Figure 4. Core studies with a diagnosis or calibration task, by period of publication.](figures/fig4_over_time.png){width=80%}

# 4. Discussion

## 4.1 Principal findings

Three findings stand out.

**First, fault diagnosis of digesters is demonstrated, but rarely tested in operation.**
Detecting acidification after a deliberate overload of a small, richly instrumented reactor
has been shown many times, with indicators, observers, statistical monitoring and learned
models. It has hardly been shown on routine full-scale data with real faults: four studies.
Almost no study reports the false-alarm rate on normal operation that an operator would need.
Sensor faults, the most common practical reason for a model to receive a wrong input, are
addressed by four studies. Structural error is addressed by none.

**Second, calibration is common, but rigour is not.** ADM1 and its relatives are calibrated
in dozens of studies. But fewer than one in six examines whether the estimated parameters are
identifiable, and fewer than one in three tests the calibrated model on data not used for
fitting. Uncertainty in feed composition is almost never treated, although it is often the
least known input and can mimic a change in kinetics. Practice has improved since 2015, but
from a low base.

**Third, the decision this review started from is missing.** Many papers discuss, after the
fact, why their model and plant disagree. None tests a procedure that decides, before
refitting, whether the disagreement comes from a sensor, the feed, the reactor's state, a
parameter or the model's structure. The few studies that act on such a judgement do so by hand
and do not evaluate it.

## 4.2 Why the gap exists

The review cannot establish why, but the evidence suggests three reasons.

1. **Ground truth is scarce.** To evaluate a diagnosis you must know the true cause of each
   fault. At full scale this is rarely recorded, which pushes researchers to laboratory
   reactors where they create the fault themselves. Injecting known faults into real plant
   data, or using a realistic simulator of the plant and its sensors, would provide ground
   truth at scale. Only one study did the former.
2. **The two tasks have different aims.** Diagnosis studies aim to keep a reactor stable;
   calibration studies aim to predict its performance. A study set up for one aim rarely
   collects the data needed for the other, such as known fault causes or held-out periods.
3. **Success is easier to show than reliability.** A method that detects an induced overload
   looks successful. A method's false-alarm rate on months of normal operation, or its failure
   on a second plant, takes more data and effort to measure and is less attractive to report.

## 4.3 What a convincing study would look like

The findings point to the elements that would make a study of diagnosis before recalibration
convincing to a plant operator and a reviewer:

1. **Known causes.** The true cause of every fault must be known independently of the method.
   This means injecting faults of all five kinds into real data, or using a simulator whose
   faults are known, with the results confirmed on real data.
2. **Routine variables.** The method should use only measurements a working plant records,
   at the frequency it records them. Additional measurements should be reported as an extra
   cost.
3. **Fault-free periods.** The false-alarm rate on normal operation must be reported, as
   well as detection on faults.
4. **The option to abstain.** When the data cannot distinguish the causes, the method should
   say so rather than guess, and its abstentions should be scored.
5. **Proper calibration.** Parameters should be refitted only when the diagnosis points to a
   parameter change. Identifiability should be examined and the refitted model tested on
   data it was not fitted to.
6. **A second plant, and simple baselines.** The method should be tested on a plant other
   than the one it was developed on, and compared with simple, scripted baselines on the same
   data.

None of these elements is standard in the literature we reviewed, and no study combines them.

## 4.4 Implications for pretrained and learned methods

The scoping arm shows that large language models and time-series foundation models are
being tried for process diagnosis. The early results are mixed: they can help interpret
monitoring output, but they do not reliably beat simple, well-tuned baselines. Two lessons
for anaerobic digestion follow:

- Any evaluation of such methods must include strong, simple baselines.
- These methods are most promising where they are hardest to test: reasoning across several
  possible causes, using knowledge that a narrow model lacks. That makes the known-cause test
  data described in Section 4.3 a precondition for evaluating them fairly.

## 4.5 Strengths and limitations

**Strengths.**

- The review followed a protocol made public before the search.
- Every search, record and decision, with its reason, is public, and the tables and figures
  are regenerated by scripts.
- Each stage used two independent passes, with an audit of exclusions.
- Extraction was checked field by field against the full text; the checking pass corrected
  199 fields in 98 of the first 145 studies.

**Limitations.** These are serious, and readers should weigh the findings accordingly.

1. **Most eligible reports were not read.** 2,022 of the 2,458 reports sought could not yet
   be retrieved or finished, nor could 704 of the 731 records sent to full text by citation
   searching. Open-access papers are, on average, newer and from particular publishers and
   countries, so they are not a random sample. The counts in this review may not hold for the
   whole literature. That 11 % of included studies came only from citation searching also
   shows that the database searches missed relevant work.
2. **The screening, extraction and appraisal were done by one AI model**, in independent
   passes, rather than by two people. Agreement between passes measures consistency, not
   correctness. No person has yet re-checked a sample of the decisions; verification sheets
   for this purpose are prepared.
3. **The Web of Science was not searched**, and citation searching was done only once.
4. **The protocol was made public before the search but registered only after the search
   began.**
5. **The appraisal checklist is the review's own and has not been validated.** For some
   items most answers are "partly", which limits what they can show.
6. **Classifying each study's faults into five causes and its test into four levels is our
   own judgement.** Some counts in Sections 3.3 and 3.4 come from grouping free text and are
   approximate.

## 4.6 Next steps

This is version 1 of the review. Version 2 will be produced the same way, adding:

- the reports that could not be read for this version, which the authors will obtain through
  institutional access;
- the search of the Web of Science;
- a check of a random sample of the AI's decisions by a person, with agreement reported.

# 5. Conclusions

On the openly accessible evidence, three conclusions follow:

- Fault diagnosis of full-scale anaerobic digesters from routine data, with known causes, is
  rarely tested.
- Sensor and structural faults are almost unstudied.
- No method decides what kind of mismatch it faces before recalibrating a model.

Calibration of digestion models is common, but examining identifiability, reporting
uncertainty and testing on held-out data remain the exception.

What the field needs most is test data with known fault causes, built from the variables a
working plant records, scored on fault-free periods as well as on faults, and allowing a
method to say that it cannot tell.

# Declarations

**Use of artificial intelligence.** Searching the open sources, screening, data extraction,
appraisal and the drafting of this manuscript were carried out by Claude (Anthropic), an AI
system, under the protocol, with every decision recorded with its reason. The authors are
responsible for the review, may overrule any decision, and will verify a random sample of
decisions before submission.

**Data and code availability.** All search strings, records, screening decisions,
extraction forms, analysis scripts and figures are in the project repository under
`docs/review/`. Abstracts and full texts are not redistributed, under the publishers' terms.

**Funding, competing interests and author contributions.** [To be completed by the authors.]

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

[S17] Dries Boers, Olivier Chapleur, Anders F. Andersson, et al. Comparing the performance of functional versus taxonomic metagenomics for detecting ammonia disturbances in the biogas system. FEMS Microbiology Ecology. 2026;102(5):fiag029. doi:10.1093/femsec/fiag029

[S23] Davide Carecci, Giulia Quarta, Arianna Catenacci, et al. Modelling of agro-zootechnical anaerobic co-digestion for full-scale applications. Systems and Control Transactions. 2025;4:2310-2315. doi:10.69997/sct.193145

[S25] Arianna Catenacci, Matteo Grana, Francesca Malpei, et al. Optimizing ADM1 Calibration and Input Characterization for Effective Co-Digestion Modelling. Water. 2021;13(21):3100. doi:10.3390/w13213100

[S43] Andrés Donoso‐Bravo, María Constanza Sadino-Riquelme, Martín Vicencio, et al. How Scheduled Maintenance Affects Anaerobic Digester Supervision Through Modelling: A Practical Approach. Methane. 2024;3(4):561-568. doi:10.3390/methane3040031

[S45] Marcelo Leite Conde Elaiuy, Aiduan Li Borrion, Davide Poggio, et al. ADM1 modelling of large-scale covered in-ground anaerobic reactor treating sugarcane vinasse. Water Science & Technology. 2018;77(5):1397-1409. doi:10.2166/wst.2018.013

[S59] Yu-Da Hsiao, Jia‐Lin Kang, David Shan‐Hill Wong. Development of Robust and Physically Interpretable Soft Sensor for Industrial Distillation Column Using Transfer Learning with Small Datasets. Processes. 2021;9(4):667. doi:10.3390/pr9040667

[S62] Isaías Juárez-Barojas, R. Posada, Alejandro Alvarado-Lassman, et al. Condition-Based Maintenance of an Anaerobic Reactor Using Artificial Intelligence. Electronics. 2023;12(4):799. doi:10.3390/electronics12040799

[S68] Abdullah Khan, Rahul Nahar, Hao Chen, et al. FaultExplainer: Leveraging large language models for interpretable fault detection and diagnosis. Computers & Chemical Engineering. 2025;199:109152-109152. doi:10.1016/j.compchemeng.2025.109152

[S69] Donghwan Kim. When LLMs Sit Above Diagnostic Tools: Unrealized Complementarity in Industrial Fault Diagnosis. arXiv. 2026. doi:10.48550/arxiv.2610.05031

[S76] Francisco‐Ronay López‐Estrada, Jean‐Christophe Ponsart, C.M. Astorga‐Zaragoza, et al. Robust sensor fault estimation for descriptor-LPV systems with unmeasurable gain scheduling functions: Application to an anaerobic bioreactor. International Journal of Applied Mathematics and Computer Science. 2015;25(2):233-244. doi:10.1515/amcs-2015-0018

[S79] Albino Martínez‐Sibaja, C.M. Astorga‐Zaragoza, Alejandro Alvarado-Lassman, et al. Simplified Interval Observer Scheme: A New Approach for Fault Diagnosis in Instruments. Sensors. 2011;11(1):612-622. doi:10.3390/s110100612

[S87] L. Laxmana Naik. An investigation of the potential and the limitations of small-scale biogas in urban Africa. Open University of Cape Town (University of Cape Town). 2019.

[S94] Magela Odriozola, Edo Abraham, Maria Lousada-Ferreira, et al. Identification of the Methanogenesis Inhibition Mechanism Using Comparative Analysis of Mathematical Models. Frontiers in Bioengineering and Biotechnology. 2019;7:93-93. doi:10.3389/fbioe.2019.00093

[S110] Mariane Yvonne Schneider, Viviane Furrer, Eleonora Sprenger, et al. Benchmarking Soft Sensors for Remote Monitoring of On-Site Wastewater Treatment Plants. Environmental Science & Technology. 2020;54(17):10840-10849. doi:10.1021/acs.est.9b07760

[S112] Justin Shih, Ato Fanyin-Martin, Edris Taher, et al. Implementation and process analysis of pilot scale multi-phase anaerobic fermentation and digestion of faecal sludge in Ghana. Gates Open Research. 2017;1:10-10. doi:10.12688/gatesopenres.12754.1

[S127] Martin Uray, Saverio Messineo, Roland Kwitt, et al. Exploring Zero-Shot Foundation Models for Multivariate Time Series Anomaly Detection. arXiv. 2026. doi:10.48550/arxiv.2607.12454

[S129] Rommel Angel Mayorga Vargas, Yoisdel Castillo Álvarez, Reinier Jiménez Borges, et al. Integrated Methodological Framework for Small-Scale Anaerobic Biodigesters: Traceability Between Design, Operation, and Sustainability. AgriEngineering. 2026;8(7):285. doi:10.3390/agriengineering8070285

[S131] G.E. Vera-Perez, Ricardo Domínguez-Puerto, Artemio Pérez-López, et al. Modelling the perturbation effects of the chicken litter overloading shocks on long-term semicontinuous anaerobic digesters. Revista Mexicana de Ingeniería Química. 2023;22(3):1-27. doi:10.24275/rmiq/ia23168

[S141] Christian Wolf. Simulation, optimization and instrumentation of agricultural biogas plants. Maynooth University ePrints and eTheses Archive (Maynooth University). 2013. doi:10.13140/2.1.4875.2641

[S143] Anthony Wu. Process modelling with limited data : application studies in waste treatment and pharmaceutical processes. University of Surrey Open Research repository. 2020. doi:10.15126/thesis.00851912

[S154] [no author listed]. Infrequent adverse event prediction in low carbon energy production using machine learning. arXiv. 2020.

[S157] [no author listed]. Modification and experimental calibration of ADM1 for modelling the anaerobic digestion of solid wastes in demand driven applications. White Rose eTheses Online (University of Leeds, The University of Sheffield, University of York). 2015.


Supplementary Table S1 (`supplementary_S1_included_studies.csv`) lists all 163 included
studies with their characteristics and appraisal answers.
