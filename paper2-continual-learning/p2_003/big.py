"""Everything Mistral does, in one load with a hard stop (.venv-p2).   big.py STOPTIME(HHMM) TASK...
Tasks, in order:  answers:new           its own answers to S2 (whole lists in random order, so an early stop leaves a random part)
                  approve:old|new       approval of corrections that match its own answer, for alarmed requests (the only ones V3 can accept)
                  approve-all:new       approval of every other correction that ran
Resumable; writes the same files as p2_002/stages.py."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "p2_002")]
import recover as C  # noqa: E402

S, P = C.S, C.P
ROOT = HERE.parents[1] / "data/processed/p2_003"


def main(stop, tasks):
    import local as L
    t0, m = time.time(), L.Seq(C.BIG)
    print(f"loaded in {time.time() - t0:.0f} s", flush=True)
    for task in tasks:
        what, which = task.split(":")
        S.D = ROOT / which
        it = S.items()
        if what == "answers":
            path = S.D / f"{C.BIG}_first.jsonl"
            jobs = sorted(((hashlib.sha256(i["list_id"].encode()).hexdigest(), m.render(P.base(i), i["tools"]), k) for k, i in it.items()))
            jobs = [(k, p) for _, p, k in jobs]

            def go(p):
                r = m.greedy(p, call_only=True)
                c = L.parse_mistral(r["text"])
                return {**r, "call": c, "n_calls": int(c is not None)}
        else:
            path = S.D / f"check_{C.BIG}.jsonl"
            big, jobs = {r["key"]: r for r in S.rd(f"{C.BIG}_first_obs.jsonl")}, {}
            for a in ("qwen1.5b", "qwen7b-4bit", "granite2b"):
                P.GRANITE = a.startswith("granite")
                first = {r["key"]: r for r in S.rd(f"{a}_first_obs.jsonl")}
                for r in S.rd(f"{a}_retry_obs.jsonl"):
                    k, arm = r["key"].split("|")
                    if k in big and r["obs"]["status"] == "ok" and arm.split(".")[0] in ("R1", "R2", "R3", "R4") and C.alarm(first[k], big[k]) and (what == "approve-all" or C.A.same(r, big[k])):
                        jobs[S.vkey(k, r)] = m.render(S.question(it[k], r, "overall"))
            jobs, go = sorted(jobs.items(), key=lambda x: x[1]), m.p_yes
        done = {r["key"] for r in map(json.loads, open(path))} if path.exists() else set()
        todo = [j for j in jobs if j[0] not in done]
        print(task, "total", len(jobs), "to do", len(todo), flush=True)
        with open(path, "a") as f:
            for n, (k, p) in enumerate(todo, 1):
                if time.strftime("%H%M") >= stop or not m.safe():
                    print("STOPPED", task, "after", n - 1, flush=True)
                    return
                f.write(json.dumps({"key": k, **go(p)}, ensure_ascii=False) + "\n")
                f.flush()
                if n % 25 == 0:
                    print(task, n, f"{time.time() - t0:.0f} s", flush=True)
    print("ALL DONE", f"{time.time() - t0:.0f} s", flush=True)


main(sys.argv[1], sys.argv[2:])
