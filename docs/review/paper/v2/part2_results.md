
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
({S:R0658226a69}, {S:R7f0e570737}, {S:Re8c9760a6f}, {S:W7202273014}). The screening passes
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
  ({S:R05b51417d2});
- a screen of single and ratio indicators for the one that changes first before a failure
  ({S:R0c26a50151}, {S:Rb2d89884d4});
- a dissolved-hydrogen sensor whose ratio to inorganic carbon is compared with the
  VFA-to-alkalinity ratio ({S:R2ee5cb13a1}, {S:Ra8aa0a54f8});
- the ratio of VFA to dissolved calcium, carried from a laboratory to a full-scale foaming
  episode ({S:Rceba9ffb1e}, {S:R4e13a38b3c}, {S:Rf6edaec95a}).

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
- **Known faults injected into data** in one study ({S:R1d360702b3}). The keyword count
  also catches a report in which air was injected into a test bottle ({S:R9b4fc484c5});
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
  ({S:R1d360702b3});
- an observer that estimates the size of three sensor faults on a simulated reactor, in
  an article and the thesis it comes from ({S:W2143326070}, {S:W199291196});
- condition-based maintenance in which neural-network virtual sensors flag a failed COD
  sensor ({S:R6ad1327ee6});
- a field-monitoring study that judged two low pH readings to be misreads
  ({S:W3003726546});
- a full-scale daily index that checks metering accuracy before any change of feed
  ({S:R06d07aba54});
- an Internet-of-Things platform whose authors note, without testing it, that a methane
  sensor may drift with temperature ({S:Radce088efe}).

**Parameter faults (4 studies):**

- after maintenance, an implausible fall in the fitted hydrolysis constant led to the
  discovery of a heating fault ({S:R466c61d2ca});
- daily rate constants fitted from online gas data locate a disturbance in methanogenesis
  rather than hydrolysis ({S:R7bed5f37a1});
- two simulated joint state-and-parameter estimators ({S:Rfa4b9cf7ef}, {S:Rb1192ca3a7}).

**Structural error.** No study treats it as a fault class to be diagnosed. One
simulation study shows the opposite: a nominally tuned observer did not detect a
stoichiometric mismatch between plant and model, and its estimate kept tracking while
the true biomass departed ({S:R2befd6a06d}).

**Studies at full scale with recorded faults (6):**

- machine learning on warning labels from a biogas plant's sensor log ({S:R77fd1a9a8a});
- a thesis on agricultural plants with spectroscopic soft sensors and a retrospective
  analysis of a process failure ({S:Rb035bdf837});
- principal component monitoring of a plant with limited data ({S:Rd1a54a9e03});
- remote pH monitoring of about ten small field digesters, with each instability traced
  to feeding ({S:W3003726546});
- an empirical "foaming potential" ratio compared between a foaming and a non-foaming
  digester ({S:W3114922034});
- foaming and a floating layer at a full-scale plant after an agitator breakdown, traced
  to overloading and poor mixing ({S:Rf6edaec95a}).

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

- metagenomic classifiers tested on reactors of other studies ({S:R5d93b50915});
- microbial signatures tested on two external studies ({S:Rff9d1275db});
- convolutional networks tested on held-out simulated digesters ({S:R1cf600e082}).

**Fault-free behaviour (D3).** This is what an operator most needs to know: a method that
raises an alarm every week will be switched off.

- Four studies reported it fully.
- 35 reported it partly, usually as a qualitative statement that indicators "stayed
  stable" in a control reactor.
- In any form, 30 of 77 said something about it.

The clearest case is a simulation study that counts false alarms per digester per 30
days, with heating faults and pH-probe drift included as nuisances ({S:R1cf600e082}).

**Baselines, variability and openness.**

- 26 studies compared the method with a simpler baseline on the same data (D5).
- 6 reported variability across repeated runs or events (D6).
- Data are open in 8 diagnosis studies and code in 7.

**Abstaining.** Two methods can decline to answer:

- a framework whose decision rules return "data insufficient" when data completeness
  falls below a threshold ({S:R13c819b393});
- a field-monitoring scheme in which a person makes the diagnosis after an automatic
  alarm ({S:W3003726546}).

**The two strongest designs.** Only two studies answered yes to both D1 and D3
({S:R1cf600e082}, {S:Rff9d1275db}). One is in simulation and the other uses community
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
gradient-based optimisation ({S:Rb64927b28e}).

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
surrogate rather than a Bayesian method ({S:Rd2bc79eb1a}).

