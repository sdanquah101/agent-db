"""Combine the extraction forms of the third round (studies included under amendment A11).

Usage::

    python docs/review/extraction/round3_combine.py <work>

``<work>`` is a folder outside the repository that holds ``x3/batches`` (which study is in
which batch), ``x3/fill`` (the extracting pass's lines) and ``x3/check`` (the checking
pass's corrected lines). The script refuses to run unless every study included in the
third full-text round (``screening/stage2d/decisions.csv``) has exactly one line from each
pass. It writes, in ``docs/review/extraction/round3/``:

- ``fill.jsonl`` — the extracting pass, one line per study;
- ``extraction.jsonl`` — the checked lines, with each correction recorded;
- ``index.csv`` — batch, study, arm, task, kind of document as the checking pass noted
  it, number of fields the checking pass changed, number it kept but marked as unsure.

The lines are kept apart from ``extraction.jsonl`` of version 1 so that the tables of
version 1 can still be reproduced; version 2 of the report reads both.
"""

from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
OUT = HERE / "round3"
KINDS = ["doctoral thesis", "master's thesis", "technical report", "book chapter", "preprint"]


def lines(path: Path) -> list[dict]:
    """The JSON lines of a file."""
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def kind_of(note: str) -> str:
    """The kind of document named in the note, '' for an article or conference paper.

    The first kind in ``KINDS`` that the note names: a thesis that embeds preprints is a
    thesis.
    """
    low = note.lower().replace("\u2019", "'")
    low = low.replace("phd thesis", "doctoral thesis").replace("msc thesis", "master's thesis")
    low = low.replace("master thesis", "master's thesis").replace(
        "masters thesis", "master's thesis"
    )
    return next((k for k in KINDS if k in low), "")


def main(work: Path) -> None:
    """Check completeness, write the combined files and print the summary."""
    with (REVIEW / "screening" / "stage2d" / "decisions.csv").open(
        encoding="utf-8", newline=""
    ) as fh:
        included = {
            r["record_id"]: r["arm"]
            for r in csv.DictReader(fh)
            if r["decision"] == "include" and r["group"] in ("forward", "citation")
        }
    fill, check, index = [], [], []
    for batch in sorted((work / "x3" / "batches").glob("x*.json")):
        studies = json.loads(batch.read_text(encoding="utf-8"))
        first = {d["record_id"]: d for d in lines(work / "x3" / "fill" / (batch.stem + ".jsonl"))}
        second = {d["record_id"]: d for d in lines(work / "x3" / "check" / (batch.stem + ".jsonl"))}
        for study in studies:
            rid = study["record_id"]
            if rid not in first or rid not in second:
                sys.exit(f"{batch.stem}: {rid} is missing from a pass")
            fill.append(first[rid])
            check.append(second[rid])
            corrections = second[rid]["corrections"]
            changed = sum(1 for c in corrections if c["was"] != c["now"])
            index.append(
                [
                    batch.stem,
                    rid,
                    study["arm"],
                    second[rid]["task"],
                    kind_of(str(second[rid]["note"])),
                    changed,
                    len(corrections) - changed,
                ]
            )
    done = {d["record_id"] for d in check}
    if done != set(included) or len(check) != len(included):
        sys.exit(f"extracted {len(done)} studies, included {len(included)}: sets differ")
    OUT.mkdir(exist_ok=True)
    for name, rows in (("fill.jsonl", fill), ("extraction.jsonl", check)):
        with (OUT / name).open("w", encoding="utf-8") as fh:
            for d in rows:
                fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    with (OUT / "index.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(
            ["batch", "record_id", "arm", "task", "document_kind", "changed", "kept_unsure"]
        )
        writer.writerows(index)

    count = collections.Counter
    core = [d for d in check if d["arm"] == "core"]
    print(f"studies: {len(check)} ({len(core)} core, {len(check) - len(core)} scoping arm)")
    print("task (core):", dict(count(d["task"] for d in core)))
    print("scale (core):", dict(count(str(d["scale"]).split(" (")[0] for d in core)))
    print("data source (core):", dict(count(str(d["data_source"]).split(" (")[0] for d in core)))
    print("document kind:", dict(count(i[4] or "article or conference paper" for i in index)))
    changed = [i[5] for i in index]
    print(
        f"fields changed by the checking pass: {sum(changed)} in "
        f"{sum(1 for n in changed if n)} of {len(changed)} studies; "
        f"kept but marked unsure: {sum(i[6] for i in index)}"
    )
    fields = count(c["field"] for d in check for c in d["corrections"] if c["was"] != c["now"])
    print("fields changed most:", fields.most_common(8))
    first = {d["record_id"]: d for d in fill}
    keys = ["task", "scale", "data_source", "arm"] + [f"{p}{i}" for p in "DC" for i in range(1, 8)]
    moved = count()
    for d in check:
        for key in keys:
            a = d["appraisal"][key] if key[1:].isdigit() else d[key]
            b = (
                first[d["record_id"]]["appraisal"][key]
                if key[1:].isdigit()
                else first[d["record_id"]][key]
            )
            moved[key] += a != b
    print(
        "coded answers changed by the checking pass:",
        {k: v for k, v in moved.items() if v} or "none",
    )
    for part, items in (
        ("calibration", [f"C{i}" for i in range(1, 8)]),
        ("diagnosis", [f"D{i}" for i in range(1, 8)]),
    ):
        has = [d for d in core if d[part] is not None]
        print(f"appraisal, {part} part ({len(has)} studies):")
        for item in items:
            print("  ", item, dict(count(d["appraisal"][item] for d in has)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
