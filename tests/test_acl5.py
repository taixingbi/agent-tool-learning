"""D-108 (ACL Tier 2): synthetic tests of the registered external-benchmark analysis (no model output)."""
import itertools
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
import acl5_analyze as A  # noqa: E402


def brute_auroc(score, pos):
    P = [s for s, p in zip(score, pos) if p]
    N = [s for s, p in zip(score, pos) if not p]
    return sum((a > b) + 0.5 * (a == b) for a, b in itertools.product(P, N)) / (len(P) * len(N))


def test_wauroc_matches_brute_force_with_ties_and_weights():
    rng = np.random.default_rng(0)
    score = rng.integers(0, 6, 40).astype(float)
    pos = rng.random(40) < 0.5
    pt, _ = A.wauroc(score, pos, np.ones((1, 40)))
    assert abs(pt - brute_auroc(score, pos)) < 1e-12
    w = rng.integers(0, 3, 40).astype(float)
    w[0] = w[1] = 1
    rep_s = np.repeat(score, w.astype(int))
    rep_p = np.repeat(pos, w.astype(int))
    _, bs = A.wauroc(score, pos, w[None, :])
    assert abs(bs[0] - brute_auroc(rep_s, rep_p)) < 1e-12


def test_boot_is_deterministic_and_clustered():
    ids = [f"i{k}" for k in range(30)]
    cl = lambda i: int(i[1:]) // 3  # noqa: E731
    a, b = A.Boot(ids, cl, 5), A.Boot(ids, cl, 5)
    assert (a.W == b.W).all() and a.K == 10
    # items of one cluster always share a weight
    assert all((a.W[:, 3 * c] == a.W[:, 3 * c + 1]).all() for c in range(10))
    x = {i: 1.0 for i in ids}
    y = {i: 0.0 for i in ids}
    pt, bs = a.mean_diff(x, y)
    assert pt == 1.0 and np.allclose(bs, 1.0)


def _prim(cls):
    P = {}
    for pid, h, f, x, y, kd, b, sl in A.PRIMARY:
        P[pid] = {"class": cls.get(pid, "supported"), "spec": {"bench": b}}
    return P


def test_decide_rules():
    S = {}
    for fam in ("granite", "qwen"):
        for b in A.BENCH:
            S[f"{fam}:E3-E1b|{b}|joint|decision"] = {"diff": 5.0, "ci95": [1.0, 9.0]}
            for x in ("E2", "E3"):
                S[f"{fam}:{x}-E0|{b}|joint|decision"] = {"diff": 1.0, "ci95": [-1.0, 3.0]}
    for pid, *_ in A.PRIMARY:
        for s in ("strict_unseen_tool", "history_clean"):
            S[f"{pid}|subset={s}"] = {"ci95": [0.5, 2.0]}
    d = A.decide({"primary": _prim({}), "secondary": S})
    assert d["H1"] == d["H2"] == d["H3"] == d["H4"] == d["H5"] == "supported" and d["decision_tier3"] == "GO"
    # Granite tool discrimination fails on MetaTool -> H1 partial, CONDITIONAL GO
    d = A.decide({"primary": _prim({"T1g_mt": "inconclusive"}), "secondary": S})
    assert d["H1_g"] == "partially supported" and d["H1"] == "partially supported" and d["decision_tier3"] == "CONDITIONAL GO"
    # no tool-discrimination gain anywhere -> NO-GO
    nope = {p: "not supported (upper bound below +3 pp)" for p in ("T1g_bfcl", "T1q_bfcl", "T1g_mt", "T1q_mt")}
    assert A.decide({"primary": _prim(nope), "secondary": S})["decision_tier3"] == "NO-GO"
    # three material regressions -> H5 not supported -> NO-GO
    S2 = dict(S)
    for b in A.BENCH:
        S2[f"granite:E3-E0|{b}|joint|decision"] = {"diff": -4.0, "ci95": [-7.0, -1.0]}
    d = A.decide({"primary": _prim({}), "secondary": S2})
    assert d["H5"] == "not supported" and d["decision_tier3"] == "NO-GO"


def test_decide_regression_blocks_go():
    S = {}
    for fam in ("granite", "qwen"):
        for b in A.BENCH:
            S[f"{fam}:E3-E1b|{b}|joint|decision"] = {"diff": 5.0, "ci95": [1.0, 9.0]}
            for x in ("E2", "E3"):
                S[f"{fam}:{x}-E0|{b}|joint|decision"] = {"diff": 1.0, "ci95": [-1.0, 3.0]}
    for pid, *_ in A.PRIMARY:
        for s in ("strict_unseen_tool", "history_clean"):
            S[f"{pid}|subset={s}"] = {"ci95": [0.5, 2.0]}
    S["qwen:E3-E0|w2c|joint|decision"] = {"diff": -4.0, "ci95": [-7.0, -1.0]}
    d = A.decide({"primary": _prim({}), "secondary": S})
    assert d["H5"] == "partially supported" and d["decision_tier3"] == "CONDITIONAL GO"


def test_freeze_matches_files():
    import hashlib
    import json
    import pytest
    fr = ROOT / "results/ACL5_freeze.json"
    if not fr.exists():
        pytest.skip("freeze not written")
    rec = json.loads(fr.read_text())
    for f, h in rec["files"].items():
        if f == "tests/test_acl5.py":
            continue
        p = ROOT / f
        if not p.exists():   # gitignored data on a fresh clone
            continue
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h, f
