"""Exploratory checks X1 and X2 (plan, amendment A3).  Stages: explore.py gen | verify (.venv-p2); execute and label with observe.py; explore.py report (.venv-p2)."""
import collections
import json
import sys

import analyze as A
import prompts as P
import run as R

D, K, AG, BIG = A.D, 4, "qwen1.5b", "qwen7b-4bit"


def flagged():
    first = {r["key"]: r for r in A.rd(f"{AG}_first_obs.jsonl")}
    vj = {r["key"]: r["p_yes"] for r in A.rd(f"{AG}_verify_{BIG}.jsonl")}
    return [k for k, r in first.items() if r["obs"]["status"] == "error" or vj[A.vkey(k, r)] < .5], first


def natural():
    return {i["item_id"]: i for i in A.rd("items_public.jsonl") if not i["split"].endswith("_injected")}


def gen():
    from engine import Engine
    by = natural()
    ids, first = flagged()
    ids = [k for k in ids if k in by]
    e = Engine(AG)
    for s in range(K):
        R.stage(D / f"{AG}_b5.jsonl", [{"key": f"{k}|B5.{s}", "messages": P.correction(by[k], first[k]), "tools": by[k]["tools"]} for k in ids], lambda js, s=s: R.act(e, js, .9, 11 + s))
    del e
    big = {r["key"]: r for r in A.rd(f"{BIG}_first_obs.jsonl")}
    ids = [k for k, r in big.items() if k in by and r["obs"]["status"] == "error"]
    e = Engine(BIG)
    R.stage(D / f"{BIG}_x2.jsonl", [{"key": k + "|B3n", "messages": P.correction(by[k], big[k]), "tools": by[k]["tools"]} for k in ids], lambda js: R.act(e, js))
    R.stage(D / f"{BIG}_x2.jsonl", [{"key": k + "|B1", "messages": P.base(by[k]), "tools": by[k]["tools"]} for k in ids], lambda js: R.act(e, js, .7, 7))


def verify():
    from engine import Engine
    by = natural()
    old = {r["key"] for r in A.rd(f"{AG}_verify_{BIG}.jsonl")}
    jobs = {}
    for r in A.rd(f"{AG}_b5_obs.jsonl"):
        k = r["key"].split("|")[0]
        v = A.vkey(k, r)
        if r["obs"]["status"] == "ok" and v not in old:
            jobs.setdefault(v, {"key": v, "messages": P.verifier(by[k], r), "tools": None})
    e = Engine(BIG)
    R.stage(D / f"{AG}_b5_verify.jsonl", list(jobs.values()), lambda js: [{"p_yes": o["p_yes"]} for o in e.run([e.render(j["messages"]) for j in js], score=("Yes", "No"))])


def report():
    by = natural()
    fg = {r["key"]: r["ok"] for r in A.rd(f"{AG}_first_gold.jsonl")}
    pj = {r["key"]: r["p_yes"] for n in (f"{AG}_verify_{BIG}.jsonl", f"{AG}_b5_verify.jsonl") for r in A.rd(n)}
    sol = {r["key"]: r for r in A.rd(f"{BIG}_first_obs.jsonl")}
    g = {r["key"]: r["ok"] for r in A.rd(f"{AG}_b5_gold.jsonl")}
    S = collections.defaultdict(list)
    for r in A.rd(f"{AG}_b5_obs.jsonl"):
        k = r["key"].split("|")[0]
        ok = r["obs"]["status"] == "ok"
        j = ok and pj[A.vkey(k, r)] >= .5
        a = ok and A.same(r, sol[k])
        S[k].append({"r": r, "ok": g[r["key"]], "exec": ok, "judge": j, "agree": a, "judge+agree": j and a})
    rows = []
    for k, ss in S.items():
        x = {"id": k, "group": by[k]["source"] + ":" + by[k]["group"], "source": by[k]["source"], "first_ok": fg[k], "any": any(s["ok"] for s in ss), "pick": {}}
        for u in ("exec", "judge", "agree", "judge+agree"):
            x["pick"][u] = next((s for s in ss if s[u]), None)
        c = collections.Counter(json.dumps(A.norm(s["r"]["call"]), sort_keys=True) for s in ss if s["exec"])
        t = c.most_common(1)[0] if c else (None, 0)
        x["pick"]["vote"] = next(s for s in ss if s["exec"] and json.dumps(A.norm(s["r"]["call"]), sort_keys=True) == t[0]) if t[1] >= 2 else None
        rows.append(x)

    def tab(R0):
        return {"flagged": len(R0), "any_of_4_right_when_first_wrong": A.ratio(R0, lambda r: r["any"], lambda r: not r["first_ok"]),
                **{u: A.ratio(R0, lambda r: r["pick"][u]["ok"], lambda r: r["pick"][u] is not None) for u in ("exec", "vote", "judge", "agree", "judge+agree")}}
    out = {"X1": {"pooled": tab(rows), **{s: tab([r for r in rows if r["source"] == s]) for s in ("toolenv", "bfcl", "apibank")}}, "X2": {}}
    big = {r["key"]: r for r in A.rd(f"{BIG}_x2_obs.jsonl")}
    bg = {r["key"]: r["ok"] for r in A.rd(f"{BIG}_x2_gold.jsonl")}
    sg = {r["key"]: r["ok"] for r in A.rd(f"{BIG}_first_gold.jsonl")}
    for s in ("pooled", "toolenv", "bfcl", "apibank"):
        q = [{"k": k.split("|")[0], "arm": k.split("|")[1], "ok": bg[k], "ran": r["obs"]["status"] == "ok", "rep": r["call"] == sol[k.split("|")[0]]["call"],
              "group": by[k.split("|")[0]]["source"] + ":" + by[k.split("|")[0]]["group"]} for k, r in big.items() if s in ("pooled", by[k.split("|")[0]]["source"])]
        out["X2"][s] = {a: {"repaired_wrong": A.ratio([r for r in q if r["arm"] == a], lambda r: r["ok"], lambda r: not sg[r["k"]]), "exec_precision": A.ratio([r for r in q if r["arm"] == a], lambda r: r["ok"], lambda r: r["ran"]),
                            "same_call_again": A.ratio([r for r in q if r["arm"] == a], lambda r: r["rep"], lambda r: True)} for a in ("B3n", "B1")}
    (A.RES / "P2_001_exploratory.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    {"gen": gen, "verify": verify, "report": report}[sys.argv[1]]()
