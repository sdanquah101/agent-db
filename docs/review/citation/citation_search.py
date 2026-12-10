"""Citation searching (protocol 8.4) through OpenAlex.

Backward (references) and forward (citing works) searching of the included studies. Writes
citation/candidates.csv: works not already among the review's records, with title, year,
DOI, abstract presence. Abstracts are kept out of the repository; they go to a scratch
file given as argument.

Usage: python citation_search.py <included_ids.txt> <scratch_abstracts.jsonl>
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
API = "https://api.openalex.org"


def get(url: str) -> dict:
    """GET JSON with retries."""
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(2 * (attempt + 1))
    return {}


def norm(t: str) -> str:
    """Normalised title."""
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def abstract(w: dict) -> str:
    """Rebuild abstract from OpenAlex's inverted index."""
    inv = w.get("abstract_inverted_index") or {}
    pos = [(i, word) for word, idx in inv.items() for i in idx]
    return " ".join(word for _, word in sorted(pos))


FIELDS = (
    "id,doi,title,publication_year,type,language,"
    "abstract_inverted_index,referenced_works,primary_location"
)


def work_by_doi(doi: str) -> dict:
    """The OpenAlex work for a DOI."""
    return get(f"{API}/works/doi:{urllib.parse.quote(doi)}?select=id,referenced_works")


def works(ids: list[str]) -> list[dict]:
    """Fetch works by OpenAlex id, 50 at a time."""
    out = []
    for k in range(0, len(ids), 50):
        chunk = "|".join(i.rsplit("/", 1)[-1] for i in ids[k : k + 50])
        out += get(f"{API}/works?filter=openalex:{chunk}&per-page=50&select={FIELDS}").get(
            "results", []
        )
    return out


def citing(oa_id: str) -> list[dict]:
    """Works citing a work (up to 200)."""
    short = oa_id.rsplit("/", 1)[-1]
    return get(f"{API}/works?filter=cites:{short}&per-page=200&select={FIELDS}").get("results", [])


def main(included: Path, scratch: Path) -> None:
    """Run backward and forward citation searching."""
    recs = list(csv.DictReader((REVIEW / "records" / "records.csv").open()))
    known_doi = {(r["doi"] or "").lower() for r in recs if r["doi"]}
    known_title = {norm(r["title"]) for r in recs}
    inc = {r["record_id"]: r for r in recs}
    ids = [line.strip() for line in included.read_text().splitlines() if line.strip()]
    dois = [inc[i]["doi"] for i in ids if inc.get(i, {}).get("doi")]
    with ThreadPoolExecutor(8) as ex:
        base = list(ex.map(work_by_doi, dois))
    base = [b for b in base if b.get("id")]
    refs = sorted({r for b in base for r in b.get("referenced_works", [])})
    with ThreadPoolExecutor(8) as ex:
        back = [
            w
            for chunk in ex.map(works, [refs[k : k + 500] for k in range(0, len(refs), 500)])
            for w in chunk
        ]
        fwd = [w for ws in ex.map(citing, [b["id"] for b in base]) for w in ws]
    seen, rows = set(), []
    with scratch.open("w") as sc:
        for how, w in [("backward", w) for w in back] + [("forward", w) for w in fwd]:
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            key = doi or norm(w.get("title"))
            if not key or key in seen:
                continue
            seen.add(key)
            if (doi and doi in known_doi) or norm(w.get("title")) in known_title:
                continue
            if w.get("language") not in (None, "en"):
                continue
            ab = abstract(w)
            rows.append(
                {
                    "cand_id": w["id"].rsplit("/", 1)[-1],
                    "how": how,
                    "doi": doi,
                    "title": w.get("title"),
                    "year": w.get("publication_year"),
                    "type": w.get("type"),
                    "has_abstract": bool(ab),
                }
            )
            sc.write(
                json.dumps(
                    {"cand_id": rows[-1]["cand_id"], "title": w.get("title"), "abstract": ab}
                )
                + "\n"
            )
    with (HERE / "candidates.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(
        f"included with OpenAlex id {len(base)} of {len(dois)}; references {len(refs)}, "
        f"citing {len(fwd)}; new candidates {len(rows)}"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
