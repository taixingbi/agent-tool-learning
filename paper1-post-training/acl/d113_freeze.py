"""Paper 1 D-113: freeze data, code and plan by hash BEFORE any training or inference -> results/D113_freeze.json"""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = "paper1-post-training/acl/"
FILES = ["reports/D113_preregistration.md", *(A + f for f in ("d113_analyze.py", "d110_analyze.py", "acl6_analyze.py", "acl5_analyze.py", "acl2_analyze.py", "d113_common.py",
         "d113_train_build.py", "d113_acl9_build.py", "d113_contamination.py", "d113_make_inputs.py", "d113_shortcut_audit.py", "d113_review_packet.py")),
         "results/D113_contamination.json", "results/D113_shortcut_audit.json", "results/D110_contamination.json",
         *(f"data/processed/pt/{f}" for f in ("acl9/holdout.jsonl", "acl8/cal.jsonl", "acl7/holdout.jsonl", "d110/apibank_test.jsonl", "d113/train_s3.jsonl", "d113/train_s4.jsonl",
           "d113/train_s5.jsonl", "d113/neutral.jsonl", "d113/inputs/sft_s3.qwen.jsonl.gz", "d113/inputs/sft_s4.qwen.jsonl.gz", "d113/inputs/sft_s5.qwen.jsonl.gz",
           "d113/inputs/sft_s3.granite.jsonl.gz", "d113/inputs/sft_s4.granite.jsonl.gz", "d113/review/packet.jsonl", "d113/review/key.json")),
         "paper1-post-training/configs/acl1_sft_qwen.yaml", "paper1-post-training/configs/acl1_sft_granite.yaml", "src/training/sft_train.py", "paper1-post-training/eval/pt_eval.py",
         "scripts/gpu/d113_train.sh", "scripts/gpu/plans/d113_w1.plan", "scripts/gpu/plans/d113_w1_jobs.txt", "scripts/d113/eval.sh", "scripts/d113_run.sh"]
s = ROOT / "results/pt_runs/d113"
out = {"decision": "D-113", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "result_rows_present_at_freeze": sorted(p.name for p in s.rglob("*.jsonl")) if s.exists() else [],
       "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in FILES}}
(ROOT / "results/D113_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(FILES), out["result_rows_present_at_freeze"])
