"""Find and download open-access full texts for the records that need one (protocol 9).

Usage::

    python docs/review/fulltext/fetch_fulltexts.py <files-directory> [record-list.csv ...]

The records are those whose stage 1 decision is include or unclear
(``screening/stage1/decisions.csv``, and ``screening/stage1b/decisions.csv`` if present),
plus any further ``record_id`` lists given (the audit sample). For each, candidate links
are gathered from OpenAlex (every location with a PDF link, best first), Semantic Scholar
(``openAccessPdf``), Europe PMC (the full-text XML of a PubMed Central copy) and arXiv,
and tried in that order until one returns a PDF (checked by its first bytes) or an XML
article. Files are saved as ``<record_id>.pdf`` or ``.xml`` in the files directory, which
is outside the repository (publishers' terms; protocol 14). The outcome for every record,
the source and link used or the reason none worked, goes to ``retrieval.csv`` beside this
file. A record already on disk is not fetched again, so the script can be rerun.

No key and no personal identifier is sent. No access control is circumvented: a link that
answers with a login page, a challenge or an error is recorded as such and the next is
tried.
"""

from __future__ import annotations

import csv
import http.client
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
AGENT = {"User-Agent": "Mozilla/5.0 (systematic-review full-text retrieval)"}
CAP = 60 * 1024 * 1024


def call_json(url: str, body: bytes | None = None) -> dict | list | None:
    """GET or POST returning JSON, with patience; ``None`` if the service will not answer."""
    headers = dict(AGENT) | ({"Content-Type": "application/json"} if body else {})
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(request, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as error:
            if error.code in (400, 404):
                return None
            time.sleep(20 * (attempt + 1) if error.code == 429 else 5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException, ValueError):
            time.sleep(5 * (attempt + 1))
    return None


def targets(extra: list[Path]) -> dict[str, dict[str, str]]:
    """Record identifier -> its row of ``records.csv``, for every record that needs a text."""
    wanted: set[str] = set()
    for name in ("stage1", "stage1b"):
        path = REVIEW / "screening" / name / "decisions.csv"
        if path.exists():
            with path.open(encoding="utf-8", newline="") as fh:
                wanted |= {r["record_id"] for r in csv.DictReader(fh) if r["decision"] != "exclude"}
    for path in extra:
        with path.open(encoding="utf-8", newline="") as fh:
            wanted |= {r["record_id"] for r in csv.DictReader(fh)}
    with (REVIEW / "records" / "records.csv").open(encoding="utf-8", newline="") as fh:
        return {r["record_id"]: r for r in csv.DictReader(fh) if r["record_id"] in wanted}


def source_id(row: dict[str, str], source: str) -> str:
    """The record's identifier at one source, or an empty string."""
    for part in row["sources"].split(";"):
        name, _, ident = part.partition(":")
        if name == source:
            return ident
    return ""


def openalex_links(rows: dict[str, dict[str, str]]) -> dict[str, list[str]]:
    """Record -> PDF links OpenAlex knows, best location first."""
    by_work = {source_id(r, "openalex"): rid for rid, r in rows.items() if source_id(r, "openalex")}
    links: dict[str, list[str]] = {}
    works = sorted(by_work)
    for start in range(0, len(works), 50):
        ids = "|".join(works[start : start + 50])
        url = ("https://api.openalex.org/works?per-page=50&select=id,best_oa_location,locations"
               "&filter=openalex_id:" + urllib.parse.quote(ids, safe="|"))  # fmt: skip
        for w in (call_json(url) or {}).get("results", []):
            rid = by_work.get(w["id"].rsplit("/", 1)[1])
            found = []
            for loc in [w.get("best_oa_location") or {}] + (w.get("locations") or []):
                for key in ("pdf_url", "landing_page_url"):
                    link = (loc or {}).get(key)
                    if link and (key == "pdf_url" or loc.get("is_oa")) and link not in found:
                        found.append(link)
            if rid:
                links[rid] = found
        time.sleep(0.2)
    return links


def semantic_scholar_links(rows: dict[str, dict[str, str]]) -> dict[str, list[str]]:
    """Record -> the open-access PDF link Semantic Scholar knows."""
    by_doi = {r["doi"]: rid for rid, r in rows.items() if r["doi"]}
    dois, links = sorted(by_doi), {}
    url = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf"
    for start in range(0, len(dois), 400):
        batch = dois[start : start + 400]
        answer = call_json(url, json.dumps({"ids": [f"DOI:{d}" for d in batch]}).encode())
        for doi, paper in zip(batch, answer or [], strict=False):
            link = ((paper or {}).get("openAccessPdf") or {}).get("url")
            if link:
                links[by_doi[doi]] = [link]
        time.sleep(4)
    return links


def europepmc_link(row: dict[str, str]) -> list[str]:
    """The Europe PMC full-text XML of the record's PubMed Central copy, if there is one."""
    query = f'DOI:"{row["doi"]}"' if row["doi"] else ""
    pmid = source_id(row, "pubmed")
    if pmid:
        query = f"EXT_ID:{pmid} AND SRC:MED"
    if not query:
        return []
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=lite&query="
           + urllib.parse.quote(query))  # fmt: skip
    for hit in ((call_json(url) or {}).get("resultList") or {}).get("result", [])[:1]:
        if hit.get("pmcid") and hit.get("inEPMC") == "Y":
            return [f"https://www.ebi.ac.uk/europepmc/webservices/rest/{hit['pmcid']}/fullTextXML"]
    return []


