"""Prepare the whole-text re-screening of the studies whose eligibility extraction doubted.

Usage::

    python docs/review/screening/stage2e_prepare.py <repo> <work>

``<work>/x3`` is the folder outside the repository that holds the uncut texts and the
batches of the third extraction round; this writes ``<work>/rs/batches`` and
``<work>/rs/index.csv`` (copied to ``stage2e/index.csv``). The 20 studies whose
eligibility was doubted are screened with 10 control studies (core studies of the same
round not on the doubt list, drawn by a fixed pseudo-random order) mixed in unmarked.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

repo, work = Path(sys.argv[1]), Path(sys.argv[2])
R3 = repo / "docs/review/extraction/round3"
SEED = "ad-review-2026-12-15-rescreen"
CONTROLS, BUDGET, MAXN = 10, 330_000, 5


def rows(p: Path) -> list[dict[str, str]]:
    """The rows of a CSV file."""
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def key(rid: str) -> str:
    """The fixed pseudo-random sort key of a record."""
    return hashlib.sha1((SEED + rid).encode()).hexdigest()


doubt_all = {r["record_id"]: r["doubt"] for r in rows(R3 / "classification_in_doubt.csv")}
doubt = {k for k, v in doubt_all.items() if v == "eligibility"}
meta = {
    p["record_id"]: p
    for b in sorted((work / "x3/batches").glob("x*.json"))
    for p in json.loads(b.read_text())
}
core = [r["record_id"] for r in rows(R3 / "index.csv") if r["arm"] == "core"]
pool = sorted((r for r in core if r not in doubt_all), key=key)
controls = set(pool[:CONTROLS])
papers = []
for rid in sorted(doubt | controls, key=key):
    m = dict(meta[rid])
    n = len(Path(m["text_file"]).read_text(encoding="utf-8"))
    papers.append((m, "doubt" if rid in doubt else "control", n))
batches = []
for p in sorted(papers, key=lambda p: -p[2]):
    for b in batches:
        if len(b) < MAXN and sum(q[2] for q in b) + p[2] <= BUDGET:
            b.append(p)
            break
    else:
        batches.append([p])
order = {p[0]["record_id"]: i for i, p in enumerate(papers)}
for b in batches:
    b.sort(key=lambda p: order[p[0]["record_id"]])
batches.sort(key=lambda b: order[b[0][0]["record_id"]])
index = []
for i, b in enumerate(batches, 1):
    name = f"r{i:02d}"
    (work / "rs/batches" / (name + ".json")).write_text(
        json.dumps([p[0] for p in b], ensure_ascii=False, indent=1), encoding="utf-8"
    )
    index += [[name, p[0]["record_id"], p[1], p[2]] for p in b]
    print(name, len(b), sum(p[2] for p in b), [p[1][0] for p in b])
with (work / "rs/index.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["batch", "record_id", "group", "characters"])
    w.writerows(index)
print(len(papers), "papers:", len(doubt), "doubt,", len(controls), "controls of", len(pool))
