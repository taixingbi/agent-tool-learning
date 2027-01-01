"""All P2-001 numbers from the stored stage files -> results/P2_001_<agent>.json.  .venv-p2/bin/python .../analyze.py qwen1.5b"""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = Path(os.environ.get("P2_DATA", str(ROOT / "data/processed/p2")))
RES = ROOT / "paper2-continual-learning/results"
ARMS = ("B1", "B2", "B3n", "B3")
ORDER = ("B3", "B3n", "B2", "B1")
RULES = ("exec", "self", "judge", "agree", "judge+agree")
NB = 2000
TEXT = {"post_tweet", "send_message", "comment", "create_ticket", "resolve_ticket", "edit_ticket", "echo", "add_contact", "contact_customer_support"}


def rd(n):
    return [json.loads(x) for x in open(D / n)]


def vkey(k, r):
    return k + "|" + json.dumps([r["call"], r["obs"]["status"]] if r["call"] else [None, r["text"]], sort_keys=True)


def norm(v):
    return v.strip().lower() if isinstance(v, str) else float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else \
        {k: norm(x) for k, x in v.items()} if isinstance(v, dict) else [norm(x) for x in v] if isinstance(v, list) else v


def same(a, b):
    """Two executed steps are equivalent: same tool and either the same arguments or, for a read, the same result. Uses run-time facts only."""
    if a["call"] is None or b["call"] is None:
        return a["call"] is None and b["call"] is None
    if a["obs"]["status"] != "ok" or b["obs"]["status"] != "ok" or a["call"]["name"] != b["call"]["name"]:
        return False
    return norm(a["call"]["arguments"]) == norm(b["call"]["arguments"]) or \
        (not a["obs"]["state_changed"] and not b["obs"]["state_changed"] and a["obs"]["result"] == b["obs"]["result"])


def ftype(r, item, gold, gt):
    """Failure category of a wrong step; uses the reference tool, so for reporting only."""
    c = r["call"]
    if c is None:
        return "missed call"
    if gt is None:
        return "call when none fits"
    names = {t["function"]["name"]: t["function"] for t in item["tools"]}
    if c["name"] not in names:
        return "unreadable or unknown tool"
    if c["name"] != gt:
        return "wrong tool"
    if set(names[gt]["parameters"].get("required", [])) - set(c["arguments"] or {}):
        return "missing arguments"
    return "wrong arguments"


def ratio(rows, num, den, groups=None):
    """Share with a bootstrap interval that resamples groups."""
    g = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if den(r):
            g[r["group"]][0] += bool(num(r))
            g[r["group"]][1] += 1
    a = np.array(list(g.values()), float).reshape(-1, 2)
    n = int(a[:, 1].sum())
    if not n:
        return {"n": 0, "pct": None, "ci": None, "groups": 0}
    rng = np.random.default_rng(1)
    s = a[rng.integers(0, len(a), (NB, len(a)))].sum(1)
    b = 100 * s[:, 0] / np.maximum(s[:, 1], 1)
    return {"n": n, "k": int(a[:, 0].sum()), "pct": round(100 * a[:, 0].sum() / n, 1), "ci": [round(float(x), 1) for x in np.percentile(b[s[:, 1] > 0], [2.5, 97.5])], "groups": len(a)}


def pdiff(rows, A, B, ok):
    """Precision of rule A minus rule B, same bootstrap draws."""
    g = collections.defaultdict(lambda: np.zeros(4))
    for r in rows:
        v = g[r["group"]]
        for j, f in ((0, A), (2, B)):
            if f(r):
                v[j] += ok(r)
                v[j + 1] += 1
    a = np.array(list(g.values()))
    rng = np.random.default_rng(1)
    f = lambda s: 100 * (s[..., 0] / np.maximum(s[..., 1], 1) - s[..., 2] / np.maximum(s[..., 3], 1))  # noqa: E731
    s = a[rng.integers(0, len(a), (NB, len(a)))].sum(1)
    s = s[(s[:, 1] > 0) & (s[:, 3] > 0)]
    return {"diff": round(float(f(a.sum(0))), 1), "ci": [round(float(x), 1) for x in np.percentile(f(s), [2.5, 97.5])]}


