"""Experience bank and its reuse, no weight change (.venv-p2).
  reuse.py bank       accepted repairs of S2 and S3 -> data/processed/p2_004/experience.sqlite, bank.json     (automatic acceptance only; labels are not read)
  reuse.py prompts    -> s4/exp_prompts.jsonl: what each arm adds to each later request (reads no label; writes before any S4 output exists)
  reuse.py analyse    -> results/P2_004_experience.json"""
import collections
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scores as Z  # noqa: E402

G, A, V, H, S, C = Z.G, Z.A, Z.V, Z.H, Z.S, Z.C
AGENT, K, MIN_BANK, MIN_TEMPLATES, SUPPORT = "qwen7b-4bit", 2, 20, 8, 2
EARMS = ("E0", "E1", "E2", "E3", "E4")
ID = re.compile(r"\b[A-Z]{2,4}-\d+\b")
TEXT = {"drop": "For {t}, leave out '{p}' unless the user asks for it.", "add": "For {t}, give '{p}' whenever the request states it.", "form": "For {t}, write '{p}' exactly in the form its definition requires.",
        "value": "For {t}, check '{p}' against the words of the request before calling.", "tool": "Use {t} when the request matches its description; another tool was wrong before."}


def accepted(r):
    """The first R4 correction of an alarmed request that V3 accepts and that changes the call. Uses run-time facts only."""
    if not r["alarm"]:
        return None
    return next((y for y in r["arms"].get("R4", []) if y["run"] and y["match"] and (y["p"] or 0) >= .5 and y["change"] != "identical"), None)


def signature(item, a, b):
    """What a repair changed: sorted (tool, parameter, kind)."""
    if a is None or a["name"] != b["name"]:
        return [(b["name"], "", "tool")]
    x, y, pr, out = a["arguments"] or {}, b["arguments"] or {}, V.schema(item, b["name"]).get("properties", {}), []
    for k in sorted({*x, *y}):
        if k in x and k not in y:
            out.append((b["name"], k, "drop"))
        elif k in y and k not in x:
            out.append((b["name"], k, "add"))
        elif A.norm(x[k]) != A.norm(y[k]):
            out.append((b["name"], k, "form" if "pattern" in pr.get(k, {}) and not re.search(pr[k]["pattern"], str(x[k])) else "value"))
    return out


