"""P2-003 recovery numbers (.venv-p2) -> results/P2_003_recovery_<agent>.json    recovery.py AGENT [SETS]   (SETS: old,new)"""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_002")]
import evidence as V  # noqa: E402
import recover as C  # noqa: E402

S, A = C.S, C.A
ROOT = HERE.parents[1] / "data/processed/p2_003"
ARMS = ("R0", "R1", "R2", "R3", "R4", "R3o", "R4o", "R5")
NB = 4000


def load(agent, which):
    """Parameter failures and alarmed requests of one set, with retries."""
    S.D = ROOT / which
    it = S.items()
    first, fg = {r["key"]: r for r in S.rd(f"{agent}_first_obs.jsonl")}, {r["key"]: r for r in S.rd(f"{agent}_first_gold.jsonl")}
    big, bg = {r["key"]: r for r in S.rd(f"{C.BIG}_first_obs.jsonl")}, {r["key"]: r["ok"] for r in S.rd(f"{C.BIG}_first_gold.jsonl")}
    wp = {r["key"]: r for r in S.rd(f"{agent}_wrongparams.jsonl")}
    ret, rg = {r["key"]: r for r in S.rd(f"{agent}_retry_obs.jsonl")}, {r["key"]: r["ok"] for r in S.rd(f"{agent}_retry_gold.jsonl")}
    chk = {r["key"]: r["p_yes"] for r in S.rd(f"check_{C.BIG}.jsonl")}
    rows = []
    for k, r in first.items():
        b = big.get(k)
        x = {"id": k, "set": which, "item": it[k], "group": it[k]["group"], "att": r, "ok": fg[k]["ok"], "gt": fg[k]["gold_tool"], "err": r["obs"]["status"] == "error", "big": b, "big_ok": bg.get(k),
             "alarm": C.alarm(r, b) if b else None, "param": k in wp, "wrong": wp.get(k, {}).get("wrong"), "ref": wp.get(k, {}).get("ref"), "arms": {}}
        x["type"] = None if x["ok"] else A.ftype(r, it[k], None, x["gt"])
        if b:
            x["kind"], x["named"], _ = C.practical(it[k], r, b["call"])
        if x["param"]:
            ra = x["ref"]["arguments"]
            x["repair"] = "drop" if all(w not in ra for w in x["wrong"]) else "change or add"
        for a in ARMS:
            y = [(ret[f"{k}|{a}.{s}"], rg[f"{k}|{a}.{s}"]) for s in range(C.K) if f"{k}|{a}.{s}" in rg and f"{k}|{a}.{s}" in ret]
            if y:
                x["arms"][a] = [{"r": q, "ok": o, "call": q["call"], "run": q["obs"]["status"] == "ok", "p": chk.get(S.vkey(k, q)), "match": bool(b and A.same(q, b)), "change": change(r["call"], q["call"])} for q, o in y]
        rows.append(x)
    return rows


def change(a, b):
    if a is None or b is None:
        return "identical" if a is b else "no call" if b is None else "call added"
    if a["name"] != b["name"]:
        return "tool switched"
    return "identical" if A.norm(a["arguments"] or {}) == A.norm(b["arguments"] or {}) else "parameters changed"


def effect(x, y):
    """What a parameter change did to the truly wrong and to the right parameters of the first call."""
    a, b = x["att"]["call"]["arguments"] or {}, y["call"]["arguments"] or {}
    moved = {k for k in {*a, *b} if A.norm(a.get(k)) != A.norm(b.get(k))}
    return {"touched_wrong": bool(moved & set(x["wrong"])), "touched_right": bool(moved - set(x["wrong"]))}


def paired(rows, a, b, level=95, f=lambda y: y["ok"]):
    g = collections.defaultdict(list)
    for r in rows:
        if a in r["arms"] and b in r["arms"]:
            g[r["group"]].append(np.mean([f(y) for y in r["arms"][a]]) - np.mean([f(y) for y in r["arms"][b]]))
    if not g:
        return None
    s = np.array([[sum(v), len(v)] for v in g.values()])
    bs = s[np.random.default_rng(1).integers(0, len(s), (NB, len(s)))].sum(1)
    q = (100 - level) / 2
    return {"n": int(s[:, 1].sum()), "templates": len(s), "diff": round(float(100 * s[:, 0].sum() / s[:, 1].sum()), 1), "ci": [round(float(v), 1) for v in np.percentile(100 * bs[:, 0] / bs[:, 1], [q, 100 - q])], "level": level}


def decide(c):
    lo, hi, d = *c["ci"], c["diff"]
    return "GO" if d >= 10 and lo > 0 else "NO-GO" if hi < 10 else "CONDITIONAL GO" if lo > 0 else "INCONCLUSIVE"


