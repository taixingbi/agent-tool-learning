"""D-110: classification and decision rules of the registered analysis."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
pytest.importorskip("numpy")
import d110_analyze as D  # noqa: E402


def test_h3_end_classes():
    assert D.classify(2.0, (0.5, 3.5), 0.01, +1, 0.0) == "supported"
    assert D.classify(-2.0, (-3.5, -0.5), 0.01, +1, 0.0).startswith("not supported (significant, opposite")
    assert D.classify(1.0, (-0.5, 2.5), 0.3, +1, 0.0) == "inconclusive"


def test_negative_never_supported_threshold_contrasts():
    assert not D.classify(-4.0, (-6.0, -2.0), 0.001, +1, 3.0).startswith("supported")


def test_finding_rules():
    prim = {}
    for s in ("q", "g", "o"):
        prim[f"apibank.{s}.H1_bal"] = {"class": "supported"}
        prim[f"apibank.{s}.H2_miss"] = {"class": "supported" if s != "o" else "inconclusive"}
        prim[f"apibank.{s}.H3_p01"] = {"class": "supported"}
        prim[f"apibank.{s}.H3_p09"] = {"class": "supported" if s == "q" else "not supported (significant, opposite direction)"}
    f = D.decide(prim)
    assert f["apibank.H1"]["class"] == "supported"
    assert f["apibank.H2"]["class"] == "partially supported"
    assert f["apibank.H3"]["class"] == "partially supported"
    assert f["acl7.H1"]["class"] == "inconclusive"     # nothing run


def test_24_primaries():
    assert len(D.primaries()) == 24
