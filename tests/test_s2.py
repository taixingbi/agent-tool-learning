"""S2 (D-098) preparation tests: P0 identity, frozen catalogue, layout control (CPU)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
import s2_prompt as P  # noqa: E402

EX = {"id": "x", "request": "What is the weather in Paris?", "candidates": [
    {"tool_id": "t_a", "name": "get_weather", "description": "Current weather for a city."},
    {"tool_id": "t_b", "name": "get_news", "description": "Latest news headlines."}], "gold": ["t_a"], "label": "tool", "k": 2}
SKILL = {"preamble": "You route user requests to tools.", "modules": [
    {"id": "necessity", "title": "Is a tool needed?", "text": "Call a tool only if one listed tool can perform the request."},
    {"id": "similar", "title": "Similar tools", "text": "Prefer the tool whose description matches the requested action and object."}]}


@pytest.fixture(scope="module")
def tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(str(ROOT / "data/raw/qwen25_1p5b_tokenizer"))


def test_p0_identical_to_r_name(tok):
    from routing import conditions as C
    assert P.render_s2(tok, EX, P.P0) == C.render(tok, EX, "R_name")


def test_only_system_message_changes(tok):
    a, b = P.render_s2(tok, EX, P.P0), P.render_s2(tok, EX, P.assemble(SKILL))
    um = P.user_message(EX)
    assert um in a and um in b and a != b
    assert "Current weather for a city." in b and "get_news: Latest news headlines." in b


def test_layouts_same_content_different_organization():
    m, f = P.assemble(SKILL, "modular"), P.assemble(SKILL, "flat")
    assert m != f
    for mod in SKILL["modules"]:
        assert mod["text"] in m and mod["text"] in f
    assert m.endswith(P.FORMAT_RULE) and f.endswith(P.FORMAT_RULE)


def test_catalogue_hash_detects_description_change():
    h = P.catalogue_hash(EX)
    ex2 = json.loads(json.dumps(EX))
    ex2["candidates"][0]["description"] += " "
    assert P.catalogue_hash(ex2) != h


def test_catalogue_manifest_matches_current_data():
    p = ROOT / "results/S2_catalogue_hashes.json"
    if not p.exists() or not (ROOT / "data/processed/pt/n2/eval.jsonl").exists():
        pytest.skip("data not present")
    import s1_common as S
    m = json.load(open(p))
    assert P.set_hash(S.utrb_items()) == m["sets"]["utrb_v1"]["catalogue_set_sha256"]


def test_s2_content_checks():
    import s2_gen as G
    assert any("tokens" in p for p in G.check(P.P0))
    probs = G.check('Use "get_weather" for 3 cities and think step by step.')
    assert any("tool name" in p for p in probs) and any("digit" in p for p in probs) and any("reasoning" in p for p in probs)
    assert not any("reasoning" in p for p in G.check("Do not answer the request, explain, or add arguments."))


def test_s2_sets_disjoint():
    p = ROOT / "data/manifests/derived/pt_s2.json"
    if not p.exists():
        pytest.skip("S2 data not built")
    m = json.load(open(p))
    assert all(v == 0 for v in m["checks_zero"].values())


def test_s2_registered_decision():
    p = ROOT / "results/S2_analysis.json"
    if not p.exists():
        pytest.skip("no S2 analysis")
    a = json.load(open(p))
    assert a["missing_cells"] == []
    c1 = a["contrasts"]["C1_PRIMARY_P4_vs_P0_base"]
    assert a["registered_decision"] == "NO-GO" and c1["ci95_pp"][1] < 3.0
    led = json.load(open(ROOT / "results/S2_bedrock_ledger.json"))
    assert led["total_usd"] <= 25.0
