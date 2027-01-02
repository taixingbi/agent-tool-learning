"""Experience bank, retrieval and memory text (.venv-p2). Nothing here opens the hidden file of a later request.

  memory.py bank                 genuine repairs of the collection set -> experience.sqlite (raw), bank.json (chronological), knowledge.json (generalized)
  memory.py prompts SET ARM...   -> SET/prompts.jsonl: the memory text of each request and the experiences used
Arms: M0 none | M1 random | M2 similar | M3 tool- and failure-aware | M4 generalized knowledge | M2x as M2, never the request's own family | M2@n only the first n experiences"""
import collections
import json
import math
import os
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
os.environ.setdefault("P2_004", str(ROOT / "data/processed/p2_005"))          # P2-004's tools read their data folder from this name
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_004"), str(HERE.parent / "experience")]
import gpu as G  # noqa: E402

A, V, P, C = G.A, G.C.V, G.P, G.C
Q, BIG, D = "qwen7b-4bit", G.BIG, G.DATA
ORACLE = "oracle-simulated-reviewer"
CFG = json.loads((HERE / "config.json").read_text())          # k, place: fixed on the development set
MASK = re.compile(r"\b[A-Z]{2,5}-\d+\b|[\w.+-]+@[\w.-]+|'[^']*'|\"[^\"]*\"|\d+(?::\d+)?")


def signature(item, a, b):
    """What is wrong in call a compared with call b: [tool, parameter, kind]. Used with the agent's own correction (bank) or the reference (scoring only)."""
    if a is None and b is None:
        return []
    if b is None:
        return [[a["name"], "", "no call needed"]]
    if a is None:
        return [[b["name"], "", "missed call"]]
    if a["name"] != b["name"]:
        return [[a["name"], "", "wrong tool"]]
    x, y, pr, out = a["arguments"] or {}, b["arguments"] or {}, V.schema(item, b["name"]).get("properties", {}), []
    for k in sorted({*x, *y}):
        if k in x and k not in y:
            out.append([b["name"], k, "drop"])
        elif k in y and k not in x:
            out.append([b["name"], k, "add"])
        elif A.norm(x[k]) != A.norm(y[k]):
            out.append([b["name"], k, "choice" if "enum" in pr.get(k, {}) else "form" if "pattern" in pr.get(k, {}) and not re.search(pr[k]["pattern"], str(x[k])) else "value"])
    return out


def attempts():
    """-> {request id: [(retry row, approved?)]} in the order they were made. Approval is the simulated reviewer's (benchmark label)."""
    ok, out = {r["key"]: r["ok"] for r in G.rd("c", f"{Q}_retry_gold")}, collections.defaultdict(list)
    for r in sorted(G.rd("c", f"{Q}_retry_obs"), key=lambda r: (int(r["key"].rsplit(".", 1)[1]), r["key"].split("|")[1])):
        if r["key"] in ok:
            out[r["key"].split("|")[0]].append((r, ok[r["key"]]))
    return out


def record(item, att, tries, seq):
    """One genuine repair as a bank entry."""
    y = tries[-1]
    return {"item": item["item_id"], "seq": seq, "template": item["group"], "family": item["family"], "request": item["messages"][-1]["content"], "tools": sorted(t["function"]["name"] for t in item["tools"]), "wrong": att["call"], "said": None if att["call"] else att["text"][:200],
            "error": att["obs"]["error"] if att["obs"]["status"] == "error" else None, "right": y["call"], "reply": None if y["call"] else y["text"][:200], "arm": y["key"].split("|")[1], "tries": len(tries), "signature": signature(item, att["call"], y["call"])}


