"""S1-A (D-097): bge-m3 request embeddings for the semantic near-duplicate audit, on CPU.

  <venv with torch + transformers>/bin/python paper1-post-training/skills/s1a_embed.py
Same model and method as paper1-post-training/benchmark/utrb_embed_cpu.py (BAAI/bge-m3 from the local HF cache,
local_files_only; dense CLS, L2-normalised, max length 512, CPU float32 -> stored float16). Texts already embedded by
that script (utrb / confirm2 caches) are reused. -> data/processed/pt/s1/_request_embeddings.npz (gitignored) and
paper1-post-training/skills/manifests/s1_request_embeddings.json.
"""
import hashlib
import json
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
S1 = ROOT / "data/processed/pt/s1"


def main():
    import torch
    from huggingface_hub import scan_cache_dir
    from transformers import AutoModel, AutoTokenizer
    need = json.loads((S1 / "_prep.json").read_text())["embed_texts"]
    have = {}
    for f in ("data/processed/pt/utrb/utrb_embeddings.npz", "data/processed/pt/utrb/confirm2_embeddings.npz"):
        d = np.load(ROOT / f)
        have.update(zip(json.loads(str(d["texts"])), d["vectors"]))
    todo = sorted({t for t in need if t not in have})
    tok = AutoTokenizer.from_pretrained("BAAI/bge-m3", local_files_only=True)
    model = AutoModel.from_pretrained("BAAI/bge-m3", local_files_only=True, torch_dtype=torch.float32).eval()
    rev = next((r.commit_hash for repo in scan_cache_dir().repos if repo.repo_id == "BAAI/bge-m3" for r in repo.revisions), None)
    torch.set_num_threads(8)
    order = sorted(range(len(todo)), key=lambda i: len(todo[i]))
    out = np.zeros((len(todo), model.config.hidden_size), dtype=np.float16)
    t0 = time.time()
    with torch.no_grad():
        for s in range(0, len(order), 32):
            idx = order[s:s + 32]
            b = tok([todo[i] for i in idx], padding=True, truncation=True, max_length=512, return_tensors="pt")
            h = torch.nn.functional.normalize(model(**b).last_hidden_state[:, 0].float(), dim=-1)
            out[idx] = h.numpy().astype(np.float16)
            if s % 3200 == 0:
                print(f"{s}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    texts = sorted(set(need))
    pos = {t: i for i, t in enumerate(todo)}
    vec = np.stack([out[pos[t]] if t in pos else np.asarray(have[t], dtype=np.float16) for t in texts])
    np.savez(S1 / "_request_embeddings.npz", vectors=vec, texts=np.array(json.dumps(texts)))
    man = {"decision": "D-097", "model": "BAAI/bge-m3", "cache_revision": rev, "pooling": "CLS, L2-normalised", "max_length": 512,
           "device": "cpu float32 -> stored float16", "texts": len(texts), "newly_embedded": len(todo), "reused_from_utrb_caches": len(texts) - len(todo),
           "seconds": round(time.time() - t0, 1), "file": "data/processed/pt/s1/_request_embeddings.npz (gitignored)",
           "sha256": hashlib.sha256((S1 / "_request_embeddings.npz").read_bytes()).hexdigest(), "torch": torch.__version__}
    d = ROOT / "paper1-post-training/skills/manifests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "s1_request_embeddings.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
