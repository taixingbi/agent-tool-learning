"""Paper 1 ACL Tier 2 / ACL5-B (D-108): bge-m3 embeddings for the external-benchmark contamination audit, on CPU.

  HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/acl5_embed.py
Same model and method as paper1-post-training/benchmark/utrb_embed_cpu.py (BAAI/bge-m3 from the local HF cache,
local_files_only; dense CLS, L2-normalised, max length 512, CPU float32 -> stored float16). Texts: every request and
every "name: description" tool text of data/processed/pt/acl5/*.jsonl, and every request of the D-107 training inputs
(ACL-1 train_std, train_hn, grpo_pool_hn, dev). -> data/processed/pt/acl5/_embeddings.npz (gitignored) and
results/ACL5_embeddings_manifest.json.
"""
import hashlib
import json
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def main():
    import torch
    from huggingface_hub import scan_cache_dir
    from transformers import AutoModel, AutoTokenizer
    need = set()
    for f in sorted((ROOT / "data/processed/pt/acl5").glob("*.jsonl")):
        for l in open(f):
            e = json.loads(l)
            need.add(e["request"])
            need |= {f"{c['name']}: {c['description']}" for c in e["candidates"]}
    for s in ("train_std", "train_hn", "grpo_pool_hn", "dev"):
        need |= {json.loads(l)["request"] for l in open(ROOT / f"data/processed/pt/acl1/{s}.jsonl")}
    texts = sorted(need)
    tok = AutoTokenizer.from_pretrained("BAAI/bge-m3", local_files_only=True)
    model = AutoModel.from_pretrained("BAAI/bge-m3", local_files_only=True, torch_dtype=torch.float32).eval()
    rev = next((r.commit_hash for repo in scan_cache_dir().repos if repo.repo_id == "BAAI/bge-m3" for r in repo.revisions), None)
    torch.set_num_threads(8)
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    out = np.zeros((len(texts), model.config.hidden_size), dtype=np.float16)
    t0 = time.time()
    with torch.no_grad():
        for s in range(0, len(order), 32):
            idx = order[s:s + 32]
            b = tok([texts[i] for i in idx], padding=True, truncation=True, max_length=512, return_tensors="pt")
            h = torch.nn.functional.normalize(model(**b).last_hidden_state[:, 0].float(), dim=-1)
            out[idx] = h.numpy().astype(np.float16)
    dst = ROOT / "data/processed/pt/acl5/_embeddings.npz"
    np.savez(dst, vectors=out, texts=np.array(json.dumps(texts)))
    man = {"decision": "D-108", "model": "BAAI/bge-m3", "cache_revision": rev, "pooling": "CLS, L2-normalised", "max_length": 512,
           "device": "cpu float32 -> stored float16", "texts": len(texts), "seconds": round(time.time() - t0, 1),
           "file": "data/processed/pt/acl5/_embeddings.npz (gitignored)", "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
           "torch": torch.__version__}
    (ROOT / "results/ACL5_embeddings_manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
