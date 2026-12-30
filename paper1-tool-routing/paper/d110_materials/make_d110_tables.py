"""D-110 manuscript-ready tables (Markdown) from results/D110_analysis.json and results/D110_phasec.json (no new statistics).
  .venv/bin/python -I paper1-tool-routing/paper/d110_materials/make_d110_tables.py  -> paper1-tool-routing/paper/d110_materials/tables.md"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
A = json.loads((ROOT / "results/D110_analysis.json").read_text())
P = json.loads((ROOT / "results/D110_phasec.json").read_text())
FN = {"qwen": "Qwen2.5-1.5B", "granite": "Granite 3.1 2B", "olmo": "OLMo 2 7B"}
DN = {"apibank": "API-Bank (independent; 212 dialogues)", "acl7": "ACL-7 (fresh internal; 207 requests)"}
L = ["# D-110 manuscript-ready tables",
     "",
     "Generated from `results/D110_analysis.json` (the registered analysis) and `results/D110_phasec.json` (exploratory). Do not edit by hand.",
     "",
     "NO_CALL items in both sets are gold-removed candidate lists. All accuracies are percentages; differences are percentage points with a 95 % cluster-bootstrap CI (10,000 resamples)."]
c = lambda x: f"{x['diff_pp']:+.1f} [{x['ci95'][0]:+.1f}, {x['ci95'][1]:+.1f}]"  # noqa: E731
L += ["", "## Table 1. Registered primary contrasts (Holm over 24)", "", "| Dataset | Family | Contrast | Δ [95 % CI] | Holm p | Class |", "|---|---|---|---|---|---|"]
nm = {"H1_bal": "H1: SFT+τ − base+τ, joint@0.5", "H2_miss": "H2: HN − SFT, missed calls", "H3_p01": "H3: SFT − HN at 10 % NO_CALL", "H3_p09": "H3: HN − SFT at 90 % NO_CALL"}
for k, v in A["primary"].items():
    ds, s, h = k.split(".")
    L.append(f"| {ds} | {FN[v['family']]} | {nm[h]} | {c(v)} | {'<0.001' if v['p_holm'] < 0.001 else round(v['p_holm'], 3)} | {v['class']} |")
L += ["", "Findings per dataset (registered rule):", ""] + [f"- **{k}**: {v['class']} ({', '.join(f'{FN[f]}: {x}' for f, x in v['per_family'].items())})" for k, v in A["findings"].items()]
for ds, r in A["datasets"].items():
    L += ["", f"## Table 2{'a' if ds == 'apibank' else 'b'}. Levels: {DN[ds]}", "",
          "| Family | Arm | Joint@0.5 | CALL | NO_CALL | Missed | False call | Call rate | Forced | AUROC |", "|---|---|---|---|---|---|---|---|---|---|"]
    for fam, lv in r["levels"].items():
        for arm, an in (("R0", "base"), ("R1", "base + cal τ"), ("R2", "base + GEPA prompt (D-109)"), ("SFT", "standard SFT"), ("HN", "hard-negative SFT"),
                        ("SFTt", "standard SFT + τ"), ("HNt", "hard-negative SFT + τ"), ("SFTb", "standard SFT (seed 43)"), ("HNb", "hard-negative SFT (seed 43)")):
            if arm in lv:
                m = lv[arm]
                L.append(f"| {FN[fam]} | {an} | " + " | ".join(f"{m[k]['point']:.1f}" for k in ("joint@0.5", "call_acc", "nocall_acc", "miss", "false_call", "call_rate", "forced", "auroc")) + " |")
L += ["", "## Table 3. Matched call rate (deployable: τ set on calibration at its CALL share) and hidden regression versus base", "",
      "| Dataset | Family | SFT − base (matched) | HN − SFT (matched) | HN − base: joint (natural) | HN − base: CALL accuracy |", "|---|---|---|---|---|---|"]
for ds, r in A["datasets"].items():
    for fam in r["levels"]:
        mr, sc = r["matched_rate"].get(fam, {}), r["contrasts"].get(fam, {})
        hb = sc.get("HN-R0", {})
        L.append(f"| {ds} | {FN[fam]} | {c(mr['SFT-R0']['joint']) if 'SFT-R0' in mr else '—'} | {c(mr['HN-SFT']['joint']) if 'HN-SFT' in mr else '—'} | "
                 f"{c(hb['joint']) if hb else '—'} | {c(hb['call_acc']) if hb else '—'} |")
L += ["", "## Table 4. Mechanism: SFT − base and HN − SFT (forced-choice accuracy, AUROC, call rate)", "", "| Dataset | Family | SFT − base forced | SFT − base AUROC | HN − SFT forced | HN − SFT AUROC | HN − SFT call rate |", "|---|---|---|---|---|---|---|"]
for ds, r in A["datasets"].items():
    for fam, sc in r["contrasts"].items():
        a, b = sc["SFT-R0"], sc["HN-SFT"]
        L.append(f"| {ds} | {FN[fam]} | {c(a['forced'])} | {c(a['auroc'])} | {c(b['forced'])} | {c(b['auroc'])} | {c(b['call_rate'])} |")
L += ["", "## Table 5. ACL-7 candidate-list difficulty: HN − SFT by construction", "", "| Family | Construction | joint@0.1 | joint@0.9 | missed calls | AUROC |", "|---|---|---|---|---|---|"]
for fam, sb in A["datasets"]["acl7"]["subsets"].items():
    for k in ("rand", "hard"):
        d = sb[k]["HN-SFT"]
        L.append(f"| {FN[fam]} | {k} | {c(d['joint@0.1'])} | {c(d['joint@0.9'])} | {c(d['miss'])} | {c(d['auroc'])} |")
nat = A["datasets"]["apibank"].get("native_callonly", {})
L += ["", "## Table 6. API-Bank native lists (the dataset's own 1–4 APIs; CALL only; closest to the official setting)", "", "| Family | Arm | Correct-tool accuracy | Forced | Missed calls |", "|---|---|---|---|---|"]
for fam, d in nat.items():
    for arm, v in d.items():
        L.append(f"| {FN[fam]} | {arm} | {v['call_acc']:.1f} | {v['forced']:.1f} | {v['missed']:.1f} |")
L += ["", "## Table 7. Phase C (exploratory): full fine-tuning vs LoRA, Qwen2.5-1.5B, seed 42", "", "| Dataset | Method | Arm | Joint@0.5 | CALL | NO_CALL | Missed | Forced | AUROC |", "|---|---|---|---|---|---|---|---|---|"]
for ds, r in P["datasets"].items():
    if isinstance(r, str):
        continue
    for meth in ("lora", "full"):
        for arm in ("SFT", "HN"):
            m = r["levels"][meth][arm]
            L.append(f"| {ds} | {meth} | {arm} | " + " | ".join(f"{m[k]['point']:.1f}" for k in ("joint@0.5", "call_acc", "nocall_acc", "miss", "forced", "auroc")) + " |")
    for meth in ("lora", "full"):
        mr = r["matched_rate"][meth]["HN-SFT"]["joint"]
        pv = r["prevalence"][meth]
        L.append(f"| {ds} | {meth} | HN − SFT | matched-rate joint {c(mr)}; joint gap at 10 % / 90 % NO_CALL: {pv['HN']['0.1']['point'] - pv['SFT']['0.1']['point']:+.1f} / {pv['HN']['0.9']['point'] - pv['SFT']['0.9']['point']:+.1f} | | | | | |")
tr = P.get("training", {})
L += ["", "Training (full FT): " + "; ".join(f"{k}: {v['trainable_params']:,} trainable / {v['all_params']:,}, {v['train_s'] / 60:.1f} min, peak {v['peak_alloc_gb']} GB allocated" for k, v in tr.items()) + ". LoRA (D-107): 18,464,768 trainable, 24.3 min, peak 12.3 GB."]
(HERE / "tables.md").write_text("\n".join(L) + "\n")
print("wrote", HERE / "tables.md", len(L))
