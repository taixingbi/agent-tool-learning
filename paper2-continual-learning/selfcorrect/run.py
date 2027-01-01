"""Model stages. Each stage reads and writes JSONL, resumes where it stopped and never opens the label file. Runs in .venv-p2.

  run.py first   --agent qwen1.5b            first attempt (greedy)
  run.py solve   --agent qwen7b-4bit         the larger model answers the same requests on its own
  run.py recover --agent qwen1.5b            B1, B2, B3 for the ids in <agent>_recover_ids.json
  run.py verify  --agent qwen1.5b --by qwen7b-4bit --stage first|recover
"""
import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(ROOT)]
import prompts as P  # noqa: E402
from src.evaluation.parser import parse_tool_calls  # noqa: E402

import os; D = Path(os.environ.get("P2_DATA", str((E.ROOT if "E" in globals() else ROOT) / "data/processed/p2")))
N = {"bfcl": 240, "apibank": 200}
CHUNK = int(os.environ.get("P2_CHUNK", 60))
GRANITE = "<|tool_call|>"


def rd(p):
    return [json.loads(x) for x in open(p)] if Path(p).exists() else []


def sample(items):
    """All collection items; BFCL and API-Bank by seeded shuffle of whole scenarios or dialogues."""
    keep = [i for i in items if i["split"] in ("collect", "collect_injected")]
    for s, n in N.items():
        g = {}
        for i in items:
            if i["source"] == s:
                g.setdefault(i["group"], []).append(i)
        ks = sorted(g)
        random.Random(f"p2-001:{s}").shuffle(ks)
        out = []
        for k in ks:
            if len(out) >= n:
                break
            out += g[k]
        keep += out[:n]
    return keep


def parse(text):
    if GRANITE in text:                                          # Granite writes <|tool_call|>[{...}] up to the end of the turn
        text = text.replace(GRANITE, "<tool_call>", 1).split("<|end_of_text|>")[0] + "</tool_call>"
    r = parse_tool_calls(text)
    if r.calls:
        return r.calls[0], len(r.calls)
    if r.n_blocks:
        return {"name": None, "arguments": None}, r.n_blocks      # tried to call, unreadable
    return None, 0


def stage(path, jobs, fn):
    """jobs: list of dicts with a 'key'; fn(list of jobs) -> list of results. Appends after every chunk."""
    done = {r["key"] for r in rd(path)}
    todo = [j for j in jobs if j["key"] not in done]
    print(path.name, "total", len(jobs), "to do", len(todo), flush=True)
    for k in range(0, len(todo), CHUNK):
        part = todo[k:k + CHUNK]
        with open(path, "a") as f:
            for j, r in zip(part, fn(part)):
                f.write(json.dumps({"key": j["key"], **r}, ensure_ascii=False) + "\n")
        print(path.name, k + len(part), "/", len(todo), flush=True)


def act(e, jobs, temperature=0.0, seed=0):
    out = e.run([e.render(j["messages"], j["tools"]) for j in jobs], 200, temperature, seed)
    res = []
    for o in out:
        c, n = parse(o["text"])
        res.append({"text": o["text"], "call": c, "n_calls": n, "n_prompt": o["n_prompt"], "n_out": o["n_out"], "s": o["s"]})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["first", "solve", "recover", "verify"])
    ap.add_argument("--agent", default="qwen1.5b")
    ap.add_argument("--by", default="qwen7b-4bit")
    ap.add_argument("--stage", dest="what", default="first")
    ap.add_argument("--sources", default="toolenv,bfcl,apibank")
    a = ap.parse_args()
    P.GRANITE = a.agent.startswith("granite")
    from engine import Engine
    items = [i for i in sample(rd(D / "items_public.jsonl")) if i["source"] in a.sources.split(",")]
    by = {i["item_id"]: i for i in items}
    order = sorted(items, key=lambda i: (i["source"] != "toolenv", i["source"], json.dumps([t["function"]["name"] for t in i["tools"]]), i["item_id"]))
    if a.stage in ("first", "solve"):
        e = Engine(a.agent)
        jobs = [{"key": i["item_id"], "messages": P.base(i), "tools": i["tools"]} for i in order]
        stage(D / f"{a.agent}_first.jsonl", jobs, lambda js: act(e, js))
        return
    first = {r["key"]: r for r in rd(D / f"{a.agent}_first_obs.jsonl")}
    if a.stage == "recover":
        ids = [k for k in json.loads((D / f"{a.agent}_recover_ids.json").read_text()) if k in by]
        e = Engine(a.agent)
        path = D / f"{a.agent}_recover.jsonl"
        stage(path, [{"key": k + "|B1", "messages": P.base(by[k]), "tools": by[k]["tools"]} for k in ids], lambda js: act(e, js, 0.7, 7))
        stage(path, [{"key": k + "|B2", "messages": P.base(by[k]), "tools": [t for t in by[k]["tools"] if t["function"]["name"] != first[k]["call"]["name"]]}
                     for k in ids if first[k]["call"] is not None], lambda js: act(e, js))

        stage(path, [{"key": k + "|B3n", "messages": P.correction(by[k], first[k]), "tools": by[k]["tools"]} for k in ids], lambda js: act(e, js))

        def b3(js):
            dg = e.run([e.render(P.diagnosis(by[j["id"]], first[j["id"]]), by[j["id"]]["tools"]) for j in js], 60)
            todo = []
            for j, d in zip(js, dg):
                c, it, at = P.parse_cause(d["text"]), by[j["id"]], first[j["id"]]
                drop = at["call"]["name"] if c == "WRONG_TOOL" and at["call"] else None
                todo.append({"messages": P.correction(it, at, d["text"], c), "tools": [t for t in it["tools"] if t["function"]["name"] != drop], "d": d, "c": c, "drop": drop})
            return [{**r, "diagnosis": t["d"]["text"], "cause": t["c"], "excluded": t["drop"], "s": round(r["s"] + t["d"]["s"], 3),
                     "n_prompt": r["n_prompt"] + t["d"]["n_prompt"], "n_out": r["n_out"] + t["d"]["n_out"]} for r, t in zip(act(e, todo), todo)]
        stage(path, [{"key": k + "|B3", "id": k} for k in ids], b3)
        return
    rows = rd(D / f"{a.agent}_{a.what}_obs.jsonl")
    e = Engine(a.by)
    uniq, jobs = {}, []
    for r in rows:                                                # the same step on the same item is judged once
        k = r["key"].split("|")[0]
        if k not in by:
            continue
        if r["call"] is not None and r["obs"]["status"] == "error" and a.what == "recover":
            continue                                              # a failed correction is never accepted, so it is not judged
        s = k + "|" + json.dumps([r["call"], r["obs"]["status"]] if r["call"] else [None, r["text"]], sort_keys=True)
        if s not in uniq:
            uniq[s] = 1
            jobs.append({"key": s, "messages": P.verifier(by[k], r), "tools": None})
    stage(D / f"{a.agent}_verify_{a.by}.jsonl", jobs, lambda js: [{"p_yes": o["p_yes"], "n_prompt": o["n_prompt"], "s": o["s"]}
                                                                  for o in e.run([e.render(j["messages"]) for j in js], score=("Yes", "No"))])


if __name__ == "__main__":
    main()
