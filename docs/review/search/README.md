# Search strings

The same concept blocks in the syntax of each source. `blocks_openalex.py` holds the
OpenAlex form (no wildcards, so word forms are written out). Protocol: [`../protocol.md`](../protocol.md).

Record for every search, in `search_log.csv`: source, date run (UTC), who ran it, the
exact string as pasted, limits applied, number of records returned, export file name.
Exported files from Scopus and Web of Science are **not committed** (their terms do not
allow redistributing abstracts); only identifiers and the decisions made on them are.

## Concept blocks

**A — anaerobic digestion**

```
"anaerobic digest*" OR "anaerobic co-digest*" OR "anaerobic codigest*" OR "sludge digest*"
OR "biogas plant*" OR "biogas production" OR "biogas reactor*" OR "anaerobic reactor*"
OR "anaerobic treatment" OR "anaerobic process*" OR "ADM1" OR "anaerobic digestion model*"
OR biomethanation OR UASB OR "upflow anaerobic sludge"
```

**B1 — detecting and diagnosing faults**

```
"fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "fault identif*" OR "fault toleran*"
OR "sensor fault*" OR "sensor failure*" OR "sensor drift" OR "anomaly detect*"
OR "outlier detect*" OR abnormal* OR diagnos* OR "process monitoring" OR "on-line monitoring"
OR "online monitoring" OR "monitoring and control" OR "early warning" OR "warning indicator*"
OR "state indicator*" OR "stability indicator*" OR "instability detect*"
OR "process instabilit*" OR "process imbalance*" OR "process disturbance*" OR "process upset*"
OR "process failure*" OR "failure detect*" OR supervision OR "soft sensor*"
OR "software sensor*" OR "virtual sensor*" OR "state estimat*" OR observer*
OR "data reconciliation" OR "data validation"
```

**B2 — calibrating and recalibrating models**

```
calibrat* OR recalibrat* OR "parameter estimat*" OR "parameter identif*" OR identifiab*
OR "model identif*" OR "system identif*" OR "model validation" OR "model fitting"
OR "kinetic parameter*" OR "uncertainty quantif*" OR "parameter uncertaint*"
OR "sensitivity analys*" OR bayesian OR "data assimilation" OR "Kalman filter*"
OR "digital twin*" OR "model updat*" OR "inverse problem*"
```

**B3 — learned models** (kept in the search so that monitoring studies that describe
themselves only by their method are found; prediction-only studies are excluded at
screening, criterion E3)

```
"machine learning" OR "deep learning" OR "neural network*" OR "artificial intelligence"
OR "data-driven"
```

**Methods arm blocks**

```
W    "wastewater treatment" OR "activated sludge" OR "water resource recovery"
     OR "sewage treatment" OR WWTP* OR WRRF*
FDD  "fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "anomaly detect*" OR "sensor fault*"
P    "process industr*" OR "chemical process*" OR "industrial process*" OR "process systems"
     OR "Tennessee Eastman" OR bioprocess* OR bioreactor* OR "wastewater treatment"
     OR "anaerobic digest*"
F    "foundation model*" OR "large language model*" OR LLM* OR "pretrained transformer*"
     OR "pre-trained transformer*"
D    "fault detect*" OR "fault diagnos*" OR "anomaly detect*" OR "soft sensor*"
     OR "parameter estimat*" OR "model calibration" OR "system identif*" OR "process monitoring"
S2R  "sim-to-real" OR "simulation-to-real" OR "simulated data" OR "synthetic data"
     OR "simulation-based inference" OR "amortized inference" OR "trained on simulat*"
     OR "domain adaptation" OR "transfer learning"
```

## The four searches

| Search | Combination | Date limit |
|---|---|---|
| **C** (core) | A AND (B1 OR B2 OR B3) | none |
| **M1** (methods arm) | W AND FDD | none |
| **M2** (methods arm) | P AND F AND D | 2017 onward |
| **M3** (methods arm) | P AND S2R AND D | none |

All four: English; document types article, conference paper, review, preprint (reviews
are retrieved for citation searching and are not themselves included).

## Scopus (advanced search)

Title, abstract and **author** keywords are searched. Index keywords are left out on
purpose: Scopus adds terms such as "calibration" and "monitoring" to papers that are not
about them.

