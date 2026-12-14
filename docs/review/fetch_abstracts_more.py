"""Second sweep for abstracts of unread records that have none (review, amendment A10).

Usage: python fetch_abstracts_more.py <repo> <out-dir> [--elsevier]

Targets: (A) records of screening/stage2c/still_needed.csv with has_abstract != yes;
(B) citation-search records sent forward with has_abstract False.
Sources, in order, the first that answers being kept: Europe PMC, OpenAlex, Crossref,
Semantic Scholar, OpenAIRE, and the publisher's page (its citation_abstract or
description meta tags). With --elsevier, records with an Elsevier DOI still missing are
asked of the ScienceDirect article interface (the key is added by the network layer, not
by this script). That option was not used in the run of 14 December 2026: a single test
request was refused (HTTP 403, the key is not entitled to abstracts). Abstracts are
written outside the repository.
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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AGENT = {"User-Agent": "Mozilla/5.0 (systematic-review abstract retrieval)"}
ERRORS = (urllib.error.URLError, TimeoutError, http.client.HTTPException, ValueError, OSError)
MIN = 200  # characters; shorter texts are teasers, not abstracts


def get(url: str, accept: str = "application/json", tries: int = 3) -> bytes | None:
    """GET with a little patience."""
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers=AGENT | {"Accept": accept})
            with urllib.request.urlopen(request, timeout=60) as r:
                return r.read(3_000_000)
        except urllib.error.HTTPError as error:
            if error.code in (400, 401, 403, 404, 410):
                return None
            time.sleep(15 * (attempt + 1) if error.code == 429 else 4 * (attempt + 1))
        except ERRORS:
            time.sleep(4 * (attempt + 1))
    return None


def get_json(url: str) -> dict | list | None:
    """GET returning parsed JSON or None."""
    data = get(url)
    try:
        return json.loads(data) if data else None
    except ValueError:
        return None


def clean(text: str | None) -> str:
    """Strip markup and collapse whitespace."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"^(abstract|summary)[:.\s]+", "", text, flags=re.I)


def europepmc(doi: str) -> str:
    """Abstract from Europe PMC (PubMed and others)."""
    found = get_json(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core"
        "&pageSize=1&query=" + urllib.parse.quote(f'DOI:"{doi}"')
    )
    for hit in ((found or {}).get("resultList") or {}).get("result", []):
        if (hit.get("doi") or "").lower() == doi:
            return clean(hit.get("abstractText"))
    return ""


def inverted(index: dict | None) -> str:
    """Rebuild a text from OpenAlex's inverted index."""
    if not index:
        return ""
    words = sorted((pos, word) for word, places in index.items() for pos in places)
    return clean(" ".join(w for _, w in words))


def openalex(doi: str, work: str) -> str:
    """Abstract from OpenAlex, by work identifier or DOI."""
    key = work or ("https://doi.org/" + doi)
    found = get_json(
        "https://api.openalex.org/works/"
        + urllib.parse.quote(key, safe=":/")
        + "?select=abstract_inverted_index"
    )
    return inverted((found or {}).get("abstract_inverted_index"))


def crossref(doi: str) -> str:
    """Abstract deposited with Crossref."""
    found = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    return clean(((found or {}).get("message") or {}).get("abstract"))


def semantic_scholar(doi: str) -> str:
    """Abstract from Semantic Scholar."""
    found = get_json(
        "https://api.semanticscholar.org/graph/v1/paper/DOI:"
        + urllib.parse.quote(doi, safe="/")
        + "?fields=abstract"
    )
    return clean((found or {}).get("abstract")) if isinstance(found, dict) else ""


def walk(node: object) -> list[dict]:
    """Every dict inside a parsed JSON value."""
    out: list[dict] = []
    if isinstance(node, dict):
        out.append(node)
        for v in node.values():
            out += walk(v)
    elif isinstance(node, list):
        for v in node:
            out += walk(v)
    return out


def openaire(doi: str) -> str:
    """The longest description OpenAIRE holds for this DOI."""
    found = get_json(
        "https://api.openaire.eu/search/publications?format=json&size=2&doi="
        + urllib.parse.quote(doi, safe="/")
    )
    best = ""
    for node in walk(found):
        d = node.get("description")
        for item in d if isinstance(d, list) else [d]:
            text = clean(item.get("$") if isinstance(item, dict) else item)
            if len(text) > len(best):
                best = text
    return best


TAGS = ("citation_abstract", "dc.description", "DC.Description", "description", "og:description")


