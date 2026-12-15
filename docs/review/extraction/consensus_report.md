# Extraction of the studies included through Consensus (amendment A14)

Date: 15 December 2026.

## Why

49 studies were included on full texts read in place through the Consensus service
(amendment A8). The texts were not stored, so their data were never extracted. The lead
could not supply the PDFs, and asked that they be found or the studies dropped. A study
that met the criteria is not dropped for want of its data; free copies were sought
instead.

## Free copies

The sources of the second retrieval sweep (`fulltext/fetch_fulltexts_more.py`) were run
on the 49 (`fulltext/sweep_consensus.py`): **17 found** (OpenAlex or Semantic Scholar
links, four of them through the publisher page's PDF link). A further source, the Internet
Archive's scholarly catalogue, could not be used from the review's environment (one
service refused the connection, the other limits requests). The 32 not found are listed in
`consensus/not_retrieved.csv`.

## Extraction of the 17

By the procedure of A9 (iii) and A12: one pass fills the form from the whole text, a
second, independent pass checks every field and records each correction
(`consensus/task_extract.md`). Every text was confirmed by the first pass to be the paper
of its record.

| | |
|---|---|
| Studies | 17, all core |
| Task | calibration 13, diagnosis 4 |
| Scale | laboratory 10, full 3, pilot 3, mixed 1 |
| Fields changed by the checking pass | 25, in 14 studies |
| Task, scale, data source or appraisal answer changed | 0 |

One field inside the diagnosis block was recoded by the checking pass (Re03621d2d7: task
"detect, diagnose" to "detect"); the others are added or more exact detail. The appraisal
pattern is that of the other rounds: of 13 calibration studies, none examines
identifiability fully (C1 no 11, partly 2) and 3 test on data not used for fitting.

## The 32 not found

They stay included. **[To settle by the lead:]** either they are read again through
Consensus (one to three approval prompts each) and extracted, or they are reported as
included with data not extracted, counted in the flow diagram and left out of the
synthesis tables, with the reason stated.

## Where the review stands

- Included records 268 (267 studies).
- Extraction forms for included records: 219 + 17 = **236**.
- Included, data not extracted: **32** (pending the lead's choice above).
