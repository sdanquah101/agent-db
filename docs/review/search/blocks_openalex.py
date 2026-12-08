"""Concept blocks of the review's search, in the form OpenAlex accepts.

OpenAlex searches stemmed words and has no wildcard, so every word form that the Scopus
and Web of Science strings reach with ``*`` is written out here. The blocks are combined
by ``queries()``; ``review/search/README.md`` gives the same blocks in the syntax of each
other database.
"""

A = (
    '("anaerobic digestion" OR "anaerobic digester" OR "anaerobic digesters" OR '
    '"anaerobic co-digestion" OR "anaerobic codigestion" OR "sludge digestion" OR '
    '"sludge digester" OR "biogas plant" OR "biogas plants" OR "biogas production" OR '
    '"biogas reactor" OR "biogas reactors" OR "anaerobic reactor" OR "anaerobic reactors" OR '
    '"anaerobic treatment" OR "anaerobic process" OR "ADM1" OR "anaerobic digestion model" OR '
    'biomethanation OR UASB OR "upflow anaerobic sludge")'
)
B1 = (
    '("fault detection" OR "fault diagnosis" OR "fault isolation" OR "fault identification" OR '
    '"fault tolerant" OR "sensor fault" OR "sensor faults" OR "sensor failure" OR '
    '"sensor drift" OR '
    '"anomaly detection" OR "outlier detection" OR abnormal OR diagnosis OR diagnostic OR '
    '"process monitoring" OR "on-line monitoring" OR "online monitoring" OR '
    '"monitoring and control" OR "early warning" OR "warning indicators" OR "state indicators" OR '
    '"stability indicators" OR "instability detection" OR "process instability" OR '
    '"process imbalance" OR "process disturbance" OR "process upset" OR "process failure" OR '
    '"failure detection" OR supervision OR "soft sensor" OR "soft sensors" OR "software sensor" OR '
    '"software sensors" OR "virtual sensor" OR "state estimation" OR observer OR observers OR '
    '"data reconciliation" OR "data validation")'
)
B2 = (
    '(calibration OR calibrated OR recalibration OR "parameter estimation" OR '
    '"parameter identification" OR identifiability OR "model identification" OR '
    '"system identification" OR "model validation" OR "model fitting" OR "kinetic parameters" OR '
    '"uncertainty quantification" OR "parameter uncertainty" OR "sensitivity analysis" OR '
    'bayesian OR "data assimilation" OR "Kalman filter" OR "digital twin" OR "digital twins" OR '
    '"model updating" OR "inverse problem")'
)
B3 = (
    '("machine learning" OR "deep learning" OR "neural network" OR "neural networks" OR '
    '"artificial intelligence" OR "data-driven")'
)
W = (
    '("wastewater treatment" OR "activated sludge" OR "water resource recovery" OR '
    '"sewage treatment" OR WWTP OR WRRF)'
)
FDD = (
    '("fault detection" OR "fault diagnosis" OR "fault isolation" OR "anomaly detection" OR '
    '"sensor fault" OR "sensor faults")'
)
P = (
    '("process industry" OR "process industries" OR "chemical process" OR "industrial process" OR '
    '"process systems" OR "Tennessee Eastman" OR bioprocess OR bioreactor OR '
    '"wastewater treatment" OR "anaerobic digestion")'
)
F = (
    '("foundation model" OR "foundation models" OR "large language model" OR '
    '"large language models" OR LLM OR "pretrained transformer" OR "pre-trained transformer")'
)
D = (
    '("fault detection" OR "fault diagnosis" OR "anomaly detection" OR "soft sensor" OR '
    '"parameter estimation" OR "model calibration" OR "system identification" OR '
    '"process monitoring")'
)
S2R = (
    '("sim-to-real" OR "simulation-to-real" OR "simulated data" OR "synthetic data" OR '
    '"simulation-based inference" OR "amortized inference" OR "trained on simulated" OR '
    '"trained on simulations" OR "domain adaptation" OR "transfer learning")'
)


def queries() -> dict[str, str]:
    """Name -> the text searched in title and abstract. C is the core; M1-M3 the methods arm."""
    return {
        "C": f"{A} AND ({B1} OR {B2} OR {B3})",
        "M1": f"{W} AND {FDD}",
        "M2": f"{P} AND {F} AND {D}",
        "M3": f"{P} AND {S2R} AND {D}",
    }
