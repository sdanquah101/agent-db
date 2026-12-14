"""Amendment A10: combine the two passes of the abstract re-screening.

Usage::

    python docs/review/screening/stage1c_results.py

Reads ``stage1c/index.csv`` (the records re-screened, with their set, arm and where the
abstract came from), ``stage1c/pass1/*.jsonl`` and ``stage1c/pass2/*.jsonl``. Checks that
each pass decided every record exactly once, writes ``stage1c/decisions.csv`` and prints
the agreement tables and the counts used in ``stage1c_report.md``. Also writes
``stage1c/still_needed_after_a10.csv``: the list of ``stage2c/still_needed.csv`` without
the records that A10 excluded, each remaining record marked with what A10 found.

Set ``A`` holds records of the database searches that went forward to full text on their
title alone and whose full text was never obtained, together with records of the audit
sample that had been excluded on their title alone and whose full text was never obtained
either; set ``B`` holds records of the citation search that went forward on their title
alone. As at stage 1 (protocol 8.1),
a record is excluded only when both passes exclude it; any other pair sends it forward.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from agreement import DECISIONS, kappa, load  # noqa: E402

OUT = HERE / "stage1c"


def final(first: str, second: str) -> str:
    """The decision of record from the two passes' decisions."""
    if first == second:
        return first
    if "include" in (first, second) and "unclear" in (first, second):
        return "include"
    return "unclear"


def forward(decision: str) -> str:
    """Include and unclear both go forward to full text."""
    return "exclude" if decision == "exclude" else "forward"


def table(pairs: list[tuple[str, str]]) -> None:
    """Print the three-by-three table, agreement and kappa for one set of records."""
    counts = Counter(pairs)
    print("| pass 1 \\ pass 2 | include | unclear | exclude |")
    print("|---|---|---|---|")
    for a in DECISIONS:
        print(f"| **{a}** | " + " | ".join(str(counts[(a, b)]) for b in DECISIONS) + " |")
    n = len(pairs)
    same = sum(a == b for a, b in pairs) / n
    fwd = [(forward(a), forward(b)) for a, b in pairs]
    same_fwd = sum(a == b for a, b in fwd) / n
    print(f"n = {n}; three decisions: {same:.1%}, kappa {kappa(pairs):.2f}; ", end="")
    print(f"forward against exclude: {same_fwd:.1%}, kappa {kappa(fwd):.2f}")


def earlier() -> dict[str, str]:
    """Record identifier -> the stage 1 decision made on the title (stages 1 and 1b)."""
    out: dict[str, str] = {}
    for stage in ("stage1", "stage1b"):
        with (HERE / stage / "decisions.csv").open(encoding="utf-8", newline="") as fh:
            out.update({r["record_id"]: r["decision"] for r in csv.DictReader(fh)})
    return out


def still_needed(rows: list[dict]) -> None:
    """Write the list of reports still to be obtained after A10 and print its counts."""
    by_id = {r["record_id"]: r for r in rows if r["set"] == "A"}
    with (HERE / "stage2c" / "still_needed.csv").open(encoding="utf-8", newline="") as fh:
        before = list(csv.DictReader(fh))
    after, counts = [], Counter()
    for r in before:
        found = by_id.get(r["record_id"])
        if found is None:
            note = ""
        elif found["title_decision"] == "exclude":
            confirmed = found["decision"] == "exclude"
            note = "audit record: " + (
                "exclusion on title confirmed on the abstract"
                if confirmed
                else "exclusion on title not confirmed on the abstract; goes forward"
            )
        elif found["decision"] == "exclude":
            counts["removed: excluded on the abstract"] += 1
            continue
        else:
            note = f"abstract found: still forward ({found['decision']})"
        counts[note or "not re-screened"] += 1
        after.append({**r, "a10": note})
    with (OUT / "still_needed_after_a10.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(after[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(after)
    print(f"\nStill needed: {len(before)} before, {len(after)} after")
    for note, n in counts.most_common():
        print(f"  {n:>5}  {note}")


def main() -> None:
    """Write ``decisions.csv`` and print the tables.

    Raises:
        SystemExit: when a pass does not hold every record of the index exactly once.
    """
    with (OUT / "index.csv").open(encoding="utf-8", newline="") as fh:
        index = list(csv.DictReader(fh))
    first, second = load(OUT / "pass1"), load(OUT / "pass2")
    title = earlier()
    wanted = {r["record_id"] for r in index}
    for name, got in (("pass1", first), ("pass2", second)):
        if set(got) != wanted:
            missing, extra = sorted(wanted - set(got)), sorted(set(got) - wanted)
            raise SystemExit(f"{name}: missing {missing[:5]} extra {extra[:5]}")
    rows = []
    for r in index:
        a, b = first[r["record_id"]], second[r["record_id"]]
        decision = final(a["decision"], b["decision"])
        criterion = a["criterion"] if decision == "exclude" else "-"
        candidate = bool(a.get("arm_candidate")) or bool(b.get("arm_candidate"))
        rows.append(
            {
                "record_id": r["record_id"],
                "set": r["set"],
                "arm": r["arm"],
                "abstract_source": r["abstract_source"],
                "title_decision": title.get(r["record_id"], "forward"),
                "decision": decision,
                "criterion": criterion,
                "pass1": a["decision"],
                "criterion1": a["criterion"],
                "pass2": b["decision"],
                "criterion2": b["criterion"],
                "arm_candidate": candidate,
            }
        )
    with (OUT / "decisions.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for name in ("A", "B"):
        part = [r for r in rows if r["set"] == name]
        print(f"\nSet {name}")
        table([(r["pass1"], r["pass2"]) for r in part])
        print("decision:", dict(Counter(r["decision"] for r in part)))
        print("by arm:", dict(Counter((r["arm"], forward(r["decision"])) for r in part)))
        excluded = Counter(r["criterion"] for r in part if r["decision"] == "exclude")
        print("exclusions:", dict(excluded.most_common()))
        differ = sum(r["criterion1"] != r["criterion2"] for r in part if r["decision"] == "exclude")
        print("excluded with different criteria in the two passes:", differ)
        print("arm candidates:", sum(r["arm_candidate"] for r in part))
        print("abstract from:", dict(Counter(r["abstract_source"] for r in part)))
        moves = Counter((r["title_decision"], forward(r["decision"])) for r in part)
        print("title decision -> decision on the abstract:", dict(moves))
    print("\nBoth sets")
    table([(r["pass1"], r["pass2"]) for r in rows])
    still_needed(rows)


if __name__ == "__main__":
    main()
