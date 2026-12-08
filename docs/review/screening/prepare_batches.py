"""Fix the order in which records are screened and cut it into batches.

Usage::

    python docs/review/screening/prepare_batches.py <abstracts.jsonl> <out-directory> \
        <first> <last> [batch-size]

The order is a shuffle of the records to be screened that depends only on each record's
identifier and the seed below, so it does not change when records are added. It is
written to ``order.csv`` beside this file. Positions ``first`` to ``last`` (counted from
1, inclusive) are written to the output directory as ``batch_NNN.json`` files holding,
per record, what a screener may see: identifier, arm, title, year, venue, type and
abstract. Those files contain publishers' abstracts and stay outside the repository.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "records" / "records.csv"
SEED = "ad-review-2026-12-08"


def order() -> list[dict[str, str]]:
    """The records to be screened, in the fixed order, each with its arm."""
    with RECORDS.open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["not_a_report"] == "no"]
    for r in rows:
        r["arm"] = "core" if "C" in r["searches"].split(";") else "arm"
        r["key"] = hashlib.sha1(f"{SEED}|{r['record_id']}".encode()).hexdigest()
    return sorted(rows, key=lambda r: r["key"])


def main(abstracts: Path, out: Path, first: int, last: int, size: int = 40) -> None:
    """Write ``order.csv`` and the batches for positions ``first`` to ``last``."""
    rows = order()
    with (HERE / "order.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["position", "record_id", "arm"])
        writer.writerows([i + 1, r["record_id"], r["arm"]] for i, r in enumerate(rows))
    with abstracts.open(encoding="utf-8") as fh:
        text = {a["record_id"]: a["abstract"] for a in map(json.loads, fh)}
    chosen = rows[first - 1 : last]
    out.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(chosen), size):
        batch = [
            {"record_id": r["record_id"], "arm": r["arm"], "title": r["title"], "year": r["year"],
             "venue": r["venue"], "type": r["type"], "abstract": text.get(r["record_id"], "")}
            for r in chosen[start : start + size]
        ]  # fmt: skip
        path = out / f"batch_{first + start:05d}.json"
        path.write_text(json.dumps(batch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} records in order; positions {first} to {last}: {len(chosen)} records")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
         *(int(a) for a in sys.argv[5:6]))  # fmt: skip