def load(agent, judge="qwen7b-4bit"):
    items = {i["item_id"]: i for i in rd("items_public.jsonl")}
    first = {r["key"]: r for r in rd(f"{agent}_first_obs.jsonl")}
    fg = {r["key"]: r for r in rd(f"{agent}_first_gold.jsonl")}
    vj = {r["key"]: r["p_yes"] for r in rd(f"{agent}_verify_{judge}.jsonl")}
    vs = {r["key"]: r["p_yes"] for r in rd(f"{agent}_verify_{agent}.jsonl")}
    sol = {r["key"]: r for r in rd(f"{judge}_first_obs.jsonl")} if (D / f"{judge}_first_obs.jsonl").exists() else {}
    sg = {r["key"]: r["ok"] for r in rd(f"{judge}_first_gold.jsonl")} if sol else {}
    rec, rg = {r["key"]: r for r in rd(f"{agent}_recover_obs.jsonl")}, {r["key"]: r["ok"] for r in rd(f"{agent}_recover_gold.jsonl")}

    def step(k, r, ok):
        e, v = r["obs"]["status"] == "ok", vkey(k, r)
        j, s, a = vj.get(v), vs.get(v), same(r, sol[k]) if k in sol else None
        nocall = r["call"] is None
        base = e or nocall
        return {"ok": ok, "status": r["obs"]["status"], "call": r["call"], "nocall": nocall, "changed": r["obs"]["state_changed"], "pj": j, "ps": s, "s": r["s"],
                "tok": r["n_prompt"] + r["n_out"], "exec": e, "self": e and s is not None and s >= .5, "judge": e and j is not None and j >= .5,
                "agree": bool(e and a), "judge+agree": bool(e and a and j is not None and j >= .5), "nocall_judge": nocall and base and j is not None and j >= .5,
                "nocall_agree": bool(nocall and a), "cause": r.get("cause"), "excluded": r.get("excluded")}
    rows = []
    for k, r in first.items():
        it = items[k]
        ok = fg[k]["ok"]
        f = step(k, r, ok)
        x = {"id": k, "source": it["source"], "injected": it["split"].endswith("_injected"), "group": it["source"] + ":" + it["group"], "family": it["family"], "item": it, "first": f,
             "gt": fg[k]["gold_tool"], "type": None if ok else ftype(r, it, None, fg[k]["gold_tool"]), "err": r["obs"]["status"] == "error",
             "flag": r["obs"]["status"] == "error" or f["pj"] < .5, "solver_ok": sg.get(k), "solver": sol.get(k)}
        x["arms"] = {a: step(k, rec[f"{k}|{a}"], rg[f"{k}|{a}"]) for a in ARMS if f"{k}|{a}" in rec}
        if x["arms"] and "B2" not in x["arms"]:
            x["arms"]["B2"] = None                          # no tool to exclude after a missed call
        rows.append(x)
    return rows


def b4(r, rule="judge"):
    """First correction the verifier accepts; number of attempts used."""
    n = 0
    for a in ORDER:
        s = r["arms"].get(a)
        if s is None:
            continue
        n += 1
        if s[rule]:
            return s, n
    return None, n


