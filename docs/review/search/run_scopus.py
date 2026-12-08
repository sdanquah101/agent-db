"""Run the review's searches on Scopus through the Scopus Search API.

Usage::

    python docs/review/search/run_scopus.py <output-directory> [search ...]

The strings are read from ``README.md`` in this directory, which is the protocol's
appendix, so what is sent is what the protocol states. Search C is longer than the
service accepts in one request and is sent as three searches, A AND B1, A AND B2 and
A AND B3, whose union is search C (protocol amendment A2); before anything is sent the
script checks that the three parts, joined, are the written-out string of the appendix.

What comes back is the service's standard view: identifier, DOI, title, source, date and
document type. It carries no abstract and no keywords; those are taken from the open
sources by DOI when the records are merged. At this key's service level a request
returns 25 records and a search at most 5,000; a larger result is refused here, never
truncated.

The API key is not in this file and is never printed. It is added to the request by the
environment (a network secret for ``api.elsevier.com``) or, failing that, read from the
variable ``ELSEVIER_API_KEY``.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_open_sources import log, now

README = Path(__file__).resolve().parent / "README.md"
API = "https://api.elsevier.com/content/search/scopus"
LIMIT = 5000
PAGE = 25
TAIL = "AND LANGUAGE ( english ) AND ( DOCTYPE ( ar ) OR DOCTYPE ( cp ) OR DOCTYPE ( re ) )"


def squeeze(text: str) -> str:
    """Collapse every run of white space to one space."""
    return " ".join(text.split())


def strings(readme: str) -> dict[str, str]:
    """Search name -> Scopus string, from the appendix; C as its three parts."""
    block = {
        name: squeeze(re.search(rf"\*\*{name} — .*?```\n(.*?)```", readme, re.S).group(1))
        for name in ("A", "B1", "B2", "B3")
    }

    def core(task: str) -> str:
        a = block["A"]
        return (f"( TITLE-ABS ( {a} ) OR AUTHKEY ( {a} ) ) "
                f"AND ( TITLE-ABS ( {task} ) OR AUTHKEY ( {task} ) ) {TAIL}")  # fmt: skip

    written = squeeze(re.search(r"ready to paste:\n\n```\n(.*?)```", readme, re.S).group(1))
    if core(" OR ".join(block[b] for b in ("B1", "B2", "B3"))) != written:
        raise ValueError("the concept blocks do not rebuild the written-out search C")
    out = {f"C-{b}": core(block[b]) for b in ("B1", "B2", "B3")}
    for name in ("M1", "M2", "M3"):
        out[name] = squeeze(re.search(rf"Search {name}:\n\n```\n(.*?)```", readme, re.S).group(1))
    return out


def get(params: dict) -> dict:
    """One request, with patience for the service's rate limit."""
    headers = {"Accept": "application/json"}
    if os.environ.get("ELSEVIER_API_KEY"):
        headers["X-ELS-APIKey"] = os.environ["ELSEVIER_API_KEY"]
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=headers), timeout=120
            ) as r:
                return json.load(r)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"HTTP {error.code}: {error.read().decode()[:200]}") from error
            last: Exception = error
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException) as error:
            last = error
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"no answer from the service: {last}")


def search(name: str, query: str, out: Path) -> int:
    """Run one search; returns the number of records written."""
    seen: set[str] = set()
    start, total = 0, None
    with (out / f"scopus_{name}.jsonl").open("w", encoding="utf-8") as fh:
        while total is None or start < total:
            results = get({"query": query, "count": PAGE, "start": start})["search-results"]
            total = int(results["opensearch:totalResults"])
            if total > LIMIT:
                raise RuntimeError(f"{total} records: over the {LIMIT} the service returns")
            entries = [e for e in results.get("entry", []) if "eid" in e]
            if not entries:
                break
            for e in entries:
                if e["eid"] in seen:
                    continue
                seen.add(e["eid"])
                fh.write(json.dumps({
                    "source": "scopus", "search": name.split("-")[0], "id": e["eid"],
                    "doi": (e.get("prism:doi") or "").lower(), "title": e.get("dc:title") or "",
                    "year": int(e["prism:coverDate"][:4]) if e.get("prism:coverDate") else None,
                    "type": e.get("subtypeDescription"), "venue": e.get("prism:publicationName"),
                    "authors": [e["dc:creator"]] if e.get("dc:creator") else [],
                    "abstract": "", "oa_url": None,
                    "cited_by": int(e["citedby-count"]) if e.get("citedby-count") else None,
                }, ensure_ascii=False) + "\n")  # fmt: skip
            start += len(results.get("entry", []))
            time.sleep(0.4)
    n = len(seen)
    if n != total:
        log(out, ["Scopus", name, now(), "INCOMPLETE", f"{n} unique of {total} reported", ""])
        raise RuntimeError(f"{n} unique records of {total} reported")
    log(out, ["Scopus", name, now(), query, "API standard view, 25 records a request", n])
    return n


def main(out: Path, only: tuple[str, ...] = ()) -> None:
    """Run every Scopus search, logging each, a failure included.

    ``only`` names the searches to run (for example ``C-B2``), to repeat one that
    failed; the failed attempt stays in the log.
    """
    out.mkdir(parents=True, exist_ok=True)
    for name, query in strings(README.read_text(encoding="utf-8")).items():
        if only and name not in only:
            continue
        try:
            print("scopus", name, search(name, query, out), flush=True)
        except Exception as error:  # a failed search is reported, never silently skipped
            log(out, ["Scopus", name, now(), "FAILED", str(error)[:300], ""])
            print("scopus", name, "FAILED", str(error)[:300], flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), tuple(sys.argv[2:]))
