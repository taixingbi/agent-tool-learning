"""Mistral on the stored P2-001 corrections (in-house, flagged, no injected outages).   (.venv-p2)
  stored.py ids       -> data/processed/p2_002/p2001_ids.json
  stored.py analyse   -> results/P2_002_verification_stored_p2001.json"""
import json
import sys

import stages as S

A = S.A
M = "mistral24b-4bit"


def rows():
    return [r for r in A.load("qwen1.5b") if r["source"] == "toolenv" and not r["injected"]]


def flagged(R):
    return [r for r in R if r["flag"] and r["arms"]]


def main(what):
    R = rows()
    FL = flagged(R)
    if what == "ids":
        ids = [r["id"] for r in FL if any(x and x["exec"] for x in r["arms"].values())]
        (S.D / "p2001_ids.json").write_text(json.dumps(ids))
        print(len(ids), "requests")
        return
    p = {r["key"]: r["p_yes"] for r in S.rd(f"check_{M}_p2001.jsonl")}
    sol = {r["key"]: r for r in S.rd(f"p2001/{M}_p2001_obs.jsonl")}
    sg = {r["key"]: r["ok"] for r in S.rd(f"p2001/{M}_p2001_gold.jsonl")}
    rec = {r["key"]: r for r in A.rd("qwen1.5b_recover_obs.jsonl")}
    for r in FL:
        for a, x in r["arms"].items():
            if x:
                y = rec[f"{r['id']}|{a}"]
                x["big"] = x["exec"] and p.get(S.vkey(r["id"], y), 0) >= .5
                x["big_agree"] = bool(x["exec"] and r["id"] in sol and A.same(y, sol[r["id"]]))
    rules = {"V0": lambda x: x["exec"], "V1": lambda x: x["judge"], "V2": lambda x: x["big"], "V3-7B": lambda x: x["judge+agree"], "agree-7B only": lambda x: x["agree"], "V3-strong": lambda x: x["big"] and x["big_agree"],
             "V3-mixed": lambda x: x["big"] and x["agree"], "agree-strong only": lambda x: x["big_agree"], "V1+V2": lambda x: x["judge"] and x["big"], "both agree": lambda x: x["agree"] and x["big_agree"]}
    X = []
    for r in FL:
        seen = set()
        for a in A.ORDER:
            x = r["arms"].get(a)
            k = json.dumps(x and x["call"], sort_keys=True)
            if x and x["exec"] and k not in seen:
                seen.add(k)
                X.append({**r, "x": x})
    o = {"requests": len(R), "flagged": len(FL), "distinct_executed_corrections": len(X), "candidates": {}, "pipeline": {}}
    for n, f in rules.items():
        ok, acc = (lambda r: r["x"]["ok"]), (lambda r, f=f: bool(f(r["x"])))
        P = [{**r, "x": next((r["arms"][a] for a in A.ORDER if r["arms"].get(a) and f(r["arms"][a])), None)} for r in FL]
        P = [r for r in P if r["x"]]
        o["candidates"][n] = {"precision": A.ratio(X, ok, acc), "recall": A.ratio(X, acc, ok), "false_acceptance": A.ratio(X, acc, lambda r: not r["x"]["ok"])}
        o["pipeline"][n] = {"precision": A.ratio(P, ok, lambda r: True), "right_per_100": round(100 * sum(r["x"]["ok"] for r in P) / len(R), 1)}
    H = [r for r in FL if r["id"] in sol]
    o["direct"] = {"mistral_all": A.ratio(H, lambda r: sg[r["id"]], lambda r: True), "mistral_call_ran": A.ratio(H, lambda r: sg[r["id"]], lambda r: sol[r["id"]]["obs"]["status"] == "ok"),
                   "7B_same_requests": A.ratio(H, lambda r: bool(r["solver_ok"]), lambda r: r["solver_ok"] is not None)}
    (A.RES / "P2_002_verification_stored_p2001.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    g = lambda q: f"{q['k']}/{q['n']}={q['pct']} {q['ci']}" if q.get("n") else "-"  # noqa: E731
    print({k: o[k] for k in ("requests", "flagged", "distinct_executed_corrections")})
    for n in rules:
        print(n, {k: g(v) for k, v in o["candidates"][n].items()}, "| pipe", g(o["pipeline"][n]["precision"]), o["pipeline"][n]["right_per_100"])
    print({k: g(v) for k, v in o["direct"].items()})


if __name__ == "__main__":
    main(sys.argv[1])
