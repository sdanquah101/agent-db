"""Bibliographic details of the included reports of version 2, for the reference list.

Reads report/v2/included_reports.csv and paper/included_studies.json (the details of the
163 reports of version 1), asks OpenAlex for the others (by OpenAlex work identifier
where the record has one, else by DOI), and writes paper/included_studies_v2.json in the
format of version 1. A report OpenAlex does not know keeps the title, year and DOI of its
record. No key and no personal identifier is sent.

Usage: python docs/review/paper/fetch_metadata_v2.py
"""

from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
API = "https://api.openalex.org/works/"


def get(url: str) -> dict:
    """GET JSON with retries; {} on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": "review-metadata/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 * (attempt + 1))
    return {}


def openalex_id(rid: str, sources: dict[str, str]) -> str:
    """The OpenAlex work identifier of a record, if known."""
    if rid.startswith("W"):
        return rid
    for part in sources.get(rid, "").split(";"):
        if part.startswith("openalex:"):
            return part.split(":", 1)[1]
    return ""


def main() -> None:
    """Write included_studies_v2.json."""
    v1 = {m["record_id"]: m for m in json.loads((HERE / "included_studies.json").read_text())}
    sources = {
        r["record_id"]: r["sources"]
        for r in csv.DictReader((REVIEW / "records" / "records.csv").open())
    }
    out = []
    for row in csv.DictReader((REVIEW / "report" / "v2" / "included_reports.csv").open()):
        rid = row["record_id"]
        if rid in v1:
            out.append({**v1[rid], "arm": row["arm"]})
            continue
        w = openalex_id(rid, sources)
        data = {}
        if w:
            data = get(API + w)
        if not data and row["doi"]:
            data = get(API + "doi:" + urllib.parse.quote(row["doi"]))
        bib = data.get("biblio") or {}
        pages = "-".join(p for p in (bib.get("first_page"), bib.get("last_page")) if p)
        loc = data.get("primary_location") or {}
        out.append(
            {
                "record_id": rid,
                "arm": row["arm"],
                "authors": [
                    (a.get("author") or {}).get("display_name", "")
                    for a in data.get("authorships") or []
                ],
                "title": data.get("title") or row["title"],
                "year": data.get("publication_year") or row["year"],
                "venue": ((loc.get("source") or {}).get("display_name")) or "",
                "volume": bib.get("volume") or "",
                "issue": bib.get("issue") or "",
                "pages": pages,
                "doi": row["doi"] or (data.get("doi") or "").replace("https://doi.org/", ""),
            }
        )
        time.sleep(0.15)
    (HERE / "included_studies_v2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    missing = [m["record_id"] for m in out if not m["authors"]]
    print(f"{len(out)} reports; no authors for {len(missing)}: {missing}")


if __name__ == "__main__":
    main()
