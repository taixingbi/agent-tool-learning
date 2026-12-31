"""Paper 1 D-116 (exploratory): per-item features of every candidate list, with and without the request (CPU).

  OMP_NUM_THREADS=8 .venv-bfcl/bin/python -I paper1-post-training/acl/d116_features.py     # -> data/processed/pt/d116/features.json (local, gitignored)

LIST features never use the request, the gold or the label. REQUEST features compare the request with the listed tools.
Embeddings: bge-m3 as in all earlier steps; texts without a stored vector are embedded here and cached in data/processed/pt/d116/.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PT, OUT = ROOT / "data/processed/pt", ROOT / "data/processed/pt/d116"
sys.path.insert(0, str(Path(__file__).resolve().parent))
SETS = {"I5": "acl9/holdout", "I3": "acl7/holdout", "I4": "acl8/holdout", "I4cal": "acl8/cal", "I2": "acl6/holdout", "API-Bank": "d110/apibank_test", "BFCL": "acl5/bfcl_test", "When2Call": "acl5/w2c_test", "MetaTool": "acl5/mt_test",
        "train_std": "acl1/train_std", "train_hn": "acl1/train_hn", "train_s3": "d113/train_s3", "train_s4": "d113/train_s4", "train_s5": "d113/train_s5"}
LIST = ["k", "cos_mean", "nn_mean", "hub_top40", "hub_margin", "jac_nn", "jac_hub", "len_mean"]
REQ = ["req_max", "req_second", "req_mean", "req_n_near", "req_jac_max", "req_centre_cos"]


def main():
    import d113_common as C13
    OUT.mkdir(parents=True, exist_ok=True)
    C13.CACHE_D113, C13.CACHE = C13.CACHE, OUT / "_embeddings.npz"            # never write to the D-113 cache
    data = {n: [json.loads(x) for x in open(PT / f"{f}.jsonl")] for n, f in SETS.items()}
    tx = lambda c: f"{c['name']}: {c['description']}"  # noqa: E731
    E = {}
    for f in (ROOT / "data/processed/paper1/embeddings.npz", PT / "n2_embeddings.npz", PT / "acl5/_embeddings.npz", C13.CACHE_D113, C13.CACHE):
        if f.exists():
            z = np.load(f, allow_pickle=False)
            V = z["vectors"].astype(np.float32)
            V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
            E.update(zip(json.loads(str(z["texts"])), V))
    need = sorted({t for R in data.values() for r in R for t in [r["request"]] + [tx(c) for c in r["candidates"]] if t not in E})
    print("to embed:", len(need), flush=True)
    if need:
        E.update(zip(need, C13.embed(need)))
    words = lambda t: frozenset(re.findall(r"[a-z]+", t.lower().replace("_", " ")))  # noqa: E731
    W, out = {}, {}
    jac = lambda a, b: len(a & b) / max(1, len(a | b))  # noqa: E731
    for n, R in data.items():
        rows = []
        for r in R:
            T = [tx(c) for c in r["candidates"]]
            K = len(T)
            if K < 2:
                continue
            tk = [W.setdefault(t, words(t)) for t in T]
            M = np.stack([E[t] for t in T])
            S = M @ M.T
            np.fill_diagonal(S, np.nan)
            m40 = max(1, round(0.4 * (K - 1)))
            top = (-np.sort(-np.nan_to_num(S, nan=-1), 1))[:, :m40].mean(1)
            hub = int(top.argmax())
            q = M @ E[r["request"]]
            qs = -np.sort(-q)
            wq = words(r["request"])
            g = next((i for i, c in enumerate(r["candidates"]) if c["tool_id"] in r["gold"]), None)
            f = {"k": K, "cos_mean": np.nanmean(S), "nn_mean": np.nanmax(S, 1).mean(), "hub_top40": top[hub], "hub_margin": top[hub] - np.median(top),
                 "jac_nn": np.mean([max(jac(tk[a], tk[b]) for b in range(K) if b != a) for a in range(K)]) if K <= 60 else np.nan, "jac_hub": np.sort([jac(tk[hub], tk[b]) for b in range(K) if b != hub])[::-1][:m40].mean(),
                 "len_mean": np.mean([len(t) for t in T]), "req_max": qs[0], "req_second": qs[1], "req_mean": q.mean(), "req_n_near": int((q > 0.5).sum()), "req_jac_max": max(jac(wq, t) for t in tk), "req_centre_cos": q[hub]}
            row = {k: round(float(v), 5) for k, v in f.items()}
            row.update(id=r["id"], label=int(r["label"] == "tool"), type=str(r.get("subtype")), track=str(r.get("track")), pid=str(r["provenance"].get("pid") or r["id"]), tool=r.get("gold_name") or r["provenance"].get("removed_gold"),
                       gold_req_cos=None if g is None else round(float(q[g]), 5), gold_req_rank=None if g is None else int((q > q[g]).sum()), gold_pos=None if g is None else round(g / (K - 1), 3), gold_nn=None if g is None else round(float(np.nanmax(S[g])), 5), family=r["provenance"].get("family"))
            rows.append(row)
        out[n] = rows
        print(n, len(rows), flush=True)
    (OUT / "features.json").write_text(json.dumps(out))


if __name__ == "__main__":
    main()
