"""Manuscript v1.1 (D-104): fig11, the nine registered E1 contrasts on UTRB-v1, confirm2 and confirm3.

  python make_e1_figure.py   (from anywhere; reads results/E1_generalization.json, writes ../figures/fig11_*)

Same style as make_figures.py: validated categorical slots 1-3 in fixed order (one hue per evaluation set), neutral inks,
95 % CIs as whiskers, legend plus direct set labels on the first row. Two panels, because the input-side and post-training
contrasts differ by an order of magnitude; each panel has one x-axis (no dual axis).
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
G = json.loads((ROOT / "results/E1_generalization.json").read_text())["contrasts"]
FIG = HERE / "figures"

S1, S2, S3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "text.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path", "pdf.fonttype": 42,
    "axes.grid": False, "legend.frameon": False})

LABELS = {
    "C1_7B_Q2_vs_P0": "C1  7B self-optimized Q2 − P0", "C2_7B_P3T_vs_P0": "C2  7B transferred P3T − P0",
    "C3_7B_P0Cal_vs_P0": "C3  7B frozen threshold − P0", "C4_7B_QC2_vs_P0": "C4  7B clean control − P0",
    "C5_B_L3_vs_B_P0": "C5  1.5B description library − base", "C6_B_P3_vs_B_P0": "C6  1.5B prompt P3 − base",
    "C7_SFT_vs_B_P0": "C7  SFT − 1.5B base", "C8_SFT_vs_B_L3": "C8  SFT − base + library", "C9_SFT_vs_7B_P0": "C9  SFT (1.5B) − 7B P0",
}
SETS = [("utrb_v1", "UTRB-v1 (development)", S1, 0.22), ("confirm2", "confirm2 (sealed)", S2, 0.0),
        ("confirm3", "confirm3 (sealed, E1)", S3, -0.22)]
PANELS = [("Input side", list(LABELS)[:6], (-4, 4)), ("Post-training and cross-scale", list(LABELS)[6:], (-3, 21))]


def main():
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.0), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.95})
    for ax, (title, keys, xl) in zip(axes, PANELS):
        n = len(keys)
        for i, k in enumerate(keys):
            y = n - 1 - i
            for s, _, c, dy in SETS:
                v = G[k].get(s)
                if not v:
                    continue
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
    handles = [Line2D([0], [0], color=c, marker="o", markersize=5, markeredgecolor="white", linewidth=1.4, label=lab) for _, lab, c, _ in SETS]
    fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.15))
    for ext in ("svg", "pdf"):
        fig.savefig(FIG / f"fig11_e1_confirmation.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


if __name__ == "__main__":
    main()
