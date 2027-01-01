"""Direction D, exploratory (.venv-p2): store verified repairs from S1, derive rules, and try both on first attempts of S2.
  learn.py store                -> data/processed/p2_003/experience.sqlite, data/processed/p2_003/rules.json (the rules read no label, but S1's R3 and R4 retries
                                   exist only for failures chosen with the hidden label, so this bank is cleaner than a deployed one would be)
  learn.py run [E1,E2]          -> new/qwen1.5b_exp.jsonl   (then observe2.sh qwen1.5b_exp)
  learn.py analyse              -> results/P2_003_experience.json"""
import collections
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_002"), str(HERE.parent / "experience")]
import recovery as Z  # noqa: E402

A, S, V, C = Z.A, Z.S, Z.V, Z.C
ROOT, AGENT, MIN = Z.ROOT, "qwen1.5b", 3
ID = re.compile(r"\b[A-Z]{2,4}-\d+\b|\d+")
words = lambda s: set(re.findall(r"[a-z]+", ID.sub(" ", s).lower()))  # noqa: E731


def accepted(r):
    """First correction that V3 accepts and that changes the call; order R4, R3, R1."""
    if not r["alarm"]:
        return None
    return next(((a, y) for a in ("R4", "R3", "R1") for y in r["arms"].get(a, []) if y["run"] and y["match"] and (y["p"] or 0) >= .5 and y["change"] != "identical"), None)


def repairs():
    return [(r, *x) for r in Z.load(AGENT, "old") if (x := accepted(r))]


def kinds(item, a, b):
    """What a repair changed, parameter by parameter."""
    x, y, pr = a["arguments"] or {}, b["arguments"] or {}, V.schema(item, b["name"]).get("properties", {})
    if a["name"] != b["name"]:
        return [(b["name"], "", "tool")]
    out = []
    for k in {*x, *y}:
        if k in x and k not in y:
            out.append((b["name"], k, "drop"))
        elif k in y and k not in x:
            out.append((b["name"], k, "add"))
        elif k in x and V.norm(x[k]) != V.norm(y[k]):
            bad = "pattern" in pr.get(k, {}) and not re.search(pr[k]["pattern"], str(x[k]))
            out.append((b["name"], k, "form" if bad else "value"))
    return out


TEXT = {"drop": "For {t}, leave out '{p}' unless the user asks for it.", "add": "For {t}, give '{p}' whenever the request states it.", "form": "For {t}, write '{p}' exactly like this: {e}.", "value": "For {t}, check '{p}' against the words of the request."}


def store():
    from store import Store
    path = ROOT / "experience.sqlite"
    if path.exists():
        path.unlink()                                            # rebuilt from the stage files each time
    db, tally, ex, R = Store(str(path)), collections.defaultdict(set), {}, repairs()
    res = lambda q: {"status": q["obs"]["status"], "result": q["obs"]["result"], "error": q["obs"]["error"], "state_changed": q["obs"]["state_changed"]}  # noqa: E731
    for r, arm, y in R:
        i, _ = db.add({"request": r["item"]["messages"][-1]["content"], "candidate_tools": r["item"]["tools"], "initial": {"call": r["att"]["call"], "result": res(r["att"])},
                       "failure_evidence": "execution_error" if r["err"] else "checker_rejected", "failure_type": r["kind"], "diagnosis": y["r"]["hint"] or None, "retries": [{"arm": arm, "call": y["call"], "result": res(y["r"])}],
                       "model_version": "Qwen2.5-1.5B-Instruct@989aa79", "provenance": {"experiment": "P2-003", "item_id": r["id"], "split": r["item"]["split"], "template": r["group"], "synthetic": True, "hint_from": C.BIG if arm != "R1" else None}})
        db.add_check(i, "approval", C.BIG, True, {"p": y["p"]})
        db.add_check(i, "independent_agreement", C.BIG, True, {"independent_of_hint": arm == "R1"})
        for k in kinds(r["item"], r["att"]["call"], y["call"]) if r["att"]["call"] else []:
            tally[k].add(r["id"])
            ex.setdefault(k, (y["call"]["arguments"] or {}).get(k[1]))
    rules = [{"tool": t, "parameter": p, "kind": n, "support": len(v), "text": TEXT[n].format(t=t, p=p, e=ex[t, p, n])} for (t, p, n), v in sorted(tally.items()) if len(v) >= MIN and n in TEXT]
    (ROOT / "rules.json").write_text(json.dumps(rules, indent=1))
    print("stored", db.counts(), "| by arm", collections.Counter(a for _, a, _ in R), "| templates", len({r["group"] for r, _, _ in R}))
    for x in rules:
        print(x["support"], x["text"])


