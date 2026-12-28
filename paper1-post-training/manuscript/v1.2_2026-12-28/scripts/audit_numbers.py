"""Manuscript v1.0 (D-102), extended for v1.1 (D-104) and v1.2 (D-105): statistical / numerical consistency audit.

  python paper1-post-training/manuscript/v1.2_2026-12-28/scripts/audit_numbers.py   (stdlib only)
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

    # ---------------- v1.2 (D-105): automated audit (F1) and post hoc sensitivity (F2)
    F2 = j("results/F2_sensitivity.json")
    c3 = F2["contrasts"]["confirm3"]
    sub = lambda cid, k: c3[cid]["subsets"][k]  # noqa: E731
    rowmap = {"S0_full": "full set, registered", "S1b_minus_ambiguous_requests": "− ambiguous requests",
              "S2b_minus_semantic_neighbours": "− semantic neighbours", "S6_minus_heuristic_flags": "− heuristic label flags",
              "S7_minus_all_flags": "− all flags", "S3a_minus_familiar_gold": "− familiar-gold tool requests"}
    for k, lab in rowmap.items():
        sz = F2["subset_sizes"]["confirm3"][k]
        hi = max(sub(c, k)["joint"]["ci95_pp"][1] for c in ("C1", "C2", "C3", "C4", "C5", "C6"))
        c7, c9 = sub("C7", k)["joint"], sub("C9", k)["joint"]
        fc = sub("C7", k)["forced_choice"]["diff_pp"]
        his = f"{f(hi)}" + ("#super[a]" if k == "S3a_minus_familiar_gold" else "")
        printed = (f"[{lab} ({sz['tool_requests']} / {sz['nocall_requests']})], [{his}], [{f(c7['diff_pp'])} {ci(*c7['ci95_pp'])}], "
                   f"[{f(fc)}], [{f(c9['diff_pp'])} {ci(*c9['ci95_pp'])}]")
        check(f"f2.tab.{k}", "12 / Tab. sensitivity", "results/F2_sensitivity.json", printed)
    c6 = sub("C6", "S3a_minus_familiar_gold")
    check("f2.C6.S3a", "12", "results/F2_sensitivity.json", f"{f(c6['joint']['diff_pp'])} pp {ci(*c6['joint']['ci95_pp'])}")
    check("f2.C6.S3a.nc", "12", "results/F2_sensitivity.json", f"NO_CALL {f(c6['nocall_acc']['diff_pp'], 1)}, correct tool {f(c6['correct_tool']['diff_pp'], 1)}")
    c7s = [sub("C7", k)["joint"] for k in F2["contrasts"]["confirm3"]["C7"]["subsets"] if sub("C7", k)["feasible_joint"] and not k.startswith("S4_k")]
    check("f2.C7.range", "12", "results/F2_sensitivity.json", f"{f(min(x['diff_pp'] for x in c7s))} to {f(max(x['diff_pp'] for x in c7s))} pp, every lower bound ≥ {f(min(x['ci95_pp'][0] for x in c7s))}")
    c7k = [sub("C7", f"S4_k{k}")["joint"]["diff_pp"] for k in (5, 10, 20, 50, 100)]
    check("f2.C7.byk", "12", "results/F2_sensitivity.json", f"from {f(min(c7k))} to {f(max(c7k))} pp across candidate counts")
    c2s = F2["contrasts"]["confirm2"]["C7"]["subsets"]
    check("f2.c2.unseen", "12", "results/F2_sensitivity.json", f"{f(c2s['R3u_unseen_tool']['joint']['diff_pp'])} on unseen tools and {f(c2s['R3s_seen_tool']['joint']['diff_pp'])} on seen tools")
    c9s = F2["contrasts"]["confirm2"]["C9"]["subsets"]["R3s_seen_tool"]["joint"]
    check("f2.c2.C9seen", "12", "results/F2_sensitivity.json", f"{f(c9s['diff_pp'])} {ci(*c9s['ci95_pp'])}")
    N = F2["label_noise"]["confirm3"]
    nz = lambda cid, e, v: N[cid]["random"][e][v]["fraction_holds"]  # noqa: E731
    inp = ("C1", "C2", "C3", "C4", "C5", "C6")
    printed = (f"[20 % of requests mislabelled at random], [≥ {min(nz(c, '0.2', 'symmetric') for c in inp):.3f} (all six)], [{nz('C7', '0.2', 'symmetric'):.2f}], "
               f"[{nz('C7_forced_choice', '0.2', 'symmetric'):.2f}], [{nz('C9', '0.2', 'symmetric'):.2f}]")
    check("f2.noise.20", "Tab. sensitivity", "results/F2_sensitivity.json", printed)
    printed = (f"[10 % mislabelled, only where it hurts the claim], [≥ {min(nz(c, '0.1', 'one_sided') for c in inp):.3f} (all six)], [{nz('C7', '0.1', 'one_sided'):.2f}], "
               f"[{nz('C7_forced_choice', '0.1', 'one_sided'):.2f}], [{nz('C9', '0.1', 'one_sided'):.2f}]")
    check("f2.noise.10", "Tab. sensitivity", "results/F2_sensitivity.json", printed)
    adv = lambda cid: N[cid]["adversarial"]["swap"]["m_claim_fails"]  # noqa: E731
    ms = [adv(c) for c in inp if adv(c)]
    check("f2.adv", "Tab. sensitivity", "results/F2_sensitivity.json", f"[{min(ms)}–{max(ms)}], [{adv('C7')}], [{adv('C7_forced_choice')}], [{adv('C9')}]")
    check("f2.C7.mean20", "12", "results/F2_sensitivity.json", f"mean SFT − base is {f(N['C7']['random']['0.2']['symmetric']['mean_pp'], 1)} pp")
    check("f2.C9.sym10", "12", "results/F2_sensitivity.json", f"{round(100 * nz('C9', '0.1', 'symmetric'))} % of draws at 10 % noise and in {round(100 * nz('C9', '0.2', 'symmetric'))} % at 20 %")
    dc = F2["disagreement_C9"]["confirm3"]
    sw = sum(v for k, v in dc.items() if "SFT=correct" in k)
    bw = sum(v for k, v in dc.items() if "7B_P0=correct" in k)
    check("f2.dec", "12", "results/F2_sensitivity.json", f"SFT wins {sw} and the 7B {bw} of the {sw + bw} items")
    check("f2.dec.tool", "12", "results/F2_sensitivity.json",
          f"7B wrong tool {dc['tool: SFT=correct_tool / 7B_P0=wrong_tool']} vs SFT {dc['tool: SFT=wrong_tool / 7B_P0=correct_tool']}, and 7B missed call {dc['tool: SFT=correct_tool / 7B_P0=missed_call']} vs SFT {dc['tool: SFT=missed_call / 7B_P0=correct_tool']}")
    O = F2["oracle_propensity"]["confirm3"]
    ob, o7 = O["B_P0_rethresholded_vs_SFT"], O["7B_P0_rethresholded_vs_SFT"]
    check("f2.oracle.match", "12", "results/F2_sensitivity.json", f"the base model reaches {ob['matched_call_rate']['joint_pp']:.2f} % joint accuracy")
    check("f2.oracle.best", "12", "results/F2_sensitivity.json", f"it reaches {ob['oracle_best']['joint_pp']:.2f} %, against SFT's {ob['SFT_raw_joint_pp']:.2f} %. SFT stays {f(ob['oracle_best']['SFT_minus_this']['diff_pp'])} pp {ci(*ob['oracle_best']['SFT_minus_this']['ci95_pp'])} ahead")
    check("f2.oracle.7b", "12", "results/F2_sensitivity.json", f"SFT {f(o7['oracle_best']['SFT_minus_this']['diff_pp'])} pp {ci(*o7['oracle_best']['SFT_minus_this']['ci95_pp'])} ahead")
    CAL = F2["calibration"]
    def pct(x):                      # fractions are stored to 4 decimals; nudge before rounding to 1 decimal
        return f"{100 * x + 1e-6:.1f} %"
    check("f2.shift.tool", "Tab. shift", "results/F2_sensitivity.json",
          f"[tool items below the threshold (become missed calls)], [{pct(CAL['utrb_v1']['frac_tool_below_tau'])}], [{pct(CAL['confirm2']['frac_tool_below_tau'])}], [{pct(CAL['confirm3']['frac_tool_below_tau'])}]")
    check("f2.shift.nc", "Tab. shift", "results/F2_sensitivity.json",
          f"[NO_CALL items above the threshold (calls the threshold removes)], [{pct(1 - CAL['utrb_v1']['frac_nocall_below_tau'])}], [{pct(1 - CAL['confirm2']['frac_nocall_below_tau'])}], [{pct(1 - CAL['confirm3']['frac_nocall_below_tau'])}]")
    check("f2.shift.raw", "Tab. shift", "results/F2_sensitivity.json",
          f"[raw SFT NO_CALL accuracy], [{CAL['utrb_v1']['raw']['nocall_acc']['pp']:.1f}], [{CAL['confirm2']['raw']['nocall_acc']['pp']:.1f}], [{CAL['confirm3']['raw']['nocall_acc']['pp']:.1f}]")
    check("f2.shift.delta", "Tab. shift", "results/F2_sensitivity.json",
          f"[Δ joint, thresholded − raw SFT (pp)], [{f(CAL['utrb_v1']['SFTCal_minus_SFT']['joint']['diff_pp'])}], [{f(CAL['confirm2']['SFTCal_minus_SFT']['joint']['diff_pp'])}], [{f(CAL['confirm3']['SFTCal_minus_SFT']['joint']['diff_pp'])}]")
    A = j("results/F1_data_quality_audit.json")["sets"]
    o = [A[x]["candidate_ordering"]["chi2_vs_uniform_df4"] for x in ("utrb_v1", "confirm2", "confirm3")]
    check("f1.chi2", "Tab. audit", "results/F1_data_quality_audit.json", f"[{o[0]:.2f}], [{o[1]:.2f}], [{o[2]:.2f}]")
    am = [f"{A[x]['flag_ambiguous_items']} / {A[x]['provenance_requests']['requests_with_any_flag_ambiguous_item']}" for x in ("utrb_v1", "confirm2", "confirm3")]
    check("f1.amb", "Tab. audit", "results/F1_data_quality_audit.json", f"[ambiguity flag: items / requests], [{am[0]}], [{am[1]}], [{am[2]}]")
    em = [f"{A[x]['semantic_heuristics']['tool_requests_gold_not_embedding_top1_at_every_k']} / {A[x]['training_overlap_requests']['tool_requests']}" for x in ("utrb_v1", "confirm2", "confirm3")]
    check("f1.emb", "Tab. audit", "results/F1_data_quality_audit.json", f"[{em[0]}], [{em[1]}], [{em[2]}]")
    md = [f"{A[x]['semantic_heuristics']['nocall_items_max_request_candidate_cos_quantiles(50,90,99,max)'][0]:.2f}" for x in ("utrb_v1", "confirm2", "confirm3")]
    check("f1.nccos", "Tab. audit", "results/F1_data_quality_audit.json", f"[NO_CALL items: median maximum request–candidate cosine], [{md[0]}], [{md[1]}], [{md[2]}]")
    fg = [A[x]["training_overlap_requests"]["tool_requests_gold_name_in_training_golds_exact_unnormalised"]["SFT (sftconv)"] for x in ("utrb_v1", "confirm2", "confirm3")]
    check("f1.fam", "Tab. audit", "results/F1_data_quality_audit.json", f"[{fg[0]} / 421], [{fg[1]} / 305], [{fg[2]} / 220]")
    # ---------------- run
    res, bad = [], 0
    for c in CHECKS:
        printed = c["printed"].replace("−", "-")
        ok = printed in TEXT if c["printed"] != "NO-GO" else (c["value"] == "NO-GO" and "NO-GO" in TEXT)
        bad += not ok
        res.append(dict(c, found_in_manuscript=ok))
    out = {"decision": "D-102 / D-104 / D-105 (v1.2)", "checks": len(res), "failed": bad, "results": res}
    (HERE / "data/number_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in res:
        if not r["found_in_manuscript"]:
            print("MISMATCH", r["id"], "| expected in text:", r["printed"])
    print(f"{len(res)} checks, {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
