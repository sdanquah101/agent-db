# Stage 1, title and abstract: results for the records with an abstract

Run on 2026-12-08, 01:43 to about 03:30 UTC, after the calibration round
(`calibration_report.md`) and on the lead's "go".

**What was screened.** Every record to be screened whose abstract was in hand: the 150 of
the calibration round, and 5,096 more in 68 batches of 71 to 75, in the fixed order of
`order.csv`; and the 21 known papers. In all 5,267 records. Each batch was screened twice,
by separate screeners that could not see each other's decisions, under
`instructions_pass1.md` and `instructions_pass2.md` (with the clarifications of amendment
A5). The orchestration script is `stage1_screening_workflow.js`. All 136 runs of the main
round finished; every decision file was checked to hold each record of its batch exactly
once, with an allowed decision and a reason.

**Not yet screened: 1,890 records with no abstract in hand.** They are held back on
purpose until it is known whether a Scopus export with abstracts will be supplied
(protocol 7.3).

## Agreement between the passes

Main round, 5,096 records:

| pass 1 \ pass 2 | include | unclear | exclude |
|---|---|---|---|
| **include** | 610 | 34 | 0 |
| **unclear** | 25 | 634 | 53 |
| **exclude** | 0 | 58 | 3,682 |

| | Agreement | Cohen's kappa |
|---|---|---|
| Three decisions | 96.7 % | 0.92 |
| Goes forward against excluded | 97.8 % | 0.94 |

All 5,267 records: 96.6 %, kappa 0.92; and 97.8 %, kappa 0.95. As in the calibration round,
**no record was included by one pass and excluded by the other.** The caution of the
calibration report stands: the two passes share one underlying model, so these figures
measure consistency, not correctness.

## Adjudication

178 records were decided differently by the two passes (`stage1/adjudicated.csv`). By the
protocol (8.1), a remaining doubt at this stage sends the record forward: the 114 where
one pass excluded and the other found the record unclear are recorded as unclear; the 64
where one included and the other found it unclear are recorded as include. Every final
decision, with both passes' decisions beside it, is in `stage1/decisions.csv`.

## Results

| | Core | Scoping arm | Total |
|---|---|---|---|
| Records screened | 4,469 | 798 | 5,267 |
| Include | 650 | 53 | 703 |
| Unclear | 557 | 226 | 783 |
| **Forward to full text** | **1,207** | **279** | **1,486** |
| Excluded | 3,262 | 519 | 3,781 |

Exclusions in the core, by the first criterion that applied:

| Criterion | Records |
|---|---|
| E2 digestion, but neither diagnosis nor calibration | 1,763 |
| E1 not anaerobic digestion | 751 |
| E3 prediction only | 277 |
| E7 review, chapter without results, and the like | 196 |
| E5 instrument work only | 174 |
| E4 curve fitting to batch assays only | 84 |
| E6 no data | 14 |
| E8 not in English | 3 |

Exclusions in the scoping arm: X3 (none of: trained on simulation and tested on real
data; built on a pretrained model; tested on another plant) 338; X1 not a wastewater,
bioprocess or process-industry plant 66; X5 review 65; X2 not diagnosis, soft sensing or
calibration 41; X4 not primary research with a result 9.

**The 196 reviews (E7) and 65 arm reviews (X5)** are kept for citation searching after
stage 2 (protocol 8.4).

**Prediction-only studies (E3): 277.** Reported as a group, as the protocol requires;
they are often presented as monitoring.

**Arm candidates.** 19 core records excluded under E1 were flagged by at least one pass as
possibly meeting the scoping arm's criteria. They are checked against S1 to S4 at full
text.

## The known papers

Across the whole of stage 1 all 16 known research articles go forward (14 include, 2
unclear) and the 5 known reviews are set aside under E7.

## What comes next

1. The 1,890 records without an abstract: screened once a Scopus export arrives, or on
   title alone if none will.
2. Full texts for the 1,486 records going forward, open copies first (protocol 9).
3. The audit: a random 5 % of the 3,781 excluded records re-read against full text where
   an open copy exists (protocol 8.1).
