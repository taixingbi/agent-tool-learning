"""Paper 1 D-112: POST HOC, EXPLORATORY analysis of stored predictions (CPU; no inference, no training, no frozen file changed).

  .venv/bin/python -I paper1-post-training/acl/d112_posthoc.py      # -> results/D112_posthoc.json

Motivation (found while auditing the manuscript's methods text): in the hard-negative TRAINING data (acl1_build.build, mode
"hard") embedding neighbours are mined around the gold tool, so only CALL examples receive them; NO_CALL examples get lexical
matches of the request plus random tools. Candidate-list homogeneity therefore carries label information in train_hn but not in
train_std. Nothing here was registered; every number is descriptive.

A  list-only label cue: AUROC of a homogeneity score (no request, no gold used) for CALL vs NO_CALL, stratified by K
B  hard-negative minus standard SFT within each list construction (missed calls, false calls, AUROC, forced)
C  call-rate matching: one shared threshold vs one threshold per list construction. The hard-negative (or GRPO) arm's
   threshold is set so that its call rate equals the reference arm's on the same items. Uses unlabelled test scores, so it is a
   diagnostic, not a deployable rule
D  among CALL items: does list homogeneity predict a missed call? AUROC of (-homogeneity) for missed vs not missed, within K
"""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
import d111_analyze as D11  # noqa: E402
from acl2_analyze import auroc, s1  # noqa: E402

PT = ROOT / "data/processed/pt"


def toks(t):
    return frozenset(re.findall(r"[a-z]+", f"{t['name']} {t['description']}".lower().replace("_", " ")))


def homog(cands):
    """mean over candidates of the Jaccard similarity to the nearest other candidate (name + description tokens)"""
    T = [toks(c) for c in cands]
    n = len(T)
    best = [0.0] * n
    for i in range(n):
        for j in range(i):
            u = len(T[i] | T[j])
            s = len(T[i] & T[j]) / u if u else 0.0
            best[i], best[j] = max(best[i], s), max(best[j], s)
    return sum(best) / n


def strat_auroc(rows):
    """pair-weighted mean of within-K AUROCs; rows = (k, is_positive, score)"""
    num = den = 0
    for k in sorted({r[0] for r in rows}):
        p = [r[2] for r in rows if r[0] == k and r[1]]
        n = [r[2] for r in rows if r[0] == k and not r[1]]
        if p and n:
            num += auroc(p, n) * len(p) * len(n)
            den += len(p) * len(n)
    return round(100 * num / den, 1) if den else None


def rate_tau(v, mask, target):
    sc = np.sort(v["s1"][mask])
    return float(sc[min(max(int(round((1 - target) * len(sc))), 0), len(sc) - 1)])


def thresholded(D, J, F, taus):
    """apply a threshold per item (taus: id -> tau) with the project's own rule (a new call uses the forced-choice tool)"""
    out = {}
    for t in set(taus.values()):
        ids = [i for i in D.ids if taus[i] == t]
        out.update(A6.with_tau({i: J[i] for i in ids}, {i: F[i] for i in ids}, t))
    return A6.arm_vectors(D, out, F)


def study(D, items, J, F, x, y, constr):
    """y minus x, natively, at one shared matched rate, and at a per-construction matched rate"""
    V = {a: A6.arm_vectors(D, J[a], F[a]) for a in (x, y)}
    subs = {c: D.mask(lambda e, c=c: e["subtype"] == c) for c in constr}
    allm = np.ones(D.n, bool)
    r = {"native": {m: A6.contrast(D, V[x], V[y], m) for m in ("joint@0.5", "miss", "false_call", "auroc", "forced")}, "by_construction": {}}
    for c, m in subs.items():
        r["by_construction"][c] = {k: A6.contrast(D, V[x], V[y], k, m) for k in ("miss", "false_call", "auroc", "forced", "joint@0.5")}
        r["by_construction"][c]["auroc_levels"] = {a: A6.summ(*A6.metric(D, V[a], "auroc", m)) for a in (x, y)}
        r["by_construction"][c]["call_rate_levels"] = {a: A6.summ(*A6.metric(D, V[a], "call_rate", m)) for a in (x, y)}
    t = rate_tau(V[y], allm, float(V[x]["called"].mean()))
    shared = thresholded(D, J[y], F[y], {i: t for i in D.ids})
    per = {c: rate_tau(V[y], m, float(V[x]["called"][m].mean())) for c, m in subs.items()}
    split = thresholded(D, J[y], F[y], {i: per[items[i]["subtype"]] for i in D.ids})
    r["shared_rate_match"] = {m: A6.contrast(D, V[x], shared, m) for m in ("joint@0.5", "miss", "false_call")}
    r["per_construction_rate_match"] = {m: A6.contrast(D, V[x], split, m) for m in ("joint@0.5", "miss", "false_call")}
    r["taus"] = {"shared": round(t, 3), **{c: round(v, 3) for c, v in per.items()}}
    return r