def summary(P):
    o = {"requests": len(P), "templates": len({r["group"] for r in P}), "arms": {}, "contrasts": {}}
    T = lambda r: True  # noqa: E731
    for a in ARMS:
        X = [{**r, "y": y} for r in P for y in r["arms"].get(a, [])]
        if not X:
            continue
        ok = lambda r: r["y"]["ok"]  # noqa: E731
        ch = collections.Counter(r["y"]["change"] for r in X)
        pc = [effect(r, r["y"]) | {"ok": r["y"]["ok"]} for r in X if r["y"]["change"] == "parameters changed"]
        o["arms"][a] = {"recovery": A.ratio(X, ok, T), "after_error": A.ratio(X, ok, lambda r: r["err"]), "silent": A.ratio(X, ok, lambda r: not r["err"]), "drop": A.ratio(X, ok, lambda r: r["repair"] == "drop"),
                        "change or add": A.ratio(X, ok, lambda r: r["repair"] != "drop"), "silent change or add": A.ratio(X, ok, lambda r: r["repair"] != "drop" and not r["err"]), "changes": dict(ch), "ran": sum(r["y"]["run"] for r in X), "ran_but_wrong": sum(r["y"]["run"] and not r["y"]["ok"] for r in X),
                        "parameter_changes": {"n": len(pc), "right": sum(p["ok"] for p in pc), "touched_a_wrong_one": sum(p["touched_wrong"] for p in pc), "also_changed_a_right_one": sum(p["touched_right"] for p in pc), "changed_only_right_ones": sum(p["touched_right"] and not p["touched_wrong"] for p in pc)},
                        "tokens": round(float(np.mean([r["y"]["r"]["n_prompt"] + r["y"]["r"]["n_out"] for r in X])))}
    sub = {"all": T, "after_error": lambda r: r["err"], "silent": lambda r: not r["err"], "drop": lambda r: r["repair"] == "drop", "change or add": lambda r: r["repair"] != "drop"}
    for a, b in (("R3", "R1"), ("R4", "R1"), ("R2", "R1"), ("R3", "R2"), ("R4", "R2"), ("R4", "R3"), ("R3o", "R3"), ("R4o", "R4"), ("R4o", "R1"), ("R5", "R4"), ("R1", "R0")):
        o["contrasts"][f"{a}-{b}"] = {n: paired([r for r in P if f(r)], a, b) for n, f in sub.items()}
    return o


def localisation(P):
    Q = [r for r in P if r["big"]]
    L = [r for r in Q if r["kind"] == "WRONG_ARGUMENTS" and r["named"]]
    hit = sum(len(set(r["named"][:V.CAP]) & set(r["wrong"])) for r in L)
    return {"requests": len(Q), "named_something": len(L), "diagnosis": dict(collections.Counter(r["kind"] for r in Q)), "named_every_wrong_parameter": A.ratio(Q, lambda r: r["kind"] == "WRONG_ARGUMENTS" and set(r["wrong"]) <= set(r["named"][:V.CAP]), lambda r: True),
            "named_at_least_one": A.ratio(Q, lambda r: r["kind"] == "WRONG_ARGUMENTS" and bool(set(r["wrong"]) & set(r["named"][:V.CAP])), lambda r: True), "exact": A.ratio(Q, lambda r: set(r["wrong"]) == set(r["named"][:V.CAP]), lambda r: True),
            "parameter_precision": round(100 * hit / max(1, sum(len(r["named"][:V.CAP]) for r in L)), 1), "parameter_recall": round(100 * hit / sum(len(r["wrong"]) for r in Q), 1), "error_message_alone_named_one": A.ratio(Q, lambda r: bool(set(r["wrong"]) & set(V.from_error(r["item"], r["att"]))), lambda r: True)}


def main(agent, sets=("old", "new")):
    os.environ.setdefault("PYTHONHASHSEED", "0")
    R = [r for s in sets for r in load(agent, s)]
    P = [r for r in R if r["param"]]
    o = {"agent": agent, "pooled": summary(P), "localisation": localisation(P)}
    for s in sets:
        o[s] = summary([r for r in P if r["set"] == s])
    o["primary"] = {c: {**x, "decision": decide(x)} for c in ("R3-R1", "R4-R1") if (x := paired(P, *c.split("-"), 97.5))}
    o["leaks"] = sum(bool(V.leaks(r["item"], r["att"], y["r"]["hint"], (r["big"]["call"] or {}).get("arguments") if r["big"] and (r["big"]["call"] or {}).get("name") == r["att"]["call"]["name"] else {})) for r in P for a in ("R2", "R3", "R4") for y in r["arms"].get(a, []))
    (A.RES / f"P2_003_recovery_{agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    g = lambda q: f"{q['k']}/{q['n']}={float(q['pct'])} {q['ci']}" if q.get("n") else "-"  # noqa: E731
    for s in ("pooled", *(sets if len(sets) > 1 else ())):
        print("##", s, o[s]["requests"], "requests", o[s]["templates"], "templates")
        for a, v in o[s]["arms"].items():
            print(" ", a, {k: g(v[k]) for k in ("recovery", "after_error", "silent", "drop", "change or add", "silent change or add")}, v["changes"], v["parameter_changes"], "ran wrong", v["ran_but_wrong"], "tok", v["tokens"])
        print("  ", {c: {n: (y["diff"], y["ci"]) for n, y in v.items() if y} for c, v in o[s]["contrasts"].items() if v["all"]})
    print("LOC", {k: g(v) if isinstance(v, dict) and "pct" in v else v for k, v in o["localisation"].items()})
    print("PRIMARY", o["primary"], "leaks", o["leaks"])


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("old", "new"))
