"""E2 (D-103): run GEPA (official gepa 0.1.4) on the shared Qwen2.5-7B (target = reflection model). Inference only.

  .venv-gepa/bin/python paper1-post-training/skills/e2_gepa.py smoke          # compatibility smoke test (<= 200 metric calls; O2m only)
  .venv-gepa/bin/python paper1-post-training/skills/e2_gepa.py run 5000       # registered stage 1
  .venv-gepa/bin/python paper1-post-training/skills/e2_gepa.py run 9500       # registered extension (resumes the same run_dir), only if the rule in the preregistration fires

Feedback (trainset, GEPA's D_feedback) = O2m; GEPA's validation set (D_pareto) = a 300-item request-stratified part of V2g;
UTRB-v1 and confirm3 are never read here.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e2_common as E  # noqa: E402
import s1_common as S  # noqa: E402
import s4_common as K  # noqa: E402

CFG = {"seed": 0, "candidate_selection_strategy": "pareto", "frontier_type": "instance", "reflection_minibatch_size": 3,
       "module_selector": "round_robin", "use_merge": False, "skip_perfect_score": True, "perfect_score": 1.0,
       "acceptance_criterion": "strict_improvement", "batch_sampler": "epoch_shuffled", "cache_evaluation": False,
       "val_evaluation_policy": "full_eval", "raise_on_exception": False}
WALL_CAP_S = 6 * 3600


def run(run_dir, trainset, valset, max_calls, timeout_s):
    import gepa
    from gepa.utils import TimeoutStopCondition
    run_dir.mkdir(parents=True, exist_ok=True)
    led = E.Ledger(run_dir / "ledger.jsonl")
    ad = E.RoutingAdapter(led, E.Ledger(run_dir / "metric_rows.jsonl"))
    refl = E.ReflectionLM(E.Ledger(run_dir / "reflections.jsonl"))
    prev = sum(1 for _ in open(run_dir / "reflections.jsonl")) if (run_dir / "reflections.jsonl").exists() else 0
    refl.n = prev                                           # seeds continue across a resumed stage
    hs = E.HealthStopper(ad)
    t0 = time.time()
    led.write({"kind": "stage_start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "max_metric_calls": max_calls,
               "timeout_s": timeout_s, "train_n": len(trainset), "val_n": len(valset), "cfg": CFG})
    res = gepa.optimize(seed_candidate={E.COMPONENT: E.SEED_COMPONENT}, trainset=trainset, valset=valset, adapter=ad,
                        reflection_lm=refl, max_metric_calls=max_calls, stop_callbacks=[TimeoutStopCondition(timeout_s), hs],
                        reflection_prompt_template=E.reflection_template(), run_dir=str(run_dir), **{k: v for k, v in CFG.items() if k not in ("val_evaluation_policy",)})
    wall = round(time.time() - t0, 1)
    d = res.to_dict()
    (run_dir / "result.json").write_text(json.dumps(d, indent=1, default=str) + "\n")
    led.write({"kind": "stage_end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "wall_s": wall,
               "total_metric_calls": d.get("total_metric_calls"), "num_candidates": res.num_candidates, "best_idx": res.best_idx,
               "health_stop": hs.reason})
    return res, wall


def main():
    mode = sys.argv[1]
    o = S.rows(K.O2M)
    if mode == "smoke":
        import hashlib
        o_sorted = sorted(o, key=lambda e: hashlib.sha256(("smoke:" + e["provenance"]["pid"]).encode()).hexdigest())
        val = o_sorted[:30]
        vid = {e["id"] for e in val}
        train = [e for e in o if e["id"] not in vid]
        res, wall = run(E.RUNS / ("smoke" + (sys.argv[2] if len(sys.argv) > 2 else "")), train, val, 200, 3600)
    elif mode == "run":
        max_calls = int(sys.argv[2])
        assert max_calls in (5000, 9500)
        dp, _ = E.split_v2g()
        rd = E.RUNS / "gepa"
        used = 0.0
        meta = rd / "stages.json"
        st = json.loads(meta.read_text()) if meta.exists() else {"stages": []}
        used = sum(s["wall_s"] for s in st["stages"])
        res, wall = run(rd, o, dp, max_calls, WALL_CAP_S - used)
        st["stages"].append({"max_metric_calls": max_calls, "wall_s": wall, "utc_end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        meta.write_text(json.dumps(st, indent=1) + "\n")
    else:
        raise SystemExit(mode)
    print(json.dumps({"wall_s": wall, "candidates": res.num_candidates, "best_idx": res.best_idx,
                      "val_aggregate": [round(x, 4) for x in res.val_aggregate_scores]}, indent=1))


if __name__ == "__main__":
    main()
