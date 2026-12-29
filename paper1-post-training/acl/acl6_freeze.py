"""ACL Tier 3 (D-109): freezes.
  .venv/bin/python -I paper1-post-training/acl/acl6_freeze.py protocol        # results/ACL6_freeze.json (before any ACL-6 inference)
  .venv/bin/python -I paper1-post-training/acl/acl6_freeze.py prompts         # results/ACL6_prompt_freeze.json (after selection, before the holdout)
  .venv/bin/python -I paper1-post-training/acl/acl6_freeze.py verify-prompts  # gate: both freezes intact and committed; refuses otherwise
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROTO = [
    "data/processed/pt/acl6/holdout.jsonl", "data/processed/pt/acl6/cal.jsonl", "data/processed/pt/acl6/sel.jsonl",
    "data/processed/pt/acl6/opt.jsonl", "data/processed/pt/acl6/pareto.jsonl", "data/manifests/derived/pt_acl6.json",
    "data/processed/paper1/registry.jsonl", "data/processed/paper1/pool.jsonl",
    "paper1-post-training/acl/acl6_build.py", "paper1-post-training/acl/acl6_gepa.py", "paper1-post-training/acl/acl6_select.py",
    "paper1-post-training/acl/acl6_analyze.py", "paper1-post-training/acl/acl6_smoke_gate.py", "paper1-post-training/acl/acl6_freeze.py",
    "paper1-post-training/acl/acl2_analyze.py", "paper1-post-training/acl/acl5_analyze.py", "paper1-post-training/acl/acl2_check.py",
    "paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
    "paper1-post-training/skills/s2_prompt.py", "paper1-post-training/skills/e2_common.py", "paper1-post-training/skills/s4_common.py",
    "paper1-post-training/skills/s2_gen.py", "paper1-post-training/skills/prompts/P0.txt", "paper1-post-training/skills/prompts/P3.txt",
    "scripts/gpu/serve_acl6.sh", "scripts/gpu/acl5_hashcheck.sh", "scripts/gpu/plans/acl6_w1.plan", "scripts/gpu/plans/acl6_w1_jobs.txt",
    "scripts/acl6/gepa_pair.sh", "scripts/acl6/eval_stage.sh", "scripts/acl6/freeze_commit.sh", "scripts/acl6_run.sh",
    "paper1-post-training/acl/acl6_contamination.py", "paper1-post-training/acl/acl6_gepa_summary.py", "results/ACL6_contamination.json",
    "reports/ACL6_preregistration.md", "reports/ACL6_dataset_and_contamination_audit.md", "reports/ACL6_prompt_optimizer_audit.md",
    "tests/test_acl6.py"]


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def protocol():
    out = {"decision": "D-109", "kind": "protocol freeze (before any ACL-6 inference)",
           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": {p: sha(p) for p in PROTO}}
    (ROOT / "results/ACL6_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"files": len(out["files"])}))


def prompts():
    pd = ROOT / "paper1-post-training/acl/prompts/acl6"
    files = sorted(str(p.relative_to(ROOT)) for p in pd.glob("*.txt")) + sorted(str(p.relative_to(ROOT)) for p in pd.glob("*_selection.json"))
    cal = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "results/pt_runs/acl6").glob("t3c_*.dev.jsonl"))
    sel = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "results/pt_runs/acl6").glob("t3s_*.dev.jsonl"))
    sealed = ROOT / "results/pt_runs/acl6/sealed"
    assert not sealed.exists() or not any(sealed.glob("t3h_*")), "holdout rows exist before the prompt freeze"
    out = {"decision": "D-109", "kind": "prompt + threshold-input freeze (after dev selection, before the sealed holdout)",
           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "prompts": {p: sha(p) for p in files},
           "cal_rows": {p: sha(p) for p in cal}, "sel_rows": {p: sha(p) for p in sel}}
    (ROOT / "results/ACL6_prompt_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"prompts": len(files), "cal_rows": len(cal), "sel_rows": len(sel)}))


def verify():
    bad = []
    for name in ("ACL6_freeze.json", "ACL6_prompt_freeze.json"):
        f = ROOT / "results" / name
        if not f.exists():
            sys.exit(f"refusing: results/{name} missing")
        d = json.loads(f.read_text())
        for k in ("files", "prompts", "cal_rows"):
            for p, h in d.get(k, {}).items():
                if sha(p) != h:
                    bad.append(p)
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", f"results/{name}"], cwd=ROOT, capture_output=True).returncode == 0
        clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f"results/{name}"], cwd=ROOT).returncode == 0
        if not (tracked and clean):
            sys.exit(f"refusing: results/{name} not committed")
    if bad:
        sys.exit(f"refusing: frozen files changed: {bad}")
    print("freezes verified")


if __name__ == "__main__":
    {"protocol": protocol, "prompts": prompts, "verify-prompts": verify}[sys.argv[1]]()
