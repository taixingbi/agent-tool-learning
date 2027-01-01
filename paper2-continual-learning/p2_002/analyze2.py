"""P2-002 numbers -> results/P2_002_{arms,verification}_<agent>.json   (.venv-p2)   analyze2.py AGENT [--checker2 NAME]

Averages over samples: each sample of each arm is one row; intervals resample templates."""
import argparse
import collections
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import failures as F  # noqa: E402
import stages as S  # noqa: E402

A = S.A
ARMS = ("H0", "H1", "H2", "H3", "H4", "H4c", "H4o", "H5")
POOL = ("H2", "H3", "H4")                                       # arms whose corrections are verified
BIG7 = "qwen7b-4bit"


def load(agent, c2=None):
    it = S.items()
    first, fg = {r["key"]: r for r in S.rd(f"{agent}_first_obs.jsonl")}, {r["key"]: r for r in S.rd(f"{agent}_first_gold.jsonl")}
    ret, rg = {r["key"]: r for r in S.rd(f"{agent}_retry_obs.jsonl")}, {r["key"]: r["ok"] for r in S.rd(f"{agent}_retry_gold.jsonl")}
    chk = {m: {r["key"]: r["p_yes"] for r in S.rd(f"check_{m}.jsonl")} for m in (BIG7, c2) if m}
    sol = {m: {r["key"]: r for r in S.rd(f"{m}_first_obs.jsonl")} for m in (BIG7, c2) if m}
    sg = {m: {r["key"]: r["ok"] for r in S.rd(f"{m}_first_gold.jsonl")} for m in (BIG7, c2) if m}
    dg = {r["key"]: r for r in S.rd(f"{agent}_diag.jsonl")}

    def step(k, r, ok):
        x = {"ok": ok, "call": r["call"], "status": r["obs"]["status"], "text": r["text"], "s": r["s"], "tok": r["n_prompt"] + r["n_out"], "action": r.get("action"), "exec": r["obs"]["status"] == "ok", "p": {}, "agree": {}}
        for m in chk:
            x["p"][m] = {q: chk[m].get(S.vkey(k, r, q)) for q in S.QS}
            x["agree"][m] = bool(k in sol[m] and A.same(r, sol[m][k]))
        return x
    rows = []
    for k, r in first.items():
        ok = fg[k]["ok"]
        i = it[k]
        t = None if ok else A.ftype(r, i, None, fg[k]["gold_tool"])
        rows.append({"id": k, "item": i, "split": i["split"], "group": i["group"], "first": step(k, r, ok), "type": t, "err": r["obs"]["status"] == "error", "error_text": r["obs"]["error"], "gt": fg[k]["gold_tool"],
                     "flag": r["obs"]["status"] == "error" or chk[BIG7][S.vkey(k, r)] < .5, "solver": {m: (sol[m].get(k), sg[m].get(k)) for m in sol},
                     "arms": {a: [step(k, ret[f"{k}|{a}.{s}"], rg[f"{k}|{a}.{s}"]) for s in range(S.K) if f"{k}|{a}.{s}" in ret] for a in ARMS}, "diag": dg.get(k)})
    for r in rows:
        r["cat"] = None if r["first"]["ok"] else F.category(r)
    return rows


def flat(rows, arm):
    return [{**r, "x": x, "ch": F.change(r["first"]["call"], x["call"])} for r in rows for x in r["arms"][arm]]


def paired(rows, a, b, f=lambda x, r: x["ok"]):
    """Mean over samples per request, arm a minus arm b; templates resampled."""
    g = collections.defaultdict(list)
    for r in rows:
        if r["arms"][a] and r["arms"][b]:
            g[r["group"]].append(np.mean([f(x, r) for x in r["arms"][a]]) - np.mean([f(x, r) for x in r["arms"][b]]))
    if not g:
        return None
    s = np.array([[sum(v), len(v)] for v in g.values()])
    bs = s[np.random.default_rng(1).integers(0, len(s), (A.NB, len(s)))].sum(1)
    return {"n": int(s[:, 1].sum()), "diff": round(float(100 * s[:, 0].sum() / s[:, 1].sum()), 1), "ci": [round(float(v), 1) for v in np.percentile(100 * bs[:, 0] / bs[:, 1], [2.5, 97.5])]}


