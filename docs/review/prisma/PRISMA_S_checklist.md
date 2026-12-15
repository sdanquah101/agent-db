# PRISMA-S checklist — review version 2

Reporting of the literature searches (Rethlefsen et al., Systematic Reviews 2021;10:39).
Locations refer to `paper/manuscript_v2.md` and to files of the deposit.

| Item | Checklist item (abridged) | Reported | Location |
|---|---|---|---|
| 1 Database name | Name each database searched | OpenAlex, Scopus, PubMed, arXiv | 2.4, Table 3 |
| 2 Multi-database searching | Platform used for databases searched together | Each database searched separately through its own interface (OpenAlex API, Scopus Search API, PubMed E-utilities, arXiv API) | 2.4 |
| 3 Study registries | Registries searched | None | 2.4 |
| 4 Online resources and browsing | Online resources searched or browsed | None for identification. Consensus used only to read full texts (A8); open-access locators used only for retrieval | 2.4; 2.7.2 |
| 5 Citation searching | Cited and citing references examined | Backward and forward, through OpenAlex, once, on the 131 round-1 inclusions with a DOI | 2.7.7 |
| 6 Contacts | Authors, experts or manufacturers contacted | None | 2.4 |
| 7 Other methods | Any other information sources or methods | None | 2.4 |
| 8 Full search strategies | Full search strategy for each database, exactly as run | Concept blocks and searches; exact strings sent in each run with date and time | 2.5; Appendix A; `search/README.md`; `search/search_log.csv`; `search/blocks_openalex.py` |
| 9 Limits and restrictions | Limits applied and their justification | English; articles, conference papers, reviews, preprints; M2 from 2017 (foundation models); no other date limit; database keywords not searched (reason given) | 2.5 |
| 10 Search filters | Published filters used | None | 2.5 |
| 11 Prior work | Search strategies reused or adapted | None reused; strings written for this review and piloted on OpenAlex against 21 known papers | 2.5 |
| 12 Updates | Update searches | None; the protocol requires re-running if more than six months pass before submission | 2.5; protocol section 5 |
| 13 Dates of searches | Date each search was last run | 8 December 2026 (database searches, times in UTC); 9 December 2026 (citation searching); trial runs disclosed (A3) | 2.4, Table 3; `search/search_log.csv`; `search/search_log_trial_discarded.csv` |
| 14 Peer review | Search peer review process | No formal peer review (PRESS) of the strategy is recorded | — [authors to confirm] |
| 15 Total records | Total records from each source | OpenAlex 6,431; Scopus 5,523; PubMed 1,211; arXiv 59; citation searching 5,232 | 2.4, Table 3; Figure 1 |
| 16 Deduplication | Methods and software for deduplication | By DOI, then normalised title and year, by script; near matches listed | 2.6; `merge_records.py`; `records/near_duplicates.csv` |
