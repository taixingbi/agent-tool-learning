"""P2-002 model stages (.venv-p2). Resumable JSONL in data/processed/p2_002; none opens the label file except `retry`, which needs to know
which first attempts were wrong (to simulate a user complaint) and, for the oracle arm only, the failure category.

  stages.py first --agent qwen1.5b | granite2b | qwen7b-4bit        first attempts (batched, greedy)
  stages.py solve --by mistral24b-4bit [--only flagged]             the larger model answers alone
  stages.py check --by MODEL --steps STEM [--q overall|all]         yes/no questions about executed steps
  stages.py retry --agent qwen1.5b --arms H0,H1,...
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P2 / "selfcorrect"), str(P2.parent)]
import analyze as A  # noqa: E402
import prompts as P  # noqa: E402
import run as R  # noqa: E402

D = Path(os.environ.get("P2_STAGE", str(P2.parent / "data/processed/p2_002")))
K, TEMP = 2, .7
CALL_ONLY = bool(os.environ.get("P2_CALL_ONLY"))          # P2-003: do not write out Mistral's replies without a call
QS = {"overall": None,
      "need": "Does the user's request need a tool call now, rather than a direct answer or a question about missing details?",
      "tool": "Looking only at the choice of tool: is this the best tool in the list for the request?",
      "args": "Looking only at the arguments: is every value stated in the request or correctly derived from it, with nothing invented and no condition of the user left out?",
      "result": "Looking only at the result: does it contain what the user asked for, or confirm exactly the change the user asked for?"}


def rd(n):
    p = D / n
    return [json.loads(x) for x in open(p)] if p.exists() else []


def items():
    return {i["item_id"]: i for i in rd("items_public.jsonl")}


def question(item, att, q):
    m = P.verifier(item, att)
    if q != "overall" and att["call"] is not None:
        head = m[1]["content"].rsplit("\n\n", 1)[0]
        m[1]["content"] = f"{head}\n\n{QS[q]} Answer Yes or No."
    return m


def vkey(k, r, q="overall"):
    return A.vkey(k, r) + "|" + q


def flags(agent):
    """Run-time trigger: error, or the 7B check below 0.5."""
    c = {r["key"]: r["p_yes"] for r in rd("check_qwen7b-4bit.jsonl")}
    return {r["key"]: r["obs"]["status"] == "error" or c[vkey(r["key"], r)] < .5 for r in rd(f"{agent}_first_obs.jsonl")}


# ---------------------------------------------------------------- retry arms
def rule_cause(att, tools):
    """Diagnosis by rule, from the error message alone. None for a silent failure."""
    o = att["obs"]
    if o["status"] != "error":
        return None
    e = o["error"] or ""
    if re.match(r"(TEMPORARY_UNAVAILABLE|TIMEOUT)", e):
        return "TRANSIENT"
    if "unknown tool" in e.lower() or re.match(r"(UNKNOWN_TOOL|PERMANENT_FAILURE)", e):
        return "WRONG_TOOL"
    return "WRONG_ARGUMENTS"


def act_note(cause, call):
    if cause == "WRONG_TOOL":
        return f" {call['name']} is not the right tool. Choose a different tool." if call else " Choose a suitable tool."
    if cause in ("WRONG_ARGUMENTS", "MISSING_ARGUMENTS"):
        return f" Keep the tool {call['name']}, but correct its arguments." if call else " Make the tool call now."
    if cause == "NO_TOOL_NEEDED":
        return " A tool call may not be right here. Answer directly, or ask for the missing details."
    return " Make the corrected tool call now."


def feedback(item, call):
    """Rule-based hints: parameter names and values, from the public schema and the request only."""
    f = next((t["function"] for t in item["tools"] if call and t["function"]["name"] == call["name"]), None)
    if not f:
        return ""
    p, a, out = f["parameters"], call["arguments"] or {}, []
    bad = [k for k in a if k not in p.get("properties", {})]
    miss = [k for k in p.get("required", []) if k not in a]
    if bad:
        out.append(f"{call['name']} has no parameter {', '.join(bad)}; it accepts {', '.join(p.get('properties', {}))}.")
    if miss:
        out.append(f"Required and missing: {', '.join(miss)}.")
    from grounding import grounded
    loose = [k for k, v in a.items() if k not in bad and v not in (None, "", [], {}) and not grounded(item, {"name": call["name"], "arguments": {k: v}})]
    if loose:
        out.append("These values do not appear in the request: " + ", ".join(f"{k}={json.dumps(a[k], ensure_ascii=False)}" for k in loose) + ". Use only what the user said and leave optional parameters out.")
    return " ".join(out)


def prompt(item, att, arm, diag=None, cause=None):
    """-> (messages, tools, action)"""
    tools, call = item["tools"], att["call"]
    if arm == "H0":
        return P.base(item), tools, None
    if arm == "H1":
        a = {**att, "obs": {"status": "ok", "result": "", "error": None}}
        m = P.correction(item, a)
        m[-1]["content"] = m[-1]["content"].replace(" and got: null", ".").replace(" and got: ", ".")
        return m, tools, None
    if arm == "H2":
        return P.correction(item, att), tools, None
    if arm == "H3":
        return P.correction(item, att, diag, cause), tools, None
    m = P.correction(item, att)
    tail = " Make the corrected tool call now.)"
    assert m[-1]["content"].endswith(tail)
    if arm == "H5":
        fb = feedback(item, call)
        m[-1]["content"] = m[-1]["content"][:-len(tail)] + (" " + fb if fb else "") + tail
        return m, tools, "feedback" if fb else "none"
    m[-1]["content"] = m[-1]["content"][:-len(tail)] + act_note(cause, call) + ")"
    if cause == "WRONG_TOOL" and call:
        tools = [t for t in tools if t["function"]["name"] != call["name"]]
    return m, tools, cause


def checker_cause(k, att, chk):
    """Diagnosis by the 7B checker's separate questions, for a silent failure."""
    if att["call"] is None:
        return "MISSED_CALL"
    g = lambda q: chk[vkey(k, att, q)]  # noqa: E731
    return "NO_TOOL_NEEDED" if g("need") < .5 else "WRONG_TOOL" if g("tool") < .5 else "WRONG_ARGUMENTS"


