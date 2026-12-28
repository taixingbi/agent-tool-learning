"""F1 / F2 (D-105): decision-rule logic, freeze integrity, and consistency of the committed sensitivity results with the
registered E1 analysis (CPU; no data needed except for the committed result JSONs)."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "paper1-post-training/skills"), str(ROOT / "paper1-post-training/eval"), str(ROOT / "paper1-tool-routing")]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_holds_rules():
    import f2_sensitivity as F
    assert F.holds("input", [-1.0, 2.99]) and not F.holds("input", [-1.0, 3.0])
    assert F.holds("post", [3.01, 20]) and not F.holds("post", [3.0, 20])
    assert F.holds("cross", [0.01, 4]) and not F.holds("cross", [0.0, 4])
    assert F.holds("desc", [1, 2]) is None


def test_freeze_written_before_output_and_unchanged():
    fr = json.loads((ROOT / "results/F2_freeze.json").read_text())
    assert fr["output_exists_at_freeze"] is False
    amended = {a["file"]: a["new_sha256"] for a in fr.get("amendments", [])}
    assert all(a["output_existed_before_amendment"] is False for a in fr.get("amendments", []))
    for f, h in fr["files"].items():
        if (ROOT / f).exists():
            assert sha(ROOT / f) == amended.get(f, h), f


def test_full_subset_reproduces_registered_e1():
    e1 = json.loads((ROOT / "results/E1_analysis.json").read_text())["contrasts"]
    f2 = json.loads((ROOT / "results/F2_sensitivity.json").read_text())["contrasts"]["confirm3"]
    for cid, (k1) in {"C1": "C1_7B_Q2_vs_P0", "C2": "C2_7B_P3T_vs_P0", "C3": "C3_7B_P0Cal_vs_P0", "C4": "C4_7B_QC2_vs_P0",
                      "C5": "C5_B_L3_vs_B_P0", "C6": "C6_B_P3_vs_B_P0", "C7": "C7_SFT_vs_B_P0", "C8": "C8_SFT_vs_B_L3",
                      "C9": "C9_SFT_vs_7B_P0"}.items():
        j = f2[cid]["subsets"]["S0_full"]["joint"]
        assert j["diff_pp"] == e1[k1]["diff_pp"] and j["ci95_pp"] == e1[k1]["ci95_pp"], cid


def test_subset_sizes_and_feasibility_rule():
    f2 = json.loads((ROOT / "results/F2_sensitivity.json").read_text())
    sz = f2["subset_sizes"]["confirm3"]
    assert sz["S0_full"] == {"items": 2200, "requests": 440, "tool_requests": 220, "nocall_requests": 220}
    for k, v in f2["contrasts"]["confirm3"]["C7"]["subsets"].items():
        assert v["feasible_joint"] == (sz[k]["tool_requests"] >= 20 and sz[k]["nocall_requests"] >= 20), k


def test_audit_structural_checks_pass():
    a = json.loads((ROOT / "results/F1_data_quality_audit.json").read_text())
    for name, s in a["sets"].items():
        it = s["structural_items"]
        assert it["label_valid"] == it["items"] == it["k_equals_n_candidates"] == it["tool_ids_unique_in_item"], name
        assert it["tool_gold_in_candidates"] == it["tool_single_gold"] == it["tool_items"], name
        assert it["nocall_gold_is_NO_CALL"] == it["nocall_items"], name
        rq = s["structural_requests"]
        assert rq["requests"] == rq["requests_with_all_5_K"] == rq["label_constant_across_K"], name
        for f, p in s["predictions"].items():
            assert p["unique"] and p["sha_matches_SEALED"] and p["skipped"] == 0, (name, f)
    assert a["hashes"]["confirm3"]["match"] and a["hashes"]["confirm2"]["match"]
