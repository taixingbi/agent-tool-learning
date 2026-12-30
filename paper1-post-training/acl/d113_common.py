"""Paper 1 D-113 helpers: bge-m3 request embeddings (local, CPU, cached) and requests that need no tool.

intrinsic_requests: first user turns of Glaive v2 conversations whose system prompt says "no access to external functions" (Apache 2.0),
filtered by a fixed rule: 20-240 characters, ASCII, one line, none of the live-data / action words, no meta-prompt markers, and
bge-m3 cosine to the nearest registry tool < COS_INTR (a request that a registry tool closely matches is not used as intrinsic).
"holdout" takes the first n of the shuffled list; "train" starts after a reserved block, so the two never share a request.
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/processed/pt/d113/_req_embeddings.npz"
SEED, COS_INTR, RESERVED = 113002, 0.55, 900
BAD = re.compile(r"\b(today|now|current|latest|live|weather|stock|price|news|book|order|send|email|remind|schedule|play|search|find|fetch|download|"
                 r"given prompt|above|following|article|passage|image|http|api|json|database|dataset|function)\b|[{}\[\]#`<>\n]", re.I)
EMB = '''
import json,sys,numpy as np,torch
from transformers import AutoModel,AutoTokenizer
T=json.load(open(sys.argv[1])); torch.set_num_threads(8)
tok=AutoTokenizer.from_pretrained("BAAI/bge-m3",local_files_only=True)
m=AutoModel.from_pretrained("BAAI/bge-m3",local_files_only=True,torch_dtype=torch.float32).eval()
V=np.zeros((len(T),m.config.hidden_size),np.float32); o=sorted(range(len(T)),key=lambda i:len(T[i]))
with torch.no_grad():
    for s in range(0,len(o),32):
        ix=o[s:s+32]; b=tok([T[i] for i in ix],padding=True,truncation=True,max_length=512,return_tensors="pt")
        V[ix]=torch.nn.functional.normalize(m(**b).last_hidden_state[:,0].float(),dim=-1).numpy()
np.save(sys.argv[2],V)
'''


def embed(texts):
    """normalised bge-m3 CLS vectors (the method of acl5_embed.py / d111_contamination.py), cached by text"""
    have = {}
    if CACHE.exists():
        z = np.load(CACHE)
        have = dict(zip(json.loads(str(z["texts"])), z["vectors"]))
    todo = sorted({t for t in texts if t not in have})
    if todo:
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "t.json").write_text(json.dumps(todo))
            subprocess.run([str(ROOT / ".venv-bfcl/bin/python"), "-I", "-c", EMB, f"{td}/t.json", f"{td}/v.npy"], check=True,
                           env={"HF_HUB_OFFLINE": "1", "PATH": "/usr/bin:/bin", "HOME": str(Path.home())})
            have.update(zip(todo, np.load(f"{td}/v.npy")))
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        ks = sorted(have)
        np.savez(CACHE, texts=json.dumps(ks), vectors=np.stack([have[k] for k in ks]))
    return np.stack([have[t] for t in texts])


def _pool():
    out, seen = [], set()
    for k, d in enumerate(json.load(open(ROOT / "data/raw/glaive_v2/glaive-function-calling-v2.json"))):
        if "no access to external functions" not in d["system"]:
            continue
        m = re.match(r"\s*USER:\s*(.*?)\s*(?:ASSISTANT:|$)", d["chat"], re.S)
        q = m.group(1).strip() if m else ""
        if 20 <= len(q) <= 240 and q.isascii() and not BAD.search(q) and q.lower() not in seen:
            seen.add(q.lower())
            out.append({"pid": f"glaive_nf_{k}", "request": q})
    random.Random(SEED).shuffle(out)
    return out


def intrinsic_requests(split, n, prior=None, prior_sk=()):
    sys.path.insert(0, str(ROOT / "paper1-post-training/data"))
    from pt_n9_build import load_registry
    from scripts.p4g_audit import skeleton
    _, M = load_registry()
    P = _pool()
    P = P[:RESERVED] if split == "holdout" else P[RESERVED:RESERVED + 3 * n + 200]
    V = embed([p["request"] for p in P])
    top = (V @ M.T).max(1)
    S = V @ V.T
    out, kept, sk = [], [], set()
    for i, p in enumerate(P):
        if len(out) >= n:
            break
        s = skeleton(p["request"])
        if top[i] >= COS_INTR or s in prior_sk or s in sk or (kept and S[i, kept].max() >= 0.80):
            continue
        if prior is not None and any(prior.hits(p["request"], p["pid"]).values()):
            continue
        sk.add(s)
        kept.append(i)
        out.append(dict(p, top_tool_cos=round(float(top[i]), 4)))
    return out
