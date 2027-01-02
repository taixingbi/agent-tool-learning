"""P2-004 numbers (.venv-p2) -> results/P2_004_<part>.json        scores.py recovery | verification
Rules are fixed in reports/P2_004_analysis_plan.md. Every interval resamples templates."""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpu as G  # noqa: E402
import hints as H  # noqa: E402
import recovery as Z  # noqa: E402  (P2-003: change, effect)

A, V, S, C = H.A, H.V, H.S, H.C
ARMS = ("R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7")
NB, LEVEL = 10000, 100 - 5 / 3          # three primary comparisons: 98.3% intervals
RES = H.P and G.HERE.parent / "results"
T = lambda r: True  # noqa: E731
CHALLENGE = {"B3_": "dates and times", "B5_": "email filters", "H2_": "email filters", "B4_": "metric windows", "H03_": "aggregation and date range", "H04_": "aggregation and date range", "H08_": "unit conversion", "B2_": "arithmetic"}


def load(d, source, agent=None):
    """First attempts of `source` in set d, with the retries of `agent` (default: itself)."""
    agent = agent or source
    it = {i["item_id"]: i for i in G.rd(d, "items_public")}
    first, gold = G.by(d, f"{source}_first_obs"), G.by(d, f"{source}_first_gold")
    oth, og = G.by(d, f"{G.localiser(source)}_first_obs"), G.by(d, f"{G.localiser(source)}_first_gold")
    wp, n = G.by(d, f"{source}_wrongparams"), G.name(agent, source)
    ret, rg = G.by(d, f"{n}_obs"), G.by(d, f"{n}_gold")
    chk = {r["key"]: r["p_yes"] for r in G.rd(d, f"check_{G.localiser(source)}")}
    rows = []
    for k, r in first.items():
        b, w = oth.get(k), wp.get(k)
        x = {"id": f"{d}/{k}", "set": d, "item": it[k], "group": it[k]["group"], "family": it[k]["family"], "att": r, "ok": gold[k]["ok"], "gt": gold[k]["gold_tool"], "err": r["obs"]["status"] == "error", "other": b,
             "other_ok": og[k]["ok"] if k in og else None, "alarm": C.alarm(r, b) if b else None, "param": bool(w and w["wrong"]), "wrong": w and w["wrong"], "ref": w and w["ref"], "p": chk.get(S.vkey(k, r)), "arms": {}}
        x["type"] = None if x["ok"] else A.ftype(r, it[k], None, x["gt"])
        x["challenge"] = next((v for p, v in CHALLENGE.items() if x["family"].startswith(p)), "other")
        if x["param"]:
            x["need"] = "drop" if all(q not in x["ref"]["arguments"] for q in x["wrong"]) else "value"
        for a in ARMS:
            y = [(ret[q], rg[q]["ok"]) for s in (0, 1) if (q := f"{k}|{a}.{s}") in ret and q in rg]
            if y:
                x["arms"][a] = [{"r": q, "ok": o, "call": q["call"], "run": q["obs"]["status"] == "ok", "p": chk.get(S.vkey(k, q)), "match": bool(b and A.same(q, b)), "change": Z.change(r["call"], q["call"])} for q, o in y]
        rows.append(x)
    return rows


def boot(groups, stat, level=95):
    """groups: array templates x columns of sums; stat maps summed columns to a number."""
    a = np.asarray(groups, float)
    s = a[np.random.default_rng(1).integers(0, len(a), (NB, len(a)))].sum(1)
    with np.errstate(all="ignore"):
        v = stat(s.T)
    q = (100 - level) / 2
    return [round(float(x), 1) for x in np.nanpercentile(v, [q, 100 - q])]


