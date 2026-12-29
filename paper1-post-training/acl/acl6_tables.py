"""ACL Tier 3 (D-109): Markdown tables from results/ACL6_analysis.json (no new statistics).
  .venv/bin/python -I paper1-post-training/acl/acl6_tables.py   -> results/ACL6_tables.md"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = json.loads((ROOT / "results/ACL6_analysis.json").read_text())
ARMS = ["R0", "R1", "R2", "P1", "R3", "R3b", "R3c", "PN0", "PN1", "R4", "R5", "R6", "R7", "R4b", "R5b", "R6b", "R7b"]
L = []


def ci(x):
    return "—" if x is None else f"{x['point']:.1f} [{x['ci95'][0]:.1f}, {x['ci95'][1]:.1f}]"


def pt(x):
    return "—" if x is None else f"{x['point']:.1f}"


L.append("# ACL-6 tables (generated from results/ACL6_analysis.json; primary population = semantic-clean holdout)\n")
L.append(f"Primary population: {A.get('primary_population')}. Bootstrap: {A['bootstrap']}.\n")
for fam, lv in A["levels"].items():
    L.append(f"\n## {fam}: levels (%, 95% CI)\n")
    L.append("| Arm | Joint (natural) | Joint @0.5 | CALL acc | NO_CALL acc | Missed call | Wrong tool/invalid | False call | Call rate | Forced | AUROC | Invalid |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        if a in lv:
            m = lv[a]
            L.append(f"| {a} | {ci(m['joint'])} | {ci(m['joint@0.5'])} | {ci(m['call_acc'])} | {ci(m['nocall_acc'])} | {pt(m['miss'])} | "
                     f"{pt(m['wrong'])} | {pt(m['false_call'])} | {pt(m['call_rate'])} | {ci(m['forced'])} | {ci(m['auroc'])} | {pt(m['invalid'])} |")
L.append("\n## Primary contrasts (Holm over ten)\n")
L.append("| ID | Family | Contrast | Metric | Diff [95% CI] | p (boot) | p (Holm) | Class |")
L.append("|---|---|---|---|---|---|---|---|")
for k, c in A["primary"].items():
    L.append(f"| {k} | {c['family']} | {c['y']} − {c['x']} | {c['metric']} | {c['diff_pp']:+.2f} [{c['ci95'][0]:+.2f}, {c['ci95'][1]:+.2f}] | "
             f"{c['p_boot']:.4f} | {c['p_holm']:.4f} | {c['class']} |")
L.append("\n## Hypotheses\n")
for k, v in A["hypotheses"].items():
    L.append(f"- **{k}**: {v}")
if "sensitivity_full_holdout" in A:
    L.append("\n## Sensitivity: full 492-request holdout (registered)\n")
    L.append("| ID | Diff [95% CI] | Class |")
    L.append("|---|---|---|")
    for k, c in A["sensitivity_full_holdout"]["primary"].items():
        L.append(f"| {k} | {c['diff_pp']:+.2f} [{c['ci95'][0]:+.2f}, {c['ci95'][1]:+.2f}] | {c['class']} |")
    L.append("\nHypotheses (full holdout): " + "; ".join(f"{k} {v}" for k, v in A["sensitivity_full_holdout"]["hypotheses"].items()))
for fam, pv in A["prevalence"].items():
    L.append(f"\n## {fam}: joint accuracy vs NO_CALL prevalence (reweighted from the fixed class pools; not independent runs)\n")
    ps = list(next(iter(pv.values())).keys())
    L.append("| Arm | " + " | ".join(f"p={p}" for p in ps) + " |")
    L.append("|---|" + "---|" * len(ps))
    for a in ARMS:
        if a in pv:
            L.append(f"| {a} | " + " | ".join(pt(pv[a][p]["joint"]) for p in ps) + " |")
    L.append(f"\nExpected error cost (cost vector B: missed call ×3), {fam}:\n")
    L.append("| Arm | " + " | ".join(f"p={p}" for p in ps) + " |")
    L.append("|---|" + "---|" * len(ps))
    for a in ARMS:
        if a in pv:
            L.append(f"| {a} | " + " | ".join(pt(pv[a][p]["cost_B_missed_call_x3"]) for p in ps) + " |")
for fam, hr in A["hidden_regressions"].items():
    L.append(f"\n## {fam}: hidden-regression pairs (registered H4 rule)\n")
    L.append("| Pair | Joint (natural) | Joint @0.5 | CALL acc | NO_CALL acc | AUROC | Hidden missed-call regression |")
    L.append("|---|---|---|---|---|---|---|")
    for k, v in hr.items():
        f = lambda c: f"{c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}]"  # noqa: E731
        L.append(f"| {k} | {f(v['joint_natural'])} | {f(v['joint@0.5'])} | {f(v['call_acc'])} | {f(v['nocall_acc'])} | {f(v['auroc'])} | "
                 f"{'**yes**' if v['hidden_missed_call_regression'] else 'no'} |")
for fam, rv in A["rank_reversals"].items():
    L.append(f"\n## {fam}: significant rank reversals (registered H5 rule): {len(rv)}\n")
    for r in rv[:25]:
        L.append(f"- {r['pair']} under {r['shift']}: {r['first']['diff_pp']:+.1f} [{r['first']['ci95'][0]:+.1f}, {r['first']['ci95'][1]:+.1f}] vs "
                 f"{r['second']['diff_pp']:+.1f} [{r['second']['ci95'][0]:+.1f}, {r['second']['ci95'][1]:+.1f}]")
for fam, sb in A["subsets"].items():
    L.append(f"\n## {fam}: conditional subsets (secondary; CALL acc / NO_CALL acc / AUROC / forced)\n")
    subs = list(next(iter(sb.values())).keys())
    L.append("| Subset | " + " | ".join(sb.keys()) + " |")
    L.append("|---|" + "---|" * len(sb))
    for s in subs:
        L.append(f"| {s} | " + " | ".join(f"{pt(sb[a][s]['call_acc'])} / {pt(sb[a][s]['nocall_acc'])} / {pt(sb[a][s]['auroc'])} / {pt(sb[a][s]['forced'])}"
                                         for a in sb) + " |")
for fam, mr in A["matched_rate"].items():
    L.append(f"\n## {fam}: matched call rate\n")
    L.append(f"Deployable operating point: cal-derived τ at the cal CALL share ({mr['deployable_target_rate_from_cal']}).\n")
    L.append("| Arm | τ | Joint | Joint @0.5 | CALL acc | NO_CALL acc | Call rate |")
    L.append("|---|---|---|---|---|---|---|")
    for a, v in mr["deployable"].items():
        L.append(f"| {a} | {v['tau']:.3f} | {ci(v['joint'])} | {ci(v['joint@0.5'])} | {ci(v['call_acc'])} | {ci(v['nocall_acc'])} | {pt(v['call_rate'])} |")
    for k, v in mr.items():
        if k.endswith("_deployable") and "-" in k:
            L.append(f"\n{k}: " + "; ".join(f"{m} {c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}]" for m, c in v.items()))
    L.append("\nRetrospective (holdout-score quantiles; descriptive, NON-deployable): joint / CALL acc at call rate 0.4 / 0.5 / 0.6 / 0.7\n")
    for a, v in mr["retrospective_descriptive_non_deployable"].items():
        L.append(f"- {a}: " + "; ".join(f"{r}: {x['joint']:.1f} / {x['call_acc']:.1f}" for r, x in v.items()))
for fam, tr in A["threshold_robustness"].items():
    L.append(f"\n## {fam}: threshold robustness (joint accuracy at prevalence p; prevalence-adjusted and oracle are descriptive)\n")
    L.append("| Arm | p | native | D-107 τ | cal τ | prevalence-adjusted τ | oracle τ (upper bound) |")
    L.append("|---|---|---|---|---|---|---|")
    for a, o in tr.items():
        for p, v in o.items():
            L.append(f"| {a} | {p} | {v['native']:.1f} | {v['d107_tau']:.1f} | {v['cal_tau']:.1f} | {v['prevalence_adjusted_tau_descriptive']:.1f} | "
                     f"{v['oracle_tau_descriptive_upper_bound']:.1f} |")
L.append("\n## Consistency checks (H6)\n")
for c in A["consistency"]["checks"]:
    L.append(f"- {c['check']}: {'agree' if c['agree'] else 'DISAGREE'}")
L.append(f"\nAgreement share: {A['consistency']['agree_share']}")
(ROOT / "results/ACL6_tables.md").write_text("\n".join(L) + "\n")
print("wrote results/ACL6_tables.md", len(L), "lines")
