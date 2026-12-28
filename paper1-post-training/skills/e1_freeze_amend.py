"""E1 (D-104): technical freeze amendment after the e1_w1 OOM abort (prereg section 11).

Re-hashes only the files the amendment changes or adds, asserts every other frozen file is unchanged, asserts that no 1.5B
confirm3 output exists, and records the sealed 7B files' hashes so they are provably not rerun. Run before any analysis."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e1_common as E  # noqa: E402

CHANGED = {"scripts/gpu/serve_lora.sh", "scripts/e1_run.sh", "reports/E1_confirm3_preregistration.md"}
ADDED = ["scripts/gpu/plans/e1_w2.plan", "scripts/gpu/plans/e1_w2_jobs.txt", "paper1-post-training/skills/e1_freeze_amend.py"]
B15 = ["B_P0", "B_L3", "B_P3", "SFT", "GRPO_anc"]

fr = json.loads(E.FREEZE.read_text())
drift = [f for f, h in fr["files"].items() if f not in CHANGED and E.sha_file(E.ROOT / f) != h]
assert not drift, f"frozen files changed outside the amendment: {drift}"
assert not (E.ROOT / "results/E1_analysis.json").exists(), "the amendment must precede any analysis"
assert not [a for a in B15 if (E.SEALED / f"{a}.confirm3.jsonl").exists()], "a 1.5B confirm3 output exists"
sealed7 = {p.name: E.sha_file(p) for p in sorted(E.SEALED.glob("7B_*.confirm3.jsonl"))}
assert len(sealed7) == 5
old = {f: fr["files"][f] for f in sorted(CHANGED)}
for f in sorted(CHANGED) + ADDED:
    fr["files"][f] = E.sha_file(E.ROOT / f)
fr.setdefault("amendments", []).append({
    "id": "A2_window_oom", "prereg_section": 11,
    "reason": "e1_w1: 1.5B vLLM CUDA OOM in request-C prompt_logprobs at gpu-memory-utilization 0.85; no 1.5B row persisted",
    "change": "serve_lora.sh GPU_UTIL override (default 0.85); e1_w2.plan uses GPU_UTIL=0.65; e1_run.sh stage window2",
    "previous_hashes": old, "sealed_7b_sha256": sealed7, "analysis_run_before": False,
})
E.FREEZE.write_text(json.dumps(fr, indent=1) + "\n")
print("amended:", sorted(CHANGED), "+", ADDED, "| 7B sealed:", len(sealed7))
