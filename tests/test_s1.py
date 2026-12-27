"""S1 (D-097) tests: confirm3 seal / guard, set disjointness, library application, rule checks, aggregates without
request text, and the registered analysis on mock predictions (CPU only; no network)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
import s1_common as S  # noqa: E402

HAVE = (S.S1 / "sealed/confirm3.jsonl").exists()


def walk(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k, v
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


@pytest.mark.skipif(not HAVE, reason="S1 data not built (gitignored)")
def test_confirm3_guard_refuses_without_approval():
    env = {k: v for k, v in os.environ.items() if k != "PT_S1_CONFIRM3_APPROVED"}
    r = subprocess.run([sys.executable, "paper1-post-training/eval/pt_eval.py", "--items", "data/processed/pt/s1/sealed/confirm3.jsonl",
                        "--cond", "R_name", "--models", "x", "--out-dir", "/tmp/never", "--tag", "t"], cwd=ROOT, env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "refusing to evaluate the sealed confirm3" in (r.stderr + r.stdout)


@pytest.mark.skipif(not HAVE, reason="S1 data not built (gitignored)")
def test_sets_disjoint_and_manifest_hashes():
    man = json.load(open(ROOT / "data/manifests/derived/pt_s1.json"))
    for k, f in man["files"].items():
        assert S.sha(ROOT / f["file"]) == f["sha256"], k
    assert all(v["pid_overlap"] == 0 and v["text_overlap"] == 0 for v in man["disjointness"].values())
    c3 = S.rows(S.S1 / "sealed/confirm3.jsonl")
    assert sum(e["label"] == "tool" for e in c3) == sum(e["label"] == "no_call" for e in c3)
    assert all(e["provenance"]["nocall_kind"] in ("dataset_irrelevant", "env_no_tool") for e in c3 if e["label"] == "no_call")
    utrb_p = {e["provenance"]["pid"] for e in S.utrb_items()}
    for f in ("sealed/confirm3.jsonl", "s1_opt.jsonl", "s1_val.jsonl"):
        assert not ({e["provenance"]["pid"] for e in S.rows(S.S1 / f)} & utrb_p), f


@pytest.mark.skipif(not HAVE, reason="S1 data not built (gitignored)")
def test_audit_zero_hits():
    a = json.load(open(ROOT / "results/S1A_confirm3_audit.json"))
    for g, v in a["by_group"].items():
        assert all(n == 0 for n in v["confirm3_requests_hit"].values()), g


def test_apply_library_changes_only_descriptions():
    items = [{"id": "a", "candidates": [{"tool_id": "t1", "name": "x", "description": "old"}, {"tool_id": "t2", "name": "y", "description": "keep"}],
              "gold": ["t1"], "label": "tool", "k": 2, "request": "r", "track": "t", "split": "eval"}]
    lib = {"library": "Lt", "entries": [{"name": "x", "description_orig": "old", "description": "new text", "status": "modified"},
                                        {"name": "y", "description_orig": "keep", "description": "zzz", "status": "reverted_judge"}]}
    out = S.apply_library(items, lib)
    assert out[0]["candidates"][0]["description"] == "new text" and out[0]["candidates"][1]["description"] == "keep"
    assert out[0]["skill_modified_ids"] == ["t1"] and items[0]["candidates"][0]["description"] == "old"
    assert [c["tool_id"] for c in out[0]["candidates"]] == ["t1", "t2"]


def test_library_text_cap_enforced():
    with pytest.raises(AssertionError):
        S.library_map({"entries": [{"name": "x", "description_orig": "o", "description": "a" * 401, "status": "modified"}]})


def test_r_name_renders_400_chars():
    sys.path.insert(0, str(ROOT / "paper1-tool-routing"))
    import inspect
    from routing import conditions as C
    assert "[:400]" in inspect.getsource(C._routing_user)


def test_rule_checks():
    import s1c_kimi as K
    j = {"name": "t3ma", "description_orig": "Fetches the T3MA for a given instrument.", "schema": '{"interval": {"description": "e.g. 1h"}}',
         "fn": [{"request": "what is the t3ma for eth btc using a 1h interval and period 14", "other": "x", "other_desc": None}], "fp": []}
    assert K.rule_check("Fetches the Triple Exponential Moving Average for an instrument at a chosen interval.", j) == []
    probs = K.rule_check("Use for the t3ma for eth btc using a 1h interval, period 14.", j)
    assert any("14" in p for p in probs) and any("copies wording" in p for p in probs)
    assert K.rule_check("x" * 401, j)


def test_aggregates_have_no_request_text():
    for f in ("results/S1A_confirm3_audit.json", "data/manifests/derived/pt_s1.json", "paper1-post-training/skills/libraries/selection.json",
              "results/S1_analysis.json", "results/S1B_freeze.json", "results/S1_bedrock_ledger.json"):
        p = ROOT / f
        if not p.exists():
            continue
        for k, v in walk(json.load(open(p))):
            assert k not in ("request", "user", "system", "fn", "fp"), (f, k)
            if isinstance(v, str):
                assert len(v) < 400 or v.startswith(("data/", "results/", "paper1")) or k in ("method", "definition", "status", "price_source"), (f, k)


A_PATH = ROOT / "results/S1_analysis.json"


@pytest.mark.skipif(not A_PATH.exists(), reason="S1 analysis not run")
def test_s1_analysis_complete_and_registered_decision():
    a = json.load(open(A_PATH))
    assert a["missing_cells"] == [] and len(a["metrics"]) == 8
    assert all(a["metrics"][c]["all"]["joint"]["n"] == 2840 for c in a["metrics"])
    c4, c3 = a["contrasts"]["C4_PRIMARY_error_vs_orig_base"], a["contrasts"]["C3_error_vs_generic_base"]
    nogo = c4["ci95_pp"][1] < 3.0 and c3["ci95_pp"][0] <= 0
    assert a["screening_pass"] is False and nogo   # the registered NO-GO condition (S1B section 6)


@pytest.mark.skipif(not (ROOT / "results/S1B_freeze.json").exists(), reason="no freeze")
def test_s1_frozen_files_unchanged_and_budget():
    fr = json.load(open(ROOT / "results/S1B_freeze.json"))
    later = {"paper1-post-training/eval/pt_eval.py": "2aa3de3"}   # extended additively by S2 (D-099, --system-file); check the S1-frozen copy in git
    for f, h in fr["files"].items():
        if f in later:
            import hashlib
            blob = subprocess.run(["git", "show", f"{later[f]}:{f}"], cwd=ROOT, capture_output=True).stdout
            assert hashlib.sha256(blob).hexdigest() == h, f
        elif (ROOT / f).exists():
            assert S.sha(ROOT / f) == h, f
    led = json.load(open(ROOT / "results/S1_bedrock_ledger.json"))
    assert sum(r["cost_usd"] for r in led["runs"]) <= 30.0


@pytest.mark.skipif(not (S.LIBDIR / "L3.json").exists(), reason="no libraries")
def test_libraries_change_only_descriptions_within_cap():
    sel = {(t["name"], t["description_orig"]) for t in json.load(open(S.LIBDIR / "selection.json"))["selected_tools"]}
    for lib in ("L1", "L2", "L3"):
        L = json.load(open(S.LIBDIR / f"{lib}.json"))
        assert {(e["name"], e["description_orig"]) for e in L["entries"]} == sel
        for e in L["entries"]:
            assert len(e["description"]) <= S.DESC_CAP
            if e["status"] != "modified":
                assert e["description"] == e["description_orig"]
