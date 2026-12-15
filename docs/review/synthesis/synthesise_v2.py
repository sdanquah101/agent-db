# ruff: noqa: E501
"""Synthesis tables for version 2 of the review (protocol section 12).

Version 2 combines the three sets of checked extraction forms:

    extraction/extraction.jsonl             version 1 (163 reports)
    extraction/round3/extraction.jsonl      round 3, A12 (59 forms; the 3 excluded under
                                            A13 are left out, see screening/stage2e)
    extraction/consensus/extraction.jsonl   studies included through Consensus, A14 (17)

A study reported twice is counted once (report/flow_v2.py, SECOND_REPORTS). The functions
that classify a study (level of test, causes, model) are those of version 1
(synthesise.py), unchanged, so the two versions are comparable. Groupings of free text
(variables, estimation methods, parameters, feed handling) are keyword counts and are
reported as approximate; the keywords are in this file.

Writes synthesis/v2/tables.md, synthesis/v2/characteristics.csv and
synthesis/v2/counts.json. Counts only: no pooling (protocol 12).

Usage: python docs/review/synthesis/synthesise_v2.py
"""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REVIEW / "report"))
import synthesise as syn  # noqa: E402
from flow_v2 import SECOND_REPORTS  # noqa: E402

OUT = HERE / "v2"
EXT = REVIEW / "extraction"

#: Keyword groups for free-text fields (multi-label: a study counts in every group it names).
VARIABLES = {
    "methane or CO2 content": r"\bch4\b|methane (content|concentration|fraction|%|composition)|\bco2\b|gas composition|biogas composition|methane content",
    "pH": r"\bph\b",
    "volatile fatty acids": r"\bvfa|volatile fatty|acetate|propionate|butyrate|\bfos\b",
    "biogas or methane flow": r"biogas (flow|production|rate|yield|volume)|gas (flow|production)|methane (flow|production|yield|rate)",
    "alkalinity or acid/alkalinity ratio": r"alkalinity|\btac\b|fos/tac|\bia/pa\b|ripley|buffer",
    "hydrogen": r"\bh2\b|hydrogen",
    "ammonia or nitrogen": r"ammonia|ammonium|\bnh3|\bnh4|\btan\b|nitrogen",
    "COD or solids": r"\bcod\b|\bts\b|\bvs\b|solids",
    "redox potential": r"\borp\b|redox",
    "microbial community": r"16s|sequenc|qpcr|metagenom|microbial community|taxa|archaea|amplicon|fish\b",
    "spectroscopy or special probe": r"spectro|\bnir\b|uv-vis|fluoresc|electronic nose|titration unit|online titr",
}
ESTIMATION = {
    "numerical optimisation of a fit criterion": r"least[- ]squares|minimi|optimi[sz]|fmincon|fminsearch|nelder|levenberg|simplex|gradient|lsqnonlin|lsqcurvefit|sum of squared|objective function|secant|aquasim",
    "manual or trial-and-error adjustment": r"manual|trial[- ]and[- ]error|by hand|visual|hand-tun|hand tun|iterative adjustment|adjusted until",
    "evolutionary or swarm search": r"genetic|evolution|particle swarm|\bpso\b|differential evolution|annealing|cma-es|metaheur",
    "recursive or filter-based": r"kalman|\bekf\b|\bukf\b|recursive|moving horizon|\bmhe\b|observer|particle filter",
    "Bayesian": r"bayes|mcmc|markov chain|dream|\babc\b|posterior|metropolis",
}
PARAMETERS = {
    "maximum uptake or growth rates": r"k_?m\b|km_|\bkm\b|mu_?max|μmax|µmax|maximum (specific )?(uptake|growth)|uptake rate|growth rate|k_?m_",
    "hydrolysis or disintegration constants": r"hydrol|disinteg|k_?hyd|k_?dis|khyd|kdis",
    "half-saturation constants": r"half[- ]saturation|k_?s\b|k_?s_|monod constant|affinity",
    "inhibition constants": r"inhibit|k_?i\b|k_?i_|ki_",
    "yields or substrate fractions": r"yield|\by_|fraction|\bf_|stoichiometr",
    "gas-liquid transfer": r"k_?la|transfer coefficient|mass transfer",
    "decay rates": r"decay|k_?dec",
}
FEED = {
    "measured": r"measur|analys|characteri[sz]ed (from|by|with)|lab(oratory)? analys|determined experimentally",
    "taken from literature or assumed": r"literature|assum|default|typical|from (the )?bsm|benchmark",
    "partly estimated from the data": r"estimat|fitted|calibrat|optimi[sz]|adjust",
}


