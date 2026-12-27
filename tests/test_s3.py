"""S3 (D-100): frozen prompts, registered outcome mapping, run-script scope, freeze integrity."""
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
PR = ROOT / "paper1-post-training/skills/prompts"
FROZEN = {"P0": "54d6a648", "P1": "ff2227ae", "P2": "7ca8f325", "P3": "9042d64a", "P4": "ff2227ae", "P4flat": "179f5281"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_prompts_are_the_frozen_s2_files():
    for a, pre in FROZEN.items():
        assert sha(PR / f"{a}.txt").startswith(pre), a
    assert (PR / "P1.txt").read_bytes() == (PR / "P4.txt").read_bytes()
    add = json.load(open(ROOT / "results/S2B_freeze_addendum.json"))["prompts"]
    for a in ("P0", "P1", "P2"):
        assert sha(PR / f"{a}.txt") == add[a]


def _c(d, lo, hi, ct_lo=0.0, fc=0.0, inv=0.0, mc=0.0, p=0.001):
    return {"diff_pp": d, "ci95_pp": [lo, hi], "p_holm": p, "correct_tool": {"ci95_pp": [ct_lo, 1]}, "forced_choice": {"diff_pp": fc},
            "invalid": {"diff_pp": inv}, "missed_call": {"diff_pp": mc}}


def test_decide_mapping():
    import s3_analyze as A
    pos = {"diff_pp": 1, "ci95_pp": [0.5, 2]}
    neg = {"diff_pp": -1, "ci95_pp": [-2, 0.5]}
    assert A.decide(_c(4, 2, 6), pos, pos, pos, None)[1] == "A"
    assert A.decide(_c(4, 2, 6, ct_lo=-3), pos, pos, pos, None)[1] == "INCONCLUSIVE"    # tolerance fails, MME not excluded
    assert A.decide(_c(-1, -2.5, 0.5), neg, pos, neg, None)[1] == "B"
    assert A.decide(_c(-1, -2.5, 0.5), neg, neg, neg, None)[1] == "C"
    assert A.decide(_c(1, -0.5, 3.5), neg, neg, neg, None)[1] == "INCONCLUSIVE"
    assert A.decide(_c(4, 2, 6), pos, pos, neg, {"ci95": [-0.01, 0.02]})[1] != "A"      # propensity only


def test_run_script_scope():
    s = "\n".join(l for l in (ROOT / "scripts/s3_run.sh").read_text().splitlines() if not l.lstrip().startswith("#"))
    assert "gpu-node-2" not in s and "HOST=gpu-node-1" in s
    assert "127.0.0.1:8000" in s and "8100" not in s                        # the shared service only; no window server
    for bad in ("/pt/n8/", "/pt/s1/sealed", "confirm", "window_open", "systemctl", "kill -9", "vllm serve", "bedrock", "aws "):
        assert bad not in s.lower(), bad
    assert "W=8" in s
    used = set(re.findall(r"\$P/(\w+)\.txt", s))
    assert used == {"P1", "P2", "P3", "P4", "P4flat"}


def test_latency_subsample_deterministic():
    import s1_common as S
    import s3_latency as L
    its = [json.loads(l) for l in open(ROOT / "data/processed/pt/s1/items/utrb_L0.jsonl")]
    a, b = L.subsample(its), L.subsample(its)
    assert [e["id"] for e in a] == [e["id"] for e in b]
    pids = {e["provenance"]["pid"] for e in a}
    assert 30 <= len(pids) <= 90 and len(a) == 5 * len(pids)
    assert {e["id"] for e in a} <= {e["id"] for e in S.utrb_items()}


@pytest.mark.skipif(not (ROOT / "results/S3_freeze.json").exists(), reason="S3 not frozen")
def test_frozen_files_unchanged():
    fr = json.load(open(ROOT / "results/S3_freeze.json"))
    for f, h in fr["files"].items():
        assert sha(ROOT / f) == h, f
    assert all(v["seal_verified"] for v in fr["reused_s2_rows"].values())


@pytest.mark.skipif(not (ROOT / "results/S3_analysis.json").exists(), reason="S3 not analysed")
def test_registered_outcome_consistent():
    import s3_analyze as A
    an = json.load(open(ROOT / "results/S3_analysis.json"))
    c = an["contrasts"]
    mc = an["matched_call_rate_q7"].get("P4", {}).get("arm_minus_P0_matched")
    crit, out = A.decide(c["C1_PRIMARY_P4_vs_P0_q7"], c["C5_P4_vs_P2_q7"], c["I1_P4mP0_q7_vs_base"], mc, an["auroc_diff_vs_P0_q7"].get("P4"))
    assert out == an["registered_outcome"] and crit == an["criteria"]
    assert not an["missing_cells"]
    assert all(v["seal_verified"] for v in an["row_files"].values())
