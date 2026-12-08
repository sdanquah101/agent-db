"""Merge the search results of every source into one table of records, without duplicates.

Usage::

    python docs/review/merge_records.py <directory-of-search-results> <abstracts-out.jsonl>

Reads every ``*.jsonl`` file the search scripts wrote and writes
``docs/review/records/records.csv`` (one row per record: identifier, DOI, title, year,
venue, type, which sources and which searches found it, whether an abstract is in hand)
and ``docs/review/records/near_duplicates.csv`` (pairs that look like the same work but
were **not** merged, for a decision by hand). Abstracts go to the second argument, outside
the repository: publishers' abstracts are not redistributed (protocol, section 7.1).

Rules (protocol, section 7.2):

* Two records with the same DOI are one record.
* A record without a DOI is merged with another when their normalised titles are equal
  and their years differ by at most one.
* Records with **different** DOIs and the same normalised title are left apart and
  listed as near duplicates: a preprint and its article, a conference paper and its
  journal version, or two different works with one title.
* A record's identifier is derived from its DOI, or from its title and year when it has
  none, so it does not change when the searches are run again.
* Records whose source says they are not a research report at all (data set, software,
  erratum, peer review, front matter, reference entry, study registration) are marked
  ``not_a_report`` and are not screened (criterion I4).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

RECORDS = Path(__file__).resolve().parent / "records"
NOT_A_REPORT = {"dataset", "software", "erratum", "peer-review", "paratext", "reference-entry",
                "study-registration", "retraction", "supplementary-materials"}  # fmt: skip
"""OpenAlex types that are never a primary research report (criterion I4)."""
COLUMNS = ("record_id", "doi", "title", "year", "venue", "type", "sources", "searches",
           "has_abstract", "not_a_report")  # fmt: skip


def norm_doi(doi: str | None) -> str:
    """A DOI as a bare lower-case string: no resolver prefix, no surrounding space."""
    doi = (doi or "").strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi)


def norm_title(title: str | None) -> str:
    """A title reduced to its letters and digits, lower case, accents and markup removed."""
    text = re.sub(r"<[^>]+>", " ", title or "")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


@dataclass
class Record:
    """One work, as merged from every source that returned it."""

    doi: str
    title: str
    year: int | None
    venue: str
    type: str
    sources: dict[str, str] = field(default_factory=dict)
    searches: set[str] = field(default_factory=set)
    abstract: str = ""

    @property
    def record_id(self) -> str:
        """Stable identifier: from the DOI, or from title and year when there is none."""
        key = self.doi or f"{norm_title(self.title)}|{self.year}"
        return "R" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]

    def absorb(self, raw: dict) -> None:
        """Add one source's copy of this work."""
        self.sources.setdefault(raw["source"], str(raw["id"]))
        self.searches.add(raw["search"])
        if len(raw.get("abstract") or "") > len(self.abstract):
            self.abstract = raw["abstract"]
        self.doi = self.doi or norm_doi(raw.get("doi"))
        self.year = self.year or raw.get("year")
        self.venue = self.venue or (raw.get("venue") or "")
        if raw["source"] == "openalex" or not self.type:
            self.type = (raw.get("type") or self.type).lower().replace(" ", "-")


def merge(raws: list[dict]) -> tuple[list[Record], list[tuple[Record, Record]]]:
    """Merge source records into works; also return the near duplicates left apart."""
    by_doi: dict[str, Record] = {}
    by_title: dict[str, list[Record]] = defaultdict(list)
    # records with a DOI first, so that a DOI-less copy can find its work by title
    for raw in sorted(raws, key=lambda r: (not norm_doi(r.get("doi")), r["source"], str(r["id"]))):
        doi, title = norm_doi(raw.get("doi")), norm_title(raw.get("title"))
        record = by_doi.get(doi) if doi else None
        if record is None and not doi and title:
            near = [r for r in by_title[title]
                    if r.year is None or raw.get("year") is None
                    or abs(r.year - raw["year"]) <= 1]  # fmt: skip
            record = near[0] if near else None
        if record is None and doi and title:
            # a work first seen without a DOI, now found with one
            bare = [r for r in by_title[title] if not r.doi
                    and (r.year is None or raw.get("year") is None
                         or abs(r.year - raw["year"]) <= 1)]  # fmt: skip
            record = bare[0] if bare else None
        if record is None:
            record = Record(
                doi, raw.get("title") or "", raw.get("year"), raw.get("venue") or "", ""
            )
            if title:
                by_title[title].append(record)
        record.absorb(raw)
        if record.doi:
            by_doi[record.doi] = record
    records = sorted({id(r): r for rs in by_title.values() for r in rs}.values(),
                     key=lambda r: r.record_id)  # fmt: skip
    untitled = [r for r in by_doi.values() if not norm_title(r.title)]
    records = sorted(records + untitled, key=lambda r: r.record_id)
    near_duplicates = [
        (a, b)
        for same in by_title.values()
        for i, a in enumerate(same)
        for b in same[i + 1 :]
        if a.doi and b.doi and a.doi != b.doi
    ]
    return records, near_duplicates


def load(folder: Path) -> list[dict]:
    """Every record of every ``*.jsonl`` file in a folder of search results."""
    raws = []
    for path in sorted(folder.glob("*.jsonl")):
        with path.open(encoding="utf-8") as fh:
            raws += [json.loads(line) for line in fh if line.strip()]
    return raws


def write(records: list[Record], near: list[tuple[Record, Record]], abstracts: Path) -> None:
    """Write the committed tables and the abstracts file kept outside the repository."""
    RECORDS.mkdir(exist_ok=True)
    with (RECORDS / "records.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(COLUMNS)
        for r in records:
            writer.writerow([
                r.record_id, r.doi, " ".join(r.title.split()), r.year or "", r.venue, r.type,
                ";".join(f"{s}:{i}" for s, i in sorted(r.sources.items())),
                ";".join(sorted(r.searches)), "yes" if r.abstract else "no",
                "yes" if r.type in NOT_A_REPORT else "no",
            ])  # fmt: skip
    with (RECORDS / "near_duplicates.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["record_a", "doi_a", "year_a", "record_b", "doi_b", "year_b", "title"])
        for a, b in sorted(near, key=lambda p: (p[0].record_id, p[1].record_id)):
            writer.writerow([a.record_id, a.doi, a.year or "", b.record_id, b.doi, b.year or "",
                             " ".join(a.title.split())])  # fmt: skip
    with abstracts.open("w", encoding="utf-8") as fh:
        for r in records:
            if r.abstract:
                fh.write(json.dumps({"record_id": r.record_id, "abstract": r.abstract},
                                    ensure_ascii=False) + "\n")  # fmt: skip


if __name__ == "__main__":
    merged, near_pairs = merge(load(Path(sys.argv[1])))
    write(merged, near_pairs, Path(sys.argv[2]))
    print(f"{len(merged)} records, {len(near_pairs)} near-duplicate pairs left apart")
