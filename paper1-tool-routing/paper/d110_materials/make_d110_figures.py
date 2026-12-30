"""D-110 manuscript-ready figures (separate from the v2.0 draft, which is not modified), from results/D110_analysis.json.

  <python with matplotlib> paper1-tool-routing/paper/d110_materials/make_d110_figures.py

Fig A: joint accuracy vs NO_CALL prevalence (reweighted from fixed class pools; simulated, not observed workloads),
       base + cal tau / standard SFT / hard-negative SFT, three families x two datasets.
Fig B: CALL vs NO_CALL accuracy trade-off per arm (base, base + tau, SFT, HN), three families x two datasets.
Palette: the first three validated categorical slots; every series is labelled.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
A = json.loads((ROOT / "results/D110_analysis.json").read_text())
C1, C2, C3, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True, "axes.edgecolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "legend.frameon": False, "pdf.fonttype": 42})
FAMS = (("qwen", "Qwen2.5-1.5B"), ("granite", "Granite 3.1 2B"), ("olmo", "OLMo 2 7B"))
DSN = (("apibank", "API-Bank (independent)"), ("acl7", "ACL-7 (fresh internal)"))

fig, axs = plt.subplots(2, 3, figsize=(6.3, 3.6), sharey="row")
for r, (ds, dname) in enumerate(DSN):
    for c, (fam, fname) in enumerate(FAMS):
        ax = axs[r, c]
        pv = A["datasets"][ds]["prevalence"].get(fam, {})
        ends = []
        for arm, lab, col in (("R1", "Base + cal. $\\tau$", C1), ("SFT", "Standard SFT", C2), ("HN", "Hard-negative SFT", C3)):
            if arm not in pv:
                continue
            ps = sorted(float(p) for p in pv[arm])
            y = [pv[arm][str(p)]["point"] for p in ps]
            lo = [pv[arm][str(p)]["ci95"][0] for p in ps]
            hi = [pv[arm][str(p)]["ci95"][1] for p in ps]
            ax.fill_between(ps, lo, hi, color=col, alpha=0.15, linewidth=0)
            ax.plot(ps, y, color=col, linewidth=1.5, label=lab)
        ax.set_xlim(0.1, 0.9)
        if r == 0:
            ax.set_title(fname, fontsize=7.5, color=INK)
        if c == 0:
            ax.set_ylabel(f"{dname}\njoint accuracy (%)")
        if r == 1:
            ax.set_xlabel("NO_CALL prevalence $p$")
axs[0, 0].legend(loc="upper center", bbox_to_anchor=(1.7, 1.38), ncol=3, fontsize=6.5)
fig.tight_layout(h_pad=0.6)
fig.savefig(HERE / "fig_d110_prevalence.pdf")
plt.close(fig)

fig, axs = plt.subplots(2, 3, figsize=(6.3, 3.6))
for r, (ds, dname) in enumerate(DSN):
    for c, (fam, fname) in enumerate(FAMS):
        ax = axs[r, c]
        lv = A["datasets"][ds]["levels"].get(fam, {})
        OFF = {"R0": (-24, 4), "R1": (5, -9), "SFT": (5, 4), "HN": (-30, -10)}
        for arm, lab, col, mk in (("R0", "Base", INK2, "o"), ("R1", "Base + $\\tau$", C1, "s"), ("SFT", "SFT", C2, "o"), ("HN", "HN SFT", C3, "D")):
            if arm in lv:
                x, y = lv[arm]["nocall_acc"]["point"], lv[arm]["call_acc"]["point"]
                ax.plot([x], [y], mk, color=col, ms=5, markeredgecolor="white", markeredgewidth=0.6)
                ax.annotate(lab, (x, y), textcoords="offset points", xytext=OFF[arm], fontsize=5.5, color=INK)
        ax.set_xlim(0, 105)
        ax.set_ylim(0, 105)
        if r == 0:
            ax.set_title(fname, fontsize=7.5, color=INK)
        if c == 0:
            ax.set_ylabel(f"{dname}\nCALL accuracy (%)")
        if r == 1:
            ax.set_xlabel("NO_CALL accuracy (%)")
fig.tight_layout(h_pad=0.6)
fig.savefig(HERE / "fig_d110_tradeoff.pdf")
plt.close(fig)
print("wrote", sorted(p.name for p in HERE.glob("*.pdf")))
