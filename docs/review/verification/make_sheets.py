"""Human verification sheets (to answer the AI-only screening and extraction limitation).

Draws seeded random samples of the AI's decisions for a human reviewer to redo blind:
- stage1_check.csv: 200 title/abstract decisions (100 forward, 100 excluded)
- stage2_check.csv: 40 full-text decisions (20 included, 20 excluded)
- extraction_check.csv: 15 included studies, key fields to verify against the paper
The reviewer's columns are left empty. The AI decision columns are in a separate key
file so the reviewer can work blind. Usage: python make_sheets.py
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
SEED = "ad-review-verification-2026-12-09"


def order(ids: list[str]) -> list[str]:
    """Deterministic pseudo-random order from the seed."""
    return sorted(ids, key=lambda i: hashlib.sha256((SEED + i).encode()).hexdigest())


def main() -> None:
    """Write the sheets and their keys."""
    recs = {r["record_id"]: r for r in csv.DictReader((REVIEW / "records" / "records.csv").open())}
    s1 = []
    for sub in ("stage1", "stage1b"):
        p = REVIEW / "screening" / sub / "decisions.csv"
        if p.exists():
            s1 += list(csv.DictReader(p.open()))
    fwd = order([r["record_id"] for r in s1 if r.get("decision") != "exclude"])[:100]
    exc = order([r["record_id"] for r in s1 if r.get("decision") == "exclude"])[:100]
    dec1 = {r["record_id"]: r for r in s1}
    sample = order(fwd + exc)
    with (
        (HERE / "stage1_check.csv").open("w", newline="") as f,
        (HERE / "stage1_key.csv").open("w", newline="") as k,
    ):
        w = csv.writer(f)
        kw = csv.writer(k)
        w.writerow(
            [
                "record_id",
                "title",
                "year",
                "doi",
                "your_decision (include/unclear/exclude)",
                "your_criterion",
                "note",
            ]
        )
        kw.writerow(["record_id", "ai_decision", "ai_criterion"])
        for i in sample:
            r = recs[i]
            w.writerow([i, r["title"], r["year"], r["doi"], "", "", ""])
            kw.writerow([i, dec1[i].get("decision"), dec1[i].get("criterion", "")])
    s2 = list(csv.DictReader((REVIEW / "screening" / "stage2" / "decisions.csv").open()))
    inc = order([r["record_id"] for r in s2 if r["decision"] == "include"])[:20]
    ex2 = order([r["record_id"] for r in s2 if r["decision"] == "exclude"])[:20]
    dec2 = {r["record_id"]: r for r in s2}
    with (
        (HERE / "stage2_check.csv").open("w", newline="") as f,
        (HERE / "stage2_key.csv").open("w", newline="") as k,
    ):
        w = csv.writer(f)
        kw = csv.writer(k)
        w.writerow(
            [
                "record_id",
                "title",
                "year",
                "doi",
                "your_decision (include/exclude)",
                "your_criterion",
                "note",
            ]
        )
        kw.writerow(["record_id", "ai_decision", "ai_criterion"])
        for i in order(inc + ex2):
            r = recs[i]
            w.writerow([i, r["title"], r["year"], r["doi"], "", "", ""])
            kw.writerow([i, dec2[i]["decision"], dec2[i]["criterion"]])
    ext = {
        json.loads(x)["record_id"]: json.loads(x)
        for x in (REVIEW / "extraction" / "extraction.jsonl").read_text().splitlines()
        if x.strip()
    }
    pick = order([i for i, e in ext.items() if e.get("arm") == "core"])[:15]
    fields = ["scale", "data_source", "task", "open_data", "open_code"]
    with (HERE / "extraction_check.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["record_id", "title", "doi", "field", "ai_value", "correct? (yes/no)", "your_value"]
        )
        for i in pick:
            e = ext[i]
            rows = [(fl, e.get(fl)) for fl in fields]
            d, c = e.get("diagnosis") or {}, e.get("calibration") or {}
            rows += (
                [
                    ("diagnosis.causes", d.get("causes")),
                    ("diagnosis.fault_truth", d.get("fault_truth")),
                ]
                if d
                else []
            )
            rows += (
                [
                    ("calibration.model", c.get("model")),
                    ("calibration.independent_validation", c.get("independent_validation")),
                ]
                if c
                else []
            )
            for item in ["D1", "D3", "C1", "C2", "C3"]:
                v = (e.get("appraisal") or {}).get(item)
                if v and v != "n/a":
                    rows.append((f"appraisal.{item}", v))
            for fl, v in rows:
                w.writerow([i, recs[i]["title"], recs[i]["doi"], fl, v, "", ""])
    print("stage1", len(sample), "stage2", len(inc + ex2), "extraction studies", len(pick))


if __name__ == "__main__":
    main()
