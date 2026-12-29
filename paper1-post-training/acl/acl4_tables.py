"""Paper 1 ACL extension (D-107): render markdown tables from results/ACL2_analysis.json and results/ACL4_secondary.json.

  .venv/bin/python -I paper1-post-training/acl/acl4_tables.py > results/ACL4_tables.md

The reports quote these tables, so no number is transcribed by hand.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = json.load(open(ROOT / "results/ACL2_analysis.json"))
S = json.load(open(ROOT / "results/ACL4_secondary.json")) if (ROOT / "results/ACL4_secondary.json").exists() else None
TR = ("seen_tool", "unseen_tool", "unseen_family", "nocall")


def ci(c):
    return f"{c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}]" if c else "not run"


def f(v):
    return "–" if v is None else f"{v:.1f}"


def main() -> int:
    p = print
    p("## Primary contrasts (registered, Holm over P1–P6)\n")
    p("| ID | Contrast | Diff (pp) [95 % CI, request bootstrap] | Family-cluster CI | p | p (Holm) | Requests | Class |")
    p("|---|---|---|---|---|---|---|---|")
    for pid, v in R["primary"].items():
        s, c = v["spec"], v["result"]
        fc = c and c["family_cluster_bootstrap"]
        p(f"| {pid} | {s['family']} {s['x']} − {s['y']}, {s['metric']}, {s['subset']} | {ci(c)} | "
          f"{'[' + format(fc['ci95'][0], '+.1f') + ', ' + format(fc['ci95'][1], '+.1f') + '] (' + str(fc['clusters']) + ' clusters)' if fc else '–'} | "
          f"{c['p_two_sided'] if c else '–'} | {v['p_holm'] if v['p_holm'] is not None else '–'} | {c['clusters'] if c else '–'} | {v['class']} |")
    p("\n## Levels by arm (all 2,880 items unless stated; %)\n")
    cols = ["joint", "call_decision_acc", "balanced_acc", "correct_tool", "forced", "call_precision", "tool_call_precision",
            "call_recall", "false_call_rate", "missed_call_rate", "invalid_rate", "call_propensity", "call_auroc"]
    p("| Arm | " + " | ".join(cols) + " |")
    p("|---|" + "---|" * len(cols))
    for k in sorted(R["levels"]):
        lv = R["levels"][k]["all"]
        p(f"| {k} | " + " | ".join(("–" if lv.get(c) is None else (f"{lv[c]:.3f}" if c == "call_auroc" else f"{lv[c]:.1f}")) for c in cols) + " |")
    p("\n## By track (%)\n")
    p("| Arm | Track | Requests | joint | correct_tool | forced | missed_call | false_call | call_propensity | AUROC |")
    p("|---|---|---|---|---|---|---|---|---|---|")
    for k in sorted(R["levels"]):
        for t in TR:
            lv = R["levels"][k][t]
            p(f"| {k} | {t} | {lv['requests']} | {f(lv['joint'])} | {f(lv['correct_tool'])} | {f(lv['forced'])} | {f(lv['missed_call_rate'])} | "
              f"{f(lv['false_call_rate'])} | {f(lv['call_propensity'])} | {lv.get('call_auroc', '–')} |")
    p("\n## Selected secondary contrasts (95 % CI, request bootstrap; no multiplicity control)\n")
    p("| Contrast | Diff (pp) [95 % CI] | Family-cluster CI |")
    p("|---|---|---|")
    for k, c in R["secondary"].items():
        fam, rest = k.split(":", 1)
        pair, metric, sub = rest.split("|")
        if pair in ("M3-M0", "M4-M0", "M4-M3", "M1-M0", "M2-M0", "M3-M1", "M4-M1") and (metric != "correct_tool" or sub in TR):
            fc = c["family_cluster_bootstrap"]
            p(f"| {fam} {pair} {metric} {sub} | {ci(c)} | [{fc['ci95'][0]:+.1f}, {fc['ci95'][1]:+.1f}] |")
    p("\n## Matched call rate (descriptive; joint accuracy, all items)\n")
    p("| Arm @ rate | Target call rate | Joint | Reference arm joint |")
    p("|---|---|---|---|")
    for k, v in R["matched_call_rate"].items():
        p(f"| {k} | {v['target_call_rate']:.1f} | {v['joint']:.1f} | {v['reference_joint']:.1f} |")
    p("\n## Family-level forced-choice consistency (held-out families)\n")
    for k, v in R["family_level"].items():
        per = ", ".join(f"f{fm}: {d['diff_pp']:+.1f} (n={d['requests']})" for fm, d in v["per_family"].items())
        p(f"- **{k}:** {v['eligible_positive']} of {v['eligible_families']} eligible families positive. {per}")
    p("\n## M1 thresholds\n")
    for k, v in R["derived"].items():
        p(f"- {k}: tau (S1, fitted on M0 dev) = {v['tau_s1_dev']}")
    if not S:
        return 0
    p("\n# Exploratory / descriptive (acl4_secondary.py)\n")
    p("## Hard-negative trade-off and SFT effects by track (paired, request bootstrap; family-cluster CI)\n")
    p("| Contrast | Metric | Track | Diff (pp) [95 % CI] | Family-cluster CI |")
    p("|---|---|---|---|---|")
    for k, c in S["hard_negative"].items():
        if k.endswith("per_family"):
            continue
        pair, metric, t = k.split("|")
        fc = c["family_cluster_bootstrap"]
        p(f"| {pair} | {metric} | {t} | {ci(c)} | [{fc['ci95'][0]:+.1f}, {fc['ci95'][1]:+.1f}] |")
    p("\n## Per-family missed-call and forced-choice rates (held-out families, %)\n")
    for k, fl in S["hard_negative"].items():
        if k.endswith("per_family"):
            p(f"**{k.split('|')[0]}:**\n")
            keys = list(next(iter(fl.values())).keys())
            p("| Family | " + " | ".join(keys) + " |")
            p("|---|" + "---|" * len(keys))
            for fm, d in fl.items():
                p(f"| f{fm} | " + " | ".join(str(d[x]) for x in keys) + " |")
            p("")
    p("## Dev-calibrated threshold transfer (each arm's own dev-fitted S1 threshold applied to eval)\n")
    p("| Arm | tau | Dev call rate (greedy → at tau) | Track | Joint untuned → at tau | Missed-call untuned → at tau | False-call untuned → at tau |")
    p("|---|---|---|---|---|---|---|")
    for k, v in S["threshold_transfer"].items():
        for t in ("all",) + TR:
            u, d = v["eval_untuned"][t], v["eval_at_dev_tau"][t]
            p(f"| {k} | {v['tau_s1_dev']:.2f} | {v['dev_call_rate_greedy']:.1f} → {v['dev_call_rate_at_tau']:.1f} | {t} | {f(u['joint'])} → {f(d['joint'])} | "
              f"{f(u['missed_call_rate'])} → {f(d['missed_call_rate'])} | {f(u['false_call_rate'])} → {f(d['false_call_rate'])} |")
    p("\n## Matched call rate by track (descriptive)\n")
    p("| Arm @ rate | Track | Target call rate | Joint | Reference arm joint |")
    p("|---|---|---|---|---|")
    for k, v in S["matched_rate_by_track"].items():
        a, t = k.split("|")
        p(f"| {a} | {t} | {v['target_call_rate']:.1f} | {v['joint']:.1f} | {v['reference_joint']:.1f} |")
    p("\n## By candidate count K (forced choice on tool items / joint on all items, %)\n")
    ks = sorted({x.split("|")[0] for v in S["by_k_track"].values() for x in v}, key=lambda s: int(s[1:]))
    p("| Arm | Track | " + " | ".join(f"{k} forced / joint" for k in ks) + " |")
    p("|---|---|" + "---|" * len(ks))
    for arm, v in S["by_k_track"].items():
        for t in ("all",) + TR:
            p(f"| {arm} | {t} | " + " | ".join(f"{f(v[f'{k}|{t}']['forced'])} / {f(v[f'{k}|{t}']['joint'])}" for k in ks) + " |")
    if S.get("seed43"):
        p("\n## Seed 43 (reproducibility): the registered analysis rerun with seed-43 adapters\n")
        p("| ID | Diff (pp) [95 % CI] | p (Holm) | Class |")
        p("|---|---|---|---|")
        for pid, v in S["seed43"].get("registered_rerun", {}).items():
            c = {"diff_pp": v["diff_pp"], "ci95": v["ci95"]} if v["diff_pp"] is not None else None
            p(f"| {pid} | {ci(c)} | {v['p_holm']} | {v['class']} |")
        p("\n| Seed 43 − seed 42 | Diff (pp) [95 % CI] |")
        p("|---|---|")
        for k, c in S["seed43"].items():
            if "|" in k:
                p(f"| {k} | {ci(c)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
