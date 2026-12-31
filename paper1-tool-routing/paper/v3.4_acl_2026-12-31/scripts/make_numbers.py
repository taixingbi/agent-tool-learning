"""Generate the numbers and tables of the ACL draft v3.4 from the stored analysis outputs (no new statistics).

  .venv/bin/python -I paper1-tool-routing/paper/v3.4_acl_2026-12-31/scripts/make_numbers.py

Reads   results/D110_analysis.json, D110_phasec.json, D111_analysis.json, D112_posthoc.json, D112_intervals.json, D112_flips.json,
        D113_analysis.json, D113_clean_analysis.json, D113_shortcut_audit.json, D114_analysis.json, D115_audit.json, D115_tool_clusters.json, D115_public_audit.json, D116_analysis.json, D116_kind.json, D116_rules.json, D116_toolgrad.json,
        results/ACL6_analysis.json, results/ACL6_gepa_runs.json, results/ACL6_window_acl6_w1.json,
        data/manifests/derived/pt_acl6.json, results/ACL6_contamination.json
Writes  generated/numbers.tex  (\\val{key} lookups; an undefined key stops the build)
        generated/tab_*.tex    (tables included by the sections)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[4]
A = json.loads((ROOT / "results/ACL6_analysis.json").read_text())
G = json.loads((ROOT / "results/ACL6_gepa_runs.json").read_text())
W = json.loads((ROOT / "results/ACL6_window_acl6_w1.json").read_text())
M = json.loads((ROOT / "data/manifests/derived/pt_acl6.json").read_text())
C = json.loads((ROOT / "results/ACL6_contamination.json").read_text())
OUT = HERE / "generated"
OUT.mkdir(exist_ok=True)
FAM = {"q": "qwen", "g": "granite"}
V = {}


def f1(x):
    return f"{x:.1f}"


def sg(x):
    """signed, one decimal; values that round to zero print as 0.0 (no sign)"""
    if round(x, 1) == 0:
        return "0.0"
    return f"+{x:.1f}" if x > 0 else f"$-${abs(x):.1f}"


def put(k, v):
    assert k not in V, k
    V[k] = v


# levels
for s, fam in FAM.items():
    for arm, m in A["levels"][fam].items():
        for met, val in m.items():
            if isinstance(val, dict):
                put(f"{s}.{arm}.{met}", f1(val["point"]))
                put(f"{s}.{arm}.{met}.ci", f"[{f1(val['ci95'][0])}, {f1(val['ci95'][1])}]")
# primary contrasts
for k, c in A["primary"].items():
    put(f"p.{k}", sg(c["diff_pp"]))
    put(f"p.{k}.ci", f"[{sg(c['ci95'][0])}, {sg(c['ci95'][1])}]")
    put(f"p.{k}.holm", "<0.001" if c["p_holm"] < 0.001 else f"{c['p_holm']:.3f}")
    put(f"p.{k}.cls", c["class"])
# prevalence
for s, fam in FAM.items():
    for arm, pv in A["prevalence"][fam].items():
        for p, d in pv.items():
            put(f"{s}.{arm}.prev{p}", f1(d["joint"]["point"]))
            put(f"{s}.{arm}.costB{p}", f1(d["cost_B_missed_call_x3"]["point"]))
# matched rate
for s, fam in FAM.items():
    mr = A["matched_rate"][fam]
    for arm, d in mr["deployable"].items():
        for met in ("joint", "call_acc", "nocall_acc", "call_rate", "joint@0.5"):
            put(f"{s}.{arm}.mr.{met}", f1(d[met]["point"]))
    for k, d in mr.items():
        if k.endswith("_deployable") and "-" in k:
            for met, c in d.items():
                put(f"{s}.mr.{k.replace('_deployable', '')}.{met}", sg(c["diff_pp"]))
                put(f"{s}.mr.{k.replace('_deployable', '')}.{met}.ci", f"[{sg(c['ci95'][0])}, {sg(c['ci95'][1])}]")
# hidden regressions
for s, fam in FAM.items():
    for pair, d in A["hidden_regressions"][fam].items():
        for met in ("joint_natural", "joint@0.5", "call_acc", "nocall_acc", "auroc"):
            put(f"{s}.hr.{pair}.{met}", sg(d[met]["diff_pp"]))
        put(f"{s}.hr.{pair}.call_acc.ci", f"[{sg(d['call_acc']['ci95'][0])}, {sg(d['call_acc']['ci95'][1])}]")
        put(f"{s}.hr.{pair}.hidden", "yes" if d["hidden_missed_call_regression"] else "no")
# subsets
for s, fam in FAM.items():
    for arm, sb in A["subsets"][fam].items():
        for sub, d in sb.items():
            for met, val in d.items():
                put(f"{s}.{arm}.{sub}.{met}", f1(val["point"]))
# threshold robustness
for s, fam in FAM.items():
    for arm, d in A["threshold_robustness"][fam].items():
        for p, v in d.items():
            for k2 in ("native", "d107_tau", "cal_tau", "prevalence_adjusted_tau_descriptive", "oracle_tau_descriptive_upper_bound"):
                put(f"{s}.{arm}.tr{p}.{k2.split('_')[0]}", f1(v[k2]))
# reversals, consistency, hypotheses
for s, fam in FAM.items():
    put(f"{s}.nrev", str(len(A["rank_reversals"][fam])))
    for r in A["rank_reversals"][fam]:
        if r["pair"] == "R5-R4" and r["shift"].startswith("prevalence"):
            put(f"{s}.rev.R5-R4.p01", sg(r["first"]["diff_pp"]))
            put(f"{s}.rev.R5-R4.p01.ci", f"[{sg(r['first']['ci95'][0])}, {sg(r['first']['ci95'][1])}]")
            put(f"{s}.rev.R5-R4.p09", sg(r["second"]["diff_pp"]))
            put(f"{s}.rev.R5-R4.p09.ci", f"[{sg(r['second']['ci95'][0])}, {sg(r['second']['ci95'][1])}]")
for h, v in A["hypotheses"].items():
    put(f"h.{h}", str(v))
# seed replicates
for ch in A["consistency"]["checks"]:
    if "replicate" in ch:
        put(f"rep.{ch['check'].split()[0]}", sg(ch["replicate"]["diff_pp"]))
# data, GEPA, window
hf = M["files"]["holdout"]
put("d.hold.req", str(hf["requests"]))
put("d.hold.items", f"{hf['items']:,}")
put("d.prim.req", str(A["bootstrap"]["call_requests"] + A["bootstrap"]["nocall_requests"]))
put("d.prim.call", str(A["bootstrap"]["call_requests"]))
put("d.prim.nc", str(A["bootstrap"]["nocall_requests"]))
put("d.prim.items", f"{A['holdout_items']:,}")
put("d.excl", str(A["primary_population"]["excluded_requests"]))
put("d.cal.req", str(M["files"]["cal"]["requests"]))
put("d.sel.req", str(M["files"]["sel"]["requests"]))
put("d.opt.n", str(M["files"]["opt"]["items"]))
put("d.par.n", str(M["files"]["pareto"]["items"]))
sf = C["holdout_semantic_flags"]
put("d.flag.ckpt", str(sf["ckpt_semantic_ge_0.90"]["requests"]))
put("d.flag.hist", str(sf["history_semantic_ge_0.90"]["requests"]))
runs = {k: v for k, v in G["runs"].items() if not k.endswith("smoke")}
put("g.calls.min", f"{min(v['total_metric_calls'] for v in runs.values()):,}")
put("g.calls.max", f"{max(v['total_metric_calls'] for v in runs.values()):,}")
put("g.wall.min", f"{min(v['wall_s'] for v in runs.values()) / 60:.0f}")
put("g.wall.max", f"{max(v['wall_s'] for v in runs.values()) / 60:.0f}")
put("g.refl", str(sum(v["reflection_calls"] for v in runs.values())))
put("g.fmtviol", str(sum(v["proposals_format_violation"] for v in runs.values())))
put("gpu.hours", f"{W['gpu_hours_exclusive']:.1f}")

# ------------------------------------------------------------------ D-110 / D-111 / D-112
R = ROOT / "results"
D10 = json.loads((R / "D110_analysis.json").read_text())
PC = json.loads((R / "D110_phasec.json").read_text())
D11 = json.loads((R / "D111_analysis.json").read_text())
PH = json.loads((R / "D112_posthoc.json").read_text())
IV = json.loads((R / "D112_intervals.json").read_text())
G8 = D11["datasets"]["acl8"]
F3 = {"q": "qwen", "g": "granite", "o": "olmo"}
FN = {"q": "Qwen", "g": "Granite", "o": "OLMo"}


def ci(c):
    return f"[{sg(c['ci95'][0])}, {sg(c['ci95'][1])}]"


def dc(c):
    return f"{sg(c['diff_pp'])} {ci(c)}"


def pc(k, c):
    put(k, sg(c["diff_pp"]))
    put(k + ".ci", ci(c))


for ds, t in (("apibank", "ab"), ("acl7", "i3")):
    X = D10["datasets"][ds]
    for s, fam in F3.items():
        for arm, m in X["levels"][fam].items():
            for met, v in m.items():
                put(f"{t}.{s}.{arm}.{met}", f1(v["point"]))
        for pair, m in X["contrasts"][fam].items():
            for met, c in m.items():
                pc(f"{t}.{s}.{pair}.{met}", c)
        for pair, m in X["matched_rate"][fam].items():
            for met, c in m.items():
                pc(f"{t}.{s}.mr.{pair}.{met}", c)
for k, c in D10["primary"].items():
    pc("d110." + k, c)
for arm, m in G8["levels"].items():
    for met, v in m.items():
        put(f"i4.{arm}.{met}", f1(v["point"]))
for k, c in D11["primary"].items():
    pc("d111." + k, c)
for pair, m in G8["hidden_regression"].items():
    for met, c in m.items():
        if isinstance(c, dict) and "diff_pp" in c:
            pc(f"i4.hr.{pair}.{met}", c)
for pair, m in G8["secondary"].items():
    if isinstance(m, dict):
        for met, c in m.items():
            if isinstance(c, dict) and "diff_pp" in c:
                pc(f"i4.sec.{pair}.{met}", c)
for sub, m in G8["subsets"].items():
    for pair, mm in m.items():
        if isinstance(mm, dict):
            for met, c in mm.items():
                if isinstance(c, dict) and "diff_pp" in c:
                    pc(f"i4.sub.{sub}.{pair}.{met}", c)
for e in ("joint@0.1", "joint@0.9"):
    pc(f"i4.ends.G5-G2.{e}", G8["ends"]["G5-G2"][e])
put("i4.ends.G5-G2.cross", f"{100 * G8['ends']['G5-G2']['crossover_prevalence'][0]:.0f}")
for k, r in PH["BC"].items():
    for blk in ("shared_rate_match", "per_construction_rate_match", "native"):
        for met, c in r[blk].items():
            pc(f"ph.{k}.{blk}.{met}", c)
    for con, b in r["by_construction"].items():
        for met in ("miss", "false_call", "auroc", "forced"):
            pc(f"ph.{k}.{con}.{met}", b[met])
for f, g in PH["A_training_list_cue"].items():
    for sub, v in g.items():
        put(f"cue.{f}.{sub}", f1(v["auroc_call_vs_nocall"]))


# hidden-regression cells: (set, family, joint at the set's own mix, CALL, NO_CALL vs base; missed vs standard SFT)
cells = []
for s in ("q", "g"):
    h = A["hidden_regressions"][FAM[s]]["R5-R0"]
    cells.append(("I2", s, h["joint_natural"], h["call_acc"], h["nocall_acc"], A["primary"][f"H3{s}_miss"]))
for ds, nm in (("acl7", "I3"), ("apibank", "API-Bank")):
    for s, fam in F3.items():
        h = D10["datasets"][ds]["contrasts"][fam]["HN-R0"]
        cells.append((nm, s, h["joint"], h["call_acc"], h["nocall_acc"], D10["primary"][f"{ds}.{s}.H2_miss"]))
h = G8["hidden_regression"]["G2-G0"]
cells.append(("I4", "q", h["joint"], h["call_acc"], h["nocall_acc"], PH["BC"]["acl8.qwen.G2-G1"]["native"]["miss"]))


def hid(j, c):
    return j["diff_pp"] >= -1 and c["diff_pp"] <= -5 and c["ci95"][1] < 0


put("n.cells", str(len(cells)))
put("n.hidden", str(sum(hid(c[2], c[3]) for c in cells)))
put("n.jointup", str(sum(hid(c[2], c[3]) and c[2]["ci95"][0] > 0 for c in cells)))
HC = [c for c in cells if hid(c[2], c[3])]
put("n.calldrop.min", f"{min(-c[3]['diff_pp'] for c in HC):.0f}")
put("n.calldrop.max", f"{max(-c[3]['diff_pp'] for c in HC):.0f}")
put("n.miss.min", f"{min(c[5]['diff_pp'] for c in cells):.0f}")
put("n.miss.max", f"{max(c[5]['diff_pp'] for c in cells):.0f}")
bal = [A["primary"]["H2q_bal"], A["primary"]["H2g_bal"]] + [D10["primary"][f"{d}.{s}.H1_bal"] for d in ("acl7", "apibank") for s in F3]
put("n.sft.min", f"{min(c['diff_pp'] for c in bal):.1f}")
put("n.sft.max", f"{max(c['diff_pp'] for c in bal):.1f}")


def table(name, spec, head, rows, cap, label, star=False, size="\\scriptsize", sep="3pt"):
    env = "table*" if star else "table"
    (OUT / name).write_text(
        f"\\begin{{{env}}}[t]\n\\centering{size}\n\\setlength{{\\tabcolsep}}{{{sep}}}\n\\resizebox{{\\linewidth}}{{!}}{{\\begin{{tabular}}{{{spec}}}\n\\toprule\n"
        + head + "\\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n\\caption{" + cap + "}\n\\label{" + label + f"}}\n\\end{{{env}}}\n")


MR = "\\midrule"
# T: SFT attribution
rows = []
for s in ("q", "g"):
    fr = A["levels"][FAM[s]]
    rows.append(f"I2 & {FN[s]} & {dc(A['primary'][f'H2{s}_bal'])} & {V[f'{s}.mr.R4-R0.joint']} {V[f'{s}.mr.R4-R0.joint.ci']} & "
                f"{sg(fr['R4']['forced']['point'] - fr['R0']['forced']['point'])} & {sg(fr['R4']['auroc']['point'] - fr['R0']['auroc']['point'])} \\\\")
for ds, nm in (("acl7", "I3"), ("apibank", "API-B.")):
    rows.append(MR)
    for s, fam in F3.items():
        X = D10["datasets"][ds]
        rows.append(f"{nm} & {FN[s]} & {dc(D10['primary'][f'{ds}.{s}.H1_bal'])} & {dc(X['matched_rate'][fam]['SFT-R0']['joint'])} & "
                    f"{sg(X['contrasts'][fam]['SFT-R0']['forced']['diff_pp'])} & {sg(X['contrasts'][fam]['SFT-R0']['auroc']['diff_pp'])} \\\\")
table("tab_sft.tex", "llrrrr", "Set & Family & Both at own cal.\\ $\\tau$ & Matched call rate & Forced & AUROC", rows,
      "Standard SFT minus base (points, 95\\% CIs). First column: registered primary contrast on Joint$_{.5}$, each model at its own calibrated threshold; all eight are supported after Holm correction within their study. "
      "Matched call rate: joint accuracy. Forced and AUROC changes are unaffected by any threshold.", "tab:sft")
# T: hidden regression
rows, last = [], None
for nm, s, j, c, n, m in cells:
    if last not in (None, nm):
        rows.append(MR)
    last = nm
    rows.append(f"{nm} & {FN[s]} & {dc(j)} & {dc(c)} & {dc(n)} & {'yes' if hid(j, c) else 'no'} & {dc(m)} \\\\")
table("tab_hidden.tex", "llrrrcr", " & & \\multicolumn{4}{c}{Hard-negative SFT $-$ base} & Hard-neg.\\ $-$ standard SFT\\\\\n\\cmidrule(lr){3-6}\\cmidrule(lr){7-7}\n"
      "Set & Family & Joint & \\call{} accuracy & \\nocall{} accuracy & Hidden? & Missed calls", rows,
      "Hidden regressions of hard-negative SFT (points, 95\\% CIs). Joint accuracy uses each set's own class mix. \\emph{Hidden}: joint accuracy falls by at most 1 point while \\call{} accuracy falls by at least 5 with its CI below 0. "
      "The last column is a registered primary contrast on I2, I3 and API-Bank (all supported) and descriptive on I4, which reuses the Qwen checkpoints.", "tab:hidden", star=True, size="\\small", sep="5pt")
# T: GRPO
PR = D11["primary"]
rows = []
for nm, key, met in (("Missed calls $\\downarrow$", "miss", 0), ("False calls $\\downarrow$", "fc", 0), ("Forced choice", "forced", 0), ("Call AUROC", "auroc", 0),
                     ("Joint, matched rate", "mr", 0), ("Joint vs.\\ start${}+\\tau$", "vt", 0)):
    rows.append(nm + " & " + " & ".join(dc(PR[f"acl8.{g}.{key}"]) for g in ("G3", "G4", "G5")) + " \\\\")
rows.append(MR)
HR = G8["hidden_regression"]
for nm, met in (("Joint", "joint"), ("\\call{} accuracy", "call_acc"), ("\\nocall{} accuracy", "nocall_acc")):
    rows.append(nm + " & " + " & ".join(dc(HR[p][met]) for p in ("G3-G0", "G4-G1", "G5-G2")) + " \\\\")
table("tab_grpo.tex", "lrrr", "GRPO minus its start & from base & from standard SFT & from hard-neg.\\ SFT", rows,
      "GRPO on I4 (Qwen2.5-1.5B, 190 requests, seed 42; points, 95\\% CIs). Top: the 18 registered primary contrasts. Bottom: joint and class-conditional accuracy.", "tab:grpo", star=True, size="\\small", sep="5pt")
# T: list construction (post hoc)
rows = []
for k, nm, cons in (("acl6.qwen.HN-SFT", "I2 Qwen", ("rand", "hard")), ("acl6.granite.HN-SFT", "I2 Granite", ("rand", "hard")), ("acl7.qwen.HN-SFT", "I3 Qwen", ("rand", "hard")), ("acl7.granite.HN-SFT", "I3 Granite", ("rand", "hard")), ("acl7.olmo.HN-SFT", "I3 OLMo", ("rand", "hard")),
                    ("acl8.qwen.G2-G1", "I4 Qwen", ("rand", "hard"))):
    r = IV["studies"].get(k) or PH["BC"][k]
    b = r["by_construction"]
    rows.append(f"{nm} & {sg(b['rand']['miss']['diff_pp'])} & {sg(b['hard']['miss']['diff_pp'])} & {sg(b['rand']['auroc']['diff_pp'])} & {sg(b['hard']['auroc']['diff_pp'])} & {sg(r['native']['auroc']['diff_pp'])} & "
                f"{dc(r['shared_rate_match']['joint@0.5'])} & {dc(r['per_construction_rate_match']['joint@0.5'])} \\\\")
rows.append(MR)
for fam, nm in (("qwen", "API-B.\\ Qwen"), ("granite", "API-B.\\ Granite"), ("olmo", "API-B.\\ OLMo")):
    r = PH["BC"][f"apibank.{fam}.HN-SFT"]
    b = r["by_construction"]
    rows.append(f"{nm}$^\\dagger$ & {sg(b['k5']['miss']['diff_pp'])} & {sg(b['k10']['miss']['diff_pp'])} & {sg(b['k5']['auroc']['diff_pp'])} & {sg(b['k10']['auroc']['diff_pp'])} & {sg(r['native']['auroc']['diff_pp'])} & "
                f"{dc(r['shared_rate_match']['joint@0.5'])} & {dc(r['per_construction_rate_match']['joint@0.5'])} \\\\")
table("tab_construction.tex", "lrrrrrrr", " & \\multicolumn{2}{c}{Missed calls} & \\multicolumn{3}{c}{AUROC} & \\multicolumn{2}{c}{Joint$_{.5}$ at standard SFT's call rate}\\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-6}\\cmidrule(lr){7-8}\n"
      "Set, family & random & hard & random & hard & pooled & one threshold & one per list type", rows,
      "Hard-negative minus standard SFT by list construction (points; post hoc, exploratory). The matched-rate columns set thresholds from unlabelled test scores and are diagnostics, not deployable rules; they differ from the calibration-based matching in Table~\\ref{tab:main}. Standard SFT's AUROC on random lists is 99.3 to 99.7. "
      "$^\\dagger$API-Bank has only random lists; its two columns are $K{=}5$ and $K{=}10$.", "tab:construction", star=True, size="\\small", sep="5pt")

# ---- appendix
rows = []
for s, fam in FAM.items():
    if s == "g":
        rows.append(MR)
    for arm, nm in (("R0", "Base"), ("R1", "Base + earlier $\\tau$"), ("R2", "Base + cal.\\ $\\tau$"), ("P1", "Base + hand-written prompt"), ("R3", "Base + GEPA (selected)"), ("PN0", "GEPA's own choice, seed 0"), ("PN1", "GEPA's own choice, seed 1"),
                    ("R4", "Standard SFT"), ("R6", "Standard SFT + cal.\\ $\\tau$"), ("R4b", "Standard SFT, seed 43"), ("R5", "Hard-neg.\\ SFT"), ("R7", "Hard-neg.\\ SFT + cal.\\ $\\tau$"), ("R5b", "Hard-neg.\\ SFT, seed 43")):
        if arm in A["levels"][fam]:
            m = A["levels"][fam][arm]
            rows.append(f"{FN[s]} & {nm} & " + " & ".join(f1(m[x]["point"]) for x in ("joint@0.5", "call_acc", "nocall_acc", "miss", "false_call", "forced", "auroc", "call_rate", "invalid"))
                        + f" & {m['joint@0.5']['ci95'][0]:.1f}--{m['joint@0.5']['ci95'][1]:.1f} \\\\")
LH = "Family & Arm & Joint$_{.5}$ & \\call{} & \\nocall{} & Missed & False & Forced & AUROC & Rate & Invalid & Joint$_{.5}$ 95\\% CI"
table("tab_lev_i2.tex", "llrrrrrrrrrr", LH, rows, "All arms on I2 (\\%; " + V["d.prim.req"] + " requests, " + V["d.prim.items"] + " items). No Granite GEPA candidate passed development selection, so Granite's selected prompt is the original.", "tab:levi2", star=True)
AN = {"R0": "Base", "R1": "Base + cal.\\ $\\tau$", "R2": "Base + GEPA", "SFT": "Standard SFT", "SFTt": "Standard SFT + cal.\\ $\\tau$", "SFTb": "Standard SFT, seed 43",
      "HN": "Hard-neg.\\ SFT", "HNt": "Hard-neg.\\ SFT + cal.\\ $\\tau$", "HNb": "Hard-neg.\\ SFT, seed 43"}
for ds, nm, lab in (("acl7", "I3 (207 requests, 1{,}656 items)", "tab:levi3"), ("apibank", "API-Bank (212 dialogues, 1{,}596 items; routing-only adaptation, not official scores)", "tab:levab")):
    rows = []
    for s, fam in F3.items():
        if s != "q":
            rows.append(MR)
        for arm, an in AN.items():
            if arm in D10["datasets"][ds]["levels"][fam]:
                m = D10["datasets"][ds]["levels"][fam][arm]
                rows.append(f"{FN[s]} & {an} & " + " & ".join(f1(m[x]["point"]) for x in ("joint@0.5", "call_acc", "nocall_acc", "miss", "false_call", "forced", "auroc", "call_rate", "invalid"))
                            + f" & {m['joint@0.5']['ci95'][0]:.1f}--{m['joint@0.5']['ci95'][1]:.1f} \\\\")
    table(f"tab_lev_{ds}.tex", "llrrrrrrrrrr", LH, rows, "Prompt, threshold and SFT arms on " + nm + ", in \\%.", lab, star=True)
rows = []
for arm, an in (("G0", "Base"), ("G0+t", "Base + cal.\\ $\\tau$"), ("P2", "Base + GEPA"), ("G1", "Standard SFT"), ("G1+t", "Standard SFT + cal.\\ $\\tau$"), ("G2", "Hard-neg.\\ SFT"), ("G2+t", "Hard-neg.\\ SFT + cal.\\ $\\tau$"),
                ("G3", "Base + GRPO"), ("G4", "Standard SFT + GRPO"), ("G5", "Hard-neg.\\ SFT + GRPO"), ("G5R0", "\\quad 0/1 reward"), ("G5s43", "\\quad seed 43")):
    m = G8["levels"][arm]
    rows.append(f"{an} & " + " & ".join(f1(m[x]["point"]) for x in ("joint", "call_acc", "nocall_acc", "miss", "false_call", "forced", "auroc", "call_rate", "invalid"))
                + f" & {m['joint']['ci95'][0]:.1f}--{m['joint']['ci95'][1]:.1f} \\\\")
table("tab_lev_i4.tex", "lrrrrrrrrrr", "Arm & Joint & \\call{} & \\nocall{} & Missed & False & Forced & AUROC & Rate & Invalid & Joint 95\\% CI", rows,
      "All arms on I4 (Qwen2.5-1.5B; 190 requests, 1{,}520 items, 50\\% \\nocall), in \\%.", "tab:levi4", star=True)
# reversal table
rows = []
for s in ("q", "g"):
    for r in A["rank_reversals"][FAM[s]]:
        if r["pair"] == "R5-R4" and r["shift"].startswith("prevalence"):
            rows.append(f"I2 & {FN[s]} & {dc(r['first'])} & {dc(r['second'])} & yes \\\\")
for ds, nm in (("acl7", "I3"), ("apibank", "API-Bank")):
    rows.append(MR)
    for s in F3:
        a, b = D10["primary"][f"{ds}.{s}.H3_p01"], D10["primary"][f"{ds}.{s}.H3_p09"]
        lo = {"diff_pp": -a["diff_pp"], "ci95": [-a["ci95"][1], -a["ci95"][0]]}
        rows.append(f"{nm} & {FN[s]} & {dc(lo)} & {dc(b)} & {'yes' if b['class'] == 'supported' else ('no (opposite)' if 'opposite' in b['class'] else 'inconclusive')} \\\\")
table("tab_reversal.tex", "llrrl", "Set & Family & at 10\\% \\nocall & at 90\\% \\nocall & Reversal", rows,
      "Hard-negative minus standard SFT in joint accuracy at the two ends of the prevalence range (points, 95\\% CIs).", "tab:reversal")
# list-cue table (post hoc)
cue = PH["A_training_list_cue"]


def hna(k, con):
    return sg(PH["BC"][k]["by_construction"][con]["auroc"]["diff_pp"])


def i2a(s, con):
    d = A["subsets"][FAM[s]]
    return sg(d["R5"][con]["auroc"]["point"] - d["R4"][con]["auroc"]["point"])


def three(ds, con=None):
    return [hna(f"{ds}.{f_}.HN-SFT", con) if con else sg(PH["BC"][f"{ds}.{f_}.HN-SFT"]["native"]["auroc"]["diff_pp"]) for f_ in F3.values()]


A2 = json.loads((R / "ACL2_analysis.json").read_text())      # I1
T1 = {}
for line in (R / "ACL4_tables.md").read_text().splitlines():
    c = [x.strip() for x in line.strip("|").split("|")]
    if len(c) == 14 and c[0].startswith(("granite:M", "qwen:M")) and c[0] not in T1:
        T1[c[0]] = {"joint": float(c[1]), "forced": float(c[5]), "false_call": float(c[9]), "miss": float(c[10]), "auroc": 100 * float(c[13])}
for k, m in T1.items():
    for met, v in m.items():
        put(f"i1.{k}.{met}", f1(v))
i1d = {s: {m: T1[f"{fam}:M4"][m] - T1[f"{fam}:M3"][m] for m in ("joint", "auroc", "miss")} for s, fam in FAM.items()}
for s in FAM:
    for m, v in i1d[s].items():
        put(f"i1.{s}.HN-SFT.{m}", sg(v))
M_ = "$-$"
SPEC = [("Training, standard SFT", "acl1/train_std", "all", None), ("Training, hard-negative SFT", "acl1/train_hn", "all", None), ("GRPO prompt pool", "acl1/grpo_pool_hn", "all", None), None,
        ("I1", "acl1/eval", "all", [sg(i1d["q"]["auroc"]), sg(i1d["g"]["auroc"]), "---"]),
        ("I2, hard lists", "acl6/holdout", "hard", [i2a("q", "construction_hard"), i2a("g", "construction_hard"), "---"]),
        ("I2, random lists", "acl6/holdout", "rand", [i2a("q", "construction_rand"), i2a("g", "construction_rand"), "---"]),
        ("I3, hard lists", "acl7/holdout", "hard", three("acl7", "hard")), ("I3, random lists", "acl7/holdout", "rand", three("acl7", "rand")),
        ("I4, hard lists", "acl8/holdout", "hard", [hna("acl8.qwen.G2-G1", "hard"), "---", "---"]),
        ("I4, random lists", "acl8/holdout", "rand", [hna("acl8.qwen.G2-G1", "rand"), "---", "---"]), None,
        ("API-Bank", "d110/apibank_test", "all", three("apibank")),
        ("BFCL", "acl5/bfcl_test", "all", [M_ + "3.0", M_ + "3.4", "---"]), ("When2Call", "acl5/w2c_test", "all", [M_ + "2.1", "+0.5", "---"]),
        ("MetaTool", "acl5/mt_test", "all", ["+1.5", "+1.9", "---"])]
rows = []
for e in SPEC:
    if e is None:
        rows.append(MR)
        continue
    nm, f, sub, val = e
    rows.append(f"{nm} & {f1(cue[f][sub]['auroc_call_vs_nocall'])} & " + (" & ".join(val) if val else "& &") + " \\\\")
table("tab_cue.tex", "lrrrr", " & List cue & \\multicolumn{3}{c}{AUROC, hard-neg.\\ $-$ standard}\\\\\n\\cmidrule(lr){3-5}\nData & AUROC & Qwen & Granite & OLMo", rows,
      "How well candidate-list homogeneity alone, without the request, separates \\call{} from \\nocall{} items (50 = no cue; stratified by $K$), and the change in call-score AUROC from hard-negative training. Post hoc, exploratory. Among \\call{} items of one list type on I3 and I4, homogeneity separates the hard-negative models' missed calls from the rest with AUROC 51 to 63. "
      "BFCL, When2Call and MetaTool changes are from the registered external analysis.", "tab:cue")
# all registered primaries of I3 / API-Bank
rows = []
for ds, nm in (("apibank", "API-Bank"), ("acl7", "I3")):
    for s in F3:
        rows.append(f"{nm} & {FN[s]} & " + " & ".join(dc(D10["primary"][f"{ds}.{s}.{k}"]) for k in ("H1_bal", "H2_miss", "H3_p01", "H3_p09")) + " \\\\")
    if ds == "apibank":
        rows.append(MR)
table("tab_prim_d110.tex", "llrrrr", "Set & Family & SFT${}+\\tau$ $-$ base${}+\\tau$ & Hard $-$ std.: missed calls & Std.\\ $-$ hard at 10\\% \\nocall & Hard $-$ std.\\ at 90\\% \\nocall", rows,
      "All 24 registered primary contrasts on API-Bank and I3 (points, 95\\% CIs; Holm correction over 24). All are significant at Holm $p<0.05$ except the last OLMo contrast on I3; Granite at 90\\% on API-Bank is significant in the opposite direction.", "tab:primd110", star=True)
lab = {"H1q_forced": ("Qwen", "GEPA $-$ base", "forced"), "H1q_auroc": ("Qwen", "GEPA $-$ base", "AUROC"), "H1g_forced": ("Granite", "GEPA $-$ base$^\\dagger$", "forced"), "H1g_auroc": ("Granite", "GEPA $-$ base$^\\dagger$", "AUROC"),
       "H2q_bal": ("Qwen", "SFT${}+\\tau$ $-$ base${}+\\tau$", "Joint$_{.5}$"), "H2g_bal": ("Granite", "SFT${}+\\tau$ $-$ base${}+\\tau$", "Joint$_{.5}$"),
       "H3q_miss": ("Qwen", "hard-neg.\\ $-$ standard", "missed calls"), "H3g_miss": ("Granite", "hard-neg.\\ $-$ standard", "missed calls"),
       "H3q_int": ("Qwen", "hard-neg.\\ $-$ standard, hard $-$ random lists", "AUROC"), "H3g_int": ("Granite", "hard-neg.\\ $-$ standard, hard $-$ random lists", "AUROC")}
rows = [f"{a_} & {b_} & {c_} & {V['p.'+k]} {V['p.'+k+'.ci']} & {V['p.'+k+'.holm']} \\\\" for k, (a_, b_, c_) in lab.items()]
PRIMI2 = rows
table("tab_prim_i2.tex", "lllrr", "Family & Contrast & Metric & $\\Delta$ [95\\% CI] & Holm $p$", rows,
      "The ten registered primary contrasts on I2. $^\\dagger$The selected Granite prompt is the original prompt, so these contrasts are zero by construction.", "tab:primi2", star=True, size="\\small", sep="5pt")
# full FT
rows = []
for ds, nm in (("apibank", "API-Bank"), ("acl7", "I3")):
    for meth, mn in (("lora", "LoRA"), ("full", "Full")):
        L_ = PC["datasets"][ds]["levels"][meth]
        rows.append(f"{nm} & {mn} & " + " & ".join(f"{f1(L_['SFT'][m]['point'])} / {f1(L_['HN'][m]['point'])}" for m in ("joint@0.5", "call_acc", "nocall_acc", "miss", "forced", "auroc")) + " \\\\")
        put(f"pc.{ds}.{meth}.dcall", sg(L_["HN"]["call_acc"]["point"] - L_["SFT"]["call_acc"]["point"]))
        put(f"pc.{ds}.{meth}.dmiss", sg(L_["HN"]["miss"]["point"] - L_["SFT"]["miss"]["point"]))
        put(f"pc.{ds}.{meth}.djbase", sg(L_["HN"]["joint"]["point"] - PC["datasets"][ds]["levels"]["lora"]["R0"]["joint"]["point"]))
        put(f"pc.{ds}.{meth}.dcbase", sg(L_["HN"]["call_acc"]["point"] - PC["datasets"][ds]["levels"]["lora"]["R0"]["call_acc"]["point"]))
table("tab_fullft.tex", "llrrrrrr", "Set & Update & Joint$_{.5}$ & \\call & \\nocall & Missed & Forced & AUROC", rows,
      "Standard / hard-negative SFT of Qwen2.5-1.5B under LoRA and full fine-tuning (\\%; exploratory, one seed, untuned learning rate).", "tab:fullft")
# list types: seed 43 and against the base (post hoc)
rows = []
LT = [("I2", "acl6", "q"), ("I2", "acl6", "g"), ("I3", "acl7", "q"), ("I3", "acl7", "g"), ("I3", "acl7", "o"), None, ("API-Bank", "apibank", "q"), ("API-Bank", "apibank", "g"), ("API-Bank", "apibank", "o")]
for e in LT:
    if e is None:
        rows.append(MR)
        continue
    nm, ds, s = e
    a, b = ("k5", "k10") if ds == "apibank" else ("rand", "hard")
    cols = []
    for pair in ("HNb-SFTb", "HN-R0"):
        r = IV["studies"].get(f"{ds}.{F3[s]}.{pair}")
        if r is None:
            cols += ["---"] * 5
            continue
        B_ = r["by_construction"]
        cols += [sg(B_[c][m]["diff_pp"]) for m in ("miss", "auroc") for c in (a, b)] + [dc(r["per_construction_rate_match"]["joint@0.5"])]
    rows.append(f"{nm}{'$^' + chr(92) + 'dagger$' if ds == 'apibank' else ''} & {FN[s]} & " + " & ".join(cols) + " \\\\")
table("tab_listtypes.tex", "llrrrrrrrrrr", " & & \\multicolumn{5}{c}{Hard-neg.\\ $-$ standard SFT, seed 43} & \\multicolumn{5}{c}{Hard-neg.\\ SFT $-$ base, seed 42}\\\\\n\\cmidrule(lr){3-7}\\cmidrule(lr){8-12}\n"
      " & & \\multicolumn{2}{c}{Missed} & \\multicolumn{2}{c}{AUROC} & Joint$_{.5}$, rate & \\multicolumn{2}{c}{Missed} & \\multicolumn{2}{c}{AUROC} & Joint$_{.5}$, rate\\\\\n"
      "Set & Family & rand. & hard & rand. & hard & per list type & rand. & hard & rand. & hard & per list type", rows,
      "The list-type analysis of Table~\\ref{tab:construction} for seed 43, and against the base model (points; post hoc, exploratory). $^\\dagger$Columns are $K{=}5$ and $K{=}10$.", "tab:listtypes", star=True, size="\\small", sep="4pt")
# paired list flips (post hoc)
FL = json.loads((R / "D112_flips.json").read_text())
put("fl.pairs", str(FL["pairs"]))
hn_ = [v for k, v in FL["arms"].items() if k.endswith((".HN", ".HNb"))]
put("fl.hn.min", str(min(v["missed_on_random_correct_on_hard"] for v in hn_)))
put("fl.hn.max", str(max(v["missed_on_random_correct_on_hard"] for v in hn_)))
put("fl.rev.max", str(max(v["missed_on_hard_correct_on_random"] for v in hn_)))
oth_ = [v for k, v in FL["arms"].items() if not k.endswith((".HN", ".HNb"))]
put("fl.oth.max", str(max(v["missed_on_random_correct_on_hard"] for v in oth_)))
rows = []
for arm, an in (("R0", "Base"), ("SFT", "Standard SFT"), ("SFTb", "\\quad seed 43"), ("HN", "Hard-negative SFT"), ("HNb", "\\quad seed 43")):
    v = [FL["arms"].get(f"{f_}.{arm}") for f_ in F3.values()]
    rows.append(an + " & " + " & ".join(f"{x['missed_on_random_correct_on_hard']} / {x['missed_on_hard_correct_on_random']}" if x else "---" for x in v) + " \\\\")
(OUT / "tab_flips.tex").write_text(
    "\\begin{table}[t]\n\\centering\\small\n\\setlength{\\tabcolsep}{4pt}\n\\begin{tabular}{lrrr}\n\\toprule\n & Qwen & Granite & OLMo\\\\\n\\midrule\n" + "\n".join(rows)
    + "\n\\bottomrule\n\\end{tabular}\n"
      "\\caption{Same request, same gold tool, different distractors: counts over " + V["fl.pairs"] + " list pairs on I3 (post hoc). First number: call missed on the random list but correct on the hard list. Second: the reverse.}\n"
      "\\label{tab:flips}\n\\end{table}\n")
# main table: attribution and hidden regression side by side
rows, hrows, last = [], [], None
for nm, s, j, c, n, m in cells:
    if last not in (None, nm):
        rows.append(MR)
        hrows.append(MR)
    last = nm
    if nm == "I2":
        g_ = f"{V[f'p.H2{s}_bal']} {V[f'p.H2{s}_bal.ci']}"
        mr_, raw, mb = (A["matched_rate"][FAM[s]]["R5-R4_deployable"]["joint"], A["hidden_regressions"][FAM[s]]["R5-R4"]["joint_natural"], A["matched_rate"][FAM[s]]["R5-R0_deployable"]["joint"])
        s43 = V[f"rep.H3{s}_miss"]
    elif nm == "I4":
        g_ = dc(IV["i4_thresholded"]["G1+t-G0+t"])
        mr_, raw, mb = IV["i4_thresholded"]["G2_mr-G1_mr"], PH["BC"]["acl8.qwen.G2-G1"]["native"]["joint@0.5"], IV["i4_thresholded"]["G2_mr-G0_mr"]
        s43 = "---"
    else:
        ds = {"I3": "acl7", "API-Bank": "apibank"}[nm]
        g_ = dc(D10["primary"][f"{ds}.{s}.H1_bal"])
        X = D10["datasets"][ds]
        mr_, raw, mb = X["matched_rate"][F3[s]]["HN-SFT"]["joint"], X["contrasts"][F3[s]]["HN-SFT"]["joint"], X["matched_rate"][F3[s]]["HN-R0"]["joint"]
        s43 = sg(X["contrasts"][F3[s]]["HNb-SFTb"]["miss"]["diff_pp"]) if "HNb-SFTb" in X["contrasts"][F3[s]] else "---"
    rows.append(f"{nm} & {FN[s]} & {g_} & {dc(j)} & {dc(c)} & {dc(m)} & {s43} & {sg(raw['diff_pp'])} & {dc(mr_)} \\\\")
    hrows.append(f"{nm} & {FN[s]} & {dc(j)} & {dc(c)} & {dc(n)} & {'yes' if hid(j, c) else 'no'} & {dc(mb)} \\\\")
table("tab_main.tex", "llrrrrrrr", " & & Std.\\ SFT $-$ base & \\multicolumn{2}{c}{Hard-negative SFT $-$ base} & \\multicolumn{4}{c}{Hard-negative $-$ standard SFT}\\\\\n"
      "\\cmidrule(lr){3-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-9}\nSet & Family & Joint$_{.5}$, both $+\\tau$ & Joint & \\call{} acc. & Missed calls & seed 43 & Joint & Joint, matched", rows,
      "Main results (points, 95\\% CIs; seed 42 except where marked). \\emph{Both $+\\tau$}: each model at its own calibrated threshold. Columns named Joint use each set's own class mix (44\\% \\nocall{} on I2, 50\\% elsewhere). \\emph{Matched}: at a matched call rate. Joint$_{.5}$ and seed-42 missed calls are registered primary contrasts on I2, I3 and API-Bank, "
      "all supported after Holm correction; Granite's missed calls on API-Bank are inconclusive if APIs are resampled (Table~\\ref{tab:toolclusters}). I4 reuses the Qwen checkpoints and is descriptive here.", "tab:main", star=True, size="\\small", sep="3pt")
table("tab_hidden.tex", "llrrrcr", "Set & Family & Joint & \\call{} accuracy & \\nocall{} accuracy & Hidden? & Joint, matched rate", hrows,
      "Hard-negative SFT minus base (points, 95\\% CIs). Joint accuracy uses each set's own class mix. \\emph{Hidden}: joint accuracy falls by at most 1 point while \\call{} accuracy falls by at least 5 with its CI below 0. The rule was registered for I2 and is applied descriptively to the other sets.", "tab:hidden", star=True, size="\\small", sep="5pt")
# GRPO elsewhere and by list type
rows = []
for nm, get in (("I4, random lists", lambda g, m: G8["subsets"]["rand"][g][m]), ("I4, hard lists", lambda g, m: G8["subsets"]["hard"][g][m]),
                ("I3", lambda g, m: D11["datasets"]["acl7"]["primary_like"][f"acl7.{g[:2]}.{ {'miss': 'miss', 'false_call': 'fc', 'auroc': 'auroc', 'forced': 'forced'}[m]}"]),
                ("API-Bank", lambda g, m: D11["datasets"]["apibank"]["primary_like"][f"apibank.{g[:2]}.{ {'miss': 'miss', 'false_call': 'fc', 'auroc': 'auroc', 'forced': 'forced'}[m]}"])):
    if rows:
        rows.append(MR)
    for g, sn in (("G3-G0", "base"), ("G4-G1", "standard SFT"), ("G5-G2", "hard-neg.\\ SFT")):
        rows.append(f"{nm} & {sn} & " + " & ".join(dc(get(g, m)) for m in ("miss", "false_call", "forced", "auroc")) + " \\\\")
table("tab_grpo_other.tex", "llrrrr", "Items & GRPO start & Missed calls & False calls & Forced choice & AUROC", rows,
      "GRPO minus its start by list type on I4 (secondary) and on two further sets (descriptive; points, 95\\% CIs, Qwen, seed 42, no multiplicity correction).", "tab:grpoother", star=True, size="\\small", sep="5pt")
# ---- D-113: list-cue intervention (registered analysis on I5, shortcut audit, label-cleaned repeat)
D13 = json.loads((ROOT / "results/D113_analysis.json").read_text())
D14 = json.loads((ROOT / "results/D114_analysis.json").read_text())          # Granite seed 43; its seed-42 values equal those of D-113
assert D14["seed42_reproduces_D113"]
D13["acl9"]["granite"] = D14["both_seeds"]["acl9"]
CL = json.loads((ROOT / "results/D113_clean_analysis.json").read_text())
SH = json.loads((ROOT / "results/D113_shortcut_audit.json").read_text())["sets"]
AN = {"S0": "Base", "S1": "Standard SFT", "S2": "Hard-negative SFT", "S4": "Cue kept", "S3": "Balanced", "S5": "No near-misses"}
SK = {"S1": "S1_train_std", "S2": "S2_train_hn", "S4": "S4_cue_kept", "S3": "S3_balanced", "S5": "S5_no_near_miss"}
for a, k in SK.items():
    put(f"sh.{a}.auroc", f1(SH[k]["gbm"]["auroc"]))
    put(f"sh.{a}.one", f1(SH[k]["single_feature_auroc"]["hub_top40"]))
NMC = {"S1": ("0", "0"), "S2": ("2{,}280", "0"), "S4": ("2{,}280", "0"), "S3": ("1{,}300", "980"), "S5": ("0", "0")}
table("tab_audit.tex", "lrrrr", "Training set & \\multicolumn{2}{c}{Near-miss lists on} & List-only & One\\\\\n & \\call{} & \\nocall{} & AUROC & feature",
      [f"{AN[a]} & {NMC[a][0]} & {NMC[a][1]} & {f1(SH[k]['gbm']['auroc'])} [{f1(SH[k]['gbm']['auroc_ci95'][0])}, {f1(SH[k]['gbm']['auroc_ci95'][1])}] & {f1(SH[k]['single_feature_auroc']['hub_top40'])}" + " \\\\" for a, k in SK.items()],
      "How well the candidate list alone predicts the label in each training set of 4{,}000 items (95\\% CIs; 50 means no cue). \\emph{One feature}: the mean similarity of the most central tool to its nearest 40\\% of the list.", "tab:audit", size="\\footnotesize", sep="2.5pt")
for s_, fam in FAM.items():
    r = D13["acl9"][fam]
    for a, sub in r["levels"].items():
        for lt in ("core", "rand", "hard"):
            for m, x in sub.get(lt, {}).items():
                put(f"c.{s_}.{a}.{lt}.{m}", f1(x["point"]))
    for con, sub in r["contrasts"].items():
        for lt, ms_ in sub.items():
            for m, x in ms_.items():
                put(f"c.{s_}.{con}.{lt}.{m}", sg(x["diff_pp"]))
                put(f"c.{s_}.{con}.{lt}.{m}.ci", f"[{sg(x['ci95'][0])}, {sg(x['ci95'][1])}]")
    for a, x in r["pairs"]["tool"]["arms"].items():
        put(f"c.{s_}.{a}.flip", f1(x["call_flip"]["point"]))
        put(f"c.{s_}.{a}.asym", sg(x["asymmetry"]["point"]))
        put(f"c.{s_}.{a}.mrch", str(x["counts"]["missed_rand_correct_hard"]))
        put(f"c.{s_}.{a}.mhcr", str(x["counts"]["missed_hard_correct_rand"]))
    for con, x in r["pairs"]["tool"]["contrasts"].items():
        q = x["call_flip_relative_reduction_pct"]
        put(f"c.{s_}.{con}.fliprel", f"{q['point']:.0f}")
        put(f"c.{s_}.{con}.fliprel.ci", f"[{q['ci95'][0]:.0f}, {q['ci95'][1]:.0f}]")
        put(f"c.{s_}.{con}.flipd", sg(x["call_flip"]["diff"]))
        put(f"c.{s_}.{con}.flipd.ci", f"[{sg(x['call_flip']['ci95'][0])}, {sg(x['call_flip']['ci95'][1])}]")
    for con, x in r["matched"].items():
        for how, tag in (("one_threshold", "m1"), ("one_threshold_per_list_type", "m2")):
            put(f"c.{s_}.{con}.{tag}", sg(x[how]["joint@0.5"]["diff_pp"]))
            put(f"c.{s_}.{con}.{tag}.ci", f"[{sg(x[how]['joint@0.5']['ci95'][0])}, {sg(x[how]['joint@0.5']['ci95'][1])}]")
    for cs_ in ("strict", "conservative"):
        for con, sub in CL[cs_][fam]["contrasts"].items():
            for m in ("false_call", "auroc", "joint@0.5"):
                put(f"cl.{cs_}.{s_}.{con}.{m}", sg(sub["core"][m]["diff_pp"]))
                put(f"cl.{cs_}.{s_}.{con}.{m}.ci", f"[{sg(sub['core'][m]['ci95'][0])}, {sg(sub['core'][m]['ci95'][1])}]")
rep_ = [D13["acl9"]["qwen"]["contrasts"]["S3-S4"], D13["acl9"]["qwen"]["contrasts"]["S3b-S4b"], D13["acl9"]["granite"]["contrasts"]["S3-S4"], D13["acl9"]["granite"]["contrasts"]["S3b-S4b"]]
ab1 = lambda v: f1(abs(v))  # noqa: E731
put("c.miss.min", ab1(max(x["core"]["miss"]["diff_pp"] for x in rep_)))
put("c.miss.max", ab1(min(x["core"]["miss"]["diff_pp"] for x in rep_)))
put("c.q.dm", ab1(rep_[0]["core"]["miss"]["diff_pp"]))
put("c.g.dm", ab1(rep_[2]["core"]["miss"]["diff_pp"]))
m1_ = [D13["acl9"][f_]["matched"][c_]["one_threshold"]["joint@0.5"]["diff_pp"] for f_, c_ in (("qwen", "S3-S4"), ("qwen", "S3b-S4b"), ("granite", "S3-S4"), ("granite", "S3b-S4b"))]
put("c.m1.min", f1(min(m1_)))
put("c.m1.max", f1(max(m1_)))
s1_ = [D13["acl9"][f_]["contrasts"][c_]["core"]["joint@0.5"]["diff_pp"] for f_, c_ in (("qwen", "S3-S1"), ("qwen", "S3b-S1b"), ("granite", "S3-S1"), ("granite", "S3b-S1b"))]
put("c.s1.min", f1(min(s1_)))
put("c.s1.max", f1(max(s1_)))
ab_ = D13["spent"]["apibank"]["qwen"]["contrasts"]
put("ab.d13.q", f"{ab_['S3-S1']['core']['miss']['diff_pp']:.0f}")
put("ab.d13.qb", f"{ab_['S3b-S1b']['core']['miss']['diff_pp']:.0f}")
ag_ = D14["both_seeds"]["apibank"]["contrasts"]
put("ab.d14.g", sg(ag_["S3-S1"]["core"]["miss"]["diff_pp"]))
put("ab.d14.gb", sg(ag_["S3b-S1b"]["core"]["miss"]["diff_pp"]))
put("ab.d14.gb.ci", f"[{sg(ag_['S3b-S1b']['core']['miss']['ci95'][0])}, {sg(ag_['S3b-S1b']['core']['miss']['ci95'][1])}]")
s1m_ = [D13["acl9"][f_]["contrasts"][c_]["core"]["miss"]["diff_pp"] for f_, c_ in (("qwen", "S3-S1"), ("qwen", "S3b-S1b"), ("granite", "S3-S1"), ("granite", "S3b-S1b"))]
put("c.s1m.min", f1(min(s1m_)))
put("c.s1m.max", f1(max(s1m_)))
put("c.g.sd.abs", f1(abs(D14["both_seeds"]["acl9"]["effect_seed43_minus_seed42"]["miss"]["diff_pp"])))
sx_ = D14["both_seeds"]["acl9"]["effect_seed43_minus_seed42"]["miss"]["ci95"]
put("c.g.sd.ci", f"[{sg(sx_[0])}, {sg(sx_[1])}]")
put("c.pairs", str(D13["acl9"]["qwen"]["pairs"]["tool"]["n"]))
rows = []
for s_, fam in FAM.items():
    if rows:
        rows.append(MR)
    r = D13["acl9"][fam]
    for a in ("S0", "S1", "S1b", "S2", "S2b", "S4", "S4b", "S3", "S3b", "S5", "S5b"):
        if a not in r["levels"]:
            continue
        L_, P_ = r["levels"][a], r["pairs"]["tool"]["arms"][a]
        g = lambda lt, m: f1(L_[lt][m]["point"])  # noqa: E731
        nm_ = "\\quad seed 43" if a.endswith("b") else AN[a]
        rows.append(f"{FN[s_] if a == 'S0' else ''} & {nm_} & " + " & ".join([g("core", "joint@0.5"), g("rand", "miss"), g("hard", "miss"), g("rand", "false_call"), g("hard", "false_call"), g("core", "forced"), g("rand", "auroc"), g("hard", "auroc"), g("core", "auroc"),
                    f1(P_["call_flip"]["point"]), f"{P_['counts']['missed_rand_correct_hard']} / {P_['counts']['missed_hard_correct_rand']}"]) + " \\\\")
table("tab_causal_levels.tex", "llrrrrrrrrrrr", " & & & \\multicolumn{2}{c}{Missed calls} & \\multicolumn{2}{c}{False calls} & Forced & \\multicolumn{3}{c}{AUROC} & Call & Only random /\\\\\nFamily & Training & Joint$_{.5}$ & random & hard & random & hard & choice & random & hard & pooled & flips & only hard missed", rows,
      "Levels on the core population of I5 (\\%; AUROC $\\times$100). \\emph{Call flips}: \\call{} pairs in which the model calls on one list and declines on the other. Last column: pairs missed on the random list but correct on the hard list / the reverse, of " + V["c.pairs"] + ". A classifier fitted to I5 itself predicts the label from hard lists alone with AUROC " + f1(SH["holdout_acl9"]["gbm"]["by_list_type"]["hard"]["auroc"]) + ", so hard-list AUROC may partly reward reading the list.", "tab:causallevels", star=True, size="\\footnotesize", sep="3pt")
rows = []
MM = (("Missed calls", "core", "miss"), ("\\quad random lists", "rand", "miss"), ("\\quad hard lists", "hard", "miss"), ("False calls", "core", "false_call"), ("\\quad random lists", "rand", "false_call"), ("\\quad hard lists", "hard", "false_call"),
      ("Forced choice", "core", "forced"), ("AUROC, pooled", "core", "auroc"), ("Joint$_{.5}$", "core", "joint@0.5"))
CC = (("qwen", "S3-S4"), ("qwen", "S3b-S4b"), ("granite", "S3-S4"), ("granite", "S3b-S4b"), ("qwen", "S5-S4"), ("qwen", "S3-S5"))
for nm_, lt, m in MM:
    rows.append(nm_ + " & " + " & ".join(dc(D13["acl9"][f_]["contrasts"][c_][lt][m]) for f_, c_ in CC) + " \\\\")
rows.append("Call flips & " + " & ".join(f"{V[f'c.{f_[0]}.{c_}.flipd']} {V[f'c.{f_[0]}.{c_}.flipd.ci']}" for f_, c_ in CC) + " \\\\")
rows.append(MR)
for nm_, k_ in (("Joint$_{.5}$, one matched rate", "m1"), ("Joint$_{.5}$, matched per list type", "m2")):
    rows.append(nm_ + " & " + " & ".join(f"{V[f'c.{f_[0]}.{c_}.{k_}']} {V[f'c.{f_[0]}.{c_}.{k_}.ci']}" if f"c.{f_[0]}.{c_}.{k_}" in V else "---" for f_, c_ in CC) + " \\\\")
rows.append("False calls, cleaned labels & " + " & ".join((dc(CL["strict"][f_]["contrasts"][c_]["core"]["false_call"]) if c_ in CL["strict"][f_]["contrasts"] else "---") for f_, c_ in CC) + " \\\\")
rows.append("False calls, chat requests & " + " & ".join(dc(D13["acl9"][f_]["contrasts"][c_]["intrinsic_all"]["false_call"]) for f_, c_ in CC) + " \\\\")
rows.append("False calls, irrelevant requests & " + " & ".join(dc(D13["acl9"][f_]["contrasts"][c_]["irrelevant_all"]["false_call"]) for f_, c_ in CC) + " \\\\")
table("tab_causal_contrasts.tex", "lrrrrrr", " & \\multicolumn{4}{c}{Balanced $-$ cue kept} & No near-misses & Balanced $-$\\\\\n\\cmidrule(lr){2-5}\n & Qwen & Qwen, seed 43 & Granite & Granite, seed 43 & $-$ cue kept, Qwen & no near-misses, Qwen", rows,
      "Effect of the training lists on I5 (points, 95\\% CIs). The missed-call and call-flip rows of the Qwen and Granite seed-42 columns are the registered primary contrasts; the seed-43 columns are registered replications, and everything else is secondary. \\emph{Matched}: the comparison arm re-thresholded on the test items to the call rate of the first arm. \\emph{Cleaned labels}: without \\nocall{} items for which an AI reader found a suitable tool; not computed for Granite seed 43.", "tab:causal", star=True, size="\\footnotesize", sep="3pt")
# ---- D-115: audit (independent bootstrap) and gold-tool clustering; both post hoc
AU = json.loads((ROOT / "results/D115_audit.json").read_text())
TC = json.loads((ROOT / "results/D115_tool_clusters.json").read_text())
RUN = (("qwen_42", "Qwen", "qwen", ""), ("qwen_43", "\\quad seed 43", "qwen", "b"), ("granite_42", "Granite", "granite", ""), ("granite_43", "\\quad seed 43", "granite", "b"))
DE = TC["decomposition"]["I5"]
for tag, k_ in (("ctl", "share_of_control_excess_removed"), ("cue", "share_of_original_excess_due_to_cue_step"), ("mix", "share_of_original_excess_due_to_new_no_call_mix")):
    put(f"de.{tag}.min", f"{100 * min(x[k_] for x in DE.values()):.0f}")
    put(f"de.{tag}.max", f"{100 * max(x[k_] for x in DE.values()):.0f}")
    for r_, x in DE.items():
        put(f"de.{tag}.{r_}", f"{100 * x[k_]:.0f}")
rows = []
for r_, nm_, fam, b_ in RUN:
    x, L_ = DE[r_], TC["intervention"][fam]["levels"]
    if r_ == "granite_42":
        rows.append(MR)
    rows.append(f"{nm_} & " + " & ".join(f1(x[k_]) for k_ in ("standard", "original_hard_negative", "cue_kept", "balanced")) + " & " + " & ".join(f1(L_[a + b_]["miss"]) for a in ("S1", "S2", "S4", "S3")) + " \\\\")
table("tab_missed.tex", "lrrrrrrrr", " & \\multicolumn{4}{c}{I5} & \\multicolumn{4}{c}{API-Bank}\\\\\n\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}\n & Std. & HN & Cue & Bal. & Std. & HN & Cue & Bal.", rows,
      "Missed calls (\\%) after each kind of SFT: standard (Std.), original hard-negative (HN), cue-kept (Cue) and balanced (Bal.). Only cue-kept and balanced are matched; HN and cue-kept share the cue but differ in their \\nocall{} requests. API-Bank is a descriptive re-use.", "tab:missed", size="\\footnotesize", sep="3pt")
rows = []
AM = (("Missed calls", "miss"), ("False calls", "false_call"), ("Forced choice", "forced"), ("AUROC", "auroc"), ("Joint$_{.5}$", "joint@0.5"), ("Joint$_{.5}$, one matched rate", "joint_one_matched_rate"))
for ti_, y_, x_ in (("Balanced $-$ cue kept", "S3", "S4"), ("Balanced $-$ standard SFT", "S3", "S1")):
    rows.append((MR + "\n" if rows else "") + f"\\multicolumn{{5}}{{l}}{{\\emph{{{ti_}}}}} \\\\")
    for nm_, m in AM:
        rows.append(f"{nm_} & " + " & ".join(dc(TC["intervention"][fam]["contrasts"][f"{y_}{b_}-{x_}{b_}"][m]) for _, _, fam, b_ in RUN) + " \\\\")
        for r_, _, fam, b_ in RUN:
            c_ = TC["intervention"][fam]["contrasts"][f"{y_}{b_}-{x_}{b_}"][m]
            put(f"tc.{r_}.{y_}-{x_}.{m}", sg(c_["diff_pp"]))
            put(f"tc.{r_}.{y_}-{x_}.{m}.ci", dc(c_).split(" ", 1)[1])
table("tab_apibank_causal.tex", "lrrrr", " & Qwen & Qwen, seed 43 & Granite & Granite, seed 43", rows,
      "The intervention arms on API-Bank (points; descriptive, post hoc). Intervals resample the 49 gold APIs, not the 212 dialogues, because dialogues share APIs; they are wider than dialogue-level ones. \\emph{One matched rate}: the comparison arm is re-thresholded on the test items to the call rate of balanced training, again in every draw.", "tab:apibankcausal", star=True, size="\\footnotesize", sep="4pt")
rows = []
HN_ = {"H1_bal": "Std.\\ SFT $-$ base, Joint$_{.5}$ both $+\\tau$", "H2_miss": "Hard-neg.\\ $-$ std., missed calls", "H3_p01": "Std.\\ $-$ hard-neg., 10\\% \\nocall", "H3_p09": "Hard-neg.\\ $-$ std., 90\\% \\nocall"}
for h_, nm_ in HN_.items():
    if rows:
        rows.append(MR)
    for s in F3:
        c_ = TC["registered"]["apibank"]["primary"][f"apibank.{s}.{h_}"]
        ci_ = lambda v: f"[{sg(v[0])}, {sg(v[1])}]"  # noqa: E731
        ph_ = "$<$0.001" if c_["p_holm"] < 0.001 else f"{c_['p_holm']:.3f}"
        kl_ = "inconclusive" if c_["class_tool_clusters"] == "inconclusive" else "opposite" if "opposite" in c_["class_tool_clusters"] else "supported"
        rows.append(f"{nm_ if s == 'q' else ''} & {FN[s]} & {sg(c_['diff_pp'])} & {ci_(c_['ci95_registered'])} & {ci_(c_['ci95'])} & {ph_} & {kl_} \\\\")
table("tab_toolclusters.tex", "llrrrrl", "Registered contrast on API-Bank & Family & Points & by dialogue (registered) & by gold API & Holm $p$ & by API", rows,
      "Post hoc sensitivity of the twelve registered API-Bank tests to the resampling unit. The 212 dialogues use 49 gold APIs, and the most frequent API supplies 21\\% of the items. Holm correction again covers all 24 tests of that plan. With dialogues as the unit, all are significant and one is opposite to the registered direction.", "tab:toolclusters", star=True, size="\\footnotesize", sep="4pt")
PA = json.loads((ROOT / "results/D115_public_audit.json").read_text())["sources"]
for k_, s_ in (("x", "xlam_plus_irrelevance"), ("w", "when2call_pref"), ("std", "train_std"), ("hn", "train_hn")):
    q = PA[s_]["similarity"]
    put(f"pa.{k_}", f1(q["within_equal_length"]))
    put(f"pa.{k_}.ci", f"[{f1(q['within_equal_length_ci95'][0])}, {f1(q['within_equal_length_ci95'][1])}]")
    put(f"pa.{k_}.len", f1(PA[s_]["list_length_only"]["auroc"]))
    put(f"pa.{k_}.all", f1(PA[s_]["similarity_and_description_length"]["within_equal_length"]))
for t_ in ("hard", "rand"):
    put(f"sh.I5.{t_}", f1(SH["holdout_acl9"]["gbm"]["by_list_type"][t_]["auroc"]))
put("tc.changed", str(len(TC["changed_classes"])))
assert sorted(TC["changed_classes"]) == ["apibank.g.H2_miss", "apibank.o.H3_p09"]
TR = AU["training_runs"]
put("au.mean", sg(TR["mean_over_runs"]))
put("au.t", f"[{sg(TR['t_interval_2df_these_two_families'][0])}, {sg(TR['t_interval_2df_these_two_families'][1])}]")
for fam in ("qwen", "granite"):
    x = TR["families"][fam]
    put(f"au.{fam[0]}.sd", f1(abs(x["seed_difference"])))
    put(f"au.{fam[0]}.sd.ci", dc({"diff_pp": 0, "ci95": x["ci_request_of_seed_difference"]}).split(" ", 1)[1])
for ref_, sfx in (("cue", ""), ("std", "_vs_standard")):
    for m in ("one_threshold", "per_list_type", "auroc_random", "auroc_hard", "auroc_pooled"):
        xs = [AU["matched_rate"][r_ + sfx][m] for r_, *_ in RUN]
        put(f"au.{ref_}.{m}.min", sg(min(x["diff"] for x in xs)))
        put(f"au.{ref_}.{m}.max", sg(max(x["diff"] for x in xs)))
        put(f"au.{ref_}.{m}.lo", sg(min(x["ci_threshold_refitted"][0] for x in xs)))
        put(f"au.{ref_}.{m}.hi", sg(max(x["ci_threshold_refitted"][1] for x in xs)))
hh_ = [D13["acl9"][f_]["contrasts"][c_]["hard"]["miss"]["diff_pp"] for f_, c_ in (("qwen", "S3-S4"), ("qwen", "S3b-S4b"), ("granite", "S3-S4"), ("granite", "S3b-S4b"))]
pt_ = [D13["acl9"][f_]["matched"][c_]["one_threshold_per_list_type"]["joint@0.5"] for f_, c_ in (("qwen", "S3-S4"), ("qwen", "S3b-S4b"), ("granite", "S3-S4"), ("granite", "S3b-S4b"))]
assert all(-2 < x["ci95"][0] and x["ci95"][1] < 2 for x in pt_)
put("c.pt.min", sg(min(x["diff_pp"] for x in pt_)))
put("c.pt.max", sg(max(x["diff_pp"] for x in pt_)))
put("c.hard.min", f"{min(hh_):.0f}")
put("c.hard.max", f"{max(hh_):.0f}")
# ---- D-116: exploratory analyses (plan: reports/D116_analysis_plan.md)
D16 = json.loads((ROOT / "results/D116_analysis.json").read_text())
RU = json.loads((ROOT / "results/D116_rules.json").read_text())["rules"]
iv_ = lambda v: f"[{sg(v[0])}, {sg(v[1])}]"  # noqa: E731
i2_ = lambda v: f"[{v[0]:.1f}, {v[1]:.1f}]"  # noqa: E731
rng_ = lambda k, xs, f=sg: (put(k + ".min", f(min(xs))), put(k + ".max", f(max(xs))))  # noqa: E731
RR = [r_ for r_, *_ in RUN]
for a_ in ("balanced", "cue_kept", "standard", "original_hn"):
    rng_(f"x.shift.{a_}", [D16["dose"][r_]["A3"][a_]["call"]["shift"] for r_ in RR])
assert all(D16["dose"][r_]["A3"]["balanced"]["call"]["ci95"][0] < 0 < D16["dose"][r_]["A3"]["balanced"]["call"]["ci95"][1] for r_ in RR)
for d_ in ("BFCL", "When2Call", "MetaTool"):
    for j_, t_ in ((0, "low"), (2, "high")):
        rng_(f"x.ext.{d_}.{t_}", [D16["external"][r_][d_]["extra_missed_by_homogeneity_tercile"][j_]["diff"] for r_ in RR], lambda v: f"{v:.0f}")
for a_ in ("cue_kept", "original_hn", "standard"):
    rng_(f"x.fix.{a_}", [D16["repair"][r_][a_][d_]["corrected_minus_one_threshold"]["joint"]["diff"] for r_ in RR for d_ in ("I5", "I3")])
assert all(D16["repair"][r_][a_][d_]["corrected_minus_one_threshold"]["joint"]["ci95"][0] > 0 for r_ in RR for d_ in ("I5", "I3") for a_ in ("cue_kept", "original_hn"))
rng_("x.fix.short", [-D16["repair"][r_][a_][d_]["joint_minus_balanced_one_threshold"]["cue_corrected"]["diff"] for r_ in RR for d_ in ("I5", "I3") for a_ in ("cue_kept", "original_hn")], f1)
KD = json.loads((ROOT / "results/D116_kind.json").read_text())
own_ = [(r_, a_, d_) for r_ in RR for a_ in ("cue_kept", "original_hn") for d_ in ("I5", "I3")]
kd_ = lambda r_, a_, d_, k: KD[r_]["arms"][a_][d_][k]  # noqa: E731
rng_("x.kind", [kd_(*q, "joint_per_kind_minus_one")["diff"] for q in own_])
assert all(kd_(*q, "joint_per_kind_minus_one")["ci95"][0] > 0 and kd_(*q, "joint_per_kind_minus_linear")["diff"] > 0 for q in own_)
rng_("x.kind.short", [-kd_(*q, "joint_per_kind_minus_balanced_one")["diff"] for q in own_], f1)
rng_("x.kind.ab", [kd_(r_, a_, "API-Bank", "joint_per_kind_minus_one")["diff"] for r_ in RR for a_ in ("cue_kept", "original_hn")])
rng_("x.kind.ctl", [kd_(r_, a_, d_, "joint_per_kind_minus_one")["diff"] for r_ in RR for a_ in ("balanced", "standard") for d_ in ("I5", "I3")])
rng_("x.kind.right", [v for r_ in RR for d_, v in KD[r_]["kind_detected_correctly"].items() if d_ != "I4cal"], lambda v: f"{v:.0f}")
rows = []
for a_, nm_ in (("cue_kept", "Cue kept"), ("original_hn", "Original hard-neg."), ("standard", "Standard SFT"), ("balanced", "Balanced")):
    for j_, d_ in enumerate(("I5", "I3", "API-Bank")):
        rows.append(f"{nm_ if j_ == 0 else ''} & {d_} & " + " & ".join(f"{sg(c_['diff'])} {iv_(c_['ci95'])}" for c_ in (kd_(r_, a_, d_, "joint_per_kind_minus_one") for r_ in RR)) + " \\\\")
    rows.append(MR)
table("tab_kind.tex", "llrrrr", "Training & Set & Qwen & Qwen, seed 43 & Granite & Granite, seed 43", rows[:-1], "Correction with one threshold per detected kind of list, against one threshold for all (change in Joint$_{.5}$, points, 95\\% CIs; exploratory). The kind is detected from the similarity among the listed tools, and all cut-offs and thresholds come from the calibration split of I4. API-Bank intervals resample APIs.", "tab:kind", star=True, size="\\small", sep="4pt")
TG = json.loads((ROOT / "results/D116_toolgrad.json").read_text())
for k_, n_ in (("similarity", "all"), ("without_correct_tools", "rest")):
    put(f"x.tg.{n_}", f1(TG[k_]["auroc"]))
    put(f"x.tg.{n_}.ci", i2_(TG[k_]["ci95"]))
put("x.tg.gold", f1(TG["correct_tools_per_call_item_mean"]))
PC = {r_: D16["apibank"][r_]["prerequisite_call"] for r_ in RR}
G3 = ("qwen_42", "qwen_43", "granite_43")                         # the three runs with a gap
rng_("x.tok.share", [100 * PC[r_]["balanced_minus_standard"]["share_of_gap_from_token"] for r_ in G3], lambda v: f"{v:.0f}")
put("x.tok.items", f"{100 * PC['qwen_42']['share_of_call_items']:.0f}")
rng_("x.tok.rest", [PC[r_]["balanced_minus_standard"]["other_apis"]["diff"] for r_ in G3], f1)
put("x.tok.rest.g42", sg(PC["granite_42"]["balanced_minus_standard"]["other_apis"]["diff"]))
rng_("x.tok.cue", [-PC[r_]["balanced_minus_cue_kept"]["other_apis"]["diff"] for r_ in RR], f1)
rows = []
for k_, nm_ in (("random", "Random tools for both labels"), ("independent_of_label", "Near-misses independent of the label"), ("retriever_top_k", "Nearest tools to the request, both labels"), ("request_mined", "40\\% nearest to the request, both labels"),
                ("gold_mined_stand_in", "Gold-mined; stand-in for every \\nocall{}"), ("gold_mined_10", "Gold-mined, 10\\% of slots"), ("gold_mined_plus_removed", "Gold-mined, 40\\%, plus lists with gold removed"),
                ("gold_mined_20", "Gold-mined, 20\\% of slots"), ("gold_mined_all", "Gold-mined, 40\\% of slots")):
    rows.append(f"{nm_} & {RU[k_]['auroc']:.1f} & {i2_(RU[k_]['ci95'])} \\\\")
    put(f"x.rule.{k_}", f1(RU[k_]["auroc"]))
table("tab_rules.tex", "lrr", "How distractors are chosen & \\multicolumn{2}{c}{List-only AUROC}", rows, "How much different construction rules give away, on the same 4{,}000 requests (50 = nothing; 95\\% CIs; exploratory). \\emph{Gold-mined}: near-misses are neighbours of the correct tool. \\emph{Stand-in}: a similar wrong tool takes its place in \\nocall{} lists, with its own neighbours. No router was trained on these variants.", "tab:rules", size="\\footnotesize", sep="3pt")
for n_ in ("100", "400"):
    for k_ in ("gold_mined_all", "gold_mined_10", "random"):
        q = RU[k_]["by_sample_size"][n_]
        put(f"x.n{n_}.{k_}", f"{q['median']:.0f}")
rows = []
for a_, nm_ in (("cue_kept", "Cue kept"), ("original_hn", "Original hard-neg."), ("standard", "Standard SFT"), ("balanced", "Balanced")):
    for j_, (d_, dn_) in enumerate((("I5", "I5"), ("I3", "I3"), ("API-Bank", "API-Bank"))):
        rows.append(f"{nm_ if j_ == 0 else ''} & {dn_} & " + " & ".join(f"{sg(c_['diff'])} {iv_(c_['ci95'])}" for c_ in (D16["repair"][r_][a_][d_]["corrected_minus_one_threshold"]["joint"] for r_ in RR)) + " \\\\")
    rows.append(MR)
table("tab_fix.tex", "llrrrr", "Training & Set & Qwen & Qwen, seed 43 & Granite & Granite, seed 43", rows[:-1], "Correction without retraining: change in Joint$_{.5}$ when the within-label slope of the call score on list homogeneity, estimated on the calibration split of I4, is subtracted before one threshold is fitted (points, 95\\% CIs; exploratory; API-Bank intervals resample APIs).", "tab:fix", star=True, size="\\small", sep="4pt")
rows = []
for d_ in ("BFCL", "When2Call", "MetaTool", "API-Bank"):
    for j_, r_ in enumerate(RR):
        o_ = D16["external"][r_][d_]
        z_ = o_["extra_missed_by_homogeneity_tercile"]
        rows.append(f"{d_ if j_ == 0 else ''} & {('Qwen', 'Qwen, seed 43', 'Granite', 'Granite, seed 43')[j_]} & {sg(z_[0]['diff'])} {iv_(z_[0]['ci95'])} & {sg(z_[2]['diff'])} {iv_(z_[2]['ci95'])} & {sg(z_[3]['lowest_minus_highest'])} {iv_(z_[3]['ci95'])} & " + f"{o_['call']['slope']:+.2f} [{o_['call']['ci95'][0]:+.2f}, {o_['call']['ci95'][1]:+.2f}]".replace("-", "$-$") + " \\\\")
    rows.append(MR)
table("tab_external.tex", "llrrrr", " & & \\multicolumn{3}{c}{Extra missed calls by list homogeneity} & Score slope\\\\\n\\cmidrule(lr){3-5}\nSet & Model & lowest third & highest third & difference & (nats per SD)", rows[:-1], "Original hard-negative minus standard SFT on public sets, by how similar the listed tools are to one another, at equal list length (\\call{} items; points, 95\\% CIs; exploratory). When2Call is derived from BFCL. The matched models of \\S\\ref{sec:causal} were not run on BFCL, When2Call or MetaTool.", "tab:external", star=True, size="\\small", sep="4pt")
rows = []
for r_, nm_ in zip(RR, ("Qwen", "Qwen, seed 43", "Granite", "Granite, seed 43")):
    x_ = PC[r_]
    rows.append(f"{nm_} & " + " & ".join(f"{sg(x_[c_]['all']['diff'])} & {sg(x_[c_]['get_user_token']['diff'])} & {sg(x_[c_]['other_apis']['diff'])} {iv_(x_[c_]['other_apis']['ci95'])}" for c_ in ("balanced_minus_standard", "balanced_minus_cue_kept")) + " \\\\")
table("tab_token.tex", "lrrrrrr", " & \\multicolumn{3}{c}{Balanced $-$ standard SFT} & \\multicolumn{3}{c}{Balanced $-$ cue kept}\\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n & all & token & other APIs & all & token & other APIs", rows, "Missed calls on API-Bank with and without \\texttt{GetUserToken} (\\emph{token}), the login call that must precede what the user asked for (points; 95\\% CIs over the other 48 APIs; found by inspecting results, hence exploratory).", "tab:token", star=True, size="\\small", sep="4pt")
rng_("x.add", [D16["dose"][r_]["A3"]["cue_kept_minus_balanced"]["call_minus_no_call"]["shift"] for r_ in RR])
for k_, n_ in (("call_all", "all"), ("call_random", "random"), ("call_hard", "near")):
    q_ = [D16["dose"][r_]["A1"][k_]["hub_top40"] for r_ in RR]
    rng_(f"x.dose.{n_}", [v["slope"] for v in q_], lambda v: f"{v:+.2f}".replace("-", "$-$"))
    assert all((v["ci95"][0] < 0 < v["ci95"][1]) == (n_ == "random") for v in q_)
rng_("x.r2.type", [100 * D16["dose"][r_]["A2_r2"]["call"]["list_type_only"] for r_ in RR], lambda v: f"{v:.0f}")
rng_("x.r2.req", [D16["dose"][r_]["A2_r2"]["call"]["both"] - D16["dose"][r_]["A2_r2"]["call"]["list"] for r_ in RR], lambda v: f"{v:.2f}")
rng_("x.keep", [100 * D16["dose"][r_]["A2"]["call_joint_all"]["hub_top40"]["slope"] / D16["dose"][r_]["A1"]["call_all"]["hub_top40"]["slope"] for r_ in RR], lambda v: f"{v:.0f}")
DF = D16["definitions"]["original_hn_vs_base"]
rng_("x.def", list(DF["count_by_cutoff"].values()), str)
rng_("x.alt", list(DF["count_by_alternative_definition"].values()), str)
put("x.konly", f1(SH["S4_cue_kept"]["single_feature_auroc"]["k"]))
# descriptive set names in every table
SETN = {"1": "Pilot", "2": "Irrelevant", "3": "Removed-A", "4": "Removed-B", "5": "Paired"}
for p_ in OUT.glob("tab_*.tex"):
    t_ = re.sub(r"\bI([1-5])\b", lambda m: SETN[m[1]], p_.read_text())
    for a_, b_ in ((r"\bhard list", "near-miss list"), (r"\bHard list", "Near-miss list"), (r"\bhard-list\b", "near-miss-list"), (r"hard \$-\$ random lists", "near-miss $-$ random lists"), (r"& hard(?= )", "& near"), (r"only hard missed", "only near missed"), (r"\bhard \\nocall", r"near-miss \\nocall")):
        t_ = re.sub(a_, b_, t_)
    p_.write_text(t_)
(OUT / "numbers.tex").write_text(
    "% generated by scripts/make_numbers.py from results/*.json -- do not edit\n"
    "\\makeatletter\n\\newcommand{\\val}[1]{\\ifcsname v@#1\\endcsname\\csname v@#1\\endcsname\\else\\errmessage{undefined value #1}\\fi}\n"
    + "".join(f"\\expandafter\\def\\csname v@{k}\\endcsname{{{v}}}\n" for k, v in sorted(V.items())) + "\\makeatother\n")
print(f"wrote {len(V)} values and {len(list(OUT.glob('tab_*.tex')))} tables; cells {V['n.cells']}, hidden {V['n.hidden']}, joint up {V['n.jointup']}, "
      f"CALL drop {V['n.calldrop.min']}-{V['n.calldrop.max']}, missed {V['n.miss.min']}-{V['n.miss.max']}, SFT {V['n.sft.min']}-{V['n.sft.max']}")
