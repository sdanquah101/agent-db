"""Fill in abstracts that no search source supplied, from Crossref and Semantic Scholar.

Usage::

    python docs/review/fetch_abstracts.py <abstracts.jsonl>

For every record of ``records/records.csv`` that has a DOI and no abstract in the given
file, asks Semantic Scholar (in batches, by DOI) and then Crossref (one DOI at a time)
and appends what they return to the file, with the source named. The abstracts file
lives outside the repository (protocol, section 7.1); ``records/records.csv`` is then
rewritten by ``merge_records.py``'s column ``has_abstract`` being updated here.

No key and no personal identifier is sent. Both services limit anonymous clients, so the
script is slow on purpose and can be run again: it only asks for what is still missing.
"""

from __future__ import annotations

import csv
import html
import http.client
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RECORDS = Path(__file__).resolve().parent / "records" / "records.csv"
AGENT = {"User-Agent": "systematic-review-search/1.0"}


def call(url: str, body: bytes | None = None, tries: int = 5) -> dict | None:
    """One request; ``None`` when the service says there is nothing or will not answer."""
    headers = dict(AGENT) | ({"Content-Type": "application/json"} if body else {})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers),
                                        timeout=90) as r:  # fmt: skip
                return json.load(r)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            wait = 20 * (attempt + 1) if error.code == 429 else 5 * (attempt + 1)
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException, ValueError):
            wait = 5 * (attempt + 1)
        time.sleep(wait)
    return None


def clean(text: str | None) -> str:
    """An abstract as plain text: markup and a leading 'Abstract' label removed."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    return re.sub(r"^\s*abstract[:.]?\s*", "", " ".join(text.split()), flags=re.I)


def semantic_scholar(dois: list[str]) -> dict[str, str]:
    """DOI -> abstract, for the DOIs Semantic Scholar holds an abstract for."""
    found: dict[str, str] = {}
    url = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=externalIds,abstract"
    for start in range(0, len(dois), 400):
        batch = dois[start : start + 400]
        answer = call(url, json.dumps({"ids": [f"DOI:{d}" for d in batch]}).encode())
        for doi, paper in zip(batch, answer or [], strict=False):
            if paper and clean(paper.get("abstract")):
                found[doi] = clean(paper["abstract"])
        time.sleep(4)
    return found


def crossref(doi: str) -> str:
    """The abstract Crossref holds for a DOI, or an empty string."""
    answer = call("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"), tries=2)
    return clean((answer or {}).get("message", {}).get("abstract"))


def main(abstracts: Path) -> None:
    """Fetch what is missing, append it, and update ``has_abstract`` in the records table."""
    have = set()
    if abstracts.exists():
        with abstracts.open(encoding="utf-8") as fh:
            have = {json.loads(line)["record_id"] for line in fh if line.strip()}
    with RECORDS.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    todo = {r["doi"]: r["record_id"] for r in rows
            if r["doi"] and r["record_id"] not in have and r["not_a_report"] == "no"}  # fmt: skip
    print(f"{len(todo)} records with a DOI and no abstract", flush=True)
    got: dict[str, tuple[str, str]] = {}
    for doi, text in semantic_scholar(sorted(todo)).items():
        got[todo[doi]] = ("semantic_scholar", text)
    print(f"Semantic Scholar: {len(got)}", flush=True)
    for n, (doi, record_id) in enumerate(sorted(todo.items())):
        if record_id in got:
            continue
        text = crossref(doi)
        if text:
            got[record_id] = ("crossref", text)
        if n % 200 == 0:
            print(f"Crossref: at {n} of {len(todo)}, {len(got)} found so far", flush=True)
        time.sleep(0.05)
    with abstracts.open("a", encoding="utf-8") as fh:
        for record_id, (source, text) in sorted(got.items()):
            fh.write(json.dumps({"record_id": record_id, "abstract": text, "from": source},
                                ensure_ascii=False) + "\n")  # fmt: skip
    for r in rows:
        if r["record_id"] in got:
            r["has_abstract"] = "yes"
    with RECORDS.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    by = {s: sum(1 for v in got.values() if v[0] == s) for s in ("semantic_scholar", "crossref")}
    print(f"added {len(got)} abstracts: {by}; still without: "
          f"{sum(r['has_abstract'] == 'no' for r in rows)}", flush=True)  # fmt: skip


if __name__ == "__main__":
    main(Path(sys.argv[1]))
