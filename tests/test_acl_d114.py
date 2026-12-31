"""D-114: the registered verdict rule, and that the human-review folder is never read."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))


def result(miss=(-12, -15, -9), flip=(75, 65, 85), fc=(-4, -6, -2), sel=(0, -1, 1), cue=(35, 30, 40), hidden=False):
    c = lambda t: {"diff_pp": t[0], "ci95": [t[1], t[2]], "p_boot": 0.0 if t[1] * t[2] > 0 else 0.4}  # noqa: E731
    p = lambda t: {"point": t[0], "ci95": [t[1], t[2]], "p_boot": 0.0 if t[1] > 0 else 0.4}  # noqa: E731
    return {"contrasts": {"S3-S4": {"core": {"miss": c(miss), "false_call": c(fc), "forced": c(sel)}}},
            "pairs": {"tool": {"contrasts": {"S3-S4": {"call_flip_relative_reduction_pct": p(flip)}}, "arms": {"S4": {"asymmetry": p(cue)}}}},
            "hidden_regression": {"S3-S0": {"hidden_regression": hidden}, "S4-S0": {"hidden_regression": True}}}


@pytest.mark.parametrize("kw,want", [
    ({}, "REPLICATED"),
    ({"miss": (-3, -5, -1)}, "PARTLY REPLICATED"),            # significant, but below 5 points
    ({"fc": (2, 0, 4)}, "PARTLY REPLICATED"),                 # the false-call bound crosses +3
    ({"sel": (-1, -3, 1)}, "PARTLY REPLICATED"),
    ({"hidden": True}, "PARTLY REPLICATED"),
    ({"miss": (-1, -4, 2), "flip": (10, -5, 25)}, "NOT REPLICATED"),
    ({"miss": (6, 3, 9), "flip": (-20, -40, -5)}, "NOT REPLICATED"),
    ({"cue": (6, 2, 10)}, "INCONCLUSIVE"),
])
def test_verdict_rule(kw, want):
    import d114_analyze as Q
    assert Q.registered(result(**kw))["verdict"] == want


def test_review_folder_is_not_hashed(monkeypatch):
    import d114_analyze as Q
    seen = []
    want = json.loads((ROOT / "results/D113_freeze.json").read_text())["files"]
    monkeypatch.setattr(Q, "sha", lambda p: (seen.append(p), want[p])[1])
    assert Q.check_d113() == len(seen) == len(want) - 2
    assert not any("/review/" in p for p in seen)
