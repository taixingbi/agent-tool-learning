"""E2 (D-103): freezes.

  .venv-gepa/bin/python paper1-post-training/skills/e2_freeze.py           -> results/E2_freeze.json   (before the registered GEPA run)
  .venv-gepa/bin/python paper1-post-training/skills/e2_freeze.py prompts   -> results/E2_prompts_freeze.json (after selection, before UTRB-v1)

The pre-run freeze is written after the two compatibility smoke tests (results/pt_runs/e2/smoke, smoke2: O2m only,
candidates discarded) and refuses to run if any registered-run output or E2 prompt exists.
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import e2_gepa as GP  # noqa: E402
import e2_post as PO  # noqa: E402
import e2_analyze as AN  # noqa: E402
import s1_common as S  # noqa: E402
import s4_common as K  # noqa: E402

SK = "paper1-post-training/skills/"
FILES = [SK + f for f in ("e2_common.py", "e2_gepa.py", "e2_post.py", "e2_screen.py", "e2_analyze.py", "e2_freeze.py", "requirements-e2.txt",
                          "s1_common.py", "s1_analyze.py", "s2_prompt.py", "s2_gen.py", "s2_analyze.py", "s3_analyze.py", "s3_latency.py",
                          "s4_common.py", "s4_opt.py", "s4_analyze.py", "prompts/P0.txt", "prompts/P3.txt", "prompts/s4/Q1.txt", "prompts/s4/Q2.txt",
                          "prompts/s4/Q3.txt", "prompts/s4/QC.txt")] + \
        ["paper1-post-training/eval/pt_eval.py", "paper1-tool-routing/routing/conditions.py", "paper1-tool-routing/routing/core.py",
         "scripts/e2_run.sh", "reports/E2_GEPA_preregistration.md", "reports/E2_GEPA_feasibility.md",
         "data/processed/pt/s2/O2m.jsonl", "data/processed/pt/s2/V2g.jsonl", "data/processed/pt/s1/items/utrb_L0.jsonl",
         "paper1-post-training/benchmark/manifests/utrb_v1.json", "results/S2_catalogue_hashes.json", "results/S2A_data_audit.json",
         "results/S4_prompts_freeze.json", "results/S4_analysis.json", "results/pt_runs/s4/sealed/SEALED.json",
         "data/raw/qwen25_1p5b_tokenizer/tokenizer.json", "data/raw/qwen25_1p5b_tokenizer/tokenizer_config.json",
         ".venv-gepa/lib/python3.11/site-packages/gepa-0.1.4.dist-info/RECORD"]
SMOKE = ("smoke", "smoke2")


def norm(t):
    return re.sub(r"\s+", " ", t.lower()).strip()


def smoke_summary():
    out = {}
    for d in SMOKE:
        led = [json.loads(l) for l in open(E.RUNS / d / "ledger.jsonl")]
        ev = [x for x in led if x["kind"] == "evaluate"]
        out[d] = {"metric_calls": sum(x["n"] for x in ev), "target_requests": sum(x["target_requests"] for x in ev),
                  "reflection_calls": sum(1 for _ in open(E.RUNS / d / "reflections.jsonl")), "data": "O2m only (30-item O2m validation subset)"}
    out["total_metric_calls"] = sum(v["metric_calls"] for v in out.values() if isinstance(v, dict))
    return out


def main():
    if sys.argv[1:] == ["prompts"]:
        import e2_screen as SC
        texts = SC.arm_texts()
        assert "GEPA" in texts
        assert not (E.RUNS / "sealed").exists() or not list((E.RUNS / "sealed").glob("*.jsonl")), "a UTRB-v1 E2 row exists"
        post = json.loads(PO.LOG.read_text())
        out = {"decision": "D-103", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "prompts": {a: {"sha256": K.sha(t), "tokens": K.ntok(t), "checks": E.check(t) if a != "QC2" else E.check(t, tuple(post["QC2"]["band"]))}
                           for a, t in texts.items()},
               "gepa_idx": post["gepa_idx"], "native_idx": post["native_idx"], "deployable": post["deployable"],
               "gepa_result_sha256": S.sha(E.RUNS / "gepa/result.json"), "gepa_ledger_sha256": S.sha(E.RUNS / "gepa/ledger.jsonl"),
               "reflections_sha256": S.sha(E.RUNS / "gepa/reflections.jsonl"), "post_log_sha256": S.sha(PO.LOG)}
        (S.ROOT / "results/E2_prompts_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out, indent=1))
        return
    assert not (E.RUNS / "gepa").exists(), "the registered GEPA run has started: the freeze must precede it"
    assert not E.PR.exists() or not list(E.PR.glob("*.txt")), "an E2 prompt exists"
    assert E.system_text({E.COMPONENT: E.SEED_COMPONENT}) == K.P0 and not E.check(K.P0)
    aud = json.loads((S.ROOT / "results/S2A_data_audit.json").read_text())
    assert all(v == 0 for v in aud["checks_zero"].values())
    assert aud["files"]["O2m"]["sha256"] == S.sha(K.O2M) and aud["files"]["V2g"]["sha256"] == S.sha(K.V2G)
    s4 = json.loads((S.ROOT / "results/S4_prompts_freeze.json").read_text())
    for a in ("Q1", "Q2", "Q3", "QC"):
        assert s4["prompts"][a]["sha256"] == K.sha((K.PR / f"{a}.txt").read_text()), a
    o, v, u = S.rows(K.O2M), S.rows(K.V2G), S.utrb_items()
    dp, dh = E.split_v2g()
    pid = lambda xs: {e["provenance"]["pid"] for e in xs}  # noqa: E731
    txt = lambda xs: {norm(e["request"]) for e in xs}  # noqa: E731
    contam = {"O2m_V2g_pid": len(pid(o) & pid(v)), "O2m_V2g_text": len(txt(o) & txt(v)), "O2mV2g_utrb_pid": len((pid(o) | pid(v)) & pid(u)),
              "O2mV2g_utrb_text": len((txt(o) | txt(v)) & txt(u)), "Dpareto_V2gH_pid": len(pid(dp) & pid(dh)), "Dpareto_V2gH_text": len(txt(dp) & txt(dh)),
              "confirm3": "covered by results/S2A_data_audit.json (O2 / V2 supersets; hashes re-verified); confirm3 not read in E2"}
    assert all(x == 0 for x in contam.values() if isinstance(x, int)), contam
    sm = smoke_summary()
    out = {"decision": "D-103", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "files": {f: S.sha(S.ROOT / f) for f in FILES}, "contamination_checks": contam,
           "splits": {"trainset_D_feedback": {"set": "O2m", "items": len(o)}, "valset_D_pareto": {"set": "V2g part", "items": len(dp), "requests": len(pid(dp)),
                      "ids_sha256": K.sha("\n".join(sorted(e["id"] for e in dp)))}, "V2g_H": {"items": len(dh), "requests": len(pid(dh)),
                      "ids_sha256": K.sha("\n".join(sorted(e["id"] for e in dh)))}},
           "gepa": {"package": "gepa==0.1.4 (PyPI; github.com/gepa-ai/gepa; MIT)", "api": "gepa.optimize (core; custom GEPAAdapter)", "config": GP.CFG,
                    "reflection_prompt_template": E.reflection_template(), "reflection_prompt_template_sha256": K.sha(E.reflection_template()),
                    "replaced_default_paragraph": E.DEFAULT_PARAGRAPH, "replacement_paragraph": E.E2_PARAGRAPH, "reflection_lm": E.REFLECT,
                    "component": E.COMPONENT, "seed_component": E.SEED_COMPONENT, "protocol_sentence": E.PROTOCOL, "band_tokens": E.BAND,
                    "quote_max_words": E.QUOTE_MAX_WORDS, "min_plain_name": E.MIN_PLAIN_NAME, "workers": E.WORKERS},
           "budget": {"smoke_tests": sm, "stage1_max_metric_calls": 5000, "extension_max_metric_calls": 9500,
                      "total_cap_incl_smoke": 10000, "wall_cap_s": GP.WALL_CAP_S, "external_usd": 0},
           "post": {"protected_tolerances": PO.TOL, "top_candidates_checked": PO.TOP, "qc2_seed": PO.QC_SEED, "qc2_attempts": PO.QC_ATTEMPTS},
           "analysis": {"contrasts_holm": [c[0] for c in AN.CONTRASTS], "descriptive": [c[0] for c in AN.DESCRIPTIVE], "mme_pp": AN.MME_PP,
                        "protected_tolerance_pp": AN.TOL_PP, "adequacy": AN.ADEQ},
           "serving": {"service": "shared vLLM 0.17.1 on gpu-node-1 :8000 (not restarted; no reload)", "model": "Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28",
                       "max_model_len": 4096, "workers": "8 (4 if other clients' traffic > 2 % of an evaluation's requests)"}}
    (S.ROOT / "results/E2_freeze.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("frozen_utc", "contamination_checks", "splits")} | {"smoke": sm}, indent=1))


if __name__ == "__main__":
    main()
