"""S1-B (D-097): freeze of the pilot, written BEFORE the GPU window and before any skill text exists.

  .venv/bin/python paper1-post-training/skills/s1b_freeze.py   -> results/S1B_freeze.json

Records the sha256 of every dataset, script, window plan and jobs file the pilot uses; the checkpoint hashes the node
must serve (verified again on the node in the read-only preflight); the registered matrix, contrasts, criteria,
selection rule, optimizer prompts (by script hash) and the stopping / timing rules. Refuses to run if any S1 library
or S1 prediction already exists.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s1_analyze as A  # noqa: E402

FILES = ["paper1-post-training/skills/s1_common.py", "paper1-post-training/skills/s1a_build.py", "paper1-post-training/skills/s1a_embed.py",
         "paper1-post-training/skills/s1c_select.py", "paper1-post-training/skills/s1c_kimi.py", "paper1-post-training/skills/s1d_render.py",
         "paper1-post-training/skills/s1_analyze.py", "paper1-post-training/skills/s1b_power.py", "paper1-post-training/eval/pt_eval.py",
         "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
         "scripts/gpu/plans/s1_w1.plan", "scripts/gpu/plans/s1_w1_jobs.txt", "scripts/s1_window_jobs.sh",
         "data/manifests/derived/pt_s1.json", "paper1-post-training/benchmark/manifests/utrb_v1.json",
         "data/processed/pt/s1/s1_opt.jsonl", "data/processed/pt/s1/s1_val.jsonl", "data/processed/pt/s1/sealed/confirm3.jsonl",
         "data/processed/pt/s1/items/utrb_L0.jsonl", "data/processed/pt/s1/items/val_L0.jsonl", "data/processed/pt/n2/eval.jsonl"]


def main():
    assert not any((S.LIBDIR / f"{l}.json").exists() for l in ("L1", "L2", "L3")), "a skill library already exists: the freeze must precede generation"
    assert not list(S.RUNS.glob("**/s1*.jsonl")), "an S1 prediction already exists: the freeze must precede the window"
    models = json.load(open(S.ROOT / "paper1-post-training/benchmark/registry/models.json"))["models"]
    ck = {m["id"]: {"checkpoint": m["checkpoint"], "sha256": m["sha256"], "served_alias": a}
          for m, a in ((m, a) for m in models for a in (("n7sft",) if m["id"] == "qwen15_base" else ("sftconv",) if m["id"] == "sft_orig" else ())) }
    out = {"decision": "D-097", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "status": "frozen before the window and before any skill text; confirm3 sealed (not evaluated in S1)",
           "files": {f: S.sha(S.ROOT / f) for f in FILES},
           "checkpoints": ck, "base_model": "Qwen/Qwen2.5-1.5B-Instruct @ 989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
           "cells": A.CELLS, "served_aliases": A.MODELS, "primary_contrast": "C4_PRIMARY_error_vs_orig_base (E3 - E0, joint, all 2,840 UTRB-v1 items)",
           "contrasts_holm": [c[0] for c in A.CONTRASTS], "descriptive_contrasts": [c[0] for c in A.EXTRA],
           "criteria": A.CRIT, "bootstrap": {"resamples": A.B, "seed": A.SEED, "cluster": "request (pid)"},
           "power": json.load(open(S.ROOT / "results/S1B_power.json"))}
    p = S.ROOT / "results/S1B_freeze.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "checkpoints", "primary_contrast")}, indent=1))


if __name__ == "__main__":
    main()
