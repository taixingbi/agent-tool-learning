"""E1 (D-104): freeze before any confirm3 output exists.

  .venv/bin/python paper1-post-training/skills/e1_freeze.py   -> results/E1_freeze.json

Hashes every file the evaluation and the registered analysis depend on (code, prompts, the L3 library, confirm3, the
window plan and jobs, the window scripts, the development rows used for matched call rates, this preregistration). The
1.5B checkpoint hashes were verified read-only on gpu-node-1 immediately before this freeze and must equal the confirm2
freeze values. e1_eval.py refuses to run unless this freeze is committed, pushed and unchanged.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e1_common as E  # noqa: E402
import e1_analyze as AN  # noqa: E402

SK = "paper1-post-training/skills/"
FILES = [SK + f for f in ("e1_common.py", "e1_eval.py", "e1_analyze.py", "e1_freeze.py", "s1_common.py", "s1_analyze.py", "s2_prompt.py",
                          "s2_analyze.py", "s3_analyze.py", "s4_common.py", "s4_opt.py", "s4_analyze.py", "prompts/P0.txt", "prompts/P3.txt",
                          "prompts/s4/Q2.txt", "prompts/e2/QC2.txt", "prompts/e2/GEPAN.txt", "prompts/e2/GEPA.txt", "libraries/L3.json")] + \
        ["paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
         "data/processed/pt/s1/sealed/confirm3.jsonl", "data/raw/qwen25_1p5b_tokenizer/tokenizer.json", "data/raw/qwen25_1p5b_tokenizer/tokenizer_config.json",
         "scripts/e1_run.sh", "scripts/p3_window_local.sh", "scripts/gpu/plans/e1_w1.plan", "scripts/gpu/plans/e1_w1_jobs.txt",
         "scripts/gpu/serve_lora.sh", "scripts/gpu/p2_window.sh", "scripts/gpu/window_open.sh", "scripts/gpu/window_close.sh", "scripts/gpu/watchdog.sh",
         "scripts/gpu/vllm_original_launch.sh", "reports/E1_confirm3_preregistration.md", "reports/E1_confirm3_proposed_protocol.md",
         "results/PT_confirm2_freeze.json", "results/S4_analysis.json", "results/E2_analysis.json", "results/E2_prompts_freeze.json",
         "results/pt_runs/s4/val/P0.V2g.jsonl", "results/pt_runs/s4/val/Q2.V2g.jsonl", "results/pt_runs/s4/val/P3T.V2g.jsonl",
         "results/pt_runs/e2/val/QC2.V2g.jsonl", "results/pt_runs/e2/val/cand8.V2gH.jsonl"]


def main():
    assert not E.SEALED.exists() or not list(E.SEALED.glob("*.jsonl")), "an E1 confirm3 output exists: the freeze must precede it"
    assert E.sha_file(E.CONFIRM3) == E.CONFIRM3_SHA
    c2 = json.loads((E.ROOT / "results/PT_confirm2_freeze.json").read_text())["methods"]
    assert c2["sft_orig"]["sha256"] == E.CHECKPOINTS["sftconv"]["sha256"]
    assert c2["grpo_anc"]["sha256"] == E.CHECKPOINTS["anc025"]["sha256"]
    assert c2["sft_hn_merged"]["sha256"] == E.CHECKPOINTS["n7grpo (hn_merged base of anc025)"]["sha256"]
    assert abs(c2["cal_sft_orig"]["tau_s1_n2dev"] - E.TAU_SFTCAL) < 1e-12
    assert abs(json.loads((E.ROOT / "results/S4_analysis.json").read_text())["P0Cal"]["tau"] - E.TAU_P0CAL) < 1e-12
    assert (E.PR / "e2/GEPA.txt").read_text() == (E.PR / "P0.txt").read_text(), "the deployed GEPA arm must equal P0"
    out = {"decision": "D-104", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "files": {f: E.sha_file(E.ROOT / f) for f in FILES},
           "confirm3": {"file": "data/processed/pt/s1/sealed/confirm3.jsonl", "sha256": E.CONFIRM3_SHA, "requests": 440, "items": 2200,
                        "k": [5, 10, 20, 50, 100], "contents_read_before_freeze": "no (bytes hashed only)"},
           "arms": {a: {"family": v[0], "served_model": v[1], "system_prompt_file": "paper1-post-training/skills/prompts/" + v[3],
                        "system_sha256": E.K.sha(E.system_text(a)), "description_library": v[4]} for a, v in E.ARMS.items()},
           "derived_arms": {"7B_P0Cal": {"from": "7B_P0", "score": "exact S* (request C)", "tau": E.TAU_P0CAL, "source": "S4 / E2 (fit on P0 O2m + V2g)"},
                            "SFTCal": {"from": "SFT", "score": "top-20 log p_call - log p_NO_CALL (request A)", "tau": E.TAU_SFTCAL,
                                       "source": "confirm2 freeze cal_sft_orig (fit on N2 dev)"},
                            "7B_GEPA": "byte-identical to 7B_P0; not an independent arm; GEPA-Cal = 7B_P0Cal"},
           "checkpoints": E.CHECKPOINTS, "checkpoint_verification": "sha256 re-computed read-only on gpu-node-1 on 2026-12-27 22:08 ET; equal to the confirm2 freeze",
           "serving": {"7B": "shared vLLM 0.17.1 on gpu-node-1 :8000, `vllm serve Qwen/Qwen2.5-7B-Instruct --host 0.0.0.0 --port 8000 --dtype float16 "
                             "--max-model-len 4096 --gpu-memory-utilization 0.80 --enable-prefix-caching --enable-prompt-tokens-details` (not restarted)",
                       "1.5B": "one window (scripts/gpu/plans/e1_w1.plan): serve_lora.sh, bfloat16, max-model-len 8192, prefix caching, seed 42; watchdog 55 min",
                       "workers": E.WORKERS, "requests_per_item": "A (greedy decision), B (forced choice), C (exact NO score)"},
           "analysis": {"contrasts_holm9": [c[0] for c in AN.CONTRASTS], "calibrated_reference_for_7B_levers": AN.CAL_REF,
                        "descriptive": [c[0] for c in AN.DESCRIPTIVE], "bootstrap_resamples": AN.B, "bootstrap_seed": AN.SEED,
                        "mme_pp": AN.MME_PP, "protected_tolerance_pp": AN.TOL_PP, "missing_rows_max_share": AN.MISSING_MAX,
                        "matched_call_rate_dev_rows": {a: [str(f.relative_to(E.ROOT)) for f in fs] for a, fs in AN.DEV_CALL_ROWS.items()}},
           "one_time_policy": "one complete pass per arm; one in-pass technical retry of error rows; --resume only after a technical interruption "
                              "(missing ids only, logged); no prompt, threshold, model or arm change after any confirm3 row exists; confirm3 is spent afterwards"}
    (E.ROOT / "results/E1_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "confirm3")} | {"n_files": len(FILES)}, indent=1))


if __name__ == "__main__":
    main()