def arms(rows):
    W = [r for r in rows if not r["first"]["ok"]]
    FA = [r for r in rows if r["first"]["ok"] and r["flag"]]
    T = lambda r: True  # noqa: E731
    o = {"items": len(rows), "first_attempt": A.ratio(rows, lambda r: r["first"]["ok"], T), "wrong": len(W), "false_alarms": len(FA), "categories": dict(collections.Counter(r["cat"] for r in W)),
         "silent_wrong": sum(not r["err"] for r in W), "detection": {"precision": A.ratio(rows, lambda r: not r["first"]["ok"], lambda r: r["flag"]), "recall": A.ratio(rows, lambda r: r["flag"], lambda r: not r["first"]["ok"])}, "arms": {}, "vs_H2": {}}
    for a in ARMS:
        X = flat(W, a)
        if not X:
            continue
        ok = lambda r: r["x"]["ok"]  # noqa: E731
        o["arms"][a] = {"recovery": A.ratio(X, ok, T), "after_error": A.ratio(X, ok, lambda r: r["err"]), "silent": A.ratio(X, ok, lambda r: not r["err"]),
                        "by_category": {c: A.ratio(X, ok, lambda r, c=c: r["cat"] == c) for c in F.CATS}, "silent_parameter": A.ratio(X, ok, lambda r: r["cat"] == "parameter_grounding" and not r["err"]),
                        "identical": A.ratio(X, lambda r: r["ch"] == "identical", T), "changes": dict(collections.Counter(r["ch"] for r in X)), "right_when_changed": A.ratio(X, ok, lambda r: r["ch"] != "identical"),
                        "right_by_no_call": sum(ok(r) and r["x"]["call"] is None for r in X), "false_alarm_still_right": A.ratio(flat(FA, a), ok, T), "any_of_2": A.ratio(W, lambda r, a=a: any(x["ok"] for x in r["arms"][a]), T),
                        "seconds": round(float(np.mean([r["x"]["s"] for r in X])), 2), "tokens": round(float(np.mean([r["x"]["tok"] for r in X]))), "actions": dict(collections.Counter(str(r["x"]["action"]) for r in X)) if a.startswith(("H4", "H5")) else None,
                        "splits": {s: A.ratio(X, ok, lambda r, s=s: r["split"] == s) for s in ("fresh", "orders")}}
        o["vs_H2"][a] = {n: paired([r for r in W if f(r)], a, "H2") for n, f in {"all": T, "after_error": lambda r: r["err"], "silent": lambda r: not r["err"], **{c: (lambda r, c=c: r["cat"] == c) for c in F.CATS[:3]}}.items()}
        o["vs_H2"][a]["identical"] = paired(W, a, "H2", lambda x, r: F.change(r["first"]["call"], x["call"]) == "identical")
    return o


def rules(c2):
    ov = lambda x, m: (x["p"].get(m, {}).get("overall") or 0) >= .5  # noqa: E731
    four = lambda x, m: all((x["p"].get(m, {}).get(q) or 0) >= .5 for q in ("need", "tool", "args", "result"))  # noqa: E731
    r = {"V0": lambda x: True, "V1": lambda x: ov(x, BIG7), "V3-7B": lambda x: ov(x, BIG7) and x["agree"][BIG7], "agree-7B only": lambda x: x["agree"][BIG7], "V4-7B": lambda x: four(x, BIG7)}
    if c2:
        r |= {"V2": lambda x: ov(x, c2), "V3-strong": lambda x: ov(x, c2) and x["agree"][c2], "V3-mixed": lambda x: ov(x, c2) and x["agree"][BIG7], "agree-strong only": lambda x: x["agree"][c2], "V4-strong": lambda x: four(x, c2),
              "V1+V2": lambda x: ov(x, BIG7) and ov(x, c2), "both agree": lambda x: x["agree"][BIG7] and x["agree"][c2]}
    return {k: (lambda x, f=f: bool(x["exec"] and f(x))) for k, f in r.items()}


def pick(r, rule):
    """First accepted correction in a fixed order: H4, H3, H2, first samples before second ones."""
    for s in range(S.K):
        for a in ("H4", "H3", "H2"):
            if len(r["arms"][a]) > s and rule(r["arms"][a][s]):
                return r["arms"][a][s]
    return None


