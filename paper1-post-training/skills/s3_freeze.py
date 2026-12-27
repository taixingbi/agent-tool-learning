"""S3 (D-100): freeze before any S3 7B output exists.

  .venv/bin/python paper1-post-training/skills/s3_freeze.py   -> results/S3_freeze.json

Records the sha256 of every script, prompt, data file and the registration; the reused S2 1.5B row files (with their
collection-time seal check); the 2026-12-26 7B R_name run (reproducibility reference); and the 7B serving facts
(snapshot, tokenizer / chat-template hashes, identical to the 1.5B tokenizer used for rendering).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s3_analyze as A  # noqa: E402

FILES = ["paper1-post-training/skills/" + f for f in ("s1_common.py", "s1_analyze.py", "s2_prompt.py", "s2_analyze.py", "s3_analyze.py", "s3_latency.py",
                                                      "s3_freeze.py")] + \
        ["paper1-post-training/skills/prompts/" + f"{a}.txt" for a in A.ARMS] + \
        ["paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
         "scripts/s3_run.sh", "reports/S3_model_capability_preregistration.md", "data/processed/pt/s1/items/utrb_L0.jsonl",
         "data/processed/pt/n2/eval.jsonl", "data/processed/pt/s2/V2g.jsonl", "paper1-post-training/benchmark/manifests/utrb_v1.json",
         "results/S2_catalogue_hashes.json", "data/raw/qwen25_1p5b_tokenizer/tokenizer.json", "data/raw/qwen25_1p5b_tokenizer/tokenizer_config.json"]


def main():
    assert not A.RUNS3.exists() or not list(A.RUNS3.glob("**/*.jsonl")), "an S3 output exists: the freeze must precede the run"
    reused = {}
    for a in A.ARMS:
        for m in ("base", "sft"):
            p = A.path(a, m)
            reused[f"{a}:{m}"] = {"file": str(p.relative_to(S.ROOT)), "sha256": S.sha(p), "seal_verified": A.sealed_ok(p)}
    assert all(v["seal_verified"] for v in reused.values())
    out = {"decision": "D-100", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "files": {f: S.sha(S.ROOT / f) for f in FILES}, "arms": list(A.ARMS), "models": {k: v[2] for k, v in A.MODELS.items()},
           "contrasts_holm": [c[0] for c in A.CONTRASTS] + [c[0] for c in A.INTERACTIONS], "mme_pp": A.MME_PP, "tolerances": A.TOL,
           "reused_s2_rows": reused,
           "reference_7b_run": {"file": str(A.HIST_7B.relative_to(S.ROOT)), "sha256": S.sha(A.HIST_7B), "seal_verified": A.sealed_ok(A.HIST_7B)},
           "serving": {"service": "shared vLLM 0.17.1 on gpu-node-1 :8000 (not restarted; no reload)",
                       "model": "Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28",
                       "flags": "--dtype float16 --max-model-len 4096 --gpu-memory-utilization 0.80 --enable-prefix-caching --enable-prompt-tokens-details",
                       "tokenizer_json_sha256": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
                       "chat_template_sha256": "cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f",
                       "rendering_tokenizer_identical": True, "workers": 8, "time_cap_min": 150},
           "checkpoints_reused": {"base": "Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
                                  "sft": "ckpt/pt/sft/selected adapter sha256 11ff784a2bc15a9320d8d63540dc9d2ff9889ff2f377c094cd57a8bbe4898c89"}}
    (S.ROOT / "results/S3_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "contrasts_holm")}, indent=1))


if __name__ == "__main__":
    main()