def low(v: object) -> str:
    """Lower-case string, '' for missing."""
    return syn.low(v)


def load() -> tuple[list[dict], dict[str, str]]:
    """Every checked extraction form of an included study, with its round."""
    excluded = {
        r["record_id"]
        for r in csv.DictReader((REVIEW / "screening" / "stage2e" / "decisions.csv").open())
        if r["decision"] == "exclude"
    }
    out, rnd = [], {}
    for name, path in [
        ("version 1", EXT / "extraction.jsonl"),
        ("round 3", EXT / "round3" / "extraction.jsonl"),
        ("Consensus copies", EXT / "consensus" / "extraction.jsonl"),
    ]:
        for line in path.read_text().splitlines():
            if line.strip():
                s = json.loads(line)
                if s["record_id"] in excluded:
                    continue
                out.append(s)
                rnd[s["record_id"]] = name
    return out, rnd


def model_of(s: dict) -> str:
    """Model class of a calibration study (version 1 rule)."""
    m = low((s.get("calibration") or {}).get("model"))
    if m.startswith("adm1"):
        return "ADM1"
    if "adm1" in m:
        return "reduced or modified ADM1"
    if "am2" in m:
        return "AM2"
    return "other"


def groups(text: str, table: dict[str, str]) -> list[str]:
    """Keyword groups a text falls into."""
    return [k for k, pat in table.items() if re.search(pat, text, re.I)]


def first(v: object) -> str:
    """First word-group of a coded field ('detect, isolate (x)' -> 'detect, isolate')."""
    return re.split(r"[(;]", low(v))[0].strip(" ,")


def md(header: list[str], rows: list[list[object]]) -> str:
    """Markdown table."""
    return syn.md_table(header, rows)


