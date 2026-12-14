"""Second sweep for open full texts of the records still unread (review, round 2 retrieval).

Usage: python docs/review/fulltext/fetch_fulltexts_more.py <repo> <out-dir>

Targets: (A) the records of screening/stage2c/still_needed.csv; (B) the citation-search
records sent forward (citation/decisions.csv) that were not read in round 1.
Sources tried, in order, for each DOI: OpenAlex locations (again, and for B the first
time for most), Semantic Scholar, Europe PMC, Crossref full-text links, OpenAIRE open
instances, HAL, and the publisher page's own ``citation_pdf_url``. A link is kept only if
it answers with a PDF or an article XML; a login page, a challenge or an error is recorded
and the next link is tried. No key and no personal identifier is sent.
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

AGENT = {"User-Agent": "Mozilla/5.0 (systematic-review full-text retrieval)"}
CAP = 60 * 1024 * 1024
ERRORS = (urllib.error.URLError, TimeoutError, http.client.HTTPException, ValueError, OSError)


def get(url: str, accept: str = "*/*", timeout: int = 60, tries: int = 3) -> bytes | None:
    """GET with a little patience; None when the service will not answer."""
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers=AGENT | {"Accept": accept})
            with urllib.request.urlopen(request, timeout=timeout) as r:
                return r.read(CAP + 1)
        except urllib.error.HTTPError as error:
            if error.code in (400, 401, 403, 404, 410):
                return None
            time.sleep(15 * (attempt + 1) if error.code == 429 else 4 * (attempt + 1))
        except ERRORS:
            time.sleep(4 * (attempt + 1))
    return None


def get_json(url: str) -> dict | list | None:
    """GET returning parsed JSON or None."""
    data = get(url, "application/json")
    if not data:
        return None
    try:
        return json.loads(data)
    except ValueError:
        return None


def openalex(dois: dict[str, str], works: dict[str, str]) -> dict[str, list[str]]:
    """Target id -> open links OpenAlex lists (PDF links first, then open landing pages)."""
    out: dict[str, list[str]] = {}

    def batch(field: str, key_of: dict[str, str]) -> None:
        keys = sorted(key_of)
        for i in range(0, len(keys), 40):
            part = keys[i : i + 40]
            url = (
                "https://api.openalex.org/works?per-page=50&select=id,doi,best_oa_location,"
                f"locations&filter={field}:" + urllib.parse.quote("|".join(part), safe="|")
            )
            found = get_json(url) or {}
            for work in found.get("results", []):
                doi = (work.get("doi") or "").replace("https://doi.org/", "").lower()
                wid = (work.get("id") or "").rsplit("/", 1)[-1]
                tid = key_of.get(wid) or key_of.get(doi)
                if not tid:
                    continue
                locs = [work.get("best_oa_location") or {}] + (work.get("locations") or [])
                pdfs = [x.get("pdf_url") for x in locs if x and x.get("pdf_url")]
                pages = [
                    x.get("landing_page_url")
                    for x in locs
                    if x and x.get("is_oa") and x.get("landing_page_url")
                ]
                out[tid] = list(dict.fromkeys(pdfs + pages))
            time.sleep(0.3)

    batch("openalex_id", works)
    batch("doi", dois)
    return out


def semantic_scholar(dois: dict[str, str]) -> dict[str, list[str]]:
    """Target id -> the open PDF Semantic Scholar lists."""
    out: dict[str, list[str]] = {}
    keys = sorted(dois)
    for i in range(0, len(keys), 400):
        part = keys[i : i + 400]
        body = json.dumps({"ids": ["DOI:" + d for d in part]}).encode()
        url = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf"
        found = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    url, data=body, headers=AGENT | {"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=90) as r:
                    found = json.load(r)
                break
            except ERRORS:
                time.sleep(20 * (attempt + 1))
        for doi, paper in zip(part, found or [], strict=False):
            link = ((paper or {}).get("openAccessPdf") or {}).get("url")
            if link:
                out[dois[doi]] = [link]
        time.sleep(2)
    return out


def europepmc(doi: str) -> list[str]:
    """The full-text XML of a PubMed Central copy, if there is one."""
    url = (
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=lite"
        "&query=" + urllib.parse.quote(f'DOI:"{doi}" AND OPEN_ACCESS:y')
    )
    found = get_json(url) or {}
    for hit in (found.get("resultList") or {}).get("result", []):
        if hit.get("pmcid"):
            return [f"https://www.ebi.ac.uk/europepmc/webservices/rest/{hit['pmcid']}/fullTextXML"]
    return []


def crossref(doi: str) -> list[str]:
    """Full-text links the publisher deposited with Crossref."""
    found = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    links = ((found or {}).get("message") or {}).get("link") or []
    return [x["URL"] for x in links if x.get("URL")][:4]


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


def openaire(doi: str) -> list[str]:
    """Links of the instances OpenAIRE marks as open."""
    found = get_json(
        "https://api.openaire.eu/search/publications?format=json&size=3&doi="
        + urllib.parse.quote(doi, safe="/")
    )
    out = []
    for node in walk(found):
        right = node.get("accessright")
        if isinstance(right, dict) and right.get("@classid") == "OPEN":
            for sub in walk(node.get("webresource")):
                link = sub.get("url")
                link = link.get("$") if isinstance(link, dict) else link
                if isinstance(link, str) and link.startswith("http") and "doi.org" not in link:
                    out.append(link)
    return list(dict.fromkeys(out))[:4]


def hal(doi: str) -> list[str]:
    """The main file of a HAL deposit of this DOI."""
    found = get_json(
        "https://api.archives-ouvertes.fr/search/?wt=json&fl=fileMain_s&q="
        + urllib.parse.quote(f'doiId_s:"{doi}"')
    )
    docs = ((found or {}).get("response") or {}).get("docs") or []
    return [d["fileMain_s"] for d in docs if d.get("fileMain_s")][:2]


META = re.compile(
    r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)["\']', re.I
)
META2 = re.compile(
    r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']citation_pdf_url["\']', re.I
)


def save(data: bytes, base: Path) -> str:
    """Keep the bytes if they are an article; returns pdf, xml or an empty string."""
    if len(data) > CAP:
        return ""
    if data[:5] == b"%PDF-":
        base.with_suffix(".pdf").write_bytes(data)
        return "pdf"
    if b"<article" in data[:4000] and b"<body" in data:
        base.with_suffix(".xml").write_bytes(data)
        return "xml"
    return ""


def retrieve(item: tuple[str, str, list[str], Path]) -> list[str]:
    """Gather one record's links from the per-DOI sources and try them in order."""
    tid, doi, first, folder = item
    for suffix in (".pdf", ".xml"):
        if (folder / f"{tid}{suffix}").exists():
            return [tid, "on disk", "", "", suffix[1:]]
    links = [("openalex_or_s2", u) for u in first]
    if doi:
        for name, fn in (
            ("europepmc", europepmc),
            ("crossref", crossref),
            ("openaire", openaire),
            ("hal", hal),
        ):
            try:
                links += [(name, u) for u in fn(doi)]
            except Exception as error:
                links.append((name, f"error:{type(error).__name__}"))
        links.append(("publisher_page", "https://doi.org/" + urllib.parse.quote(doi, safe="/")))
    seen: set[str] = set()
    tried = []
    for source, url in links:
        if url in seen or url.startswith("error:"):
            continue
        seen.add(url)
        data = get(url, "application/pdf,text/html,*/*", timeout=90, tries=2)
        if not data:
            tried.append(f"{source}: no answer or refused")
            continue
        kind = save(data, folder / tid)
        if kind:
            return [tid, "retrieved", source, url, kind]
        page = data[:400000].decode("utf-8", "replace")
        m = META.search(page) or META2.search(page)
        if m:
            pdf_url = html.unescape(m.group(1))
            if pdf_url not in seen:
                seen.add(pdf_url)
                more = get(pdf_url, "application/pdf,*/*", timeout=90, tries=2)
                kind = save(more, folder / tid) if more else ""
                if kind:
                    return [tid, "retrieved", source + "+citation_pdf_url", pdf_url, kind]
                tried.append(f"{source}: citation_pdf_url not a PDF")
                continue
        tried.append(f"{source}: not an article")
        time.sleep(0.3)
    return [tid, "not retrieved", "", "", "; ".join(tried)[:300] or "no link found"]


