# Stage 1c: records screened again on an abstract found later (amendment A10)

Run on 2026-12-14, on the lead's word ("yes, go ahead and find the abstracts"). The counts
below are printed by `stage1c_results.py` from the files in `stage1c/`.

## Why

Version 1 of the review reports 2,022 reports as sought but not retrieved. The lead has no
access to the papers behind paywalls. Many of those records had gone forward to full text
on their **title alone**, because no abstract was in hand (protocol 7.3, amendment A6), and
most records are excluded once an abstract can be read. Finding the abstracts therefore
shortens the list of papers that must be obtained, without lowering the standard: title
and abstract screening is the protocol's own first stage.

## Abstracts sought and found

`fetch_abstracts_more.py` asked, for each record, Europe PMC, OpenAlex, Crossref, Semantic
Scholar, OpenAIRE and the publisher's page, in that order, by the record's DOI (or its
OpenAlex identifier), and kept the first text of at least 200 characters.

| | Records with no abstract | Abstract found |
|---|---|---|
| A. Database searches: records never read in full | 784 | 387 |
| B. Citation search: records sent forward and never read | 536 | 413 |
| **Total** | **1,320** | **800** |

Source of the 800: OpenAIRE 540, Europe PMC 151, Semantic Scholar 62, OpenAlex 45, the
publisher's page 2. Crossref supplied none. The ScienceDirect interface was tried with one
request and refused it (HTTP 403: the key is not entitled to abstracts), so it was not
used. Every abstract's words were compared with its record's title; the 21 weakest matches
were read and each belongs to its record. The abstracts are not stored in this repository.

No abstract was found for 520 records (397 of A, 123 of B). Nothing changes for them.

## Screening

The 800 records were put in a fixed order and cut into 12 batches of 62 to 69 (`stage1c/
index.csv`). Each batch was screened twice, by separate screeners that could not see each
other's decisions, under `instructions_pass1.md` and `instructions_pass2.md`, unchanged.
Twelve screeners each did pass 1 on one batch and pass 2 on another (`stage1c/task_a10.md`),
so no screener saw a batch twice. All 24 files were checked to hold every record of their
batch exactly once with an allowed decision and a reason (`stage1c/pass1`, `stage1c/pass2`).

As at stage 1, a record is excluded only when **both** passes exclude it; any other pair
of decisions leaves it going forward (`stage1c/decisions.csv`).

## Agreement between the passes

All 800 records:

| pass 1 \ pass 2 | include | unclear | exclude |
|---|---|---|---|
| **include** | 153 | 6 | 0 |
| **unclear** | 18 | 120 | 7 |
| **exclude** | 0 | 37 | 459 |

| | Agreement | Cohen's kappa |
|---|---|---|
| Three decisions | 91.5 % | 0.85 |
| Goes forward against excluded | 94.5 % | 0.89 |

By set: A (387) 91.7 %, kappa 0.87, and 95.1 %, kappa 0.90; B (413) 91.3 %, kappa 0.80,
and 93.9 %, kappa 0.85. **No record was included by one pass and excluded by the other.**
Agreement is lower than at stage 1 (96.6 %, kappa 0.92), as expected of records that a
title could not settle. The caution of the calibration report stands: the two passes share
one underlying model, so these figures measure consistency, not correctness.

## Results

| | A. Database searches | B. Citation search | Total |
|---|---|---|---|
| Records screened on the abstract | 387 | 413 | 800 |
| Include | 123 | 54 | 177 |
| Unclear | 94 | 70 | 164 |
| **Still forward to full text** | **217** | **124** | **341** |
| **Excluded** | **170** | **289** | **459** |

Set A by arm: core 92 excluded and 190 forward; scoping arm 78 excluded and 27 forward.
Exclusions in A by the first pass's criterion: X3 72, E2 46, E1 15, E3 11, E4 10, E5 5,
E7 5, X2 4, X5 2. In B: E1 203, E2 62, E7 8, E4 6, E3 5, E5 5. The two passes gave
different criteria for 19 of the 459 excluded records (11 in A, 8 in B). Eight excluded
core records are marked as possible scoping-arm candidates (1 in A, 7 in B); as in the
citation search they are recorded and not added to the arm.

### Set A against the decision made earlier on the title

| Earlier decision on the title | Records | Excluded on the abstract | Still forward |
|---|---|---|---|
| Include | 72 | 1 | 71 |
| Unclear | 289 | 145 | 144 |
| **Went forward on title alone** | **361** | **146** | **215** |
| Excluded (audit sample) | 26 | 24 | 2 |

Half of the records a title had left unclear are excluded once the abstract is read; of
those a title had included, one of 72.

**The 26 audit records.** These had been excluded on their title alone and drawn for the
audit of amendment A6, but their full text was never obtained. On the abstract, 24 are
excluded again and 2 are unclear (`Rd3835b9460`, `R5fb0a0dd44`). An abstract is weaker than
the full text the audit calls for, so the 26 stay in the audit; the 2 that the abstract
does not confirm now go forward to full text. Two of 26 is a small sample, but it
suggests that some of the 1,167 exclusions made on a title alone would also go forward if
their abstracts were read. Seeking those abstracts is a possible next step and needs the
lead's word.

## Effect on the reports still to be obtained

| | Before A10 | After A10 |
|---|---|---|
| Database searches: reports sought and not retrieved (`stage2c/still_needed.csv`) | 2,022 | 1,876 |
| Citation search: records forward and not read | 704 | 415 |
| **Total** | **2,726** | **2,291** |

The new list is `stage1c/still_needed_after_a10.csv`. Of its 1,876 records, 215 now carry
an abstract-based decision (123 include, 92 unclear), 26 are the audit records above, and
1,635 were not part of this round. The 146 removed are counted, in version 2 of the
report, as excluded at title and abstract instead of as not retrieved.

## Limitations

1. Both passes are the same underlying model; there is still no human verification.
2. Two pairs of records carry the same abstract (`Rd4c5f27c79` and `Rf8e325770e`;
   `Rd713b0f984` and `R770c18d6cd`) and are probably duplicates the merge did not catch.
   Each pair received the same decision; duplicates are settled at full text (E10).
3. The abstracts come from aggregators, not from the publishers; a wrong text attached to
   a DOI would mislead both passes alike. The title check above guards against it.
4. The exclusions of this round are not yet in an audit sample.
5. Version 1 of the report, the manuscript and the progress report still give the figures
   before A10.
