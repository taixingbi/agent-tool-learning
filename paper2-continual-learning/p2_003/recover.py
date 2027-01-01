"""P2-003 retries (.venv-p2).  P2_STAGE=<folder> recover.py AGENT --arms R0,... --scope param|alarm [--limit N]   -> <AGENT>_retry.jsonl   (resumable)

scope param: wrong first attempts with the right tool and wrong parameters (chosen with the hidden label; the population of the main comparison).
scope alarm: every request the run-time alarm flags (the call failed, or Mistral's own answer differs). No label is used for the choice.
Only the oracle arms R3o, R4o and R5 read hidden information."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_002")]
import evidence as V  # noqa: E402
import stages as S  # noqa: E402

A, P, R = S.A, S.P, S.R
BIG, K, TEMP = "mistral24b-4bit", 2, .7
TAIL = " Make the corrected tool call now.)"


def practical(item, att, other):
    """-> (type, parameters, checker's arguments if it used the same tool)."""
    kind, ps = V.locate(item, att, other)
    same = bool(other and att["call"] and other.get("name") == att["call"]["name"])
    return kind, ps, (other["arguments"] or {}) if same else {}


def prompt(item, att, arm, other=None, ref=None, wrong=None):
    """-> (messages, hint text)."""
    if arm == "R0":
        return P.base(item), ""
    m = P.correction(item, att)
    assert m[-1]["content"].endswith(TAIL)
    if arm == "R1":
        return m, ""
    if arm == "R5":
        h = f"The correct call is: {json.dumps(ref, ensure_ascii=False)}"
    elif arm in ("R3o", "R4o"):
        h = V.hint(arm[:2], item, att, "WRONG_ARGUMENTS", wrong, ref["arguments"])
    else:
        kind, ps, o = practical(item, att, other)
        h = V.hint(arm, item, att, kind, ps, o)
        if kind == "NO_TOOL_NEEDED":
            m[-1]["content"] = m[-1]["content"][:-len(TAIL)] + " " + h + " If so, answer directly or ask for the missing details; otherwise make the corrected tool call.)"
            return m, h
    m[-1]["content"] = m[-1]["content"][:-len(TAIL)] + (" " + h if h else "") + TAIL
    return m, h


def alarm(att, big):
    return att["obs"]["status"] == "error" or not A.same(att, big)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agent")
    ap.add_argument("--arms", required=True)
    ap.add_argument("--scope", choices=["param", "alarm"], required=True)
    ap.add_argument("--samples", default="0,1", help="which of the two samples to run")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    P.GRANITE = a.agent.startswith("granite")
    it, first = S.items(), {r["key"]: r for r in S.rd(f"{a.agent}_first_obs.jsonl")}
    big = {r["key"]: r for r in S.rd(f"{BIG}_first_obs.jsonl")}
    hid = {r["key"]: r for r in S.rd(f"{a.agent}_wrongparams.jsonl")} if a.scope == "param" else {}
    ids = [k for k in hid if hid[k]["wrong"]] if a.scope == "param" else [k for k in first if k in big and alarm(first[k], big[k])]
    print(a.agent, a.scope, len(ids), "requests", flush=True)
    e = None if a.dry else __import__("engine").Engine(a.agent)
    for arm in a.arms.split(","):
        for s in map(int, a.samples.split(",")):
            jobs = []
            for k in ids:
                h = hid.get(k, {}) if arm in ("R3o", "R4o", "R5") else {}
                m, t = prompt(it[k], first[k], arm, big[k]["call"] if k in big else None, h.get("ref"), h.get("wrong"))
                jobs.append({"key": f"{k}|{arm}.{s}", "messages": m, "tools": it[k]["tools"], "hint": t})
            jobs.sort(key=lambda j: it[j["key"].split("|")[0]]["list_id"])
            if a.dry:
                print(arm, jobs[0]["messages"][-1]["content"][-900:], "\n")
                break
            R.stage(S.D / f"{a.agent}_retry.jsonl", jobs, lambda js, s=s: [{**r, "hint": j["hint"]} for r, j in zip(R.act(e, js, TEMP, 101 + s), js)])


if __name__ == "__main__":
    main()