def block(R):
    """Every measure for one set of rows."""
    o = {"items": len(R), "groups": len({r["group"] for r in R})}
    o["first_attempt"] = ratio(R, lambda r: r["first"]["ok"], lambda r: True)
    o["solver_first_attempt"] = ratio(R, lambda r: r["solver_ok"], lambda r: r["solver_ok"] is not None)
    o["failure_types"] = dict(collections.Counter(r["type"] for r in R if r["type"]).most_common())
    o["silent_share_of_failures"] = ratio(R, lambda r: not r["err"], lambda r: not r["first"]["ok"])
    o["wrong_step_changed_state"] = ratio(R, lambda r: r["first"]["changed"], lambda r: not r["first"]["ok"])
    det = {"error": lambda r: r["err"], "self_check": lambda r: r["err"] or r["first"]["ps"] < .5, "judge": lambda r: r["flag"],
           "disagree": lambda r: r["err"] or not (r["first"]["agree"] or r["first"]["nocall_agree"])}
    o["detection"] = {n: {"precision": ratio(R, lambda r: not r["first"]["ok"], f), "recall": ratio(R, f, lambda r: not r["first"]["ok"]),
                          "false_alarm_rate": ratio(R, f, lambda r: r["first"]["ok"])} for n, f in det.items()}
    o["recovery"] = {}
    for a in ARMS:
        has = lambda r, a=a: r["arms"].get(a) is not None  # noqa: E731
        ok = lambda r, a=a: r["arms"][a]["ok"]  # noqa: E731
        o["recovery"][a] = {
            "all_wrong": ratio(R, ok, lambda r: not r["first"]["ok"] and has(r)),
            "after_error": ratio(R, ok, lambda r: not r["first"]["ok"] and r["err"] and has(r)),
            "silent": ratio(R, ok, lambda r: not r["first"]["ok"] and not r["err"] and has(r)),
            "false_alarm_kept_right": ratio(R, ok, lambda r: r["first"]["ok"] and r["flag"] and has(r)),
            "same_call_again": ratio(R, lambda r: r["arms"][a]["call"] == r["first"]["call"], has),
            "believes_success_but_wrong": ratio(R, lambda r: not ok(r), lambda r: has(r) and r["flag"] and r["arms"][a]["self"]),
            "seconds": round(float(np.mean([r["arms"][a]["s"] for r in R if has(r)] or [0])), 2), "tokens": round(float(np.mean([r["arms"][a]["tok"] for r in R if has(r)] or [0])))}
    o["any_arm_repairs"] = ratio(R, lambda r: any(s and s["ok"] for s in r["arms"].values()), lambda r: not r["first"]["ok"])
    o["labels"] = {}
    for a in ARMS:
        o["labels"][a] = {}
        for u in RULES:
            acc = lambda r, a=a, u=u: r["flag"] and r["arms"].get(a) is not None and r["arms"][a][u]  # noqa: E731
            p = ratio(R, lambda r: r["arms"][a]["ok"], acc)
            p["pair"] = ratio(R, lambda r: r["arms"][a]["ok"] and not r["first"]["ok"], acc)
            p["right_per_100_requests"] = round(100 * (p.get("k") or 0) / len(R), 1)
            p["share_of_right_corrections_kept"] = ratio(R, acc, lambda r: r["flag"] and r["arms"].get(a) is not None and r["arms"][a]["ok"])
            o["labels"][a][u] = p
    o["b4"] = {}
    for u in RULES:
        acc = lambda r, u=u: r["flag"] and r["arms"] and b4(r, u)[0] is not None  # noqa: E731
        p = ratio(R, lambda r: b4(r, u)[0]["ok"], acc)
        p["pair"] = ratio(R, lambda r: b4(r, u)[0]["ok"] and not r["first"]["ok"], acc)
        p["repairs_all_wrong"] = ratio(R, lambda r: bool(r["flag"] and b4(r, u)[0] and b4(r, u)[0]["ok"]), lambda r: not r["first"]["ok"])
        p["unverified"] = ratio(R, lambda r: b4(r, u)[0] is None, lambda r: r["flag"])
        p["attempts"] = round(float(np.mean([b4(r, u)[1] for r in R if r["flag"]] or [0])), 2)
        p["by_type"] = {t: ratio([r for r in R if r["type"] == t], lambda r: b4(r, u)[0]["ok"], acc) for t in sorted({r["type"] for r in R if r["type"]})}
        p["rejected_was_right"] = ratio(R, lambda r: r["first"]["ok"], acc)
        o["b4"][u] = p
    o["first_attempt_labels"] = {u: ratio(R, lambda r: r["first"]["ok"], lambda r, u=u: r["first"][u]) for u in RULES}
    fl = lambda r: r["flag"] and r["solver"] is not None and r["solver"]["obs"]["status"] == "ok"  # noqa: E731
    o["direct_labels_on_flagged"] = ratio(R, lambda r: r["solver_ok"], fl)
    o["direct_labels_on_all"] = ratio(R, lambda r: r["solver_ok"], lambda r: r["solver"] is not None and r["solver"]["obs"]["status"] == "ok")
    o["nocall_corrections"] = {u: ratio([{**s, "group": r["group"]} for r in R if r["flag"] for a in ("B3",) for s in [r["arms"].get(a)] if s], lambda s: s["ok"], lambda s, u=u: s[u])
                               for u in ("nocall", "nocall_judge", "nocall_agree")}
    o["primary_judge_minus_exec_B3"] = pdiff(R, lambda r: r["flag"] and bool(r["arms"]) and r["arms"]["B3"]["judge"], lambda r: r["flag"] and bool(r["arms"]) and r["arms"]["B3"]["exec"], lambda r: r["arms"]["B3"]["ok"])
    o["B3_minus_B1_repairs"] = {t: pdiff([r for r in R if not r["first"]["ok"] and f(r)], lambda r: True, lambda r: False, lambda r: 0) if False else paired(
        [r for r in R if not r["first"]["ok"] and f(r)], "B3", "B1") for t, f in (("all", lambda r: True), ("after_error", lambda r: r["err"]), ("silent", lambda r: not r["err"]))}
    o["B3_minus_B3n_repairs"] = paired([r for r in R if not r["first"]["ok"]], "B3", "B3n")
    o["B2_minus_B1_repairs"] = paired([r for r in R if not r["first"]["ok"] and r["arms"].get("B2")], "B2", "B1")
    o["threshold_curve_B4pool"] = [{"t": t, **{k: v for k, v in ratio([{**s, "group": r["group"]} for r in R if r["flag"] for s in r["arms"].values() if s and s["exec"] and s["pj"] is not None],
                                                                      lambda s: s["ok"], lambda s, t=t: s["pj"] >= t).items() if k != "groups"}} for t in (.01, .1, .3, .5, .7, .9, .95, .99)]
    return o


