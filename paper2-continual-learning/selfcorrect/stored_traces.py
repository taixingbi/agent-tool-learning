"""Natural self-correction inside episodes stored by earlier phases (no new inference; exploratory).  .venv-bfcl
Base, SFT and GRPO checkpoints of Qwen2.5-1.5B on in-house tasks whose reference solution is one call. Nothing is exported as training data."""
import collections
import copy
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envs as E  # noqa: E402

RUNS = {"base": ["results/p3_runs/w2/base_env_full.jsonl"], "base, sampled x8": ["results/p4_runs/w1/base_train_T1_n8.jsonl"], "SFT (E2)": ["results/p3_runs/w2/e2_env_full.jsonl"],
        "SFT (E2), sampled x8": ["results/p4_runs/w1/e2_train_T1_n8.jsonl"], "SFT on executed episodes (s20w)": ["results/p4e_runs/w4/s20w_confirm.jsonl"],
        "GRPO from s20w (gs030)": ["results/p4e_runs/w4/gs030_confirm.jsonl"]}


def main():
    tasks = {}
    for p in sorted(glob.glob(str(E.ROOT / "data/processed/p[34]*/*tasks*.jsonl"))):
        for x in map(json.loads, open(p)):
            tasks.setdefault((x["task_id"], x["prompt"]), x)
    out = {}
    for name, files in RUNS.items():
        c, fam = collections.Counter(), collections.Counter()
        for ep in (json.loads(x) for f in files for x in open(E.ROOT / f)):
            user = next(m["content"] for m in ep["messages"] if m["role"] == "user")
            t = tasks.get((ep["task_id"], user))
            if t is None:
                c["task text not found"] += 1
                continue
            st = t["hidden"]["oracle"]["steps"]
            if t["hidden"]["failure_plan"]:
                continue
            if t["family"] == "G2_invalid_arg_recovery":
                t = copy.deepcopy(t)
                t["hidden"]["oracle"]["steps"] = st = st[-1:]
            if len(st) != 1:
                continue
            tr = [s for s in ep["trace"] if s["error"] is None or s["error"]["code"] not in ("EPISODE_TERMINATED", "LIMIT_EXCEEDED")]
            c["episodes"] += 1
            if not tr:
                c["no call"] += 1
                continue
            it, g = {"source": "toolenv"}, {"task": t, "injected": False}
            ok = [E.judge_gold(it, g, {"name": s["tool"], "arguments": s["arguments"]}) for s in tr]
            if ok[0]:
                c["first call right"] += 1
                continue
            err = tr[0]["status"] == "error"
            k = "after error" if err else "silent"
            c[f"wrong first, {k}"] += 1
            changed = [i for i, s in enumerate(tr) if i and (s["tool"], s["arguments"]) != (tr[0]["tool"], tr[0]["arguments"])]
            c[f"wrong first, {k}: made a different later call"] += bool(changed)
            c[f"wrong first, {k}: some later call right"] += any(ok[1:])
            done = [i for i in changed if tr[i]["status"] == "ok"]
            if done:                                     # the label an error-free rule would store: the last different call that ran
                c[f"label stored, {k}"] += 1
                c[f"label stored, {k}: right"] += ok[done[-1]]
                fam[t["template"]] += ok[done[-1]]
        out[name] = {**c, "templates_with_right_labels": sum(v > 0 for v in fam.values())}
        print(name, json.dumps(out[name]))
    (E.ROOT / "paper2-continual-learning/results/P2_001_stored_traces.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
