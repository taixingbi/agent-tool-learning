"""Paper 1 D-111: freeze the registered analysis (reports/D111_preregistration.md §12) BEFORE any sealed ACL-8 row is read.
  .venv/bin/python -I paper1-post-training/acl/d111_freeze.py   -> results/D111_freeze.json (commit it before the analysis)"""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = ["reports/D111_preregistration.md", "paper1-post-training/acl/d111_analyze.py", "paper1-post-training/acl/d110_analyze.py",
         "paper1-post-training/acl/acl6_analyze.py", "paper1-post-training/acl/acl2_analyze.py", "paper1-post-training/acl/acl5_analyze.py",
         "paper1-post-training/acl/d111_gate.py", "paper1-post-training/acl/d111_acl8_build.py", "paper1-post-training/acl/d111_contamination.py",
         "results/D111_contamination.json", "results/D110_contamination.json", "data/processed/pt/acl8/holdout.jsonl",
         "data/processed/pt/acl8/cal.jsonl", "data/processed/pt/acl7/holdout.jsonl", "data/processed/pt/d110/apibank_test.jsonl",
         "data/processed/pt/acl1/dev.jsonl", "data/processed/pt/acl1/grpo_pool_hn.jsonl", "data/processed/pt/acl1/inputs/grpo_pool_hn.qwen.jsonl",
         "paper1-post-training/train/grpo_routing.py", "paper1-post-training/configs/d111_grpo_r0.yaml",
         "paper1-post-training/configs/d111_grpo_r1.yaml", "paper1-post-training/configs/d111_grpo_r1b.yaml",
         "scripts/gpu/plans/d111_w1.plan", "scripts/gpu/d111_grpo.sh", "scripts/d111/eval.sh"]
sealed = ROOT / "results/pt_runs/d111/sealed"
out = {"decision": "D-111", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "sealed_rows_present_at_freeze": sorted(p.name for p in sealed.glob("*.jsonl")) if sealed.exists() else [],
       "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in FILES}}
(ROOT / "results/D111_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({"files": len(out["files"]), "sealed_rows_present_at_freeze": out["sealed_rows_present_at_freeze"]}))
