"""Turn stored stages into trajectories, SFT rows and preference rows, and audit them.   .venv-p2/bin/python .../dataset.py qwen1.5b [rule]

Only the in-house `collect` split is exported. A first step that failed through an outage (temporary, timeout, permanent) never becomes a
rejected action, and neither does a first step equal to the accepted one."""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as A  # noqa: E402
import prompts as P  # noqa: E402

OUTAGE = ("TEMPORARY_UNAVAILABLE", "TIMEOUT", "PERMANENT_FAILURE")


def raw(agent):
    return {r["key"]: r for n in ("first", "recover") for r in A.rd(f"{agent}_{n}_obs.jsonl")}


def step(s, r):
    return {"call": r["call"], "text": r["text"], "status": r["obs"]["status"], "result": r["obs"]["result"], "error": r["obs"]["error"], "state_changed": r["obs"]["state_changed"],
            "diagnosis": r.get("diagnosis"), "excluded_tool": r.get("excluded"), "checks": {"verifier_p_yes": s["pj"], "self_p_yes": s["ps"], "solver_agrees": s["agree"] or s["nocall_agree"]},
            "seconds": s["s"], "tokens": s["tok"]}


def trajectory(r, R, agent, rule):
    it, f = r["item"], r["first"]
    acc, n = A.b4(r, rule) if r["flag"] and r["arms"] else (None, 0)
    strat = next((a for a in A.ORDER if r["arms"].get(a) is acc), None) if acc else None
    used = []
    for a in A.ORDER if r["flag"] else ():
        if r["arms"].get(a) is not None:
            used.append({"strategy": a, **step(r["arms"][a], R[f"{r['id']}|{a}"])})
            if a == strat:
                break
    return {"id": r["id"], "provenance": {"source": r["source"], "split": it["split"], "group": r["group"], "family": r["family"], "agent": agent, "verifier": f"qwen7b-4bit:{rule}",
                                          "failure_origin": "injected" if r["injected"] else "natural", "trainable": it["split"] == "collect"},
            "request": P.base(it), "candidate_tools": it["tools"], "first": step(f, R[r["id"]]),
            "failure": {"flagged": r["flag"], "evidence": "execution_error" if r["err"] else "verifier_rejected" if r["flag"] else "none", "message": R[r["id"]]["obs"]["error"]},
            "attempts": used, "outcome": {"status": "verified_recovery" if acc else "unverified_recovery" if r["flag"] else "first_step_accepted", "accepted_strategy": strat},
            "cost": {"attempts": 1 + len(used), "seconds": round(f["s"] + sum(u["seconds"] for u in used), 2), "tokens": f["tok"] + sum(u["tokens"] for u in used)},
            "audit": {"first_correct": f["ok"], "accepted_correct": acc["ok"] if acc else None, "failure_type": r["type"], "reference_tool": r["gt"]}}


