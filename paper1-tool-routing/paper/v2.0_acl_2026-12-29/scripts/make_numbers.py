"""Generate every Tier 3 number and table of the ACL draft from the registered analysis outputs (no new statistics).

  .venv/bin/python -I paper1-tool-routing/paper/v2.0_acl_2026-12-29/scripts/make_numbers.py

Reads   results/ACL6_analysis.json, results/ACL6_gepa_runs.json, results/ACL6_window_acl6_w1.json,
        data/manifests/derived/pt_acl6.json, results/ACL6_contamination.json
Writes  generated/numbers.tex  (\\val{key} lookups; an undefined key stops the build)
        generated/tab_*.tex    (tables included by the sections)
"""
import json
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
(OUT / "numbers.tex").write_text(
    "% generated by scripts/make_numbers.py from results/ACL6_*.json -- do not edit\n"
    "\\makeatletter\n\\newcommand{\\val}[1]{\\ifcsname v@#1\\endcsname\\csname v@#1\\endcsname\\else\\errmessage{undefined value #1}\\fi}\n"
    + "".join(f"\\expandafter\\def\\csname v@{k}\\endcsname{{{v}}}\n" for k, v in sorted(V.items()))
    + "\\makeatother\n")


# ------------------------------------------------------------------ tables
def L(s, fam, arm, m):
    return f1(A["levels"][fam][arm][m]["point"])


NAMES = {"R0": "Base (P0)", "R2": "Base + cal.\\ $\\tau$", "P1": "Base + hand-written prompt", "R3": "Base + GEPA (selected)",
         "R4": "Standard SFT", "R5": "Hard-negative SFT", "R6": "Standard SFT + cal.\\ $\\tau$", "R7": "Hard-neg.\\ SFT + cal.\\ $\\tau$",
         "R1": "Base + frozen D-107 $\\tau$", "R3b": "Base + GEPA seed 1", "PN0": "GEPA-native seed 0", "PN1": "GEPA-native seed 1",
         "R4b": "Standard SFT (seed 43)", "R5b": "Hard-neg.\\ SFT (seed 43)"}
rows = []
for arm in ("R0", "R2", "P1", "R3", "R4", "R5", "R6", "R7"):
    cells = []
    for s, fam in FAM.items():
        cells += [L(s, fam, arm, m) for m in ("joint@0.5", "call_acc", "nocall_acc", "forced", "auroc", "call_rate")]
    rows.append(f"{NAMES[arm]} & " + " & ".join(cells) + " \\\\")
(OUT / "tab_main.tex").write_text(
    "\\begin{table*}[t]\n\\centering\\small\n\\setlength{\\tabcolsep}{4pt}\n"
    "\\begin{tabular}{l rrrrrr rrrrrr}\n\\toprule\n"
    " & \\multicolumn{6}{c}{Qwen2.5-1.5B} & \\multicolumn{6}{c}{Granite 3.1 2B}\\\\\n"
    "\\cmidrule(lr){2-7}\\cmidrule(lr){8-13}\n"
    "Arm & Joint$_{.5}$ & CALL & NO\\_CALL & Forced & AUROC & Call rate & Joint$_{.5}$ & CALL & NO\\_CALL & Forced & AUROC & Call rate\\\\\n\\midrule\n"
    + "\n".join(rows) +
    "\n\\bottomrule\n\\end{tabular}\n"
    "\\caption{Sealed holdout (registered primary population, " + V["d.prim.req"] + " requests, " + V["d.prim.items"] + " items). "
    "Joint$_{.5}$: joint accuracy reweighted to 50\\% NO\\_CALL. CALL / NO\\_CALL: class-conditional accuracy (CALL counts only the correct tool). "
    "Forced: tool-selection accuracy with a call forced. AUROC: call score $S_1$, CALL vs NO\\_CALL items. All in \\%; 95\\% CIs in Appendix~\\ref{app:tables}.}\n"
    "\\label{tab:main}\n\\end{table*}\n")

prow = []
lab = {"H1q_forced": ("H1", "Qwen", "GEPA $-$ base", "forced"), "H1q_auroc": ("H1", "Qwen", "GEPA $-$ base", "AUROC"),
       "H1g_forced": ("H1", "Granite", "GEPA $-$ base$^\\dagger$", "forced"), "H1g_auroc": ("H1", "Granite", "GEPA $-$ base$^\\dagger$", "AUROC"),
       "H2q_bal": ("H2", "Qwen", "SFT+$\\tau$ $-$ base+$\\tau$", "Joint$_{.5}$"), "H2g_bal": ("H2", "Granite", "SFT+$\\tau$ $-$ base+$\\tau$", "Joint$_{.5}$"),
       "H3q_miss": ("H3", "Qwen", "HN $-$ SFT", "missed calls"), "H3g_miss": ("H3", "Granite", "HN $-$ SFT", "missed calls"),
       "H3q_int": ("H3", "Qwen", "HN $-$ SFT, hard $-$ rand", "AUROC"), "H3g_int": ("H3", "Granite", "HN $-$ SFT, hard $-$ rand", "AUROC")}
