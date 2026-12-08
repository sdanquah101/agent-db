"""Compare the two screening passes: agreement table, Cohen's kappa, the disagreements.

Usage::

    python docs/review/screening/agreement.py <pass1-directory> <pass2-directory>

Each directory holds ``*.jsonl`` files of decisions, one JSON object per record with
``record_id``, ``decision`` (include, exclude or unclear), ``criterion`` and ``reason``.
Prints the three-by-three table, raw agreement and kappa on the three decisions, and the
same after ``unclear`` is counted with ``include`` (both go forward to full text, so that
is the agreement that decides a record's fate at this stage).
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

DECISIONS = ("include", "unclear", "exclude")


def load(folder: Path) -> dict[str, dict]:
    """Record identifier -> decision object, from every file of one pass.

    Raises:
        ValueError: on a decision outside the three allowed, or a record decided twice.
    """
    out: dict[str, dict] = {}
    for path in sorted(folder.glob("*.jsonl")):
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                d = json.loads(line)
                if d["decision"] not in DECISIONS:
                    raise ValueError(f"{path.name}: decision {d['decision']!r}")
                if d["record_id"] in out:
                    raise ValueError(f"{path.name}: {d['record_id']} decided twice")
                out[d["record_id"]] = d
    return out


def kappa(pairs: list[tuple[str, str]]) -> float:
    """Cohen's kappa for two raters' labels; 1.0 when both always give one same label."""
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    first, second = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(first[k] * second[k] for k in first) / (n * n)
    return 1.0 if expected == 1.0 else (observed - expected) / (1.0 - expected)


def forward(decision: str) -> str:
    """Include and unclear both go forward to full text."""
    return "exclude" if decision == "exclude" else "forward"


def main(first: Path, second: Path) -> None:
    """Print the agreement between the two passes."""
    a, b = load(first), load(second)
    if set(a) != set(b):
        raise ValueError(f"records differ: {len(set(a) ^ set(b))} decided by one pass only")
    pairs = [(a[r]["decision"], b[r]["decision"]) for r in sorted(a)]
    table = Counter(pairs)
    print(f"{len(pairs)} records")
    print("pass 1 \\ pass 2 " + "".join(f"{d:>9}" for d in DECISIONS))
    for x in DECISIONS:
        print(f"{x:>15} " + "".join(f"{table[(x, y)]:>9}" for y in DECISIONS))
    print(f"three decisions: agreement {sum(x == y for x, y in pairs) / len(pairs):.3f}, "
          f"kappa {kappa(pairs):.3f}")  # fmt: skip
    two = [(forward(x), forward(y)) for x, y in pairs]
    print(f"forward or exclude: agreement {sum(x == y for x, y in two) / len(two):.3f}, "
          f"kappa {kappa(two):.3f}")  # fmt: skip


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
