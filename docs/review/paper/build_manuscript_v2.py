# ruff: noqa: E501
"""Render version 2 of the manuscript.

Joins paper/v2/part*.md in order, numbers the 268 included reports (by first author, then
year), replaces each {S:record_id} with its number [S<n>], writes the list of cited
studies, and writes:

    paper/manuscript_v2.md
    paper/supplementary_S1_v2.csv   every included report with its characteristics

Stops if a cited record is not an included report. Reads paper/included_studies_v2.json
(fetch_metadata_v2.py), report/v2/included_reports.csv (flow_v2.py) and
synthesis/v2/characteristics.csv (synthesise_v2.py).

Usage: python docs/review/paper/build_manuscript_v2.py
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(HERE))
from build_manuscript import cite, surname  # noqa: E402


def main() -> None:
    """Write manuscript_v2.md and supplementary_S1_v2.csv."""
    refs = json.loads((HERE / "included_studies_v2.json").read_text())
    refs.sort(
        key=lambda m: (
            surname(m["authors"][0]).lower() if m["authors"] else "~" + (m["title"] or ""),
            str(m["year"]),
            m["record_id"],
        )
    )
    num = {m["record_id"]: i + 1 for i, m in enumerate(refs)}
    text = "\n".join(p.read_text() for p in sorted((HERE / "v2").glob("part*.md")))
    cited: list[str] = []
    for rid in re.findall(r"\{S:(\w+)\}", text):
        if rid not in num:
            raise SystemExit(f"cited record is not an included report: {rid}")
        if rid not in cited:
            cited.append(rid)
    text = re.sub(r"\{S:(\w+)\}", lambda m: f"[S{num[m.group(1)]}]", text)
    byid = {m["record_id"]: m for m in refs}
    lines = [f"[S{num[r]}] {cite(byid[r])}\n" for r in sorted(cited, key=lambda r: num[r])]
    text = text.replace("{CITED_STUDIES}", "\n".join(lines))
    (HERE / "manuscript_v2.md").write_text(text)

    status = {
        r["record_id"]: r
        for r in csv.DictReader((REVIEW / "report" / "v2" / "included_reports.csv").open())
    }
    chars = {
        r["record_id"]: r
        for r in csv.DictReader((REVIEW / "synthesis" / "v2" / "characteristics.csv").open())
    }
    extra = [
        c
        for c in next(iter(chars.values()))
        if c not in ("record_id", "title", "doi", "year", "arm", "round")
    ]
    with (HERE / "supplementary_S1_v2.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "S",
                "record_id",
                "reference",
                "arm",
                "found_by",
                "full_text_round",
                "data_extracted",
                "counted_under",
                *extra,
            ]
        )
        for m in refs:
            rid = m["record_id"]
            s = status[rid]
            c = chars.get(rid, {})
            w.writerow(
                [
                    f"S{num[rid]}",
                    rid,
                    cite(m),
                    s["arm"],
                    s["found_by"],
                    s["full_text_round"],
                    s["data_extracted"],
                    s["counted_under"],
                    *[c.get(k, "") for k in extra],
                ]
            )
    words = len(re.sub(r"\|[^\n]*\|", " ", text.split("# References")[0]).split())
    print(
        f"{len(refs)} reports numbered; {len(cited)} cited; about {words} words before the references"
    )


if __name__ == "__main__":
    main()
