"""Paper 1 ACL Tier 2 (D-108): render results/ACL5_analysis.json as markdown tables (no new statistics).

  .venv/bin/python -I paper1-post-training/acl/acl5_tables.py [--analysis results/ACL5_analysis.json] [--out results/ACL5_tables.md]
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FAM = {"granite": "Granite", "qwen": "Qwen"}
BN = {"bfcl": "BFCL", "w2c": "When2Call", "mt": "MetaTool"}
DEC = {"bfcl": "decision", "w2c": "decision", "mt": "decision"}


def f(v, nd=1):
    return "—" if v is None else (f"{v:.{nd}f}" if isinstance(v, (int, float)) else str(v))


def ci(c, key="diff"):
    if not c:
        return "—"
    return f"{c[key]:+.1f} [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", default=str(ROOT / "results/ACL5_analysis.json"))
    ap.add_argument("--out", default=str(ROOT / "results/ACL5_tables.md"))
    a = ap.parse_args()
    R = json.load(open(a.analysis))
    L, S = [], R["secondary"]
    L.append("# ACL5 tables (D-108; rendered from results/ACL5_analysis.json)\n")
    L.append("Status: BFCL and MetaTool are routing-only evaluations of official items; When2Call is an adapted evaluation. "
             "None is an official benchmark score. Primary subset ckpt_clean, test split.\n")
    L.append("## 1. Primary contrasts (Holm over ten)\n")
    L.append("| Id | H | Family | Contrast | Benchmark | Diff [95 % CI] | Holm p | Class | Tool-cluster CI | strict_unseen | history_clean | seed 43 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for p, v in R["primary"].items():
        s, r = v["spec"], v["result"]
        name = f"{s['x']} − {s['y']} {'forced' if s['metric'] == 'forced' else 'AUROC'}"
        tc = r and r.get("tool_cluster_bootstrap")
        L.append(f"| {p} | {s['hypothesis']} | {FAM[s['family']]} | {name} | {BN[s['bench']]} ({s['subset']}, {r and r['items']} items, {r and r['clusters']} clusters) | "
                 f"{ci(r)} | {f(v['p_holm'], 4)} | {v['class']} | {ci(tc) if tc else '—'} | {ci(S.get(p + '|subset=strict_unseen_tool'))} | "
                 f"{ci(S.get(p + '|subset=history_clean'))} | {ci(R['seed43'].get(p))} |")
    H = R["hypotheses"]
    L.append("\n## 2. Hypotheses and decision\n")
    L.append("| | Granite | Qwen | Overall |")
    L.append("|---|---|---|---|")
    for h in ("H1", "H2"):
        L.append(f"| {h} | {H[h + '_g']} | {H[h + '_q']} | **{H[h]}** |")
    L.append(f"| H3 | | | **{H['H3']}** |")
    L.append(f"| H4 (benchmarks where E3 − E1b joint ≥ +3, CI > 0) | {H['H4_benchmarks_E3_beats_E1b']['granite']} of 3 | "
             f"{H['H4_benchmarks_E3_beats_E1b']['qwen']} of 3 | **{H['H4']}** |")
    L.append(f"| H5 (material regressions) | | | **{H['H5']}** ({len(H['H5_material_regressions'])}: "
             + "; ".join(f"{x['arm']} {BN[x['bench']]} {x['diff']:+.1f}" for x in H["H5_material_regressions"]) + ") |")
    L.append(f"\nRobust on clean subsets: {json.dumps(H['primary_robust_on_clean_subsets'])}\n")
    L.append(f"**Registered Tier 3 decision: {H['decision_tier3']}**\n")
    L.append("## 3. NO_CALL prevalence (% of decision items; tool + no_call items)\n")
    L.append("| Benchmark | official | ckpt_clean | history_clean | strict_unseen_tool | dev |")
    L.append("|---|---|---|---|---|---|")
    for b, d in R["prevalence"].items():
        L.append(f"| {BN[b]} | " + " | ".join(f"{f(d[s]['nocall_prevalence_pct'])} ({d[s]['items']})" for s in
                                              ("official_eligible", "ckpt_clean", "history_clean", "strict_unseen_tool", "dev")) + " |")
    L.append("\nPrevalence counts all non-RFI items of the split; for MetaTool, scenario items (all CALL) are included here. "
             "The decision items alone (similar + reliability) are 50 % NO_CALL.\n")
    L.append("## 4. Levels per arm (ckpt_clean, test; decision items unless stated)\n")
    cols = ("joint", "forced_k2", "call_accuracy", "nocall_accuracy", "balanced_acc", "call_auroc", "call_propensity", "false_call_rate",
            "missed_call_rate", "tool_call_precision", "invalid_rate")
    for b in ("bfcl", "w2c", "mt"):
        L.append(f"### {BN[b]}\n")
        L.append("| Arm | " + " | ".join(cols) + " |")
        L.append("|---|" + "---|" * len(cols))
        for k in sorted(R["levels"][b], key=lambda x: (x.split(":")[0], x.split(":")[1].replace("E1b", "E1z"))):
            m = R["levels"][b][k]["ckpt_clean"][DEC[b]]
            if b == "mt":
                m = dict(m, forced_k2=R["levels"][b][k]["ckpt_clean"]["mt_similar"]["forced_k2"])
            L.append(f"| {k} | " + " | ".join(f(m.get(c), 3 if c == "call_auroc" else 1) for c in cols) + " |")
        L.append("")
    L.append("## 5. Per category (ckpt_clean, test): joint / forced (K ≥ 2) / call rate\n")
    for b in ("bfcl", "w2c", "mt"):
        tracks = sorted(t for t in R["levels"][b]["granite:E0"]["ckpt_clean"] if t.startswith(("bfcl_", "w2c_", "mt_")))
        L.append(f"### {BN[b]}\n")
        L.append("| Arm | " + " | ".join(tracks) + " |")
        L.append("|---|" + "---|" * len(tracks))
        for k in [f"{fa}:{e}" for fa in ("granite", "qwen") for e in ("E0", "E1", "E1b", "E2", "E3", "E4", "E5")]:
            if k not in R["levels"][b]:
                continue
            cells = []
            for t in tracks:
                m = R["levels"][b][k]["ckpt_clean"][t]
                if m.get("rfi_items"):
                    cells.append(f"call {f(m.get('rfi_call_rate'))}")
                elif m.get("nocall_items"):
                    cells.append(f"{f(m.get('nocall_accuracy'))} (NO_CALL acc)")
                else:
                    cells.append(f"{f(m.get('joint'))} / {f(m.get('forced_k2'))} / {f(m.get('call_accuracy'))}")
            L.append(f"| {k} | " + " | ".join(cells) + " |")
        L.append("")
    L.append("## 6. Threshold transfer (ckpt_clean, decision items)\n")
    L.append("| Family / benchmark | Arm | joint | call propensity | CALL acc | NO_CALL acc | balanced |")
    L.append("|---|---|---|---|---|---|---|")
    for key, d in R["threshold_transfer"].items():
        for arm, m in d.items():
            L.append(f"| {key} | {arm} | {f(m['joint'])} | {f(m['call_propensity'])} | {f(m['call_accuracy'])} | {f(m['nocall_accuracy'])} | {f(m['balanced_acc'])} |")
    L.append("\nE1 thresholds (frozen D-107): " + json.dumps(R["tau_d107"]) + ". E1b thresholds (benchmark dev): " +
             "; ".join(f"{k} τ = {v['tau_s1_dev']:.3f} (dev NO_CALL {v['dev_nocall_prevalence']} %, {v['dev_rows']} rows)" for k, v in R["derived"].items()) + "\n")
    L.append("## 7. Matched call rate (descriptive; E0 re-thresholded on its own score to the target arm's call rate)\n")
    L.append("| Family / benchmark / comparison | target call rate | re-thresholded joint | target arm joint | gap |")
    L.append("|---|---|---|---|---|")
    for k, v in R["matched_call_rate"].items():
        L.append(f"| {k} | {f(v['target_call_rate'])} | {f(v['joint'])} | {f(v['reference_joint'])} | {v['reference_joint'] - v['joint']:+.1f} |")
    L.append("\n## 8. Key secondary contrasts (ckpt_clean, test; descriptive)\n")
    L.append("| Family | Benchmark | Contrast | Metric | Diff [95 % CI] |")
    L.append("|---|---|---|---|---|")
    want = [("E2", "E0", "joint", "decision"), ("E3", "E0", "joint", "decision"), ("E3", "E2", "joint", "decision"),
            ("E3", "E0", "forced", None), ("E3", "E2", "forced", None), ("E2", "E0", "call_accuracy", "tool"),
            ("E3", "E0", "call_accuracy", "tool"), ("E3", "E2", "call_accuracy", "tool"), ("E2", "E0", "nocall_accuracy", "nocall"),
            ("E3", "E0", "nocall_accuracy", "nocall"), ("E3", "E2", "nocall_accuracy", "nocall"), ("E2", "E0", "auroc", "decision"),
            ("E3", "E0", "auroc", "decision"), ("E3", "E2", "balanced", "decision"), ("E1", "E0", "joint", "decision"),
            ("E1b", "E0", "joint", "decision"), ("E2", "E1b", "joint", "decision"), ("E3", "E1b", "joint", "decision"),
            ("E2", "E0", "call_accuracy", "rfi"), ("E3", "E0", "call_accuracy", "rfi")]
    for fa in ("granite", "qwen"):
        for b in ("bfcl", "w2c", "mt"):
            for x, y, kd, sl in want:
                sl2 = sl or ("mt_similar" if b == "mt" else "forced_k2")
                c = S.get(f"{fa}:{x}-{y}|{b}|{kd}|{sl2}")
                if c:
                    L.append(f"| {FAM[fa]} | {BN[b]} | {x} − {y} | {kd} ({sl2}) | {ci(c)} |")
    L.append("\n## 9. Seed 43 (E4 / E5) vs seed 42 (E2 / E3) arms, descriptive\n")
    L.append("| Family | Benchmark | Contrast | Metric | Diff [95 % CI] |")
    L.append("|---|---|---|---|---|")
    for fa in ("granite", "qwen"):
        for b in ("bfcl", "w2c", "mt"):
            for x, y, kd, sl in (("E4", "E2", "joint", "decision"), ("E5", "E3", "joint", "decision"), ("E4", "E2", "forced", None),
                                 ("E5", "E3", "forced", None), ("E5", "E4", "auroc", "decision")):
                sl2 = sl or ("mt_similar" if b == "mt" else "forced_k2")
                c = S.get(f"{fa}:{x}-{y}|{b}|{kd}|{sl2}")
                if c:
                    L.append(f"| {FAM[fa]} | {BN[b]} | {x} − {y} | {kd} ({sl2}) | {ci(c)} |")
    Path(a.out).write_text("\n".join(L) + "\n")
    print(a.out, len(L), "lines")


if __name__ == "__main__":
    main()
