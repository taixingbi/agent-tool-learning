"""S4 (D-101): freezes.

  .venv/bin/python paper1-post-training/skills/s4_freeze.py           -> results/S4_freeze.json   (before any candidate prompt / S4 output)
  .venv/bin/python paper1-post-training/skills/s4_freeze.py prompts   -> results/S4_prompts_freeze.json (after optimization, before UTRB-v1)
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402
import s4_common as K  # noqa: E402
import s4_opt as O  # noqa: E402
import s4_analyze as A  # noqa: E402

FILES = ["paper1-post-training/skills/" + f for f in ("s1_common.py", "s1_analyze.py", "s2_prompt.py", "s2_gen.py", "s2_analyze.py", "s3_analyze.py",
                                                      "s3_latency.py", "s4_common.py", "s4_opt.py", "s4_screen.py", "s4_analyze.py", "s4_freeze.py")] + \
        ["paper1-post-training/skills/prompts/P0.txt", "paper1-post-training/skills/prompts/P3.txt", "paper1-post-training/eval/pt_eval.py",
         "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py", "scripts/s4_run.sh",
         "reports/S4_model_specific_preregistration.md", "data/processed/pt/s2/O2m.jsonl", "data/processed/pt/s2/V2g.jsonl",
         "data/processed/pt/s1/items/utrb_L0.jsonl", "data/processed/pt/n2/eval.jsonl", "paper1-post-training/benchmark/manifests/utrb_v1.json",
         "results/S2_catalogue_hashes.json", "results/S2A_data_audit.json", "data/raw/qwen25_1p5b_tokenizer/tokenizer.json",
         "data/raw/qwen25_1p5b_tokenizer/tokenizer_config.json"]


def norm(t):
    return re.sub(r"\s+", " ", t.lower()).strip()


def main():
    if sys.argv[1:] == ["prompts"]:
        import s4_screen as SC
        texts = SC.arm_texts()
        assert set(texts) == {"P0", "P3T", "Q1", "Q2", "Q3", "QC"}, sorted(texts)
        assert not (K.RUNS / "sealed").exists() or not list((K.RUNS / "sealed").glob("*.jsonl")), "a UTRB-v1 S4 row exists"
        out = {"decision": "D-101", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "prompts": {a: {"sha256": K.sha(t), "tokens": K.ntok(t)} for a, t in texts.items()},
               "optimization_log_sha256": S.sha(O.LOG), "failure_analysis_sha256": S.sha(O.FAIL)}
        (S.ROOT / "results/S4_prompts_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out, indent=1))
        return
    assert not K.PR.exists() or not list(K.PR.glob("*.txt")), "an S4 prompt exists: the freeze must precede generation"
    assert not K.RUNS.exists() or not list(K.RUNS.glob("**/*.jsonl")), "an S4 output exists"
    assert K.tok().encode("NO_CALL")[0] == K.NO_ID
    aud = json.loads((S.ROOT / "results/S2A_data_audit.json").read_text())
    assert all(v == 0 for v in aud["checks_zero"].values())
    assert aud["files"]["O2m"]["sha256"] == S.sha(K.O2M) and aud["files"]["V2g"]["sha256"] == S.sha(K.V2G)
    o, v, u = S.rows(K.O2M), S.rows(K.V2G), S.utrb_items()
    pid = lambda xs: {e["provenance"]["pid"] for e in xs}  # noqa: E731
    txt = lambda xs: {norm(e["request"]) for e in xs}  # noqa: E731
    contam = {"O2m_V2g_pid": len(pid(o) & pid(v)), "O2m_V2g_text": len(txt(o) & txt(v)), "O2mV2g_utrb_pid": len((pid(o) | pid(v)) & pid(u)),
              "O2mV2g_utrb_text": len((txt(o) | txt(v)) & txt(u)), "confirm3": "covered by results/S2A_data_audit.json (O2 / V2 supersets; hashes re-verified); confirm3 not read in S4"}
    assert all(x == 0 for x in contam.values() if isinstance(x, int)), contam
    out = {"decision": "D-101", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": {f: S.sha(S.ROOT / f) for f in FILES},
           "contamination_checks": contam, "gate": O.GATE, "rounds": O.ROUNDS, "per_round": O.PER_ROUND, "max_q3_candidates": O.ROUNDS * O.PER_ROUND,
           "budget_tokens": K.BUDGET, "generation": K.GEN, "optimizer_system": K.GEN_SYSTEM, "protocol_sentence": K.PROTOCOL,
           "contrasts_holm": [c[0] for c in A.CONTRASTS], "mme_pp": A.MME_PP, "protected_tolerance_pp": A.TOL_PP,
           "serving": {"service": "shared vLLM 0.17.1 on gpu-node-1 :8000 (not restarted; no reload)", "model": "Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28",
                       "flags": "--dtype float16 --max-model-len 4096 --gpu-memory-utilization 0.80 --enable-prefix-caching --enable-prompt-tokens-details",
                       "workers": "8 (4 if other clients' traffic > 2 % of S4 requests in an evaluation)", "no_token_id": K.NO_ID,
                       "chat_template_sha256": "cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f"},
           "s3_rows_for_compatibility": {a: S.sha(p) for a, p in A.S3_ROWS.items()}}
    (S.ROOT / "results/S4_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "contamination_checks", "contrasts_holm")}, indent=1))


if __name__ == "__main__":
    main()
