"""Paper 1 D-110: protocol freeze (before any D-110 inference or training).
  .venv/bin/python -I paper1-post-training/acl/d110_freeze.py   -> results/D110_freeze.json"""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = [
    "data/processed/pt/d110/apibank_test.jsonl", "data/processed/pt/d110/apibank_cal.jsonl", "data/processed/pt/acl7/holdout.jsonl",
    "data/processed/pt/acl7/cal.jsonl", "data/processed/pt/d110/inputs/sft_std.olmo.jsonl.gz", "data/processed/pt/d110/inputs/sft_hn.olmo.jsonl.gz",
    "data/processed/pt/d110/inputs/val_olmo/val_dev.jsonl.gz", "data/manifests/derived/pt_d110_apibank.json", "data/manifests/derived/pt_acl7.json",
    "data/manifests/derived/pt_d110_inputs.json", "data/raw/d110/apibank/level-1-api.json", "data/raw/d110/apibank/lv1-api-train.json",
    "paper1-post-training/acl/d110_apibank_build.py", "paper1-post-training/acl/d110_acl7_build.py", "paper1-post-training/acl/d110_make_inputs.py",
    "paper1-post-training/acl/d110_contamination.py", "paper1-post-training/acl/d110_analyze.py", "paper1-post-training/acl/d110_freeze.py",
    "paper1-post-training/acl/acl6_analyze.py", "paper1-post-training/acl/acl2_analyze.py", "paper1-post-training/acl/acl5_analyze.py",
    "paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-post-training/configs/d110_sft_olmo.yaml",
    "paper1-post-training/acl/prompts/acl6/q_P2.txt", "scripts/gpu/serve_d110.sh", "scripts/gpu/d110_train.sh", "scripts/gpu/plans/d110_w1.plan",
    "scripts/gpu/plans/d110_w1_jobs.txt", "scripts/d110/eval.sh", "scripts/d110_run.sh", "results/D110_contamination.json",
    "reports/D110_preregistration.md", "tests/test_d110.py"]
out = {"decision": "D-110", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in FILES}}
(ROOT / "results/D110_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(out["files"]), "files frozen")
