"""D-111 manuscript-ready tables (separate from the v2.0 draft, which is not modified), from results/D111_analysis.json and
results/D111_reward_diagnostics.json.

  .venv/bin/python -I paper1-tool-routing/paper/d111_materials/make_d111_tables.py  -> paper1-tool-routing/paper/d111_materials/tables.md
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
A = json.loads((ROOT / "results/D111_analysis.json").read_text())
R = json.loads((ROOT / "results/D111_reward_diagnostics.json").read_text())
NAMES = {"G0": "G0 base", "G1": "G1 standard SFT", "G2": "G2 hard-negative SFT", "G3": "G3 base + GRPO", "G4": "G4 SFT + GRPO",
         "G5": "G5 HN-SFT + GRPO (R1)", "G5R0": "G5-R0 HN-SFT + GRPO (R0)", "G5s43": "G5 seed 43", "P2": "G0 + GEPA prompt",
         "G0+t": "G0 + cal. τ", "G1+t": "G1 + cal. τ", "G2+t": "G2 + cal. τ", "G3+t": "G3 + cal. τ", "G4+t": "G4 + cal. τ", "G5+t": "G5 + cal. τ"}
ORDER = ["G0", "G0+t", "P2", "G1", "G1+t", "G2", "G2+t", "G3", "G4", "G5", "G5R0", "G5s43"]


def pt(d):
    return f"{d['point']:.1f}"


def ci(d):
    return f"{d['point']:.1f} [{d['ci95'][0]:.1f}, {d['ci95'][1]:.1f}]"


def dc(c):
    return f"{c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}]"


L = ["# D-111 tables (generated; do not edit by hand)", "",
     "Source: `results/D111_analysis.json` and `results/D111_reward_diagnostics.json`.",
     "- **Scope:** Qwen2.5-1.5B-Instruct, one GRPO seed (42) unless noted.",
     "- **Confirmatory set:** the fresh sealed ACL-8 holdout, primary population, 95 % cluster-bootstrap CIs (10,000 resamples).",
     "- **Descriptive only:** ACL-7 and API-Bank are spent (API-Bank was evaluated twice in D-110, amendment A3); ACL-1 dev is development data.", ""]
d8 = A["datasets"]["acl8"]
lv = d8["levels"]
L += [f"## Table 1. ACL-8 holdout: per-arm levels ({d8['clusters']} requests, {d8['items']} items, 50 % NO_CALL)", "",
      "| Arm | Joint | CALL acc. | NO_CALL acc. | Missed call | False call | Forced choice | Call AUROC | Call rate | Invalid |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for a in ORDER:
    if a in lv:
        x = lv[a]
        L.append(f"| {NAMES.get(a, a)} | {ci(x['joint'])} | {pt(x['call_acc'])} | {pt(x['nocall_acc'])} | {pt(x['miss'])} | {pt(x['false_call'])} | "
                 f"{pt(x['forced'])} | {pt(x['auroc'])} | {pt(x['call_rate'])} | {pt(x['invalid'])} |")
L += ["", "AUROC is ×100. Missed call is a share of CALL items; false call is a share of NO_CALL items. τ is fitted on the ACL-8 cal split.", ""]
L += ["## Table 2. Registered primary contrasts (Holm family of 18; ACL-8)", "",
      "| Contrast | Metric | Δ [95 % CI] | Holm p | Class |", "|---|---|---:|---:|---|"]
KEYN = {"miss": "missed-call rate (↓)", "fc": "false-call rate (tolerance +5)", "forced": "forced choice", "auroc": "call AUROC",
        "mr": "matched-call-rate joint", "vt": "joint vs start + cal. τ"}
for k, c in A["primary"].items():
    L.append(f"| {c['pair']} | {KEYN[c['key']]} | {dc(c)} | {c['p_holm']:.4f} | {c['class']} |")
f = A["findings"]
L += ["", f"Findings: H1 = {f['H1']}; H2 = {f['H2']}; H5 = {f['H5']}.",
      f"Registered decision rule: **{A['research_decision_rule']['decision']}** ({A['research_decision_rule']['why']}).", ""]
L += ["## Table 3. Hidden-regression check (ACL-8; descriptive)", "",
      "| Contrast | Joint | CALL acc. | NO_CALL acc. | Forced | AUROC | Call rate | Hidden regression |", "|---|---:|---:|---:|---:|---:|---:|---|"]
for k, c in d8["hidden_regression"].items():
    L.append(f"| {k} | {dc(c['joint'])} | {dc(c['call_acc'])} | {dc(c['nocall_acc'])} | {dc(c['forced'])} | {dc(c['auroc'])} | {dc(c['call_rate'])} | "
             f"{'yes (' + ', '.join(c['declining_class']) + ')' if c['hidden_regression'] else 'no'} |")
L += ["", "Hidden regression means joint Δ ≥ 0 while CALL or NO_CALL accuracy falls by ≥ 5 pp with the CI upper bound below 0.", ""]
L += ["## Table 4. Prevalence: rankings and ends tests (ACL-8; simulated reweighting of the class pools)", "",
      "| NO_CALL prevalence | Ranking (best first) |", "|---|---|"]
for p, rk in d8["rankings"].items():
    L.append(f"| {int(float(p) * 100)} % | {' > '.join(rk)} |")
L += ["", "| Contrast | Δ at 10 % | Δ at 90 % | Reversal | Crossover prevalence |", "|---|---:|---:|---|---|"]
for k, e in d8["ends"].items():
    L.append(f"| {k} | {dc(e['joint@0.1'])} | {dc(e['joint@0.9'])} | {'yes' if e['reversal'] else 'no'} | "
             f"{', '.join(f'{x:.2f}' for x in e['crossover_prevalence']) or 'none'} |")
L += ["", "## Table 5. G5 − G2 and G4 − G5 by list construction and track (ACL-8)", "",
      "| Subset | Contrast | Missed call | False call | AUROC | Forced | Joint @10 % | Joint @90 % |", "|---|---|---:|---:|---:|---:|---:|---:|"]
for s, v in d8["subsets"].items():
    for k in ("G5-G2", "G4-G1", "G3-G0", "G5-G4"):
        if k in v:
            c = v[k]
            L.append(f"| {s} | {k} | {dc(c['miss'])} | {dc(c['false_call'])} | {dc(c['auroc'])} | {dc(c['forced'])} | {dc(c['joint@0.1'])} | {dc(c['joint@0.9'])} |")
L += ["", "## Table 6. Secondary contrasts (ACL-8)", "", "| Contrast | Metric | Δ [95 % CI] |", "|---|---|---:|"]
for k, v in d8["secondary"].items():
    if isinstance(v, dict):
        for m, c in v.items():
            if isinstance(c, dict):
                L.append(f"| {k} | {m} | {dc(c)} |")
    else:
        L.append(f"| {k} | prediction agreement | {100 * v:.1f} % |")
L += ["", "## Table 7. Descriptive replication on spent and development sets (levels)", "",
      "| Set | Arm | Joint | CALL acc. | NO_CALL acc. | Missed | False call | Forced | AUROC |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for ds, dn in (("acl7", "ACL-7 (spent)"), ("apibank", "API-Bank (spent; evaluated twice in D-110)"), ("dev", "ACL-1 dev")):
    dd = A["datasets"].get(ds, {})
    for a in ("G0", "G1", "G2", "G3", "G4", "G5", "G5R0", "G5s43"):
        if a in dd.get("levels", {}):
            x = dd["levels"][a]
            L.append(f"| {dn} | {NAMES[a]} | {pt(x['joint'])} | {pt(x['call_acc'])} | {pt(x['nocall_acc'])} | {pt(x['miss'])} | {pt(x['false_call'])} | "
                     f"{pt(x['forced'])} | {pt(x['auroc'])} |")
L += ["", "## Table 8. GRPO training: reward diagnostics and measured cost (seed 42 unless noted)", "",
      "| Run | Reward | Steps | Rollouts | Generated tokens | Processed tokens | Train wall (min) | Peak VRAM (GB) | Zero-var. groups, first / last 10 steps | Counterfactual zero-var. R0 / R1, last 10 | KL/token, last 10 | Invalid, first / last 10 |",
      "|---|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|"]
for r, d in R["runs"].items():
    if d.get("not_run") or "cost" not in d:
        continue
    c = d["cost"]
    rk = "R0" if not c["reward_weights"] else ("R1" if c["reward_weights"]["unnecessary_call"] == -0.5 else "R1b")
    L.append(f"| {r} | {rk} | {c['steps_done']} / {c['steps_planned']} | {c['rollouts']:,} | {c['generated_tokens']:,} | {c['tokens_processed']:,} | "
             f"{c['train_wall_s'] / 60:.1f} | {c['peak_reserved_gb']} | {d['first10']['actual_zero_variance_share']:.2f} / {d['last10']['actual_zero_variance_share']:.2f} | "
             f"{d['last10']['counterfactual']['R0']['zero_variance_share']:.2f} / {d['last10']['counterfactual']['R1']['zero_variance_share']:.2f} | "
             f"{d['last10']['kl_per_token']:.4f} | {d['first10']['invalid_rate']:.3f} / {d['last10']['invalid_rate']:.3f} |")
(HERE / "tables.md").write_text("\n".join(L) + "\n")
print(f"wrote {HERE / 'tables.md'} ({len(L)} lines)")
