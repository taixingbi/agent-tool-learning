"""S4 (D-101): frozen interface, registered decision mapping, calibration, scope, freezes."""
import hashlib
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_protocol_and_p0_body():
    import s4_common as K
    import s4_opt as O
    assert O.body([]) == K.P0
    assert K.PROTOCOL.endswith("output only one tool name or NO_CALL.")
    assert K.tok().encode("NO_CALL")[0] == K.NO_ID
    assert K.check(K.P0, (40, 200)) == []


def test_exact_score_monotone():
    import s4_common as K
    a, b = {"lp_no_exact": math.log(0.9)}, {"lp_no_exact": math.log(0.1)}
    assert K.s_exact(a) < 0 < K.s_exact(b) and K.s_exact({"lp_no_exact": None}) is None


def test_fit_tau_and_calibration():
    import s4_analyze as A
    its = {"a": {"label": "tool", "gold": ["x"]}, "b": {"label": "no_call", "gold": []}, "c": {"label": "tool", "gold": ["y"]}}
    rows = [{"id": "a", "label": "tool", "forced": "x", "lp_no_exact": math.log(0.01)},
            {"id": "b", "label": "no_call", "forced": "x", "lp_no_exact": math.log(0.9)},
            {"id": "c", "label": "tool", "forced": "z", "lp_no_exact": math.log(0.5)}]
    tau, acc = A.fit_tau(rows, its)
    assert abs(acc - 2 / 3) < 1e-9            # best: call only 'a' (b -> NO_CALL; c has a wrong forced choice either way)
    import s4_common as K
    assert K.s_exact(rows[1]) < tau <= K.s_exact(rows[2])   # tie (c is wrong either way) -> the smallest tau, as registered
    cal = A.calibrated({r["id"]: dict(r, pred=None, outcome=None) for r in rows}, its, tau)
    assert cal["a"]["outcome"] == "correct_tool" and cal["b"]["outcome"] == "correct_no_call"


def _c(d, lo, hi, nc=0.0, ct=0.0, fc=0.0, mc=0.0, inv=0.0, p=0.001):
    return {"diff_pp": d, "ci95_pp": [lo, hi], "p_holm": p, "nocall_acc": {"diff_pp": nc}, "correct_tool": {"diff_pp": ct},
            "forced_choice": {"diff_pp": fc}, "missed_call": {"diff_pp": mc}, "invalid": {"diff_pp": inv}}


def test_decide_mapping():
    import s4_analyze as A
    pos, neg = {"diff_pp": 1, "ci95_pp": [0.2, 2]}, {"diff_pp": -1, "ci95_pp": [-2, 0.3]}
    assert A.decide(_c(4, 2, 6), pos, pos, pos)[1] == "GO"
    assert A.decide(_c(4, 2, 6), neg, pos, pos)[1] == "CONDITIONAL GO"         # not beyond calibration
    assert A.decide(_c(4, 2, 6, nc=-3), pos, pos, pos)[1] == "CONDITIONAL GO"  # protected metric regresses
    assert A.decide(_c(1, 0.2, 1.8), pos, pos, pos)[1] == "CONDITIONAL GO"     # small, real, beyond both controls
    assert A.decide(_c(1, 0.2, 1.8), neg, pos, pos)[1] == "NO-GO"
    assert A.decide(_c(0, -1, 1), neg, neg, neg)[1] == "NO-GO"
    assert A.decide(_c(1, -1, 3.5), neg, neg, neg)[1] == "INCONCLUSIVE"


def test_scope_no_confirm3_no_node2_no_paid_api():
    for f in ("s4_common.py", "s4_opt.py", "s4_screen.py", "s4_analyze.py", "s4_freeze.py"):
        s = (ROOT / "paper1-post-training/skills" / f).read_text()
        assert "confirm3.jsonl" not in s and "/pt/s1/sealed" not in s and "bedrock" not in s.lower()
        assert "s2_kimi_call" not in s and "kimi(" not in s and "G.generate" not in s
    sh = "\n".join(l for l in (ROOT / "scripts/s4_run.sh").read_text().splitlines() if not l.lstrip().startswith("#"))
    assert "gpu-node-2" not in sh and "127.0.0.1:8000" in sh and "vllm serve" not in sh and "systemctl" not in sh


@pytest.mark.skipif(not (ROOT / "results/S4_freeze.json").exists(), reason="S4 not frozen")
def test_s4_frozen_files_unchanged():
    fr = json.load(open(ROOT / "results/S4_freeze.json"))
    for f, h in fr["files"].items():
        assert sha(ROOT / f) == h, f
    assert all(v == 0 for v in fr["contamination_checks"].values() if isinstance(v, int))


@pytest.mark.skipif(not (ROOT / "results/S4_prompts_freeze.json").exists(), reason="S4 prompts not frozen")
def test_s4_prompts_frozen():
    import s4_common as K
    import s4_screen as SC
    fr = json.load(open(ROOT / "results/S4_prompts_freeze.json"))
    for a, t in SC.arm_texts().items():
        assert fr["prompts"][a]["sha256"] == K.sha(t), a
        if a.startswith("Q"):
            assert K.check(t, (20, 400)) == [], a                              # content checks still hold
            assert t.endswith(K.PROTOCOL), a


@pytest.mark.skipif(not (ROOT / "results/S4_analysis.json").exists(), reason="S4 not analysed")
def test_s4_registered_outcome_consistent():
    import s4_analyze as A
    an = json.load(open(ROOT / "results/S4_analysis.json"))
    c = an["contrasts"]
    crit, out = A.decide(c["C1_PRIMARY_Q3_vs_P0"], c["C2_CRIT_Q3_vs_P0Cal"], c["C3_CRIT_Q3_vs_QC"], an["matched_call_rate"].get("Q3", {}).get("arm_minus_P0_matched"))
    assert out == an["registered_outcome"] and crit == an["criteria"]
    assert not an["missing_arms"] and all(v["seal_verified"] for v in an["row_files"].values())
