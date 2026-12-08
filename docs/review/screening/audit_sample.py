"""Draw the audit sample of records excluded at title and abstract (protocol 8.1).

Usage::

    python docs/review/screening/audit_sample.py

Takes every record whose final stage 1 decision (``stage1/decisions.csv``) is ``exclude``
and draws 5 per cent of them, rounded up, by a hash of each identifier with a fixed seed,
so the sample is the same whoever draws it and does not depend on the order of the file.
Writes ``stage1/audit_sample.csv`` and, for the records screened on title alone
(amendment A6), ``stage1b/audit_sample.csv``. Each sample is drawn before any full text of
it is read.
"""

from __future__ import annotations

import csv
import hashlib
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = "ad-review-audit-2026-12-08"
SHARE = 0.05


def draw(stage: str) -> None:
    """Draw 5 per cent of one stage's exclusions and write ``<stage>/audit_sample.csv``."""
    with (HERE / stage / "decisions.csv").open(encoding="utf-8", newline="") as fh:
        excluded = [r for r in csv.DictReader(fh) if r["decision"] == "exclude"]
    k = math.ceil(SHARE * len(excluded))

    def rank(row: dict[str, str]) -> str:
        return hashlib.sha1(f"{SEED}|{row['record_id']}".encode()).hexdigest()

    ranked = sorted(excluded, key=rank)
    with (HERE / stage / "audit_sample.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["record_id", "arm", "criterion"])
        writer.writerows([r["record_id"], r["arm"], r["criterion"]] for r in ranked[:k])
    print(f"{stage}: {k} of {len(excluded)} excluded records drawn")


def main() -> None:
    """Draw the sample of each stage that has decisions: with abstract, and title only."""
    for stage in ("stage1", "stage1b"):
        if (HERE / stage / "decisions.csv").exists():
            draw(stage)


if __name__ == "__main__":
    main()
