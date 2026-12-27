"""Manuscript v1.0 (D-102): publication figures from data/figure_data.json (no model access).

  python make_figures.py      (needs matplotlib >= 3.8; see ../requirements-manuscript.txt)
  -> ../figures/fig*.svg and fig*.pdf

Palette: the validated reference categorical palette (slots in fixed order; at most three hues in any scatter),
text in neutral inks, thin marks, 95 % CIs as whiskers. Identity is never colour-only: every group is labelled.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
D = json.loads((HERE / "data/figure_data.json").read_text())
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)

S1, S2, S3, S4, S5, S6, S7 = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "text.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path", "pdf.fonttype": 42, "lines.linewidth": 2,
    "axes.grid": False, "legend.frameon": False})
W = 6.5


def save(fig, name):
    for ext in ("svg", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def vgrid(ax):
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def forest(ax, rows, colors, xlabel):
    """rows: list of (label, diff, (lo, hi), group) top to bottom; None row = spacer with header text"""
    y = len(rows)
    yt, yl = [], []
    for r in rows:
        y -= 1
        if r[0].startswith("##"):
            ax.text(-0.01, y, r[0][2:].strip(), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.5, fontweight="bold", color=INK)
            continue
        lab, d, ci, g = r
        c = colors[g]
        if ci is not None:
            ax.plot(ci, [y, y], color=c, linewidth=1.4, solid_capstyle="round")
        ax.plot([d], [y], "o", color=c, markersize=5, markeredgecolor="white", markeredgewidth=0.8, zorder=3)
        yt.append(y)
        yl.append(lab)
    ax.set_yticks(yt, yl)
    ax.tick_params(axis="y", length=0)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.set_xlabel(xlabel)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    vgrid(ax)


V = D["input_side_variants"]
P = {p["label"]: p for p in D["post_training_contrasts"]}


def v(layer, model, variant):
    for x in V:
        if x["layer"] == layer and x["model"] == model and x["variant"] == variant:
            return x
    raise KeyError((layer, model, variant))


# ---------------- Figure 1: lever overview (UTRB-v1)
def fig1():
    G = {"input": S1, "cal": S4, "cap": S3, "post": S2}
    r = [("## Tool descriptions (1.5B)", None, None, None),
         ("error-driven rewrite, base (primary)", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("tool descriptions", "1.5B base", "error-driven rewrite")), "input"),
         ("error-driven rewrite, SFT", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("tool descriptions", "1.5B SFT", "error-driven rewrite")), "input"),
         ("## Agent prompt (1.5B)", None, None, None),
         ("gated modular skill, base (primary)", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("agent prompt (transfer source)", "1.5B base", "gated modular skill (= P1)")), "input"),
         ("gated modular skill, SFT", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("agent prompt (transfer source)", "1.5B SFT", "gated modular skill (= P1)")), "input"),
         ("## Agent prompt (7B)", None, None, None),
         ("1.5B skill transferred (primary)", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("agent prompt (transferred to 7B)", "7B", "gated modular skill (= P1)")), "input"),
         ("7B self-optimized, gated (= P0; primary)", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("agent prompt (7B-specific)", "7B", "gated iterative (= P0)")), "input"),
         ("7B self-optimized concise skill", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("agent prompt (7B-specific)", "7B", "self-optimized concise skill")), "input"),
         ("calibrated call threshold (7B)", *(lambda x: (x["joint"]["diff_pp"], x["joint"]["ci95_pp"]))(v("calibration", "7B", "calibrated threshold (P0-Cal)")), "cal"),
         ("## Model capability", None, None, None),
         ("7B vs 1.5B base, same prompt", P["7B vs 1.5B base (same prompt)"]["joint"]["diff_pp"], P["7B vs 1.5B base (same prompt)"]["joint"]["ci95_pp"], "cap"),
         ("## Post-training (1.5B, LoRA)", None, None, None)]
    for lab, key in (("SFT vs base", "SFT vs base (1.5B)"), ("GRPO from base vs base", "GRPO from base vs base"),
                     ("SFT then GRPO vs SFT", "SFT then GRPO vs SFT"), ("hard-negative SFT vs SFT *", "hard-negative SFT vs SFT"),
                     ("GRPO vs its hard-negative SFT start", "GRPO-uniform vs its hard-negative SFT start")):
        r.append((lab, P[key]["joint"]["diff_pp"], P[key]["joint"]["ci95_pp"], "post"))
    fig, ax = plt.subplots(figsize=(W, 4.3))
    forest(ax, r, G, "Δ joint routing accuracy vs the lever's own baseline (pp, 95 % CI)")
    ax.set_xlim(-5, 16.5)
    ax.text(1.0, -0.13, "UTRB-v1, 2,840 items (568 requests × K ∈ {5,10,20,50,100}); paired request-clustered bootstrap, 4,000 resamples.\n"
            "* reverses on the independent confirm2 set (calibrated contrast −5.0 pp [−7.0, −3.0]).",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=INK2)
    hs = [Line2D([], [], marker="o", linestyle="", color=c, label=l) for c, l in
          ((S1, "input-side (description / prompt)"), (S4, "call-threshold calibration"), (S3, "model capability"), (S2, "post-training"))]
    ax.legend(handles=hs, loc="upper right", ncol=1)
    save(fig, "fig1_lever_overview")


# ---------------- Figure 2: every input-side variant by checkpoint
def fig2():
    groups = [("Tool descriptions · 1.5B base", "tool descriptions", "1.5B base"), ("Tool descriptions · 1.5B SFT", "tool descriptions", "1.5B SFT"),
              ("Agent prompt · 1.5B base", "agent prompt (transfer source)", "1.5B base"), ("Agent prompt · 1.5B SFT", "agent prompt (transfer source)", "1.5B SFT"),
              ("Same prompts · 7B", "agent prompt (transferred to 7B)", "7B"), ("7B-specific prompts · 7B", "agent prompt (7B-specific)", "7B")]
    col = {"1.5B base": S1, "1.5B SFT": S2, "7B": S3}
    rows = []
    for title, layer, model in groups:
        rows.append((f"## {title}", None, None, None))
        for x in V:
            if x["layer"] == layer and x["model"] == model:
                rows.append((x["variant"], x["joint"]["diff_pp"], x["joint"]["ci95_pp"], model))
    fig, ax = plt.subplots(figsize=(W, 6.4))
    forest(ax, rows, col, "Δ joint accuracy vs the same checkpoint's original prompt / descriptions (pp, 95 % CI)")
    ax.set_xlim(-5, 2.5)
    hs = [Line2D([], [], marker="o", linestyle="", color=c, label=l) for l, c in col.items()]
    ax.legend(handles=hs, loc="lower left", title="checkpoint", title_fontsize=7.5)
    ax.text(1.0, -0.075, "UTRB-v1, 2,840 items, 568 request clusters. 26 variants (27 rows incl. the gated iterative arm that equals P0); "
            "not 26 independent experiments:\nvariants share items, baselines and generation procedures. "
            "\"gated modular skill\" accepted no edit and equals \"structured instructions\".",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=INK2)
    save(fig, "fig3_input_side_variants")


# ---------------- Figure 3: NO_CALL accuracy vs forced-choice discrimination
NAME = {"qwen15_base": "1.5B base", "sft_orig": "SFT", "sft_hn": "HN-SFT", "grpo_orig": "GRPO", "grpo_uni": "GRPO-uni", "grpo_anc": "GRPO-anc",
        "grpo_dyn": "GRPO-dyn", "sft_then_grpo": "SFT→GRPO", "qwen7b_base": "7B", "sft_ctrl": "ctrl-SFT", "sft_cur": "curr-SFT",
        "grpo_extended": "GRPO-300", "grpo_filtered": "filt-GRPO", "sft_hn_merged": None, "sft_orig_s43": None, "sft_orig_s44": None,
        "grpo_orig_s43": None, "grpo_orig_s44": None, "bge_m3": "bge-m3", "bm25": "BM25"}


def fig3():
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.1), sharey=False)
    sc = D["scatter_utrb"]
    ax = axs[0]
    for k, p in sc.items():
        if p["stage"] in ("S1", "S2", "S3", "S4"):
            c = S3 if p["model"] == "7B" else S1
            ax.plot(p["nocall"], p["forced"], "o", color=c, markersize=4.5, markeredgecolor="white", markeredgewidth=0.6, alpha=0.9)
    g = D["utrb_vs_confirm2"]
    for m, lab in NAME.items():
        if lab and m in g and g[m]["utrb"]["forced"] is not None and m not in ("bge_m3", "bm25"):
            x, y = g[m]["utrb"]["nocall"], g[m]["utrb"]["forced"]
            ax.plot(x, y, "s", color=S2, markersize=4.5, markeredgecolor="white", markeredgewidth=0.6, zorder=3)
            if lab in ("SFT", "HN-SFT", "GRPO", "1.5B base", "GRPO-uni", "curr-SFT"):
                off = {"GRPO-uni": (-14, 5), "SFT": (-18, 4), "1.5B base": (5, -1)}.get(lab, (4, -3))
                ax.annotate(lab, (x, y), xytext=off, textcoords="offset points", fontsize=6.8, color=INK)
    ax.set_title("(a) UTRB-v1 (development-era)", loc="left")
    ax.set_xlabel("NO_CALL accuracy (%)")
    ax.set_ylabel("forced-choice tool accuracy (%)")
    ax.set_xlim(0, 80)
    ax.set_ylim(55, 86)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.annotate("1.5B base prompt variants:\nNO_CALL up, forced choice down", (30, 60.5), fontsize=6.5, color=INK2)
    ax = axs[1]
    for m, lab in NAME.items():
        if lab and m in g and g[m]["confirm2"]["forced"] is not None and m not in ("bge_m3", "bm25"):
            x, y = g[m]["confirm2"]["nocall"], g[m]["confirm2"]["forced"]
            c = S3 if m == "qwen7b_base" else S2
            ax.plot(x, y, "s" if m != "qwen7b_base" else "o", color=c, markersize=4.5, markeredgecolor="white", markeredgewidth=0.6, zorder=3)
            if lab in ("SFT", "HN-SFT", "GRPO", "1.5B base", "7B", "curr-SFT"):
                off = {"SFT": (-20, 4)}.get(lab, (4, -3))
                ax.annotate(lab, (x, y), xytext=off, textcoords="offset points", fontsize=6.8, color=INK)
    ax.set_title("(b) confirm2 (sealed, evaluated once)", loc="left")
    ax.set_xlabel("NO_CALL accuracy (%)")
    ax.set_xlim(0, 100)
    ax.set_ylim(76, 92)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    hs = [Line2D([], [], marker="o", linestyle="", color=S1, label="1.5B prompt / description variant"),
          Line2D([], [], marker="o", linestyle="", color=S3, label="7B (any prompt)"),
          Line2D([], [], marker="s", linestyle="", color=S2, label="1.5B post-trained checkpoint")]
    fig.legend(handles=hs, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout()
    save(fig, "fig4_nocall_vs_forced")


# ---------------- Figure 4: matched call rate and call-score AUROC
def fig4():
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.6), gridspec_kw={"width_ratios": [1.35, 1]})
    m = D["matched_call_rate"]
    lab = {"P4": "P4 (= P1)", "P2": "P2 generic", "P3": "P3 error-driven", "P4flat": "P4-flat", "Q1": "Q1", "Q2": "Q2", "Q3": "Q3 (= P0)", "QC": "Q-Control", "P3T": "P3-transfer"}
    rows = []
    cur = None
    for x in m:
        if x["study"] != cur:
            cur = x["study"]
            rows.append((f"## {cur}", None, None, None))
        name = lab.get(x["arm"], x["arm"])
        if x["study"].startswith("post"):
            name = "HN-SFT at SFT's call rate − SFT" if "thresholded to SFT" in x["arm"] else "SFT at HN-SFT's call rate − HN-SFT"
        rows.append((name, x["diff_pp"], x["ci95_pp"], "post" if x["study"].startswith("post") else "prompt"))
    forest(axs[0], rows, {"prompt": S1, "post": S2}, "arm − reference thresholded to the arm's call rate (pp)")
    axs[0].set_xlim(-11, 3)
    axs[0].set_title("(a) matched call rate, UTRB-v1", loc="left")
    ax = axs[1]
    au = D["auroc"]
    pts = [("1.5B base, 6 prompts", list(au["prompts_1.5B_base"].values()), S1),
           ("1.5B SFT, 6 prompts", list(au["prompts_1.5B_sft"].values()), S1),
           ("7B, 6 prompts (top-20)", list(au["prompts_7B_top20"].values()), S1),
           ("7B, 6 prompts (exact)", list(au["prompts_7B_exact"].values()), S1)]
    pt = au["post_training_top20"]
    post = [("base", pt["qwen15_base"]), ("SFT", pt["sft_orig"]), ("GRPO", pt["grpo_orig"]), ("SFT→GRPO", pt["sft_then_grpo"]), ("HN-SFT", pt["sft_hn"]), ("GRPO-uni", pt["grpo_uni"])]
    y = 0
    yt, yl = [], []
    for name, vals, c in pts:
        vals = [x for x in vals if x is not None]
        ax.plot([min(vals), max(vals)], [y, y], color=c, linewidth=1.4)
        ax.plot(vals, [y] * len(vals), "o", color=c, markersize=3.5, markeredgecolor="white", markeredgewidth=0.5)
        yt.append(y)
        yl.append(name)
        y += 1
    for name, val in post:
        ax.plot([val], [y], "s", color=S2, markersize=4.5, markeredgecolor="white", markeredgewidth=0.6)
        yt.append(y)
        yl.append(f"1.5B {name} (P0)")
        y += 1
    ax.set_yticks(yt, yl)
    ax.tick_params(axis="y", length=0)
    ax.invert_yaxis()
    ax.set_xlabel("call-score AUROC (call vs NO_CALL items)")
    ax.set_xlim(0.55, 0.9)
    vgrid(ax)
    ax.set_title("(b) call / no-call separation, UTRB-v1", loc="left")
    fig.text(0.99, -0.03, "(a) reference = P0 of the same checkpoint (prompts; τ fitted on development rows) or the other checkpoint (post-training diagnostic, N7).\n"
             "(b) range over prompts on one checkpoint vs single post-trained checkpoints; first-token score; \"exact\" = full-vocabulary P(NO).",
             ha="right", va="top", fontsize=6.6, color=INK2)
    fig.tight_layout()
    save(fig, "fig5_propensity_vs_discrimination")


# ---------------- Figure 5: corrected vs introduced errors
def fig5():
    sel = [("1.5B base · structured instructions", v("agent prompt (transfer source)", "1.5B base", "structured instructions")),
           ("1.5B base · error-driven rewrite", v("agent prompt (transfer source)", "1.5B base", "error-driven rewrite")),
           ("1.5B SFT · structured instructions", v("agent prompt (transfer source)", "1.5B SFT", "structured instructions")),
           ("1.5B base · error-driven descriptions", v("tool descriptions", "1.5B base", "error-driven rewrite")),
           ("7B · transferred error-driven rewrite", v("agent prompt (transferred to 7B)", "7B", "error-driven rewrite")),
           ("7B · self-optimized rewrite (Q1)", v("agent prompt (7B-specific)", "7B", "self-optimized rewrite")),
           ("7B · self-optimized skill (Q2)", v("agent prompt (7B-specific)", "7B", "self-optimized concise skill")),
           ("7B · calibrated threshold", v("calibration", "7B", "calibrated threshold (P0-Cal)")),
           ("1.5B SFT vs base", P["SFT vs base (1.5B)"]), ("1.5B HN-SFT vs SFT", P["hard-negative SFT vs SFT"]),
           ("1.5B SFT→GRPO vs SFT", P["SFT then GRPO vs SFT"]), ("7B vs 1.5B base", P["7B vs 1.5B base (same prompt)"])]
    fig, ax = plt.subplots(figsize=(W, 3.6))
    for i, (lab, x) in enumerate(sel):
        y = len(sel) - 1 - i
        ax.barh(y, x["fixed"], color=S1, height=0.62, edgecolor="white", linewidth=1)
        ax.barh(y, -x["broken"], color=S2, height=0.62, edgecolor="white", linewidth=1)
        ax.text(x["fixed"] + 6, y, f"+{x['fixed']}", va="center", fontsize=6.6, color=INK)
        ax.text(-x["broken"] - 6, y, f"−{x['broken']}", va="center", ha="right", fontsize=6.6, color=INK)
    ax.set_yticks(range(len(sel)), [s[0] for s in sel][::-1])
    ax.tick_params(axis="y", length=0)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.axhline(3.5, color=GRID, linewidth=0.8)
    ax.set_xlabel("items: ← newly wrong (introduced errors) | newly correct (corrected errors) →")
    ax.set_xlim(-420, 700)
    vgrid(ax)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=S1, label="corrected"), plt.Rectangle((0, 0), 1, 1, color=S2, label="introduced")], loc="upper right")
    ax.text(1.0, -0.15, "UTRB-v1, 2,840 items; joint-routing outcome of the arm vs its reference. Upper block: input-side levers; lower block: model changes.",
            transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=INK2)
    save(fig, "fig6_corrected_vs_introduced")


# ---------------- Figure 6: candidate-count scalability
def fig6():
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.9), sharey=True)
    ks = ["5", "10", "20", "50", "100"]
    order = ["1.5B base", "1.5B SFT", "1.5B hard-negative SFT", "1.5B GRPO (from base)", "1.5B GRPO-uniform (from HN-SFT)", "7B", "Kimi K3.1"]
    cols = dict(zip(order, (S1, S2, S3, S4, S5, S6, S7)))
    for ax, key, title in ((axs[0], "by_k_utrb", "UTRB-v1 (568 items per K)"), (axs[1], "by_k_confirm2", "confirm2 (609 items per K)")):
        for lab in order:
            vals = D[key][lab]
            y = [(vals[k]["pp"] if isinstance(vals[k], dict) else vals[k]) for k in ks]
            ax.plot(range(5), y, color=cols[lab], linewidth=1.8, marker="o", markersize=3.5, label=lab)
        ax.set_xticks(range(5), ks)
        ax.set_xlabel("candidate tools K")
        ax.set_title(title, loc="left")
        ax.yaxis.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("joint routing accuracy (%)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    save(fig, "fig8_candidate_scaling")


# ---------------- Figure 7: UTRB-v1 vs confirm2
def fig7():
    g = D["utrb_vs_confirm2"]
    keep = ["kimi_k31", "grpo_uni", "grpo_anc", "grpo_dyn", "sft_hn", "sft_hn_merged", "cal_sft_hn", "cal_sft_orig", "sft_then_grpo", "grpo_filtered",
            "sft_orig", "qwen7b_base", "sft_ctrl", "sft_cur", "grpo_extended", "grpo_orig", "bge_m3", "qwen15_base", "bm25"]
    nm = dict(NAME, kimi_k31="Kimi K3.1 (frontier, P0)", sft_hn_merged="HN-SFT (merged)", cal_sft_hn="HN-SFT, calibrated", cal_sft_orig="SFT, calibrated",
              sft_orig="SFT (seed 42)", grpo_orig="GRPO from base (seed 42)", qwen7b_base="7B (P0)", qwen15_base="1.5B base (P0)")
    keep = [k for k in keep if k in g]
    keep.sort(key=lambda k: g[k]["utrb"]["joint"])
    fig, axs = plt.subplots(1, 2, figsize=(W, 4.0), sharey=True)
    for ax, met, title in ((axs[0], "joint", "joint accuracy (%)"), (axs[1], "nocall", "NO_CALL accuracy (%)")):
        for i, k in enumerate(keep):
            a, b = g[k]["utrb"][met], g[k]["confirm2"][met]
            ax.plot([a, b], [i, i], color=GRID, linewidth=2, zorder=1)
            ax.plot([a], [i], "o", color=S1, markersize=4.5, zorder=3)
            ax.plot([b], [i], "o", color=S2, markersize=4.5, zorder=3)
        ax.set_xlabel(title)
        vgrid(ax)
    axs[0].set_yticks(range(len(keep)), [nm.get(k) or k for k in keep])
    axs[0].tick_params(axis="y", length=0)
    axs[1].tick_params(axis="y", length=0)
    hs = [Line2D([], [], marker="o", linestyle="", color=S1, label="UTRB-v1 (development-era, inspected)"),
          Line2D([], [], marker="o", linestyle="", color=S2, label="confirm2 (sealed, evaluated once)")]
    fig.legend(handles=hs, loc="lower center", ncol=2, bbox_to_anchor=(0.55, -0.06))
    fig.text(0.99, -0.1, "UTRB-v1: 2,840 items (735 NO_CALL); confirm2: 3,045 items (1,525 NO_CALL). The two sets construct NO_CALL differently "
             "(request-matched plausible tools vs genuine irrelevance rows);\nabsolute levels are not comparable across panels' endpoints, but within-set rankings are. Single run per method.",
             ha="right", va="top", fontsize=6.6, color=INK2)
    fig.tight_layout()
    save(fig, "fig9_utrb_vs_confirm2")


# ---------------- Figure 8: SFT vs GRPO accuracy vs training compute
def fig8():
    dc = D.get("dev_curves")
    fig, ax = plt.subplots(figsize=(W * 0.62, 2.8))
    for k, pts in dc["curves"].items():
        if k.startswith("SFT s"):
            c, lab = S1, "SFT (3 seeds)"
        elif k.startswith("GRPO s"):
            c, lab = S2, "GRPO from base (3 seeds)"
        else:
            continue
        ax.plot([p["gpu_h"] for p in pts], [100 * p["joint"] for p in pts], color=c, linewidth=1.6, marker="o", markersize=3, label=lab, alpha=0.95)
    ax.axhline(100 * dc["base_joint"], color=INK2, linewidth=0.8, linestyle=(0, (3, 2)))
    ax.text(1.22, 100 * dc["base_joint"] + 0.3, "frozen base", ha="right", fontsize=6.8, color=INK2)
    h, l = ax.get_legend_handles_labels()
    u = dict(zip(l, h))
    ax.legend(u.values(), u.keys(), loc="lower right", bbox_to_anchor=(1.0, 0.1))
    ax.set_xlabel("training GPU-hours (one RTX 3090)")
    ax.set_ylabel("dev joint accuracy (%)")
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.text(0, -0.25, "Paper-1 split, dev primary composite (620 items; selection data, not a test set). GRPO's 300-step\n"
            "point is one seed. Sealed confirm: SFT − GRPO at matched GPU time +3.1 pp [+2.2, +4.1].",
            transform=ax.transAxes, ha="left", va="top", fontsize=6.6, color=INK2)
    save(fig, "fig2_sft_vs_grpo_compute")


# ---------------- Figure 9: accuracy vs estimated cost and latency
def fig9():
    e = D["efficiency"]["methods"]
    show = {"qwen15_base": "1.5B base", "sft_orig": "SFT", "sft_hn": "HN-SFT", "grpo_uni": "GRPO-uni", "grpo_orig": "GRPO", "qwen7b_base": "7B", "kimi_k31": "Kimi K3.1"}
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True)
    for ax, key, xl in ((axs[0], "cost_per_1k_usd_est", "estimated cost per 1,000 decisions (USD, log)"), (axs[1], "latency_p50_s", "latency p50 (s; environments and loads differ)")):
        for m, lab in show.items():
            x = e.get(m) or {}
            if x.get(key) is None or x.get("utrb_joint") is None:
                continue
            c = S3 if m == "kimi_k31" else (S2 if m == "qwen7b_base" else S1)
            ax.plot(x[key], x["utrb_joint"], "o", color=c, markersize=5, markeredgecolor="white", markeredgewidth=0.6)
            ax.annotate(lab, (x[key], x["utrb_joint"]), xytext=(4, -7 if lab == "HN-SFT" else 2), textcoords="offset points", fontsize=6.8)
        if key.startswith("cost"):
            ax.set_xscale("log")
        ax.set_xlabel(xl)
        ax.yaxis.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("UTRB-v1 joint accuracy (%)")
    fig.text(0.99, -0.06, "Local 1.5B: vLLM on one RTX 3090 at an assumed $0.50/GPU-h and 30 % utilisation; 7B: shared service; Kimi: measured tokens × proxy list price "
             "(not billing).\nLatency: local 1.5B at 48 concurrent requests (throughput mode); 7B on a shared service; Kimi via API at concurrency 4. Not hardware- or load-normalised.", ha="right", va="top", fontsize=6.6, color=INK2)
    fig.tight_layout()
    save(fig, "fig7_accuracy_cost_latency")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9):
        f()
        print("ok", f.__name__)