def download(url: str, base: Path) -> tuple[str, str]:
    """Fetch one link; returns (outcome, detail). The file is kept only if it is an article."""
    try:
        request = urllib.request.Request(url, headers=AGENT | {"Accept": "application/pdf,*/*"})
        with urllib.request.urlopen(request, timeout=120) as r:
            data = r.read(CAP + 1)
    except urllib.error.HTTPError as error:
        return "refused", f"HTTP {error.code}"
    except (urllib.error.URLError, TimeoutError, http.client.HTTPException, ValueError) as error:
        return "failed", type(error).__name__
    if len(data) > CAP:
        return "failed", "larger than the cap"
    if data[:5] == b"%PDF-":
        base.with_suffix(".pdf").write_bytes(data)
        return "pdf", ""
    if b"<article" in data[:4000] and b"<body" in data:
        base.with_suffix(".xml").write_bytes(data)
        return "xml", ""
    return "not an article", "an HTML page or other content"


def retrieve(item: tuple[str, list[str], Path]) -> list[str]:
    """Try a record's links in order; returns its row of ``retrieval.csv``."""
    rid, links, folder = item
    for suffix in (".pdf", ".xml"):
        if (folder / f"{rid}{suffix}").exists():
            return [rid, "on disk", "", "", suffix[1:]]
    tried = []
    for source, url in links:
        outcome, detail = download(url, folder / rid)
        if outcome in ("pdf", "xml"):
            return [rid, "retrieved", source, url, outcome]
        tried.append(f"{source}: {outcome} {detail}".strip())
        time.sleep(0.5)
    return [rid, "not retrieved", "", "", "; ".join(tried)[:400] or "no open link known"]


def main(folder: Path, extra: list[Path]) -> None:
    """Gather links from every source, download, and write ``retrieval.csv``."""
    folder.mkdir(parents=True, exist_ok=True)
    rows = targets(extra)
    print(f"{len(rows)} records need a full text", flush=True)
    oa, s2 = openalex_links(rows), semantic_scholar_links(rows)
    print(f"links: OpenAlex {len(oa)}, Semantic Scholar {len(s2)}", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        epmc = dict(
            zip(
                sorted(rows), pool.map(europepmc_link, [rows[r] for r in sorted(rows)]), strict=True
            )
        )
    print(f"links: Europe PMC {sum(bool(v) for v in epmc.values())}", flush=True)
    items = []
    for rid, row in sorted(rows.items()):
        links = [("openalex", u) for u in oa.get(rid, [])]
        seen = {u for _, u in links}
        links += [("semantic_scholar", u) for u in s2.get(rid, []) if u not in seen]
        links += [("europepmc", u) for u in epmc[rid]]
        arxiv = source_id(row, "arxiv")
        if arxiv:
            links.append(("arxiv", f"https://arxiv.org/pdf/{arxiv}"))
        items.append((rid, links, folder))
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(retrieve, items))
    with (HERE / "retrieval.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["record_id", "status", "source", "url", "detail"])
        writer.writerows(sorted(results))
    got = sum(r[1] in ("retrieved", "on disk") for r in results)
    print(f"{got} of {len(results)} full texts in hand", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]])
