"""Stage 2 through Consensus (amendment A8), closed under A9: decisions and counts.

Reads stage2c/pass1/*.jsonl, stage2c/pass2/*.jsonl and stage2c/adjudicated.jsonl and the
batch lists, and writes stage2c/decisions.csv and stage2c/disagreements.json. A record
of a batch whose pass 1 did not finish by the closing time is "not_screened".

Usage: python docs/review/screening/stage2c_results.py
"""

from __future__ import annotations

import contextlib
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from agreement import kappa as cohen_kappa  # noqa: E402

C = HERE / "stage2c"


def read_jsonl(path: Path) -> list[dict]:
    """Lines of a JSON Lines file; a malformed line is skipped."""
    out = []
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line:
                with contextlib.suppress(json.JSONDecodeError):
                    out.append(json.loads(line))
    return out


def main() -> None:
    """Write decisions.csv and disagreements.json; print the counts."""
    batches = json.loads((C / "batches.json").read_text())
    adj = {r["record_id"]: r for r in read_jsonl(C / "adjudicated.jsonl")}
    rows, pairs, disagree = [], [], []
    for name, recs in sorted(batches.items()):
        p1 = {r["record_id"]: r for r in read_jsonl(C / "pass1" / f"{name}.jsonl")}
        p2 = {r["record_id"]: r for r in read_jsonl(C / "pass2" / f"{name}.jsonl")}
        complete = set(p1) >= {r["record_id"] for r in recs}
        for rec in recs:
            rid = rec["record_id"]
            a = p1.get(rid) if complete else None
            b = p2.get(rid)
            d1 = a["decision"] if a else "not_screened"
            d2 = b["decision"] if b else ""
            if d1 in ("include", "exclude") and d2 in ("include", "exclude"):
                pairs.append((d1, d2))
                if d1 != d2:
                    disagree.append(
                        {"batch": name, "record_id": rid, "pass1": a, "pass2": b, **rec}
                    )
            if d1 in ("not_available", "not_screened"):
                final, crit = d1, "E9"
            elif d2 == "":
                final, crit = "single_pass", (a or {}).get("criterion", "")
            elif d1 == d2:
                final, crit = d1, (a or {}).get("criterion", "")
            elif rid in adj:
                final, crit = adj[rid]["decision"], adj[rid].get("criterion", "")
            else:
                final, crit = "disagreement", ""
            rows.append(
                {
                    "record_id": rid,
                    "arm": rec.get("arm"),
                    "priority": rec.get("priority"),
                    "pass1": d1,
                    "criterion1": (a or {}).get("criterion", ""),
                    "pass2": d2,
                    "criterion2": (b or {}).get("criterion", ""),
                    "adjudicated": adj[rid]["decision"] if rid in adj else "",
                    "decision": final,
                    "criterion": crit,
                    "task_pass1": (a or {}).get("task", ""),
                    "data_pass1": (a or {}).get("data", ""),
                }
            )
    with (C / "decisions.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (C / "disagreements.json").write_text(json.dumps(disagree, indent=1))
    from collections import Counter

    print("records", len(rows), Counter(r["decision"] for r in rows))
    both = len(pairs)
    agree = sum(1 for x, y in pairs if x == y)
    if both:
        print(f"read by both: {both}, agreement {agree / both:.3f}, kappa {cohen_kappa(pairs):.2f}")
    print("disagreements", len(disagree))


if __name__ == "__main__":
    main()
