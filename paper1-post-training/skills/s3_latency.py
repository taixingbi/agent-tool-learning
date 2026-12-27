"""S3 (D-100): concurrency-1 latency / token probe for the six frozen S2 prompts on the shared 7B (inference only).

  .venv/bin/python -I paper1-post-training/skills/s3_latency.py --endpoint http://127.0.0.1:18000 \
      --model Qwen/Qwen2.5-7B-Instruct --out results/pt_runs/s3/latency_probe.jsonl

Subsample: the UTRB-v1 requests with sha256("s3lat:" + pid) mod 10 == 0, all five K items each (registered).
Request A only (the single routing call; the same body as pt_eval request A), one request in flight at a time.
For every item the six prompts are sent back to back in an order rotated by the item's index, so drift in the shared
service's load affects all prompts alike. Prefix caching is on in the shared service: cached_tokens is recorded
(usage.prompt_tokens_details, --enable-prompt-tokens-details) and the probe measures warm-cache latency.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
sys.path.insert(0, str(ROOT / "paper1-post-training/eval"))
sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
import s1_common as S  # noqa: E402
import s2_prompt as S2P  # noqa: E402
from pt_eval import post  # noqa: E402
from routing import conditions as C  # noqa: E402
from routing.core import outcome  # noqa: E402

ARMS = ("P0", "P1", "P2", "P3", "P4", "P4flat")
PR = ROOT / "paper1-post-training/skills/prompts"


def subsample(items):
    return [e for e in items if int(hashlib.sha256(("s3lat:" + e["provenance"]["pid"]).encode()).hexdigest(), 16) % 10 == 0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", default="http://127.0.0.1:18000")
    ap.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(str(ROOT / "data/raw/qwen25_1p5b_tokenizer"))
    items = sorted(subsample([json.loads(l) for l in open(ROOT / "data/processed/pt/s1/items/utrb_L0.jsonl")]), key=lambda e: e["id"])
    texts = {arm: (PR / f"{arm}.txt").read_text() for arm in ARMS}
    url = a.endpoint.rstrip("/") + "/v1/completions"
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    t_all = time.perf_counter()
    with open(out, "w") as f:
        for n, ex in enumerate(items):
            order = ARMS[n % len(ARMS):] + ARMS[: n % len(ARMS)]
            for pos, arm in enumerate(order):
                p = C.render(tok, ex, "R_name") if arm == "P0" else S2P.render_s2(tok, ex, texts[arm])
                t0 = time.perf_counter()
                r = post(url, {"model": a.model, "prompt": p, "max_tokens": 32, "temperature": 0, "top_p": 1, "seed": 42, "logprobs": 20})
                lat = time.perf_counter() - t0
                row = {"id": ex["id"], "k": ex["k"], "label": ex["label"], "arm": arm, "pos": pos,
                       "system_sha256": hashlib.sha256(texts[arm].encode()).hexdigest()}
                if "error" in r:
                    row.update(error=r["error"][:120], latency_s=None)
                else:
                    u = r.get("usage") or {}
                    ch = r["choices"][0]
                    pred = C.parse_greedy(ch["text"], ex, "R_name")
                    row.update(latency_s=round(lat, 4), prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                               cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), outcome=outcome(pred, ex))
                f.write(json.dumps(row) + "\n")
    print(json.dumps({"items": len(items), "requests": len(items) * len(ARMS), "wall_s": round(time.perf_counter() - t_all, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
