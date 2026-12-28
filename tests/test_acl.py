"""Paper 1 ACL extension (D-106): split invariants, leakage gates and the registered analysis on SYNTHETIC predictions."""
import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
A1 = ROOT / "data/processed/pt/acl1"
MAN = ROOT / "data/manifests/derived/pt_acl1.json"
LEAK = ROOT / "results/ACL3_leakage_audit.json"


def test_manifest_sizes_and_rules():
    m = json.loads(MAN.read_text())
    f = m["files"]
    assert f["train_hn.jsonl"]["requests"] == f["train_std.jsonl"]["requests"] == 4000
    assert f["eval.jsonl"]["requests"] == 576 and f["eval.jsonl"]["n"] == 2880
    assert f["dev.jsonl"]["by_track_label"] == {"nocall:no_call": 240, "seen_tool:tool": 240}      # dev: no held-out tool
    assert set(f["eval.jsonl"]["k"]) == {"5", "10", "20", "50", "100"}
    assert m["rules"]["buffer_cos"] == 0.80 and m["rules"]["unseen_alias_cos"] == 0.88
    assert m["built_before_any_model_output"] is True


def test_leakage_gates_pass():
    a = json.loads(LEAK.read_text())["part_A_new_split"]
    assert all(a["pass"].values()), a["pass"]
    for t in ("unseen_tool", "unseen_family"):
        assert a[t]["name"] == a[t]["alias"] == a[t]["desc"] == a[t]["name_tok"] == 0
    assert a["unseen_family"]["near"] == 0
    assert a["request_overlap_eval_vs_train_and_dev"]["eval_requests_with_any_hit"] == 0


def test_freeze_matches_files():
    fr = ROOT / "results/ACL1_freeze.json"
    if not fr.exists():
        pytest.skip("freeze not written")
    import hashlib
    d = json.loads(fr.read_text())
    for rel, h in d["files"].items():
        p = ROOT / rel
        if not p.exists():
            assert rel.startswith("data/processed/"), rel        # gitignored data may be absent on a fresh clone
            continue
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h, rel


@pytest.mark.skipif(not (A1 / "eval.jsonl").exists(), reason="ACL-1 data not built (gitignored)")
def test_registered_analysis_on_synthetic_predictions(tmp_path):
    import acl2_analyze as AA
    ev = [json.loads(l) for l in open(A1 / "eval.jsonl")]
    dv = [json.loads(l) for l in open(A1 / "dev.jsonl")]
    rng = random.Random(7)

    def fake(items, p_tool_correct, p_call_tool, p_call_nc):
        out = []
        for e in items:
            if e["label"] == "tool":
                forced = e["gold"][0] if rng.random() < p_tool_correct else next(c["tool_id"] for c in e["candidates"] if c["tool_id"] not in e["gold"])
                call = rng.random() < p_call_tool
                oc = ("correct_tool" if forced in e["gold"] else "wrong_tool") if call else "missed_call"
            else:
                forced, call = None, rng.random() < p_call_nc
                oc = "unnecessary_call" if call else "correct_no_call"
            pc = min(0.999, max(0.001, (0.8 if call else 0.2) + rng.uniform(-0.15, 0.15)))
            out.append({"id": e["id"], "label": e["label"], "outcome": oc, "p_call": pc, "p_nc": 1 - pc, "forced": forced})
        return out
    arms = {}
    for famname in ("granite", "qwen"):
        for arm, q in (("M0", (0.60, 0.95, 0.85)), ("M2", (0.60, 0.80, 0.60)), ("M3", (0.80, 0.95, 0.40)), ("M4", (0.84, 0.85, 0.20))):
            for split, its in (("eval", ev), ("dev", dv)):
                p = tmp_path / f"{famname}_{arm}_{split}.jsonl"
                p.write_text("".join(json.dumps(r) + "\n" for r in fake(its, *q)))
            arms[f"{famname}:{arm}"] = {"joint": str(tmp_path / f"{famname}_{arm}_eval.jsonl"), "forced": None,
                                        "dev": str(tmp_path / f"{famname}_{arm}_dev.jsonl")}
    res = AA.analyze(arms, A1 / "eval.jsonl", tmp_path / "out.json")
    assert "granite:M1" in res["arms"]                                   # derived from M0 + dev threshold
    p2 = res["primary"]["P2"]
    assert p2["result"]["diff_pp"] > 10 and p2["class"] == "supported"   # synthetic M3 discriminates +20 pp
    assert res["primary"]["P1"]["result"]["clusters"] == 576
    assert all(v["p_holm"] >= v["result"]["p_two_sided"] for v in res["primary"].values() if v["result"])
    lv = res["levels"]["granite:M0"]["all"]
    assert 0 <= lv["call_auroc"] <= 1 and lv["items"] == 2880
    assert res["family_level"]["granite:M3-M0|forced"]["eligible_families"] == 8


def test_holm_and_classify():
    import acl2_analyze as AA
    assert AA.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
    assert AA.classify({"diff_pp": 5.0, "ci95": [2.0, 8.0]}, 0.01) == "supported"
    assert AA.classify({"diff_pp": 1.0, "ci95": [-1.0, 2.5]}, 0.5).startswith("not supported")
    assert AA.classify({"diff_pp": 2.0, "ci95": [-1.0, 5.0]}, 0.5) == "inconclusive"
