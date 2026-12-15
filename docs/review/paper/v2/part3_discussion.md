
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
     ({S:R1e06569fed}, {S:W2754625564}, {S:R973b768c93}). They are seldom questioned as
     possible symptoms of a feed or sensor problem.
   - The few studies that do question them ({S:R466c61d2ca}, {S:W2324674727},
     {S:R24faea14fe}) show that the alternative explanation is often the right one.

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
  the evidence a classical method has already computed ({S:Rd0d681235a},
  {S:Rbdbd21db87}).
- They have not beaten simple, well-tuned baselines ({S:R5e442e90cd}, {S:R4bd78a6072}).
- Their performance on their own synthetic benchmarks did not transfer to external data
  ({S:R162a6ac5c7}).
- Classical transfer learning between plants shows that adaptation helps, and that
  unadapted transfer loses much of the performance ({S:R282aaee17d}, {S:Rbe68f8454e}).

Three lessons follow for anaerobic digestion:

- **Strong, simple baselines.** Any evaluation of such methods must include them, scored
  on the same data.
- **Test data with known causes is a precondition.** These methods are most promising
  where they are hardest to test: reasoning across several possible causes, using
  knowledge a narrow model lacks. The test data described in Section 4.4 is a
  precondition for evaluating them fairly.
- **Calibrated abstention.** The arm's one study with an abstain option ({S:Rbdbd21db87})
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

{CITED_STUDIES}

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
