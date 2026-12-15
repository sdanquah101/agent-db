# ruff: noqa: E501
"""Figures for version 2 of the review.

Figure 1 (PRISMA 2020 flow diagram) is drawn from report/v2/flow_counts.csv; figures 2 to
4 are drawn by the functions of version 1 (make_figures.py) from the studies of version 2
(synthesis/synthesise_v2.py). Written to paper/figures_v2/.

Usage: python docs/review/paper/make_figures_v2.py   (needs matplotlib)
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REVIEW / "synthesis"))
sys.path.insert(0, str(REVIEW / "report"))
import make_figures as mf  # noqa: E402
import synthesise_v2 as sv  # noqa: E402
from flow_v2 import SECOND_REPORTS  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

plt = mf.plt
syn = mf.syn
OUT = HERE / "figures_v2"


def counts() -> dict[str, int]:
    """Flow counts by box name."""
    with (REVIEW / "report" / "v2" / "flow_counts.csv").open() as f:
        return {r["box"]: int(r["count"]) for r in csv.DictReader(f)}


def excl(c: dict[str, int], label: str) -> str:
    """'E2 101 · X3 45 · ...' for one group of full-text exclusions."""
    items = [
        (k.split("excluded ")[1], v) for k, v in c.items() if k.startswith(f"{label}:   excluded ")
    ]
    items.sort(key=lambda x: -x[1])
    parts = [f"{k} {v:,}" for k, v in items]
    lines, cur = [], []
    for p in parts:
        cur.append(p)
        if len(cur) == 4:
            lines.append(" · ".join(cur))
            cur = []
    if cur:
        lines.append(" · ".join(cur))
    return "\n".join(lines)


def prisma() -> None:
    """Figure 1: PRISMA 2020 flow diagram, version 2."""
    c = counts()
    fig, ax = plt.subplots(figsize=(8.6, 10.6))
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 132)
    ax.axis("off")

    def box(
        x: float, y: float, w: float, h: float, text: str, bold: bool = False, shade: bool = False
    ) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.4,rounding_size=1.0",
                fc="#f2f6fb" if shade else "#ffffff",
                ec=mf.AXIS,
                lw=1,
            )
        )
        ax.text(
            x + w / 2,
            y + h / 2,
            text,
            ha="center",
            va="center",
            fontsize=6.9,
            fontweight="bold" if bold else "normal",
            linespacing=1.35,
        )

    def arrow(x1: float, y1: float, x2: float, y2: float) -> None:
        ax.annotate(
            "", (x2, y2), (x1, y1), arrowprops={"arrowstyle": "-|>", "color": mf.INK2, "lw": 0.8}
        )

    ax.text(4, 130, "Database searches", fontsize=8, fontweight="bold", color=mf.INK)
    ax.text(84, 130, "Citation searching", fontsize=8, fontweight="bold", color=mf.INK)
    for y, t in [(117, "Identification"), (80, "Screening"), (16, "Included")]:
        ax.text(0.5, y, t, rotation=90, va="center", fontsize=8, color=mf.INK2, fontweight="bold")

    dup = 13224 - c["records after duplicates removed"]
    # identification
    box(
        4,
        112,
        36,
        14,
        "Records identified, 8 Dec 2026\nOpenAlex 6,431 · Scopus 5,523\nPubMed 1,211 · arXiv 59\n(n = 13,224)",
    )
    box(
        44,
        112,
        34,
        14,
        f"Removed before screening\nDuplicates {dup:,}\nNot research reports (A4) {c['set aside: not a research report (A4)']:,}",
    )
    box(
        84,
        112,
        34,
        14,
        f"Records from reference lists\nand citing works of included\nstudies (OpenAlex)\nbackward 3,709 · forward 1,523\n(n = {c['records found by citation searching']:,})",
    )
    # screening
    box(
        4,
        92,
        36,
        12,
        f"Records screened on title\nand abstract (n = {c['records screened on title and abstract']:,};\n{c['  of which on title alone (no abstract)']:,} on title alone)",
    )
    box(
        44,
        90,
        34,
        16,
        f"Records excluded (n = {c['database records excluded at title and abstract (after A10)']:,})\nat first screening {c['excluded at stage 1']:,}\non an abstract found later (A10)\n{c['  of which excluded on the abstract']:,}; audit records sent on 2",
    )
    box(
        84,
        92,
        34,
        12,
        f"Records screened on title and\nabstract (n = {c['records found by citation searching']:,})\nexcluded {c['excluded on title and abstract']:,} + {c['  excluded on the abstract']:,} (A10)",
    )
    box(
        4,
        76,
        36,
        9,
        f"Reports sought for retrieval\n(n = {c['database reports sought for retrieval'] - 2:,})",
    )
    box(
        44,
        72,
        34,
        15,
        f"Reports not retrieved (n = {c['database: reports not retrieved (total)']:,})\nno copy obtained {c['database: not retrieved, not obtained']:,}\nread, assessment not\ncompleted {c['database: not retrieved, read, assessment not completed']:,}\ncopy unusable or other work {c['database: not retrieved, copy unusable or a different work']:,}",
    )
    box(
        84,
        76,
        34,
        9,
        f"Reports sought for retrieval\n(n = {c['citation reports sought for retrieval']:,})",
    )
    box(
        84,
        61,
        34,
        11,
        f"Reports not retrieved (n = {c['citation: reports not retrieved (total)']:,})\nno copy obtained {c['citation: not retrieved, not obtained']:,}\nother work {c['citation: not retrieved, copy unusable or a different work']:,}",
    )
    box(
        4,
        56,
        36,
        12,
        f"Reports assessed for eligibility\n(n = {c['database: reports assessed for eligibility']:,})\nopen copies, rounds 1 and 3;\nthrough Consensus (A8)",
    )
    box(
        44,
        50,
        34,
        18,
        f"Reports excluded (n = {c['database: excluded']:,})\n" + excl(c, "database"),
    )
    box(
        84,
        45,
        34,
        10,
        f"Reports assessed for eligibility\n(n = {c['citation: reports assessed for eligibility']:,})",
    )
    box(
        92,
        30,
        26,
        11,
        f"Reports excluded (n = {c['citation: excluded']:,})\n" + excl(c, "citation"),
    )
    # audit
    box(
        44,
        31,
        34,
        15,
        f"Audit of exclusions (not in the flow)\n249 exclusions drawn at random\n(190 on abstract, 59 on title)\nread in full: {c['audit sample: reports assessed for eligibility']} · eligible: 0\n26 title exclusions re-screened\non an abstract: 2 not confirmed",
        shade=True,
    )
    # included
    box(
        4,
        4,
        114,
        20,
        f"Included: {c['studies included (second reports counted once)']} studies in {c['reports included']} reports\n"
        f"Core review {c['  core studies']} studies ({c['  core reports']} reports) · scoping arm {c['  scoping-arm studies']} studies ({c['  scoping-arm reports']} reports)\n"
        f"from database searches {c['database: included']} reports · found only by citation searching {c['citation: included']} reports\n"
        f"Data extracted: {c['studies with an extraction form']} studies ({c['reports with an extraction form']} reports)\n"
        f"Included without extracted data: {c['reports included, data not extracted (no stored text)']} reports read through Consensus, no copy found",
        bold=True,
    )
    arrow(22, 112, 22, 104)
    arrow(22, 92, 22, 85)
    arrow(22, 76, 22, 68)
    arrow(22, 56, 22, 24)
    arrow(40, 119, 44, 119)
    arrow(40, 98, 44, 98)
    arrow(40, 80.5, 44, 80.5)
    arrow(40, 62, 44, 62)
    arrow(101, 112, 101, 104)
    arrow(101, 92, 101, 85)
    arrow(101, 76, 101, 72)
    arrow(101, 61, 101, 55)
    arrow(105, 45, 105, 41)
    arrow(88, 45, 88, 24)
    fig.savefig(OUT / "fig1_prisma.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / "fig1_prisma.pdf", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Draw the figures of version 2."""
    OUT.mkdir(exist_ok=True)
    mf.OUT = OUT
    forms, _ = sv.load()
    studies = [s for s in forms if s["record_id"] not in SECOND_REPORTS]
    years = {r["record_id"]: r["year"] for r in csv.DictReader(syn.RECORDS.open())}
    years.update({r["cand_id"]: r["year"] for r in csv.DictReader(syn.CANDIDATES.open())})
    prisma()
    mf.evidence_map(studies)
    core = [s for s in studies if s.get("arm") == "core"]
    nd = len([s for s in core if s.get("diagnosis")])
    nc = len([s for s in core if s.get("calibration")])
    orig = plt.Axes.set_xlabel

    def label(self: object, text: str, *a: object, **k: object) -> object:
        if text.startswith("Share of studies"):
            text = f"Share of studies (%): diagnosis n = {nd}, calibration n = {nc}"
        return orig(self, text, *a, **k)

    plt.Axes.set_xlabel = label
    try:
        mf.appraisal(studies)
    finally:
        plt.Axes.set_xlabel = orig
    mf.over_time(studies, years)
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
