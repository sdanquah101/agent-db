"""Citation searching, title and abstract: combine the two passes.

Reads citation/pass1/*.jsonl and citation/pass2/*.jsonl and writes citation/decisions.csv
(forward when either pass includes or finds the record unclear, as at stage 1) and prints
agreement. Usage: python citation_results.py
"""

from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "screening"))
from agreement import kappa  # noqa: E402


def read(folder: Path) -> dict[str, dict]:
    """All decision lines in a folder, by record id."""
    out = {}
    for f in sorted(folder.glob("*.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                try:
                    d = json.loads(line)
                    out[d["record_id"]] = d
                except (json.JSONDecodeError, KeyError):
                    pass
    return out


def fwd(decision: str) -> str:
    """Forward unless excluded."""
    return "exclude" if decision == "exclude" else "forward"


def main() -> None:
    """Write decisions.csv and print the counts."""
    cands = {r["cand_id"]: r for r in csv.DictReader((HERE / "candidates.csv").open())}
    p1, p2 = read(HERE / "pass1"), read(HERE / "pass2")
    rows, pairs = [], []
    for cid, c in cands.items():
        a, b = p1.get(cid), p2.get(cid)
        d1, d2 = (a or {}).get("decision", ""), (b or {}).get("decision", "")
        if d1 and d2:
            pairs.append((fwd(d1), fwd(d2)))
        if not d1 and not d2:
            final = "not_screened"
        elif "exclude" == d1 == d2 or (d1 == "exclude" and not d2) or (d2 == "exclude" and not d1):
            final = "exclude" if d1 and d2 else "exclude_one_pass"
        else:
            final = "forward"
        rows.append(
            {
                "cand_id": cid,
                "how": c["how"],
                "doi": c["doi"],
                "title": c["title"],
                "year": c["year"],
                "pass1": d1,
                "criterion1": (a or {}).get("criterion", ""),
                "pass2": d2,
                "criterion2": (b or {}).get("criterion", ""),
                "arm_candidate": bool(
                    (a or {}).get("arm_candidate") or (b or {}).get("arm_candidate")
                ),
                "decision": final,
            }
        )
    with (HERE / "decisions.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = len(pairs)
    agree = sum(1 for x, y in pairs if x == y)
    print("candidates", len(rows), collections.Counter(r["decision"] for r in rows))
    if n:
        print(f"screened by both {n}: agreement {agree / n:.3f}, kappa {kappa(pairs):.2f}")
    fw = [r for r in rows if r["decision"] == "forward"]
    print("forward by route", collections.Counter(r["how"] for r in fw))


if __name__ == "__main__":
    main()
