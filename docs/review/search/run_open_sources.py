"""Run the review's searches on the open sources (OpenAlex, PubMed, arXiv).

Usage::

    python docs/review/search/run_open_sources.py <output-directory> [source:search ...]

Writes one JSON-lines file per source and search (``openalex_C.jsonl`` ...), each record
with the source's identifier, DOI, title, year, type, venue, abstract and an open-access
link where the source gives one, and appends one row per search to ``search_log.csv`` in
the same directory: source, search, UTC time, the string as sent, limits, records
returned. The strings come from ``blocks_openalex.py`` (protocol section 6); nothing is
filtered here beyond the limits the protocol states.

Pure I/O against public APIs; no key, no personal identifier in any request.
"""

from __future__ import annotations

import csv
import datetime as dt
import http.client
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocks_openalex as blocks

AGENT = {"User-Agent": "systematic-review-search/1.0"}
SINCE = {"M2": 2017}
"""Search -> first publication year, where the protocol sets one."""


def fetch(url: str, tries: int = 6) -> bytes:
    """GET with patience: these APIs rate-limit anonymous clients."""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=AGENT), timeout=120
            ) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException) as error:
            last = error
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"{url[:120]}: {last}")


def now() -> str:
    """The current time, UTC, to the second."""
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(out: Path, row: list) -> None:
    """Append one row to the search log, writing its header first if the log is new."""
    path = out / "search_log.csv"
    new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        if new:
            writer.writerow(["source", "search", "run_utc", "string", "limits", "records"])
        writer.writerow(row)


def abstract_text(index: dict | None) -> str:
    """OpenAlex stores an abstract as word -> positions; put the words back in order."""
    if not index:
        return ""
    words = sorted((pos, word) for word, places in index.items() for pos in places)
    return " ".join(word for _, word in words)


def openalex(name: str, query: str, out: Path) -> int:
    """Run one search on OpenAlex (title and abstract); returns the number of records."""
    limits = "language:en" + (
        f",from_publication_date:{SINCE[name]}-01-01" if name in SINCE else ""
    )
    select = ("id,doi,title,publication_year,type,language,primary_location,open_access,"
              "best_oa_location,abstract_inverted_index,cited_by_count,authorships")  # fmt: skip
    base = ("https://api.openalex.org/works?filter="
            + urllib.parse.quote(f"title_and_abstract.search:{query},{limits}", safe=":,")
            + f"&per-page=200&select={select}")  # fmt: skip
    # Numbered pages, not a cursor: OpenAlex serves a cursor's second page only with an
    # API key tied to an email address, and no personal identifier is sent from here.
    # Numbered pages stop at 10,000 records, so a larger result is refused, not truncated.
    seen: set[str] = set()
    reported, page_no = None, 1
    with (out / f"openalex_{name}.jsonl").open("w", encoding="utf-8") as fh:
        while True:
            page = json.loads(fetch(f"{base}&sort=publication_date:desc&page={page_no}"))
            reported = page["meta"]["count"]
            if reported > 10_000:
                raise RuntimeError(f"{reported} records: over the 10,000 that pages can reach")
            for w in page["results"]:
                if w["id"] in seen:
                    continue
                seen.add(w["id"])
                source = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
                authors = [a["author"]["display_name"] for a in w.get("authorships", [])[:3]]
                fh.write(json.dumps({
                    "source": "openalex", "search": name, "id": w["id"].rsplit("/", 1)[1],
                    "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                    "title": w.get("title") or "", "year": w.get("publication_year"),
                    "type": w.get("type"), "venue": source, "authors": authors,
                    "abstract": abstract_text(w.get("abstract_inverted_index")),
                    "oa_url": (w.get("open_access") or {}).get("oa_url")
                    or (w.get("best_oa_location") or {}).get("pdf_url"),
                    "cited_by": w.get("cited_by_count"),
                }, ensure_ascii=False) + "\n")  # fmt: skip
            if not page["results"] or page_no * 200 >= reported:
                break
            page_no += 1
            time.sleep(0.2)
    n = len(seen)
    if n != reported:  # a record moved between pages while the search ran: say so
        log(out, ["OpenAlex", name, now(), "INCOMPLETE", f"{n} unique of {reported} reported", ""])
        raise RuntimeError(f"{n} unique records of {reported} reported")
    log(out, ["OpenAlex", name, now(), f"title_and_abstract.search:{query}", limits, n])
    return n


def translate(query: str, phrase: str, word: str) -> str:
    """Rewrite each search term of a block; brackets and AND / OR pass through.

    ``phrase`` and ``word`` are formats with one ``{}`` for a quoted phrase and a bare
    word: ``'"{}"[tiab]'`` and ``"{}[tiab]"`` for PubMed.
    """
    out = []
    for token in re.findall(r'"[^"]+"|[()]|[^\s()]+', query):
        if token in ("(", ")", "AND", "OR"):
            out.append(token)
        elif token.startswith('"'):
            out.append(phrase.format(token[1:-1]))
        else:
            out.append(word.format(token))
    return " ".join(out).replace("( ", "(").replace(" )", ")")