def verification(rows, c2=None):
    o = {"candidates": {}, "pipeline": {}, "first_attempts": {}, "direct": {}}
    FL = [r for r in rows if r["flag"] and r["arms"]["H2"]]
    X = []
    for r in FL:                                                 # one row per distinct correction of a request
        seen = set()
        for a in POOL:
            for x in r["arms"][a]:
                k = json.dumps(x["call"], sort_keys=True)
                if x["exec"] and k not in seen:
                    seen.add(k)
                    X.append({**r, "x": x})
    o["distinct_executed_corrections"] = len(X)
    for n, f in rules(c2).items():
        ok, acc = (lambda r: r["x"]["ok"]), (lambda r, f=f: f(r["x"]))
        o["candidates"][n] = {"precision": A.ratio(X, ok, acc), "recall": A.ratio(X, acc, ok), "false_acceptance": A.ratio(X, acc, lambda r: not r["x"]["ok"]), "false_rejection": A.ratio(X, lambda r, acc=acc: not acc(r), ok)}
        P_ = [{**r, "x": pick(r, f)} for r in FL]
        P_ = [r for r in P_ if r["x"]]
        o["pipeline"][n] = {"precision": A.ratio(P_, ok, lambda r: True), "real_repairs": A.ratio(P_, lambda r: r["x"]["ok"] and not r["first"]["ok"], lambda r: True), "coverage_of_flagged": A.ratio(FL, lambda r, f=f: pick(r, f) is not None, lambda r: True),
                            "right_per_100": round(100 * sum(r["x"]["ok"] for r in P_) / len(rows), 1), "templates_right": len({r["group"] for r in P_ if r["x"]["ok"]}), "precision_fresh": A.ratio(P_, ok, lambda r: r["split"] == "fresh"), "precision_orders": A.ratio(P_, ok, lambda r: r["split"] == "orders")}
        o["first_attempts"][n] = A.ratio(rows, lambda r: r["first"]["ok"], lambda r, f=f: f(r["first"]))
    for m in (BIG7, c2):
        if m:
            h = lambda r, m=m: r["solver"][m][0] is not None  # noqa: E731
            ran = lambda r, m=m, h=h: h(r) and r["solver"][m][0]["obs"]["status"] == "ok"  # noqa: E731
            good = lambda r, m=m: r["solver"][m][1]  # noqa: E731
            o["direct"][m] = {"all_requests": A.ratio(rows, good, h), "flagged": A.ratio(FL, good, h), "flagged_call_ran": A.ratio(FL, good, ran), "right_per_100_from_flagged": round(100 * sum(bool(h(r) and ran(r) and good(r)) for r in FL) / len(rows), 1),
                              "wrong_first_attempts": A.ratio([r for r in rows if not r["first"]["ok"]], good, h)}
    return o, X


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("agent")
    ap.add_argument("--checker2")
    a = ap.parse_args()
    R = load(a.agent, a.checker2)
    o = arms(R)
    (A.RES / f"P2_002_arms_{a.agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    v, _ = verification(R, a.checker2)
    (A.RES / f"P2_002_verification_{a.agent}.json").write_text(json.dumps(v, indent=1, default=float) + "\n")
    f = lambda x: "-" if not x or x.get("pct") is None else f"{x['k']}/{x['n']}={x['pct']} {x['ci']}"  # noqa: E731
    print({k: (f(v_) if isinstance(v_, dict) and "pct" in v_ else v_) for k, v_ in o.items() if k not in ("arms", "vs_H2")})
    for n, x in o["arms"].items():
        print(n, {k: f(x[k]) for k in ("recovery", "after_error", "silent", "silent_parameter", "identical", "right_when_changed", "false_alarm_still_right", "any_of_2")}, "nocall", x["right_by_no_call"], x["seconds"], x["tokens"], x["actions"])
        print("   ", {c: f(y) for c, y in x["by_category"].items()}, "vsH2", {c: (y["diff"], y["ci"]) for c, y in o["vs_H2"][n].items() if y})
    print("distinct", v["distinct_executed_corrections"])
    for n in v["candidates"]:
        print(n, "cand", {k: f(y) for k, y in v["candidates"][n].items()}, "| pipe", {k: (f(y) if isinstance(y, dict) else y) for k, y in v["pipeline"][n].items()}, "| first", f(v["first_attempts"][n]))
    print({m: {k: (f(y) if isinstance(y, dict) else y) for k, y in d.items()} for m, d in v["direct"].items()})