def rate(rows, arm, f=T, ok=lambda y: y["ok"]):
    g = collections.defaultdict(lambda: [0.0, 0])
    for r in rows:
        if arm in r["arms"] and f(r):
            g[r["group"]][0] += np.mean([bool(ok(y)) for y in r["arms"][arm]])
            g[r["group"]][1] += 1
    if not g:
        return None
    a = np.array(list(g.values()))
    return {"n": int(a[:, 1].sum()), "templates": len(a), "right": round(float(a[:, 0].sum()), 1), "pct": round(float(100 * a[:, 0].sum() / a[:, 1].sum()), 1), "ci": boot(a, lambda s: 100 * s[0] / s[1])}


def paired(rows, a, b, level=95, f=T, other=None):
    """Mean difference a - b over requests that have both arms. other: {id: row} of a second agent -> difference of differences."""
    g = collections.defaultdict(lambda: [0.0, 0])
    m = lambda r, x: np.mean([y["ok"] for y in r["arms"][x]])  # noqa: E731
    for r in rows:
        if a in r["arms"] and b in r["arms"] and f(r):
            d = m(r, a) - m(r, b)
            if other is not None:
                o = other.get(r["id"])
                if not o or a not in o["arms"] or b not in o["arms"]:
                    continue
                d -= m(o, a) - m(o, b)
            g[r["group"]][0] += d
            g[r["group"]][1] += 1
    if not g:
        return None
    z = np.array(list(g.values()))
    return {"n": int(z[:, 1].sum()), "templates": len(z), "diff": round(float(100 * z[:, 0].sum() / z[:, 1].sum()), 1), "ci": boot(z, lambda s: 100 * s[0] / s[1], level), "level": round(level, 1)}


def decide(c):
    """Registered rule for a primary comparison."""
    if not c:
        return "NOT RUN"
    lo, hi, d = *c["ci"], c["diff"]
    return "GO" if d >= 10 and lo > 0 else "NO-GO" if hi < 10 else "CONDITIONAL GO" if lo > 0 else "INCONCLUSIVE"


def limit(s):
    """Registered reading of what limits recovery. s: summary of one agent on one pool."""
    a, c = s["arms"], s["contrasts"]
    o = []
    if (x := c.get("R6-R4")) and x["diff"] >= 10 and x["ci"][0] > 0:
        o.append("feedback")
    if "R7" in a and a["R7"]["all"]["pct"] < 80:
        o.append("task or format")
    if "R6" in a and "R7" in a and a["R6"]["all"]["pct"] < 50 and a["R7"]["all"]["pct"] >= 80:
        o.append("capability")
    return o


def summary(P):
    o = {"failures": len(P), "templates": len({r["group"] for r in P}), "silent": sum(not r["err"] for r in P), "arms": {}, "contrasts": {}}
    sub = {"all": T, "error": lambda r: r["err"], "silent": lambda r: not r["err"], "drop": lambda r: r["need"] == "drop", "value": lambda r: r["need"] == "value",
           **{c: (lambda r, c=c: r["challenge"] == c) for c in sorted({r["challenge"] for r in P})}}
    for a in ARMS:
        X = [(r, y) for r in P for y in r["arms"].get(a, [])]
        if not X:
            continue
        pc = [Z.effect(r, y) for r, y in X if y["change"] == "parameters changed"]
        o["arms"][a] = {**{n: rate(P, a, f) for n, f in sub.items()}, "retries": len(X), "changes": dict(collections.Counter(y["change"] for _, y in X)), "changed_a_wrong_parameter": sum(p["touched_wrong"] for p in pc), "changed_a_right_parameter": sum(p["touched_right"] for p in pc),
                        "error_after_retry": sum(y["r"]["obs"]["status"] == "error" for _, y in X), "tokens": round(float(np.mean([y["r"]["n_prompt"] + y["r"]["n_out"] for _, y in X])))}
    for a, b in (("R4", "R1"), ("R6", "R1"), ("R6", "R4"), ("R7", "R6"), ("R3", "R1"), ("R4", "R3"), ("R5", "R1"), ("R2", "R1"), ("R1", "R0")):
        if (x := paired(P, a, b)):
            o["contrasts"][f"{a}-{b}"] = {**x, "parts": {n: paired(P, a, b, f=f) for n, f in sub.items() if n != "all"}}
    o["limited_by"] = limit(o)
    return o


