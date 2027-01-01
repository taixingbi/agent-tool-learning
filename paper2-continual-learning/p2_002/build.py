"""Fresh single-turn requests with varied candidate lists (.venv-bfcl).  -> data/processed/p2_002/items_{public,hidden}.jsonl and a manifest

Roles: `fresh` (core tasks and the expenses domain, as in P2-001 `collect`) may become training data.  `orders` (a domain with other tools;
its repository role is development only) is used for testing and is never exported. Nothing comes from a sealed or confirmation set.
Every request is one user message. No scripted outage here."""
import collections
import hashlib
import json
import os
import random
import sys
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "0" and __name__ == "__main__":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, *sys.argv])
P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "selfcorrect"))
import build_items as B  # noqa: E402
import envs as E  # noqa: E402

OUT = E.ROOT / "data/processed/p2_002"
SEED = 30001
N_LISTS, PER_CORE, PER_EXP, PER_ORD = 40, 11, 5, 8
TAG, MIN_IN, MANIFEST, EARLIER = "p2_002", 8, "P2_002_items_manifest.json", ()      # p2_003/build.py sets other values


def tasks():
    from src.environment.p4h_families import make_task as mh
    from src.environment.taskgen import make_task as mk
    for f in B.ONE + B.NONE:
        for t in (0, 1):
            for i in range(PER_CORE):
                x = mk(f, t, TAG, i, SEED)
                s = x["hidden"]["oracle"]["steps"]
                if f == "G2_invalid_arg_recovery":
                    x["hidden"]["oracle"]["steps"] = s[-1:]
                elif len(s) > 1:
                    continue
                yield x, "fresh"
    for dom, split, tp, n in (("fresh", "p4h_train", range(4), PER_EXP), ("orders", "p4h_dev", range(2), PER_ORD)):
        for f in B.EXP + B.EXPN:
            for t in tp:
                for i in range(n):
                    x = mh(f, t, split, i, SEED)
                    if len(x["hidden"]["oracle"]["steps"]) <= 1:
                        yield x, dom


def lists(names, must, rng):
    """N_LISTS candidate lists of 6 to 14 tools in random order; every needed tool is in at least 8 of them."""
    out = [rng.sample(names, rng.randint(6, 14)) for _ in range(N_LISTS)]
    for m in must:
        while sum(m in x for x in out) < MIN_IN:
            x = rng.choice([x for x in out if m not in x])
            x.insert(rng.randrange(len(x) + 1), m)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    from src.environment.env import TaskStore, ToolEnv
    from src.environment.rollout import SYSTEM_PROMPT
    old = B.old_prompts() | {json.loads(x)["messages"][-1]["content"].strip().lower() for x in open(B.OUT / "items_public.jsonl") if '"source": "toolenv"' in x}
    for f in EARLIER:
        old |= {json.loads(x)["messages"][-1]["content"].strip().lower() for x in open(f)}
    seen, drop, T = set(), collections.Counter(), []
    for x, role in tasks():
        k = x["prompt"].strip().lower()
        if k in old or k in seen:
            drop["seen before" if k in old else "duplicate"] += 1
            continue
        seen.add(k)
        env = ToolEnv(TaskStore([x]))
        env.reset(x["task_id"])
        T.append((x, role, {t["function"]["name"]: t for t in env.get_available_tools()}))
    pub, hid = [], []
    for role in ("fresh", "orders"):
        R = [t for t in T if t[1] == role]
        names = sorted({n for _, _, tools in R for n in tools})
        gold = lambda x: x["hidden"]["oracle"]["steps"][0]["tool"] if x["hidden"]["oracle"]["steps"] else None  # noqa: E731
        must = sorted({gold(x) for x, _, _ in R} - {None})
        rng = random.Random(f"{SEED}:lists:{role}")
        spec = {n: t for _, _, tools in R for n, t in tools.items()}
        L = lists(names, must, rng)
        need = collections.Counter(gold(x) for x, _, _ in R if gold(x))
        pool = [n for n, c in need.items() for _ in range(c)]
        for x, _, _ in R:
            r = random.Random(f"{SEED}:{x['task_id']}")
            # a request that needs no tool gets its list exactly as if it needed a randomly drawn one, so the list says nothing about the label
            anchor = gold(x) or r.choice(pool)
            cand = r.choice([c for c in L if anchor in c])
            pub.append({"item_id": "toolenv:" + x["task_id"], "source": "toolenv", "split": role, "group": x["template"], "family": x["family"], "system": SYSTEM_PROMPT,
                        "messages": [{"role": "user", "content": x["prompt"]}], "tools": [spec[n] for n in cand], "list_id": f"{role}{L.index(cand)}"})
            hid.append({"task": x, "injected": False})
    man = {"seed": SEED, "dropped": dict(drop), "counts": dict(collections.Counter(p["split"] for p in pub)), "no_tool": dict(collections.Counter(p["split"] for p, h in zip(pub, hid) if not h["task"]["hidden"]["oracle"]["steps"])),
           "templates": {s: len({p["group"] for p in pub if p["split"] == s}) for s in ("fresh", "orders")}, "candidate_lists": len({p["list_id"] for p in pub}), "sha256": {}}
    for name, rows in (("items_public.jsonl", pub), ("items_hidden.jsonl", [{"item_id": p["item_id"], **h} for p, h in zip(pub, hid)])):
        (OUT / name).write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows))
        man["sha256"][name] = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
    bad = [p["item_id"] for p, h in zip(pub, hid) if h["task"]["hidden"]["oracle"]["steps"]
           and not E.judge_gold(p, h, {"name": (o := h["task"]["hidden"]["oracle"]["steps"][0])["tool"], "arguments": o["arguments"]})]
    man["reference_calls_that_fail"] = bad
    (P2 / "results" / MANIFEST).write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
