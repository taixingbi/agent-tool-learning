"""D-111: the GRPO study configs, trainer reward option and window plan (static checks; no GPU, no torch)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "paper1-post-training/configs"
OUTCOMES = {"correct_tool", "correct_no_call", "wrong_tool", "unnecessary_call", "missed_call", "invalid_output"}


def test_reward_configs_differ_only_in_the_reward():
    r0, r1, r1b = (yaml.safe_load(open(CFG / f"d111_grpo_{k}.yaml")) for k in ("r0", "r1", "r1b"))
    assert "reward_weights" not in r0
    for c in (r1, r1b):
        w = c.pop("reward_weights")
        assert set(w) == OUTCOMES and w["correct_tool"] == w["correct_no_call"] == 1.0
        assert w["missed_call"] == -1.0 and w["invalid_output"] == -1.0 and w["wrong_tool"] == -0.5
        assert c == r0
    assert yaml.safe_load(open(CFG / "d111_grpo_r1.yaml"))["reward_weights"]["unnecessary_call"] == -0.5
    assert yaml.safe_load(open(CFG / "d111_grpo_r1b.yaml"))["reward_weights"]["unnecessary_call"] == -1.0
    n4 = yaml.safe_load(open(CFG / "pt_n4_grpo_uni.yaml"))
    assert {k: v for k, v in r0.items() if k != "max_steps"} == {k: v for k, v in n4.items() if k != "max_steps"}


def test_trainer_keeps_r0_by_default():
    s = (ROOT / "paper1-post-training/train/grpo_routing.py").read_text()
    assert 'W = cfg.get("reward_weights")' in s and "if weights is not None:" in s
    assert 'reward_of(tok.decode(c, skip_special_tokens=True), ex, W)' in s and '"group_outcomes"' in s


def test_plan_uses_one_pool_and_node_1_only():
    p = (ROOT / "scripts/gpu/plans/d111_w1.plan").read_text()
    w = (ROOT / "scripts/gpu/d111_grpo.sh").read_text()
    assert "gpu-node-2" not in p + w + (ROOT / "scripts/d111_run.sh").read_text()
    assert w.count("grpo_pool_hn.qwen.jsonl") == 1
    arms = [l for l in p.splitlines() if l.startswith("d111_g")]
    assert [l.split("|")[0] for l in arms] == ["d111_g5", "d111_g4", "d111_g3", "d111_g5r0", "d111_g5s43"]
    assert all(" chosen" in l for l in arms if not l.startswith("d111_g5r0")) and " r0 " in arms[3]


def test_analysis_synthetic_selftest_runs():
    import json
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-I", str(ROOT / "paper1-post-training/acl/d111_analyze.py"), "--synthetic"],
                       capture_output=True, text=True, check=True)
    out = json.loads(r.stdout)
    assert out["n_primary"] == 18 and set(out["findings"]) == {"H1", "H2", "H5"}