def localisation(P):
    Q = [(r, *C.practical(r["item"], r["att"], r["other"]["call"])[:2]) for r in P if r["other"]]
    n = max(1, len(Q))
    named = [(set(r["wrong"]), set(p[:V.CAP])) for r, k, p in Q if k == "WRONG_ARGUMENTS"]
    return {"failures": len(Q), "diagnosis": dict(collections.Counter(k for _, k, _ in Q)), "named_a_wrong_one_pct": round(100 * sum(bool(w & p) for w, p in named) / n, 1), "named_all_pct": round(100 * sum(w <= p for w, p in named) / n, 1), "exact_pct": round(100 * sum(w == p for w, p in named) / n, 1)}


def cluster(pairs, by="family", level=95):
    """Mean of a 0/1 or -1/0/1 value in percent, resampling `by`. pairs: [(row, value)]. Also the smallest mean after leaving one cluster out."""
    g = collections.defaultdict(list)
    for r, v in pairs:
        g[r[by]].append(float(v))
    if len(g) < 2:
        return None
    z = np.array([[sum(v), len(v)] for v in g.values()])
    s = z.sum(0)
    return {"n": int(s[1]), "clusters": len(z), "diff": round(float(100 * s[0] / s[1]), 1), "ci": boot(z, lambda s: 100 * s[0] / s[1], level), "leave_one_out_min": round(float(min(100 * (s[0] - a) / (s[1] - n) for a, n in z)), 1), "clusters_above_zero": int((z[:, 0] > 0).sum())}


def checks(own, big):
    """Exploratory, added after the primary results were seen: robustness of the gains, and whether repair beats simply asking the stronger model."""
    y = lambda r, a: np.mean([v["ok"] for v in r["arms"][a]])  # noqa: E731
    both = lambda P, a, b: [r for r in P if a in r["arms"] and b in r["arms"]]  # noqa: E731
    bi, o = {r["id"]: r for r in own}, {"by_family": {}, "use_the_other_answer": {}}
    for n, P, a, b in (("7B R4-R1", own, "R4", "R1"), ("7B R6-R1", own, "R6", "R1"), ("Mistral R6-R1", big, "R6", "R1")):
        o["by_family"][n] = cluster([(r, y(r, a) - y(r, b)) for r in both(P, a, b)])
    for n, P, a in (("7B R4", own, "R4"), ("Mistral R1", big, "R1"), ("Mistral R6", big, "R6")):
        R = [r for r in P if a in r["arms"] and r["other"]]
        if R:
            o["use_the_other_answer"][n] = {"n": len(R), "repaired": float(sum(y(r, a) for r in R)), "mistral_first_answer_right": sum(bool(r["other_ok"]) for r in R), "answer_minus_repair": cluster([(r, bool(r["other_ok"]) - y(r, a)) for r in R], "group")}
    for a in ("R1", "R6"):
        R = [r for r in big if a in r["arms"] and a in bi[r["id"]]["arms"]]
        if R:
            o[f"same requests, {a}: Mistral minus 7B"] = {"7b": float(sum(y(bi[r["id"]], a) for r in R)), "mistral": float(sum(y(r, a) for r in R)), **(cluster([(r, y(r, a) - y(bi[r["id"]], a)) for r in R], "group") or {})}
    return o


def rows(source, agent=None, sets=("s2", "s3")):
    out = [r for d in sets if G.rd(d, f"{source}_first_gold") for r in load(d, source, agent)]
    assert len({r["id"] for r in out}) == len(out)          # the generator repeats item ids across sets, so ids carry the set name
    return out


