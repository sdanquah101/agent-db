"""Combine the passes of the third round of full-text screening, and report.

Usage::

    python docs/review/screening/stage2d_results.py

Reads ``stage2d/index.csv`` (the papers screened: batch, set, arm and group),
``stage2d/pass1/*.jsonl``, ``stage2d/pass2/*.jsonl`` and ``stage2d/adjudicated.jsonl``.
Checks that each pass decided every indexed paper exactly once; the records of
``stage2d/volumes.csv`` are the exception: each is a whole volume whose in-scope paper lay
beyond the 100,000-character cut, so the paper was cut out of the volume and both passes
read it again in batch ``d23``, and that second decision is the one used. Writes
``stage2d/decisions.csv`` (both passes, the adjudication if any, the final decision and
criterion) and ``stage2d/still_needed_after_round3.csv`` (the database records of
``stage1c/still_needed_after_a10.csv`` whose full text is still to be obtained: those not
screened in this round, and those whose copy the screeners found unusable, E9 or X4 with
``text_ok`` false). Prints the agreement, the results by group and the audit.

Groups: ``forward`` (database records that went forward from stage 1), ``citation``
(citation-search records that went forward), ``audit_abstract`` and ``audit_title``
(records of the audit samples, excluded at stage 1 and re-read blind; amendment A7).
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

OUT = HERE / "stage2d"
COLUMNS = (
    "record_id", "set", "arm", "group", "pass1", "criterion1", "pass2", "criterion2",
    "adjudicated", "decision", "criterion", "text_ok", "task_pass1", "data_pass1",
)  # fmt: skip


def rows(path: Path) -> list[dict[str, str]]:
    """The rows of a CSV file."""
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    """Write the decision table and the list still needed, and print the results."""
    index = {r["record_id"]: r for r in rows(OUT / "index.csv")}
    a, b = decisions(OUT / "pass1"), decisions(OUT / "pass2")
    volumes = {r["record_id"] for r in rows(OUT / "volumes.csv")}
    for name, got in (("pass 1", a), ("pass 2", b)):
        if set(got) != set(index):
            raise ValueError(f"{name}: {sorted(set(got) ^ set(index))} not decided exactly once")
        seen = Counter(
            json.loads(line)["record_id"]
            for p in (OUT / name.replace(" ", "")).glob("*.jsonl")
            for line in p.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
        wrong = {r: k for r, k in seen.items() if k != (2 if r in volumes else 1)}
        if wrong:
            raise ValueError(f"{name}: records with an unexpected number of lines: {wrong}")
    adj = {}
    if (OUT / "adjudicated.jsonl").exists():
        with (OUT / "adjudicated.jsonl").open(encoding="utf-8") as fh:
            adj = {d["record_id"]: d for d in map(json.loads, filter(str.strip, fh))}
    final, table = {}, []
    for r in sorted(index):
        if a[r]["decision"] == b[r]["decision"]:
            final[r] = (a[r]["decision"],
                        a[r]["criterion"] if a[r]["decision"] == "exclude" else "I")  # fmt: skip
        elif r in adj:
            final[r] = (adj[r]["decision"], adj[r]["criterion"])
        else:
            raise ValueError(f"{r}: the passes disagree and there is no adjudication")
        text_ok = bool(a[r].get("text_ok", True)) and bool(b[r].get("text_ok", True))
        i = index[r]
        table.append([r, i["set"], i["arm"], i["group"], a[r]["decision"], a[r]["criterion"],
                      b[r]["decision"], b[r]["criterion"], adj.get(r, {}).get("decision", ""),
                      *final[r], text_ok, a[r].get("task", ""), a[r].get("data", "")])  # fmt: skip
    with (OUT / "decisions.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(table)

    n = len(index)
    cells = Counter((a[r]["decision"], b[r]["decision"]) for r in index)
    agree = cells["include", "include"] + cells["exclude", "exclude"]
    p1 = sum(a[r]["decision"] == "include" for r in index) / n
    p2 = sum(b[r]["decision"] == "include" for r in index) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    print(f"{n} papers; cells {dict(cells)}")
    print(f"agreement {agree / n:.3f}, kappa {(agree / n - pe) / (1 - pe):.3f}; "
          f"{n - agree} adjudicated, of which "
          f"{sum(final[r][0] == 'include' for r in index if a[r]['decision'] != b[r]['decision'])}"
          " included")  # fmt: skip
    group = {r: index[r]["group"] for r in index}
    for g in ("forward", "citation"):
        for arm in ("core", "arm"):
            part = [r for r in index if group[r] == g and index[r]["arm"] == arm]
            if part:
                kept = sum(final[r][0] == "include" for r in part)
                print(f"{g}, {arm}: {len(part)} screened, {kept} included")
        part = [r for r in index if group[r] == g]
        out = Counter(final[r][1] for r in part if final[r][0] == "exclude")
        print(f"{g} exclusions:", sorted(out.items()))
    going = [r for r in index if group[r] in ("forward", "citation")]
    kept = [r for r in going if final[r][0] == "include"]
    print(f"forward and citation together: {len(going)} screened, {len(kept)} included")
    print("task of the included (pass 1):", sorted(Counter(a[r].get("task") for r in kept).items()))
    print("data of the included (pass 1):", sorted(Counter(a[r].get("data") for r in kept).items()))
    for label, key in (("abstract", "audit_abstract"), ("title only", "audit_title")):
        part = [r for r in index if group[r] == key]
        wrong = [r for r in part if final[r][0] == "include"]
        lo, hi = wilson(len(wrong), len(part))
        print(f"audit, {label}: {len(wrong)} of {len(part)} included at full text "
              f"({lo:.1%} to {hi:.1%}); {wrong}")  # fmt: skip

    unusable = {r for r in index if final[r][1] in ("E9", "X4") and not table_ok(table, r)}
    print(f"copies found unusable (stay on the list to obtain): {sorted(unusable)}")
    before = rows(HERE / "stage1c" / "still_needed_after_a10.csv")
    after = [r for r in before if r["record_id"] not in index or r["record_id"] in unusable]
    with (OUT / "still_needed_after_round3.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(before[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(after)
    print(f"database records still needed: {len(before)} -> {len(after)}")
    cit = [r for r in index if index[r]["set"] == "B"]
    print(f"citation records screened: {len(cit)}, of which unusable "
          f"{len([r for r in cit if r in unusable])}")  # fmt: skip


def table_ok(table: list[list], record: str) -> bool:
    """Whether both passes found the text of a record usable."""
    return next(row[11] for row in table if row[0] == record)


if __name__ == "__main__":
    main()
