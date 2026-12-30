"""Paper 1 D-111: the registered reward / budget gate (reports/D111_preregistration.md §5). Dev data only.

  .venv/bin/python -I paper1-post-training/acl/d111_gate.py [--no-write-node]

Inputs: the 30-step R1 pilot's training log (fetched from gpu-node-1) and the ACL-1 dev predictions of the pilot and of
its start (the merged hard-negative SFT checkpoint), tag d111p_dev. Writes results/D111_gate.json and, on the node,
window/d111_reward.txt (r1 | r1b) and window/d111_steps.txt (S). The rule is fixed before the pilot runs:
  V1 signal:   mean share of zero-reward-variance groups over the pilot steps <= 0.75 (reported; does not change the reward)
  V2 format:   pilot dev invalid-output rate <= 2 %
  V3 hacking:  pilot dev NO_CALL accuracy >= start - 10 pp  AND  pilot dev joint accuracy >= start - 2 pp
  reward = r1 if V2 and V3 hold, else r1b (no second pilot);
  S = 25 * floor(3600 s / (1.15 * median pilot step time) / 25), clamped to [50, 150] (one budget for every arm).
"""
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "results/pt_runs/d111"
HOST = "gpu-node-1"


def metrics(p):
    rs = [json.loads(l) for l in open(p)]
    t = [r for r in rs if r["label"] == "tool"]
    n = [r for r in rs if r["label"] == "no_call"]
    ok = lambda r: r["outcome"] in ("correct_tool", "correct_no_call")  # noqa: E731
    return {"items": len(rs), "joint": 100 * sum(map(ok, rs)) / len(rs), "call_acc": 100 * sum(map(ok, t)) / len(t),
            "nocall_acc": 100 * sum(map(ok, n)) / len(n), "invalid": 100 * sum(r["outcome"] == "invalid_output" for r in rs) / len(rs),
            "missed_call": 100 * sum(r["outcome"] == "missed_call" for r in t) / len(t),
            "false_call": 100 * sum(r["outcome"] == "unnecessary_call" for r in n) / len(n)}


def main():
    write = "--no-write-node" not in sys.argv
    log = subprocess.run(["ssh", "-o", "ConnectTimeout=15", HOST, "cat ~/grpo-tool-calling/ckpt/d111/pilot_r1/train_log.jsonl"],
                         capture_output=True, text=True, check=True).stdout
    steps = [json.loads(l) for l in log.splitlines() if l.strip()]
    assert steps, "empty pilot log"
    (RUNS / "d111_pilot_train_log.jsonl").write_text(log)
    zv = statistics.mean(s["zero_variance_groups"] / s["groups"] for s in steps)
    # counterfactual R0 on the same rollouts: a group carries no R0 signal iff all its rollouts are correct or all incorrect
    corr = ("correct_tool", "correct_no_call")
    g0 = [g for s in steps for g in s["group_outcomes"]]
    zv0 = sum(len({o in corr for o in outs}) == 1 for _, outs in g0) / len(g0)
    tmed = statistics.median(s["t_step_s"] for s in steps)
    start = metrics(RUNS / "d111p_dev.d111_hn.R_name.dev.jsonl")
    pilot = metrics(RUNS / "d111p_dev.pilot.R_name.dev.jsonl")
    v1 = zv <= 0.75
    v2 = pilot["invalid"] <= 2.0
    v3 = pilot["nocall_acc"] >= start["nocall_acc"] - 10 and pilot["joint"] >= start["joint"] - 2
    reward = "r1" if (v2 and v3) else "r1b"
    S = 25 * math.floor(3600 / (1.15 * tmed) / 25)
    S = max(50, min(150, S))
    out = {"decision": "D-111", "rule": __doc__.split("The rule is fixed before the pilot runs:")[1].strip(),
           "pilot_steps": len(steps), "median_step_s": tmed, "zero_variance_share_R1": round(zv, 4),
           "zero_variance_share_R0_counterfactual": round(zv0, 4), "dev_start": start, "dev_pilot": pilot,
           "V1_signal": v1, "V2_format": v2, "V3_no_hacking": v3, "reward": reward, "steps_S": S,
           "pilot_peak_reserved_gb": max(s["gpu_max_reserved_gb"] or 0 for s in steps),
           "pilot_kl_last": steps[-1]["kl_per_token"], "pilot_reward_mean_first_last": [steps[0]["reward_mean"], steps[-1]["reward_mean"]]}
    (ROOT / "results/D111_gate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if write:
        subprocess.run(["ssh", "-o", "ConnectTimeout=15", HOST,
                        f"echo {reward} > ~/grpo-tool-calling/window/d111_reward.txt && echo {S} > ~/grpo-tool-calling/window/d111_steps.txt"
                        " && cat ~/grpo-tool-calling/window/d111_reward.txt ~/grpo-tool-calling/window/d111_steps.txt"], check=True)


if __name__ == "__main__":
    main()
