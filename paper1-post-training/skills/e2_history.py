"""E2 (D-103): optimization history and workload summary from the GEPA run logs (CPU; descriptive, not a registered test).

  .venv-gepa/bin/python -I paper1-post-training/skills/e2_history.py   -> results/E2_optimization_log.json

Reads results/pt_runs/e2/gepa/{ledger,reflections,metric_rows}.jsonl and result.json, the smoke-test ledgers, the post
log and the service monitor. Every candidate prompt, its parent, discovery point, D_pareto score, the reflection that
produced it, the content-check result and the minibatch scores are kept. The run_dir path is not copied. Reflection prompts
(which quote dataset requests) and responses are kept only as sha256 here (full text in the untracked run directory), and a
proposal's text only if it passed the content checks (a rejected one may contain copied requests or tool names).
"""
from __future__ import annotations

import collections
import csv
import json
import statistics as st
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import s4_common as K  # noqa: E402

OUT = K.ROOT / "results/E2_optimization_log.json"


def jl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def main():
    from gepa.strategies.instruction_proposal import InstructionProposalSignature as IPS
    d = E.RUNS / "gepa"
    led, refl = jl(d / "ledger.jsonl"), jl(d / "reflections.jsonl")
    res = json.loads((d / "result.json").read_text())
    res.pop("run_dir", None)
    ev = [x for x in led if x["kind"] == "evaluate"]
    seed_sha = ev[0]["system_sha256"]
    cand_sha = [K.sha(E.system_text(c)) for c in res["candidates"]]
    # proposals: each reflection's extracted text -> its system sha -> its first (child) minibatch evaluation
    props, first_eval = [], {}
    for x in ev:
        first_eval.setdefault(x["system_sha256"], x)
    for r in refl:
        txt = IPS.output_extractor(r.get("response") or "")["new_instruction"] if r.get("response") else ""
        sys_text = E.system_text({E.COMPONENT: txt}) if txt else None
        sh = K.sha(sys_text) if sys_text else None
        fe = first_eval.get(sh) if sh else None
        props.append({"n": r["n"], "utc": r["utc"], "seed": r["seed"], "prompt_tokens": r.get("prompt_tokens"), "completion_tokens": r.get("completion_tokens"),
                      "finish_reason": r.get("finish_reason"), "error": r.get("error"), "system_sha256": sh,
                      "system_tokens": K.ntok(sys_text) if sys_text else None, "violations": fe["violations"] if fe else None,
                      "minibatch_score": fe["score_sum"] if fe else None, "entered_pool_as": cand_sha.index(sh) if sh in cand_sha else None,
                      "system_text": sys_text if (fe and fe["violations"] == []) else None,
                      "reflection_prompt_sha256": K.sha(r.get("prompt") or ""), "reflection_response_sha256": K.sha(r.get("response") or "")})
    # parent minibatch score for each proposal: the evaluation just before the child's first evaluation (GEPA order)
    by_call = {x["call"]: x for x in ev}
    for p in props:
        fe = first_eval.get(p["system_sha256"]) if p["system_sha256"] else None
        if fe and fe["call"] - 1 in by_call:
            p["parent_minibatch_score"] = by_call[fe["call"] - 1]["score_sum"]
    cands = []
    for i, c in enumerate(res["candidates"]):
        t = E.system_text(c)
        cands.append({"idx": i, "parents": res["parents"][i], "discovered_at_metric_call": res["discovery_eval_counts"][i],
                      "dpareto_score": round(res["val_aggregate_scores"][i], 4), "tokens": K.ntok(t), "sha256": K.sha(t),
                      "checks": E.check(t), "pareto_instances_led": sum(1 for v in res["per_val_instance_best_candidates"].values() if i in v),
                      "system_text": t})
    best_so_far, traj = -1, []
    for c in sorted(cands, key=lambda c: c["discovered_at_metric_call"]):
        best_so_far = max(best_so_far, c["dpareto_score"])
        traj.append({"metric_call": c["discovered_at_metric_call"], "idx": c["idx"], "score": c["dpareto_score"], "best_so_far": best_so_far})
    viol = collections.Counter(v.split(" (")[0] for p in props if p["violations"] for v in p["violations"])
    work = {"metric_calls": res["total_metric_calls"], "evaluations": len(ev),
            "target_requests": sum(x["target_requests"] for x in ev), "target_prompt_tokens": sum(x["prompt_tokens"] for x in ev),
            "target_completion_tokens": sum(x["completion_tokens"] for x in ev), "rejected_without_inference_items": sum(x["n"] for x in ev if x["violations"]),
            "reflection_requests": len(refl), "reflection_prompt_tokens": sum(r.get("prompt_tokens") or 0 for r in refl),
            "reflection_completion_tokens": sum(r.get("completion_tokens") or 0 for r in refl),
            "reflection_latency_median_s": round(st.median([r["latency_s"] for r in refl if r.get("latency_s")]), 3) if refl else None,
            "reflection_truncated": sum(r.get("finish_reason") == "length" for r in refl), "reflection_errors": sum(bool(r.get("error")) for r in refl),
            "stages": [x for x in led if x["kind"] in ("stage_start", "stage_end")],
            "full_dpareto_evaluations": [{"call": x["call"], "score": x["score_sum"], "wall_s": x["wall_s"], "workers": x["workers"],
                                          "foreign_requests": x.get("foreign_requests")} for x in ev if x["n"] == 300],
            "minibatch_iterations": sum(1 for x in ev if x["n"] == 3 and x["capture_traces"] and x["system_sha256"] in cand_sha)}
    work["iterations_skipped_perfect"] = sum(1 for x in ev if x["n"] == 3 and x["capture_traces"] and x["score_sum"] == 3)
    smoke = {}
    for s in ("smoke", "smoke2"):
        sl = [x for x in jl(E.RUNS / s / "ledger.jsonl") if x["kind"] == "evaluate"]
        smoke[s] = {"metric_calls": sum(x["n"] for x in sl), "target_requests": sum(x["target_requests"] for x in sl),
                    "target_prompt_tokens": sum(x["prompt_tokens"] for x in sl), "reflections": len(jl(E.RUNS / s / "reflections.jsonl"))}
    mon = []
    mp = E.RUNS / "service_monitor.tsv"
    if mp.exists():
        mon = list(csv.DictReader(open(mp), delimiter="\t"))

    def fl(rs, k):
        return [float(r[k]) for r in rs if r.get(k) not in (None, "")]
    servmon = {}
    for stage in sorted({r["stage"] for r in mon}):
        rs = [r for r in mon if r["stage"] == stage]
        servmon[stage] = {"samples": len(rs), "running_max": max(fl(rs, "running"), default=None), "waiting_max": max(fl(rs, "waiting"), default=None),
                          "kv_cache_usage_mean": round(st.mean(fl(rs, "kv_cache_usage")), 4) if fl(rs, "kv_cache_usage") else None,
                          "kv_cache_usage_max": max(fl(rs, "kv_cache_usage"), default=None),
                          "gpu_util_mean_pct": round(st.mean(fl(rs, "gpu_util_pct")), 1) if fl(rs, "gpu_util_pct") else None,
                          "gpu_util_max_pct": max(fl(rs, "gpu_util_pct"), default=None), "gpu_mem_mib_max": max(fl(rs, "gpu_mem_mib"), default=None),
                          "first_utc": rs[0]["utc"], "last_utc": rs[-1]["utc"]}
    out = {"decision": "D-103", "status": "GEPA optimization record (development data only)", "result_summary": {k: v for k, v in res.items() if k in ("best_idx", "total_metric_calls", "num_full_val_evals", "seed")},
           "candidates": cands, "trajectory": traj, "proposals": props, "violation_reasons": dict(viol),
           "usable_proposals": sum(1 for p in props if p["violations"] == []), "proposals_with_eval": sum(1 for p in props if p["violations"] is not None),
           "workload": work, "smoke_tests": smoke, "service_monitor": servmon,
           "pareto_front_per_instance": res["per_val_instance_best_candidates"]}
    out["raw_logs_sha256"] = {f: K.sha((d / f).read_text()) for f in ("ledger.jsonl", "reflections.jsonl", "metric_rows.jsonl", "result.json")}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"candidates": [(c["idx"], c["parents"], c["discovered_at_metric_call"], c["dpareto_score"], c["tokens"]) for c in cands],
                      "usable": out["usable_proposals"], "with_eval": out["proposals_with_eval"], "violations": out["violation_reasons"],
                      "workload": {k: v for k, v in work.items() if k not in ("stages", "full_dpareto_evaluations")}, "monitor": servmon}, indent=1))


if __name__ == "__main__":
    main()