**Manual adjustment is common.** It remains common in recent studies. In many, the methods
section says only that parameters were "adjusted" ({S:Rfcaeee97fe}, {S:R7acea4e2e0},
{S:Recaa758a09}).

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
  measurement uncertainty was the main source of parameter uncertainty ({S:Rd5309183ee}).
- Another estimated the biodegradable and active fractions of the feed as parameters,
  with confidence intervals ({S:W3154781238}).
- At the other extreme, one design fits the digester's feed composition and keeps all
  kinetics at their defaults. Any mismatch is then assigned to the feed by construction
  ({S:W4390883219}).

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

- a Bayesian treatment of ADM1 ({S:R5e335b3c7d});
- Bayesian calibration of ADM1 for continuous digestion ({S:Rb19d17bfbc});
- global identification with maximum likelihood and uncertainty quantification of a
  reduced ADM1 ({S:Ra3b86a19b0});
- a calibration tool designed to maximise identifiability ({S:Rdb24454638});
- full-scale co-digestion modelling with Fisher-information confidence intervals and
  re-estimation over time windows ({S:W4411815381});
- substrate characterisation for ADM1 ({S:R1013506566});
- a thesis modifying ADM1 for demand-driven digestion of solid waste ({S:R1e06569fed});
- long-term inhibition by impurities in crude glycerol ({S:R093149e769}).

Most of the eight appeared from 2023 onwards.

**Why identifiability matters.** A study of the mechanism of methanogenesis inhibition
found, by sensitivity and collinearity analysis, that the three parameters of one
inhibition model could not be estimated together from its data. It estimated one
({S:W2944139338}). Several others note that hydrolysis and disintegration, or maximum
rates and biomass concentrations, cannot be separated, and report lumped values
({S:W2324674727}, {S:W3008240583}).

**What passes for validation.** In many studies the section called "validation" compares
the model with the same data used to fit it ({S:W4386011364}, {S:R37f62346bd},
{S:Rfcaeee97fe}). The appraisal counts such cases as "no" on C2. Genuine independent tests
include:

- a second year of a full-scale reactor ({S:W2783451976}, {S:Rb64927b28e});
- a later period of the same reactor ({S:W2291374221}, {S:R4b24288619});
- a parallel reactor ({S:R651d383a51}, {S:R86abf66e1a});
- other published experiments ({S:W2602080729}, {S:R90ec8a2a2e}).

### Recalibration

31 of 144 studies recalibrate their model or say when they would. In most, recalibration
means refitting separately for each experimental period, feed or operating condition. That
reveals how much the estimates move:

- **Repeated calibration over time.** Calibration every five feeding cycles showed the
  hydrolysis constant varying by up to a factor of four ({S:R1e06569fed}).
- **Refitting at each change of feed.** At full scale, two parameters were readjusted for
  each of four feeding periods as the substrate mix changed ({S:R973b768c93}). In a
  granular reactor, several parameters were re-estimated between two periods, the
  inhibition constant by an order of magnitude ({S:W2754625564}).
- **Correcting the feed instead.** After a change of substrate, a mismatch was resolved
  by changing the feed characterisation rather than the kinetics ({S:R24faea14fe}).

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
  of substrate ({S:Recaa758a09});
- a lower fit put down to poorly characterised feedstocks ({S:R4b24288619});
- a transient mismatch put down to the lumped hydrolysis of the model ({S:W7213318976}).

**Studies that act on an attribution before refitting.** A smaller group does. They are
the closest the literature comes to the decision this review is about:

- **Checking the cause step by step.** After scheduled maintenance, one study used the
  predicted pH to rule out acidification and adjusted initial conditions and retention
  before touching kinetics. The kinetic change that remained was implausible, and an
  inspection found faulty heating ({S:R466c61d2ca}).
- **Ruling out the feed first.** A model fitted to manure was first run unchanged on the
  co-digestion period. Its misfit was attributed to the different composition and
  biodegradability of the added fibres, and only the hydrolysis constants were then
  re-estimated ({S:W2324674727}).
- **Ruling out alternatives by measurement.** Before modelling, higher resilience under
  discontinuous feeding was tested against alternative causes (biomass concentration, pH,
  the bacterial community) with measured data ({S:R7acea4e2e0}). Hydrogen sulphide peaks
  were checked against inlet sulphate before being attributed to a missing mechanism
  ({S:R96d5363227}).
