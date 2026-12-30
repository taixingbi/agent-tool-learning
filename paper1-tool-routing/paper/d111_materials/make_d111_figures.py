"""D-111 manuscript-ready figures (separate from the v2.0 draft, which is not modified).

  <python with matplotlib> paper1-tool-routing/paper/d111_materials/make_d111_figures.py

Fig A (fig_d111_prevalence.pdf): ACL-8 joint accuracy vs NO_CALL prevalence (simulated reweighting of fixed class pools, not
       observed workloads). Colour = start checkpoint (base / standard SFT / hard-negative SFT); dashed = before GRPO,
       solid = after GRPO (R1, seed 42). 95 % cluster-bootstrap bands.
Fig B (fig_d111_tradeoff.pdf): CALL accuracy vs NO_CALL accuracy per arm on ACL-8 (left) and the spent ACL-7 set (right,
       descriptive); arrows run from each start to its GRPO arm; the R0 ablation is a hollow marker.
Fig C (fig_d111_training.pdf): per-step training diagnostics: mean reward, share of zero-variance groups, NO_CALL rate of
       CALL-prompt rollouts (missed-call tendency).
Palette: the first three validated categorical slots; every series is labelled.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
A = json.loads((ROOT / "results/D111_analysis.json").read_text())
R = json.loads((ROOT / "results/D111_reward_diagnostics.json").read_text())
C1, C2, C3, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True, "axes.edgecolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "legend.frameon": False, "pdf.fonttype": 42})
GROUPS = (("G0", "G3", "Base", C3), ("G1", "G4", "Standard SFT", C1), ("G2", "G5", "Hard-negative SFT", C2))

# ---- Fig A
pv = A["datasets"]["acl8"]["prevalence"]
fig, ax = plt.subplots(figsize=(3.3, 2.5))
for s, g, lab, col in GROUPS:
    for arm, ls, suf in ((s, (0, (3, 2)), ""), (g, "-", " + GRPO")):
        if arm not in pv:
            continue
        ps = sorted(float(p) for p in pv[arm])
        y = [pv[arm][str(p)]["point"] for p in ps]
        ax.fill_between([100 * p for p in ps], [pv[arm][str(p)]["ci95"][0] for p in ps], [pv[arm][str(p)]["ci95"][1] for p in ps],
                        color=col, alpha=0.10 if ls == "-" else 0.05, linewidth=0)
        ax.plot([100 * p for p in ps], y, color=col, linestyle=ls, linewidth=2 if ls == "-" else 1.4, label=lab + suf)
ax.set_xlabel("NO_CALL prevalence (%, reweighted)")
ax.set_ylabel("Joint accuracy (%)")
ax.set_xticks([10, 30, 50, 70, 90])
ax.legend(loc="lower center", ncol=2, fontsize=6.3, bbox_to_anchor=(0.5, -0.02))
ax.set_title("ACL-8 (fresh holdout), Qwen2.5-1.5B", fontsize=7.5, color=INK)
fig.tight_layout()
fig.savefig(HERE / "fig_d111_prevalence.pdf")
plt.close(fig)

# ---- Fig B
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.6), sharey=True)
for ax, (ds, title) in zip(axs, (("acl8", "ACL-8 (fresh holdout)"), ("acl7", "ACL-7 (spent; descriptive)"))):
    lv = A["datasets"].get(ds, {}).get("levels", {})
    for s, g, lab, col in GROUPS:
        if s in lv:
            x0, y0 = lv[s]["call_acc"]["point"], lv[s]["nocall_acc"]["point"]
            ax.scatter([x0], [y0], s=36, color=col, edgecolor="white", linewidth=1.5, zorder=3)
            ax.annotate(lab, (x0, y0), xytext=(4, -9), textcoords="offset points", fontsize=6.3, color=INK)
            if g in lv:
                x1, y1 = lv[g]["call_acc"]["point"], lv[g]["nocall_acc"]["point"]
                ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops={"arrowstyle": "-|>", "color": col, "lw": 1.2})
                ax.scatter([x1], [y1], s=36, color=col, marker="D", edgecolor="white", linewidth=1.5, zorder=3)
    if "G5R0" in lv:
        ax.scatter([lv["G5R0"]["call_acc"]["point"]], [lv["G5R0"]["nocall_acc"]["point"]], s=36, facecolor="white", edgecolor=C2, linewidth=1.2, zorder=3)
        ax.annotate("HN + GRPO (R0)", (lv["G5R0"]["call_acc"]["point"], lv["G5R0"]["nocall_acc"]["point"]), xytext=(4, 4),
                    textcoords="offset points", fontsize=6.3, color=INK2)
    ax.set_xlabel("CALL accuracy (%)")
    ax.set_title(title, fontsize=7.5, color=INK)
axs[0].set_ylabel("NO_CALL accuracy (%)")
axs[1].text(0.98, 0.02, "circle = start, diamond = + GRPO (R1)", transform=axs[1].transAxes, ha="right", va="bottom", fontsize=6.3, color=INK2)
fig.tight_layout()
fig.savefig(HERE / "fig_d111_tradeoff.pdf")
plt.close(fig)

# ---- Fig C
runs = (("g3_s42", "Base + GRPO", C3, "-"), ("g4_s42", "SFT + GRPO", C1, "-"), ("g5_s42", "HN + GRPO (R1)", C2, "-"),
        ("g5r0_s42", "HN + GRPO (R0)", C2, (0, (3, 2))))
fig, axs = plt.subplots(1, 3, figsize=(6.3, 2.1))
for key, ttl, ax in (("reward_mean", "Mean rollout reward", axs[0]), ("zv", "Zero-variance groups (share)", axs[1]),
                     ("tool_prompt_nocall_rate", "NO_CALL rate on CALL prompts", axs[2])):
    for r, lab, col, ls in runs:
        d = R["runs"].get(r, {})
        if "curve" not in d:
            continue
        cv = d["curve"]
        y = [c["zero_variance_groups"] / 8 if key == "zv" else c[key] for c in cv]
        k = 5   # 5-step moving average for readability (steps without a CALL prompt carry no NO_CALL-rate value)
        win = lambda i: [v for v in y[max(0, i - k + 1): i + 1] if v is not None]  # noqa: E731
        ys = [sum(win(i)) / len(win(i)) if win(i) else float("nan") for i in range(len(y))]
        ax.plot([c["step"] for c in cv], ys, color=col, linestyle=ls, linewidth=1.4, label=lab)
    ax.set_title(ttl, fontsize=7.5, color=INK)
    ax.set_xlabel("GRPO step")
axs[0].legend(fontsize=6, loc="lower right")
fig.text(0.99, 0.01, "R0 and R1 rewards have different scales; 5-step moving average", ha="right", fontsize=5.8, color=INK2)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(HERE / "fig_d111_training.pdf")
plt.close(fig)
print("wrote 3 figures")
