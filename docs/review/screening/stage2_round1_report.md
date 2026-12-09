# Stage 2, full text: the first round

Run on 2026-12-09 on the lead's "Go ahead with the first round" (protocol amendment A7).

**What was screened.** Every record whose open full text was obtained
(`../fulltext/retrieval.csv`): 333 records going forward from stage 1 and 51 records of
the audit samples, mixed in a fixed random order and not marked as audit records. 384
papers in 64 batches of up to six, each read in full by two independent screeners under
`instructions_stage2_pass1.md` and `_pass2.md` (orchestration: `stage2_screening_workflow.js`).
All 128 runs finished; every file was checked. A third pass adjudicated the 14
disagreements, citing the criterion it applied (`stage2/adjudicated.jsonl`). Final
decisions: `stage2/decisions.csv`, written by `stage2_results.py`.

## Agreement

| pass 1 \ pass 2 | include | exclude |
|---|---|---|
| **include** | 140 | 5 |
| **exclude** | 9 | 230 |

Agreement 96.4 %, Cohen's kappa 0.92. The adjudicator included 5 of the 14 and excluded 9.
The caution of the earlier reports stands: two passes of one model measure consistency,
not correctness.

## Records going forward: 145 of 333 included

| | Screened | Included |
|---|---|---|
| Core | 262 | 126 |
| Scoping arm | 71 | 19 |
| **Total** | **333** | **145** |

Of the records that stage 1 included, 127 of 159 (80 %) are included on full text; of
those stage 1 found unclear, 18 of 174 (10 %).

Exclusions, by the first criterion that applied: E2 86, E4 10, E3 10, E5 8, E1 6, E9 5,
E6 4, E7 4, E8 3; arm X3 38, X1 9, X2 4, X4 1. The five E9 are texts that were not the
paper or could not be read; they go back on the list of papers to obtain.

**What the 145 are, as the first screener recorded them** (to be checked at extraction):

| | Count |
|---|---|
| Task: calibration | 74 |
| Task: diagnosis | 62 |
| Task: both | 6 |
| Task: recorded as neither (included on other grounds; checked at extraction) | 3 |
| Data: laboratory | 66 |
| Data: mixed | 28 |
| Data: simulated only | 22 |
| Data: pilot | 16 |
| Data: full scale | 13 |

Only 6 papers do both diagnosis and calibration, and only 13 rest on full-scale plant data
alone. These are first counts from a sample, not results of the review.

## The audit of stage 1 exclusions

| Sample | Re-read on full text | Included on full text | 95 % interval |
|---|---|---|---|
| Excluded on abstract | 50 of 190 | 0 | 0 % to 7.1 % |
| Excluded on title only | 1 of 59 | 0 | 0 % to 79 % |

No audited exclusion was overturned. For exclusions made on an abstract, this bounds the
share of relevant papers wrongly excluded at stage 1 below about 7 %. For exclusions made
on a title alone it says almost nothing: only one of the 59 had an open full text. The
audit is completed as more full texts arrive.

## Limits of this round

- **It covers the open-access papers only** (16 % of those needed). Open-access papers
  are not a random sample: they are newer, and more often from some publishers and
  countries. The proportions above may not hold for the rest.
- **The records screened on title alone are barely represented** (21 of 723 going
  forward had an open text).
