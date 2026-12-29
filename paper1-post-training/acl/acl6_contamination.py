"""Paper 1 ACL Tier 3 / ACL-6 (D-109): semantic near-duplicate and exposure audit of the new partitions (CPU; before inference).
  HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/acl6_contamination.py   -> results/ACL6_contamination.json
bge-m3 (same model and method as acl5_embed.py: dense CLS, L2-normalised, max length 512, CPU). Request embeddings of the
D-107 training inputs and the Tier 2 benchmarks are reused from data/processed/pt/acl5/_embeddings.npz; the ACL-6 requests
and the ACL-1 eval requests are embedded here. For every ACL-6 request: max cosine to (a) the checkpoint-training inputs
(ACL-1 train_std / train_hn / grpo_pool_hn), (b) project-history evaluation requests (ACL-1 eval, ACL-1 dev, Tier 2 test and
dev items), (c) the other ACL-6 partitions. Threshold 0.90 (the Tier 2 rule) flags; nothing is relabelled or removed (the
lexical rules in acl6_build.py are the registered exclusion rules; this audit reports what remains)."""
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PT = ROOT / "data/processed/pt"
THR = 0.90


def rows(p):
    return [json.loads(l) for l in open(p)]


def main():
    import torch
    from transformers import AutoModel, AutoTokenizer
    z = np.load(PT / "acl5/_embeddings.npz")
    old_t = json.loads(str(z["texts"]))
    old = {t: i for i, t in enumerate(old_t)}
    OV = z["vectors"].astype(np.float32)
    parts = {p: rows(PT / f"acl6/{p}.jsonl") for p in ("holdout", "cal", "sel", "opt", "pareto")}
    req = {p: sorted({e["request"] for e in v}) for p, v in parts.items()}
    train = sorted({e["request"] for s in ("train_std", "train_hn", "grpo_pool_hn") for e in rows(PT / f"acl1/{s}.jsonl")})
    hist = sorted({e["request"] for e in rows(PT / "acl1/eval.jsonl")} | {e["request"] for e in rows(PT / "acl1/dev.jsonl")} |
                  {e["request"] for f in sorted((PT / "acl5").glob("*_test.jsonl")) + sorted((PT / "acl5").glob("*_dev.jsonl")) for e in rows(f)})
    need = sorted({t for v in req.values() for t in v} | set(train) | set(hist))
    todo = [t for t in need if t not in old]
    tok = AutoTokenizer.from_pretrained("BAAI/bge-m3", local_files_only=True)
    model = AutoModel.from_pretrained("BAAI/bge-m3", local_files_only=True, torch_dtype=torch.float32).eval()
    torch.set_num_threads(8)
    NV = np.zeros((len(todo), model.config.hidden_size), np.float32)
    order = sorted(range(len(todo)), key=lambda i: len(todo[i]))
    with torch.no_grad():
        for s in range(0, len(order), 32):
            idx = order[s:s + 32]
            b = tok([todo[i] for i in idx], padding=True, truncation=True, max_length=512, return_tensors="pt")
            NV[idx] = torch.nn.functional.normalize(model(**b).last_hidden_state[:, 0].float(), dim=-1).numpy()
    new = {t: i for i, t in enumerate(todo)}
    vec = lambda ts: np.stack([OV[old[t]] if t in old else NV[new[t]] for t in ts])  # noqa: E731
    TR, HI = vec(train), vec(hist)
    out = {"decision": "D-109", "model": "BAAI/bge-m3", "threshold": THR, "embedded_here": len(todo), "reused": len(need) - len(todo),
           "reference_sets": {"checkpoint_training_requests": len(train), "history_eval_requests": len(hist)}, "partitions": {}}
    allv = {p: vec(t) for p, t in req.items()}
    for p, ts in req.items():
        V = allv[p]
        others = np.concatenate([allv[q] for q in req if q != p])
        a, b, c = (V @ TR.T).max(1), (V @ HI.T).max(1), (V @ others.T).max(1)
        rec = {"requests": len(ts)}
        for nm, x in (("vs_checkpoint_training", a), ("vs_history_eval", b), ("vs_other_acl6_partitions", c)):
            rec[nm] = {"median": round(float(np.median(x)), 4), "p99": round(float(np.percentile(x, 99)), 4), "max": round(float(x.max()), 4),
                       f"n_ge_{THR}": int((x >= THR).sum())}
        out["partitions"][p] = rec
        if p == "holdout":
            per = {t: {"max_cos_checkpoint_training": round(float(x), 4), "max_cos_history_eval": round(float(y), 4)} for t, x, y in zip(ts, a, b)}
            (PT / "acl6/_holdout_semantic_flags.json").write_text(json.dumps(per) + "\n")
    # tool exposure: holdout gold names vs D-107 training inputs and earlier evaluation golds
    from routing_core_shim import norm_name  # noqa: F401  (resolved below)
    return out


if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(ROOT / "paper1-tool-routing")]
    from routing.core import norm_name
    sys.modules["routing_core_shim"] = type(sys)("routing_core_shim")
    sys.modules["routing_core_shim"].norm_name = norm_name
    out = main()
    hold = rows(PT / "acl6/holdout.jsonl")
    tr_g, tr_c = set(), set()
    for s in ("train_std", "train_hn", "grpo_pool_hn"):
        for e in rows(PT / f"acl1/{s}.jsonl"):
            tr_c |= {norm_name(c["name"]) for c in e["candidates"]}
            if e["label"] == "tool":
                tr_g.add(norm_name(e["gold_name"]))
    acl6_other_c = {norm_name(c["name"]) for p in ("cal", "sel", "opt", "pareto") for e in rows(PT / f"acl6/{p}.jsonl") for c in e["candidates"]}
    acl6_other_g = {norm_name(e["gold_name"]) for p in ("cal", "sel", "opt", "pareto") for e in rows(PT / f"acl6/{p}.jsonl") if e["label"] == "tool"}
    tex = {}
    for tr in ("seen_tool", "unseen_tool", "unseen_family"):
        g = {norm_name(e["gold_name"]) for e in hold if e["track"] == tr}
        tex[tr] = {"distinct_golds": len(g), "gold_in_checkpoint_training_golds": len(g & tr_g),
                   "gold_in_checkpoint_training_candidates": len(g & tr_c), "gold_in_other_acl6_golds": len(g & acl6_other_g),
                   "gold_in_other_acl6_candidates": len(g & acl6_other_c)}
    out["holdout_tool_exposure"] = tex
    per = json.loads((PT / "acl6/_holdout_semantic_flags.json").read_text())
    ck = sorted({e["provenance"]["pid"] for e in hold if per[e["request"]]["max_cos_checkpoint_training"] >= THR})
    hi = sorted({e["provenance"]["pid"] for e in hold if per[e["request"]]["max_cos_history_eval"] >= THR})
    by = lambda pids: dict(__import__("collections").Counter(next(e["track"] for e in hold if e["provenance"]["pid"] == q) for q in pids))  # noqa: E731
    out["holdout_semantic_flags"] = {"ckpt_semantic_ge_0.90": {"requests": len(ck), "by_track": by(ck),
                                                               "pids_sha256": hashlib.sha256(json.dumps(ck).encode()).hexdigest()},
                                     "history_semantic_ge_0.90": {"requests": len(hi), "by_track": by(hi),
                                                                  "pids_sha256": hashlib.sha256(json.dumps(hi).encode()).hexdigest()},
                                     "pids_ckpt": ck, "pids_history": hi}
    dst = ROOT / "results/ACL6_contamination.json"
    dst.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
