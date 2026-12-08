"""Fix the order in which records are screened and cut it into batches.

Usage::

    python docs/review/screening/prepare_batches.py <abstracts.jsonl> <out-directory> \
        [--first N] [--last M] [--size K] [--abstract with|without|all] [--skip DIR ...]

The order is a shuffle of the records to be screened that depends only on each record's
identifier and the seed below, so it does not change when records are added. It is
written to ``order.csv`` beside this file. The records at positions ``--first`` to
``--last`` (counted from 1, inclusive; default: all) are written to the output directory
as ``batch_NNNNN.json`` files, named by the position of their first record, holding per
record what a screener may see: identifier, arm, title, year, venue, type and abstract.
``--abstract with`` keeps only records whose abstract is in hand (``without``: only those
with none). ``--skip`` names directories of decision files; a record already decided
there is left out. The batch files contain publishers' abstracts and stay outside the
repository.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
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


def decided(folders: list[Path]) -> set[str]:
    """Identifiers of the records that already have a decision in any of the folders."""
    done: set[str] = set()
    for folder in folders:
        for path in sorted(folder.glob("*.jsonl")):
            with path.open(encoding="utf-8") as fh:
                done |= {json.loads(line)["record_id"] for line in fh if line.strip()}
    return done


def main(argv: list[str] | None = None) -> None:
    """Write ``order.csv`` and the batches the arguments select."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("abstracts", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=None)
    parser.add_argument("--size", type=int, default=40)
    parser.add_argument("--abstract", choices=("with", "without", "all"), default="all")
    parser.add_argument("--skip", type=Path, action="append", default=[])
    args = parser.parse_args(argv)

    rows = order()
    with (HERE / "order.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["position", "record_id", "arm"])
        writer.writerows([i + 1, r["record_id"], r["arm"]] for i, r in enumerate(rows))
    with args.abstracts.open(encoding="utf-8") as fh:
        text = {a["record_id"]: a["abstract"] for a in map(json.loads, fh)}
    done = decided(args.skip)
    chosen = [
        (position, r)
        for position, r in enumerate(rows, 1)
        if args.first <= position <= (args.last or len(rows))
        and r["record_id"] not in done
        and (args.abstract == "all" or (r["record_id"] in text) == (args.abstract == "with"))
    ]
    args.out.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(chosen), args.size):
        part = chosen[start : start + args.size]
        batch = [
            {"record_id": r["record_id"], "arm": r["arm"], "title": r["title"], "year": r["year"],
             "venue": r["venue"], "type": r["type"], "abstract": text.get(r["record_id"], "")}
            for _, r in part
        ]  # fmt: skip
        path = args.out / f"batch_{part[0][0]:05d}.json"
        path.write_text(json.dumps(batch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} records in order; {len(chosen)} selected, "
          f"{-(-len(chosen) // args.size)} batches; {len(done)} already decided")  # fmt: skip


if __name__ == "__main__":
    main()