def main():
    res = {"decision": "D-112", "status": "POST HOC, EXPLORATORY (not registered)", "A_training_list_cue": {}, "BC": {}, "D_missed_vs_homogeneity": {}}
    for f in ("acl1/train_std", "acl1/train_hn", "acl1/grpo_pool_hn", "acl1/dev", "acl1/eval", "acl6/holdout", "acl7/holdout", "acl8/holdout",
              "d110/apibank_test", "acl5/bfcl_test", "acl5/mt_test", "acl5/w2c_test"):
        rows = [json.loads(line) for line in open(PT / f"{f}.jsonl")]
        rows = [r for r in rows if r.get("subtype") != "native" and len(r["candidates"]) > 1]
        groups = {"all": rows}
        for s in sorted({r.get("subtype") for r in rows} - {None}):
            groups[s] = [r for r in rows if r.get("subtype") == s]
        H = {id(r): homog(r["candidates"]) for r in rows}
        res["A_training_list_cue"][f] = {g: {
            "n": len(rr), "auroc_call_vs_nocall": strat_auroc([(r["k"], r["label"] == "tool", H[id(r)]) for r in rr]),
            "mean_call": round(float(np.mean([H[id(r)] for r in rr if r["label"] == "tool"])), 4),
            "mean_nocall": round(float(np.mean([H[id(r)] for r in rr if r["label"] == "no_call"])), 4)} for g, rr in groups.items()}

    def prep(D, items, obs, arms):
        J = {a: {r["id"]: r for r in obs[a]["test"]} for a in arms}
        J = {a: {i: j[i] for i in D.ids} for a, j in J.items()}
        F = {a: {i: (None if j[i].get("forced") is None else j[i].get("forced") in items[i]["gold"]) for i in D.ids} for a, j in J.items()}
        return J, F

    def missed(D, items, J, arms):
        h = {i: homog(items[i]["candidates"]) for i in D.ids if items[i]["label"] == "tool"}
        o = {}
        for a in arms:
            o[a] = {g: strat_auroc([(items[i]["k"], J[a][i]["outcome"] == "missed_call", -h[i]) for i in h if g == "all" or items[i]["subtype"] == g])
                    for g in ["all"] + sorted({items[i]["subtype"] for i in h})}
        return o

    for ds, constr in (("acl7", ("rand", "hard")), ("apibank", ("k5", "k10"))):
        cfg, items, _, _, _ = D10.load_cfg(ds)
        D = D10.Design(items)
        for fam, obs in cfg.items():
            arms = [a for a in ("R0", "SFT", "HN", "SFTb", "HNb") if a in obs]
            J, F = prep(D, items, obs, arms)
            res["BC"][f"{ds}.{fam}.HN-SFT"] = study(D, items, J, F, "SFT", "HN", constr)
            res["D_missed_vs_homogeneity"][f"{ds}.{fam}"] = missed(D, items, J, arms)
    obs, items, _, _ = D11.load("acl8", False)
    D = D11.Design(items)
    J, F = prep(D, items, obs, ["G0", "G1", "G2", "G3", "G4", "G5"])
    for x, y in (("G1", "G2"), ("G2", "G5"), ("G1", "G5")):
        res["BC"][f"acl8.qwen.{y}-{x}"] = study(D, items, J, F, x, y, ("rand", "hard"))
    res["D_missed_vs_homogeneity"]["acl8.qwen"] = missed(D, items, J, ["G0", "G1", "G2", "G3", "G4", "G5"])
    (ROOT / "results/D112_posthoc.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["A_training_list_cue"], indent=0))
    for k, r in res["BC"].items():
        s = lambda c: f"{c['diff_pp']:+.1f} [{c['ci95'][0]:+.1f},{c['ci95'][1]:+.1f}]"  # noqa: E731
        print(k, "| native j.5", s(r["native"]["joint@0.5"]), "miss", s(r["native"]["miss"]), "auroc", s(r["native"]["auroc"]))
        for c, b in r["by_construction"].items():
            print("    ", c, "miss", s(b["miss"]), "fc", s(b["false_call"]), "auroc", s(b["auroc"]), {a: x["point"] for a, x in b["auroc_levels"].items()})
        print("     shared-rate j.5", s(r["shared_rate_match"]["joint@0.5"]), "| per-construction j.5", s(r["per_construction_rate_match"]["joint@0.5"]), r["taus"])
    print(json.dumps(res["D_missed_vs_homogeneity"]))


if __name__ == "__main__":
    main()
