"""Figures for the review manuscript, drawn from the extraction and synthesis files.

Usage: python docs/review/paper/make_figures.py   (needs matplotlib)
"""

from __future__ import annotations

import collections
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(REVIEW / "synthesis"))
import synthesise as syn  # noqa: E402

OUT = HERE / "figures"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
CAT = ["#257de0", "#f47230", "#00b894"]
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK2,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def prisma() -> None:
    """Figure 1: PRISMA 2020 flow diagram (numbers from the screening files and report)."""
    fig, ax = plt.subplots(figsize=(7.2, 8.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 112)
    ax.axis("off")

    def box(x: float, y: float, w: float, h: float, text: str, bold: bool = False) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.4,rounding_size=1.2",
                fc="#ffffff",
                ec=AXIS,
                lw=1,
            )
        )
        ax.text(
            x + w / 2,
            y + h / 2,
            text,
            ha="center",
            va="center",
            fontsize=7.6,
            fontweight="bold" if bold else "normal",
            wrap=True,
        )

    def arrow(x1: float, y1: float, x2: float, y2: float) -> None:
        ax.annotate(
            "", (x2, y2), (x1, y1), arrowprops={"arrowstyle": "-|>", "color": INK2, "lw": 0.9}
        )

    for y, t in [(103, "Identification"), (70, "Screening"), (14, "Included")]:
        ax.text(1, y, t, rotation=90, va="center", fontsize=8.5, color=INK2, fontweight="bold")
    box(
        5,
        98,
        42,
        11,
        "Records from databases, 8 Dec 2026\nOpenAlex 6,431 · Scopus 5,523\nPubMed 1,211 · arXiv 59 (n = 13,224)",  # noqa: E501
    )
    box(55, 98, 42, 11, "Removed before screening\nDuplicates 5,982\nNot research reports 85")
    box(5, 82, 42, 9, "Records screened on title/abstract\n(n = 7,157; 1,890 on title alone)")
    box(55, 82, 42, 9, "Records excluded (n = 4,948)\nincl. prediction-only (E3), reviews (E7)")
    box(5, 66, 42, 9, "Reports sought for retrieval\n(n = 2,458, incl. 249 audit records)")
    box(55, 66, 42, 9, "Not retrieved or not finished\n(n = 2,022; listed for version 2)")
    box(
        5,
        46,
        42,
        13,
        "Reports assessed on full text\nOpen access 384\nRead through Consensus 81\n(n = 465)",
    )
    box(
        55,
        44,
        42,
        17,
        "Excluded at full text (n = 247)\nRecords sent forward 196: E2 89 · E3 12\nE4 10 · E5 8 · E9 7 · other 17 · arm X 53\nAudit records 51 (exclusion confirmed)\nPending second reading 24",  # noqa: E501
    )
    box(
        55,
        26,
        42,
        15,
        "Citation searching (OpenAlex)\nNew records 5,232 → 731 to full text\nOpen text for 27 of the 92 most likely\nIncluded 18 · excluded 9",  # noqa: E501
    )
    box(5, 26, 42, 11, "Included through Consensus,\nextraction pending (n = 49)")
    box(
        5,
        6,
        92,
        12,
        "Studies included and extracted: 163\nCore review 144 (diagnosis 53 · calibration 98 · both 10) · scoping arm 19 (18 studies)",  # noqa: E501
        bold=True,
    )
    for x, y1, y2 in [(26, 98, 91), (26, 82, 75), (26, 66, 59), (26, 46, 37)]:
        arrow(x, y1, x, y2)
    for y in [103.5, 86.5, 70.5, 52.5]:
        arrow(47, y, 55, y)
    arrow(26, 26, 26, 18)
    arrow(76, 26, 76, 18)
    fig.savefig(OUT / "fig1_prisma.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def evidence_map(studies: list[dict]) -> None:
    """Figure 2: cause considered against level of test (diagnosis studies)."""
    diag = [s for s in studies if s.get("arm") == "core" and s.get("diagnosis")]
    levels = syn.LEVELS
    grid = [[0] * 5 for _ in levels]
    for s in diag:
        i = levels.index(syn.level_of_test(s))
        for c in syn.causes_of(s):
            grid[i][syn.CAUSES.index(c)] += 1
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    vmax = max(max(r) for r in grid)
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            k = 0 if v == 0 else min(len(BLUE) - 1, 1 + int((len(BLUE) - 2) * v / vmax))
            ax.add_patch(
                plt.Rectangle(
                    (j + 0.03, len(levels) - 1 - i + 0.03),
                    0.94,
                    0.94,
                    fc="#f4f4f4" if v == 0 else BLUE[k],
                    ec="#ffffff",
                    lw=2,
                )
            )
            ax.text(
                j + 0.5,
                len(levels) - 1 - i + 0.5,
                str(v),
                ha="center",
                va="center",
                color="#ffffff" if k >= 4 else INK,
                fontsize=9,
            )
    ax.set_xlim(0, 5)
    ax.set_ylim(0, len(levels))
    ax.set_xticks([j + 0.5 for j in range(5)], syn.CAUSES)
    ax.set_yticks([len(levels) - 1 - i + 0.5 for i in range(len(levels))], levels)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(
        f"Diagnosis studies by cause considered and level of test (n = {len(diag)})",
        fontsize=9,
        color=INK,
        loc="left",
    )
    fig.savefig(OUT / "fig2_evidence_map.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def appraisal(studies: list[dict]) -> None:
    """Figure 3: appraisal answers per item, diagnosis and calibration."""
    core = [s for s in studies if s.get("arm") == "core"]
    labels = {
        "D1": "D1 test data separate",
        "D2": "D2 true cause independent",
        "D3": "D3 fault-free data reported",
        "D4": "D4 realistic faults",
        "D5": "D5 simple baseline",
        "D6": "D6 variability reported",
        "D7": "D7 reproducible",
        "C1": "C1 identifiability",
        "C2": "C2 held-out validation",
        "C3": "C3 parameter uncertainty",
        "C4": "C4 feed uncertainty",
        "C5": "C5 units and errors",
        "C6": "C6 vs default model",
        "C7": "C7 reproducible",
    }
    cols = [("yes", "#1757ac"), ("partly", "#84b9f3"), ("no", "#d9d9d9"), ("unclear", "#f4f4f4")]
    items = syn.APPRAISAL_D + syn.APPRAISAL_C
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    for row, item in enumerate(items):
        group = [s for s in core if s.get("diagnosis" if item[0] == "D" else "calibration")]
        cnt = collections.Counter(syn.low((s.get("appraisal") or {}).get(item)) for s in group)
        left = 0.0
        y = len(items) - row + (0.6 if item[0] == "D" else 0)
        for name, c in cols:
            w = 100 * cnt[name] / len(group)
            ax.barh(y, w, left=left, color=c, height=0.72, edgecolor="#ffffff", linewidth=1)
            if w >= 9:
                ax.text(
                    left + w / 2,
                    y,
                    f"{w:.0f}",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="#ffffff" if name == "yes" else INK,
                )
            left += w
    ys = [len(items) - r + (0.6 if it[0] == "D" else 0) for r, it in enumerate(items)]
    ax.set_yticks(ys, [labels[i] for i in items])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of studies (%): diagnosis n = 53, calibration n = 98")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec=AXIS if n == "unclear" else c) for n, c in cols]
    ax.legend(
        handles,
        [n for n, _ in cols],
        ncol=4,
        frameon=False,
        loc="lower center",
        bbox_to_anchor=(0.4, 1.0),
        fontsize=8,
    )
    fig.savefig(OUT / "fig3_appraisal.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def over_time(studies: list[dict], years: dict[str, str]) -> None:
    """Figure 4: core studies by period and task."""
    core = [s for s in studies if s.get("arm") == "core"]
    bins = [
        (0, 2004, "≤2004"),
        (2005, 2009, "2005\u201309"),
        (2010, 2014, "2010\u201314"),
        (2015, 2019, "2015\u201319"),
        (2020, 2022, "2020\u201322"),
        (2023, 2100, "2023\u201326"),
    ]
    series = [
        ("Diagnosis only", lambda s: s.get("diagnosis") and not s.get("calibration")),
        ("Calibration only", lambda s: s.get("calibration") and not s.get("diagnosis")),
        ("Both", lambda s: s.get("diagnosis") and s.get("calibration")),
    ]
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    bottoms = [0] * len(bins)
    for (name, pred), c in zip(series, CAT, strict=False):
        vals = []
        for lo, hi, _ in bins:
            vals.append(
                sum(1 for s in core if pred(s) and (y := syn.year_of(s, years)) and lo <= y <= hi)
            )
        ax.bar(
            range(len(bins)),
            vals,
            bottom=bottoms,
            color=c,
            width=0.62,
            label=name,
            edgecolor="#ffffff",
            linewidth=1.5,
        )
        bottoms = [b + v for b, v in zip(bottoms, vals, strict=False)]
    for i, b in enumerate(bottoms):
        ax.text(i, b + 0.8, str(b), ha="center", fontsize=8, color=INK)
    ax.set_xticks(range(len(bins)), [b[2] for b in bins])
    ax.set_ylabel("Core studies")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.savefig(OUT / "fig4_over_time.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Draw all figures."""
    OUT.mkdir(exist_ok=True)
    studies = syn.load()
    import csv

    years = {r["record_id"]: r["year"] for r in csv.DictReader(syn.RECORDS.open())}
    years.update({r["cand_id"]: r["year"] for r in csv.DictReader(syn.CANDIDATES.open())})
    prisma()
    evidence_map(studies)
    appraisal(studies)
    over_time(studies, years)
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
