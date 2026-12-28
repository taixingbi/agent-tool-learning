"""Manuscript v1.2 (D-105): fig12, post hoc sensitivity of the nine confirm3 contrasts to the frozen F2 exclusions.

  python make_sensitivity_figure.py   (reads results/F2_sensitivity.json, writes ../figures/fig12_sensitivity.*)

Same style as fig11 (make_e1_figure.py): validated categorical slots 1-3 in fixed order, one hue per subset, neutral
inks, 95 % CIs as whiskers, two panels because the input-side and post-training contrasts differ by an order of
magnitude (one x-axis per panel, no dual axis). Static figure: axis labels and the table in the text stand in for a
table view.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]
F2 = json.loads((ROOT / "results/F2_sensitivity.json").read_text())["contrasts"]["confirm3"]
FIG = HERE / "figures"

S1, S2, S3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "text.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path", "pdf.fonttype": 42,
    "axes.grid": False, "legend.frameon": False})

LABELS = {"C1": "7B self-optimized skill − P0", "C2": "7B transferred rewrite − P0", "C3": "7B frozen threshold − P0",
          "C4": "7B length-matched control − P0", "C5": "1.5B error-driven descriptions − base", "C6": "1.5B error-driven prompt − base",
          "C7": "SFT − 1.5B base", "C8": "SFT − base + descriptions", "C9": "SFT (1.5B) − 7B P0"}
SUBSETS = [("S0_full", "full set (registered)", S1, 0.22), ("S7_minus_all_flags", "excluding ambiguity and heuristic flags", S2, 0.0),
           ("S3a_minus_familiar_gold", "excluding training-set gold tools", S3, -0.22)]
PANELS = [("Input side", ["C1", "C2", "C3", "C4", "C5", "C6"], (-4, 8)), ("Post-training and cross-scale", ["C7", "C8", "C9"], (-3, 21))]


def main():
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.0), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 1.0})
    for ax, (title, keys, xl) in zip(axes, PANELS):
        n = len(keys)
        for i, k in enumerate(keys):
            y = n - 1 - i
            for s, _, c, dy in SUBSETS:
                v = F2[k]["subsets"][s]["joint"]
                lo, hi = v["ci95_pp"]
                ax.plot([lo, hi], [y + dy] * 2, color=c, linewidth=1.4, solid_capstyle="round")
                ax.plot([v["diff_pp"]], [y + dy], "o", color=c, markersize=5, markeredgecolor="white", markeredgewidth=0.8, zorder=3)
        ax.axvline(0, color=INK2, linewidth=0.8)
        ax.axvline(3, color=INK2, linewidth=0.8, linestyle=(0, (3, 2)))
        ax.text(3, n - 0.45, "+3 pp MME", fontsize=6.8, color=INK2, ha="left", va="bottom")
        ax.set_yticks(range(n))
        ax.set_yticklabels([LABELS[k] for k in reversed(keys)])
        ax.set_ylim(-0.6, n - 0.2)
        ax.set_xlim(*xl)
        ax.xaxis.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.set_xlabel("Δ joint accuracy (pp, 95 % CI)")
        ax.set_title(title, loc="left", fontweight="bold")
    handles = [Line2D([0], [0], color=c, marker="o", markersize=5, markeredgecolor="white", linewidth=1.4, label=lab) for _, lab, c, _ in SUBSETS]
    fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.15))
    for ext in ("svg", "pdf"):
        fig.savefig(FIG / f"fig12_sensitivity.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


if __name__ == "__main__":
    main()
