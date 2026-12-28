"""Manuscript v1.0 (D-102): statistical / numerical consistency audit.

  python paper1-post-training/manuscript/v1.1_2026-12-28/scripts/audit_numbers.py   (stdlib only)
  -> ../data/number_audit.json ; exit code 1 if any check fails

Each check reads a value from an original result file, formats it the way the manuscript prints it, and asserts that
(a) the formatted string occurs in the manuscript sources (sections/*.typ) and (b) it matches the source at the printed
precision. Checks are grouped by manuscript section. A failing check is a contradiction to be flagged, not fixed silently.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[2]
TEXT = "\n".join(p.read_text() for p in sorted((HERE / "sections").glob("*.typ")))
TEXT = TEXT.replace("−", "-")
J = {}


def j(rel):
    if rel not in J:
        J[rel] = json.loads((ROOT / rel).read_text())
    return J[rel]


def f(x, d=2, sign=True):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return "0.00" if s in ("+0.00", "-0.00") and not sign else s


def ci(lo, hi, d=2):
    return f"[{f(lo, d)}, {f(hi, d)}]"


CHECKS = []


def check(cid, section, source, printed, value_repr=None):
    CHECKS.append({"id": cid, "section": section, "source": source, "printed": printed, "value": value_repr if value_repr is not None else printed})


def pp(x):  # fraction -> pp
    return 100 * x


def main():
    # ---------------- Paper-1 confirm replication
    rc = j("results/PT_replication_comparison.json")["splits"]["confirm"]["comparisons"]
    for k, lab in (("Q1_sft_vs_base", "Q1"), ("Q2_grpo_vs_base", "Q2"), ("Q3_sft_vs_grpo", "Q3"), ("Q4_compute_matched_sft500_vs_grpo100", "Q4"), ("Q5_exposure_matched_P1200_vs_grpo150_s42", "Q5")):
        c = rc[k]
        check(f"rep.{lab}", "6.1 / Tab. 3", "results/PT_replication_comparison.json", f"[{f(pp(c['delta']))}], [[{f(pp(c['ci95'][0]))}, {f(pp(c['ci95'][1]))}]]")
    q6 = rc["Q6_equiv_D_vs_sft_s42"]
    check("rep.Q6", "6.1 / Tab. 3", "results/PT_replication_comparison.json", f"[{f(pp(q6['delta']))}], [90 %: [{f(pp(q6['ci90'][0]))}, {f(pp(q6['ci90'][1]))}]]")
    ag = j("results/PT_replication_comparison.json")["splits"]["confirm"]["aggregate"]
    check("rep.levels", "Tab. 3", "results/PT_replication_comparison.json",
          f"base {pp(ag['A_base']['mean']):.1f}; SFT {pp(ag['B_sft']['mean']):.1f} ± {pp(ag['B_sft']['sd']):.1f}; GRPO {pp(ag['C_grpo']['mean']):.1f} ± {pp(ag['C_grpo']['sd']):.1f}")
    # ---------------- UTRB-v1 table (Tab. 4)
    U = j("results/UTRB_comparison.json")
    uj, uf = U["joint"], U["forced"]
    rows = {"qwen15_base": "[1.5B base]", "sft_orig": "[1.5B SFT (seed 42; 3-seed forced 82.5 ± 0.3)]", "grpo_orig": "[1.5B GRPO from base (150 steps)]",
            "sft_then_grpo": "[1.5B SFT→GRPO]", "sft_ctrl": "[1.5B matched-control SFT]", "sft_cur": "[1.5B curriculum hard-negative SFT]",
            "sft_hn": "[1.5B hard-negative SFT (HN-SFT)]", "grpo_uni": "[1.5B GRPO-uniform from HN-SFT]", "qwen7b_base": "[7B (no post-training)]"}
    for m, lab in rows.items():
        r = uj[m]
        s = f"{lab}, [{r['overall']:.1f}], [{r['no_call']:.1f}], [{r['correct_tool']:.1f}], [{uf[m]['forced_choice']:.1f}], [{r['call_auroc_s1']:.3f}]"
        check(f"utrb.{m}", "Tab. 4", "results/UTRB_comparison.json", s)
    k = uj["kimi_k31"]
    check("utrb.kimi", "Tab. 4", "results/UTRB_comparison.json", f"[Kimi K3.1 (frontier, API)], [{k['overall']:.1f}], [{k['no_call']:.1f}], [{k['correct_tool']:.1f}]")
    # ---------------- UTRB-v1 paired contrasts recomputed for the manuscript
    FD = json.loads((HERE / "data/figure_data.json").read_text())
    P = {p["label"]: p for p in FD["post_training_contrasts"]}
    for lab, printed_fmt in (("7B vs 1.5B base (same prompt)", 2), ("7B vs 1.5B SFT", 2)):
        c = P[lab]["joint"]
        check(f"pt.{lab}", "9", "data/figure_data.json (recomputed from UTRB-v1 rows)",
              f"{f(c['diff_pp'], 1)} pp [{f(c['ci95_pp'][0], 1)}, {f(c['ci95_pp'][1], 1)}]")
    for lab, fx, br in (("SFT vs base (1.5B)", 472, 89), ("7B vs 1.5B base (same prompt)", 501, 162), ("hard-negative SFT vs SFT", 518, 298)):
        assert P[lab]["fixed"] == fx and P[lab]["broken"] == br, (lab, P[lab]["fixed"], P[lab]["broken"])
        check(f"fb.{lab}", "8 / Fig. 6", "data/figure_data.json", f"{fx} / {br}" if lab != "hard-negative SFT vs SFT" else f"fixed {fx} items but broke {br}")
    V = {(v["model"], v["variant"]): v for v in FD["input_side_variants"]}
    q1 = V[("7B", "self-optimized rewrite")]
    check("fb.Q1", "8", "data/figure_data.json", f"{q1['fixed']} fixed / {q1['broken']} broken")
    # ---------------- S1-S4 registered contrasts (Tab. 5)
    s1 = j("results/S1_analysis.json")["contrasts"]
    check("S1.C4", "Tab. 5", "results/S1_analysis.json", f"{f(s1['C4_PRIMARY_error_vs_orig_base']['diff_pp'])} {ci(*s1['C4_PRIMARY_error_vs_orig_base']['ci95_pp'])}")
    check("S1.C3", "Tab. 5", "results/S1_analysis.json", f"{f(s1['C3_error_vs_generic_base']['diff_pp'])} {ci(*s1['C3_error_vs_generic_base']['ci95_pp'])}")
    check("S1.C5", "Tab. 5", "results/S1_analysis.json", f"{f(s1['C5_error_vs_orig_sft']['diff_pp'])} {ci(*s1['C5_error_vs_orig_sft']['ci95_pp'])}")
    sv = j("results/S1_analysis.json")["validation_V"]["contrasts"]
    vk = next(k for k in sv if "error_vs_orig_base" in k or k.startswith("C4"))
    check("S1.V", "7.1", "results/S1_analysis.json", f"{f(sv[vk]['diff_pp'])} {ci(*sv[vk]['ci95_pp'])}")
    s2 = j("results/S2_analysis.json")["contrasts"]
    for k2, cid in (("C1_PRIMARY_P4_vs_P0_base", "S2.C1"), ("C4_P3_vs_P0_base", "S2.C4"), ("C7_P4_vs_P0_sft", "S2.C7")):
        c = s2[k2]
        check(cid, "Tab. 5", "results/S2_analysis.json", f"{f(c['diff_pp'])} {ci(*c['ci95_pp'])}")
    s3 = j("results/S3_analysis.json")["contrasts"]
    check("S3.C1", "Tab. 5", "results/S3_analysis.json", f"{f(s3['C1_PRIMARY_P4_vs_P0_q7']['diff_pp'])} {ci(*s3['C1_PRIMARY_P4_vs_P0_q7']['ci95_pp'])}")
    check("S3.I1", "Tab. 5", "results/S3_analysis.json", f"{f(s3['I1_P4mP0_q7_vs_base']['diff_pp'])} {ci(*s3['I1_P4mP0_q7_vs_base']['ci95_pp'])}], [{s3['I1_P4mP0_q7_vs_base']['p_holm']:.3f}")
    s4 = j("results/S4_analysis.json")
    c4 = s4["contrasts"]
    for k4, cid in (("C1_PRIMARY_Q3_vs_P0", "S4.C1"), ("C2_CRIT_Q3_vs_P0Cal", "S4.C2"), ("C3_CRIT_Q3_vs_QC", "S4.C3"), ("C5_Q2_vs_P0", "S4.C5"), ("C6_P0Cal_vs_P0", "S4.C6")):
        c = c4[k4]
        printed = f"{f(c['diff_pp'])} {ci(*c['ci95_pp'])}".replace("[+0.00,", "[0.00,")
        if k4 == "C6_P0Cal_vs_P0":
            printed = printed.replace(" [", " pp [", 1)
        check(cid, "Tab. 5 / 8", "results/S4_analysis.json", printed)
    check("S4.auroc", "8", "results/S4_analysis.json", f"{s4['auroc_exact']['P0']:.4f} exact vs {s4['auroc_top20_P0']:.4f} top-20")
    check("S4.outcome", "Tab. 5", "results/S4_analysis.json", "NO-GO", s4.get("outcome"))
    # ---------------- confirm2 (Tab. 6)
    c2 = j("results/PT_confirm2_analysis.json")
    for c in c2["primary"]:
        cid = c["name"].split()[0]
        check(f"c2.{cid}", "Tab. 6", "results/PT_confirm2_analysis.json", f"{f(c['diff_pp'])} {ci(*c['ci95_pp'])}")
    jj = c2["joint"]
    check("c2.levels", "Tab. 6", "results/PT_confirm2_analysis.json",
          f"base {jj['qwen15_base']['overall']:.1f}; SFT {jj['sft_orig']['overall']:.1f}")
    check("c2.kimi_tool", "Tab. 6 / 11", "results/PT_confirm2_analysis.json", f"correct tool {jj['kimi_k31']['correct_tool']:.1f} vs SFT {jj['sft_orig']['correct_tool']:.1f}")
    check("c2.hn_missed", "11.2", "results/PT_confirm2_analysis.json", f"correct tool {jj['sft_hn']['correct_tool']:.1f} %, missed calls {jj['sft_hn']['missed_call']:.1f} %")
    # ---------------- matched call rate (post-training diagnostic)
    n7 = j("results/PT_N7B_analysis.json")["matched_call_rate"]
    up, dn = n7["upward_S-HN_to_S-conv_rate"]["delta_joint"], n7["downward_S-conv_to_S-HN_rate"]["delta_joint"]
    check("n7.up", "6.2", "results/PT_N7B_analysis.json", f"{f(pp(up[0]), 1)} pp [{f(pp(up[1][0]), 1)}, {f(pp(up[1][1]), 1)}]")
    check("n7.dn", "6.2", "results/PT_N7B_analysis.json", f"{f(pp(dn[0]), 1)} pp [{f(pp(dn[1][0]), 1)}, {f(pp(dn[1][1]), 1)}]")
    # ---------------- S4 loop (Tab. 7)
    lg = j("results/S4_optimization_log.json")
    exact = json.loads((HERE / "data/s4_loop_exact.json").read_text())  # recomputed from the stored V2g rows (log keeps 3 decimals)
    for r in lg["q3_rounds"]:
        for c in r["candidates"]:
            d = exact[c["label"]]
            check(f"loop.{c['label']}", "Tab. 7", "results/S4_optimization_log.json",
                  f"[{f(d['joint'])}], [{f(d['nocall_acc'])}], [{f(d['correct_tool'])}], [{f(d['missed_call'])}], [fail]".replace("[+0.00]", "[0.00]"))
            assert c["passes_gate"] is False
    # ---------------- E1 confirm3 (v1.1, D-104): registered table, propensity table, descriptive numbers
    e1 = j("results/E1_analysis.json")
    z = lambda t: t.replace("[+0.00]", "[0.00]").replace("+0.00 [", "0.00 [").replace("[+0.00, ", "[0.00, ")  # noqa: E731
    for k, c in e1["contrasts"].items():
        check(f"e1.{k}", "11 / Tab. confirm3", "results/E1_analysis.json", z(f"[{f(c['diff_pp'])} {ci(*c['ci95_pp'])}]"))
        if c.get("verdict", "").startswith("CONFIRMED NULL"):
            check(f"e1.verdict.{k}", "11 / Tab. confirm3", "results/E1_analysis.json", "[confirmed null]")
    for k in ("C7_SFT_vs_B_P0", "C8_SFT_vs_B_L3", "C9_SFT_vs_7B_P0"):
        assert e1["contrasts"][k]["verdict"] == "DIFFERENCE DETECTED" and e1["contrasts"][k]["p_holm"] < 0.05
    assert e1["registered_summary"]["input_side"].startswith("INPUT-SIDE NULL CONFIRMED")
    hi = max(e1["contrasts"][k]["ci95_pp"][1] for k in list(e1["contrasts"])[:6])
    check("e1.max_upper", "abstract / 7 / 11", "results/E1_analysis.json", f"{f(hi)} pp")
    check("e1.C9.holm", "11 / Tab. confirm3", "results/E1_analysis.json", f"[{e1['contrasts']['C9_SFT_vs_7B_P0']['p_holm']:.3f}]")
    mc = e1["matched_call_rate"]
    for a, lab in (("7B_Q2", "Q2"), ("7B_P3T", "P3T"), ("7B_QC2", "QC2"), ("7B_GEPAN", "GEPA-native")):
        d = mc[a]["arm_minus_P0_matched"]
        check(f"e1.matched.{lab}", "8 / Tab. propensity3", "results/E1_analysis.json", z(f"[{f(d['diff_pp'])} {ci(*d['ci95_pp'])}]"))
    for k, key in (("C7_SFT_vs_B_P0", "forced_choice"), ("C6_B_P3_vs_B_P0", "forced_choice"), ("C1_7B_Q2_vs_P0", "forced_choice")):
        d = e1["contrasts"][k][key]
        check(f"e1.fc.{k}", "8 / Tab. propensity3", "results/E1_analysis.json", f"[{f(d['diff_pp'])} {ci(*d['ci95_pp'])}]")
    dd = e1["descriptive"]
    for k in ("D1_7B_GEPAN_vs_P0", "D7_GRPOanc_vs_SFT", "D6_SFTCal_vs_SFT", "D9_SFTCal_vs_7B_P0Cal"):
        check(f"e1.{k}", "11 / Tab. confirm3", "results/E1_analysis.json", f"{f(dd[k]['diff_pp'])} {ci(*dd[k]['ci95_pp'])}")
    m = e1["metrics"]
    check("e1.levels", "Tab. confirm3", "results/E1_analysis.json",
          f"7B P0 {m['7B_P0']['joint']['pp']:.1f} / {m['7B_P0']['nocall_acc']['pp']:.1f} / {m['7B_P0']['correct_tool']['pp']:.1f} / {m['7B_P0']['forced_choice']['pp']:.1f}; "
          f"1.5B base {m['B_P0']['joint']['pp']:.1f} / {m['B_P0']['nocall_acc']['pp']:.1f} / {m['B_P0']['correct_tool']['pp']:.1f} / {m['B_P0']['forced_choice']['pp']:.1f}; "
          f"SFT {m['SFT']['joint']['pp']:.1f} / {m['SFT']['nocall_acc']['pp']:.1f} / {m['SFT']['correct_tool']['pp']:.1f} / {m['SFT']['forced_choice']['pp']:.1f}")
    g = j("results/E1_generalization.json")["contrasts"]["C9_SFT_vs_7B_P0"]
    check("e1.C9.utrb", "11", "results/E1_generalization.json", f"+{g['utrb_v1']['diff_pp']:.2f} {ci(*g['utrb_v1']['ci95_pp'])}")
    check("e1.C9.c2", "11", "results/E1_generalization.json", f"+{g['confirm2']['diff_pp']:.2f} {ci(*g['confirm2']['ci95_pp'])}")
    # ---------------- run
    res, bad = [], 0
    for c in CHECKS:
        printed = c["printed"].replace("−", "-")
        ok = printed in TEXT if c["printed"] != "NO-GO" else (c["value"] == "NO-GO" and "NO-GO" in TEXT)
        bad += not ok
        res.append(dict(c, found_in_manuscript=ok))
    out = {"decision": "D-102 / D-104 (v1.1)", "checks": len(res), "failed": bad, "results": res}
    (HERE / "data/number_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in res:
        if not r["found_in_manuscript"]:
            print("MISMATCH", r["id"], "| expected in text:", r["printed"])
    print(f"{len(res)} checks, {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