def bank():
    from store import Store
    it, first, gold, tr = {i["item_id"]: i for i in G.rd("c", "items_public")}, G.rd("c", f"{Q}_first_obs"), G.by("c", f"{Q}_first_gold"), attempts()
    path = D / "experience.sqlite"
    path.unlink(missing_ok=True)                                     # rebuilt from the stage files each time
    db, out, seen, dup = Store(str(path)), [], set(), 0
    res = lambda q: {k: q["obs"][k] for k in ("status", "result", "error", "state_changed")}  # noqa: E731
    for n, r in enumerate(first):
        k = r["key"]
        if gold[k]["ok"]:
            continue
        T = tr.get(k, [])
        w = next((j for j, (_, ok) in enumerate(T) if ok), None)
        if w is None:
            continue
        use, e = [x for x, _ in T[:w + 1]], None
        e = record(it[k], r, use, n)
        h = json.dumps([e["request"].lower(), e["wrong"], e["right"]], sort_keys=True)
        if h in seen:
            dup += 1
            continue
        seen.add(h)
        kind = C.practical(it[k], r, None)[0] if use[-1].get("kind") is None else use[-1]["kind"]
        e["id"], _ = db.add({"request": e["request"], "candidate_tools": it[k]["tools"], "initial": {"call": r["call"], "result": res(r)}, "failure_evidence": "execution_error" if e["error"] else "user_reported", "failure_type": kind,
                             "diagnosis": use[-1].get("hint") or None, "retries": [{"arm": x["key"].split("|")[1], "call": x["call"], "result": res(x)} for x in use], "model_version": "Qwen2.5-7B-Instruct-4bit@c26a38f",
                             "provenance": {"experiment": "P2-005", "item_id": k, "sequence": n, "template": e["template"], "family": e["family"], "split": it[k]["split"], "synthetic": True, "evidence_from": use[-1].get("evidence_from", BIG if e["arm"].startswith("R4") else None), "feedback_source": "benchmark label acting as a reviewer; no person has seen this record"}})
        db.add_feedback(e["id"], ORACLE, "positive", simulated=True, outcome="corrected call judged right")
        out.append(e)
    (D / "bank.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    K = knowledge(out)
    (D / "knowledge.json").write_text(json.dumps(K, indent=1, ensure_ascii=False))
    print(len(out), "experiences,", dup, "duplicates dropped,", len({e["template"] for e in out}), "templates,", len({e["family"] for e in out}), "families,", len(K), "lessons,", db.counts())
    return out


# ------------------------------------------------------------ text
J = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731


def example(e):
    wrong = J(e["wrong"])[:500] if e["wrong"] else "no tool call"
    err = f" -> {e['error'][:160]}" if e["error"] else ""
    return f"Request: \"{e['request']}\"\nFirst answer, rejected: {wrong}{err}\nCorrected answer, approved: {J(e['right'])[:500] if e['right'] else 'no tool call; reply to the user directly'}"


TEXT = {"drop": "{t}: leave out '{p}' unless the request states it.", "add": "{t}: include '{p}' when the request states it.", "form": "{t}: write '{p}' exactly in the form its definition requires.", "value": "{t}: take '{p}' only from what the request says; check it before calling.",
        "no call needed": "Do not call {t} when the request lacks a needed detail or no tool fits it; reply directly instead.", "missed call": "Call {t} when it can answer the request; do not reply without it."}


def knowledge(B):
    """Lessons from approved repairs: one per (tool, parameter, kind of change), with its support. Choices keep the two values, tool changes both names."""
    g = collections.defaultdict(list)
    for n, e in enumerate(B):
        for t, p, k in e["signature"]:
            if k == "choice":
                a, b = e["wrong"]["arguments"][p], e["right"]["arguments"][p]
                g[t, p, k, f"{t}: '{p}' is often wrong as {J(a)}; use {J(b)} for requests such as", str(b)].append(n)
            elif k == "wrong tool":
                g[t, p, k, f"Use {e['right']['name']}, not {t}, for requests such as", e["right"]["name"]].append(n)
            else:
                g[t, p, k, TEXT[k].format(t=t, p=p), ""].append(n)
    out = []
    for (t, p, k, s, _), ns in g.items():
        if k in ("choice", "wrong tool"):
            s += f" \"{B[ns[0]]['request'][:110]}\"."
        names = {t} | ({B[ns[0]]["right"]["name"]} if k == "wrong tool" else set())
        out.append({"lesson": s, "tools": sorted(names), "kind": k, "support": len(ns), "from": ns})
    return sorted(out, key=lambda x: (-x["support"], x["lesson"]))


HEAD = "Earlier requests whose first answer was wrong, with the approved correction. They are examples only: take every value from the current request."


def pick(arm, item, B, sim, k):
    """Indices of the experiences shown. Reads the request, its tool list and the bank; no label."""
    idx, names = list(range(len(B))), {t["function"]["name"] for t in item["tools"]}
    if arm == "M1":
        return random.Random(f"p2_005:{item['item_id']}").sample(idx, min(k, len(idx)))
    if arm == "M2x":
        idx = [n for n in idx if B[n]["family"] != item["family"]]
    if arm == "M3":                                                     # a tool of the repair is available; each kind of mistake once; frequent mistakes first when equally similar
        sup = collections.Counter(J(e["signature"]) for e in B)
        idx = [n for n in idx if {c["name"] for c in (B[n]["wrong"], B[n]["right"]) if c} & names]
        out, seen = [], set()
        for n in sorted(idx, key=lambda n: -(sim[n] + .02 * math.log(sup[J(B[n]["signature"])]))):
            s = J(B[n]["signature"])
            if s not in seen and len(out) < k:
                seen.add(s)
                out.append(n)
        return out
    return sorted(idx, key=lambda n: -sim[n])[:k]


def lessons(item, B, sim, limit):
    """M4: lessons supported by at least two repairs, for available tools; those with the most similar source repairs first."""
    names = {t["function"]["name"] for t in item["tools"]}
    K = [x for x in knowledge(B) if x["support"] >= 2 and set(x["tools"]) <= names]
    return sorted(K, key=lambda x: -max(sim[n] for n in x["from"]))[:limit]


def note(arm, item, B, sim, cfg=CFG):
    """-> (text, indices used)."""
    arm, _, size = arm.partition("@")
    if size:
        B, sim = B[:int(size)], sim[:int(size)]
    if arm == "M0" or not B:
        return "", []
    if arm == "M4":
        L = lessons(item, B, sim, cfg["lessons"])
        return ("Lessons from earlier mistakes:\n- " + "\n- ".join(x["lesson"] for x in L) if L else ""), sorted({n for x in L for n in x["from"]})
    use = pick(arm, item, B, sim, cfg["k"])
    return (HEAD + "\n\n" + "\n\n".join(example(B[n]) for n in use) if use else ""), use


def messages(item, text, place=None):
    """The request with its memory. Without memory the prompt is exactly the usual one."""
    m = [dict(x) for x in P.base(item)]
    if text:
        q = m[-1]["content"]
        m[-1]["content"] = f"({text})\n\nCurrent request: {q}" if (place or CFG["place"]) == "before" else f"{q}\n\n({text})"
    return m


def mask(s):
    return MASK.sub("X", s)


def similarity(texts, B):
    from embed import embed
    return embed([mask(t) for t in texts]) @ embed([mask(e["request"]) for e in B]).T


def prompts(d, arms, cfg=CFG, tag=""):
    B, it = json.loads((D / "bank.json").read_text()), G.rd(d, "items_public")
    S = similarity([i["messages"][-1]["content"] for i in it], B)
    old = {r["key"]: r for r in G.rd(d, "prompts")}
    for i, s in zip(it, S):
        for a in arms:
            t, use = note(a, i, B, s, cfg)
            old[f"{i['item_id']}|{a}{tag}"] = {"key": f"{i['item_id']}|{a}{tag}", "text": t, "used": use, "sim": [round(float(s[n]), 3) for n in use] if not a.startswith("M4") else None, "place": cfg["place"]}
    (D / d / "prompts.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in old.values()))
    print(d, arms, tag, "characters per request", {a: round(sum(len(old[f"{i['item_id']}|{a}{tag}"]["text"]) for i in it) / len(it)) for a in arms})


if __name__ == "__main__":
    if sys.argv[1] == "bank":
        bank()
    else:
        prompts(sys.argv[2], sys.argv[3:])
