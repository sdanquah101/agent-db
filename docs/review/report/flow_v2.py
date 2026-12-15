"""PRISMA 2020 flow counts for version 2 of the review, computed from the decision files.

Every count in the flow diagram of version 2 is computed here from the files of
docs/review/ (protocol 7.5: counts are computed, not typed). The script follows each
record through every stage and keeps the latest decision made on it:

    stage 1 (title and abstract)       screening/stage1, stage1b
    A10 (abstract found later)         screening/stage1c
    full text, round 1 (open copies)   screening/stage2
    full text through Consensus (A8)   screening/stage2c
    citation search, title/abstract    citation/decisions.csv
    citation search, full text         citation/fulltext
    full text, round 3 (A11)           screening/stage2d
    whole-text re-screen (A13)         screening/stage2e

Writes, under docs/review/report/v2/:
    flow_counts.csv            every box of the flow diagram, with its definition
    included_reports.csv       the 268 included reports, their study, round and data status
    reports_not_retrieved.csv  reports sought and not retrieved, with the reason
    audit.csv                  the audit-sample records and what became of each

Usage: python docs/review/report/flow_v2.py
"""

from __future__ import annotations

import collections
import csv
import glob
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
OUT = HERE / "v2"
SCR = REVIEW / "screening"
EXT = REVIEW / "extraction"

#: Reports that are a second report of a study counted under another record.
#: (thesis W199291196 reports the digester study of article W2143326070, A12;
#: preprint Ra6abc4ac0d and article Re6cfd6a838 report one scoping-arm study, version 1)
SECOND_REPORTS = {"W199291196": "W2143326070", "Ra6abc4ac0d": "Re6cfd6a838"}

#: Database counts per source, from search/search_log.csv (identification box).
SOURCES = ("openalex", "scopus", "pubmed", "arxiv")


def rows(path: Path) -> list[dict]:
    """Read a CSV file into dictionaries."""
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def jsonl(pattern: str) -> list[dict]:
    """Read every JSON line of the files matching a glob pattern."""
    out = []
    for name in sorted(glob.glob(pattern)):
        out += [json.loads(line) for line in Path(name).read_text().splitlines() if line.strip()]
    return out


def ids(path: Path, key: str = "record_id") -> set[str]:
    """The identifiers in one column of a CSV file."""
    return {r[key] for r in rows(path)}