def recovery():
    Q, B, L = "qwen7b-4bit", G.BIG, "qwen1.5b"
    own, big, small = ([r for r in rows(Q, a) if r["param"]] for a in (Q, B, L))
    o = {"first_attempts": {}, "own_7b": summary(own), "mistral_on_7b": summary(big), "small_on_7b": summary(small), "localisation_7b": localisation(own)}
    for a in (Q, B, L):
        R = rows(a)
        X = {d: [r for r in R if r["set"] == d] for d in ("s2", "s3")}
        for n, X in ({"all": R, **X} if a == Q else {"s2": X["s2"]}).items():               # the others answered only 7B's failures in S3: no accuracy from those
            if X:
                o["first_attempts"][f"{a}:{n}"] = {"right": A.ratio(X, lambda r: r["ok"], T), "types": dict(collections.Counter(r["type"] for r in X if r["type"])), "parameter_failures": sum(r["param"] for r in X), "parameter_failure_templates": len({r["group"] for r in X if r["param"]})}
    pb = [r for r in rows(B) if r["param"]]
    o["own_mistral"] = summary(pb) if any(r["arms"] for r in pb) else {"failures": len(pb), "arms": {}}
    bi = {r["id"]: r for r in own}
    o["capability"] = {"R6-R1, Mistral minus 7B": paired(big, "R6", "R1", other=bi), "R7-R1, Mistral minus 7B": paired(big, "R7", "R1", other=bi)}
    pr = {"P1 7B, R4-R1": paired(own, "R4", "R1", LEVEL), "P2 7B, R6-R1": paired(own, "R6", "R1", LEVEL), "P3 Mistral on 7B failures, R6-R1": paired(big, "R6", "R1", LEVEL)}
    o["primary"] = {k: {**(v or {}), "decision": decide(v)} for k, v in pr.items()}
    for r in own:                                                                       # audit: no checker value may leak into a practical hint
        c = r["other"] and r["other"]["call"]
        if c and c.get("name") == r["att"]["call"]["name"]:
            assert not any(V.leaks(r["item"], r["att"], y["r"]["hint"], c["arguments"]) for a in ("R3", "R4") for y in r["arms"].get(a, [])), r["id"]
    o["exploratory_checks"] = checks(own, big)
    save("recovery", o)
    for n in ("own_7b", "mistral_on_7b", "small_on_7b", "own_mistral"):
        s = o[n]
        print("##", n, s["failures"], "failures", s.get("templates"), "templates, silent", s.get("silent"), "limited by", s.get("limited_by"))
        for a, v in s["arms"].items():
            print("  ", a, {k: (x["pct"], x["ci"], x["n"]) for k, x in v.items() if isinstance(x, dict) and x and "pct" in x}, v["changes"], "wrong/right param changed", v["changed_a_wrong_parameter"], v["changed_a_right_parameter"], "of", v["retries"], "tok", v["tokens"])
        print("  ", {k: (x["diff"], x["ci"], x["n"]) for k, x in s.get("contrasts", {}).items()})
    print(json.dumps({k: o[k] for k in ("primary", "capability", "localisation_7b", "exploratory_checks")}, indent=0))
    for k, v in o["first_attempts"].items():
        print(k, v["right"]["k"], "/", v["right"]["n"], v["types"], v["parameter_failures"], v["parameter_failure_templates"])


def save(n, o):
    (RES / f"P2_004_{n}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")


def exact(k, n, level=95):
    """Clopper-Pearson interval in percent, by bisection."""
    from math import comb
    if not n:
        return None
    cdf = lambda p, m: sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(m + 1))  # noqa: E731
    al = (100 - level) / 200

    def solve(f):
        a, b = 0.0, 1.0
        for _ in range(50):
            a, b = (a, (a + b) / 2) if f((a + b) / 2) else ((a + b) / 2, b)
        return round(100 * a, 1)
    return [0.0 if k == 0 else solve(lambda p: 1 - cdf(p, k - 1) > al), 100.0 if k == n else solve(lambda p: cdf(p, k) < al)]


def grounded(item, call):
    from grounding import grounded as g
    return g(item, call)


