"""Paper 1 D-110 Phase C: supplementary freeze of the exploratory full-FT code, before window d110_w2.
  .venv/bin/python -I paper1-post-training/acl/d110_phasec_freeze.py -> results/D110_phasec_freeze.json"""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F = ["src/training/d110_fullft_train.py", "src/training/sft_train.py", "scripts/gpu/d110_fullft.sh", "scripts/gpu/plans/d110_w2.plan",
     "scripts/gpu/plans/d110_w2_jobs.txt", "scripts/d110/eval_full.sh", "scripts/d110_run_w2.sh", "scripts/gpu/serve_lora.sh",
     "paper1-post-training/acl/d110_phasec.py", "reports/D110_preregistration.md"]
out = {"decision": "D-110", "phase": "C (exploratory)", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in F}}
(ROOT / "results/D110_phasec_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(F), "files")
