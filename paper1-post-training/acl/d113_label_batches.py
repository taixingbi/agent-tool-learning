"""Paper 1 D-113 amendment A1: batches for a blinded AI reading of the tools offered on ACL-9 NO_CALL items (before any inference).
  .venv/bin/python -I paper1-post-training/acl/d113_label_batches.py  -> data/processed/pt/d113/review/batch_{0..3}.txt + batch_map.json
One entry per request: the request and the union of tools offered on its NO_CALL lists that are at all close to the request or to the
removed gold (bge-m3 cosine to the request >= 0.45 or to the removed gold >= 0.55). The reader sees no label and is not told a tool was removed."""
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("", "paper1-tool-routing", "paper1-tool-routing/scripts", "paper1-post-training/data", "paper1-post-training/acl"):
    sys.path.insert(0, str(ROOT / p))
import d113_common as C13  # noqa: E402
from pt_n9_build import load_registry  # noqa: E402

reg, M = load_registry()
ix = {(t["name"], t["description"]): i for i, t in enumerate(reg)}
byn = {}
for i, t in enumerate(reg):
    byn.setdefault(t["name"], []).append(i)
ex = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"])
G = {}
for line in open(ROOT / "data/processed/pt/acl9/holdout.jsonl"):
    e = json.loads(line)
    p = e["provenance"]["pid"]
    if p in ex or e["track"] == "intrinsic":
        continue
    g = G.setdefault(p, {"request": e["request"], "tools": set(), "gold": None})
    if e["label"] == "tool":
        g["gold"] = next(ix[(c["name"], c["description"])] for c in e["candidates"] if c["tool_id"] in e["gold"])
    else:
        g["tools"] |= {ix[(c["name"], c["description"])] for c in e["candidates"]}
P = sorted(G)
Q = C13.embed([G[p]["request"] for p in P])
rng = random.Random(113401)
order = list(range(len(P)))
rng.shuffle(order)
out, mp = [[] for _ in range(4)], {}
nt = 0
for n, j in enumerate(order):
    g = G[P[j]]
    keep = [i for i in g["tools"] if float(M[i] @ Q[j]) >= 0.45 or (g["gold"] is not None and float(M[i] @ M[g["gold"]]) >= 0.55)]
    rng.shuffle(keep)
    nt += len(keep)
    mp[str(n)] = {"pid": P[j], "tools": keep, "n_offered": len(g["tools"])}
    out[n % 4].append(f"### {n}\nREQUEST: {g['request']}\n" + "\n".join(f"[{k}] {reg[i]['name']}: {reg[i]['description'][:260]}" for k, i in enumerate(keep)))
O = ROOT / "data/processed/pt/d113/review"
for b, o in enumerate(out):
    (O / f"batch_{b}.txt").write_text("\n\n".join(o) + "\n")
(O / "batch_map.json").write_text(json.dumps(mp))
print(len(P), "requests", nt, "tools shown", [sum(map(len, o)) for o in out], "chars; offered", sum(m["n_offered"] for m in mp.values()))
