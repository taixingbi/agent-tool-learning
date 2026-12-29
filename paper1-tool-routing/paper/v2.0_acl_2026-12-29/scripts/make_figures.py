"""Figures of the ACL draft, drawn only from results/ACL6_analysis.json (no new statistics).

  <python with matplotlib + numpy> paper1-tool-routing/paper/v2.0_acl_2026-12-29/scripts/make_figures.py

Static print figures (PDF). Colour: the first three slots of the reference categorical palette, the set validated for
any chart form (worst-pair CVD dE 12.6, normal-vision dE 23.0 on white); every series is also labelled directly or in a
legend, so identity never depends on colour alone.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[4]
A = json.loads((ROOT / "results/ACL6_analysis.json").read_text())
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)
C1, C2, C3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
                     "axes.axisbelow": True, "legend.frameon": False})
FAMS = (("qwen", "Qwen2.5-1.5B"), ("granite", "Granite 3.1 2B"))


def pt(fam, arm, m):
    d = A["levels"][fam][arm][m]
    return d["point"], d["ci95"]


# ---- Figure: three dimensions per intervention
arms = (("R0", "Base"), ("R3", "GEPA"), ("R4", "SFT"), ("R5", "HN SFT"))
mets = (("forced", "Tool selection\n(forced-choice acc., %)"), ("auroc", "Call decision\n(AUROC of $S_1$, ×100)"),
        ("call_rate", "Criterion\n(call rate, %)"))
fig, axs = plt.subplots(1, 3, figsize=(6.3, 1.9))
for ax, (m, title) in zip(axs, mets):
    for j, ((fam, fname), col, off) in enumerate(zip(FAMS, (C1, C2), (-0.12, 0.12))):
        xs, ys, lo, hi = [], [], [], []
        for i, (arm, _) in enumerate(arms):
            p, ci = pt(fam, arm, m)
            xs.append(i + off), ys.append(p), lo.append(p - ci[0]), hi.append(ci[1] - p)
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="o", ms=4, color=col, ecolor=col, elinewidth=1, capsize=0,
                    label=fname, markeredgecolor="white", markeredgewidth=0.6)
    ax.set_xticks(range(len(arms)), [a[1] for a in arms])
    ax.set_title(title, fontsize=7.5, color=INK)
    ax.grid(axis="x", visible=False)
axs[0].legend(loc="lower right", fontsize=6.5, handletextpad=0.2)
fig.tight_layout(w_pad=1.2)
fig.savefig(FIG / "fig_dimensions.pdf")
plt.close(fig)

# ---- Figure: joint accuracy vs NO_CALL prevalence
series = (("R2", "Base + cal. $\\tau$", C1), ("R4", "Standard SFT", C2), ("R5", "Hard-negative SFT", C3))
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.1), sharey=True)
for ax, (fam, fname) in zip(axs, FAMS):
    pv = A["prevalence"][fam]
    ends = []
    for arm, lab, col in series:
        ps = sorted(float(p) for p in pv[arm])
        y = [pv[arm][str(p)]["joint"]["point"] for p in ps]
        lo = [pv[arm][str(p)]["joint"]["ci95"][0] for p in ps]
        hi = [pv[arm][str(p)]["joint"]["ci95"][1] for p in ps]
        ax.fill_between(ps, lo, hi, color=col, alpha=0.15, linewidth=0)
        ax.plot(ps, y, color=col, linewidth=1.5)
        ax.plot([ps[-1]], [y[-1]], "o", color=col, ms=3)
        ends.append([y[-1], lab])
    ends.sort()                                   # spread end labels at least 4.5 points apart
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 4.5)
    for yv, lab in ends:
        ax.text(1.03, yv, lab, color=INK, fontsize=6.5, va="center")
    ax.set_xlim(0, 1)
    ax.set_title(fname, fontsize=7.5, color=INK)
    ax.set_xlabel("NO_CALL prevalence $p$")
axs[0].set_ylabel("Joint accuracy (%)")
fig.tight_layout(w_pad=7.5)
fig.subplots_adjust(right=0.84)
fig.savefig(FIG / "fig_prevalence.pdf")
plt.close(fig)

# ---- Figure: random vs hard candidate lists
arms3 = (("R0", "Base", C1), ("R4", "Standard SFT", C2), ("R5", "Hard-negative SFT", C3))
mets3 = (("auroc", "AUROC of $S_1$ (×100)"), ("call_acc", "CALL accuracy (%)"), ("nocall_acc", "NO_CALL accuracy (%)"))
fig, axs = plt.subplots(2, 3, figsize=(6.3, 3.1), sharey="col")
for r, (fam, fname) in enumerate(FAMS):
    for c, (m, title) in enumerate(mets3):
        ax = axs[r, c]
        for k, (arm, lab, col) in enumerate(arms3):
            vals = [A["subsets"][fam][arm][f"construction_{s}"][m]["point"] for s in ("rand", "hard")]
            xs = [g + (k - 1) * 0.26 for g in (0, 1)]
            ax.bar(xs, vals, width=0.24, color=col, edgecolor="white", linewidth=1, label=lab)
            for x, v in zip(xs, vals):
                ax.text(x, v + 1.5, f"{v:.0f}", ha="center", fontsize=5.5, color=INK)
        ax.set_xticks([0, 1], ["random lists", "hard lists"])
        ax.set_ylim(0, 108)
        ax.grid(axis="x", visible=False)
        if r == 0:
            ax.set_title(title, fontsize=7.5, color=INK)
        if c == 0:
            ax.set_ylabel(fname)
axs[0, 0].legend(loc="upper center", bbox_to_anchor=(1.75, 1.42), ncol=3, fontsize=6.5)
fig.tight_layout(h_pad=0.8)
fig.savefig(FIG / "fig_construction.pdf")
plt.close(fig)
print("wrote", sorted(p.name for p in FIG.glob("*.pdf")))