def rows(T, rule):
    sft, pref = [], []
    for t in T:
        if not t["provenance"]["trainable"] or t["outcome"]["status"] != "verified_recovery":
            continue
        good, bad = t["attempts"][-1]["call"], t["first"]["call"]
        if good is None:
            continue
        b = {"id": t["id"], "messages": t["request"], "tools": t["candidate_tools"],
             "meta": {"rule": rule, "agent": t["provenance"]["agent"], "verifier": t["provenance"]["verifier"], "group": t["provenance"]["group"], "strategy": t["outcome"]["accepted_strategy"]}}
        sft.append({**b, "target": good})
        if A.norm(good) != A.norm(bad) and not (t["first"]["error"] or "").startswith(OUTAGE) and not (bad and bad["name"] is None):
            pref.append({**b, "chosen": good, "rejected": bad if bad else t["first"]["text"]})
    return sft, pref


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def audit(T, sft, pref, items):
    by = {t["id"]: t for t in T}
    ok = {x["id"]: by[x["id"]]["audit"]["accepted_correct"] for x in sft}
    col = [t for t in T if t["provenance"]["trainable"]]
    wrong = [t for t in col if not t["audit"]["first_correct"]]
    o = {"sft_rows": len(sft), "sft_right": sum(ok.values()), "pref_rows": len(pref), "pref_right": sum(ok[x["id"]] and not by[x["id"]]["audit"]["first_correct"] for x in pref),
         "pref_rejected_was_right": sum(by[x["id"]]["audit"]["first_correct"] for x in pref)}
    q = lambda m: m[-1]["content"].split("\n\n(Note:")[0].strip().lower()  # noqa: E731
    o["duplicate_requests"] = len(sft) - len({q(x["messages"]) for x in sft})
    ev = [i for i in items if i["split"] not in ("collect", "collect_injected")]
    evq = {q(i["messages"]) for i in ev if i["source"] == "toolenv"}
    o["exact_overlap_with_evaluation_requests"] = sum(q(x["messages"]) in evq for x in sft)
    W = [words(q(i["messages"])) for i in ev if i["source"] == "toolenv"]
    near = [max(len(words(q(x["messages"])) & w) / max(1, len(words(q(x["messages"])) | w)) for w in W) for x in sft if W]
    o["word_overlap_with_nearest_evaluation_request"] = {"median": round(float(np.median(near)), 2), "max": round(max(near), 2), "share_over_0.8": round(float(np.mean(np.array(near) > .8)), 3)} if near else None
    o["templates"] = {"collected": len({x["meta"]["group"] for x in sft}), "collected_right": len({x["meta"]["group"] for x in sft if ok[x["id"]]}), "all_collect": len({t["provenance"]["group"] for t in col}),
                      "with_a_wrong_first_step": len({t["provenance"]["group"] for t in wrong})}
    o["tools"] = {"collected": dict(collections.Counter(x["target"]["name"] for x in sft).most_common()), "needed_in_all_collect": dict(collections.Counter(t["audit"]["reference_tool"] or "(no tool)" for t in col).most_common()),
                  "needed_in_wrong": dict(collections.Counter(t["audit"]["reference_tool"] or "(no tool)" for t in wrong).most_common())}
    top = collections.Counter(x["meta"]["group"] for x in sft).most_common(3)
    o["largest_templates_share"] = round(sum(n for _, n in top) / max(1, len(sft)), 2)
    got = collections.Counter(by[x["id"]]["audit"]["failure_type"] or "first step was right (false alarm)" for x in sft)
    fixed = collections.Counter(by[x["id"]]["audit"]["failure_type"] for x in sft if ok[x["id"]])
    o["failure_types"] = {k: {"wrong_first_steps": n, "collected": got.get(k, 0), "collected_right": fixed.get(k, 0)} for k, n in collections.Counter(t["audit"]["failure_type"] for t in wrong).most_common()}
    o["false_alarms_collected"] = got.get("first step was right (false alarm)", 0)
    o["candidate_lists"] = {"distinct_in_collected": len({json.dumps([t["function"]["name"] for t in x["tools"]]) for x in sft}), "gold_position_varies": False}
    o["share_needing_no_tool"] = {"all_collect_requests": round(float(np.mean([t["audit"]["reference_tool"] is None for t in col])), 3), "collected_rows": 0.0}
    return o


def main(agent, rule="judge"):
    R, rs = raw(agent), A.load(agent)
    T = [trajectory(r, R, agent, rule) for r in rs]
    out = A.ROOT / "paper2-continual-learning/results"
    res = {}
    for u in A.RULES:
        t = [trajectory(r, R, agent, u) for r in rs]
        s, p = rows(t, u)
        res[u] = audit(t, s, p, A.rd("items_public.jsonl"))
    (out / f"P2_001_dataset_audit_{agent}.json").write_text(json.dumps(res, indent=1) + "\n")
    s, p = rows(T, rule)
    d = A.D / "export" / agent
    d.mkdir(parents=True, exist_ok=True)
    for n, x in (("trajectories", T), ("sft", s), ("preference", p)):
        (d / f"{n}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in x))
    print({u: {k: v[k] for k in ("sft_rows", "sft_right", "pref_rows", "pref_right", "pref_rejected_was_right")} for u, v in res.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