CLS = {"supported": "supported", "not supported (upper bound below the minimum meaningful effect)": "not supported (UB $<$ MME)"}
for k, (h, fam, con, met) in lab.items():
    prow.append(f"{h} & {fam} & {con} & {met} & {V['p.'+k]} {V['p.'+k+'.ci']} & {V['p.'+k+'.holm']} & {CLS.get(V['p.'+k+'.cls'], V['p.'+k+'.cls'])} \\\\")
(OUT / "tab_primary.tex").write_text(
    "\\begin{table*}[t]\n\\centering\\small\n\\begin{tabular}{llllrrl}\n\\toprule\n"
    "Hyp. & Family & Contrast & Metric & $\\Delta$ [95\\% CI] & Holm $p$ & Class\\\\\n\\midrule\n" + "\n".join(prow) +
    "\n\\bottomrule\n\\end{tabular}\n\\caption{Registered primary contrasts on the sealed holdout (paired request-clustered bootstrap, 10{,}000 resamples; "
    "Holm over ten). Minimum meaningful effect (MME): +3 points (+5 for missed calls). $^\\dagger$No Granite GEPA candidate beat the original "
    "prompt on development data, so the registered arm is the original prompt. The full holdout gives identical classes.}\n"
    "\\label{tab:primary}\n\\end{table*}\n")

hr = []
for s, fam, pairs in (("q", "Qwen", ("R5-R0", "R5-R4", "R3-R0", "R1-R0")), ("g", "Granite", ("R5-R0", "R1-R0", "R5-R4"))):
    for pr in pairs:
        y, x = pr.split("-")
        SHORT = {"R5-R0": "HN SFT vs base", "R5-R4": "HN SFT vs SFT", "R3-R0": "GEPA vs base", "R1-R0": "frozen $\\tau$ vs base"}
        hr.append(f"{fam} & {SHORT[pr]} & {V[f'{s}.hr.{pr}.joint_natural']} & "
                  f"{V[f'{s}.hr.{pr}.call_acc']} {V[f'{s}.hr.{pr}.call_acc.ci']} & {V[f'{s}.hr.{pr}.nocall_acc']} & {V[f'{s}.hr.{pr}.auroc']} & "
                  f"{V[f'{s}.hr.{pr}.hidden']} \\\\")
(OUT / "tab_hidden.tex").write_text(
    "\\begin{table}[t]\n\\centering\\scriptsize\n\\setlength{\\tabcolsep}{2.5pt}\n\\begin{tabular}{llrrrrl}\n\\toprule\n"
    "Fam. & Comparison & Joint & CALL [95\\% CI] & NO\\_C. & AUROC & Hidden\\\\\n\\midrule\n" + "\n".join(hr) +
    "\n\\bottomrule\n\\end{tabular}\n\\caption{Joint accuracy at the natural holdout prevalence vs class-conditional changes (points). "
    "Registered rule: a regression is \\emph{hidden} if joint accuracy changes by $\\geq -1$ while CALL accuracy falls by $\\geq 5$ with the CI below 0.}\n"
    "\\label{tab:hidden}\n\\end{table}\n")

mr = []
for arm in ("R0", "R3", "R4", "R5"):
    mr.append(f"{NAMES[arm]} & " + " & ".join(f"{V[f'{s}.{arm}.mr.joint']} & {V[f'{s}.{arm}.mr.call_acc']} & {V[f'{s}.{arm}.mr.call_rate']}"
                                         for s in FAM) + " \\\\")
