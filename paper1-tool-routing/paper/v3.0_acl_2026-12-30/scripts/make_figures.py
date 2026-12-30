"""Figures of the ACL draft v3.0, drawn only from stored analysis outputs (no new statistics).

  <python with matplotlib + numpy> paper1-tool-routing/paper/v3.0_acl_2026-12-30/scripts/make_figures.py

Reads   results/ACL6_analysis.json, D110_analysis.json, D111_analysis.json, D112_posthoc.json, D112_intervals.json
Writes  figures/fig_{decomposition,hidden,distribution,grpo}.pdf

Every interval is a stored 95% bootstrap interval; where none is stored, none is drawn. Colours are the first three
slots of the validated categorical palette, and every series also differs by marker shape or a direct label.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
R = Path(__file__).resolve().parents[4] / "results"
A = json.loads((R / "ACL6_analysis.json").read_text())
D10 = json.loads((R / "D110_analysis.json").read_text())
D11 = json.loads((R / "D111_analysis.json").read_text())
PH = json.loads((R / "D112_posthoc.json").read_text())
IV = json.loads((R / "D112_intervals.json").read_text())
G8 = D11["datasets"]["acl8"]
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)
C1, C2, C3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#555555", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
                     "axes.axisbelow": True, "legend.frameon": False})
META = {"Creator": None, "Producer": None, "CreationDate": None}
FAMS = (("qwen", "Qwen", C1, "o"), ("granite", "Granite", C2, "s"), ("olmo", "OLMo", C3, "^"))


def save(fig, name):
    fig.savefig(FIG / name, metadata=META, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def dot(ax, y, c, col, mk="o", label=None, ms=4.5):
    p = c.get("diff_pp", c.get("point"))
    lo, hi = c["ci95"]
    ax.errorbar([p], [y], xerr=[[p - lo], [hi - p]], fmt=mk, ms=ms, color=col, ecolor=col, elinewidth=1.1, capsize=0,
                markeredgecolor="white", markeredgewidth=0.5, label=label)


# ---- 1. capability decomposition: every intervention on the same items (I4, Qwen)
arms = [("G0", "Base"), ("G0+t", "Base + threshold"), ("P2", "Base + GEPA prompt"), ("G3", "Base + GRPO"), None,
        ("G1", "Standard SFT"), ("G1+t", "Standard SFT + threshold"), ("G4", "Standard SFT + GRPO"), None,
        ("G2", "Hard-neg. SFT"), ("G2+t", "Hard-neg. SFT + threshold"), ("G5", "Hard-neg. SFT + GRPO")]
mets = (("forced", "Tool selection\n(forced-choice acc., %)"), ("auroc", "Call decision\n(AUROC, ×100)"), ("call_rate", "Propensity\n(call rate, %)"), ("joint", "Joint accuracy\n(%)"))
fig, axs = plt.subplots(1, 4, figsize=(6.6, 2.35), sharey=True)
ys, y = [], 0
for a in arms:
    y -= 1 if a else 0.5
    ys.append(y)
for ax, (m, title) in zip(axs, mets):
    ax.axvline(G8["levels"]["G0"][m]["point"], color=INK2, lw=0.7, ls=(0, (3, 2)))
    for a, yy in zip(arms, ys):
        if a:
            dot(ax, yy, G8["levels"][a[0]][m], C1)
    ax.set_title(title, fontsize=8, color=INK)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
axs[0].set_yticks([yy for a, yy in zip(arms, ys) if a], [a[1] for a in arms if a])
fig.tight_layout(w_pad=0.8)
save(fig, "fig_decomposition.pdf")

# ---- 2. hidden regression
cells = []
for fam, nm in (("qwen", "Qwen"), ("granite", "Granite")):
    h = A["hidden_regressions"][fam]["R5-R0"]
    cells.append(("I2 " + nm, h["joint_natural"], h["call_acc"], h["nocall_acc"]))
for ds, s in (("acl7", "I3 "), ("apibank", "API-Bank ")):
    for fam, nm, _, _ in FAMS:
        h = D10["datasets"][ds]["contrasts"][fam]["HN-R0"]
        cells.append((s + nm, h["joint"], h["call_acc"], h["nocall_acc"]))
h = G8["hidden_regression"]["G2-G0"]
cells.insert(5, ("I4 Qwen", h["joint"], h["call_acc"], h["nocall_acc"]))
fig, ax = plt.subplots(figsize=(3.2, 2.75))
for i, (nm, j, c, n) in enumerate(cells):
    dot(ax, -i, c, C2, "s", "CALL accuracy" if i == 0 else None)
    dot(ax, -i, n, C3, "^", "NO_CALL accuracy" if i == 0 else None, 5)
    dot(ax, -i, j, C1, "o", "Joint accuracy" if i == 0 else None)
ax.axvline(0, color=INK2, lw=0.8)
ax.set_yticks([-i for i in range(len(cells))], [c[0] for c in cells])
ax.tick_params(axis="y", length=0)
ax.grid(axis="y", visible=False)
ax.set_xlabel("Hard-negative SFT − base (points)")
ax.legend(loc="lower center", bbox_to_anchor=(0.36, 1.0), ncol=3, fontsize=6.8, handletextpad=0.1, columnspacing=0.8)
save(fig, "fig_hidden.pdf")

# ---- 3. distribution: prevalence and list construction
fig, axs = plt.subplots(1, 3, figsize=(6.6, 2.1), gridspec_kw={"width_ratios": [1, 1, 1.35]})
for ax, (ds, title) in zip(axs[:2], (("acl7", "I3"), ("apibank", "API-Bank"))):
    for k, (fam, nm, col, mk) in enumerate(FAMS):
        pv = D10["datasets"][ds]["prevalence"][fam]
        ps = sorted(pv["HN"], key=float)
        x = [100 * float(p) for p in ps]
        ax.plot(x, [pv["HN"][p]["point"] - pv["SFT"][p]["point"] for p in ps], color=col, lw=1.5)
        s = fam[0]
        for key, sign, xx in (("H3_p01", -1, 10), ("H3_p09", 1, 90)):       # registered contrasts at the ends carry the stored CI
            c = D10["primary"][f"{ds}.{s}.{key}"]
            p, (lo, hi) = sign * c["diff_pp"], sorted(sign * v for v in c["ci95"])
            ax.errorbar([xx + 2.5 * (k - 1)], [p], yerr=[[p - lo], [hi - p]], fmt=mk, ms=4.5, color=col, elinewidth=1.1, markeredgecolor="white",
                        markeredgewidth=0.5, label=nm if xx == 10 else None)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_ylim(-31, 15)
    ax.set_xlim(0, 100)
    ax.set_xticks([10, 50, 90])
    ax.set_xlabel("NO_CALL share (%)")
    ax.set_title(title, fontsize=8, color=INK)
axs[0].set_ylabel("Hard-neg. − standard SFT,\njoint accuracy (points)")
axs[1].tick_params(labelleft=False)
axs[0].legend(loc="lower right", fontsize=6.8, handletextpad=0.1)
ax = axs[2]
rows = [("I2\nQ", "acl6.qwen.HN-SFT"), ("I2\nG", "acl6.granite.HN-SFT"), ("I3\nQ", "acl7.qwen.HN-SFT"), ("I3\nG", "acl7.granite.HN-SFT"), ("I3\nO", "acl7.olmo.HN-SFT"), ("I4\nQ", "acl8.qwen.G2-G1")]
xt = [r[0] for r in rows]
for i, (_, key) in enumerate(rows):
    for off, con, col, mk, lab in ((-0.16, "rand", C1, "o", "random lists"), (0.16, "hard", C2, "s", "hard lists")):
        c = (IV["studies"].get(key) or PH["BC"][key])["by_construction"][con]["miss"]
        p, (lo, hi) = c["diff_pp"], c["ci95"]
        ax.errorbar([i + off], [p], yerr=[[p - lo], [hi - p]], fmt=mk, ms=4.5, color=col, elinewidth=1.1, markeredgecolor="white", markeredgewidth=0.5,
                    label=lab if i == 0 else None)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(len(xt)), xt)
ax.set_xlim(-0.5, len(xt) - 0.5)
ax.set_ylim(-5, 66)
ax.grid(axis="x", visible=False)
ax.set_ylabel("Increase in missed\ncalls (points)")
ax.set_title("By candidate-list type", fontsize=8, color=INK)
ax.legend(loc="upper left", ncol=2, fontsize=6.8, handletextpad=0.1, columnspacing=0.8)
fig.tight_layout(w_pad=1.0)
save(fig, "fig_distribution.pdf")

# ---- 4. GRPO: missed vs false calls, and what is left at a matched call rate
fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.3), gridspec_kw={"width_ratios": [1, 1.25]})
ax = axs[0]
L = G8["levels"]
starts = (("G0", "G3", "Base", C1, "o"), ("G1", "G4", "Standard SFT", C2, "s"), ("G2", "G5", "Hard-neg. SFT", C3, "^"))
for a, b, nm, col, mk in starts:
    xy = [(L[k]["miss"]["point"], L[k]["false_call"]["point"]) for k in (a, b)]
    ax.annotate("", xy=xy[1], xytext=xy[0], arrowprops={"arrowstyle": "-|>", "color": col, "lw": 1.3, "shrinkA": 3, "shrinkB": 3})
    ax.plot(*xy[0], mk, ms=5.5, mfc="white", mec=col, mew=1.3)
    ax.plot(*xy[1], mk, ms=5.5, color=col)
ax.text(8.6, 43.5, "Base", fontsize=7.2)
ax.text(5.3, 24.2, "Standard SFT", fontsize=7.2)
ax.text(22.5, 28.2, "Hard-neg. SFT", fontsize=7.2)
ax.set_xlim(0, 35)
ax.set_ylim(15, 50)
ax.set_xlabel("Missed calls (%)")
ax.set_ylabel("False calls (%)")
ax.set_title("Start (open) → after GRPO (filled)", fontsize=8, color=INK)
ax = axs[1]
P = D11["primary"]
ms_ = (("miss", "Missed calls"), ("fc", "False calls"), ("forced", "Forced choice"), ("auroc", "AUROC (×100)"), ("mr", "Joint, matched rate"))
for i, (m, nm) in enumerate(ms_):
    for off, (g, (_, _, sn, col, mk)) in zip((0.24, 0, -0.24), zip(("G3", "G4", "G5"), starts)):
        dot(ax, -i + off, P[f"acl8.{g}.{m}"], col, mk, "from " + sn[0].lower() + sn[1:] if i == 0 else None)
ax.axvline(0, color=INK2, lw=0.8)
ax.set_yticks([-i for i in range(len(ms_))], [m[1] for m in ms_])
ax.tick_params(axis="y", length=0)
ax.grid(axis="y", visible=False)
ax.set_xlabel("GRPO − its start (points)")
ax.legend(loc="lower center", bbox_to_anchor=(0.4, 0.98), ncol=3, fontsize=6.8, handletextpad=0.1, columnspacing=0.8)
fig.tight_layout(w_pad=1.2)
save(fig, "fig_grpo.pdf")
print("wrote", sorted(p.name for p in FIG.glob("*.pdf")))
