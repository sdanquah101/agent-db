"""Draw the two figures of the project report.

Figure 1 is a block diagram of the bench. Figure 2 plots P0's exact attribution by fault
level from the Level 0-5 sweep (docs/milestones.md, Milestone 6). The numbers are typed in
from that record; nothing is read from runs/ or truth_store/.
Usage: python docs/project_report/make_figures.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "figures"
INK = "#1f2328"
MUTED = "#57606a"
BLUE = "#2f6fb0"
FILL = "#e8f0fa"
GREY = "#f2f2f2"


def box(
    ax: plt.Axes, x: float, y: float, w: float, h: float, title: str, body: str, fill: str = FILL
) -> None:
    """One rounded box with a bold title and a smaller body."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc=fill, ec=BLUE, lw=1.2
        )
    )
    ax.text(
        x + w / 2,
        y + h - 0.035,
        title,
        ha="center",
        va="top",
        fontsize=9.5,
        fontweight="bold",
        color=INK,
    )
    ax.text(
        x + w / 2,
        y + h - 0.085,
        body,
        ha="center",
        va="top",
        fontsize=7.6,
        color=MUTED,
        linespacing=1.35,
    )


def arrow(ax: plt.Axes, x0: float, y0: float, x1: float, y1: float) -> None:
    """A plain arrow between boxes."""
    ax.annotate(
        "", xy=(x1, y1), xytext=(x0, y0), arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.1}
    )


def figure1() -> None:
    """Block diagram: real data -> simulator -> runs -> workflows -> evaluation."""
    fig, ax = plt.subplots(figsize=(9.6, 6.0))
    ax.set_xlim(-0.01, 1.01)
    ax.set_ylim(0, 1)
    ax.axis("off")
    box(
        ax,
        0.00,
        0.62,
        0.28,
        0.34,
        "Real data (anchor/)",
        "Muscatine WRRF (daily + SCADA)\nILRI farm digesters\nHellmann lab reactor\n"
        "Harvard (read in place)\nTisocco statistics (Plant A)",
    )
    box(
        ax,
        0.33,
        0.62,
        0.30,
        0.34,
        "Simulator (sim/)",
        "ADM1 + 4 extensions (truth model)\nPlants A, B, C\nInfluent generator\n"
        "Observation model, tiers A/B/C\nFault injection (17 types)",
    )
    box(
        ax,
        0.68,
        0.62,
        0.32,
        0.34,
        "Generated runs (117 cells)",
        "runs/<id>/  (visible)\nobservations, redacted manifest,\ncalls.jsonl\n\n"
        "truth_store/<id>/  (hidden)\ntrue parameters, states,\nfault and answer key",
        fill=GREY,
    )
    box(
        ax,
        0.33,
        0.04,
        0.30,
        0.44,
        "Workflows in the jail",
        "P0 scripted pipeline\nP1 one LLM agent\nP2 seven roles\n\n"
        "See only runs/<id>/;\ncall tools only through\nthe registry",
    )
    box(
        ax,
        0.68,
        0.04,
        0.32,
        0.44,
        "Tool registry (tools/)",
        "19 frozen tools v1.0\n(+ declared_background)\n\nBudgets: simulator evaluations,\n"
        "wall clock, assay units\n\nEvery call logged",
    )
    box(
        ax,
        0.00,
        0.04,
        0.28,
        0.44,
        "Evaluation (eval/)",
        "Reads the logs, the final\nstate and the answer key\n\n127 columns per run:\n"
        "attribution, prediction,\nefficiency, reliability",
        fill=GREY,
    )
    arrow(ax, 0.28, 0.79, 0.33, 0.79)
    arrow(ax, 0.63, 0.79, 0.68, 0.79)
    arrow(ax, 0.74, 0.62, 0.56, 0.48)
    arrow(ax, 0.63, 0.30, 0.68, 0.30)
    arrow(ax, 0.68, 0.22, 0.63, 0.22)
    arrow(ax, 0.33, 0.26, 0.28, 0.26)
    fig.savefig(OUT / "fig1_bench_overview.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def figure2() -> None:
    """P0 exact attribution by fault level, Level 0-5 sweep (78 cells, one seed)."""
    rows = [
        ("Level 0  clean", 5, 6),
        ("Level 1  clean + noise", 5, 6),
        ("Level 2  sensor", 5, 21),
        ("Level 3  influent (feed)", 0, 21),
        ("Level 4  state", 0, 14),
        ("Level 5  parameter", 2, 10),
    ]
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    labels = [r[0] for r in rows][::-1]
    share = [r[1] / r[2] for r in rows][::-1]
    text = [f"{r[1]} of {r[2]}" for r in rows][::-1]
    ys = range(len(rows))
    ax.barh(list(ys), [1] * len(rows), color="#eeeeee", height=0.55)
    ax.barh(list(ys), share, color=BLUE, height=0.55)
    for y, s, t in zip(ys, share, text, strict=True):
        ax.text(max(s, 0) + 0.015, y, t, va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(ys), labels, fontsize=8.5)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"], fontsize=8)
    ax.set_xlabel("Cells where P0's answer was exactly right", fontsize=8.5, color=MUTED)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(
        "P0, Level 0\u20135 sweep: exact attribution by fault level (78 cells, one seed)",
        fontsize=9.5,
        loc="left",
        color=INK,
    )
    fig.savefig(OUT / "fig2_p0_by_level.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    figure1()
    figure2()
