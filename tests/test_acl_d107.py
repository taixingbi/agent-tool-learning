"""D-107 tests (kept out of tests/test_acl.py, which is hashed in the ACL-1 freeze)."""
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


def test_secondary_analysis_on_synthetic_predictions(tmp_path):
    """D-107: acl4_secondary.py runs end to end on synthetic rows (no real predictions), including the seed-43 rerun."""
    import acl4_secondary as S
    ev = [json.loads(l) for l in open(A1 / "eval.jsonl")]
    dv = [json.loads(l) for l in open(A1 / "dev.jsonl")]
    rng = random.Random(11)

    def fake(items, pt, pc_t, pc_n):
        out = []
        for e in items:
            call = rng.random() < (pc_t if e["label"] == "tool" else pc_n)
            if e["label"] == "tool":
                forced = e["gold"][0] if rng.random() < pt else next(c["tool_id"] for c in e["candidates"] if c["tool_id"] not in e["gold"])
                oc = ("correct_tool" if forced in e["gold"] else "wrong_tool") if call else "missed_call"
            else:
                forced, oc = None, ("unnecessary_call" if call else "correct_no_call")
            p = min(0.999, max(0.001, (0.8 if call else 0.2) + rng.uniform(-0.15, 0.15)))
            out.append({"id": e["id"], "label": e["label"], "outcome": oc, "p_call": p, "p_nc": 1 - p, "forced": forced})
        return out
    arms, a43 = {}, {}
    for famname in ("granite", "qwen"):
        for arm, q in (("M0", (0.6, 0.95, 0.85)), ("M3", (0.8, 0.95, 0.4)), ("M4", (0.84, 0.8, 0.2)), ("M3s43", (0.8, 0.95, 0.4)), ("M4s43", (0.84, 0.8, 0.2))):
            for split, its in (("eval", ev), ("dev", dv)):
                (tmp_path / f"{famname}_{arm}_{split}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in fake(its, *q)))
            d = {"joint": str(tmp_path / f"{famname}_{arm}_eval.jsonl"), "forced": None, "dev": str(tmp_path / f"{famname}_{arm}_dev.jsonl")}
            (a43 if "s43" in arm else arms)[f"{famname}:{arm}"] = d
    (tmp_path / "arms.json").write_text(json.dumps(arms))
    (tmp_path / "a43.json").write_text(json.dumps(a43))
    sys.argv = ["x", "--arms", str(tmp_path / "arms.json"), "--arms43", str(tmp_path / "a43.json"), "--out", str(tmp_path / "sec.json")]
    assert S.main() == 0
    r = json.loads((tmp_path / "sec.json").read_text())
    assert r["hard_negative"]["granite:M4-M3|missed_call|unseen_family"]["diff_pp"] > 5      # synthetic M4 misses more calls
    assert r["seed43"]["registered_rerun"]["P2"]["class"] == "supported"
    assert "K100|unseen_family" in r["by_k_track"]["qwen:M3"]
    assert r["threshold_transfer"]["granite:M3"]["tau_s1_dev"] is not None
