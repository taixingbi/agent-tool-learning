"""Paper 1 ACL Tier 2 (D-108): freeze record, written BEFORE any inference on external benchmark items.

  .venv/bin/python -I paper1-post-training/acl/acl5_freeze.py      -> results/ACL5_freeze.json (refuses to overwrite)
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/ACL5_freeze.json"
A5 = "data/processed/pt/acl5"
FILES = (["reports/ACL5_preregistration.md", "reports/ACL5_public_benchmark_audit.md", "reports/ACL5_benchmark_compatibility.md",
          "reports/ACL5_external_contamination_audit.md",
          "results/ACL5_manifest.json", "results/ACL5_contamination.json", "results/ACL5_embeddings_manifest.json",
          "results/ACL2_analysis.json", "data/manifests/metatool.json", "data/splits/bfcl_v4_p1_splits.json", "tests/test_acl5.py",
          "paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
          "scripts/acl5_run.sh", "scripts/p3_window_local.sh", "scripts/gpu/p2_window.sh", "scripts/gpu/serve_lora.sh",
          "scripts/gpu/acl5_hashcheck.sh", "scripts/gpu/plans/acl5_w1.plan", "scripts/gpu/plans/acl5_w1_jobs.txt",
          f"{A5}/_contamination_per_item.json"]
         + [f"paper1-post-training/acl/{n}" for n in ("acl5_build.py", "acl5_embed.py", "acl5_contamination.py", "acl5_analyze.py",
                                                      "acl5_devgate.py", "acl2_analyze.py", "acl2_check.py", "acl3_leakage.py")]
         + [f"{A5}/{b}{s}.jsonl" for b in ("bfcl", "w2c", "mt") for s in ("", "_dev", "_test")]
         + [f"data/raw/{t}/{f}" for t in ("qwen25_1p5b_tokenizer", "granite31_2b_tokenizer") for f in ("tokenizer.json", "tokenizer_config.json")]
         + ["data/raw/granite31_2b_tokenizer/chat_template.jinja"])


def main():
    if OUT.exists():
        sys.exit("freeze exists; amendments go to an amendment record")
    outputs = [p for p in (ROOT / "results/pt_runs").glob("acl5*")]
    assert not outputs, f"external-benchmark model outputs already exist: {outputs}"
    rec = {"decision": "D-108", "frozen_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "model_outputs_exist_at_freeze": False, "training_authorized": False,
           "adapters_sha256": {l.split()[0]: l.split()[1] for l in (ROOT / "scripts/gpu/acl5_hashcheck.sh").read_text().split("<<'H'\n")[1].split("\nH\n")[0].splitlines()},
           "files": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES}}
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(rec["frozen_at_utc"], len(rec["files"]), "files")


if __name__ == "__main__":
    main()