def tiab(query: str) -> str:
    """The OpenAlex form of a block as a PubMed title/abstract query."""
    return translate(query, '"{}"[tiab]', "{}[tiab]")


def pubmed(name: str, query: str, out: Path) -> int:
    """Run one search on PubMed (title and abstract); returns the number of records."""
    term = tiab(query) + " AND english[la]"
    if name in SINCE:
        term += f' AND ("{SINCE[name]}"[dp] : "3000"[dp])'
    eutils = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    ask = {"db": "pubmed", "term": term, "retmode": "json", "retmax": 9999}
    found = json.loads(fetch(eutils + "esearch.fcgi?" + urllib.parse.urlencode(ask)))
    result = found["esearchresult"]
    ids = result["idlist"]
    n = 0
    with (out / f"pubmed_{name}.jsonl").open("w", encoding="utf-8") as fh:
        for start in range(0, len(ids), 200):
            time.sleep(0.5)
            batch = {"db": "pubmed", "id": ",".join(ids[start : start + 200]), "retmode": "xml"}
            xml = fetch(eutils + "efetch.fcgi?" + urllib.parse.urlencode(batch))
            for article in ET.fromstring(xml).iter("PubmedArticle"):

                def text(path: str, node: ET.Element = article) -> str:
                    found = node.find(path)
                    return "".join(found.itertext()).strip() if found is not None else ""

                doi = next((i.text or "" for i in article.iter("ArticleId")
                            if i.get("IdType") == "doi"), "")  # fmt: skip
                parts = ["".join(a.itertext()).strip() for a in article.iter("AbstractText")]
                year = text(".//JournalIssue/PubDate/Year") or text(".//ArticleDate/Year")
                fh.write(json.dumps({
                    "source": "pubmed", "search": name, "id": text(".//PMID"),
                    "doi": doi.lower(), "title": text(".//ArticleTitle"),
                    "year": int(year) if year.isdigit() else None, "type": "article",
                    "venue": text(".//Journal/Title"),
                    "authors": [text("LastName", a) for a in list(article.iter("Author"))[:3]],
                    "abstract": " ".join(parts), "oa_url": None, "cited_by": None,
                }, ensure_ascii=False) + "\n")  # fmt: skip
                n += 1
    log(
        out, ["PubMed", name, now(), term, "english[la]", f"{n} (count reported {result['count']})"]
    )
    return n


def arxiv(name: str, query: str, out: Path) -> int:
    """Run one search on arXiv (all fields); returns the number of records."""
    term = translate(query, 'all:"{}"', "all:{}")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    n, start = 0, 0
    with (out / f"arxiv_{name}.jsonl").open("w", encoding="utf-8") as fh:
        while True:
            page = {"search_query": term, "start": start, "max_results": 200}
            url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(page)
            feed = ET.fromstring(fetch(url))
            entries = feed.findall("a:entry", ns)
            for e in entries:

                def text(tag: str, node: ET.Element = e) -> str:
                    found = node.find(tag, ns)
                    return " ".join((found.text or "").split()) if found is not None else ""

                year = int(text("a:published")[:4])
                if name in SINCE and year < SINCE[name]:
                    continue
                doi = e.find("{http://arxiv.org/schemas/atom}doi")
                fh.write(json.dumps({
                    "source": "arxiv", "search": name, "id": text("a:id").rsplit("/abs/", 1)[-1],
                    "doi": (doi.text or "").lower() if doi is not None else "",
                    "title": text("a:title"), "year": year, "type": "preprint", "venue": "arXiv",
                    "authors": [text("a:name", a) for a in e.findall("a:author", ns)[:3]],
                    "abstract": text("a:summary"), "oa_url": text("a:id"), "cited_by": None,
                }, ensure_ascii=False) + "\n")  # fmt: skip
                n += 1
            if len(entries) < 200:
                break
            start += 200
            time.sleep(3.5)
    log(out, ["arXiv", name, now(), term, "all fields", n])
    return n


def main(out: Path, only: tuple[str, ...] = ()) -> None:
    """Run every search on every source, logging each, a failure included.

    ``only`` restricts the run to named pairs such as ``pubmed:C``, to repeat a search
    that failed; the failed attempt stays in the log.
    """
    out.mkdir(parents=True, exist_ok=True)
    for name, query in blocks.queries().items():
        for run in (openalex, pubmed, arxiv):
            if only and f"{run.__name__}:{name}" not in only:
                continue
            try:
                print(run.__name__, name, run(name, query, out), flush=True)
            except Exception as error:  # a failed source is reported, never silently skipped
                log(out, [run.__name__, name, now(), "FAILED", str(error)[:300], ""])
                print(run.__name__, name, "FAILED", str(error)[:300], flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), tuple(sys.argv[2:]))