RULES = {"runs": lambda r, y: y["run"], "runs, values found in the request": lambda r, y: y["run"] and grounded(r["item"], y["call"]), "match": lambda r, y: y["run"] and y["match"], "approval": lambda r, y: y["run"] and (y["p"] or 0) >= .5,
         "match and approval (V3)": lambda r, y: y["run"] and y["match"] and (y["p"] or 0) >= .5, "no call, and the other model makes none either": lambda r, y: y["call"] is None and y["match"]}


def verification():
    o = {}
    for src in ("qwen7b-4bit", G.BIG):
        for d in ("s2", "s3"):
            X = load(d, src) if G.rd(d, f"{src}_first_gold") else []
            X = [r for r in X if r["other"]]
            if not X:
                continue
            chosen = len(X) < len(G.rd(d, f"{src}_first_gold")) or len(X) < len(G.rd(d, f"{G.localiser(src)}_first_gold"))       # the other model answered only known failures: no detection numbers
            bad, u = (lambda r: not r["ok"]), {"pool": "known failures" if chosen else "all requests", "requests": len(X), "right": A.ratio(X, lambda r: r["ok"], T), "other_right": A.ratio(X, lambda r: r["other_ok"], T), "detection": {}, "corrections": {}}
            D = {"error": lambda r: r["err"], "different answer": lambda r: not A.same(r["att"], r["other"]), "error or different answer": lambda r: r["alarm"]}
            if all(r["p"] is not None for r in X):
                D |= {"verifier says no": lambda r: r["p"] < .5, "error or verifier says no": lambda r: r["err"] or r["p"] < .5}
            for n, f in ({} if chosen else D).items():
                u["detection"][n] = {"alarms": sum(map(f, X)), "precision": A.ratio(X, bad, f), "recall": A.ratio(X, f, bad), "silent_recall": A.ratio(X, f, lambda r: bad(r) and not r["err"]), "false_alarm_rate": A.ratio(X, f, lambda r: r["ok"]), "missed_rate": A.ratio(X, lambda r, f=f: not f(r), bad)}
            for a in ("R1", "R4"):
                Y = [r for r in X if r["alarm"] and a in r["arms"]]
                if not Y:
                    continue
                full = not chosen and len(Y) == sum(bool(r["alarm"]) for r in X)
                u["corrections"][a] = {"alarmed": sum(bool(r["alarm"]) for r in X), "retried": len(Y), "chosen_by_detector": full, "rules": {}}
                for n, f in RULES.items():
                    if n in ("approval", "match and approval (V3)") and any(y["p"] is None and y["run"] and (y["match"] or n == "approval") for r in Y for y in r["arms"][a]):
                        continue
                    acc = [(r, y) for r in Y if (y := next((y for y in r["arms"][a] if f(r, y)), None))]
                    k = sum(y["ok"] for _, y in acc)
                    fix = [(r, y) for r, y in acc if y["ok"] and not r["ok"]]
                    u["corrections"][a]["rules"][n] = {"accepted": len(acc), "right": k, "precision": round(100 * k / len(acc), 1) if acc else None, "exact_ci": exact(k, len(acc)), "coverage_pct": round(100 * len(acc) / len(Y), 1), "genuine_repairs": len(fix), "parameter_repairs": sum(r["param"] for r, _ in fix),
                                                       "templates": len({r["group"] for r, _ in fix}), "per_100_requests": round(100 * len(fix) / len(X), 1) if full else None}
            o[f"{src}:{d}"] = u
    save("verification", o)
    q = lambda v: f"{v['k']}/{v['n']}={v['pct']} {v['ci']}" if isinstance(v, dict) else v  # noqa: E731
    for k, u in o.items():
        print("##", k, u["requests"], "right", q(u["right"]), "other model right", q(u["other_right"]))
        for n, v in u["detection"].items():
            print("   D", n, {a: q(b) for a, b in v.items()})
        for a, v in u["corrections"].items():
            print("   C", a, {x: v[x] for x in v if x != "rules"})
            for n, w in v["rules"].items():
                print("      ", n, w)


if __name__ == "__main__":
    {"recovery": recovery, "verification": verification}[sys.argv[1]]()
