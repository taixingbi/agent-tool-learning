"""S4-D (D-101): registered screening analysis on UTRB-v1 (CPU).

  .venv/bin/python paper1-post-training/skills/s4_analyze.py   -> results/S4_analysis.json

Written and hashed in results/S4_freeze.json before any S4 candidate prompt or S4 output existed.
Arms (Qwen2.5-7B, identical 2,840 items): P0, P0-Cal (derived), P3T (S2 P3 transferred), Q1, Q2, Q3, QC.
Call score: S* = log(1 - P(NO)) - log P(NO), with P(NO) EXACT from prompt log-probs (request C); the S1-style top-20 score is
reported for P0 only, to show the S3 limitation. P0-Cal: on UTRB-v1, P0 calls iff S* >= tau_cal (then its forced-choice
tool), else NO_CALL; tau_cal maximizes P0's joint accuracy on the authorized development data O2m + V2g.
Holm over 8; primary C1 = Q3 - P0; critical C2 = Q3 - P0-Cal, C3 = Q3 - QC. Outcome mapping in decide().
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
import s2_analyze as A2  # noqa: E402
import s3_analyze as A3  # noqa: E402
import s4_common as K  # noqa: E402

ROOT = S.ROOT
SEALED = K.RUNS / "sealed"
VAL = K.RUNS / "val"
OK = K.OK
ARMS = ("P0", "P0Cal", "P3T", "Q1", "Q2", "Q3", "QC")
MME_PP = 3.0
TOL_PP = 2.0                                  # protected metrics: NO_CALL, correct tool, forced choice (drop), missed call (rise)
CONTRASTS = [("C1_PRIMARY_Q3_vs_P0", "Q3", "P0"), ("C2_CRIT_Q3_vs_P0Cal", "Q3", "P0Cal"), ("C3_CRIT_Q3_vs_QC", "Q3", "QC"),
             ("C4_Q1_vs_P0", "Q1", "P0"), ("C5_Q2_vs_P0", "Q2", "P0"), ("C6_P0Cal_vs_P0", "P0Cal", "P0"),
             ("C7_Q3_vs_P3T", "Q3", "P3T"), ("C8_QC_vs_P0", "QC", "P0")]
S3_ROWS = {"P0": ROOT / "results/pt_runs/s3/sealed/s3P0.Qwen2.5-7B-Instruct.R_name.eval.jsonl",
           "P3T": ROOT / "results/pt_runs/s3/sealed/s3P3.Qwen2.5-7B-Instruct.R_name.eval.jsonl"}


def fit_tau(rows, items):
    """threshold on S* maximizing joint accuracy (call -> forced tool) on development rows; ties -> the smallest tau"""
    sc = [(K.s_exact(r), r) for r in rows if K.s_exact(r) is not None]
    sc.sort(key=lambda x: x[0])
    n_nc_below, best = 0, (-1, None)
    tot_tool_ok = sum(1 for s, r in sc if r["label"] == "tool" and r.get("forced") in items[r["id"]]["gold"])
    # calling everything at or above sc[i]: correct = NO_CALL items below i + tool items >= i with correct forced choice
    tool_ok_below = 0
    for i, (s, r) in enumerate(sc):
        if i == 0 or s != sc[i - 1][0]:
            acc = n_nc_below + (tot_tool_ok - tool_ok_below)
            if acc > best[0]:
                best = (acc, s)
        if r["label"] == "no_call":
            n_nc_below += 1
        elif r.get("forced") in items[r["id"]]["gold"]:
            tool_ok_below += 1
    if n_nc_below > best[0]:
        best = (n_nc_below, math.inf)
    return best[1], best[0] / max(1, len(sc))


def calibrated(rows, items, tau):
    out = {}
    for i, r in rows.items():
        x = K.s_exact(r)
        call = x is not None and x >= tau
        e = items[i]
        if call:
            o = ("correct_tool" if r.get("forced") in e["gold"] else "wrong_tool") if e["label"] == "tool" else "unnecessary_call"
            pred = r.get("forced")
        else:
            o, pred = ("missed_call" if e["label"] == "tool" else "correct_no_call"), "NO_CALL"
        out[i] = dict(r, pred=pred, outcome=o)
    return out


def decide(c1, c2, c3, mc):
    tol = (c1["nocall_acc"]["diff_pp"] >= -TOL_PP and c1["correct_tool"]["diff_pp"] >= -TOL_PP and c1["forced_choice"]["diff_pp"] >= -TOL_PP
           and c1["missed_call"]["diff_pp"] <= TOL_PP and c1["invalid"]["diff_pp"] <= 1.0)
    crit = {"1_C1_ge_MME_ci_gt_0_holm": c1["diff_pp"] >= MME_PP and c1["ci95_pp"][0] > 0 and c1.get("p_holm", 1) < 0.05,
            "2_beats_P0Cal": bool(c2 and c2["ci95_pp"][0] > 0), "3_beats_QControl": bool(c3 and c3["ci95_pp"][0] > 0),
            "4_protected_metrics_within_2pp": bool(tol), "5_beats_P0_at_matched_call_rate": bool(mc and mc["ci95_pp"][0] > 0),
            "6_C1_ci_upper_lt_MME": c1["ci95_pp"][1] < MME_PP, "7_C1_ci_gt_0": c1["ci95_pp"][0] > 0}
    crit = {k: bool(v) for k, v in crit.items()}
    if all(crit[k] for k in ("1_C1_ge_MME_ci_gt_0_holm", "2_beats_P0Cal", "3_beats_QControl", "4_protected_metrics_within_2pp", "5_beats_P0_at_matched_call_rate")):
        out = "GO"
    elif crit["6_C1_ci_upper_lt_MME"]:
        out = "CONDITIONAL GO" if all(crit[k] for k in ("7_C1_ci_gt_0", "2_beats_P0Cal", "3_beats_QControl", "4_protected_metrics_within_2pp")) else "NO-GO"
    elif crit["7_C1_ci_gt_0"]:
        out = "CONDITIONAL GO"
    else:
        out = "INCONCLUSIVE"
    return crit, out


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    ann = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))["annotations"]
    pids = {i: items[i]["provenance"]["pid"] for i in ids}
    bt = A1.Boot(pids)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    seal = json.loads((SEALED / "SEALED.json").read_text())
    rows, files, missing = {}, {}, []
    for a in ARMS:
        if a == "P0Cal":
            continue
        p = SEALED / f"{a}.utrb.jsonl"
        if p.exists():
            rows[a] = {r["id"]: r for r in S.rows(p)}
            assert set(rows[a]) == set(items), a
            files[a] = {"file": str(p.relative_to(ROOT)), "sha256": S.sha(p), "seal_verified": seal.get(p.name, {}).get("sha256") == S.sha(p),
                        "system_sha256": next(iter(rows[a].values()))["system_sha256"]}
        else:
            missing.append(a)
    # ---------------- P0-Cal (development-fitted threshold)
    dev_items = {e["id"]: e for f in (K.O2M, K.V2G) for e in S.rows(f)}
    dev = S.rows(VAL / "P0.O2m.jsonl") + S.rows(VAL / "P0.V2g.jsonl")
    tau, dev_acc = fit_tau(dev, dev_items)
    rows["P0Cal"] = calibrated(rows["P0"], items, tau)
    out = {"decision": "D-101", "status": "screening on UTRB-v1 (development-era); NOT confirmation", "missing_arms": missing, "row_files": files,
           "P0Cal": {"tau": tau, "dev_joint_at_tau": round(100 * dev_acc, 2), "dev_items": len(dev), "dev_P0_greedy_joint": round(100 * np.mean([r["outcome"] in OK for r in dev]), 2),
                     "utrb_call_rate": round(float(np.mean([K.called(rows["P0Cal"][i]) for i in ids])), 4)}}
    J = lambda c: (lambda i: float(rows[c][i]["outcome"] in OK))  # noqa: E731
    R = lambda c: rows[c]  # noqa: E731
    out["metrics"] = {a: A1.metrics(rows[a], ids, items, bt) for a in rows}
    for a in rows:
        out["metrics"][a]["by_k"] = {k: bt.mean(J(a), [i for i in ids if items[i]["k"] == k])["pp"] for k in S.KS}
        out["metrics"][a]["call_rate_all"] = round(100 * float(np.mean([K.called(rows[a][i]) for i in ids])), 2)
    res, ps = {}, []
    for cid, a, b in CONTRASTS:
        if a in rows and b in rows:
            res[cid] = A3.components(bt, a, b, ids, items, tool, nc, J, R)
            ps.append((cid, res[cid]["p_boot"]))
    for (cid, _), pa in zip(ps, A1.holm([p for _, p in ps])):
        res[cid]["p_holm"] = round(pa, 5)
    out["contrasts"] = res
    out["vs_P0Cal_and_QC_all_arms"] = {f"{a}_vs_{b}": bt.diff(J(a), J(b), ids) for a in ("Q1", "Q2", "Q3", "P3T") for b in ("P0Cal", "QC") if a in rows and b in rows}
    # ---------------- call propensity vs discrimination: exact-score AUROC, matched call rate
    lab = np.array([1 if items[i]["label"] == "tool" else 0 for i in ids])
    k2i = {k: n for n, k in enumerate(bt.keys)}
    cl = np.array([k2i[pids[i]] for i in ids])
    members = [np.flatnonzero(cl == c) for c in range(len(bt.keys))]
    sx = {a: np.array([K.s_exact(rows[a][i]) if K.s_exact(rows[a][i]) is not None else -1e9 for i in ids]) for a in rows if a != "P0Cal"}
    out["exact_score_missing"] = {a: int(sum(rows[a][i].get("lp_no_exact") is None for i in ids)) for a in sx}
    out["auroc_exact"] = {a: round(A2.auroc_vec(s, lab), 4) for a, s in sx.items()}
    out["auroc_top20_P0"] = round(A2.auroc_vec(np.array([A2.sv(rows["P0"][i]) for i in ids]), lab), 4)
    out["p_nc_top20_truncated_share"] = {a: round(float(np.mean([rows[a][i].get("p_nc") == 0 for i in ids])), 4) for a in sx}
    ad = {}
    for a in ("Q1", "Q2", "Q3", "QC", "P3T"):
        if a in sx:
            ds = [A2.auroc_vec(sx[a][ix], lab[ix]) - A2.auroc_vec(sx["P0"][ix], lab[ix]) for ix in (np.concatenate([members[c] for c in res_]) for res_ in bt.idx[:1000])]
            ad[a] = {"diff": round(out["auroc_exact"][a] - out["auroc_exact"]["P0"], 4), "ci95": [round(float(np.quantile(ds, .025)), 4), round(float(np.quantile(ds, .975)), 4)]}
    out["auroc_exact_diff_vs_P0"] = ad
    log = json.loads((ROOT / "results/S4_optimization_log.json").read_text())
    p0v = S.rows(VAL / "P0.V2g.jsonl")
    sc = np.sort([K.s_exact(r) for r in p0v if K.s_exact(r) is not None])
    mcr = {}
    for a in ("Q1", "Q2", "Q3", "QC", "P3T"):
        if a not in rows:
            continue
        sh = files[a]["system_sha256"]
        ev = [e for e in log["evals"] if e["system_sha256"] == sh and e["items"] == 1274]
        if not ev:
            continue
        target = float(np.mean([K.called(r) for r in S.rows(ROOT / ev[0]["file"])]))
        t = float(np.quantile(sc, 1 - target)) if 0 < target < 1 else (-1e9 if target >= 1 else 1e9)
        cal = calibrated(rows["P0"], items, t)
        mcr[a] = {"arm_V2g_call_rate": round(target, 4), "tau": round(t, 4), "P0_matched_utrb_joint": round(100 * float(np.mean([cal[i]["outcome"] in OK for i in ids])), 2),
                  "arm_minus_P0_matched": bt.diff(J(a), lambda i, cal=cal: float(cal[i]["outcome"] in OK), ids)}
    out["matched_call_rate"] = mcr
    # ---------------- subgroups, corrected / introduced errors
    groups = {"ambiguous": [i for i in ids if ann[i]["flag_ambiguous"]], "unambiguous": [i for i in ids if not ann[i]["flag_ambiguous"]],
              "high_density": [i for i in ids if ann[i]["high_density"]], **{f"track_{t}": [i for i in ids if items[i]["track"] == t] for t in ("seen_tool", "unseen_tool", "unseen_family", "nocall")},
              **{f"k{k}": [i for i in ids if items[i]["k"] == k] for k in S.KS}}
    out["subgroups"] = {g: {a: bt.diff(J(a), J("P0"), s)["diff_pp"] for a in rows if a != "P0"} | {"P0_joint": bt.mean(J("P0"), s)["pp"], "n": len(s)} for g, s in groups.items()}
    out["subgroup_ci_Q3"] = {g: bt.diff(J("Q3"), J("P0"), s) for g, s in groups.items()} if "Q3" in rows else {}
    cats = {}
    for a in rows:
        ct = collections.Counter()
        for i in ids:
            o = rows[a][i]["outcome"]
            ct[("wrong_tool_similar_present" if (ann[i]["density70"] or 0) > 0 else "wrong_tool_no_similar") if o == "wrong_tool" else o] += 1
        cats[a] = dict(ct)
    out["error_categories"] = cats
    out["transitions_P0_to"] = {}
    for a in rows:
        if a == "P0":
            continue
        t = collections.defaultdict(collections.Counter)
        for i in ids:
            t[rows["P0"][i]["outcome"]][rows[a][i]["outcome"]] += 1
        out["transitions_P0_to"][a] = {k: dict(v) for k, v in t.items()}
    # ---------------- compatibility with S3 rows (same prompt, same model)
    comp = {}
    for a, p in S3_ROWS.items():
        if p.exists() and a in rows:
            h = {r["id"]: r for r in S.rows(p)}
            comp[a] = {"s3_file_sha256": S.sha(p), "pred_disagreements": sum(rows[a][i]["pred"] != h[i]["pred"] for i in ids),
                       "forced_disagreements": sum(rows[a][i].get("forced") != h[i].get("forced") for i in ids),
                       "joint_diff_pp": bt.diff(J(a), lambda i: float(h[i]["outcome"] in OK), ids)["diff_pp"]}
    out["compatibility_with_S3"] = comp
    # ---------------- efficiency
    eff = {}
    for a in rows:
        if a == "P0Cal":
            continue
        c = rows[a]
        q = lambda k, p: round(float(np.quantile([c[i][k] for i in ids if c[i].get(k) is not None], p)), 4)  # noqa: E731
        eff[a] = {"prompt_tokens_mean": round(float(np.mean([c[i]["n_prompt"] for i in ids])), 1), "output_tokens_mean": round(float(np.mean([c[i]["n_out"] for i in ids])), 3),
                  "latency_a_p50_s": q("latency_a", .5), "latency_a_p95_s": q("latency_a", .95), "latency_c_p50_s": q("latency_c", .5),
                  "cached_tokens_mean": round(float(np.mean([c[i].get("cached") or 0 for i in ids])), 1)}
    out["efficiency_cells"] = eff
    lp = K.RUNS / "latency_probe.jsonl"
    if lp.exists():
        pr = collections.defaultdict(list)
        for r in S.rows(lp):
            if r["latency_s"] is not None:
                pr[r["arm"]].append(r)
        out["latency_probe"] = {a: {"n": len(x), "p50_s": round(float(np.median([r["latency_s"] for r in x])), 4), "p95_s": round(float(np.quantile([r["latency_s"] for r in x], .95)), 4),
                                    "prompt_tokens_mean": round(float(np.mean([r["prompt_tokens"] for r in x])), 1),
                                    "cached_tokens_mean": round(float(np.mean([r.get("cached_tokens") or 0 for r in x])), 1)} for a, x in pr.items()}
    sm = ROOT / "results/S4_screen_meta.json"
    if sm.exists():
        out["screen_meta"] = json.loads(sm.read_text())
    if all(c in res for c in ("C1_PRIMARY_Q3_vs_P0", "C2_CRIT_Q3_vs_P0Cal", "C3_CRIT_Q3_vs_QC")):
        out["criteria"], out["registered_outcome"] = decide(res["C1_PRIMARY_Q3_vs_P0"], res["C2_CRIT_Q3_vs_P0Cal"], res["C3_CRIT_Q3_vs_QC"],
                                                            mcr.get("Q3", {}).get("arm_minus_P0_matched"))
    (ROOT / "results/S4_analysis.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"missing": missing, "tau_cal": tau, "contrasts": {k: (v["diff_pp"], v["ci95_pp"], v.get("p_holm")) for k, v in res.items()},
                      "matched": {k: (v["arm_minus_P0_matched"]["diff_pp"], v["arm_minus_P0_matched"]["ci95_pp"]) for k, v in mcr.items()},
                      "auroc": ad, "criteria": out.get("criteria"), "outcome": out.get("registered_outcome")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
