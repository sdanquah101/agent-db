# Data extraction, third round: the 59 studies included under amendment A11

Date: 14 December 2026. Protocol sections 10 and 11, amendments A9 (iii) and A12.

## What was done

The 59 studies included in the third round of full-text screening
(`screening/stage2d_report.md`) were extracted and appraised: 54 core studies and 5 of
the scoping arm. One pass filled the form of `instructions_extraction.md` from the full
text; a second, independent pass checked every field against the full text, corrected it
and recorded each correction. The instructions and the form are those of version 1,
unchanged. The task given to both passes is `round3/task_extract.md`.

Two things differ from screening. The passes read the **whole** text, not the first
100,000 characters; ten texts are longer than 250,000 characters. And in a thesis or a
report they extracted the part that calibrates or diagnoses, and say in `note` which
chapters that is.

The forms are in `round3/extraction.jsonl` (checked) and `round3/fill.jsonl` (first
pass), apart from the files of version 1, whose tables can still be reproduced.
`round3_combine.py` builds them and refuses to run unless every included study has one
line from each pass. No full text is committed.

## The checking pass

| | |
|---|---|
| Studies | 59 |
| Studies with at least one field changed | 41 |
| Fields changed | 100 |
| Fields kept but marked unsure by the checking pass | 11 |
| Task, scale, data source or appraisal answer changed | 0 |

The field changed most often is `note` (28 of the 100). The others are added or more
exact detail: metrics (14), parameters estimated (6), behaviour on fault-free data (6).
One correction reverses a statement of the first pass (R50ea7d577e: how often all faults
were isolated). The checking pass did not change the task, the scale, the data source or
any of the appraisal answers of any study.

## What the 54 core studies are

| Task | Studies |
|---|---|
| Calibration | 30 |
| Diagnosis | 19 |
| Both | 4 |
| Neither | 1 |

| Scale | Studies |
|---|---|
| Laboratory | 32 |
| Full | 7 |
| Mixed | 6 |
| Simulation only | 6 |
| Pilot | 2 |
| Not reported | 1 |

Data are measured in 41 studies, simulated in 5 and both in 8.

**Form of the document (all 59).** 40 journal articles or conference papers (several read
as the accepted manuscript), 8 doctoral theses, 8 preprints and 3 technical reports. No
master's thesis was found. Criterion I4 names journal articles, full conference papers,
preprints and doctoral theses; it does not name technical reports. The three reports
(Ra2a90232d5, R9b4fc484c5, Red465df7e1) are extracted and await the lead's ruling.

## Appraisal

Calibration part (34 studies: the 30 calibration studies and the 4 coded both).

| Item | yes | partly | no | unclear |
|---|---|---|---|---|
| C1 identifiability examined | 1 | 13 | 20 | 0 |
| C2 tested on data not used for fitting | 8 | 8 | 17 | 1 |
| C3 parameter uncertainty reported | 5 | 3 | 26 | 0 |
| C4 feed characterisation uncertainty addressed | 2 | 13 | 19 | 0 |
| C5 measurement errors, units, reference conditions stated | 1 | 32 | 1 | 0 |
| C6 compared with the uncalibrated or default model | 4 | 5 | 25 | 0 |
| C7 reproducible | 1 | 32 | 1 | 0 |

Diagnosis part (23 studies: the 19 diagnosis studies and the 4 coded both).

| Item | yes | partly | no | unclear | n/a |
|---|---|---|---|---|---|
| D1 test data separate from the data used to build the method | 1 | 6 | 16 | 0 | 0 |
| D2 true cause established independently of the method | 13 | 5 | 2 | 1 | 2 |
| D3 performance on fault-free data reported | 1 | 14 | 6 | 0 | 2 |
| D4 faults of realistic size and kind | 7 | 11 | 1 | 2 | 2 |
| D5 compared with a simpler baseline | 4 | 10 | 9 | 0 | 0 |
| D6 variability reported | 2 | 13 | 8 | 0 | 0 |
| D7 reproducible | 1 | 20 | 2 | 0 | 0 |

The pattern is that of version 1: identifiability and parameter uncertainty are rarely
examined, a comparison with the default model is rare, and one diagnosis study in 23
keeps its test data fully separate. In 13 of the 23 the fault was deliberately induced;
in 6 there is no fault at all. No method can abstain.

## Three things found on the way

**1. The classification of 23 of the 54 core studies is in doubt**
(`round3/classification_in_doubt.csv`, compiled by the coordinator from the notes of the
two passes).

- For 20 the doubt is about eligibility: a pass wrote that the study has no diagnostic
  method and no calibration in the sense of I2. They are experiments in which a failure
  is induced and indicators are watched (8), state estimators shown in simulation with no
  fault (4), and model or monitoring papers whose contact with data is slight (8). One of
  the 20 is coded `neither`; the others are coded as the nearest task with the doubt
  written in `note`.
- For 3 the study is coded `both` and the calibration part is thin; diagnosis alone is
  defensible.

Nothing was excluded at extraction: screening decides inclusion, and both screening
passes included these. Both extraction passes read the whole text, where the screening
passes read at most the first 100,000 characters. The lead may wish these 20 looked at
again against I2 before version 2.

*Added 15 December 2026:* on the lead's word the 20 were screened again on the whole text
(amendment A13, `screening/stage2e_report.md`). Three were excluded (W1991948983,
W4413779530, W2969416456); 17 stay. Their forms stay in `round3/` and are marked
excluded by `screening/stage2e/decisions.csv`.

**2. One study is in the review twice, and one inclusion contradicts round 1**
(`round3/linked_reports.csv`).

- W199291196 is a doctoral thesis whose digester example is the journal article
  W2143326070, included and extracted in version 1. The two are reports of one study and
  are to be counted once in version 2.
- R40b1269d4b is a doctoral thesis built on a journal article (R96b66409b5) that both
  passes of round 1 excluded on the full text under E5. Both extraction passes say the
  thesis has no diagnostic method. The inclusion of the thesis and the exclusion of its
  article cannot both stand.
- Three other theses stand for a journal article that is still to obtain or is not among
  the records; three preprints were read in place of the published article.

**3. Texts that limit the forms.** Several texts are scans or author manuscripts with
garbled tables and no figures; where a value could not be read the form says so in `note`
and gives no number. Supplementary files are not in any text. R9b4fc484c5 and Red465df7e1
are poor scans of several hundred pages; the checking pass of each states which parts it
could not read in order.

## The scoping arm

The 5 arm studies are not about anaerobic digestion: blast-furnace anomaly detection
across plants (R282aaee17d), a language model writing fault-diagnosis models for a water
tank benchmark (R50ea7d577e), language models for fault attribution on the Tennessee
Eastman benchmark and bearing data (Rbdbd21db87), change-point detection in microbial
fuel cells (Re76465d1e3) and a benchmark of language-model agents for incident response
(R162a6ac5c7). They are extracted with the `scoping` fields and are not appraised.

## Where the review stands

- Forms extracted: 163 in version 1 and 59 here, 222 in all.
- Included and awaiting extraction: the 49 studies included through Consensus (A8),
  whose texts can only be read through Consensus.
- The tables and the report of version 1 are unchanged. The 59 forms enter version 2.

## Limits

- Extraction and appraisal are by an AI system in two passes with no third pass (A9);
  the human verification sample (`docs/review/verification/`) is still owed for this
  round as for the others.
- The kind of document in `round3/index.csv` is read from the checking pass's note.
- The doubt list and the linked-report list are the coordinator's compilation, not a
  screening decision; neither changes a count until the lead rules.