def page(doi: str) -> str:
    """Abstract from the publisher page's meta tags."""
    data = get("https://doi.org/" + urllib.parse.quote(doi, safe="/"), "text/html", tries=2)
    if not data:
        return ""
    text = data.decode("utf-8", "replace")
    best = ""
    for tag in TAGS:
        for pat in (
            rf'<meta[^>]+(?:name|property)=["\']{re.escape(tag)}["\'][^>]+content="([^"]+)"',
            rf'<meta[^>]+content="([^"]+)"[^>]+(?:name|property)=["\']{re.escape(tag)}["\']',
        ):
            for m in re.finditer(pat, text, flags=re.I):
                cand = clean(m.group(1))
                if len(cand) > len(best):
                    best = cand
    return best


def elsevier(doi: str) -> str:
    """Abstract from the ScienceDirect article interface (key added by the network layer)."""
    found = get_json(
        "https://api.elsevier.com/content/article/doi/"
        + urllib.parse.quote(doi, safe="/")
        + "?httpAccept=application/json&view=META_ABS"
    )
    core = ((found or {}).get("full-text-retrieval-response") or {}).get("coredata") or {}
    return clean(core.get("dc:description"))


def one(item: tuple[str, str, str, bool]) -> dict:
    """Try the sources in order for one record."""
    tid, doi, work, use_elsevier = item
    sources = []
    if doi:
        sources.append(("europepmc", lambda: europepmc(doi)))
    if doi or work:
        sources.append(("openalex", lambda: openalex(doi, work)))
    if doi:
        sources += [
            ("crossref", lambda: crossref(doi)),
            ("semantic_scholar", lambda: semantic_scholar(doi)),
            ("openaire", lambda: openaire(doi)),
            ("publisher_page", lambda: page(doi)),
        ]
        if use_elsevier and doi.startswith(("10.1016/", "10.3182/", "10.1006/", "10.1053/")):
            sources.append(("elsevier_api", lambda: elsevier(doi)))
    for name, fn in sources:
        try:
            text = fn()
        except Exception:  # one source failing must not stop the rest
            text = ""
        if len(text) >= MIN:
            return {"id": tid, "source": name, "abstract": text}
    return {"id": tid, "source": "", "abstract": ""}


def main(repo: Path, out: Path, use_elsevier: bool) -> None:
    """Build the targets, ask the sources, write abstracts_more.jsonl and a summary."""
    review = repo / "docs" / "review"
    with (review / "records" / "records.csv").open(encoding="utf-8") as fh:
        rec = {r["record_id"]: r for r in csv.DictReader(fh)}
    done: dict[str, dict] = {}
    path = out / "abstracts_more.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["abstract"]:
                done[row["id"]] = row
    items, sets = [], {}
    with (review / "screening" / "stage2c" / "still_needed.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            row = rec[r["record_id"]]
            if row["has_abstract"] != "yes":
                work = ""
                for part in row["sources"].split(";"):
                    name, _, ident = part.partition(":")
                    if name == "openalex":
                        work = ident
                sets[r["record_id"]] = "A"
                items.append((r["record_id"], r["doi"].lower(), work, use_elsevier))
    with (review / "citation" / "candidates.csv").open(encoding="utf-8") as fh:
        cand = {r["cand_id"]: r for r in csv.DictReader(fh)}
    with (review / "citation" / "decisions.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["decision"] == "forward" and cand[r["cand_id"]]["has_abstract"] != "True":
                sets[r["cand_id"]] = "B"
                items.append((r["cand_id"], r["doi"].lower(), r["cand_id"], use_elsevier))
    todo = [i for i in items if i[0] not in done]
    print(len(items), "targets;", len(done), "already found;", len(todo), "to ask", flush=True)
    results = list(done.values())
    with ThreadPoolExecutor(max_workers=6) as pool:
        for n, row in enumerate(pool.map(one, todo), 1):
            results.append(row)
            if n % 100 == 0:
                print(n, "asked,", sum(bool(r["abstract"]) for r in results), "found", flush=True)
    for r in results:
        r["set"] = sets.get(r["id"], "")
    path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results), encoding="utf-8"
    )
    for s in ("A", "B"):
        sub = [r for r in results if r["set"] == s]
        by: dict[str, int] = {}
        for r in sub:
            if r["abstract"]:
                by[r["source"]] = by.get(r["source"], 0) + 1
        print(s, sum(bool(r["abstract"]) for r in sub), "of", len(sub), by, flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--elsevier" in sys.argv)