def paired(R, a, b):
    g = collections.defaultdict(lambda: [0.0, 0])
    for r in R:
        if r["arms"].get(a) and r["arms"].get(b):
            g[r["group"]][0] += r["arms"][a]["ok"] - r["arms"][b]["ok"]
            g[r["group"]][1] += 1
    if not g:
        return None
    x = np.array(list(g.values()))
    s = x[np.random.default_rng(1).integers(0, len(x), (NB, len(x)))].sum(1)
    return {"n": int(x[:, 1].sum()), "diff": round(100 * x[:, 0].sum() / x[:, 1].sum(), 1), "ci": [round(float(v), 1) for v in np.percentile(100 * s[:, 0] / s[:, 1], [2.5, 97.5])]}


def main(agent):
    rows = load(agent)
    nat = [r for r in rows if not r["injected"]]
    out = {"agent": agent, "natural_pooled": block(nat), **{s: block([r for r in nat if r["source"] == s]) for s in ("toolenv", "bfcl", "apibank") if any(r["source"] == s for r in nat)}}
    hard = [r for r in nat if not (r["source"] == "bfcl" and r["gt"] in TEXT)]
    b = block(hard)
    out["without_free_text_tools"] = {"items": len(hard), "first_attempt": b["first_attempt"], "labels_B3": b["labels"]["B3"], "b4": {u: {k: b["b4"][u][k] for k in ("n", "k", "pct", "ci")} for u in RULES},
                                      "primary": b["primary_judge_minus_exec_B3"]}
    inj = [r for r in rows if r["injected"]]
    if inj:
        out["injected_outages"] = {"items": len(inj), "first_right": sum(r["first"]["ok"] for r in inj), "first_right_but_error": sum(r["first"]["ok"] and r["err"] for r in inj),
                                   "right_call_that_would_be_rejected_in_a_pair": {u: sum(r["first"]["ok"] and r["flag"] and b4(r, u)[0] is not None for r in inj) for u in RULES},
                                   "right_call_rejected_for_a_different_call": {u: sum(r["first"]["ok"] and r["flag"] and b4(r, u)[0] is not None and b4(r, u)[0]["call"] != r["first"]["call"] for r in inj) for u in RULES}}
    (RES / f"P2_001_{agent}.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    o = main(sys.argv[1])
    for s in ("natural_pooled", "toolenv", "bfcl", "apibank"):
        if s in o:
            b = o[s]
            print(s, b["items"], "first", b["first_attempt"]["pct"], "silent", b["silent_share_of_failures"]["pct"], {a: b["recovery"][a]["all_wrong"]["pct"] for a in ARMS},
                  {u: (b["b4"][u]["pct"], b["b4"][u]["n"]) for u in RULES})