```
( TITLE-ABS ( <A> ) OR AUTHKEY ( <A> ) )
AND ( TITLE-ABS ( <B1> OR <B2> OR <B3> ) OR AUTHKEY ( <B1> OR <B2> OR <B3> ) )
AND LANGUAGE ( english )
AND ( DOCTYPE ( ar ) OR DOCTYPE ( cp ) OR DOCTYPE ( re ) )
```

Search C written out in full, ready to paste:

```
( TITLE-ABS ( "anaerobic digest*" OR "anaerobic co-digest*" OR "anaerobic codigest*" OR "sludge digest*" OR "biogas plant*" OR "biogas production" OR "biogas reactor*" OR "anaerobic reactor*" OR "anaerobic treatment" OR "anaerobic process*" OR "ADM1" OR "anaerobic digestion model*" OR biomethanation OR UASB OR "upflow anaerobic sludge" ) OR AUTHKEY ( "anaerobic digest*" OR "anaerobic co-digest*" OR "anaerobic codigest*" OR "sludge digest*" OR "biogas plant*" OR "biogas production" OR "biogas reactor*" OR "anaerobic reactor*" OR "anaerobic treatment" OR "anaerobic process*" OR "ADM1" OR "anaerobic digestion model*" OR biomethanation OR UASB OR "upflow anaerobic sludge" ) ) AND ( TITLE-ABS ( "fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "fault identif*" OR "fault toleran*" OR "sensor fault*" OR "sensor failure*" OR "sensor drift" OR "anomaly detect*" OR "outlier detect*" OR abnormal* OR diagnos* OR "process monitoring" OR "on-line monitoring" OR "online monitoring" OR "monitoring and control" OR "early warning" OR "warning indicator*" OR "state indicator*" OR "stability indicator*" OR "instability detect*" OR "process instabilit*" OR "process imbalance*" OR "process disturbance*" OR "process upset*" OR "process failure*" OR "failure detect*" OR supervision OR "soft sensor*" OR "software sensor*" OR "virtual sensor*" OR "state estimat*" OR observer* OR "data reconciliation" OR "data validation" OR calibrat* OR recalibrat* OR "parameter estimat*" OR "parameter identif*" OR identifiab* OR "model identif*" OR "system identif*" OR "model validation" OR "model fitting" OR "kinetic parameter*" OR "uncertainty quantif*" OR "parameter uncertaint*" OR "sensitivity analys*" OR bayesian OR "data assimilation" OR "Kalman filter*" OR "digital twin*" OR "model updat*" OR "inverse problem*" OR "machine learning" OR "deep learning" OR "neural network*" OR "artificial intelligence" OR "data-driven" ) OR AUTHKEY ( "fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "fault identif*" OR "fault toleran*" OR "sensor fault*" OR "sensor failure*" OR "sensor drift" OR "anomaly detect*" OR "outlier detect*" OR abnormal* OR diagnos* OR "process monitoring" OR "on-line monitoring" OR "online monitoring" OR "monitoring and control" OR "early warning" OR "warning indicator*" OR "state indicator*" OR "stability indicator*" OR "instability detect*" OR "process instabilit*" OR "process imbalance*" OR "process disturbance*" OR "process upset*" OR "process failure*" OR "failure detect*" OR supervision OR "soft sensor*" OR "software sensor*" OR "virtual sensor*" OR "state estimat*" OR observer* OR "data reconciliation" OR "data validation" OR calibrat* OR recalibrat* OR "parameter estimat*" OR "parameter identif*" OR identifiab* OR "model identif*" OR "system identif*" OR "model validation" OR "model fitting" OR "kinetic parameter*" OR "uncertainty quantif*" OR "parameter uncertaint*" OR "sensitivity analys*" OR bayesian OR "data assimilation" OR "Kalman filter*" OR "digital twin*" OR "model updat*" OR "inverse problem*" OR "machine learning" OR "deep learning" OR "neural network*" OR "artificial intelligence" OR "data-driven" ) ) AND LANGUAGE ( english ) AND ( DOCTYPE ( ar ) OR DOCTYPE ( cp ) OR DOCTYPE ( re ) )
```

Search M1:

