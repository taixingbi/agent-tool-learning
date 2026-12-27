"""S2 pilot (D-099): registered analysis (CPU). Written and hashed in results/S2B_freeze.json BEFORE any S2 output.

  .venv/bin/python paper1-post-training/skills/s2_analyze.py   -> results/S2_analysis.json

Cells (UTRB-v1, identical 2,840 items, joint + forced, one window): {P0, P1, P2, P3, P4, P4flat} x {base, SFT}.
Holm over 7 contrasts; primary C1 = P4 - P0 (base, joint). Decision vs propensity: (a) AUROC of the first-token call
score S1 = log P(call) - log P(NO_CALL) on tool vs NO_CALL items, P4 - P0 (request-clustered bootstrap); (b) matched
call rate: tau fitted on P0's V2g rows (base) so that P0's V2g call rate equals P4's V2g greedy call rate; P0 on
UTRB-v1 then calls iff S1 >= tau, with the forced-choice tool; compared with P4 greedy. Never reads confirm2 / confirm3.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402

ROOT = S.ROOT
RUNS = ROOT / "results/pt_runs/s2"
PROMPTS = ROOT / "paper1-post-training/skills/prompts"
OK = ("correct_tool", "correct_no_call")
ARMS = ("P0", "P1", "P2", "P3", "P4", "P4flat")
MODELS = {"base": "n7sft", "sft": "sftconv"}
CONTRASTS = [("C1_PRIMARY_P4_vs_P0_base", ("P4", "base"), ("P0", "base")), ("C2_P1_vs_P0_base", ("P1", "base"), ("P0", "base")),
             ("C3_P2_vs_P0_base", ("P2", "base"), ("P0", "base")), ("C4_P3_vs_P0_base", ("P3", "base"), ("P0", "base")),
             ("C5_P4_vs_P2_base", ("P4", "base"), ("P2", "base")), ("C6_P4_vs_P4flat_base", ("P4", "base"), ("P4flat", "base")),
             ("C7_P4_vs_P0_sft", ("P4", "sft"), ("P0", "sft"))]
EXTRA = [("D1_P3_vs_P2_base", ("P3", "base"), ("P2", "base")), ("D2_P4_vs_P3_base", ("P4", "base"), ("P3", "base")),
         ("D3_P4_vs_P1_base", ("P4", "base"), ("P1", "base")), ("D4_P4base_vs_P0sft", ("P4", "base"), ("P0", "sft")),
         ("D5_P0sft_vs_P0base", ("P0", "sft"), ("P0", "base"))] + \
        [(f"D_sft_{a}_vs_P0", (a, "sft"), ("P0", "sft")) for a in ("P1", "P2", "P3", "P4flat")]


def s1(r):
    pc, pn = r.get("p_call"), r.get("p_nc")
    if pc is None or pn is None:
        return None
    return math.log(max(pc, 1e-12)) - math.log(max(pn, 1e-12))


def sv(r):
    x = s1(r)
    return -1e9 if x is None else x


def path(arm, model):
    return RUNS / "sealed" / f"s2{arm}.{MODELS[model]}.R_name.eval.jsonl"


def auroc_vec(scores, labels):
    """AUROC (tool items positive) via ranks; ties averaged"""
    order = np.argsort(scores, kind="mergesort")
    s = scores[order]
    ranks = np.empty(len(s))
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[i:j + 1] = (i + j) / 2 + 1
        i = j + 1
    r = np.empty(len(s))
    r[order] = ranks
    pos = labels == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return float((r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def called(r):
    return r["outcome"] != "invalid_output" and r["pred"] != "NO_CALL"


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    pids = {i: items[i]["provenance"]["pid"] for i in ids}
    bt = A1.Boot(pids)
    rows, missing = {}, []
    for a in ARMS:
        for m in MODELS:
            p = path(a, m)
            if p.exists():
                rows[(a, m)] = {r["id"]: r for r in S.rows(p)}
                assert set(rows[(a, m)]) == set(items), (a, m)
            else:
                missing.append(f"{a}:{m}")
    out = {"decision": "D-099", "status": "screening on UTRB-v1 (development-era); NOT confirmation", "missing_cells": missing,
           "system_sha256": {f"{a}:{m}": next(iter(rows[(a, m)].values())).get("system_sha256") for (a, m) in rows}}
    out["metrics"] = {f"{a}:{m}": A1.metrics(rows[(a, m)], ids, items, bt) for (a, m) in rows}
    for (a, m) in rows:
        out["metrics"][f"{a}:{m}"]["by_k"] = {k: bt.mean(lambda i, a=a, m=m: float(rows[(a, m)][i]["outcome"] in OK), [i for i in ids if items[i]["k"] == k])["pp"] for k in S.KS}
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    J = lambda c: (lambda i: float(rows[c][i]["outcome"] in OK))  # noqa: E731
    res, ps = {}, []
    for cid, a, b in CONTRASTS:
        if a in rows and b in rows:
            d = bt.diff(J(a), J(b), ids)
            d["nocall_acc"] = bt.diff(J(a), J(b), nc)
            d["correct_tool"] = bt.diff(J(a), J(b), tool)
            d["forced_choice"] = bt.diff(lambda i: float(rows[a][i].get("forced") in items[i]["gold"]), lambda i: float(rows[b][i].get("forced") in items[i]["gold"]), tool)
            d["missed_call"] = bt.diff(lambda i: float(rows[a][i]["outcome"] == "missed_call"), lambda i: float(rows[b][i]["outcome"] == "missed_call"), tool)
            d["unnecessary_call"] = bt.diff(lambda i: float(rows[a][i]["outcome"] == "unnecessary_call"), lambda i: float(rows[b][i]["outcome"] == "unnecessary_call"), nc)
            d["invalid"] = bt.diff(lambda i: float(rows[a][i]["outcome"] == "invalid_output"), lambda i: float(rows[b][i]["outcome"] == "invalid_output"), ids)
            d["by_k"] = {k: bt.diff(J(a), J(b), [i for i in ids if items[i]["k"] == k])["diff_pp"] for k in S.KS}
            fx = sum(rows[a][i]["outcome"] in OK and rows[b][i]["outcome"] not in OK for i in ids)
            br = sum(rows[a][i]["outcome"] not in OK and rows[b][i]["outcome"] in OK for i in ids)
            d["fixed"], d["broken"] = fx, br
            d["negative_flip_rate"] = round(br / max(1, sum(rows[b][i]["outcome"] in OK for i in ids)), 4)
            res[cid] = d
            ps.append((cid, d["p_boot"]))
    for (cid, _), pa in zip(ps, A1.holm([p for _, p in ps])):
        res[cid]["p_holm"] = round(pa, 5)
    out["contrasts"] = res
    out["descriptive"] = {cid: bt.diff(J(a), J(b), ids) for cid, a, b in EXTRA if a in rows and b in rows}
    if all(c in rows for c in (("P0", "base"), ("P0", "sft"))):
        out["recovered_fraction_of_sft_gain"] = {a: bt.ratio(J((a, "base")), J(("P0", "base")), J(("P0", "sft")), J(("P0", "base")), ids)
                                                 for a in ARMS[1:] if (a, "base") in rows}
    # ---------------------------------------------- decision vs propensity
    lab = np.array([1 if items[i]["label"] == "tool" else 0 for i in ids])
    keys = bt.keys
    k2i = {k: n for n, k in enumerate(keys)}
    item_cl = np.array([k2i[pids[i]] for i in ids])
    members = [np.flatnonzero(item_cl == c) for c in range(len(keys))]
    auc = {}
    for (a, m) in rows:
        sc = np.array([sv(rows[(a, m)][i]) for i in ids])
        auc[f"{a}:{m}"] = round(auroc_vec(sc, lab), 4)
    out["auroc_call_score"] = auc
    dp = {}
    rng_idx = bt.idx[:1000]           # 1,000 request-level resamples for the AUROC difference (rank computation is O(n log n))
    for m in MODELS:
        if ("P4", m) in rows and ("P0", m) in rows:
            sa = np.array([sv(rows[("P4", m)][i]) for i in ids])
            sb = np.array([sv(rows[("P0", m)][i]) for i in ids])
            ds = []
            for res_ in rng_idx:
                ix = np.concatenate([members[c] for c in res_])
                if lab[ix].min() == lab[ix].max():
                    continue
                ds.append(auroc_vec(sa[ix], lab[ix]) - auroc_vec(sb[ix], lab[ix]))
            dp[m] = {"auroc_P4": auc[f"P4:{m}"], "auroc_P0": auc[f"P0:{m}"], "diff": round(auc[f"P4:{m}"] - auc[f"P0:{m}"], 4),
                     "ci95": [round(float(np.quantile(ds, .025)), 4), round(float(np.quantile(ds, .975)), 4)], "resamples": len(ds)}
    out["auroc_diff_P4_vs_P0"] = dp
    # matched call rate (base): tau on P0's V2g rows to match P4's V2g greedy call rate
    vg = {e["id"]: e for e in S.rows(S.PT / "s2/V2g.jsonl")}
    p0v = RUNS / "s2P0g.n7sft.R_name.s1_val.jsonl"
    vers = json.load(open(PROMPTS / "P4_versions.json")) if (PROMPTS / "P4_versions.json").exists() else None
    if p0v.exists() and vers and ("P0", "base") in rows and ("P4", "base") in rows:
        acc_v = vers["final"]["version"]
        tag = "s2p4v0g" if acc_v in (None, "v0 (=P1)") else next(f"s2p4r{r['round']}{r['accepted']['module']}g" for r in vers["rounds"] if r.get("accepted") and r["accepted"]["version"] == acc_v)
        p4v = S.rows(RUNS / f"{tag}.n7sft.R_name.s1_val.jsonl")
        target = float(np.mean([called(r) for r in p4v]))
        p0rows = S.rows(p0v)
        sc = np.sort([s1(r) for r in p0rows if s1(r) is not None])
        tau = float(np.quantile(sc, 1 - target)) if 0 < target < 1 else (-1e9 if target >= 1 else 1e9)
        cal = {}
        for i in ids:
            r = rows[("P0", "base")][i]
            x = s1(r)
            if x is not None and x >= tau:
                cal[i] = float(items[i]["label"] == "tool" and r.get("forced") in items[i]["gold"])
            else:
                cal[i] = float(items[i]["label"] == "no_call")
        d = bt.diff(J(("P4", "base")), lambda i: cal[i], ids)
        out["matched_call_rate_base"] = {"P4_V2g_call_rate": round(target, 4), "tau": round(tau, 4), "P4_version": acc_v,
                                         "P0_matched_V2g_call_rate": round(float(np.mean([s1(r) is not None and s1(r) >= tau for r in p0rows])), 4),
                                         "P0_matched_utrb_joint": round(100 * float(np.mean(list(cal.values()))), 2),
                                         "P0_matched_utrb_call_rate": round(float(np.mean([s1(rows[('P0', 'base')][i]) is not None and s1(rows[('P0', 'base')][i]) >= tau for i in ids])), 4),
                                         "P4_minus_P0_matched": d}
    # ---------------------------------------------- interference and error attribution (base and SFT)
    att = {}
    for m in MODELS:
        if ("P0", m) not in rows or ("P4", m) not in rows:
            continue
        t = collections.defaultdict(collections.Counter)
        for i in ids:
            o0, o4 = rows[("P0", m)][i]["outcome"], rows[("P4", m)][i]["outcome"]
            t[o0][o4] += 1
        att[m] = {k: dict(v) for k, v in t.items()}
    out["transition_matrix_P0_to_P4"] = att
    if all(c in rows for c in (("P0", "base"), ("P4", "base"), ("P0", "sft"))):
        ea = collections.defaultdict(collections.Counter)
        for i in ids:
            o = rows[("P0", "base")][i]["outcome"]
            if o in OK:
                continue
            s_, f_ = rows[("P4", "base")][i]["outcome"] in OK, rows[("P0", "sft")][i]["outcome"] in OK
            ea[o]["both" if s_ and f_ else "prompt_only" if s_ else "sft_only" if f_ else "neither"] += 1
        out["error_attribution_base_P0_errors"] = {k: dict(v) for k, v in ea.items()}
    # ---------------------------------------------- registered criteria
    if "C1_PRIMARY_P4_vs_P0_base" in res:
        c1, c5 = res["C1_PRIMARY_P4_vs_P0_base"], res.get("C5_P4_vs_P2_base")
        mc = out.get("matched_call_rate_base", {}).get("P4_minus_P0_matched")
        ad = dp.get("base")
        crit = {"1_C1_ge_3pp_ci_gt_0": c1["diff_pp"] >= 3.0 and c1["ci95_pp"][0] > 0,
                "2_P4_beats_P2": bool(c5 and c5["ci95_pp"][0] > 0),
                "3_better_decisions_matched_or_auroc": bool((mc and mc["ci95_pp"][0] > 0) or (ad and ad["ci95"][0] > 0)),
                "4_nocall_ge_5_missed_le_3_tool_ge_minus2": c1["nocall_acc"]["diff_pp"] >= 5.0 and c1["missed_call"]["diff_pp"] <= 3.0 and c1["correct_tool"]["ci95_pp"][0] > -2.0,
                "5_invalid_le_1": c1["invalid"]["diff_pp"] <= 1.0}
        crit = {k: bool(v) for k, v in crit.items()}
        out["screening_criteria"] = crit
        if all(crit.values()):
            dec = "GO"
        elif c1["ci95_pp"][1] < 3.0 and not (c5 and c5["ci95_pp"][0] > 0):
            dec = "NO-GO"
        elif c1["ci95_pp"][0] > 0:
            dec = "CONDITIONAL GO"
        else:
            dec = "INCONCLUSIVE"
        out["registered_decision"] = dec
    (ROOT / "results/S2_analysis.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"missing": missing, "contrasts": {k: (v["diff_pp"], v["ci95_pp"]) for k, v in res.items()},
                      "auroc": dp, "matched": out.get("matched_call_rate_base", {}).get("P4_minus_P0_matched"),
                      "criteria": out.get("screening_criteria"), "decision": out.get("registered_decision")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
