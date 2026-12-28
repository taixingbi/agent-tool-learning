"""E1 (D-104): gate, arm registry, frozen thresholds, SFT-Cal derivation, decision mapping, freeze consistency."""
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "paper1-post-training/skills"), str(ROOT / "paper1-post-training/eval"), str(ROOT / "paper1-tool-routing")]
DATA = (ROOT / "data/processed/pt/s1/sealed/confirm3.jsonl").exists()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_arm_registry_and_prompts():
    import e1_common as E
    assert set(E.ORDER7) | set(E.ORDER15) == set(E.ARMS) and len(E.ARMS) == 10
    for a in E.ARMS:
        assert (E.PR / E.ARMS[a][3]).exists(), a
    assert (E.PR / "e2/GEPA.txt").read_text() == (E.PR / "P0.txt").read_text()   # deployed GEPA = P0: not an arm
    assert E.ARMS["B_L3"][4] == "L3" and all(E.ARMS[a][4] == "L0" for a in E.ARMS if a != "B_L3")


def test_frozen_thresholds_match_sources():
    import e1_common as E
    c2 = json.loads((ROOT / "results/PT_confirm2_freeze.json").read_text())["methods"]
    assert abs(c2["cal_sft_orig"]["tau_s1_n2dev"] - E.TAU_SFTCAL) < 1e-12
    assert abs(json.loads((ROOT / "results/S4_analysis.json").read_text())["P0Cal"]["tau"] - E.TAU_P0CAL) < 1e-12
    for k, m in (("sftconv", "sft_orig"), ("anc025", "grpo_anc")):
        assert E.CHECKPOINTS[k]["sha256"] == c2[m]["sha256"]


def test_gate_refuses_without_approval(monkeypatch):
    import e1_common as E
    monkeypatch.delenv("PT_S1_CONFIRM3_APPROVED", raising=False)
    with pytest.raises(SystemExit):
        E.gate()


def test_sft_cal_rule():
    import e1_analyze as A
    items = {"t": {"label": "tool", "gold": ["x"]}, "n": {"label": "no_call", "gold": []}, "m": {"label": "tool", "gold": ["y"]}}
    rows = {"t": {"id": "t", "p_call": 0.99, "p_nc": 0.01, "forced": "x", "outcome": "correct_tool", "pred": "x"},
            "n": {"id": "n", "p_call": 0.5, "p_nc": 0.5, "forced": "x", "outcome": "unnecessary_call", "pred": "x"},
            "m": {"id": "m", "p_call": None, "p_nc": None, "forced": "y", "outcome": "correct_tool", "pred": "y"}}
    out = A.sft_cal(rows, items, 2.868)
    assert out["t"]["outcome"] == "correct_tool"           # score log(99) = 4.6 >= 2.868 -> call, forced correct
    assert out["n"]["outcome"] == "correct_no_call"        # score 0 < tau -> NO_CALL
    assert out["m"]["outcome"] == "missed_call"            # missing score -> no call
    assert abs(A.s1score(rows["t"]) - math.log(99)) < 1e-9


def _c(d, lo, hi, p=0.001, nc=0.0, ct=0.0, fc=0.0, mc=0.0):
    return {"diff_pp": d, "ci95_pp": [lo, hi], "p_holm": p, "nocall_acc": {"diff_pp": nc}, "correct_tool": {"diff_pp": ct},
            "forced_choice": {"diff_pp": fc}, "missed_call": {"diff_pp": mc}}


def test_verdicts():
    import e1_analyze as A
    assert A.verdict(_c(4, 2, 6), {"ci95_pp": [0.5, 2]}, False)[0] == "CONFIRMED POSITIVE"
    assert A.verdict(_c(4, 2, 6), {"ci95_pp": [-0.5, 2]}, False)[0] == "INCONCLUSIVE"          # does not beat calibrated P0
    assert A.verdict(_c(4, 2, 6), None, False)[0] == "CONFIRMED POSITIVE"                     # 1.5B lever: no calibration ref
    assert A.verdict(_c(0.2, -1, 1.4), None, False)[0].startswith("CONFIRMED NULL")
    assert A.verdict(_c(1, -1, 3.5), None, False)[0] == "INCONCLUSIVE"
    assert A.verdict(_c(4, 2, 6, nc=-3), None, False)[0] == "INCONCLUSIVE"                    # protected-metric regression
    assert A.verdict(_c(0, -1, 1), None, True)[0].startswith("INCONCLUSIVE")                  # missing rows


def test_freeze_consistent():
    f = ROOT / "results/E1_freeze.json"
    if not f.exists():
        pytest.skip("E1 not frozen yet")
    fr = json.loads(f.read_text())
    for p, h in fr["files"].items():
        if (ROOT / p).exists():
            assert sha(ROOT / p) == h, p