def retry(agent, arms):
    from engine import Engine
    it, first = items(), {r["key"]: r for r in rd(f"{agent}_first_obs.jsonl")}
    gold, fl = {r["key"]: r for r in rd(f"{agent}_first_gold.jsonl")}, flags(agent)
    ids = [k for k in first if fl[k] or not gold[k]["ok"]]
    print(len(ids), "items to retry", flush=True)
    e = Engine(agent)
    R.stage(D / f"{agent}_diag.jsonl", [{"key": k} for k in ids], lambda js: [{"diag": d["text"], "cause": P.parse_cause(d["text"]), "s": d["s"], "tok": d["n_prompt"] + d["n_out"]}
            for d in e.run([e.render(P.diagnosis(it[j["key"]], first[j["key"]]), it[j["key"]]["tools"]) for j in js], 60)])
    dg = {r["key"]: r for r in rd(f"{agent}_diag.jsonl")}
    chk = {r["key"]: r["p_yes"] for r in rd("check_qwen7b-4bit.jsonl")}
    oracle = {}
    for k in ids if "H4o" in arms else ():
        t = None if gold[k]["ok"] else A.ftype({"call": first[k]["call"]}, it[k], None, gold[k]["gold_tool"])
        oracle[k] = {"wrong tool": "WRONG_TOOL", "unreadable or unknown tool": "WRONG_TOOL", "wrong arguments": "WRONG_ARGUMENTS", "missing arguments": "WRONG_ARGUMENTS",
                     "call when none fits": "NO_TOOL_NEEDED", "missed call": "MISSED_CALL"}.get(t, "NONE")
    for arm in arms:
        for s in range(K):
            jobs = []
            for k in ids:
                a, c = first[k], None
                if arm == "H3":
                    c = dg[k]["cause"]
                elif arm == "H4o":
                    c = oracle[k]
                elif arm in ("H4", "H4c"):
                    c = rule_cause(a, it[k]["tools"]) or ({"TOOL_UNAVAILABLE": "WRONG_TOOL"}.get(dg[k]["cause"], dg[k]["cause"]) if arm == "H4" else checker_cause(k, a, chk))
                m, tl, action = prompt(it[k], a, arm, dg[k]["diag"], c)
                jobs.append({"key": f"{k}|{arm}.{s}", "messages": m, "tools": tl, "action": action, "copy": a["call"] if action == "TRANSIENT" else None})

            def go(js, s=s):
                live = [j for j in js if not j["copy"]]
                out = iter(R.act(e, live, TEMP, 101 + s)) if live else iter(())
                return [{**({"text": "", "call": j["copy"], "n_calls": 1, "n_prompt": 0, "n_out": 0, "s": 0.0} if j["copy"] else next(out)), "action": j["action"]} for j in js]
            jobs.sort(key=lambda j: it[j["key"].split("|")[0]]["list_id"])
            R.stage(D / f"{agent}_retry.jsonl", jobs, go)


