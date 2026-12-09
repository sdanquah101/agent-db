"""Combine the stage 2 passes and the adjudication into final decisions, and report.

Usage::

    python docs/review/screening/stage2_results.py

Reads ``stage2/pass1``, ``stage2/pass2`` and ``stage2/adjudicated.jsonl``; writes
``stage2/decisions.csv`` (one row per paper: both passes, the adjudication if any, the
final decision and criterion, and whether the paper is in an audit sample); prints the
agreement, the results for the records going forward, and the audit: how many records
excluded at stage 1 are included on their full text, with a Wilson 95 % interval, for
the abstract sample and the title-only sample separately.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = ("record_id", "arm", "group", "pass1", "criterion1", "pass2", "criterion2",
           "adjudicated", "decision", "criterion", "task_pass1", "data_pass1")  # fmt: skip


def decisions(folder: Path) -> dict[str, dict]:
    """Record identifier -> decision object, from every ``*.jsonl`` file in a folder."""
    out: dict[str, dict] = {}
    for path in sorted(folder.glob("*.jsonl")):
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    d = json.loads(line)
                    out[d["record_id"]] = d
    return out


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score interval for k successes in n trials."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def ids(path: Path) -> set[str]:
    """The record identifiers of a CSV with a ``record_id`` column."""
    with path.open(encoding="utf-8", newline="") as fh:
        return {r["record_id"] for r in csv.DictReader(fh)}


def main() -> None:
    """Write ``stage2/decisions.csv`` and print the results."""
    a, b = decisions(HERE / "stage2" / "pass1"), decisions(HERE / "stage2" / "pass2")
    adj = {}
    if (HERE / "stage2" / "adjudicated.jsonl").exists():
        with (HERE / "stage2" / "adjudicated.jsonl").open(encoding="utf-8") as fh:
            adj = {d["record_id"]: d for d in map(json.loads, filter(str.strip, fh))}
    audit1, audit1b = (
        ids(HERE / "stage1" / "audit_sample.csv"),
        ids(HERE / "stage1b" / "audit_sample.csv"),
    )
    arm = {}
    for stage in ("stage1", "stage1b"):
        with (HERE / stage / "decisions.csv").open(encoding="utf-8", newline="") as fh:
            arm |= {r["record_id"]: r["arm"] for r in csv.DictReader(fh)}
    rows, final = [], {}
    for r in sorted(a):
        if a[r]["decision"] == b[r]["decision"]:
            final[r] = (
                a[r]["decision"],
                a[r]["criterion"] if a[r]["decision"] == "exclude" else "I",
            )
        elif r in adj:
            final[r] = (adj[r]["decision"], adj[r]["criterion"])
        else:
            raise ValueError(f"{r}: the passes disagree and there is no adjudication")
        group = "audit_abstract" if r in audit1 else "audit_title" if r in audit1b else "forward"
        rows.append([r, arm[r], group, a[r]["decision"], a[r]["criterion"], b[r]["decision"],
                     b[r]["criterion"], adj.get(r, {}).get("decision", ""), *final[r],
                     a[r].get("task", ""), a[r].get("data", "")])  # fmt: skip
    with (HERE / "stage2" / "decisions.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    n = len(a)
    agree = sum(a[r]["decision"] == b[r]["decision"] for r in a)
    p1 = sum(a[r]["decision"] == "include" for r in a) / n
    p2 = sum(b[r]["decision"] == "include" for r in a) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    print(f"{n} papers; agreement {agree / n:.3f}, kappa {(agree / n - pe) / (1 - pe):.3f}; "
          f"{n - agree} adjudicated")  # fmt: skip
    group = {row[0]: row[2] for row in rows}
    fwd = [r for r in final if group[r] == "forward"]
    for name in ("core", "arm"):
        part = [r for r in fwd if arm[r] == name]
        kept = sum(final[r][0] == "include" for r in part)
        print(f"forward, {name}: {len(part)} screened, {kept} included")
    print("forward exclusions:", Counter(final[r][1] for r in fwd if final[r][0] == "exclude"))
    for label, key in (("abstract", "audit_abstract"), ("title only", "audit_title")):
        part = [r for r in final if group[r] == key]
        wrong = [r for r in part if final[r][0] == "include"]
        lo, hi = wilson(len(wrong), len(part))
        print(f"audit, {label}: {len(wrong)} of {len(part)} included at full text "
              f"({lo:.1%} to {hi:.1%}); {wrong}")  # fmt: skip


if __name__ == "__main__":
    main()
