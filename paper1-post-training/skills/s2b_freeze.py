"""S2 pilot (D-099): freeze before the window and before any S2 prompt beyond P0 exists.

  .venv/bin/python paper1-post-training/skills/s2b_freeze.py            -> results/S2B_freeze.json
  .venv/bin/python paper1-post-training/skills/s2b_freeze.py addendum   -> results/S2B_freeze_addendum.json (P1 / P2 hashes)
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s2_analyze as A  # noqa: E402

FILES = ["paper1-post-training/skills/" + f for f in ("s1_common.py", "s1_analyze.py", "s1c_kimi.py", "s2_prompt.py", "s2a_build.py", "s2_gen.py", "s2_loop.py",
                                                      "s2_kimi_call.py", "s2_analyze.py")] + \
        ["paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
         "scripts/gpu/plans/s2_w1.plan", "scripts/gpu/plans/s2_w1_jobs.txt", "scripts/s2_window_jobs.sh", "reports/S2_pilot_run_registration.md",
         "data/manifests/derived/pt_s2.json", "data/processed/pt/s2/O2.jsonl", "data/processed/pt/s2/V2.jsonl", "data/processed/pt/s2/O2m.jsonl",
         "data/processed/pt/s2/V2g.jsonl", "data/processed/pt/s1/items/utrb_L0.jsonl", "data/processed/pt/n2/eval.jsonl", "results/S2_catalogue_hashes.json"]
PR = S.ROOT / "paper1-post-training/skills/prompts"


def main():
    if sys.argv[1:] == ["addendum"]:
        out = {"decision": "D-099", "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "status": "P1 / P2 generated after the freeze and before the window (no error information)",
               "prompts": {n: hashlib.sha256((PR / f"{n}.txt").read_bytes()).hexdigest() for n in ("P0", "P1", "P2")},
               "P1_skill_sha256": hashlib.sha256((PR / "P1_skill.json").read_bytes()).hexdigest()}
        assert not any((PR / f"{n}.txt").exists() for n in ("P3", "P4", "P4flat"))
        (S.ROOT / "results/S2B_freeze_addendum.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out, indent=1))
        return
    assert not any((PR / f"{n}.txt").exists() for n in ("P1", "P2", "P3", "P4", "P4flat")), "a generated prompt exists: freeze must precede generation"
    assert not (S.ROOT / "results/pt_runs/s2").exists() or not list((S.ROOT / "results/pt_runs/s2").glob("**/*.jsonl")), "an S2 output exists"
    out = {"decision": "D-099", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "files": {f: S.sha(S.ROOT / f) for f in FILES}, "arms": list(A.ARMS), "models": A.MODELS,
           "contrasts_holm": [c[0] for c in A.CONTRASTS], "descriptive": [c[0] for c in A.EXTRA],
           "checkpoints": {"base": "Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
                           "sft": "ckpt/pt/sft/selected adapter sha256 11ff784a2bc15a9320d8d63540dc9d2ff9889ff2f377c094cd57a8bbe4898c89"},
           "budget": {"bedrock_cap_usd": 25.0, "watchdog_min": 57}}
    (S.ROOT / "results/S2B_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "contrasts_holm")}, indent=1))


if __name__ == "__main__":
    main()