# ---------------------------------------------------------------- one-at-a-time stages
def sequential(path, jobs, fn, model):
    done = {r["key"] for r in map(json.loads, open(path))} if path.exists() else set()
    todo = [j for j in jobs if j["key"] not in done]
    print(path.name, "total", len(jobs), "to do", len(todo), flush=True)
    with open(path, "a") as f:
        for n, j in enumerate(todo, 1):
            f.write(json.dumps({"key": j["key"], **fn(j)}, ensure_ascii=False) + "\n")
            if n % 25 == 0:
                f.flush()
                print(path.name, n, "/", len(todo), flush=True)
                if not model.safe():
                    sys.exit("STOPPED: swap grew too much")


def check(by, stems, qs, base=None, arms=None, only=None):
    """base: another folder of stage files and items (stored P2-001 corrections). arms: only these retry arms. only: requests this agent's trigger flagged."""
    import local as L
    global D
    out = D / f"check_{by}{'_p2001' if base else ''}.jsonl"
    keep = None if not only else set(json.loads(Path(only).read_text())) if only.endswith(".json") else {k for k, v in flags(only).items() if v}
    if base:
        D = Path(base)
    it = items()
    want = {}
    for st in stems:
        for r in rd(f"{st}_obs.jsonl"):
            k, _, arm = r["key"].partition("|")
            if (keep is not None and k not in keep) or (arms and arm and arm.split(".")[0] not in arms):
                continue
            if k not in it or it[k]["source"] != "toolenv" or (r["obs"]["status"] == "error" and "first" not in st):
                continue
            for q in qs if r["call"] else ("overall",):
                if r["obs"]["status"] != "error" or q == "overall":
                    want[vkey(k, r, q)] = (k, r, q)
    m = L.Seq(by)
    jobs = sorted(({"key": v, "prompt": m.render(question(it[k], r, q))} for v, (k, r, q) in want.items()), key=lambda j: j["prompt"])
    sequential(out, jobs, lambda j: m.p_yes(j["prompt"]), m)


def solve(by, only, base=None):
    import local as L
    global D
    out = D / f"{by}_{'p2001' if base else 'first'}.jsonl"
    keep = None
    if only:
        keep = set(json.loads(Path(only).read_text())) if only.endswith(".json") else {k for a in only.split(",") for k, v in flags(a).items() if v}
    if base:
        D = Path(base)
    it = items()
    m = L.Seq(by)
    jobs = sorted(({"key": k, "prompt": m.render(P.base(i), i["tools"]), "o": hashlib.sha256(i["list_id"].encode()).hexdigest() if "list_id" in i else ""} for k, i in it.items() if i["source"] == "toolenv" and (keep is None or k in keep)),
                  key=lambda j: (j["o"] if only and only.endswith(".json") else "", j["prompt"]))          # lists in random order, so a run that is cut short still covers a random part

    def go(j):
        r = m.greedy(j["prompt"], call_only=CALL_ONLY)
        c = L.parse_mistral(r["text"]) if by.startswith("mistral") else R.parse(r["text"])[0]
        return {**r, "call": c, "n_calls": int(c is not None)}
    sequential(out, jobs, go, m)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["first", "solve", "check", "retry"])
    ap.add_argument("--agent")
    ap.add_argument("--by")
    ap.add_argument("--steps")
    ap.add_argument("--q", default="overall")
    ap.add_argument("--arms", default="H0,H1,H2,H3,H4,H4c,H4o,H5")
    ap.add_argument("--only")
    ap.add_argument("--base")
    a = ap.parse_args()
    P.GRANITE = bool(a.agent and a.agent.startswith("granite"))
    if a.stage == "first":
        from engine import Engine
        keep = set(json.loads(Path(a.only).read_text())) if a.only else None
        e = Engine(a.agent)
        js = sorted(({"key": k, "messages": P.base(i), "tools": i["tools"], "l": i["list_id"]} for k, i in items().items() if not a.only or k in keep), key=lambda j: j["l"])
        R.stage(D / f"{a.agent}_first.jsonl", js, lambda x: R.act(e, x))
    elif a.stage == "retry":
        retry(a.agent, a.arms.split(","))
    elif a.stage == "check":
        check(a.by, a.steps.split(","), list(QS) if a.q == "all" else [a.q], a.base, None if a.arms == ap.get_default("arms") else a.arms.split(","), a.only)
    else:
        solve(a.by, a.only, a.base)


if __name__ == "__main__":
    main()
