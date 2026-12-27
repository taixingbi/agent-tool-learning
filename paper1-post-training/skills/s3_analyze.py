"""S3 (D-100): model capability and agent-side prompt optimization -- registered analysis (CPU).

Written and hashed in results/S3_freeze.json BEFORE any S3 7B output existed.

  .venv/bin/python paper1-post-training/skills/s3_analyze.py   -> results/S3_analysis.json

Cells (UTRB-v1, identical 2,840 items, joint + forced): the six frozen S2 prompts {P0, P1, P2, P3, P4, P4flat} on
  base  = Qwen2.5-1.5B-Instruct (S2 rows, reused, seal-verified),
  sft   = the S2 SFT LoRA (S2 rows, reused, seal-verified),
  q7    = Qwen2.5-7B-Instruct on the shared gpu-node-1 service (new, inference only).
P1 and P4 are byte-identical: their two cells measure serving noise, not two methods.

Holm over 9: C1 (primary) .. C6 on q7, and the model x prompt interactions I1 .. I3 (difference of paired differences,
request-clustered). Decision-vs-propensity on q7 (AUROC of S1; matched call rate with tau fitted on q7 P0's V2g rows).
Registered outcome mapping in decide(). Never reads confirm2 / confirm3.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402

ROOT = S.ROOT
RUNS2 = ROOT / "results/pt_runs/s2"
RUNS3 = ROOT / "results/pt_runs/s3"
OK = ("correct_tool", "correct_no_call")
ARMS = ("P0", "P1", "P2", "P3", "P4", "P4flat")
MODELS = {"base": (RUNS2, "s2", "n7sft"), "sft": (RUNS2, "s2", "sftconv"), "q7": (RUNS3, "s3", "Qwen2.5-7B-Instruct")}
MME_PP = 3.0                                     # minimum meaningful effect (joint, pp)
TOL = {"correct_tool_ci_lo": -2.0, "forced_choice": -2.0, "invalid": 1.0, "missed_call": 3.0}
CONTRASTS = [("C1_PRIMARY_P4_vs_P0_q7", ("P4", "q7"), ("P0", "q7")), ("C2_P1_vs_P0_q7", ("P1", "q7"), ("P0", "q7")),
             ("C3_P2_vs_P0_q7", ("P2", "q7"), ("P0", "q7")), ("C4_P3_vs_P0_q7", ("P3", "q7"), ("P0", "q7")),
             ("C5_P4_vs_P2_q7", ("P4", "q7"), ("P2", "q7")), ("C6_P4_vs_P4flat_q7", ("P4", "q7"), ("P4flat", "q7"))]
INTERACTIONS = [("I1_P4mP0_q7_vs_base", "P4", "q7", "base"), ("I2_P2mP0_q7_vs_base", "P2", "q7", "base"),
                ("I3_P4mP0_q7_vs_sft", "P4", "q7", "sft")]
HIST_7B = ROOT / "results/pt_runs/utrb7b/sealed/utrb7b.Qwen2.5-7B-Instruct.R_name.eval.jsonl"   # 2026-12-26, R_name = P0


def path(arm, m):
    d, pre, name = MODELS[m]
    return d / "sealed" / f"{pre}{arm}.{name}.R_name.eval.jsonl"


def v2g_path(arm):
    return RUNS3 / f"s3{arm}g.Qwen2.5-7B-Instruct.R_name.s1_val.jsonl"


def s1(r):
    pc, pn = r.get("p_call"), r.get("p_nc")
    if pc is None or pn is None:
        return None
    return math.log(max(pc, 1e-12)) - math.log(max(pn, 1e-12))


def sv(r):
    x = s1(r)
    return -1e9 if x is None else x


def called(r):
    return r["outcome"] != "invalid_output" and r["pred"] != "NO_CALL"


def sealed_ok(p):
    """sha256 of a sealed row file equals the hash recorded at collection"""
    reg = json.loads((p.parent / "SEALED.json").read_text())
    return reg.get(p.name, {}).get("sha256") == hashlib.sha256(p.read_bytes()).hexdigest()


def decide(c1, c5, i1, mc, ad):
    """registered outcome mapping (S3_model_capability_preregistration.md section 6)"""
    tol = (c1["correct_tool"]["ci95_pp"][0] > TOL["correct_tool_ci_lo"] and c1["forced_choice"]["diff_pp"] >= TOL["forced_choice"]
           and c1["invalid"]["diff_pp"] <= TOL["invalid"] and c1["missed_call"]["diff_pp"] <= TOL["missed_call"])
    better = bool((mc and mc["ci95_pp"][0] > 0) or (ad and ad["ci95"][0] > 0))
    crit = {"1_C1_ge_MME_ci_gt_0_holm": c1["diff_pp"] >= MME_PP and c1["ci95_pp"][0] > 0 and c1.get("p_holm", 1) < 0.05,
            "2_P4_beats_P2": bool(c5 and c5["ci95_pp"][0] > 0),
            "3_better_decisions_matched_or_auroc": better, "4_regression_tolerances": bool(tol),
            "5_C1_ci_upper_lt_MME": c1["ci95_pp"][1] < MME_PP, "6_I1_ci_gt_0_less_harm_on_7b": bool(i1 and i1["ci95_pp"][0] > 0)}
    crit = {k: bool(v) for k, v in crit.items()}
    if all(crit[k] for k in ("1_C1_ge_MME_ci_gt_0_holm", "2_P4_beats_P2", "3_better_decisions_matched_or_auroc", "4_regression_tolerances")):
        out = "A"
    elif crit["5_C1_ci_upper_lt_MME"]:
        out = "B" if crit["6_I1_ci_gt_0_less_harm_on_7b"] else "C"
    else:
        out = "INCONCLUSIVE"
    return crit, out


def components(bt, a, b, ids, items, tool, nc, J, R):
    """paired difference a - b with its NO_CALL / tool / forced / error components; a, b are per-item value functions
    built from the cell rows (J for joint; R(c) gives a cell's rows)"""
    ra, rb = R(a), R(b)
    d = bt.diff(J(a), J(b), ids)
    d["nocall_acc"] = bt.diff(J(a), J(b), nc)
    d["correct_tool"] = bt.diff(J(a), J(b), tool)
    d["forced_choice"] = bt.diff(lambda i: float(ra[i].get("forced") in items[i]["gold"]), lambda i: float(rb[i].get("forced") in items[i]["gold"]), tool)
    d["missed_call"] = bt.diff(lambda i: float(ra[i]["outcome"] == "missed_call"), lambda i: float(rb[i]["outcome"] == "missed_call"), tool)
    d["unnecessary_call"] = bt.diff(lambda i: float(ra[i]["outcome"] == "unnecessary_call"), lambda i: float(rb[i]["outcome"] == "unnecessary_call"), nc)
    d["wrong_tool"] = bt.diff(lambda i: float(ra[i]["outcome"] == "wrong_tool"), lambda i: float(rb[i]["outcome"] == "wrong_tool"), tool)
    d["invalid"] = bt.diff(lambda i: float(ra[i]["outcome"] == "invalid_output"), lambda i: float(rb[i]["outcome"] == "invalid_output"), ids)
    d["call_rate_all"] = bt.diff(lambda i: float(called(ra[i])), lambda i: float(called(rb[i])), ids)
    d["by_k"] = {k: bt.diff(J(a), J(b), [i for i in ids if items[i]["k"] == k])["diff_pp"] for k in S.KS}
    d["fixed"] = sum(ra[i]["outcome"] in OK and rb[i]["outcome"] not in OK for i in ids)
    d["broken"] = sum(ra[i]["outcome"] not in OK and rb[i]["outcome"] in OK for i in ids)
    d["negative_flip_rate"] = round(d["broken"] / max(1, sum(rb[i]["outcome"] in OK for i in ids)), 4)
    return d


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ann = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))["annotations"]
    ids = sorted(items)
    pids = {i: items[i]["provenance"]["pid"] for i in ids}
    bt = A1.Boot(pids)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    rows, missing, seals = {}, [], {}
    for a in ARMS:
        for m in MODELS:
            p = path(a, m)
            if p.exists():
                rows[(a, m)] = {r["id"]: r for r in S.rows(p)}
                assert set(rows[(a, m)]) == set(items), (a, m)
                seals[f"{a}:{m}"] = {"file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), "sha256": S.sha(p), "seal_verified": sealed_ok(p)}
            else:
                missing.append(f"{a}:{m}")
    out = {"decision": "D-100", "status": "screening on UTRB-v1 (development-era); NOT confirmation", "missing_cells": missing, "row_files": seals,
           "system_sha256": {f"{a}:{m}": next(iter(rows[(a, m)].values())).get("system_sha256") for (a, m) in rows}}
    J = lambda c: (lambda i: float(rows[c][i]["outcome"] in OK))  # noqa: E731
    R = lambda c: rows[c]  # noqa: E731
    # ---------------------------------------------- 1. cells (absolute) and 2. improvement relative to each model's P0
    out["metrics"] = {f"{a}:{m}": A1.metrics(rows[(a, m)], ids, items, bt) for (a, m) in rows}
    out["relative_to_own_P0"] = {f"{a}:{m}": components(bt, (a, m), ("P0", m), ids, items, tool, nc, J, R)
                                 for (a, m) in rows if a != "P0" and ("P0", m) in rows}
    # ---------------------------------------------- registered contrasts (Holm over 9)
    res, ps = {}, []
    for cid, a, b in CONTRASTS:
        if a in rows and b in rows:
            res[cid] = components(bt, a, b, ids, items, tool, nc, J, R)
            ps.append((cid, res[cid]["p_boot"]))
    for cid, arm, m1, m2 in INTERACTIONS:
        cs = [(arm, m1), ("P0", m1), (arm, m2), ("P0", m2)]
        if all(c in rows for c in cs):
            r1, r0, s1_, s0 = (rows[c] for c in cs)

            def dd(f, sub):
                return bt.diff(lambda i: f(r1[i], i) - f(r0[i], i), lambda i: f(s1_[i], i) - f(s0[i], i), sub)
            jo = lambda r, i: float(r["outcome"] in OK)  # noqa: E731
            d = dd(jo, ids)
            d["nocall_acc"] = dd(jo, nc)
            d["correct_tool"] = dd(jo, tool)
            d["forced_choice"] = dd(lambda r, i: float(r.get("forced") in items[i]["gold"]), tool)
            d["by_k"] = {k: dd(jo, [i for i in ids if items[i]["k"] == k])["diff_pp"] for k in S.KS}
            res[cid] = d
            ps.append((cid, d["p_boot"]))
    for (cid, _), pa in zip(ps, A1.holm([p for _, p in ps])):
        res[cid]["p_holm"] = round(pa, 5)
    out["contrasts"] = res
    # all-arm interactions (descriptive)
    out["interaction_all_arms"] = {}
    for arm in ARMS[1:]:
        for m2 in ("base", "sft"):
            cs = [(arm, "q7"), ("P0", "q7"), (arm, m2), ("P0", m2)]
            if all(c in rows for c in cs):
                r1, r0, s1_, s0 = (rows[c] for c in cs)
                out["interaction_all_arms"][f"{arm}:q7_vs_{m2}"] = bt.diff(
                    lambda i: float(r1[i]["outcome"] in OK) - float(r0[i]["outcome"] in OK),
                    lambda i: float(s1_[i]["outcome"] in OK) - float(s0[i]["outcome"] in OK), ids)
    # ---------------------------------------------- serving noise
    noise = {}
    if ("P1", "q7") in rows and ("P4", "q7") in rows:
        a, b = rows[("P4", "q7")], rows[("P1", "q7")]
        noise["P4_vs_P1_q7_same_prompt"] = dict(bt.diff(J(("P4", "q7")), J(("P1", "q7")), ids),
                                                pred_disagreements=sum(a[i]["pred"] != b[i]["pred"] for i in ids),
                                                forced_disagreements=sum(a[i].get("forced") != b[i].get("forced") for i in ids))
    for m in ("base", "sft"):
        if ("P1", m) in rows and ("P4", m) in rows:
            noise[f"P4_vs_P1_{m}_same_prompt"] = bt.diff(J(("P4", m)), J(("P1", m)), ids)
    if HIST_7B.exists() and ("P0", "q7") in rows:
        h = {r["id"]: r for r in S.rows(HIST_7B) if r["id"] in items}
        cur = rows[("P0", "q7")]
        noise["P0_q7_vs_2026-12-26_run"] = dict(bt.diff(J(("P0", "q7")), lambda i: float(h[i]["outcome"] in OK), ids),
                                                pred_disagreements=sum(cur[i]["pred"] != h[i]["pred"] for i in ids),
                                                forced_disagreements=sum(cur[i].get("forced") != h[i].get("forced") for i in ids),
                                                hist_sha256=S.sha(HIST_7B))
    out["serving_noise"] = noise
    # ---------------------------------------------- H2 decision vs propensity
    lab = np.array([1 if items[i]["label"] == "tool" else 0 for i in ids])
    keys = bt.keys
    k2i = {k: n for n, k in enumerate(keys)}
    item_cl = np.array([k2i[pids[i]] for i in ids])
    members = [np.flatnonzero(item_cl == c) for c in range(len(keys))]
    out["auroc_call_score"] = {f"{a}:{m}": round(A1_auroc(np.array([sv(rows[(a, m)][i]) for i in ids]), lab), 4) for (a, m) in rows}
    out["p_nc_truncated_share"] = {f"{a}:{m}": round(float(np.mean([rows[(a, m)][i].get("p_nc") == 0 for i in ids])), 4) for (a, m) in rows}
    dp = {}
    for arm in ("P4", "P2", "P3", "P4flat"):
        if (arm, "q7") in rows and ("P0", "q7") in rows:
            sa = np.array([sv(rows[(arm, "q7")][i]) for i in ids])
            sb = np.array([sv(rows[("P0", "q7")][i]) for i in ids])
            ds = []
            for res_ in bt.idx[:1000]:
                ix = np.concatenate([members[c] for c in res_])
                ds.append(A1_auroc(sa[ix], lab[ix]) - A1_auroc(sb[ix], lab[ix]))
            dp[arm] = {"diff": round(A1_auroc(sa, lab) - A1_auroc(sb, lab), 4),
                       "ci95": [round(float(np.quantile(ds, .025)), 4), round(float(np.quantile(ds, .975)), 4)], "resamples": len(ds)}
    out["auroc_diff_vs_P0_q7"] = dp
    mcr = {}
    p0v = v2g_path("P0")
    if p0v.exists() and ("P0", "q7") in rows:
        p0rows = S.rows(p0v)
        sc = np.sort([s1(r) for r in p0rows if s1(r) is not None])
        for arm in ("P4", "P2", "P3", "P4flat"):
            if not v2g_path(arm).exists() or (arm, "q7") not in rows:
                continue
            target = float(np.mean([called(r) for r in S.rows(v2g_path(arm))]))
            tau = float(np.quantile(sc, 1 - target)) if 0 < target < 1 else (-1e9 if target >= 1 else 1e9)
            cal = {}
            for i in ids:
                r = rows[("P0", "q7")][i]
                x = s1(r)
                cal[i] = float(items[i]["label"] == "tool" and r.get("forced") in items[i]["gold"]) if (x is not None and x >= tau) else float(items[i]["label"] == "no_call")
            mcr[arm] = {"arm_V2g_call_rate": round(target, 4), "tau": round(tau, 4),
                        "P0_V2g_call_rate_at_tau": round(float(np.mean([s1(r) is not None and s1(r) >= tau for r in p0rows])), 4),
                        "P0_greedy_V2g_call_rate": round(float(np.mean([called(r) for r in p0rows])), 4),
                        "P0_matched_utrb_joint": round(100 * float(np.mean(list(cal.values()))), 2),
                        "arm_minus_P0_matched": bt.diff(J((arm, "q7")), lambda i, cal=cal: cal[i], ids)}
    out["matched_call_rate_q7"] = mcr
    # ---------------------------------------------- H3 tool discrimination by subgroup
    groups = {"track": {t: [i for i in ids if items[i]["track"] == t] for t in ("seen_tool", "unseen_tool", "unseen_family", "nocall")},
              "ambiguity": {"ambiguous": [i for i in ids if ann[i]["flag_ambiguous"]], "unambiguous": [i for i in ids if not ann[i]["flag_ambiguous"]]},
              "density": {"high_density": [i for i in ids if ann[i]["high_density"]], "other": [i for i in ids if not ann[i]["high_density"]]},
              "similar_distractor_tool_items": {"density70_gt0": [i for i in tool if (ann[i]["density70"] or 0) > 0],
                                                "density70_eq0": [i for i in tool if not ann[i]["density70"]]},
              "k": {str(k): [i for i in ids if items[i]["k"] == k] for k in S.KS}}
    sub = {}
    for gname, g in groups.items():
        for sname, sids in g.items():
            if not sids:
                continue
            tsub = [i for i in sids if items[i]["label"] == "tool"]
            e = {"items": len(sids), "tool_items": len(tsub)}
            for m in MODELS:
                for arm in ARMS:
                    if (arm, m) not in rows:
                        continue
                    c = rows[(arm, m)]
                    e[f"{arm}:{m}:joint"] = round(100 * float(np.mean([c[i]["outcome"] in OK for i in sids])), 2)
                    if tsub:
                        e[f"{arm}:{m}:forced"] = round(100 * float(np.mean([c[i].get("forced") in items[i]["gold"] for i in tsub])), 2)
                if ("P4", m) in rows and ("P0", m) in rows:
                    e[f"P4mP0:{m}:joint"] = bt.diff(J(("P4", m)), J(("P0", m)), sids)
                    if tsub:
                        e[f"P4mP0:{m}:forced"] = bt.diff(lambda i, m=m: float(rows[("P4", m)][i].get("forced") in items[i]["gold"]),
                                                          lambda i, m=m: float(rows[("P0", m)][i].get("forced") in items[i]["gold"]), tsub)
            sub[f"{gname}:{sname}"] = e
    out["subgroups"] = sub
    # ---------------------------------------------- error categories and attribution
    cats = {}
    for (a, m), c in rows.items():
        ct = collections.Counter()
        for i in ids:
            o = c[i]["outcome"]
            if o == "wrong_tool":
                o = "wrong_tool_similar_present" if (ann[i]["density70"] or 0) > 0 else "wrong_tool_no_similar"
            ct[o] += 1
        cats[f"{a}:{m}"] = dict(ct)
    out["error_categories"] = cats
    trans = {}
    for m in MODELS:
        if ("P0", m) in rows and ("P4", m) in rows:
            t = collections.defaultdict(collections.Counter)
            for i in ids:
                t[rows[("P0", m)][i]["outcome"]][rows[("P4", m)][i]["outcome"]] += 1
            trans[m] = {k: dict(v) for k, v in t.items()}
    out["transition_matrix_P0_to_P4"] = trans
    if all(c in rows for c in (("P0", "base"), ("P4", "base"), ("P0", "sft"), ("P0", "q7"), ("P4", "q7"))):
        ea = collections.defaultdict(collections.Counter)
        for i in ids:
            o = rows[("P0", "base")][i]["outcome"]
            if o in OK:
                continue
            f = (rows[("P4", "base")][i]["outcome"] in OK, rows[("P0", "sft")][i]["outcome"] in OK, rows[("P0", "q7")][i]["outcome"] in OK)
            ea[o]["prompt" * f[0] + "+sft" * f[1] + "+7b" * f[2] or "none"] += 1
        out["error_attribution_base_P0_errors"] = {k: dict(v) for k, v in ea.items()}
        e7 = collections.Counter()
        for i in ids:
            if rows[("P0", "q7")][i]["outcome"] not in OK:
                e7["fixed_by_P4_q7" if rows[("P4", "q7")][i]["outcome"] in OK else "not_fixed"] += 1
        out["q7_P0_errors_fixed_by_P4"] = dict(e7)
    # ---------------------------------------------- recovered fraction of the 1.5B -> 7B capability gap / SFT gain
    if all(c in rows for c in (("P0", "base"), ("P0", "q7"), ("P4", "base"))):
        out["capability_gap_q7_minus_base_P0"] = bt.diff(J(("P0", "q7")), J(("P0", "base")), ids)
        out["sft_gain_minus_q7_P0"] = bt.diff(J(("P0", "sft")), J(("P0", "q7")), ids) if ("P0", "sft") in rows else None
    # ---------------------------------------------- efficiency
    eff = {}
    for (a, m), c in rows.items():
        npr = [c[i].get("n_prompt") for i in ids if c[i].get("n_prompt") is not None]
        nout = [c[i].get("n_out") for i in ids if c[i].get("n_out") is not None]
        lat = [c[i].get("latency_a") for i in ids if c[i].get("latency_a") is not None]
        eff[f"{a}:{m}"] = {"prompt_tokens_mean": round(float(np.mean(npr)), 1), "output_tokens_mean": round(float(np.mean(nout)), 3),
                           "output_tokens_p95": float(np.quantile(nout, .95)), "latency_a_p50_s": round(float(np.quantile(lat, .5)), 4),
                           "latency_a_p95_s": round(float(np.quantile(lat, .95)), 4),
                           "invalid_pct": round(100 * float(np.mean([c[i]["outcome"] == "invalid_output" for i in ids])), 2),
                           "note": "latency under the cell's concurrency (q7: 8 workers on the shared service; 1.5B: window server, 48 workers)"}
    out["efficiency_cells"] = eff
    lp = RUNS3 / "latency_probe.jsonl"
    if lp.exists():
        lr = S.rows(lp)
        pr = {}
        for arm in ARMS:
            x = [r for r in lr if r["arm"] == arm and r.get("latency_s") is not None]
            if x:
                L = [r["latency_s"] for r in x]
                pr[arm] = {"n": len(x), "p50_s": round(float(np.quantile(L, .5)), 4), "p95_s": round(float(np.quantile(L, .95)), 4),
                           "mean_s": round(float(np.mean(L)), 4), "prompt_tokens_mean": round(float(np.mean([r["prompt_tokens"] for r in x])), 1),
                           "cached_tokens_mean": round(float(np.mean([r.get("cached_tokens") or 0 for r in x])), 1),
                           "uncached_tokens_mean": round(float(np.mean([r["prompt_tokens"] - (r.get("cached_tokens") or 0) for r in x])), 1),
                           "completion_tokens_mean": round(float(np.mean([r["completion_tokens"] for r in x])), 3)}
        if "P0" in pr:
            for arm in pr:
                pr[arm]["p50_vs_P0_pct"] = round(100 * (pr[arm]["p50_s"] / pr["P0"]["p50_s"] - 1), 1)
        out["latency_probe_q7_concurrency1"] = pr
    rm = RUNS3 / "run_meta.jsonl"
    if rm.exists():
        out["run_meta"] = S.rows(rm)
    # ---------------------------------------------- registered outcome
    if "C1_PRIMARY_P4_vs_P0_q7" in res:
        crit, dec = decide(res["C1_PRIMARY_P4_vs_P0_q7"], res.get("C5_P4_vs_P2_q7"), res.get("I1_P4mP0_q7_vs_base"),
                           mcr.get("P4", {}).get("arm_minus_P0_matched"), dp.get("P4"))
        out["criteria"], out["registered_outcome"] = crit, dec
    (ROOT / "results/S3_analysis.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"missing": missing, "contrasts": {k: (v["diff_pp"], v["ci95_pp"], v.get("p_holm")) for k, v in res.items()},
                      "auroc": dp, "matched": {k: v["arm_minus_P0_matched"]["diff_pp"] for k, v in mcr.items()}, "noise": noise,
                      "criteria": out.get("criteria"), "outcome": out.get("registered_outcome")}, indent=1, default=str))
    return 0


def A1_auroc(scores, labels):
    """AUROC (tool items positive) via ranks; ties averaged (same estimator as s2_analyze.auroc_vec)"""
    import s2_analyze as A2
    if labels.min() == labels.max():
        return float("nan")
    return A2.auroc_vec(scores, labels)


if __name__ == "__main__":
    sys.exit(main())
