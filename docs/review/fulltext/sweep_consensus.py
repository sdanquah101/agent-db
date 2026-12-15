"""Seek free copies of the 49 studies included through Consensus (amendment A14).

Usage::

    python docs/review/fulltext/sweep_consensus.py <repo> <out>

The texts read through Consensus were not stored (A8). This runs the sources of the
second sweep (``fetch_fulltexts_more.py``: OpenAlex locations, Semantic Scholar, Europe
PMC, Crossref full-text links, OpenAIRE, HAL, the publisher page's PDF link) on those
studies and writes ``<out>/retrieval_49.csv`` and the copies in ``<out>/files``, outside
the repository. No key and no personal identifier is sent.
"""

from __future__ import annotations

import csv
import importlib.util
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    """The rows of a CSV file."""
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main(repo: Path, out: Path) -> None:
    """Gather links, download, and write ``retrieval_49.csv``."""
    review = repo / "docs" / "review"
    spec = importlib.util.spec_from_file_location(
        "fm", review / "fulltext" / "fetch_fulltexts_more.py"
    )
    fm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fm)
    recs = {r["record_id"]: r for r in rows(review / "records" / "records.csv")}
    decided = rows(review / "screening" / "stage2c" / "decisions.csv")
    ids = [r["record_id"] for r in decided if r["decision"] == "include"]
    print(len(ids), "included through Consensus", flush=True)
    folder = out / "files"
    folder.mkdir(parents=True, exist_ok=True)
    dois = {recs[i]["doi"].lower(): i for i in ids if recs[i]["doi"]}
    first = fm.openalex(dois, {})
    for tid, links in fm.semantic_scholar(dois).items():
        first.setdefault(tid, [])
        first[tid] += [u for u in links if u not in first[tid]]
    items = [(i, recs[i]["doi"].lower(), first.get(i, []), folder) for i in sorted(ids)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        found = list(pool.map(fm.retrieve, items))
    with (out / "retrieval_49.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["id", "status", "source", "url", "detail"])
        writer.writerows(found)
    print(sum(r[1] in ("retrieved", "on disk") for r in found), "of", len(found), "retrieved")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
