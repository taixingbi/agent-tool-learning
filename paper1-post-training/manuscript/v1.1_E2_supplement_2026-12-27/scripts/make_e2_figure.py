"""E2 supplement (D-103): figure S1 -- GEPA candidates on GEPA's own selection set vs held-out validation vs UTRB-v1.

  python make_e2_figure.py      (matplotlib >= 3.8; see ../../v1.0_2026-12-27/requirements-manuscript.txt)
  -> ../figures/figS1_gepa_selection_vs_heldout.{svg,pdf}

Reads only committed results: results/E2_optimization_log.json (D_pareto scores), results/E2_post_log.json (V2g-H
deployability checks), results/E2_analysis.json (UTRB-v1, GEPA-native). Values are joint-accuracy differences vs P0, pp.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]
OPT = json.loads((ROOT / "results/E2_optimization_log.json").read_text())
POST = json.loads((ROOT / "results/E2_post_log.json").read_text())
AN = json.loads((ROOT / "results/E2_analysis.json").read_text())
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)

S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path",
    "pdf.fonttype": 42, "lines.linewidth": 2, "legend.frameon": False})


def main():
    seed = next(c for c in OPT["candidates"] if c["idx"] == 0)["dpareto_score"]
    dpar = {c["idx"]: 100 * (c["dpareto_score"] - seed) for c in OPT["candidates"]}
    held = {c["idx"]: c["delta_vs_P0"]["joint"] for c in POST["deploy_checks"]}
    d4 = AN["descriptive"]["D4_GEPAN_vs_P0"]
    # candidates with identical (D_pareto, V2g-H) values share one line and one label
    groups = {}
    for i in (8, 3, 6, 10):
        if i in held:
            groups.setdefault((round(dpar[i], 2), round(held[i], 2)), []).append(i)
    lines = sorted(groups.items(), key=lambda kv: -kv[0][1])
    cols = {}
    fig, ax = plt.subplots(figsize=(6.5, 2.9))
    xs = [0, 1, 2]
    ax.axhline(0, color=INK2, lw=0.8, ls=(0, (3, 2)))
    ax.text(1.2, 0.1, "P0 (= registered GEPA arm)", color=INK2, fontsize=7, ha="left", va="bottom")
    for col, ((yd, yh), ids) in zip((S1, S3, S2), lines):
        for i in ids:
            cols[i] = col
        ax.plot(xs[:2], [yd, yh], color=col, lw=2, marker="o", ms=5.5, mec="white", mew=1.2, zorder=3)
        lab = ("candidates " + " and ".join(map(str, ids)) + " (same values)") if len(ids) > 1 else f"candidate {ids[0]}"
        if POST["native_idx"] in ids:
            lab += " (GEPA-native)"
        ax.text(1.06, yh, lab, color=INK, fontsize=7, va="center")
    # GEPA-native on UTRB-v1, with its 95 % CI
    ax.errorbar([2], [d4["diff_pp"]], yerr=[[d4["diff_pp"] - d4["ci95_pp"][0]], [d4["ci95_pp"][1] - d4["diff_pp"]]], fmt="o",
                color=cols[8], ms=5.5, mec="white", mew=1.2, capsize=3, lw=1.2, zorder=3)
    ax.plot([1, 2], [held[8], d4["diff_pp"]], color=cols[8], lw=1, ls=(0, (2, 2)))
    ax.text(2.08, d4["diff_pp"], f"{d4['diff_pp']:+.2f} [{d4['ci95_pp'][0]:+.2f}, {d4['ci95_pp'][1]:+.2f}]", fontsize=7, va="center")
    ax.set_xticks(xs, ["GEPA's selection set\n(D_pareto, 300 items)", "held-out validation\n(V2g-H, 974 items)",
                       "UTRB-v1 screening\n(2,840 items; GEPA-native only)"])
    ax.set_xlim(-0.25, 2.75)
    ax.set_ylabel("joint accuracy vs P0 (pp)")
    ax.set_ylim(-2.6, 2.0)
    fig.tight_layout()
    for ext in ("svg", "pdf"):
        fig.savefig(FIG / f"figS1_gepa_selection_vs_heldout.{ext}", bbox_inches="tight", pad_inches=0.03)


if __name__ == "__main__":
    main()
