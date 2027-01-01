"""Robustness of the verification results -> results/P2_002_verification_robustness_<agent>.json   (.venv-p2)   robust.py AGENT CHECKER2
Exploratory except the V2 - V1 difference: paired intervals, yes-probability thresholds, and two models agreeing on their own answers (no self-correction at all)."""
import collections
import json
import sys

import numpy as np

import analyze2 as Z

A = Z.A


def prec(P):
    return sum(r["x"]["ok"] for r in P) / len(P) if P else float("nan")


def auc(X, m):
    a = [r["x"]["p"][m]["overall"] for r in X if r["x"]["ok"]]
    b = [r["x"]["p"][m]["overall"] for r in X if not r["x"]["ok"]]
    return round(float(np.mean([[(x > y) + .5 * (x == y) for y in b] for x in a])), 3)


def main(agent, c2):
    R = Z.load(agent, c2)
    FL = [r for r in R if r["flag"] and r["arms"]["H2"]]
    rules, (_, X) = Z.rules(c2), Z.verification(R, c2)
    by = collections.defaultdict(list)
    for r in FL:
        by[r["group"]].append(r)
    G = list(by.values())
    picked = {n: {r["id"]: Z.pick(r, f) for r in FL} for n, f in rules.items()}
    rng, o = np.random.default_rng(1), {"auc_overall": {m: auc(X, m) for m in (Z.BIG7, c2)}, "precision_difference": {}, "thresholds": {}, "own_answers": {}}
    draws = [rng.integers(0, len(G), len(G)) for _ in range(4000)]
    for a, b in (("V2", "V1"), ("V3-strong", "V1"), ("V3-strong", "V2"), ("V3-strong", "V3-7B"), ("agree-strong only", "V2"), ("V4-strong", "V2"), ("V4-7B", "V1")):
        def d(gs):
            s = []
            for n in (a, b):
                y = [picked[n][r["id"]] for g in gs for r in g if picked[n][r["id"]]]
                s.append(sum(x["ok"] for x in y) / len(y) if y else np.nan)
            return 100 * (s[0] - s[1])
        bs = [d([G[i] for i in w]) for w in draws]
        o["precision_difference"][f"{a} - {b}"] = {"diff": round(d(G), 1), "ci": [round(float(v), 1) for v in np.nanpercentile(bs, [2.5, 97.5])]}
    for m in (Z.BIG7, c2):
        for t in (.5, .7, .9, .95, .99):
            f = lambda x, m=m, t=t: x["exec"] and (x["p"][m]["overall"] or 0) >= t  # noqa: E731
            P = [{**r, "x": Z.pick(r, f)} for r in FL]
            P = [r for r in P if r["x"]]
            o["thresholds"][f"{m} >= {t}"] = {**A.ratio(P, lambda r: r["x"]["ok"], lambda r: True), "right_per_100": round(100 * sum(r["x"]["ok"] for r in P) / len(R), 1)}
    s = lambda r, m: r["solver"][m][0]  # noqa: E731
    ran = lambda r, m: s(r, m)["obs"]["status"] == "ok"  # noqa: E731
    right = lambda r: r["solver"][c2][1]  # noqa: E731
    both = [r for r in FL if ran(r, c2) and A.same(s(r, c2), s(r, Z.BIG7))]
    o["own_answers"] = {"both_models_agree": {**A.ratio(both, right, lambda r: True), "right_per_100": round(100 * sum(map(right, both)) / len(R), 1)},
                        "seconds": {m: round(float(np.mean([s(r, m)["s"] for r in FL])), 1) for m in (Z.BIG7, c2)}}
    chk = Z.S.rd(f"check_{c2}.jsonl")
    o["check_seconds"] = {q: round(float(np.mean([r["s"] for r in chk if r["key"].endswith("|" + q)])), 1) for q in Z.S.QS}
    (A.RES / f"P2_002_verification_robustness_{agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    print(json.dumps(o, default=float).replace("}, ", "},\n"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
