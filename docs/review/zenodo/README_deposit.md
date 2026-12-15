# Systematic review deposit: fault diagnosis and model calibration of anaerobic digesters (version 2)

This deposit holds the complete record of a systematic review with a scoping arm:

> *Fault diagnosis and model calibration of anaerobic digesters from plant data: a
> systematic review with a scoping review of transferable methods.* Review version 2,
> draft of 15 December 2026.

It contains every search, record identifier, screening decision with its reason,
adjudication, audit result, extraction form with its corrections, appraisal answer,
analysis script and figure. It also contains the completed PRISMA 2020, PRISMA-S and
PRISMA-ScR checklists. Anyone can use it to check each number in the review, or to
recompute it.

**Abstracts and full texts of the studies are not included.** The publishers' terms do
not allow redistributing them. Records are identified by DOI, OpenAlex identifier and
title.

## Start here

| If you want | Open |
|---|---|
| The review | `paper/manuscript_v2.pdf` (also `.docx`, `.md`) |
| The PRISMA flow diagram | `PRISMA_flow_diagram.pdf` / `.png` (= `paper/figures_v2/fig1_prisma.*`) |
| The numbers behind the flow diagram | `report/v2/flow_counts.csv` |
| The PRISMA checklists | `prisma/` |
| The protocol and its 14 amendments | `protocol.md` (section 15) |
| The search strings and search log | `search/README.md`, `search/search_log.csv` |
| The included reports | `report/v2/included_reports.csv`, `paper/supplementary_S1_v2.csv` |
| Reports excluded at full text, with reasons | `report/v2/fulltext_excluded.csv` |
| Reports sought but not retrieved | `report/v2/reports_not_retrieved.csv` |
| The audit of exclusions | `report/v2/audit.csv` |
| The extraction forms | `extraction/extraction.jsonl` (version 1), `extraction/round3/extraction.jsonl`, `extraction/consensus/extraction.jsonl` |
| The synthesis tables | `synthesis/v2/tables.md`, `synthesis/v2/counts.json` |
| Checksums of every file | `MANIFEST.csv` |

## How the review was done, in one paragraph

On 8 December 2026, OpenAlex, Scopus, PubMed and arXiv were searched (13,224 records;
7,157 screened after duplicates were removed). Citation searching through OpenAlex added
5,232 records.

Every record was screened twice, by two independent passes of an AI system working to
written instructions. A third pass settled disagreements at full text, and a random 5 %
of exclusions was audited. Full texts came from open sources and from the Consensus
service.

525 reports were assessed in full, and 1,980 could not be retrieved. 266 studies in 268
reports were included. For 234 studies, data were extracted and appraised by the same
two-pass procedure.

The protocol was made public before the search. Each of its 14 amendments is dated and
justified.

## Folder map

| Folder | Contents |
|---|---|
| `protocol.md` | Protocol 1.0 (7 Dec 2026) with amendments A1–A14 |
| `search/` | Concept blocks and strings per source; search log (date, time, string, limits, count); discarded trial log; search scripts |
| `records/` | `records.csv`: the 7,242 merged records (identifier, DOI, title, year, venue, sources, searches, abstract present, not-a-report flag); near duplicates |
| `merge_records.py`, `fetch_abstracts*.py` | Merging and abstract retrieval (abstracts themselves are not deposited) |
| `screening/` | Stage 1 (`stage1`, `stage1b`), abstracts found later (`stage1c`), full text round 1 (`stage2`), through Consensus (`stage2c`), round 3 (`stage2d`), whole-text re-screen (`stage2e`). Each holds both passes (`pass1/`, `pass2/`: one line per record with decision, criterion and reason), adjudications, final decisions, and the instructions and task texts given to the passes. Stage reports: `*_report.md` |
| `citation/` | Citation-search candidates, both passes, decisions; full-text decisions of the citation records |
| `fulltext/` | Retrieval status of every report sought (`retrieval.csv`) and the retrieval scripts |
| `extraction/` | Extraction instructions; first-pass forms (`fill.jsonl`) and checked forms (`extraction.jsonl`, with a `corrections` list in each) for the three rounds; round reports; linked reports; doubtful classifications; the 32 not retrieved |
| `synthesis/` | Scripts and tables for version 1 and version 2 |
| `report/` | Version 1 report and methods; `flow_v2.py` and its outputs in `report/v2/` |
| `paper/` | Manuscripts of versions 1 and 2; figures; Supplementary Table S1; build scripts |
| `prisma/` | PRISMA 2020 (with abstract), PRISMA-S and PRISMA-ScR checklists, item by item |
| `verification/` | Sheets prepared for a person to check a random sample of decisions, and their keys |

## Recomputing the numbers

With Python 3.11 and matplotlib, from the folder that holds this file:

```
python report/flow_v2.py              # flow counts, included, not retrieved, audit, exclusions
python synthesis/synthesise_v2.py     # synthesis tables
python paper/make_figures_v2.py       # figures
python paper/build_manuscript_v2.py   # manuscript text with numbered citations, Table S1
```

The scripts read only the files of this deposit. `paper/fetch_metadata_v2.py` fetches
bibliographic details from OpenAlex and needs network access; its output
(`paper/included_studies_v2.json`) is included.

## Decision codes

| Code | Meaning |
|---|---|
| I | Included |
| E1 | Not anaerobic digestion |
| E2 | Anaerobic digestion, but neither diagnosis nor calibration |
| E3 | Prediction only |
| E4 | Curve fitting to batch assays only |
| E5 | Instrument work only |
| E6 | No data |
| E7 | Review, chapter without results, patent, abstract only |
| E8 | Not in English |
| E9 | Full text not obtained, or not the record's paper |
| E10 | Duplicate report |
| X1–X4 | Scoping arm: fails S1–S4 (process; task; transfer element; primary research) |
| X5 | Scoping arm: review |

## Roles and the use of AI

The lead author set the question, approved the protocol and every amendment, and made the
rulings the protocol reserves to a person. Under section 13 of the protocol, an AI system
(Claude, Anthropic) carried out the searching of the open sources and Scopus, the
screening, the retrieval of open copies, the extraction, the appraisal and the scripts.
Each of its decisions is recorded with its reason in this deposit.

Two passes of one model are not two independent human reviewers. Their agreement
measures consistency, not correctness. The review reports this as a limitation.

[Authors: add the verification by a person when it is done.]

## Status and items to complete before publishing

- Authors, affiliations and ORCIDs: [to add].
- Licence: CC BY 4.0 for the data and documents, and MIT for the scripts, is proposed in
  `zenodo_metadata.json` [authors to confirm].
- Rulings still open (manuscript Table 6): the three technical reports, thesis
  R40b1269d4b, and the 32 studies without extracted data.
- OSF registration identifier: [to add].
- Version of the AI system: [to state].

## Version

This is version 2 of the review record. Version 1 (10 December 2026, 163 included
reports) is reproduced by `synthesis/synthesise.py` and `paper/manuscript.md`. The
changes from version 1 are amendments A10 to A14 and the two corrections in section 2.14
of the manuscript.