def note(item, mode, bank, rules):
    names = {t["function"]["name"] for t in item["tools"]}
    if mode == "E2":
        t = [x["text"] for x in rules if x["tool"] in names]
        return "(Lessons from earlier mistakes:\n- " + "\n- ".join(t) + ")" if t else ""
    q = words(item["messages"][-1]["content"])
    c = [(len(q & w) / max(1, len(q | w)), n) for n, (r, w, _) in enumerate(bank) if r["att"]["call"] and bank[n][2]["name"] in names]
    if not c:
        return ""
    r, _, good = bank[max(c)[1]]
    return f"(A similar earlier request: \"{r['item']['messages'][-1]['content']}\"\nThis call was wrong for it: {json.dumps(r['att']['call'], ensure_ascii=False)}\nThis call was right for it: {json.dumps(good, ensure_ascii=False)}\nUse this only if it helps with the new request.)"


def run(modes):
    from engine import Engine
    bank = [(r, words(r["item"]["messages"][-1]["content"]), y["call"]) for r, _, y in repairs()]
    rules = json.loads((ROOT / "rules.json").read_text())
    S.D = ROOT / "new"
    it, e = S.items(), Engine(AGENT)
    for m in modes:
        jobs = []
        for k, i in sorted(it.items(), key=lambda x: x[1]["list_id"]):
            n = note(i, m, bank, rules)
            msg = [dict(x) for x in C.P.base(i)]
            msg[-1]["content"] += "\n\n" + n if n else ""
            jobs.append({"key": f"{k}|{m}", "messages": msg, "tools": i["tools"], "note": bool(n)})
        C.R.stage(S.D / f"{AGENT}_exp.jsonl", jobs, lambda js: [{**r, "note": j["note"]} for r, j in zip(C.R.act(e, js), js)])


def analyse():
    R = {r["id"]: r for r in Z.load(AGENT, "new")}
    seen = {r["group"] for r, _, _ in repairs()}
    ok = {r["key"]: r["ok"] for r in S.rd(f"{AGENT}_exp_gold.jsonl")}
    ob = {r["key"]: r for r in S.rd(f"{AGENT}_exp_obs.jsonl")}
    o = {"verified_repairs": len(repairs()), "templates_with_repairs": len(seen), "modes": {}}
    for m in sorted({k.split("|")[1] for k in ok}):
        o["modes"][m] = {}
        for n, f in {"all": lambda r: True, "templates with a stored repair": lambda r: r["group"] in seen, "other templates": lambda r: r["group"] not in seen, "no tool needed": lambda r: r["gt"] is None}.items():
            Q = [{**r, "arms": {"E": [{"ok": ok[f"{k}|{m}"]}], "B": [{"ok": r["ok"]}]}} for k, r in R.items() if f"{k}|{m}" in ok and f(r)]
            o["modes"][m][n] = {"without": A.ratio(Q, lambda r: r["ok"], lambda r: True), "with": A.ratio(Q, lambda r: r["arms"]["E"][0]["ok"], lambda r: True), "difference": Z.paired(Q, "E", "B"), "fixed": sum(not r["ok"] and r["arms"]["E"][0]["ok"] for r in Q), "broken": sum(r["ok"] and not r["arms"]["E"][0]["ok"] for r in Q),
                                "same_wrong_call_again": A.ratio(Q, lambda r: not r["arms"]["E"][0]["ok"] and Z.change(r["att"]["call"], ob[f"{r['id']}|{m}"]["call"]) == "identical", lambda r: not r["ok"])}
    (A.RES / "P2_003_experience.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    g = lambda q: f"{q['k']}/{q['n']}={float(q['pct'])}" if q.get("n") else "-"  # noqa: E731
    print({k: v for k, v in o.items() if k != "modes"})
    for m, v in o["modes"].items():
        for n, x in v.items():
            print(m, n, {k: g(y) if isinstance(y, dict) and "pct" in y else y for k, y in x.items()})


if __name__ == "__main__":
    os.environ.setdefault("PYTHONHASHSEED", "0")
    {"store": store, "run": lambda: run((sys.argv[2] if len(sys.argv) > 2 else "E1,E2").split(",")), "analyse": analyse}[sys.argv[1]]()
