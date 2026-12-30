"""Paper 1 D-111: exposure audit of the new sealed ACL-8 holdout BEFORE any inference (CPU); a copy of d110_contamination.py
with ACL-7, its cal split and the API-Bank D-110 files added to the evaluation history. The D-111 GRPO pool (ACL-1
grpo_pool_hn) is already part of the checkpoint-training reference (a).
  HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/d111_contamination.py  -> results/D111_contamination.json
Per request: exact / normalised overlap with every earlier project request; bge-m3 max cosine (method of acl5_embed.py)
to (a) the D-107 checkpoint-training requests, (b) every earlier evaluation request (ACL-1 eval/dev, Tier 2, ACL-6). Tools:
gold-name overlap with the D-107 training candidates and with every earlier project candidate list. Registered rule (as in
D-109): requests with cosine >= 0.90 to (a) or (b) are excluded from the PRIMARY population (listed here)."""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PT = ROOT / "data/processed/pt"
THR = 0.90


def rows(p):
    return [json.loads(l) for l in open(p)]


def norm(t):
    return re.sub(r"\W+", " ", t.lower()).strip()


def main():
    import torch
    from transformers import AutoModel, AutoTokenizer
    sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
    from routing.core import norm_name
    new = {"acl8": rows(PT / "acl8/holdout.jsonl")}
    train = sorted({e["request"] for s in ("train_std", "train_hn", "grpo_pool_hn") for e in rows(PT / f"acl1/{s}.jsonl")})
    hist_files = [PT / "acl1/eval.jsonl", PT / "acl1/dev.jsonl"] + sorted((PT / "acl5").glob("*_test.jsonl")) + sorted((PT / "acl5").glob("*_dev.jsonl")) \
        + [PT / f"acl6/{p}.jsonl" for p in ("holdout", "cal", "sel")] \
        + [PT / "acl7/holdout.jsonl", PT / "acl7/cal.jsonl", PT / "d110/apibank_test.jsonl", PT / "d110/apibank_cal.jsonl"]
    hist = sorted({e["request"] for f in hist_files for e in rows(f)})
    allprior = set()
    for f in sorted(set((ROOT / "data/processed/paper1").rglob("*.jsonl")) | set(PT.rglob("*.jsonl"))):
        if "acl8" in f.parts or f.name in ("pool.jsonl", "registry.jsonl") or "embed" in f.name:
            continue
        for l in open(f):
            r = json.loads(l).get("request")
            if r:
                allprior.add(norm(r))
    tr_cands, prior_cands = set(), set()
    for s in ("train_std", "train_hn", "grpo_pool_hn"):
        for e in rows(PT / f"acl1/{s}.jsonl"):
            tr_cands |= {norm_name(c["name"]) for c in e["candidates"]}
    for f in hist_files + [PT / "acl1/train_std.jsonl"]:
        for e in rows(f):
            prior_cands |= {norm_name(c["name"]) for c in e.get("candidates", [])}
    texts = sorted({e["request"] for v in new.values() for e in v} | set(train) | set(hist))
    z = np.load(PT / "acl5/_embeddings.npz")
    old_t = {t: i for i, t in enumerate(json.loads(str(z["texts"])))}
    OV = z["vectors"].astype(np.float32)
    todo = [t for t in texts if t not in old_t]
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
    nid = {t: i for i, t in enumerate(todo)}
    vec = lambda ts: np.stack([OV[old_t[t]] if t in old_t else NV[nid[t]] for t in ts])  # noqa: E731
    TR, HI = vec(train), vec(hist)
    out = {"decision": "D-111", "model": "BAAI/bge-m3", "threshold": THR, "reference": {"checkpoint_training_requests": len(train),
           "history_eval_requests": len(hist), "all_prior_normalised_requests": len(allprior)}, "sets": {}}
    for name, items in new.items():
        reqs = sorted({e["request"] for e in items})
        V = vec(reqs)
        a, b = (V @ TR.T).max(1), (V @ HI.T).max(1)
        pid_of = {}
        for e in items:
            pid_of.setdefault(e["request"], e["provenance"]["pid"])
        flag = sorted({pid_of[t] for t, x, y in zip(reqs, a, b) if x >= THR or y >= THR})
        golds = {norm_name(e["gold_name"]) for e in items if e["label"] == "tool"}
        out["sets"][name] = {"requests": len(reqs), "clusters": len({e["provenance"]["pid"] for e in items}),
                             "exact_normalised_overlap_with_any_prior_request": sum(norm(t) in allprior for t in reqs),
                             "max_cos_checkpoint_training": {"median": round(float(np.median(a)), 4), "max": round(float(a.max()), 4), "n_ge": int((a >= THR).sum())},
                             "max_cos_history_eval": {"median": round(float(np.median(b)), 4), "max": round(float(b.max()), 4), "n_ge": int((b >= THR).sum())},
                             "excluded_pids": flag, "excluded_pids_sha256": hashlib.sha256(json.dumps(flag).encode()).hexdigest(),
                             "gold_tools": len(golds), "gold_in_checkpoint_training_candidates": len(golds & tr_cands),
                             "gold_in_any_prior_candidate_list": len(golds & prior_cands)}
    (ROOT / "results/D111_contamination.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "excluded_pids"} for k, v in out["sets"].items()}, indent=1))


if __name__ == "__main__":
    main()