def main() -> None:
    """Write the version 2 tables."""
    OUT.mkdir(exist_ok=True)
    forms, rnd = load()
    studies = [s for s in forms if s["record_id"] not in SECOND_REPORTS]
    recs = {r["record_id"]: r for r in csv.DictReader(syn.RECORDS.open())}
    for r in csv.DictReader(syn.CANDIDATES.open()):
        recs.setdefault(r["cand_id"], {"title": r["title"], "year": r["year"], "doi": r["doi"]})
    years = {k: v["year"] for k, v in recs.items()}
    core = [s for s in studies if s.get("arm") == "core"]
    arm = [s for s in studies if s.get("arm") != "core"]
    diag = [s for s in core if s.get("diagnosis")]
    cal = [s for s in core if s.get("calibration")]
    both = [s for s in core if s.get("diagnosis") and s.get("calibration")]
    counts: dict[str, object] = {}
    out = [
        "# Synthesis tables, version 2",
        "",
        "Generated by `synthesise_v2.py` from the three extraction files. One row per study;",
        "a study with two reports is counted once. Keyword groupings are approximate.",
        "",
    ]

    def put(key: str, value: object) -> object:
        counts[key] = value
        return value

    def share(group: list[dict], pred: Callable[[dict], bool]) -> str:
        return f"{sum(1 for s in group if pred(s))} of {len(group)}"

    def tally(title: str, group: list[dict], fn: Callable[[dict], str], key: str) -> None:
        c = collections.Counter(fn(s) or "not reported" for s in group)
        put(key, dict(c.most_common()))
        out.extend(
            ["", f"## {title}", "", md(["value", "studies"], [list(x) for x in c.most_common()])]
        )

    def multi(
        title: str, group: list[dict], fn: Callable[[dict], str], table: dict[str, str], key: str
    ) -> None:
        c = collections.Counter()
        none = 0
        for s in group:
            g = groups(fn(s), table)
            c.update(g)
            none += not g
        put(key, {**{k: c[k] for k in table}, "none of these": none})
        out.extend(
            [
                "",
                f"## {title}",
                "",
                f"Out of {len(group)} studies; a study counts in each group it names.",
                "",
                md(["group", "studies"], [[k, c[k]] for k in table] + [["none of these", none]]),
            ]
        )

    # --- included
    rows = [
        ["Studies with an extraction form", len(studies)],
        ["Core", len(core)],
        ["  diagnosis", len(diag)],
        ["  calibration", len(cal)],
        ["  both", len(both)],
        [
            "  neither (kept on screening; see note)",
            len([s for s in core if not s.get("diagnosis") and not s.get("calibration")]),
        ],
        ["Scoping arm", len(arm)],
    ]
    for k, v in rows:
        put("n " + k.strip(), v)
    out += ["## Included studies with data", "", md(["", "n"], rows)]
    by_round = collections.Counter((rnd[s["record_id"]], s["arm"]) for s in studies)
    out += [
        "",
        md(["round", "arm", "studies"], [[a, b, n] for (a, b), n in sorted(by_round.items())]),
    ]
    put("by round", {f"{a} | {b}": n for (a, b), n in by_round.items()})

    # --- characteristics
    tally("Core: scale", core, lambda s: first(s.get("scale")), "scale")
    tally("Core: source of data", core, lambda s: first(s.get("data_source")), "data_source")
    tally("Core: temperature", core, lambda s: first(s.get("temperature")), "temperature")
    tally("Core: operation", core, lambda s: first(s.get("operation")), "operation")
    tally(
        "Core: country (first named)",
        core,
        lambda s: re.split(r"[;,(/]| and ", s.get("country") or "")[0].strip(),
        "country",
    )

    def interval(s: dict) -> str:
        t = low(s.get("sampling"))
        if not t or t.startswith("not reported"):
            return "not reported"
        if re.search(
            r"online|on-line|continuous|second|minute|\bmin\b|hour|\bh\b|hourly|sub-daily|real[- ]time",
            t,
        ):
            return "online or sub-daily"
        if re.search(r"daily|per day|every day|once a day|/d\b|1 d\b", t):
            return "daily"
        if re.search(r"week|times a week|per week|every \d+ d|twice|three times|2-3|2\u20133", t):
            return "less than daily"
        return "other or unclear"

    tally("Core: sampling interval (approximate)", core, interval, "sampling")

    yrs = collections.Counter()
    for s in core:
        y = syn.year_of(s, years)
        if y is not None:
            for lo, hi, lab in [
                (0, 2004, "to 2004"),
                (2005, 2009, "2005-2009"),
                (2010, 2014, "2010-2014"),
                (2015, 2019, "2015-2019"),
                (2020, 2022, "2020-2022"),
                (2023, 2100, "2023 on"),
            ]:
                if lo <= y <= hi:
                    yrs[lab] += 1
    put("core by period", dict(yrs))
    tm = collections.defaultdict(lambda: [0, 0, 0, 0])
    for s in core:
        y = syn.year_of(s, years)
        if y is None:
            continue
        lab = next(
            lab
            for lo, hi, lab in [
                (0, 2004, "to 2004"),
                (2005, 2009, "2005-2009"),
                (2010, 2014, "2010-2014"),
                (2015, 2019, "2015-2019"),
                (2020, 2022, "2020-2022"),
                (2023, 2100, "2023 on"),
            ]
            if lo <= y <= hi
        )
        tm[lab][0] += 1
        tm[lab][1] += bool(s.get("diagnosis"))
        tm[lab][2] += bool(s.get("calibration"))
        tm[lab][3] += syn.yes(s.get("open_data")) or syn.yes(s.get("open_code"))
    order = ["to 2004", "2005-2009", "2010-2014", "2015-2019", "2020-2022", "2023 on"]
    out += [
        "",
        "## Core over time",
        "",
        md(
            ["period", "studies", "diagnosis", "calibration", "open data or code"],
            [[k, *tm[k]] for k in order if k in tm],
        ),
    ]
    put("over time", {k: tm[k] for k in order if k in tm})

    # --- diagnosis
    def task_parts(s: dict) -> list[str]:
        t = low(s["diagnosis"].get("task"))
        return [p for p in ("detect", "isolate", "diagnose", "estimate") if p in t]

    c = collections.Counter(p for s in diag for p in task_parts(s))
    only_detect = sum(1 for s in diag if task_parts(s) == ["detect"])
    put("diagnosis task", {**dict(c), "detect only": only_detect})
    out += [
        "",
        "## Diagnosis: task (a study counts in each part it names)",
        "",
        md(
            ["part", "studies"],
            [[k, c[k]] for k in ("detect", "isolate", "diagnose", "estimate")]
            + [["detect only", only_detect]],
        ),
    ]

    def truth(s: dict) -> str:
        t = low(s["diagnosis"].get("fault_truth"))
        parts = [
            k
            for k, pat in [
                ("recorded real event", "recorded real"),
                ("deliberately induced", "induced"),
                ("injected into data", "inject"),
                ("simulated", "simulat"),
            ]
            if pat in t
        ]
        if not parts:
            return "none or not reported"
        return " + ".join(parts)

    tally("Diagnosis: how the true cause was known", diag, truth, "fault_truth")
    grid = {lv: collections.Counter() for lv in syn.LEVELS}
    for s in diag:
        lv = syn.level_of_test(s)
        for cs in syn.causes_of(s) or ["(none stated)"]:
            grid[lv][cs] += 1
    cols = [*syn.CAUSES, "(none stated)"]
    out += [
        "",
        "## Evidence map: cause considered against level of test",
        "",
        "A study appears once per cause it considers.",
        "",
        md(["level", *cols], [[lv] + [grid[lv][x] for x in cols] for lv in syn.LEVELS]),
    ]
    put("evidence map", {lv: dict(grid[lv]) for lv in syn.LEVELS})
    lvc = collections.Counter(syn.level_of_test(s) for s in diag)
    out += ["", md(["level", "studies"], [[lv, lvc[lv]] for lv in syn.LEVELS])]
    put("level of test", {lv: lvc[lv] for lv in syn.LEVELS})
    cc = collections.Counter(x for s in diag for x in syn.causes_of(s))
    put("causes", {x: cc[x] for x in syn.CAUSES})
    put("causes none stated", sum(1 for s in diag if not syn.causes_of(s)))

    def fam(s: dict) -> str:
        f = re.split(r"[;(,]", low(s["diagnosis"].get("method_family")))[0].strip()
        return f or "not reported"

    tally("Diagnosis: method family (first named)", diag, fam, "method family")
    multi(
        "Diagnosis: variables used (approximate)",
        diag,
        lambda s: low(s.get("variables")),
        VARIABLES,
        "diagnosis variables",
    )
    q2 = [
        [
            "fault-free behaviour reported in any form",
            share(
                diag,
                lambda s: (
                    not low(s["diagnosis"].get("fault_free_behaviour")).startswith(
                        ("not reported", "none", "n/a")
                    )
                ),
            ),
        ],
        ["method can abstain", share(diag, lambda s: syn.yes(s["diagnosis"].get("can_abstain")))],
        [
            "compared with another method",
            share(
                diag,
                lambda s: (
                    low(s["diagnosis"].get("comparison")) not in ("", "none", "not reported")
                    and not low(s["diagnosis"].get("comparison")).startswith(
                        ("none", "not reported", "no ")
                    )
                ),
            ),
        ],
        [
            "needs variables beyond routine instrumentation",
            share(
                diag,
                lambda s: (
                    low(s.get("beyond_routine")) not in ("", "none", "not reported")
                    and not low(s.get("beyond_routine")).startswith(("none", "not reported"))
                ),
            ),
        ],
        ["open data", share(diag, lambda s: syn.yes(s.get("open_data")))],
        ["open code", share(diag, lambda s: syn.yes(s.get("open_code")))],
        ["simulation only", share(diag, lambda s: syn.level_of_test(s) == syn.LEVELS[0])],
    ]
    out += ["", "## Diagnosis: what was reported", "", md(["item", "studies"], q2)]
    put("diagnosis reported", {k: v for k, v in q2})

    # --- calibration
    models = collections.defaultdict(list)
    for s in cal:
        models[model_of(s)].append(s)
    rows = []
    for key in ("ADM1", "reduced or modified ADM1", "AM2", "other"):
        g = models.get(key, [])
        rows.append(
            [key, len(g)]
            + [
                sum(1 for s in g if low((s.get("appraisal") or {}).get(i)) in ("yes", "partly"))
                for i in syn.APPRAISAL_C[:6]
            ]
        )
    out += [
        "",
        "## Calibration map: model against practice (yes or partly)",
        "",
        md(["model", "studies", "C1", "C2", "C3", "C4", "C5", "C6"], rows),
    ]
    put("calibration map", {r[0]: r[1:] for r in rows})
    rows_y = []
    for key in ("ADM1", "reduced or modified ADM1", "AM2", "other"):
        g = models.get(key, [])
        rows_y.append(
            [key, len(g)]
            + [
                sum(1 for s in g if low((s.get("appraisal") or {}).get(i)) == "yes")
                for i in syn.APPRAISAL_C[:6]
            ]
        )
    out += [
        "",
        "Same, 'yes' only:",
        "",
        md(["model", "studies", "C1", "C2", "C3", "C4", "C5", "C6"], rows_y),
    ]
    put("calibration map yes", {r[0]: r[1:] for r in rows_y})
    tally("Calibration: scale", cal, lambda s: first(s.get("scale")), "calibration scale")
    multi(
        "Calibration: parameters estimated (approximate)",
        cal,
        lambda s: low(s["calibration"].get("parameters")),
        PARAMETERS,
        "parameters",
    )
    multi(
        "Calibration: estimation method (approximate)",
        cal,
        lambda s: low(s["calibration"].get("method")),
        ESTIMATION,
        "estimation",
    )
    multi(
        "Calibration: feed characterisation (approximate)",
        cal,
        lambda s: low(s["calibration"].get("feed_and_initial_state")),
        FEED,
        "feed",
    )
    rec = [
        s
        for s in cal
        if not re.match(
            r"^(no\b|none|not reported|n/a)", low(s["calibration"].get("recalibration")).strip()
        )
    ]
    put("recalibration", len(rec))
    out += [
        "",
        "## Calibration: other",
        "",
        md(
            ["item", "studies"],
            [
                ["recalibrated, or says when it would", f"{len(rec)} of {len(cal)}"],
                ["open data", share(cal, lambda s: syn.yes(s.get("open_data")))],
                ["open code", share(cal, lambda s: syn.yes(s.get("open_code")))],
            ],
        ),
    ]
    put("calibration open data", sum(1 for s in cal if syn.yes(s.get("open_data"))))
    put("calibration open code", sum(1 for s in cal if syn.yes(s.get("open_code"))))
    put("diagnosis open data", sum(1 for s in diag if syn.yes(s.get("open_data"))))
    put("diagnosis open code", sum(1 for s in diag if syn.yes(s.get("open_code"))))
    put(
        "core open data or code",
        sum(1 for s in core if syn.yes(s.get("open_data")) or syn.yes(s.get("open_code"))),
    )

    # --- appraisal
    rows = []
    app: dict[str, dict[str, int]] = {}
    for item, group in [(i, diag) for i in syn.APPRAISAL_D] + [(i, cal) for i in syn.APPRAISAL_C]:
        cnt = collections.Counter(
            re.split(r"[ (;,]", low((s.get("appraisal") or {}).get(item)))[0] for s in group
        )
        other = len(group) - sum(cnt[a] for a in syn.ANSWERS)
        rows.append([item, len(group)] + [cnt[a] for a in syn.ANSWERS] + [other])
        app[item] = {
            **{a: cnt[a] for a in syn.ANSWERS},
            "not applicable or other": other,
            "n": len(group),
        }
    out += [
        "",
        "## Appraisal: answers per item",
        "",
        md(["item", "studies", *syn.ANSWERS, "n/a or other"], rows),
    ]
    put("appraisal", app)
    full_cal = [
        s
        for s in cal
        if all(low((s.get("appraisal") or {}).get(i)) == "yes" for i in ("C1", "C2", "C3"))
    ]
    put("calibration C1 C2 C3 all yes", [s["record_id"] for s in full_cal])
    none_cal = [
        s
        for s in cal
        if not any(
            low((s.get("appraisal") or {}).get(i)) in ("yes", "partly") for i in ("C1", "C2", "C3")
        )
    ]
    put("calibration C1 C2 C3 none yes or partly", len(none_cal))
    full_d = [
        s
        for s in diag
        if all(low((s.get("appraisal") or {}).get(i)) == "yes" for i in ("D1", "D3"))
    ]
    put("diagnosis D1 and D3 yes", [s["record_id"] for s in full_d])

    # --- Q4
    link = [
        s for s in core if not re.match(r"^(none|no\b|not reported)", low(s.get("link_q4")).strip())
    ]
    put("link any", len(link))
    out += [
        "",
        "## Link (Q4)",
        "",
        f"{len(link)} of {len(core)} core studies say something under the link field.",
        "",
        md(
            ["record_id", "round", "link_q4"],
            [
                [
                    s["record_id"],
                    rnd[s["record_id"]],
                    (s.get("link_q4") or "").replace("|", "/")[:400],
                ]
                for s in link
            ],
        ),
    ]

    # --- planned comparisons
    def rate(group: list[dict], item: str, ans: tuple[str, ...] = ("yes",)) -> str:
        k = sum(1 for s in group if low((s.get("appraisal") or {}).get(item)).split(" ")[0] in ans)
        return f"{k} of {len(group)}"

    sim = [s for s in diag if syn.level_of_test(s) == syn.LEVELS[0]]
    real = [s for s in diag if syn.level_of_test(s) != syn.LEVELS[0]]
    pre = [s for s in core if (y := syn.year_of(s, years)) is not None and y < 2015]
    post = [s for s in core if (y := syn.year_of(s, years)) is not None and y >= 2015]
    routine = [
        s
        for s in diag
        if low(s.get("beyond_routine")).startswith(("none", "not reported"))
        or not low(s.get("beyond_routine"))
    ]
    extra = [s for s in diag if s not in routine]
    comp = {}
    out += ["", "## Planned comparisons", ""]
    rows = []
    for lab, g in [
        ("diagnosis, simulated only", sim),
        ("diagnosis, real data", real),
        ("diagnosis, routine variables only", routine),
        ("diagnosis, extra measurements", extra),
    ]:
        r = [
            lab,
            len(g),
            rate(g, "D1"),
            rate(g, "D3", ("yes", "partly")),
            rate(g, "D3"),
            rate(g, "D5"),
            rate(g, "D6"),
        ]
        rows.append(r)
        comp[lab] = r[1:]
    out.append(
        md(["group", "studies", "D1 yes", "D3 yes or partly", "D3 yes", "D5 yes", "D6 yes"], rows)
    )
    rows = []
    for lab, g in [
        ("before 2015", [s for s in pre if s.get("calibration")]),
        ("2015 on", [s for s in post if s.get("calibration")]),
    ]:
        r = [lab, len(g), rate(g, "C1"), rate(g, "C2"), rate(g, "C3"), rate(g, "C4"), rate(g, "C6")]
        rows.append(r)
        comp["calibration " + lab] = r[1:]
    out += [
        "",
        md(["calibration", "studies", "C1 yes", "C2 yes", "C3 yes", "C4 yes", "C6 yes"], rows),
    ]
    rows = []
    for lab, g in [
        ("before 2015", [s for s in pre if s.get("diagnosis")]),
        ("2015 on", [s for s in post if s.get("diagnosis")]),
    ]:
        r = [lab, len(g), rate(g, "D1"), rate(g, "D3"), rate(g, "D5"), rate(g, "D6")]
        rows.append(r)
        comp["diagnosis " + lab] = r[1:]
    out += ["", md(["diagnosis", "studies", "D1 yes", "D3 yes", "D5 yes", "D6 yes"], rows)]
    rows = []
    for sc in ("laboratory", "pilot", "full", "mixed", "simulation only"):
        g = [s for s in cal if first(s.get("scale")) == sc]
        r = [sc, len(g), rate(g, "C1"), rate(g, "C2"), rate(g, "C3"), rate(g, "C4")]
        rows.append(r)
        comp["calibration scale " + sc] = r[1:]
    out += [
        "",
        md(["calibration by scale", "studies", "C1 yes", "C2 yes", "C3 yes", "C4 yes"], rows),
    ]
    rows = []
    for lab in ("version 1", "round 3", "Consensus copies"):
        g = [s for s in cal if rnd[s["record_id"]] == lab]
        h = [s for s in diag if rnd[s["record_id"]] == lab]
        r = [
            lab,
            len(g),
            rate(g, "C1"),
            rate(g, "C2"),
            rate(g, "C3"),
            len(h),
            rate(h, "D1"),
            rate(h, "D3"),
        ]
        rows.append(r)
        comp["round " + lab] = r[1:]
    out += [
        "",
        "By round (do the added studies change the picture?):",
        "",
        md(
            ["round", "calibration", "C1 yes", "C2 yes", "C3 yes", "diagnosis", "D1 yes", "D3 yes"],
            rows,
        ),
    ]
    put("comparisons", comp)
    neg = [s for s in core if syn.yes(s.get("negative_result"))]
    put("negative result", len(neg))
    out += ["", f"Core studies reporting any negative result: {len(neg)} of {len(core)}."]

    # --- scoping arm
    out += ["", "## Scoping arm", ""]
    for field in ("domain", "training_source", "transfer_tested"):
        cnt = collections.Counter(
            first((s.get("scoping") or {}).get(field)) or "not reported" for s in arm
        )
        put("arm " + field, dict(cnt.most_common()))
        out += [md([field, "n"], [list(x) for x in cnt.most_common()]), ""]
    out.append(
        md(
            ["record_id", "year", "approach", "transfer", "result"],
            [
                [
                    s["record_id"],
                    years.get(s["record_id"], ""),
                    low((s.get("scoping") or {}).get("approach"))[:100],
                    first((s.get("scoping") or {}).get("transfer_tested")),
                    low((s.get("scoping") or {}).get("result"))[:160].replace("|", "/"),
                ]
                for s in arm
            ],
        )
    )

    (OUT / "tables.md").write_text("\n".join(out) + "\n")
    (OUT / "counts.json").write_text(json.dumps(counts, indent=1, ensure_ascii=False) + "\n")
    with (OUT / "characteristics.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "record_id",
                "round",
                "arm",
                "year",
                "title",
                "doi",
                "scale",
                "data_source",
                "task",
                "level_of_test",
                "causes",
                "method_family",
                "model",
                "open_data",
                "open_code",
                *syn.APPRAISAL_D,
                *syn.APPRAISAL_C,
            ]
        )
        for s in sorted(
            forms,
            key=lambda s: (s.get("arm", ""), str(years.get(s["record_id"], "")), s["record_id"]),
        ):
            r = recs.get(s["record_id"], {})
            a = s.get("appraisal") or {}
            w.writerow(
                [
                    s["record_id"],
                    rnd[s["record_id"]],
                    s.get("arm"),
                    r.get("year"),
                    r.get("title"),
                    r.get("doi"),
                    s.get("scale"),
                    s.get("data_source"),
                    s.get("task"),
                    syn.level_of_test(s) if s.get("diagnosis") else "",
                    ",".join(syn.causes_of(s)),
                    (s.get("diagnosis") or {}).get("method_family", ""),
                    (s.get("calibration") or {}).get("model", ""),
                    s.get("open_data"),
                    s.get("open_code"),
                ]
                + [a.get(i, "") for i in syn.APPRAISAL_D + syn.APPRAISAL_C]
            )
    print(
        f"{len(studies)} studies: core {len(core)} (diagnosis {len(diag)}, calibration {len(cal)}, both {len(both)}), arm {len(arm)}"
    )


if __name__ == "__main__":
    main()
