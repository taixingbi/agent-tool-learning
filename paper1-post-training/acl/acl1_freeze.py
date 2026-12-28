"""Paper 1 ACL extension / ACL-1 (D-106): freeze record, written BEFORE any training or evaluation on ACL-1 data.

  .venv/bin/python -I paper1-post-training/acl/acl1_freeze.py      -> results/ACL1_freeze.json (refuses to overwrite)
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/ACL1_freeze.json"
FILES = (["reports/ACL1_preregistration.md", "reports/ACL1_experimental_design.md", "reports/ACL1_dataset_and_contamination_audit.md",
          "paper1-post-training/configs/acl1_sft_qwen.yaml", "paper1-post-training/configs/acl1_sft_granite.yaml",
          "paper1-post-training/skills/prompts/P3.txt", "data/manifests/derived/pt_acl1.json", "data/manifests/derived/pt_acl1_inputs.json",
          "results/ACL3_leakage_audit.json", "results/ACL1_quality.json", "tests/test_acl.py", "src/training/sft_train.py",
          "paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py"]
         + [f"paper1-post-training/acl/{n}" for n in ("acl1_build.py", "acl1_make_inputs.py", "acl1_quality.py", "acl3_leakage.py", "acl2_analyze.py")]
         + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "data/processed/pt/acl1").rglob("*") if p.is_file()))


def main():
    if OUT.exists():
        sys.exit("freeze exists; amendments go to an amendment record")
    outputs = list((ROOT / "results/pt_runs").glob("acl*"))
    assert not outputs, f"ACL-1 model outputs already exist: {outputs}"
    rec = {"decision": "D-106", "frozen_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "model_outputs_exist_at_freeze": False, "trained_checkpoints_exist_at_freeze": False,
           "files": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES}}
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(rec["frozen_at_utc"], len(rec["files"]), "files")


if __name__ == "__main__":
    main()