- **Structure before parameters.** One study tried refitting the uptake rates first. This
  failed to reproduce the accumulation of soluble COD and produced spurious acid
  accumulation in the controls. Only then did the authors change the model structure
  ({S:Rfcaeee97fe}). Others attributed the failure of the default model to a missing
  mechanism before comparing structures ({S:W1601819134}, {S:Ra49f60beff},
  {S:R935c864160}).
- **Excluding suspect data rather than absorbing it.** Periods with measurement drift or
  unmeasured changes of substrate were excluded from evaluation rather than refitted
  ({S:Rb035bdf837}). Under-prediction outside the confidence limits of feed-yield
  uncertainty was judged to have another cause ({S:Rd1a54a9e03}).
- **Attribution without a model.** Methane shortfall at a full-scale plant was split
  between ammonia toxicity and other causes using dilution tests ({S:W3193571895}). A
  framework attributes low product recovery to one of three causes before choosing an
  intervention ({S:R4a215e85aa}). A full-scale daily index orders its checks (equipment
  availability and metering first, then gas holder and conversion) before any change of
  feed ({S:R06d07aba54}).
- **Attribution with a confirmation step.** In simulation, attribution groups alarms into
  loading and thermal triggers, and pairs each with a confirmation test before corrective
  action. Probe drift is included as a nuisance ({S:R1cf600e082}).

These are the right instincts. But they are applied by hand, case by case, or in
simulation, and none is evaluated as a procedure against faults of known cause.

**No study tests a procedure that decides between sensor, feed, state, parameter and
structure before recalibration.**

**Tests beyond the development plant.** These are few, and mostly between laboratory
reactors:

- Metagenomic classifiers trained on one study's reactors did poorly on two other studies'
  reactors ({S:R5d93b50915}).
- A microbial signature trained on two in-house studies predicted 2 of 15 clearly
  non-inhibited external samples as inhibited ({S:Rff9d1275db}).
- A parameter set averaged over several experiments was applied without refitting to
  three other published experiments ({S:W2602080729}).
- Calibrations were checked on a parallel reactor of the same design ({S:R651d383a51},
  {S:R86abf66e1a}).
- A neural-network soft sensor built on one year of a digester was only moderately
  successful for another year after a restart ({S:Rdada109562}).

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
    for anomaly detection (F1 0.48 against 0.83) ({S:R5e442e90cd}). F1 combines the share
    of real faults found with the share of alarms that are real.
  - A language model placed above a fitted diagnostic specialist improved on the language
    model alone by 12.8 percentage points, but stayed 5.9 points below the specialist
    ({S:R4bd78a6072}).
  - Language-model agents scored 0.94 on the synthetic episodes of an incident-response
    benchmark but 0.36 on external traces. That is below simple threshold and topology
    heuristics ({S:R162a6ac5c7}).
- **Useful under conditions.**
  - Language models reading the variables that contribute most to a principal-component
    alarm named the correct fault among their top three in 7 to 9 of 11 cases
    ({S:Rd0d681235a}).
  - A vision-language model writing diagnostic models from plant diagrams worked for a
    one-tank system (74 % of generated models isolated all faults), but poorly for larger
    ones ({S:R50ea7d577e}).
  - Giving a language model explicit attribution scores from a calibrated classifier with
    an abstain option made its explanations follow the evidence almost always
    ({S:Rbdbd21db87}). This is the only arm study whose method can abstain.

**Transfer from simulation or between plants.**

- **Simulation to plant.** Pretraining soft sensors on a dynamic process simulator and
  fine-tuning them on plant data helped most when plant data were scarce
  ({S:R84f2ff6dd2}).
- **Between plants, without retuning.** In small wastewater plants, a soft sensor based on
  pH transferred between plants with 79 % to 94 % accuracy. One based on dissolved oxygen
  needed retuning ({S:Rdff94ada2e}).
- **Between plants, with adaptation.**
  - Domain adaptation between two blast furnaces detected faults on the target furnace at
    94 % and 97 %, against 34 % to 78 % for PCA-type monitoring ({S:R282aaee17d}).
  - Recurrent soft sensors transferred to a second unit lost 11 % to 38 % of their
    correlation, and fine-tuning recovered most of it ({S:Rbe68f8454e}).
  - An autoencoder control chart fell to 69 % of its source performance across domains
    ({S:Rb30e65f61f}).

**Calibration with language models.** Two arm studies use them:

- one recommends the direction of parameter updates for a bioreactor model
  ({S:Rad6b77246a});
- one proposes model structures for a synthetic reactor ({S:R71eeb80140}).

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
