"""Render the manuscript: number the included studies (S1 table), fill citations.

Reads manuscript_template.md, included_studies.json and synthesis/characteristics.csv;
writes manuscript.md and supplementary_S1_included_studies.csv.
Usage: python docs/review/paper/build_manuscript.py
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent


def surname(name: str) -> str:
    """Last word of an author's display name."""
    return name.split()[-1] if name else ""


def cite(m: dict) -> str:
    """One reference in Vancouver-like style."""
    a = [x for x in m["authors"] if "dissertation" not in x.lower()]
    who = ", ".join(a[:3]) + (", et al." if len(a) > 3 else "") if a else "[no author listed]"
    parts = [
        f"{who.rstrip('.')}. {m['title'].rstrip('.')}.",
        f"{m['venue']}." if m.get("venue") else "",
        f"{m['year']}",
    ]
    vol = m.get("volume") or ""
    if vol:
        parts[-1] += (
            f";{vol}"
            + (f"({m['issue']})" if m.get("issue") else "")
            + (f":{m['pages']}" if m.get("pages") else "")
        )
    parts[-1] += "."
    if m.get("doi"):
        parts.append(f"doi:{m['doi']}")
    return " ".join(p for p in parts if p)


def main() -> None:
    """Write manuscript.md and the S1 table."""
    refs = json.loads((HERE / "included_studies.json").read_text())
    refs.sort(
        key=lambda m: (
            surname(m["authors"][0]).lower() if m["authors"] else "~" + (m["title"] or ""),
            str(m["year"]),
        )
    )
    num = {m["record_id"]: i + 1 for i, m in enumerate(refs)}
    text = (HERE / "manuscript_template.md").read_text()
    cited = []
    for rid in re.findall(r"\{S:(\w+)\}", text):
        if rid not in num:
            raise SystemExit(f"cited study not included: {rid}")
        if rid not in cited:
            cited.append(rid)
    text = re.sub(r"\{S:(\w+)\}", lambda m: f"[S{num[m.group(1)]}]", text)
    byid = {m["record_id"]: m for m in refs}
    lines = [f"[S{num[r]}] {cite(byid[r])}\n" for r in sorted(cited, key=lambda r: num[r])]
    text = text.replace("{CITED_STUDIES}", "\n".join(lines))
    (HERE / "manuscript.md").write_text(text)
    chars = {
        r["record_id"]: r
        for r in csv.DictReader((REVIEW / "synthesis" / "characteristics.csv").open())
    }
    with (HERE / "supplementary_S1_included_studies.csv").open("w", newline="") as f:
        w = csv.writer(f)
        extra = [
            c for c in next(iter(chars.values())) if c not in ("record_id", "title", "doi", "year")
        ]
        w.writerow(["S", "record_id", "reference", *extra])
        for m in refs:
            c = chars.get(m["record_id"], {})
            w.writerow(
                [f"S{num[m['record_id']]}", m["record_id"], cite(m), *[c.get(k, "") for k in extra]]
            )
    print(f"{len(refs)} studies numbered; {len(cited)} cited in the text")


if __name__ == "__main__":
    main()