def main(repo: Path, out: Path) -> None:
    """Build the target list, gather links, download, and write retrieval_more.csv."""
    review = repo / "docs" / "review"
    folder = out / "files"
    folder.mkdir(parents=True, exist_ok=True)
    targets: dict[str, dict[str, str]] = {}
    with (review / "screening" / "stage2c" / "still_needed.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            targets[r["record_id"]] = {"doi": r["doi"].lower(), "set": "A", "work": ""}
    read = set()
    got = out.parent / "citft" / "got.json"
    if got.exists():
        read = set(json.loads(got.read_text()))
    with (review / "citation" / "decisions.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["decision"] == "forward" and r["cand_id"] not in read:
                targets[r["cand_id"]] = {"doi": r["doi"].lower(), "set": "B", "work": r["cand_id"]}
    print(len(targets), "targets", flush=True)
    dois = {t["doi"]: tid for tid, t in targets.items() if t["doi"]}
    works = {t["work"]: tid for tid, t in targets.items() if t["work"]}
    first = openalex(dois, works)
    print("OpenAlex links for", len(first), flush=True)
    for tid, links in semantic_scholar(dois).items():
        first.setdefault(tid, [])
        first[tid] += [u for u in links if u not in first[tid]]
    print("with Semantic Scholar:", len(first), flush=True)
    items = [(tid, t["doi"], first.get(tid, []), folder) for tid, t in sorted(targets.items())]
    results = []
    previous = out / "previous_run.csv"
    if previous.exists():  # rows of a run that was stopped: kept, not asked again
        with previous.open(newline="") as fh:
            results = [row for row in csv.reader(fh) if row]
        seen = {row[0] for row in results}
        items = [it for it in items if it[0] not in seen]
        print(len(results), "carried over,", len(items), "left", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for n, row in enumerate(pool.map(retrieve, items), len(results) + 1):
            results.append([*row, targets[row[0]]["set"]])
            if n % 100 == 0:
                done = sum(r[1] in ("retrieved", "on disk") for r in results)
                print(n, "tried,", done, "in hand", flush=True)
                with (out / "retrieval_more.partial.csv").open("w", newline="") as fh:
                    csv.writer(fh).writerows(results)
    with (out / "retrieval_more.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["id", "status", "source", "url", "detail", "set"])
        writer.writerows(sorted(results))
    for s in ("A", "B"):
        sub = [r for r in results if r[5] == s]
        print(s, sum(r[1] in ("retrieved", "on disk") for r in sub), "of", len(sub), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
