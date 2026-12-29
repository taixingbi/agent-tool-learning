"""Paper 1 ACL extension (D-107): secondary, EXPLORATORY and descriptive analyses of the ACL-1 sealed eval.

Written BEFORE the sealed rows were opened (amendment A1 window). It is NOT part of the registered primary analysis:
- the registered analysis is acl2_analyze.py (P1–P6, Holm);
- every number here is reported as exploratory or descriptive and carries no multiplicity control.

It reuses the frozen acl2_analyze functions unchanged: metrics, paired bootstrap, fit_tau, s1 and matched_joint.

  .venv/bin/python -I paper1-post-training/acl/acl4_secondary.py --arms results/ACL2_arms.json \
      --arms43 results/ACL2_arms_seed43.json --out results/ACL4_secondary.json

Sections:
 1. levels by candidate count K × track, for every arm (descriptive);
 2. dev-calibrated threshold transfer. Each arm's own S1 threshold is fitted on its dev rows (seen tools + NO_CALL only)
    and applied to the eval rows: does a dev-fitted call threshold transfer to unseen tools and families?
    For M0 this is M1. For M3 / M4 it is the same rule: a call keeps the arm's own tool when it called, otherwise the
    arm's forced choice;
 3. hard-negative trade-off (H4). Paired request-clustered bootstrap of M4 − M3 on:
    - missed-call rate, forced choice, correct-tool and call propensity, per track;
    - family-cluster bootstrap and per-family missed-call rates on the held-out families;
 4. matched call rate per track: M0 and M3 re-thresholded to M4's call rate within the track (descriptive; uses eval);
 5. seed 43 (reproducibility): the frozen analyze() rerun with seed-43 adapters in place of seed 42 (M0 unchanged),
    plus paired seed-43 − seed-42 differences for M3 / M4.
 6. the registered secondary subsets (added 2026-12-29, after the registered run; the subset rules are the frozen D-106
    audit's own):
    - provider-disjoint: gold descriptions naming no API / service that a training or dev tool names (acl3_leakage.providers);
    - flag-free: provenance.flag_ambiguous False.
    Both are computed for the unseen-tool and unseen-family tracks, forced choice and joint.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl2_analyze as A  # noqa: E402

SEED2 = 107401
CALLED = A.CALLED


def load(cfg, items, ids, tool_ids):
    J = {r["id"]: r for r in A.rows(cfg["joint"])}
    J = {i: J[i] for i in ids}
    F = {i: float(J[i]["forced"] in items[i]["gold"]) for i in tool_ids} if all("forced" in J[i] for i in tool_ids) else None
    return J, F


def rethreshold(J, F, tau):
    out = {}
    for i, r in J.items():
        call = A.s1(r) is not None and A.s1(r) >= tau
        if r["label"] == "no_call":
            oc = "unnecessary_call" if call else "correct_no_call"
        elif not call:
            oc = "missed_call"
        elif r["outcome"] in ("correct_tool", "wrong_tool"):
            oc = r["outcome"]
        else:
            oc = "correct_tool" if F and F.get(i) else "wrong_tool"
        out[i] = dict(r, outcome=oc)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", required=True)
    ap.add_argument("--arms43", default=None)
    ap.add_argument("--items", default=str(A.ROOT / "data/processed/pt/acl1/eval.jsonl"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = {e["id"]: e for e in A.rows(a.items)}
    ids = sorted(items)
    tool_ids = [i for i in ids if items[i]["label"] == "tool"]
    cfg = json.load(open(a.arms))
    cfg43 = json.load(open(a.arms43)) if a.arms43 and Path(a.arms43).exists() else {}
    cfg43 = {k: v for k, v in cfg43.items() if Path(v["joint"]).exists()}
    allcfg = {**{k: v for k, v in cfg.items() if Path(v["joint"]).exists()}, **cfg43}
    L = {k: load(v, items, ids, tool_ids) for k, v in allcfg.items()}
    req = lambda i: items[i]["provenance"]["pid"]  # noqa: E731
    # tool families as in the frozen analyze(): the held-out family id, else the N2 cluster of the gold (fix 2026-12-29: the first
    # version used gold_family only, which is None outside the unseen-family track and collapsed those tracks into one cluster)
    fam = lambda i: (f"nc:{req(i)}" if items[i]["label"] == "no_call" else  # noqa: E731
                     f"f{items[i]['provenance']['gold_family']}" if items[i]["provenance"].get("gold_family") is not None
                     else f"fc{items[i]['provenance'].get('gold_cluster')}")
    rng = np.random.default_rng(SEED2)
    res = {"decision": "D-107", "status": "EXPLORATORY / descriptive; not the registered analysis (acl2_analyze.py)",
           "arms": sorted(L), "by_k_track": {}, "threshold_transfer": {}, "hard_negative": {}, "matched_rate_by_track": {},
           "seed43": {}}
    ks = sorted({items[i]["k"] for i in ids})
    tracks = A.TRACKS
    # 1. levels by K x track
    for k, (J, F) in L.items():
        res["by_k_track"][k] = {f"K{kk}|{t}": A.metrics(J, F, items, [i for i in ids if items[i]["k"] == kk and (t == "all" or items[i]["track"] == t)])
                                for kk in ks for t in ("all",) + tracks}
    # 2. dev-calibrated threshold transfer, per arm
    for k, v in allcfg.items():
        if not v.get("dev") or not Path(v["dev"]).exists():
            continue
        J, F = L[k]
        dev = A.rows(v["dev"])
        tau = A.fit_tau(dev)
        Jt = rethreshold(J, F, tau)
        dev_rate = round(100 * float(np.mean([r["outcome"] in CALLED for r in dev])), 2)
        dev_rate_t = round(100 * float(np.mean([A.s1(r) is not None and A.s1(r) >= tau for r in dev])), 2)
        res["threshold_transfer"][k] = {"tau_s1_dev": tau, "dev_call_rate_greedy": dev_rate, "dev_call_rate_at_tau": dev_rate_t,
                                        "eval_untuned": {t: A.metrics(J, F, items, [i for i in ids if t == "all" or items[i]["track"] == t]) for t in ("all",) + tracks},
                                        "eval_at_dev_tau": {t: A.metrics(Jt, F, items, [i for i in ids if t == "all" or items[i]["track"] == t]) for t in ("all",) + tracks}}
    # 3. hard-negative trade-off M4 - M3 (and seed 43), per track
    def vec(J, F, metric, sel):
        if metric == "missed_call":
            return {i: float(J[i]["outcome"] == "missed_call") for i in sel}
        if metric == "called":
            return {i: float(J[i]["outcome"] in CALLED) for i in sel}
        if metric == "correct_tool":
            return {i: float(J[i]["outcome"] == "correct_tool") for i in sel}
        if metric == "joint":
            return {i: float(J[i]["outcome"] in ("correct_tool", "correct_no_call")) for i in sel}
        return {i: F[i] for i in sel}
    for famname in ("granite", "qwen"):
        for x, y in (("M4", "M3"), ("M4s43", "M3s43"), ("M3", "M0"), ("M4", "M0")):
            kx, ky = f"{famname}:{x}", f"{famname}:{y}"
            if kx not in L or ky not in L:
                continue
            (Jx, Fx), (Jy, Fy) = L[kx], L[ky]
            for t in tracks:
                for metric in ("missed_call", "forced", "correct_tool", "called", "joint"):
                    sel = [i for i in ids if items[i]["track"] == t]
                    if metric in ("missed_call", "forced", "correct_tool"):
                        sel = [i for i in sel if items[i]["label"] == "tool"]
                    if not sel or (metric == "forced" and (Fx is None or Fy is None)):
                        continue
                    X, Y = vec(Jx, Fx, metric, sel), vec(Jy, Fy, metric, sel)
                    c = A.paired(X, Y, sel, req, rng)
                    c["family_cluster_bootstrap"] = A.paired(X, Y, sel, fam, rng)
                    res["hard_negative"][f"{kx}-{y}|{metric}|{t}"] = c
            # per-family missed-call rates on the held-out families
            fl = {}
            for f_ in sorted({items[i]["provenance"]["gold_family"] for i in ids if items[i]["track"] == "unseen_family"}):
                sel = [i for i in ids if items[i]["track"] == "unseen_family" and items[i]["provenance"]["gold_family"] == f_]
                fl[str(f_)] = {"requests": len({req(i) for i in sel}),
                               f"missed_{x}": round(100 * float(np.mean([Jx[i]["outcome"] == "missed_call" for i in sel])), 1),
                               f"missed_{y}": round(100 * float(np.mean([Jy[i]["outcome"] == "missed_call" for i in sel])), 1),
                               f"forced_{x}": round(100 * float(np.mean([Fx[i] for i in sel])), 1) if Fx else None,
                               f"forced_{y}": round(100 * float(np.mean([Fy[i] for i in sel])), 1) if Fy else None}
            res["hard_negative"][f"{kx}-{y}|per_family"] = fl
    # 4. matched call rate per track (descriptive)
    for famname in ("granite", "qwen"):
        for src, tgt in (("M0", "M4"), ("M3", "M4"), ("M0", "M3")):
            ks_, kt = f"{famname}:{src}", f"{famname}:{tgt}"
            if ks_ not in L or kt not in L:
                continue
            for t in ("all",) + tracks:
                sel = [i for i in ids if t == "all" or items[i]["track"] == t]
                tr = A.metrics(L[kt][0], L[kt][1], items, sel)["call_propensity"]
                res["matched_rate_by_track"][f"{ks_}@{tgt}_rate|{t}"] = {
                    "target_call_rate": tr, "joint": A.matched_joint(L[ks_][0], L[ks_][1], items, sel, tr),
                    "reference_joint": A.metrics(L[kt][0], L[kt][1], items, sel)["joint"]}
    # 5. seed 43: the frozen registered analysis rerun with the seed-43 adapters (reproducibility check)
    if cfg43:
        sub = {k: v for k, v in cfg.items() if k.endswith(":M0") and Path(v["joint"]).exists()}
        for k, v in cfg43.items():
            sub[k.replace("s43", "")] = v
        out43 = str(Path(a.out).with_name(Path(a.out).stem + "_seed43_registered.json"))
        r43 = A.analyze(sub, a.items, out43)
        res["seed43"]["registered_rerun"] = {p: {"diff_pp": v["result"] and v["result"]["diff_pp"], "ci95": v["result"] and v["result"]["ci95"],
                                                 "p_holm": v["p_holm"], "class": v["class"]} for p, v in r43["primary"].items()}
        res["seed43"]["registered_rerun_file"] = out43
        for k in cfg43:
            k42 = k.replace("s43", "")
            if k42 not in L:
                continue
            (J3, F3), (J2, F2) = L[k], L[k42]
            for metric, sub_ in (("joint", "all"), ("forced", "tool"), ("missed_call", "tool"), ("forced", "unseen_family")):
                sel = ids if sub_ == "all" else [i for i in tool_ids if sub_ == "tool" or items[i]["track"] == sub_]
                res["seed43"][f"{k}-s42|{metric}|{sub_}"] = A.paired(vec(J3, F3, metric, sel), vec(J2, F2, metric, sel), sel, req, rng)
    # 6. provider-disjoint and flag-free subsets (registered secondary subsets; rules from the D-106 audit)
    import acl3_leakage as LK
    ROOTA = A.ROOT / "data/processed/pt/acl1"
    trd = A.rows(ROOTA / "train_hn.jsonl") + A.rows(ROOTA / "train_std.jsonl") + A.rows(ROOTA / "grpo_pool_hn.jsonl") + A.rows(ROOTA / "dev.jsonl")
    prov = set().union(*(LK.providers(d) for _, d in LK.tools_of(trd)))
    pflag = {i: bool(LK.providers(LK.gold_of(items[i])[1]) & prov) for i in tool_ids}
    cnt = {t: len({req(i) for i in tool_ids if items[i]["track"] == t and pflag[i]}) for t in ("unseen_tool", "unseen_family")}
    res["subsets"] = {"provider_flagged_requests": cnt}
    for t in ("unseen_tool", "unseen_family"):
        for name, keep in (("provider_disjoint", lambda i: not pflag[i]), ("flag_free", lambda i: not items[i]["provenance"].get("flag_ambiguous"))):
            sel = [i for i in tool_ids if items[i]["track"] == t and keep(i)]
            for famname in ("granite", "qwen"):
                for x, y in (("M3", "M0"), ("M4", "M0"), ("M4", "M3")):
                    kx, ky = f"{famname}:{x}", f"{famname}:{y}"
                    if kx in L and ky in L:
                        for metric in ("forced", "correct_tool"):
                            c = A.paired(vec(*L[kx], metric, sel), vec(*L[ky], metric, sel), sel, req, rng)
                            c["requests"] = len({req(i) for i in sel})
                            res["subsets"][f"{kx}-{y}|{metric}|{t}|{name}"] = c
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