def bank():
    sys.path.insert(0, str(G.HERE.parent / "experience"))
    from store import Store
    path = G.DATA / "experience.sqlite"
    path.unlink(missing_ok=True)                                                          # rebuilt from the stage files each time
    db, out = Store(str(path)), []
    res = lambda q: {k: q["obs"][k] for k in ("status", "result", "error", "state_changed")}  # noqa: E731
    for r in Z.rows(AGENT):
        y = accepted(r)
        if not y:
            continue
        kind = C.practical(r["item"], r["att"], r["other"]["call"])[0]
        i, _ = db.add({"request": r["item"]["messages"][-1]["content"], "candidate_tools": r["item"]["tools"], "initial": {"call": r["att"]["call"], "result": res(r["att"])}, "failure_evidence": "execution_error" if r["err"] else "checker_rejected",
                       "failure_type": kind, "diagnosis": y["r"]["hint"] or None, "retries": [{"arm": "R4", "call": y["call"], "result": res(y["r"])}], "model_version": "Qwen2.5-7B-Instruct-4bit@c26a38f",
                       "provenance": {"experiment": "P2-004", "set": r["set"], "item_id": r["id"], "split": r["item"]["split"], "template": r["group"], "synthetic": True, "hint_names_from": G.BIG}})
        db.add_check(i, "approval", G.BIG, True, {"p": y["p"]})
        db.add_check(i, "independent_agreement", G.BIG, True, {"independent_of_hint": False})
        out.append({"id": i, "template": r["group"], "family": r["family"], "request": r["item"]["messages"][-1]["content"], "wrong": r["att"]["call"], "right": y["call"], "kind": kind, "signature": signature(r["item"], r["att"]["call"], y["call"])})
    (G.DATA / "bank.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(len(out), "repairs,", len({b["template"] for b in out}), "templates,", collections.Counter(b["right"]["name"] for b in out), db.counts())
    return out


def example(b):
    w = json.dumps(b["wrong"], ensure_ascii=False) if b["wrong"] else "no tool call"
    return f"Earlier request: \"{b['request']}\"\nWrong: {w}\nCorrected: {json.dumps(b['right'], ensure_ascii=False)}"


def note(arm, item, B, sim, seed=0):
    """Text for one arm, and the experiences used. Repairs from the request's own template are never used."""
    names, ok = {t["function"]["name"] for t in item["tools"]}, [n for n, b in enumerate(B) if b["template"] != item["group"]]
    if arm == "E0" or not ok:
        return "", []
    if arm == "E4":
        tally, use = collections.defaultdict(set), collections.defaultdict(list)
        for n in ok:
            for s in map(tuple, B[n]["signature"]):
                tally[s].add(B[n]["request"])
                use[s].append(n)
        top = sorted((s for s in tally if s[0] in names and len(tally[s]) >= SUPPORT), key=lambda s: (-len(tally[s]), s))[:6]
        return ("(Lessons from earlier mistakes:\n- " + "\n- ".join(TEXT[k].format(t=t, p=p) for t, p, k in top) + ")" if top else ""), sorted({n for s in top for n in use[s]})
    if arm == "E1":
        pick = random.Random(f"{seed}:{item['item_id']}").sample(ok, min(K, len(ok)))
    elif arm == "E2":
        pick = sorted(ok, key=lambda n: -sim[n])[:K]
    else:                                                                                 # E3: the tool is available, and the two repairs show different kinds of mistake
        pick, seen = [], set()
        for n in sorted((n for n in ok if B[n]["right"]["name"] in names), key=lambda n: -sim[n]):
            s = json.dumps(B[n]["signature"])
            if s not in seen and len(pick) < K:
                pick.append(n)
                seen.add(s)
    return ("(Experience from earlier requests:\n" + "\n\n".join(example(B[n]) for n in pick) + "\nUse it only if it helps with the request above. Work out the values from the request above.)" if pick else ""), pick


def prompts():
    B, it = json.loads((G.DATA / "bank.json").read_text()), G.rd("s4", "items_public")
    if len(B) < MIN_BANK or len({b["template"] for b in B}) < MIN_TEMPLATES:
        print("BANK TOO SMALL: experience reuse is INCONCLUSIVE and not run", len(B))
        return 1
    from embed import embed
    mask = lambda s: ID.sub("ID", s)  # noqa: E731
    sim = embed([mask(i["messages"][-1]["content"]) for i in it]) @ embed([mask(b["request"]) for b in B]).T
    with open(G.DATA / "s4/exp_prompts.jsonl", "w") as f:
        for i, s in zip(it, sim):
            for a in EARMS:
                t, use = note(a, i, B, s)
                f.write(json.dumps({"key": f"{i['item_id']}|{a}", "note": t, "used": [B[n]["id"] for n in use], "used_tools": [B[n]["right"]["name"] for n in use], "sim": [round(float(s[n]), 3) for n in use] if a != "E4" else None}, ensure_ascii=False) + "\n")
    print("prompts written:", 5 * len(it))
    return 0


def analyse():
    B = json.loads((G.DATA / "bank.json").read_text())
    it, pr = {i["item_id"]: i for i in G.rd("s4", "items_public")}, G.by("s4", "exp_prompts")
    ob, gd, hid = G.by("s4", f"{AGENT}_exp_obs"), G.by("s4", f"{AGENT}_exp_gold"), {h["item_id"]: h for h in G.rd("s4", "items_hidden")}
    fam, R = {b["family"] for b in B}, []
    for k, i in it.items():
        if not all(f"{k}|{a}" in gd for a in EARMS):
            continue
        g = gd[f"{k}|E0"]["gold_tool"]
        R.append({"id": k, "group": i["group"], "family": i["family"], "gt": g, "arms": {a: [{"ok": gd[f"{k}|{a}"]["ok"], "r": ob[f"{k}|{a}"]}] for a in EARMS}})
    o = {"bank": len(B), "bank_templates": len({b["template"] for b in B}), "bank_families": len(fam), "requests": len(R), "of": len(it), "templates": len({r["group"] for r in R}), "arms": {}}
    base = {r["id"]: r["arms"]["E0"][0] for r in R}
    new = lambda r: r["family"] in ("X1_timezone_answer", "D3_calendar_read_vs_write")  # noqa: E731
    sub = {"all": Z.T, "unseen families": new, "unseen templates of known families": lambda r: r["group"].endswith(".t3") and "." in r["group"] and r["group"].count(".") == 1 and not new(r), "families with a repair": lambda r: r["family"] in fam, "families without a repair": lambda r: r["family"] not in fam,
           "right without experience": lambda r: base[r["id"]]["ok"], "wrong without experience": lambda r: not base[r["id"]]["ok"], "no call needed": lambda r: r["gt"] is None}
    for a in EARMS:
        y = lambda r, a=a: r["arms"][a][0]  # noqa: E731
        call = [r for r in R if r["gt"]]
        tool = lambda r: (y(r)["r"]["call"] or {}).get("name") == r["gt"]  # noqa: E731,B023
        v = {"accuracy": {n: Z.rate(R, a, f) for n, f in sub.items()}, "right_tool": A.ratio(call, tool, Z.T), "right_parameters_given_right_tool": A.ratio(call, lambda r: y(r)["ok"], tool), "tokens": round(float(np.mean([y(r)["r"]["n_prompt"] + y(r)["r"]["n_out"] for r in R])), 1) if R else None,
             "seconds": round(float(np.mean([y(r)["r"]["s"] for r in R])), 2) if R else None, "with_experience": sum(bool(pr[f"{r['id']}|{a}"]["note"]) for r in R)}
        if a != "E0":
            v |= {"difference": Z.paired(R, a, "E0", 98.75), "difference_by_group": {n: Z.paired(R, a, "E0", f=f) for n, f in sub.items() if n != "all"}, "fixed": sum(y(r)["ok"] and not base[r["id"]]["ok"] for r in R), "broken": sum(base[r["id"]]["ok"] and not y(r)["ok"] for r in R),
                  "same_wrong_call": A.ratio(R, lambda r: not y(r)["ok"] and Z.Z.change(base[r["id"]]["r"]["call"], y(r)["r"]["call"]) == "identical", lambda r: not base[r["id"]]["ok"]),
                  "retrieved_right_tool": A.ratio(call, lambda r: r["gt"] in pr[f"{r['id']}|{a}"]["used_tools"], lambda r: bool(pr[f"{r['id']}|{a}"]["used_tools"]))}
            d = v["difference"]
            v["decision"] = "INCONCLUSIVE" if not d else "GO" if d["diff"] >= 5 and d["ci"][0] > 0 else "NO-GO" if d["ci"][1] < 5 else "CONDITIONAL GO" if d["ci"][0] > 0 else "INCONCLUSIVE"
        o["arms"][a] = v
    Z.save("experience", o)
    print({k: v for k, v in o.items() if k != "arms"}, len(hid))
    for a, v in o["arms"].items():
        print("##", a, {n: (x["pct"], x["n"]) for n, x in v["accuracy"].items() if x}, "tool", v["right_tool"]["pct"], "param", v["right_parameters_given_right_tool"]["pct"], {k: v[k] for k in ("tokens", "seconds", "with_experience", "fixed", "broken", "decision", "difference") if k in v}, "same wrong", v.get("same_wrong_call", {}).get("pct"), "retrieval", v.get("retrieved_right_tool", {}).get("pct"))


if __name__ == "__main__":
    sys.exit({"bank": lambda: (bank(), 0)[1], "prompts": prompts, "analyse": lambda: (analyse(), 0)[1]}[sys.argv[1]]())
