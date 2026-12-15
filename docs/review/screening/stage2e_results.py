"""Combine the passes of the whole-text re-screening of doubtful inclusions, and report.

Usage::

    python docs/review/screening/stage2e_results.py

At extraction (amendment A12) both passes doubted that 20 studies included in the third
round of full-text screening meet criterion I2 (``extraction/round3/
classification_in_doubt.csv``, doubt "eligibility"). On the lead's word they were
screened again on the **whole** text, by two independent passes under the unchanged
stage 2 instructions, with 10 other studies of the same round mixed in unmarked as a
control (group ``control``); a third pass settled disagreements (amendment A13).

Reads ``stage2e/index.csv``, ``stage2e/pass1/*.jsonl``, ``stage2e/pass2/*.jsonl`` and
``stage2e/adjudicated.jsonl``; checks that each pass decided every indexed study exactly
once; writes ``stage2e/decisions.csv``; prints the agreement and the result by group.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from stage2_results import decisions, wilson  # noqa: E402

OUT = HERE / "stage2e"
COLUMNS = (
    "record_id", "group", "pass1", "criterion1", "pass2", "criterion2", "adjudicated",
    "decision", "criterion", "task_pass1", "task_pass2",
)  # fmt: skip


def rows(path: Path) -> list[dict[str, str]]:
    """The rows of a CSV file."""
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    """Write the decision table and print the results."""
    index = {r["record_id"]: r for r in rows(OUT / "index.csv")}
    a, b = decisions(OUT / "pass1"), decisions(OUT / "pass2")
    for name in ("pass1", "pass2"):
        seen = Counter(
            json.loads(line)["record_id"]
            for path in (OUT / name).glob("*.jsonl")
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
        if set(seen) != set(index) or max(seen.values()) != 1:
            raise ValueError(f"{name}: not every indexed study decided exactly once")
    adj = decisions(OUT) if (OUT / "adjudicated.jsonl").exists() else {}
    table = []
    for rid, info in index.items():
        x, y = a[rid], b[rid]
        if x["decision"] == y["decision"]:
            final, crit, adjudicated = x["decision"], x["criterion"], ""
            if final == "exclude" and x["criterion"] != y["criterion"]:
                crit = x["criterion"]
        else:
            if rid not in adj:
                raise ValueError(f"{rid}: the passes disagree and there is no adjudication")
            final, crit = adj[rid]["decision"], adj[rid]["criterion"]
            adjudicated = final
        table.append(
            [
                rid,
                info["group"],
                x["decision"],
                x["criterion"],
                y["decision"],
                y["criterion"],
                adjudicated,
                final,
                crit,
                x.get("task", ""),
                y.get("task", ""),
            ]
        )
    with (OUT / "decisions.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(table)

    agree = sum(1 for t in table if t[2] == t[4])
    print(f"studies: {len(table)}; passes agree on {agree} ({100 * agree / len(table):.1f} %)")
    for group in ("doubt", "control"):
        part = [t for t in table if t[1] == group]
        kept = sum(1 for t in part if t[7] == "include")
        low, high = wilson(len(part) - kept, len(part))
        print(
            f"{group}: {len(part)} re-screened, {kept} kept, {len(part) - kept} excluded "
            f"(excluded share 95 % interval {100 * low:.1f} to {100 * high:.1f} %)"
        )
    for t in table:
        if t[7] == "exclude" or t[6]:
            print("  ", t[0], t[1], f"pass1 {t[2]} {t[3]}, pass2 {t[4]} {t[5]}",
                  f"-> {t[7]} {t[8]}" + (" (adjudicated)" if t[6] else ""))  # fmt: skip


if __name__ == "__main__":
    main()
