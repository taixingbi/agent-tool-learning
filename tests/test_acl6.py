"""ACL Tier 3 (D-109): decision-label, validator and freeze tests."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
np = pytest.importorskip("numpy")
import acl6_analyze as A  # noqa: E402


@pytest.mark.parametrize("diff,ci", [(-4.0, (-6.0, -2.0)), (-0.5, (-0.9, -0.1)), (-10.0, (-15.0, -5.0))])
def test_significant_negative_is_never_supported(diff, ci):
    c = A.classify(diff, ci, 0.001, +1, 3.0)
    assert c == "not supported (significant, opposite direction)"
    assert "supported" != c and not c.startswith("supported") and not c.startswith("significant")


def test_classes_positive():
    assert A.classify(4.0, (2.0, 6.0), 0.01, +1, 3.0) == "supported"
    assert A.classify(1.5, (0.5, 2.5), 0.01, +1, 3.0) == "significant, below the minimum meaningful effect"
    assert A.classify(0.5, (-1.0, 2.0), 0.4, +1, 3.0).startswith("not supported (upper bound")
    assert A.classify(2.0, (-1.0, 5.0), 0.2, +1, 3.0) == "inconclusive"
    assert A.classify(None, None, None, +1, 3.0) == "not run"


def test_two_sided_classes():
    assert A.classify(-4.0, (-6.0, -2.0), 0.01, 0, 3.0) == "supported"
    assert A.classify(-1.0, (-1.8, -0.2), 0.01, 0, 3.0).startswith("significant")


def test_holm_monotone():
    adj = A.holm([0.01, 0.04, 0.03, 0.5])
    assert adj[0] == pytest.approx(0.04) and adj[3] == pytest.approx(0.5)
    assert adj[2] == pytest.approx(0.09) and adj[1] == pytest.approx(0.09)


def test_prevalence_reweighting_formula():
    class D:  # minimal design
        tool = np.array([True, True, False, False])
        W = np.ones((3, 4), np.float32)
        n = 4
    v = {"ct": np.array([1.0, 0.0, 0, 0]), "ok": np.array([1.0, 0.0, 1.0, 1.0])}
    for p in A.PREV:
        pt, _ = A.metric(D, v, f"joint@{p}")
        assert pt == pytest.approx((1 - p) * 0.5 + p * 1.0)


def test_validator_catches_e2_defect_and_passes_p0():
    if not (ROOT / ".venv-gepa").exists():
        pytest.skip("GEPA environment not present")
    r = subprocess.run([str(ROOT / ".venv-gepa/bin/python"), str(ROOT / "paper1-post-training/acl/acl6_gepa.py"), "check"],
                       capture_output=True, text=True, env={"HF_HUB_OFFLINE": "1", "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr[-800:]
    assert json.loads(r.stdout[r.stdout.index("{"):])["e2_defect_caught"]


def test_reflection_paragraph_has_no_append_phrase():
    src = (ROOT / "paper1-post-training/acl/acl6_gepa.py").read_text()
    para = src[src.index("ACL6_PARAGRAPH = ("):src.index("assert \"appended\"")]
    assert "appended" not in para and "final sentence" not in para


def test_acl6_freeze_hashes():
    f = ROOT / "results/ACL6_freeze.json"
    if not f.exists():
        pytest.skip("protocol not frozen yet")
    import hashlib
    d = json.loads(f.read_text())
    missing = [p for p in d["files"] if not (ROOT / p).exists()]
    if any(p.startswith("data/") for p in missing):
        pytest.skip("gitignored data not present")
    bad = [p for p, h in d["files"].items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    assert not bad, bad
