"""Paper 1 D-111: reward and training diagnostics + measured training cost of every GRPO run (CPU; descriptive).

  .venv/bin/python -I paper1-post-training/acl/d111_reward_diag.py   -> results/D111_reward_diagnostics.json

Inputs: the per-step training logs and run summaries copied from gpu-node-1 by the window driver
(results/pt_runs/d111_w1/d111_<run>.train_log.jsonl, d111_<run>.run_summary.json). Per run: reward mean / variance per step,
per-class reward, actual zero-variance group share, the COUNTERFACTUAL zero-variance share of the same rollouts under R0, R1
and R1b (from the logged per-group outcomes), outcome frequencies, missed-call / false-call / invalid rates of the rollouts,
KL per token, entropy estimate, gradient norm, and the cost (wall time, rollouts, generated and processed tokens, peak VRAM).
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / "results/pt_runs/d111_w1"
WEIGHTS = {"R0": {"correct_tool": 1, "correct_no_call": 1, "wrong_tool": 0, "unnecessary_call": 0, "missed_call": 0, "invalid_output": 0},
           "R1": {"correct_tool": 1, "correct_no_call": 1, "wrong_tool": -.5, "unnecessary_call": -.5, "missed_call": -1, "invalid_output": -1},
           "R1b": {"correct_tool": 1, "correct_no_call": 1, "wrong_tool": -.5, "unnecessary_call": -1, "missed_call": -1, "invalid_output": -1}}
RUNS = ["pilot_r1", "g5_s42", "g4_s42", "g3_s42", "g5r0_s42", "g5_s43"]


def window(steps, lo, hi):
    return [s for s in steps if lo <= s["step"] <= hi]


def summarise(steps):
    n = len(steps)
    out = {"steps": n}
    if not n:
        return out
    seg = {"first10": window(steps, 1, 10), "last10": window(steps, steps[-1]["step"] - 9, steps[-1]["step"])}
    for name, ss in seg.items():
        oc = {}
        for s in ss:
            for k, v in s["outcomes"].items():
                oc[k] = oc.get(k, 0) + v
        tot = sum(oc.values())
        tool_n = sum(len(outs) for s in ss for lab, outs in s["group_outcomes"] if lab == "tool")
        nc_n = sum(len(outs) for s in ss for lab, outs in s["group_outcomes"] if lab == "no_call")
        cf = {}
        for rk, w in WEIGHTS.items():
            gs = [(lab, [w[o] for o in outs]) for s in ss for lab, outs in s["group_outcomes"]]
            cf[rk] = {"zero_variance_share": round(sum(max(r) == min(r) for _, r in gs) / len(gs), 4),
                      "within_group_var": round(statistics.mean(statistics.pvariance(r) for _, r in gs), 4),
                      "mean_reward": round(statistics.mean(x for _, r in gs for x in r), 4),
                      "mean_reward_tool": round(statistics.mean([x for lab, r in gs if lab == "tool" for x in r]), 4),
                      "mean_reward_nocall": round(statistics.mean([x for lab, r in gs if lab == "no_call" for x in r]), 4)}
        out[name] = {"rollouts": tot, "outcome_share": {k: round(v / tot, 4) for k, v in sorted(oc.items())},
                     "missed_call_rate_tool_prompts": round(oc.get("missed_call", 0) / max(1, tool_n), 4),
                     "false_call_rate_nocall_prompts": round(oc.get("unnecessary_call", 0) / max(1, nc_n), 4),
                     "invalid_rate": round(oc.get("invalid_output", 0) / tot, 4),
                     "actual_zero_variance_share": round(statistics.mean(s["zero_variance_groups"] / s["groups"] for s in ss), 4),
                     "kl_per_token": round(statistics.mean(s["kl_per_token"] for s in ss), 6),
                     "entropy_est": round(statistics.mean(s["entropy_est"] for s in ss), 4),
                     "grad_norm": round(statistics.mean(s["grad_norm"] for s in ss), 4),
                     "mean_completion_len": round(statistics.mean(s["mean_completion_len"] for s in ss), 2),
                     "counterfactual": cf}
    out["curve"] = [{k: s[k] for k in ("step", "reward_mean", "reward_tool_prompts", "reward_nocall_prompts", "zero_variance_groups",
                                       "valid_rate", "nocall_output_rate", "tool_prompt_nocall_rate", "kl_per_token", "entropy_est",
                                       "grad_norm", "t_step_s")} for s in steps]
    out["generated_tokens"] = sum(s["completion_tokens"] for s in steps)
    out["median_step_s"] = statistics.median(s["t_step_s"] for s in steps)
    out["peak_reserved_gb"] = max(s["gpu_max_reserved_gb"] or 0 for s in steps)
    return out


def main():
    res = {"decision": "D-111", "runs": {}}
    for r in RUNS:
        lp = W / f"d111_{r}.train_log.jsonl"
        if not lp.exists():
            res["runs"][r] = {"not_run": True}
            continue
        steps = [json.loads(l) for l in open(lp) if l.strip()]
        d = summarise(steps)
        sp = W / f"d111_{r}.run_summary.json"
        if sp.exists():
            s = json.loads(sp.read_text())
            d["cost"] = {"train_wall_s": s["train_wall_s"], "load_s": s["load_s"], "rollouts": s["rollouts"], "tokens_processed": s["tokens_processed"],
                         "generated_tokens": d["generated_tokens"], "trainable_params": s["trainable_params"], "peak_reserved_gb": s["gpu_max_reserved_gb"],
                         "gpu": s["gpu"], "steps_done": len(steps), "steps_planned": s["steps_planned"], "stopped_early": s["stopped_early"],
                         "reward_weights": s.get("reward_weights"), "init": s["init"], "pool_sha256": s["pool_sha256"], "signal": s["signal"]}
        sha = W / f"d111_{r}.adapter_sha256"
        if sha.exists():
            d["adapter_sha256"] = sha.read_text().split()[0]
        res["runs"][r] = d
    (ROOT / "results/D111_reward_diagnostics.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({r: {k: v for k, v in d.items() if k in ("steps", "median_step_s", "peak_reserved_gb", "adapter_sha256")}
                      for r, d in res["runs"].items()}, indent=1))


if __name__ == "__main__":
    main()