(OUT / "tab_matched.tex").write_text(
    "\\begin{table}[t]\n\\centering\\scriptsize\n\\setlength{\\tabcolsep}{3pt}\n\\begin{tabular}{l rrr rrr}\n\\toprule\n"
    " & \\multicolumn{3}{c}{Qwen} & \\multicolumn{3}{c}{Granite}\\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n"
    "Arm & Joint & CALL & Rate & Joint & CALL & Rate\\\\\n\\midrule\n" + "\n".join(mr) +
    "\n\\midrule\nHN $-$ SFT & \\multicolumn{3}{c}{" + V["q.mr.R5-R4.joint"] + " " + V["q.mr.R5-R4.joint.ci"] + "} & \\multicolumn{3}{c}{"
    + V["g.mr.R5-R4.joint"] + " " + V["g.mr.R5-R4.joint.ci"] + "}\\\\\n"
    "GEPA $-$ base & \\multicolumn{3}{c}{" + V["q.mr.R3-R0.joint"] + " " + V["q.mr.R3-R0.joint.ci"] + "} & \\multicolumn{3}{c}{"
    + V["g.mr.R3-R0.joint"] + " " + V["g.mr.R3-R0.joint.ci"] + "}\\\\\n"
    "SFT $-$ base & \\multicolumn{3}{c}{" + V["q.mr.R4-R0.joint"] + " " + V["q.mr.R4-R0.joint.ci"] + "} & \\multicolumn{3}{c}{"
    + V["g.mr.R4-R0.joint"] + " " + V["g.mr.R4-R0.joint.ci"] + "}\\\\\n"
    "\\bottomrule\n\\end{tabular}\n\\caption{Matched call rate (deployable): each arm's threshold is set on the calibration partition so that its "
    "call rate equals the calibration CALL share (54.5\\%). Joint accuracy at the natural holdout prevalence; differences with 95\\% CIs.}\n"
    "\\label{tab:matched}\n\\end{table}\n")

# appendix: full levels with CIs
ap = []
for s, fam in FAM.items():
    for arm in ("R0", "R1", "R2", "P1", "R3", "R3b", "PN0", "PN1", "R4", "R5", "R6", "R7", "R4b", "R5b"):
        if arm not in A["levels"][fam]:
            continue
        m = A["levels"][fam][arm]
        ap.append(f"{fam.capitalize()} & {NAMES[arm]} & " + " & ".join(f"{f1(m[x]['point'])}" for x in ("joint", "joint@0.5", "call_acc", "nocall_acc",
                                                                                                    "miss", "false_call", "forced", "auroc", "invalid"))
                  + f" & {m['joint@0.5']['ci95'][0]:.1f}--{m['joint@0.5']['ci95'][1]:.1f} \\\\")
(OUT / "tab_levels_full.tex").write_text(
    "\\begin{table*}[t]\n\\centering\\scriptsize\n\\begin{tabular}{ll rrrrrrrrr r}\n\\toprule\n"
    "Family & Arm & Joint & Joint$_{.5}$ & CALL & NO\\_CALL & Missed & False call & Forced & AUROC & Invalid & Joint$_{.5}$ 95\\% CI\\\\\n\\midrule\n"
    + "\n".join(ap) + "\n\\bottomrule\n\\end{tabular}\n\\caption{All arms on the sealed holdout (primary population). Joint: natural prevalence (43.7\\% NO\\_CALL). "
    "GEPA-native arms are descriptive. Seed-43 adapters replicate seed 42.}\n\\label{tab:levelsfull}\n\\end{table*}\n")

# appendix: subsets
sub_rows = []
for sub, nm in (("construction_rand", "random lists"), ("construction_hard", "hard lists"), ("k5", "$K{=}5$"), ("k20", "$K{=}20$"), ("k50", "$K{=}50$"),
                ("track_seen_tool", "seen tool"), ("track_unseen_tool", "unseen tool"), ("track_unseen_family", "unseen family")):
    cells = []
    for s, fam in FAM.items():
        for arm in ("R0", "R4", "R5"):
            d = A["subsets"][fam][arm][sub]
            cells.append(f"{f1(d['call_acc']['point'])}/{f1(d['nocall_acc']['point'])}/{f1(d['auroc']['point'])}")
    sub_rows.append(f"{nm} & " + " & ".join(cells) + " \\\\")
(OUT / "tab_subsets.tex").write_text(
    "\\begin{table*}[t]\n\\centering\\scriptsize\n\\begin{tabular}{l lll lll}\n\\toprule\n"
    " & \\multicolumn{3}{c}{Qwen: CALL / NO\\_CALL / AUROC} & \\multicolumn{3}{c}{Granite: CALL / NO\\_CALL / AUROC}\\\\\n"
    "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\nSubset & Base & SFT & HN SFT & Base & SFT & HN SFT\\\\\n\\midrule\n" + "\n".join(sub_rows) +
    "\n\\bottomrule\n\\end{tabular}\n\\caption{Conditional subsets (secondary analyses). Track subsets contain the track's CALL items and all NO\\_CALL items.}\n"
    "\\label{tab:subsets}\n\\end{table*}\n")
for t in OUT.glob("tab_*.tex"):                      # fit every table to the line width
    x = t.read_text()
    if "\\resizebox" not in x:
        x = x.replace("\\begin{tabular}", "\\resizebox{\\linewidth}{!}{\\begin{tabular}").replace("\\end{tabular}", "\\end{tabular}}")
        t.write_text(x)
print(f"wrote {len(V)} values and 6 tables to {OUT}")