def main() -> None:
    """Compute and write the flow counts."""
    OUT.mkdir(exist_ok=True)
    box: list[tuple[str, str, int, str]] = []

    def add(stage: str, name: str, n: int, definition: str) -> None:
        box.append((stage, name, n, definition))

    # ---------------------------------------------------------------- identification
    records = rows(REVIEW / "records" / "records.csv")
    log = rows(REVIEW / "search" / "search_log.csv")
    meta = {r["record_id"]: r for r in records}
    for r in rows(REVIEW / "citation" / "candidates.csv"):
        meta.setdefault(r["cand_id"], {**r, "record_id": r["cand_id"]})
    not_report = {r["record_id"] for r in records if r["not_a_report"] == "yes"}
    add("identification", "records after duplicates removed", len(records), "records.csv")
    add("identification", "set aside: not a research report (A4)", len(not_report), "")
    _ = log  # the per-source counts are read by the figure script from the log

    # ---------------------------------------------------------------- stage 1
    s1 = {r["record_id"]: r for r in rows(SCR / "stage1" / "decisions.csv")}
    s1b = {r["record_id"]: r for r in rows(SCR / "stage1b" / "decisions.csv")}
    stage1 = {**s1, **s1b}
    excl1 = {k for k, r in stage1.items() if r["decision"] == "exclude"}
    fwd1 = set(stage1) - excl1
    add("screening", "records screened on title and abstract", len(stage1), "stage1 + stage1b")
    add("screening", "  of which on title alone (no abstract)", len(s1b), "stage1b")
    add("screening", "excluded at stage 1", len(excl1), "")
    add("screening", "went forward at stage 1", len(fwd1), "include or unclear")

    audit_abs = ids(SCR / "stage1" / "audit_sample.csv")
    audit_title = ids(SCR / "stage1b" / "audit_sample.csv")
    audit = audit_abs | audit_title

    # ---------------------------------------------------------------- A10
    c = {r["record_id"]: r for r in rows(SCR / "stage1c" / "decisions.csv")}
    a10_db = {k for k, r in c.items() if r["set"] == "A"}
    a10_cit = {k for k, r in c.items() if r["set"] == "B"}
    a10_excl_db = {k for k in a10_db & fwd1 if c[k]["decision"] == "exclude"}
    a10_audit_not_confirmed = {k for k in a10_db & audit if c[k]["decision"] != "exclude"}
    add("screening", "A10: database records screened again on an abstract", len(a10_db), "")
    add("screening", "  of which had gone forward on title", len(a10_db & fwd1), "")
    add("screening", "  of which excluded on the abstract", len(a10_excl_db), "")
    add("screening", "  of which audit records excluded on title", len(a10_db & audit), "")
    add(
        "screening",
        "    audit records the abstract did not confirm",
        len(a10_audit_not_confirmed),
        "",
    )
    excl_ta_db = excl1 | a10_excl_db
    fwd_db = (fwd1 - a10_excl_db) | a10_audit_not_confirmed
    add(
        "screening",
        "database records excluded at title and abstract (after A10)",
        len(excl_ta_db - a10_audit_not_confirmed),
        "",
    )
    add(
        "screening",
        "database reports sought for retrieval",
        len(fwd_db),
        "forward after A10, incl. audit records not confirmed",
    )

    # ---------------------------------------------------------------- citation stage 1
    cit = {r["cand_id"]: r for r in rows(REVIEW / "citation" / "decisions.csv")}
    cit_fwd1 = {k for k, r in cit.items() if r["decision"] == "forward"}
    cit_excl1 = set(cit) - cit_fwd1
    a10_excl_cit = {k for k in a10_cit & cit_fwd1 if c[k]["decision"] == "exclude"}
    cit_fwd = cit_fwd1 - a10_excl_cit
    route = collections.Counter(cit[k]["how"] for k in cit)
    add(
        "citation",
        "records found by citation searching",
        len(cit),
        f"backward {route['backward']}, forward {route['forward']}",
    )
    add(
        "citation",
        "excluded on title and abstract",
        len(cit_excl1),
        "both passes, or one pass where only one screened",
    )
    add("citation", "went forward", len(cit_fwd1), "")
    add("citation", "A10: screened again on an abstract", len(a10_cit), "")
    add("citation", "  excluded on the abstract", len(a10_excl_cit), "")
    add("citation", "citation reports sought for retrieval", len(cit_fwd), "")

    # ---------------------------------------------------------------- full text
    final: dict[str, tuple[str, str, str]] = {}  # record -> (status, criterion, round)

    def settle(rid: str, decision: str, criterion: str, rnd: str) -> None:
        if decision in ("include", "exclude") and criterion != "E9":
            final[rid] = (decision, criterion, rnd)
        elif rid not in final or final[rid][0] not in ("include", "exclude"):
            if decision in ("not_screened", "not_available") and rid in final:
                return  # a copy read earlier stays the record's last state
            final[rid] = (decision if decision != "exclude" else "unusable text", criterion, rnd)

    r1 = rows(SCR / "stage2" / "decisions.csv")
    for r in r1:
        settle(r["record_id"], r["decision"], r["criterion"], "round 1")
    r2 = rows(SCR / "stage2c" / "decisions.csv")
    consensus_read = {
        r["record_id"]
        for r in r2
        if r["decision"] in ("include", "exclude", "single_pass", "disagreement")
    }
    for r in r2:
        settle(r["record_id"], r["decision"], r["criterion"], "Consensus")
    cft1 = {r["record_id"]: r for r in jsonl(str(REVIEW / "citation/fulltext/pass1/*.jsonl"))}
    cft2 = {r["record_id"]: r for r in jsonl(str(REVIEW / "citation/fulltext/pass2/*.jsonl"))}
    cfta = {r["record_id"]: r for r in jsonl(str(REVIEW / "citation/fulltext/adjudicated.jsonl"))}
    for rid, p1 in cft1.items():
        p2 = cft2[rid]
        d = cfta.get(rid, p1)
        if rid not in cfta and p1["decision"] != p2["decision"]:
            raise SystemExit(f"citation full text: unadjudicated disagreement {rid}")
        settle(rid, d["decision"], d["criterion"], "citation full text")
    r3 = rows(SCR / "stage2d" / "decisions.csv")
    for r in r3:
        settle(r["record_id"], r["decision"], r["criterion"], "round 3")
    r4 = rows(SCR / "stage2e" / "decisions.csv")
    for r in r4:
        if r["decision"] == "exclude":
            final[r["record_id"]] = ("exclude", r["criterion"], "whole-text re-screen")

    # ---------------------------------------------------------------- main flow outcomes
    def outcome(group: set[str], label: str) -> dict[str, set[str]]:
        o: dict[str, set[str]] = collections.defaultdict(set)
        for rid in group:
            st = final.get(rid, ("not obtained", "", ""))[0]
            if st in ("include", "exclude"):
                o[st].add(rid)
            elif st in ("single_pass", "disagreement"):
                o["read, assessment not completed"].add(rid)
            elif st == "unusable text":
                o["copy unusable or a different work"].add(rid)
            else:
                o["not obtained"].add(rid)
        assessed = o["include"] | o["exclude"]
        add("full text", f"{label}: reports assessed for eligibility", len(assessed), "")
        add("full text", f"{label}: included", len(o["include"]), "")
        add("full text", f"{label}: excluded", len(o["exclude"]), "")
        crit = collections.Counter(final[r][1] for r in o["exclude"])
        for k, v in sorted(crit.items(), key=lambda x: (-x[1], x[0])):
            add("full text", f"{label}:   excluded {k}", v, "")
        for k in (
            "read, assessment not completed",
            "copy unusable or a different work",
            "not obtained",
        ):
            add("full text", f"{label}: not retrieved, {k}", len(o[k]), "")
        add("full text", f"{label}: reports not retrieved (total)", len(group - assessed), "")
        return o

    main_db = fwd_db - audit
    o_db = outcome(main_db, "database")
    o_cit = outcome(cit_fwd, "citation")
    o_aud = outcome(audit, "audit sample")

    by_round = collections.Counter(
        final[r][2] for r in final if final[r][0] in ("include", "exclude")
    )
    for k, v in sorted(by_round.items()):
        add("full text", f"settled at full text, by round: {k}", v, "all groups")

    read_sets = {
        "round 1, open copies": {r["record_id"] for r in r1},
        "through Consensus": consensus_read,
        "citation search, open copies": set(cft1),
        "round 3, second sweep": {r["record_id"] for r in r3},
    }
    for k, v in read_sets.items():
        add("full text", f"full texts read: {k}", len(v), "")
    add("full text", "full-text readings in all", sum(len(v) for v in read_sets.values()), "")
    add("full text", "distinct reports read in full", len(set().union(*read_sets.values())), "")
    consensus_one = {r["record_id"] for r in r2 if r["decision"] == "single_pass"}
    add("full text", "  through Consensus, read by one pass only", len(consensus_one), "")

    # ---------------------------------------------------------------- included
    included = o_db["include"] | o_cit["include"]
    stray = {r for r, v in final.items() if v[0] == "include"} - included
    if stray:
        raise SystemExit(f"included outside the main flow: {sorted(stray)}")
    ext_v1 = {r["record_id"]: r for r in jsonl(str(EXT / "extraction.jsonl"))}
    ext_r3 = {r["record_id"]: r for r in jsonl(str(EXT / "round3" / "extraction.jsonl"))}
    ext_c = {r["record_id"]: r for r in jsonl(str(EXT / "consensus" / "extraction.jsonl"))}
    extracted = {**ext_v1, **{k: v for k, v in ext_r3.items() if k in included}, **ext_c}
    missing = set(extracted) - included
    if missing:
        raise SystemExit(f"extraction form for a record not included: {sorted(missing)}")
    arm_of = {}
    for r in r1 + r2 + r3:
        arm_of[r["record_id"]] = r["arm"]
    for rid in included:
        arm_of[rid] = extracted[rid]["arm"] if rid in extracted else arm_of.get(rid, "core")
    core = {r for r in included if arm_of[r] == "core"}
    arm = included - core
    studies = included - set(SECOND_REPORTS)
    add("included", "reports included", len(included), "")
    add("included", "  core reports", len(core), "")
    add("included", "  scoping-arm reports", len(arm), "")
    add("included", "studies included (second reports counted once)", len(studies), "")
    add("included", "  core studies", len(studies & core), "")
    add("included", "  scoping-arm studies", len(studies & arm), "")
    add("included", "reports with an extraction form", len(extracted), "")
    add("included", "  core reports with a form", len(set(extracted) & core), "")
    add("included", "  scoping-arm reports with a form", len(set(extracted) & arm), "")
    add(
        "included", "studies with an extraction form", len(set(extracted) - set(SECOND_REPORTS)), ""
    )
    add(
        "included",
        "reports included, data not extracted (no stored text)",
        len(included - set(extracted)),
        "",
    )
    add("included", "  core reports without data", len((included - set(extracted)) & core), "")
    add(
        "included", "  scoping-arm reports without data", len((included - set(extracted)) & arm), ""
    )
    only_cit = o_cit["include"]
    add("included", "reports found only by citation searching", len(only_cit), "")

    # ---------------------------------------------------------------- write
    with (OUT / "flow_counts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stage", "box", "count", "note"])
        w.writerows(box)

    def src(rid: str) -> str:
        return "citation search" if rid in cit else "database search"

    with (OUT / "included_reports.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "record_id",
                "arm",
                "found_by",
                "full_text_round",
                "data_extracted",
                "counted_under",
                "year",
                "doi",
                "title",
            ]
        )
        for rid in sorted(included):
            m = meta.get(rid, {})
            w.writerow(
                [
                    rid,
                    arm_of[rid],
                    src(rid),
                    final[rid][2],
                    "yes" if rid in extracted else "no",
                    SECOND_REPORTS.get(rid, rid),
                    m.get("year", ""),
                    m.get("doi", ""),
                    m.get("title", ""),
                ]
            )
    with (OUT / "reports_not_retrieved.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "found_by", "reason", "year", "doi", "title"])
        for o in (o_db, o_cit):
            for k in (
                "read, assessment not completed",
                "copy unusable or a different work",
                "not obtained",
            ):
                for rid in sorted(o[k]):
                    m = meta.get(rid, {})
                    w.writerow(
                        [rid, src(rid), k, m.get("year", ""), m.get("doi", ""), m.get("title", "")]
                    )
    reason: dict[str, str] = {}
    for d in (
        "screening/stage2",
        "screening/stage2c",
        "citation/fulltext",
        "screening/stage2d",
        "screening/stage2e",
    ):
        for r in jsonl(str(REVIEW / d / "pass1" / "*.jsonl")):
            reason[r["record_id"]] = r.get("reason", "")
        for r in jsonl(str(REVIEW / d / "adjudicated.jsonl")):
            reason[r["record_id"]] = "adjudicated: " + r.get("reason", "")
    with (OUT / "fulltext_excluded.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "record_id",
                "group",
                "found_by",
                "round",
                "criterion",
                "reason",
                "year",
                "doi",
                "title",
            ]
        )
        for label, o in (("forward", o_db), ("forward", o_cit), ("audit sample", o_aud)):
            for rid in sorted(o["exclude"]):
                m = meta.get(rid, {})
                w.writerow(
                    [
                        rid,
                        label,
                        src(rid),
                        final[rid][2],
                        final[rid][1],
                        reason.get(rid, ""),
                        m.get("year", ""),
                        m.get("doi", ""),
                        m.get("title", ""),
                    ]
                )
    with (OUT / "audit.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "sample", "abstract_found_later", "outcome"])
        for rid in sorted(audit):
            st = final.get(rid, ("not obtained", "", ""))
            a10 = c[rid]["decision"] if rid in c else ""
            if st[0] in ("include", "exclude"):
                res = f"{st[0]} {st[1]} ({st[2]})"
            elif st[0] in ("single_pass", "disagreement"):
                res = "read, assessment not completed"
            elif st[0] == "unusable text":
                res = "copy unusable or a different work"
            else:
                res = "full text not obtained"
            w.writerow([rid, "abstract" if rid in audit_abs else "title only", a10, res])
    for stage, name, n, note in box:
        print(f"{stage:15} {n:6}  {name}" + (f"  [{note}]" if note else ""))
    _ = consensus_read


if __name__ == "__main__":
    main()
