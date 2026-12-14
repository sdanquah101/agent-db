"""Prepare the third round of full-text screening: the copies found by the second sweep.

Usage::

    python docs/review/screening/stage2d_prepare.py <work>

``<work>`` is a folder outside the repository that holds ``retrieval_more.csv`` (the table
written by the second retrieval sweep) and ``files/`` (the copies it downloaded). No full
text is committed: the texts are written to ``<work>/s2d/text`` and the batches, which name
those text files, to ``<work>/s2d/batches``. The repository receives only
``stage2d/index.csv`` (which paper is in which batch, its arm and its group).

A paper is screened when a copy is in hand and the record is still in the review: on the
list of reports still needed after amendment A10 (database records, the audit sample
included) or a citation-search record that A10 did not exclude. A copy with no extractable
text is listed in ``stage2d/not_screened.csv`` and stays on the list of reports to obtain.
Papers are put in a fixed pseudo-random order (SHA-1 of a seed and the identifier) so that
audit records are mixed in and not marked, as in the first round (amendment A7).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
SEED = "ad-review-2026-12-14-stage2d"
LIMIT = 100_000
BATCH = 6
MIN_CHARS = 2_000


def rows(path: Path) -> list[dict[str, str]]:
    """The rows of a CSV file."""
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def text_of(path: Path) -> str:
    """Plain text of a downloaded copy (PDF through pdftotext, XML with the tags removed)."""
    if path.suffix == ".pdf":
        done = subprocess.run(
            ["pdftotext", "-enc", "UTF-8", str(path), "-"],
            capture_output=True,
            timeout=300,
            check=False,
        )
        return done.stdout.decode("utf-8", "replace")
    raw = path.read_text(encoding="utf-8", errors="replace")
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", raw))


def cut(text: str) -> str:
    """The text, cut at LIMIT characters with the cut marked."""
    if len(text) <= LIMIT:
        return text
    return (
        text[:LIMIT]
        + f"\n\n[TEXT CUT HERE: the full text is {len(text):,} characters; "
        + f"only the first {LIMIT:,} are given.]\n"
    )


def main(work: Path) -> None:
    """Write the texts, the batches and ``stage2d/index.csv``."""
    out = HERE / "stage2d"
    out.mkdir(exist_ok=True)
    for name in ("text", "batches"):
        (work / "s2d" / name).mkdir(parents=True, exist_ok=True)
    a10 = {r["record_id"]: r["decision"] for r in rows(HERE / "stage1c" / "decisions.csv")}
    needed = {r["record_id"]: r for r in rows(HERE / "stage1c" / "still_needed_after_a10.csv")}
    cited = {r["cand_id"]: r for r in rows(REVIEW / "citation" / "candidates.csv")}
    audit_abstract = {r["record_id"] for r in rows(HERE / "stage1" / "audit_sample.csv")}
    audit_title = {r["record_id"] for r in rows(HERE / "stage1b" / "audit_sample.csv")}
    papers, skipped = [], []
    for r in rows(work / "retrieval_more.csv"):
        rid = r["id"]
        if r["status"] not in ("retrieved", "on disk"):
            continue
        if r["set"] == "A":
            if rid not in needed:
                continue
            rec = needed[rid]
            group = (
                "audit_abstract"
                if rid in audit_abstract
                else "audit_title"
                if rid in audit_title
                else "forward"
            )
            paper = {"record_id": rid, "arm": rec["arm"], "title": rec["title"],
                     "year": rec["year"], "venue": rec["venue"], "doi": rec["doi"]}  # fmt: skip
        else:
            if a10.get(rid) == "exclude":
                continue
            rec, group = cited[rid], "citation"
            paper = {"record_id": rid, "arm": "core", "title": rec["title"],
                     "year": rec["year"], "venue": "", "doi": rec["doi"]}  # fmt: skip
        found = sorted((work / "files").glob(rid + ".*"))
        text = text_of(found[0]) if found else ""
        if len(text.strip()) < MIN_CHARS:
            skipped.append([rid, r["set"], group, len(text.strip())])
            continue
        target = work / "s2d" / "text" / (rid + ".txt")
        target.write_text(cut(text), encoding="utf-8")
        papers.append((paper | {"text_file": str(target)}, r["set"], group, len(text)))
    papers.sort(key=lambda p: hashlib.sha1((SEED + p[0]["record_id"]).encode()).hexdigest())
    index = []
    for start in range(0, len(papers), BATCH):
        name = f"d{start // BATCH + 1:02d}"
        part = papers[start : start + BATCH]
        (work / "s2d" / "batches" / (name + ".json")).write_text(
            json.dumps([p[0] for p in part], ensure_ascii=False, indent=1), encoding="utf-8"
        )
        index += [[name, p[0]["record_id"], p[1], p[0]["arm"], p[2], p[3]] for p in part]
    with (out / "index.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["batch", "record_id", "set", "arm", "group", "characters"])
        writer.writerows(index)
    with (out / "not_screened.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["record_id", "set", "group", "characters"])
        writer.writerows(skipped)
    print(f"{len(papers)} papers in {len({i[0] for i in index})} batches; {len(skipped)} unusable")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
