"""Paper 1 ACL extension / ACL-3 (D-106): POST HOC, EXPLORATORY reanalysis of EXISTING UTRB-v1 predictions by tool track.

  .venv/bin/python -I paper1-post-training/acl/acl3_posthoc.py      -> results/ACL3_posthoc_utrb.json

No new inference. UTRB-v1 is a development-era benchmark that has been inspected many times (D-093); nothing here is
confirmatory. Strict subsets come from acl3_leakage.py (the rules of the new ACL-1 split applied after the fact).

Arms (Qwen2.5 only): base 1.5B, original SFT (PT train_sft; held-out families were in its training data, so its
family column is invalid and omitted), N3 control SFT (random distractors), N3 hard-negative SFT, Qwen2.5-7B base.
Metrics on tool items: forced-choice accuracy (pick one candidate; discrimination only) and joint correct-tool rate
(missed call = wrong). Paired request-clustered bootstrap (all K of a request resampled together), 10,000 resamples.
A second bootstrap resamples tool families (bge-m3 k-means cluster of the gold) to show family clustering.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/benchmark",
          "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
import utrb_common as U  # noqa: E402
from utrb_compare import FORCED_ONLY, JOINT, RUN  # noqa: E402
from acl1_build import tool_sets  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402

OUT = ROOT / "results/ACL3_posthoc_utrb.json"
B, SEED = 10000, 106101
ARMS = {"base": "qwen15_base", "sft_orig": "sft_orig", "sft_ctrl": "sft_ctrl", "sft_hn": "sft_hn", "qwen7b": "qwen7b_base"}
CONTRASTS = [("sft_hn", "base"), ("sft_ctrl", "base"), ("sft_hn", "sft_ctrl"), ("sft_orig", "base"), ("qwen7b", "base"),
             ("sft_hn", "qwen7b"), ("sft_ctrl", "qwen7b"), ("sft_orig", "qwen7b")]
N2_TRAINED = {"sft_hn", "sft_ctrl"}


def boot(diff_by_cluster, rng):
    keys = sorted(diff_by_cluster)
    s = np.array([sum(diff_by_cluster[k]) for k in keys])
    n = np.array([len(diff_by_cluster[k]) for k in keys])
    idx = rng.integers(0, len(keys), size=(B, len(keys)))
    bs = s[idx].sum(1) / n[idx].sum(1)
    return {"diff_pp": round(100 * s.sum() / n.sum(), 2), "ci95": [round(100 * float(np.quantile(bs, q)), 2) for q in (.025, .975)],
            "p_two_sided": round(float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))), 4), "clusters": len(keys), "items": int(n.sum())}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def main() -> int:
    man = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))
    ids, ann = man["item_ids"], man["annotations"]
    items = {e["id"]: e for e in U.rows(U.DATASETS["n2_eval"][0])}
    strict = json.load(open(ROOT / "results/ACL3_leakage_audit.json"))["strict_subsets_utrb_v1"]
    reg, M = load_registry()
    S = tool_sets(reg, M)
    n2i = {}
    for i, t in enumerate(reg):
        n2i.setdefault((t["name"], t["description"]), i)
    from routing.core import norm_name
    n2held = set(S["n2held"])
    by_name = collections.defaultdict(list)
    for q, t in enumerate(reg):
        by_name[norm_name(t["name"])].append(q)
    n2_names = {norm_name(reg[q]["name"]) for q in range(len(reg)) if S["lab"][q] in n2held}
    n2_is_held = np.array([norm_name(t["name"]) in n2_names for t in reg])

    def cluster(i):
        g = U.gold_tool(items[i])
        j = n2i[(g["name"], g["description"])]
        if S["lab"][j] in n2held or not n2_is_held[j]:
            return int(S["lab"][j])
        return min(int(S["lab"][q]) for q in by_name[norm_name(reg[j]["name"])] if S["lab"][q] in n2held)   # its N2 held family
    tool_ids = [i for i in ids if ann[i]["label"] == "tool"]
    J, F = {}, {}
    for a, m in ARMS.items():
        rs = {r["id"]: r for r in U.rows(RUN / f"{JOINT[m]}.jsonl")}
        J[a] = {i: float(rs[i]["outcome"] == "correct_tool") for i in ids}
        J[a + "_missed"] = {i: float(rs[i]["outcome"] == "missed_call") for i in tool_ids}
        if all("forced" in rs[i] for i in tool_ids):
            F[a] = {i: float(rs[i]["forced"] in items[i]["gold"]) for i in tool_ids}
        elif m in FORCED_ONLY:
            fr = {r["id"]: r for r in U.rows(RUN / f"{FORCED_ONLY[m]}.jsonl")}
            F[a] = {i: float(fr[i]["forced_outcome"] == "correct_tool") for i in tool_ids}
    res = {"decision": "D-106", "status": "POST HOC, EXPLORATORY (UTRB-v1 is development-era and inspected)", "arms": ARMS,
           "forced_available": sorted(F), "levels": {}, "contrasts": {}, "family_level": {}}
    tracks = ("seen_tool", "unseen_tool", "unseen_family")

    def subset(track, arm_pair, which):
        base_ids = [i for i in tool_ids if ann[i]["track"] == track]
        if which == "all":
            return base_ids
        # untrained arms (base, 7B) use the N2 list; only pairs involving the original SFT use its own list
        key_src = "pt_train_sft (original SFT)" if "sft_orig" in arm_pair else "n2_train (N3 hard-negative / control SFT)"
        if track == "seen_tool":
            return base_ids
        ok = set(strict[f"{key_src}|{track}"])
        return [i for i in base_ids if ann[i]["pid"] in ok]
    # levels
    for a in ARMS:
        res["levels"][a] = {}
        for tr in tracks:
            if a == "sft_orig" and tr == "unseen_family":
                continue
            sel = [i for i in tool_ids if ann[i]["track"] == tr]
            res["levels"][a][tr] = {"forced": round(100 * np.mean([F[a][i] for i in sel]), 2) if a in F else None,
                                    "joint_correct_tool": round(100 * np.mean([J[a][i] for i in sel]), 2),
                                    "missed_call": round(100 * np.mean([J[a + "_missed"][i] for i in sel]), 2), "items": len(sel)}
    # NO_CALL accuracy (correct NO_CALL) per arm
    for a, m in ARMS.items():
        rs = {r["id"]: r for r in U.rows(RUN / f"{JOINT[m]}.jsonl")}
        nc = [i for i in ids if ann[i]["label"] == "no_call"]
        res["levels"][a]["nocall_acc"] = round(100 * np.mean([rs[i]["outcome"] == "correct_no_call" for i in nc]), 2)
    rng = np.random.default_rng(SEED)
    pvals, keys = [], []
    for x, y in CONTRASTS:
        for tr in tracks:
            if "sft_orig" in (x, y) and tr == "unseen_family":
                continue
            for which in ("all", "strict"):
                if which == "strict" and tr == "seen_tool":
                    continue
                sel = subset(tr, (x, y), which)
                for metric, D in (("forced", F), ("joint_correct_tool", J)):
                    if x not in D or y not in D:
                        continue
                    by_req, by_fam = collections.defaultdict(list), collections.defaultdict(list)
                    for i in sel:
                        d = D[x][i] - D[y][i]
                        by_req[ann[i]["pid"]].append(d)
                        by_fam[cluster(i)].append(d)
                    k = f"{x}-{y}|{tr}|{which}|{metric}"
                    r = boot(by_req, rng)
                    r["family_cluster_bootstrap"] = boot(by_fam, rng)
                    res["contrasts"][k] = r
                    if which == "strict" or tr == "seen_tool":
                        pvals.append(r["p_two_sided"])
                        keys.append(k)
    for k, p in zip(keys, holm(pvals)):
        res["contrasts"][k]["p_holm_within_reported_family"] = round(p, 4)
    # transfer gap: gain on held-out track minus gain on seen track (independent requests; bootstraps combined)
    for x, y, src in (("sft_hn", "base", "n2"), ("sft_ctrl", "base", "n2"), ("sft_orig", "base", "pt")):
        for tr in ("unseen_tool", "unseen_family"):
            if x == "sft_orig" and tr == "unseen_family":
                continue
            out = {}
            for metric, D in (("forced", F), ("joint_correct_tool", J)):
                g = {}
                for t2 in ("seen_tool", tr):
                    sel = subset(t2, (x, y), "strict")
                    by = collections.defaultdict(list)
                    for i in sel:
                        by[ann[i]["pid"]].append(D[x][i] - D[y][i])
                    kk = sorted(by)
                    s_ = np.array([sum(by[q]) for q in kk])
                    n_ = np.array([len(by[q]) for q in kk])
                    idx = rng.integers(0, len(kk), size=(B, len(kk)))
                    g[t2] = (s_.sum() / n_.sum(), s_[idx].sum(1) / n_[idx].sum(1))
                gap = g[tr][1] - g["seen_tool"][1]
                out[metric] = {"gain_heldout_pp": round(100 * g[tr][0], 2), "gain_seen_pp": round(100 * g["seen_tool"][0], 2),
                               "gap_pp": round(100 * (g[tr][0] - g["seen_tool"][0]), 2),
                               "gap_ci95": [round(100 * float(np.quantile(gap, q)), 2) for q in (.025, .975)]}
            res.setdefault("transfer_gap_strict", {})[f"{x}-{y}|{tr}"] = out
    # per-family (the 4 N2 held-out clusters) point estimates for the hard-negative and control SFT
    fam_ids = subset("unseen_family", ("sft_hn", "base"), "strict")
    for x in ("sft_hn", "sft_ctrl"):
        per = collections.defaultdict(list)
        for i in fam_ids:
            per[cluster(i)].append(F[x][i] - F["base"][i])
        res["family_level"][f"{x}-base|forced|strict"] = {str(c): {"diff_pp": round(100 * np.mean(v), 1), "items": len(v),
                                                                   "requests": len(v) // 5} for c, v in sorted(per.items())}
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    for k, v in res["contrasts"].items():
        if k.endswith("forced") or "joint" in k:
            print(k, v["diff_pp"], v["ci95"], "fam", v["family_cluster_bootstrap"]["ci95"], v["family_cluster_bootstrap"]["clusters"],
                  v.get("p_holm_within_reported_family", ""))
    print(json.dumps(res["transfer_gap_strict"], indent=0))
    print(json.dumps(res["family_level"]))
    print(json.dumps(res["levels"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
