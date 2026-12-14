# Stage 2, full text: the third round (free copies found by the second sweep)

Run on 2026-12-14 on the lead's word ("go ahead and screen the 128 free full texts");
protocol amendment A11.

## What was screened

A second sweep of open sources (`../fulltext/fetch_fulltexts_more.py`) looked again for
the 2,022 reports of the database searches and the 704 reports of the citation search
that had not been retrieved. It found 185 copies.

| | Copies |
|---|---|
| Found by the sweep | 185 |
| Belong to records that amendment A10 excluded on the abstract (not screened) | 53 |
| No extractable text (a scan; stays on the list to obtain) | 1 |
| **Screened in this round** | **131** |

The 131 are 61 database records going forward from stage 1, 57 citation-search records
going forward, and 13 records of the audit samples (excluded at stage 1), mixed in a fixed
pseudo-random order and not marked (`stage2d_prepare.py`, `stage2d/index.csv`). The lead
was told 128; the difference is three copies whose title matched the record poorly, which
were given to the screeners to judge instead of being set aside.

Each paper was read in full by two independent screeners under the unchanged
`instructions_stage2_pass1.md` and `_pass2.md`, in 22 batches of up to six (44 screener
runs; task file `stage2d/task_s2d.md`). Every file was checked: each pass holds every
paper. A third pass adjudicated the disagreements (`stage2d/adjudicated.jsonl`). Final
decisions: `stage2d/decisions.csv`, written by `stage2d_results.py`.

**Two records were whole volumes** (a conference proceedings and a reprint of a journal
special issue). The paper in scope lay beyond the 100,000-character cut, so both passes
first excluded the record as unusable. The paper was then cut out of the volume's text and
both passes read it (batch `d23`; `stage2d/volumes.csv`). The second decision is the one
used; the first lines are kept in the pass files.

## Agreement

| pass 1 \ pass 2 | include | exclude |
|---|---|---|
| **include** | 59 | 0 |
| **exclude** | 2 | 70 |

Agreement 98.5 %, Cohen's kappa 0.97. The adjudicator excluded both papers on which the
passes disagreed, agreeing with pass 1 each time. As in the earlier rounds: two passes of
one model measure consistency, not correctness. Many of the inclusions were marked
borderline by both screeners in the same words, which is agreement on a doubt, not its
resolution; they are checked at extraction.

## Records going forward: 59 of 118 included

| | Screened | Included |
|---|---|---|
| Database searches, core | 50 | 28 |
| Database searches, scoping arm | 11 | 5 |
| Citation search (all core) | 57 | 26 |
| **Total** | **118** | **59** |

Exclusions, by the first criterion that applied: E2 26, E1 10, E3 8, E4 4, E9 3, E5 2;
arm X3 6.

By what the earlier screening had said of the record:

| Earlier decision (title, or title and abstract) | Screened | Included on full text |
|---|---|---|
| Database searches: include | 15 | 14 |
| Database searches: unclear | 46 | 19 |
| Citation search: include by at least one pass | 4 | 4 |
| Citation search: unclear | 53 | 22 |

Eleven of these 118 records had been screened again on a newly found abstract under A10
(2 database, 9 citation); 9 of the 11 are included on full text.

**What the 54 included core studies are, as the first screener recorded them** (to be
checked at extraction): calibration 32, diagnosis 20, both 2; data from laboratory
reactors 33, full scale 7, mixed 7, simulation only 5, pilot 2. The 5 included arm
studies are not classified here.

## The audit of stage 1 exclusions

| Sample | Re-read on full text in this round | Included on full text | With round 1 |
|---|---|---|---|
| Excluded on abstract | 12 | 0 | 0 of 62 (95 % interval 0 % to 5.8 %) |
| Excluded on title only | 1 | 0 | 0 of 2 (0 % to 66 %) |

No audited exclusion is overturned. The bound for exclusions made on an abstract tightens
from 7.1 % to 5.8 %. For exclusions made on a title alone the audit still says almost
nothing: two records. (Amendment A10 found that 2 of 26 title-alone exclusions were not
confirmed when an abstract was found; those two went forward.)

## Effect on the reports still to obtain

| List | Before | Screened and settled | Now |
|---|---|---|---|
| Database searches (`stage2d/still_needed_after_round3.csv`) | 1,876 | 73 | 1,803 |
| Citation search | 415 | 55 | 360 |
| **Total** | **2,291** | **128** | **2,163** |

Three copies were a different work from the record and are not settled: `Rfeefe27cca` and
`W2094380321` (a master's dissertation of the same title in place of the journal article)
and `W2142454537` (an earlier conference paper in place of the journal article). Both
screeners said the first two would probably be included on the article itself. They stay on
the list, as does `Re968eafd89`, the scan with no text.

The review now counts 271 included studies: the 163 extracted for version 1, the 49
included through Consensus and awaiting extraction, and these 59, which also await
extraction.

## Limits of this round

- **Open copies only.** The papers found are those with a free copy somewhere; they are
  not a random sample of the 2,291 that were unread.
- **Long texts are cut at 100,000 characters.** 25 of the 131 texts were cut, mostly
  theses and reports; 15 of them are included, decided from the abstract, aims, contents
  and early chapters. Their later chapters were not read at this stage.
- **Forms the protocol does not name.** Three included records are technical reports
  (`R9b4fc484c5`, `Red465df7e1`, `Ra2a90232d5`), a form I4 does not list and no exclusion
  code covers; both screeners included them on content and flagged them. Some included
  theses may be master's theses, and I4 names doctoral theses only. These are for the lead
  to rule on; until then they are counted as included.
- **Preprints.** For several records the copy is a preprint of the same study, sometimes
  under an earlier title. It was screened as the record's paper.
- **Three papers are not in English** (two Chinese, one Italian, each with an English
  abstract); all are excluded, on X3 as the first criterion that applied.
- **Papers inside the two volumes.** Only the one paper in scope was screened from each
  volume, as the screeners identified it from the contents. The other papers in those
  volumes are not records of this review.
- **Exclusion codes.** In two exclusions the passes gave different codes (E2 against E3);
  in one more (X3 against X4) they also disagreed on whether the text was usable. The
  code of pass 1 is recorded, as in round 1.
