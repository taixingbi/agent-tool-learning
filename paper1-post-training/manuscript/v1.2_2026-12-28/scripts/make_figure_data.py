"""Manuscript v1.0 (D-102): figure and table data from EXISTING artifacts only (CPU; no inference, no training).

  HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/manuscript/v1.0_2026-12-27/scripts/make_figure_data.py
  -> paper1-post-training/manuscript/v1.0_2026-12-27/data/figure_data.json

UTRB-v1 contrasts are recomputed from the stored prediction rows listed in results/S4_unified.json (same 2,840 items,
request-clustered paired bootstrap, 4,000 resamples, seed 93001 via s1_analyze.Boot). Everything else (confirm2, the
Paper-1 confirm split, training compute, dev curves, efficiency, registered S1-S4 contrasts) is copied from the frozen
result JSONs, with the source path recorded next to every block. Descriptive; no registered quantity is changed.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data/figure_data.json"
OK = ("correct_tool", "correct_no_call")
CALLED = ("correct_tool", "wrong_tool", "unnecessary_call")


def J(p):
    return json.loads((ROOT / p).read_text())


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    bt = A1.Boot({i: items[i]["provenance"]["pid"] for i in ids})
    U = J("results/S4_unified.json")["rows"]
    s4a = J("results/S4_analysis.json")
    cache = {}

    def rows(name):
        if name not in cache:
            if name == "S4:q7:P0Cal":
                import s4_analyze as A4
                cache[name] = A4.calibrated(rows("S4:q7:P0"), items, s4a["P0Cal"]["tau"])
            else:
                cache[name] = {r["id"]: r for r in S.rows(ROOT / U[name]["file"])}
        return cache[name]

    def ok(r):
        return lambda i: float(r[i]["outcome"] in OK)

    def contrast(a, b):
        ra, rb = rows(a), rows(b)
        d = {"a": a, "b": b, "joint": bt.diff(ok(ra), ok(rb), ids),
             "nocall": bt.diff(lambda i: float(ra[i]["outcome"] == "correct_no_call"), lambda i: float(rb[i]["outcome"] == "correct_no_call"), nc),
             "correct_tool": bt.diff(lambda i: float(ra[i]["outcome"] == "correct_tool"), lambda i: float(rb[i]["outcome"] == "correct_tool"), tool),
             "call_rate_pp": round(100 * (sum(ra[i]["outcome"] in CALLED for i in ids) - sum(rb[i]["outcome"] in CALLED for i in ids)) / len(ids), 2),
             "fixed": sum(ra[i]["outcome"] in OK and rb[i]["outcome"] not in OK for i in ids),
             "broken": sum(ra[i]["outcome"] not in OK and rb[i]["outcome"] in OK for i in ids)}
        if all("forced" in ra[i] for i in tool) and all("forced" in rb[i] for i in tool):
            d["forced"] = bt.diff(lambda i: float(ra[i]["forced"] in items[i]["gold"]), lambda i: float(rb[i]["forced"] in items[i]["gold"]), tool)
        return d

    out = {"decision": "D-102", "status": "descriptive; recomputed from existing UTRB-v1 rows or copied from frozen JSONs",
           "utrb_items": len(ids), "utrb_requests": len({items[i]["provenance"]["pid"] for i in ids}), "utrb_nocall_items": len(nc), "utrb_tool_items": len(tool),
           "sources": {}}

    # ---- F2 / T4: every input-side variant vs its own baseline (UTRB-v1)
    V = []
    for m, lab in (("base", "1.5B base"), ("sft", "1.5B SFT")):
        for lib, name in (("L1", "structured rewrite"), ("L2", "generic rewrite"), ("L3", "error-driven rewrite")):
            V.append(("tool descriptions", lab, name, f"S1:{m}:{lib}", f"S1:{m}:L0"))
    pn = {"P1": "structured instructions", "P2": "generic rewrite (length control)", "P3": "error-driven rewrite", "P4": "gated modular skill (= P1)", "P4flat": "flat skill"}
    for m, lab in (("base", "1.5B base"), ("sft", "1.5B SFT")):
        for p in ("P1", "P2", "P3", "P4", "P4flat"):
            V.append(("agent prompt (transfer source)", lab, pn[p], f"S2:{m}:{p}", f"S2:{m}:P0"))
    for p in ("P1", "P2", "P3", "P4", "P4flat"):
        V.append(("agent prompt (transferred to 7B)", "7B", pn[p], f"S3:q7:{p}", "S3:q7:P0"))
    for a, name in (("Q1", "self-optimized rewrite"), ("Q2", "self-optimized concise skill"), ("Q3", "gated iterative (= P0)"), ("QC", "generic rewrite control"), ("P3T", "transferred 1.5B rewrite")):
        V.append(("agent prompt (7B-specific)", "7B", name, f"S4:q7:{a}", "S4:q7:P0"))
    V.append(("calibration", "7B", "calibrated threshold (P0-Cal)", "S4:q7:P0Cal", "S4:q7:P0"))
    out["input_side_variants"] = [dict(layer=l, model=m, variant=n, **contrast(a, b)) for l, m, n, a, b in V]

    # ---- F1 / T3: post-training and capability contrasts (UTRB-v1)
    P = [("SFT vs base (1.5B)", "post-training:hist:sft_orig", "S2:base:P0"),
         ("GRPO from base vs base", "post-training:hist:grpo_orig", "S2:base:P0"),
         ("GRPO from base vs SFT", "post-training:hist:grpo_orig", "post-training:hist:sft_orig"),
         ("SFT then GRPO vs SFT", "post-training:hist:sft_then_grpo", "post-training:hist:sft_orig"),
         ("hard-negative SFT vs SFT", "post-training:hist:sft_hn", "post-training:hist:sft_orig"),
         ("GRPO-uniform vs its hard-negative SFT start", "post-training:hist:grpo_uni", "post-training:hist:sft_hn_merged"),
         ("7B vs 1.5B base (same prompt)", "S4:q7:P0", "S2:base:P0"),
         ("7B vs 1.5B SFT", "S4:q7:P0", "post-training:hist:sft_orig")]
    out["post_training_contrasts"] = [dict(label=l, **contrast(a, b)) for l, a, b in P]

    # ---- F4: NO_CALL vs forced choice, every UTRB-v1 row with forced choice
    sc = {}
    for k, v in U.items():
        if v.get("forced_choice") and v.get("nocall_acc"):
            sc[k] = {"stage": v["stage"], "model": v["model"], "prompt": v["prompt_or_library"], "joint": v["joint"]["pp"],
                     "nocall": v["nocall_acc"]["pp"], "forced": v["forced_choice"]["pp"], "call_rate": v["call_rate"]}
    out["scatter_utrb"] = sc

    # ---- F6: joint by K (UTRB-v1, recomputed) and confirm2 (copied)
    sel = {"1.5B base": "S2:base:P0", "1.5B SFT": "post-training:hist:sft_orig", "1.5B hard-negative SFT": "post-training:hist:sft_hn",
           "1.5B GRPO (from base)": "post-training:hist:grpo_orig", "1.5B GRPO-uniform (from HN-SFT)": "post-training:hist:grpo_uni", "7B": "S4:q7:P0"}
    byk = {}
    for lab, n in sel.items():
        r = rows(n)
        byk[lab] = {str(k): bt.mean(ok(r), [i for i in ids if items[i]["k"] == k]) for k in S.KS}
    ku = J("results/UTRB_comparison.json")["joint"]["kimi_k31"]
    byk["Kimi K3.1"] = {str(k): {"pp": ku[f"k{k}"], "ci95_pp": None, "n": 568} for k in S.KS}
    out["by_k_utrb"] = byk
    c2 = J("results/PT_confirm2_analysis.json")
    out["sources"]["confirm2"] = {"file": "results/PT_confirm2_analysis.json", "sha256": sha("results/PT_confirm2_analysis.json")}
    cmap = {"1.5B base": "qwen15_base", "1.5B SFT": "sft_orig", "1.5B hard-negative SFT": "sft_hn", "1.5B GRPO (from base)": "grpo_orig",
            "1.5B GRPO-uniform (from HN-SFT)": "grpo_uni", "7B": "qwen7b_base", "Kimi K3.1": "kimi_k31"}
    out["by_k_confirm2"] = {lab: {str(k): c2["joint"][m][f"k{k}"] for k in S.KS} for lab, m in cmap.items()}
    out["confirm2_denominators"] = c2["denominators"]

    # ---- F7: UTRB-v1 vs confirm2 for every method present in both (copied, joint / NO_CALL / forced)
    uj, uf = J("results/UTRB_comparison.json")["joint"], J("results/UTRB_comparison.json")["forced"]
    out["sources"]["utrb_comparison"] = {"file": "results/UTRB_comparison.json", "sha256": sha("results/UTRB_comparison.json")}
    gen = {}
    for m in c2["joint"]:
        if m in uj:
            gen[m] = {"utrb": {"joint": uj[m]["overall"], "nocall": uj[m]["no_call"], "correct_tool": uj[m]["correct_tool"],
                               "forced": (uf.get(m) or {}).get("forced_choice")},
                      "confirm2": {"joint": c2["joint"][m]["overall"], "nocall": c2["joint"][m]["no_call"], "correct_tool": c2["joint"][m]["correct_tool"],
                                   "forced": (c2["forced"].get(m) or {}).get("forced_choice")}}
    out["utrb_vs_confirm2"] = gen
    out["confirm2_primary"] = c2["primary"]

    # ---- F3: SFT vs GRPO training cost and dev curves (Paper-1 split; copied)
    rc = J("results/PT_replication_comparison.json")
    out["sources"]["replication"] = {"file": "results/PT_replication_comparison.json", "sha256": sha("results/PT_replication_comparison.json")}
    dc_path = ROOT / "results/pt_runs/r1/dev_curves.json"
    if dc_path.exists():
        dc = json.loads(dc_path.read_text())
        out["dev_curves"] = {"base_joint": dc["base"]["Qwen base"]["joint"],
                             "curves": {k: [{"step": p["step"], "gpu_h": p["gpu_h"], "joint": p["joint"]} for p in v] for k, v in dc["curves"].items()}}
        out["sources"]["dev_curves"] = {"file": "results/pt_runs/r1/dev_curves.json (gitignored aggregate)", "sha256": hashlib.sha256(dc_path.read_bytes()).hexdigest()}
    out["confirm_split"] = {"comparisons": rc["splits"]["confirm"]["comparisons"], "aggregate": rc["splits"]["confirm"]["aggregate"],
                            "n_items": rc["splits"]["confirm"]["n_items"], "n_primary": rc["splits"]["confirm"]["n_primary"]}
    tc = rc["training_compute"]
    out["training_compute"] = {"sft": {k: {"gpu_h": round(v["train_s"] / 3600, 3), "steps": v["steps"], "examples": v["examples"], "tokens": v["tokens_processed"]} for k, v in tc["sft"].items()},
                               "grpo": {k: {"gpu_h": round(v["train_s"] / 3600, 3), "steps": v["steps"], "rollouts": v["rollouts"], "s_per_step": v["s_per_step"]} for k, v in tc["grpo"].items()}}

    # ---- F5: matched call rate (registered or diagnostic analyses; copied)
    s2, s3, n7 = J("results/S2_analysis.json"), J("results/S3_analysis.json"), J("results/PT_N7B_analysis.json")
    mcr = [{"study": "agent prompt, 1.5B base", "arm": "P4 (= P1)", **s2["matched_call_rate_base"]["P4_minus_P0_matched"]}]
    for a, v in s3["matched_call_rate_q7"].items():
        mcr.append({"study": "agent prompt transferred to 7B", "arm": a, **v["arm_minus_P0_matched"]})
    for a, v in s4a["matched_call_rate"].items():
        mcr.append({"study": "7B-specific agent prompt", "arm": a, **v["arm_minus_P0_matched"]})
    up = n7["matched_call_rate"]["upward_S-HN_to_S-conv_rate"]
    mcr.append({"study": "post-training (diagnostic)", "arm": "hard-negative SFT thresholded to SFT's call rate",
                "diff_pp": round(100 * up["delta_joint"][0], 2), "ci95_pp": [round(100 * x, 2) for x in up["delta_joint"][1]]})
    dn = n7["matched_call_rate"]["downward_S-conv_to_S-HN_rate"]
    mcr.append({"study": "post-training (diagnostic)", "arm": "SFT thresholded to hard-negative SFT's call rate (vs HN-SFT)",
                "diff_pp": round(100 * dn["delta_joint"][0], 2), "ci95_pp": [round(100 * x, 2) for x in dn["delta_joint"][1]]})
    out["matched_call_rate"] = mcr

    # ---- call-score AUROC: prompts vs post-training (UTRB-v1)
    au = {"prompts_1.5B_base": {k.split(":")[0]: v for k, v in s2["auroc_call_score"].items() if k.endswith(":base")},
          "prompts_1.5B_sft": {k.split(":")[0]: v for k, v in s2["auroc_call_score"].items() if k.endswith(":sft")},
          "prompts_7B_top20": {k.split(":")[0]: v for k, v in s3["auroc_call_score"].items() if k.endswith(":q7")},
          "prompts_7B_exact": s4a["auroc_exact"],
          "post_training_top20": {m: uj[m].get("call_auroc_s1") for m in ("qwen15_base", "sft_orig", "sft_hn", "grpo_orig", "grpo_uni", "grpo_anc", "sft_then_grpo", "qwen7b_base")},
          "post_training_confirm2": {m: c2["joint"][m].get("call_auroc_s1") for m in ("qwen15_base", "sft_orig", "sft_hn", "grpo_orig", "grpo_uni", "grpo_anc", "sft_then_grpo", "qwen7b_base")},
          "top20_truncated_share_7B": s3.get("p_nc_truncated_share"), "exact_vs_top20_P0_7B": {"exact": s4a["auroc_exact"]["P0"], "top20": s4a["auroc_top20_P0"]}}
    out["auroc"] = au

    # ---- F8: efficiency (UTRB-v1; copied; estimates)
    ef = J("results/UTRB_efficiency.json")
    out["sources"]["efficiency"] = {"file": "results/UTRB_efficiency.json", "sha256": sha("results/UTRB_efficiency.json")}
    out["efficiency"] = {"assumptions": ef["assumptions"],
                         "methods": {m: {"latency_p50_s": (v.get("latency_s") or {}).get("p50"), "cost_per_1k_usd_est": v.get("cost_per_1k_usd_est"),
                                         "environment": v.get("environment"), "training_gpu_hours": v.get("training_gpu_hours"),
                                         "prompt_tokens_mean": v.get("prompt_tokens_mean"), "utrb_joint": uj[m]["overall"] if m in uj else None}
                                     for m, v in ef["methods"].items()}}
    # S4 at concurrency 1 (same shared service, distinct prompts)
    out["s4_latency_probe"] = s4a["latency_probe"]

    # ---- registered contrasts S1-S4 (copied)
    s1 = J("results/S1_analysis.json")
    out["registered"] = {
        "S1": {k: {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"]} for k, v in s1["contrasts"].items()},
        "S2": {k: {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"], "p_holm": v.get("p_holm")} for k, v in s2["contrasts"].items()},
        "S3": {k: {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"], "p_holm": v.get("p_holm")} for k, v in s3["contrasts"].items()},
        "S4": {k: {"diff_pp": v["diff_pp"], "ci95_pp": v["ci95_pp"], "p_holm": v.get("p_holm")} for k, v in s4a["contrasts"].items()},
        "outcomes": {"S1": "NO-GO", "S2": s2.get("registered_decision"), "S3": s3.get("registered_outcome"), "S4": s4a.get("outcome") or s4a.get("registered_outcome")}}
    for f in ("results/S1_analysis.json", "results/S2_analysis.json", "results/S3_analysis.json", "results/S4_analysis.json", "results/S4_unified.json", "results/PT_N7B_analysis.json"):
        out["sources"][f] = sha(f)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    for v in out["input_side_variants"]:
        print(f"{v['layer'][:28]:28s} {v['model']:9s} {v['variant'][:30]:30s} {v['joint']['diff_pp']:+6.2f} {v['joint']['ci95_pp']} fx/br {v['fixed']}/{v['broken']}")
    for v in out["post_training_contrasts"]:
        print(f"{v['label'][:45]:45s} {v['joint']['diff_pp']:+6.2f} {v['joint']['ci95_pp']} forced {v.get('forced', {}).get('diff_pp')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