```
( TITLE-ABS ( "wastewater treatment" OR "activated sludge" OR "water resource recovery" OR "sewage treatment" OR WWTP* OR WRRF* ) OR AUTHKEY ( "wastewater treatment" OR "activated sludge" OR "water resource recovery" OR "sewage treatment" OR WWTP* OR WRRF* ) ) AND ( TITLE-ABS ( "fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "anomaly detect*" OR "sensor fault*" ) OR AUTHKEY ( "fault detect*" OR "fault diagnos*" OR "fault isolat*" OR "anomaly detect*" OR "sensor fault*" ) ) AND LANGUAGE ( english ) AND ( DOCTYPE ( ar ) OR DOCTYPE ( cp ) OR DOCTYPE ( re ) )
```

Search M2:

```
TITLE-ABS-KEY ( ( "process industr*" OR "chemical process*" OR "industrial process*" OR "process systems" OR "Tennessee Eastman" OR bioprocess* OR bioreactor* OR "wastewater treatment" OR "anaerobic digest*" ) AND ( "foundation model*" OR "large language model*" OR LLM* OR "pretrained transformer*" OR "pre-trained transformer*" ) AND ( "fault detect*" OR "fault diagnos*" OR "anomaly detect*" OR "soft sensor*" OR "parameter estimat*" OR "model calibration" OR "system identif*" OR "process monitoring" ) ) AND PUBYEAR > 2016 AND LANGUAGE ( english )
```

Search M3:

```
TITLE-ABS-KEY ( ( "process industr*" OR "chemical process*" OR "industrial process*" OR "process systems" OR "Tennessee Eastman" OR bioprocess* OR bioreactor* OR "wastewater treatment" OR "anaerobic digest*" ) AND ( "sim-to-real" OR "simulation-to-real" OR "simulated data" OR "synthetic data" OR "simulation-based inference" OR "amortized inference" OR "trained on simulat*" OR "domain adaptation" OR "transfer learning" ) AND ( "fault detect*" OR "fault diagnos*" OR "anomaly detect*" OR "soft sensor*" OR "parameter estimat*" OR "model calibration" OR "system identif*" OR "process monitoring" ) ) AND LANGUAGE ( english )
```

Export: all records, format CSV or RIS, with **citation information, abstract and
keywords, and DOI** ticked. Scopus exports at most 20,000 records at a time, which is
enough here.

## Web of Science Core Collection (advanced search)

Title, abstract and author keywords (`TI`, `AB`, `AK`); "Keywords Plus" is left out for
the same reason as Scopus index keywords.

```
( TI=( <A> ) OR AB=( <A> ) OR AK=( <A> ) )
AND ( TI=( <B> ) OR AB=( <B> ) OR AK=( <B> ) )
AND LA=( English ) AND DT=( Article OR Proceedings Paper OR Review )
```

where `<B>` is `<B1> OR <B2> OR <B3>` for search C. For M1 to M3 replace the blocks as in
the table above; for M2 add `AND PY=(2017-2026)`. Export "Full Record" as tab-delimited
or RIS, 1,000 records at a time.

## OpenAlex (run from here)

`title_and_abstract.search:<query>` with `language:en`, the query taken from
`blocks_openalex.py`. Pilot counts on 2026-12-07: C 5,427; M1 557; M2 74; M3 373.

## PubMed (run from here)

Each phrase with `[tiab]`, same combinations, no MeSH terms (the topic is engineering and
poorly indexed there).

## arXiv (run from here)

`all:` field, block A (or W, P) AND the task terms; arXiv has no proximity or wildcard
search, so the result is screened in full.

## Pilot

The strings were piloted on OpenAlex only, on 2026-12-07, before the protocol was frozen.
A first version of search C found 16 of 23 papers already known to be relevant; the
misses showed which terms were absent (diagnosis as a single word, on-line monitoring,
state indicators, the learned-model block). The version above finds 20 of 21 (two of the
23 were queries, not papers). **This is not an independent estimate of recall**, because
the same papers guided the changes. The independent check is in the protocol (section
8.4): the reference lists of the reviews retrieved.

## Amendment A2 (2026-12-08): Scopus through its Search API

Scopus is searched by `run_scopus.py`, which reads the strings above from this file.
Search C is sent as three searches (A AND B1, A AND B2, A AND B3; their union is search
C) because the whole string is longer than the service accepts. The API returns its
standard view (no abstract, no keywords), 25 records a request and at most 5,000 a
search. See the protocol, section 15.
