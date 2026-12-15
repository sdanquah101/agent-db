"""Build the Zenodo deposit of the review as one zip file.

The zip holds the whole of docs/review/ (except this folder and caches) under one top
folder, with the deposit README and draft metadata at its root, the PRISMA flow diagram
copied to the root, and MANIFEST.csv giving the size and SHA-256 of every file.

It refuses to build if the tree holds a file type that could be a publisher's text (PDF,
plain text or HTML outside paper/), or a JSON line with an "abstract" field.

Usage: python docs/review/zenodo/build_package.py <output.zip>
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
TOP = "AD-review-v2"
SKIP_DIRS = {"__pycache__", "zenodo", "v1_check"}
FORBIDDEN = {".txt", ".html", ".htm", ".xml"}


def files() -> list[Path]:
    """Every file of docs/review/ to deposit, sorted."""
    out = []
    for p in sorted(REVIEW.rglob("*")):
        rel = p.relative_to(REVIEW)
        if not p.is_file() or set(rel.parts[:-1]) & SKIP_DIRS or rel.parts[0] in SKIP_DIRS:
            continue
        out.append(p)
    return out


def check(paths: list[Path]) -> None:
    """Stop on anything that could be a publisher's abstract or full text."""
    for p in paths:
        rel = p.relative_to(REVIEW)
        if p.suffix.lower() in FORBIDDEN or (
            p.suffix.lower() == ".pdf" and rel.parts[0] != "paper"
        ):
            raise SystemExit(f"refusing: {rel} may be a full text")
        if p.suffix == ".jsonl":
            for line in p.read_text().splitlines():
                if line.strip() and "abstract" in json.loads(line):
                    raise SystemExit(f"refusing: {rel} holds an abstract field")


def main() -> None:
    """Write the zip."""
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    paths = files()
    check(paths)
    extra = {
        "README.md": (HERE / "README_deposit.md").read_bytes(),
        "zenodo_metadata.json": (HERE / "zenodo_metadata.json").read_bytes(),
        "PRISMA_flow_diagram.png": (REVIEW / "paper/figures_v2/fig1_prisma.png").read_bytes(),
        "PRISMA_flow_diagram.pdf": (REVIEW / "paper/figures_v2/fig1_prisma.pdf").read_bytes(),
    }
    entries = [(str(p.relative_to(REVIEW)), p.read_bytes()) for p in paths]
    entries += list(extra.items())
    manifest = io.StringIO()
    w = csv.writer(manifest)
    w.writerow(["path", "bytes", "sha256"])
    for name, data in sorted(entries):
        w.writerow([name, len(data), hashlib.sha256(data).hexdigest()])
    with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(entries):
            z.writestr(f"{TOP}/{name}", data)
        z.writestr(f"{TOP}/MANIFEST.csv", manifest.getvalue())
    print(f"{len(entries) + 1} files written to {sys.argv[1]}")


if __name__ == "__main__":
    main()
