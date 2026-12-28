"""E2 (D-103): GEPA integration -- frozen interface, content checks, reflection template, splits, decision mapping, freezes.
Runs under the project .venv; the gepa package itself is only needed by the GEPA-specific tests (skipped without it)."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "paper1-post-training/skills"), str(ROOT / "paper1-post-training/eval"), str(ROOT / "paper1-tool-routing")]
DATA = (ROOT / "data/processed/pt/s2/V2g.jsonl").exists()
GEPA_SITE = ROOT / ".venv-gepa/lib/python3.11/site-packages"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_seed_renders_p0_and_protocol_once():
    import e2_common as E
    import s4_common as K
    assert E.system_text({E.COMPONENT: E.SEED_COMPONENT}) == K.P0
    dup = E.system_text({E.COMPONENT: E.SEED_COMPONENT + " " + E.PROTOCOL})      # GEPA copying the protocol sentence
    assert dup == K.P0 and dup.count(E.PROTOCOL) == 1


@pytest.mark.skipif(not DATA, reason="local data not present")
def test_content_checks():
    import e2_common as E
    ok = E.system_text({E.COMPONENT: E.SEED_COMPONENT})
    assert E.check(ok) == []
    assert any("tool name" in p for p in E.check("Pick album_metadata for albums. " + ok))
    assert any("digit" in p for p in E.check("Use at most 3 tools. " + ok))
    assert any("quoted" in p for p in E.check('Prefer "the weather" tools. ' + ok))
    assert not any("quoted" in p for p in E.check('Never append text such as "this is the final answer" to it. ' + ok))
    assert any("duplicated" in p for p in E.check("Read the request carefully now. Read the request carefully now. " + ok))
    assert any("tokens" in p for p in E.check(E.PROTOCOL))
    E.SHOWN.add({"locationsuggestions", "risk"})
    assert any("shown" in p for p in E.check("Never use locationsuggestions. " + ok))
    assert not any("shown" in p for p in E.check("Consider the risk of a wrong call. " + ok))   # short plain names are not banned


def test_feedback_shows_only_relevant_tools():
    import e2_common as E
    ex = {"id": "x", "label": "tool", "k": 100, "gold": ["t1"], "request": "r",
          "candidates": [{"tool_id": "t1", "name": "a_b", "description": "d1"}, {"tool_id": "t2", "name": "c_d", "description": "d2"},
                         {"tool_id": "t3", "name": "e_f", "description": "d3"}]}
    rec, shown = E.feedback(ex, {"pred": "t2", "outcome": "wrong_tool"})
    assert shown == {"a_b", "c_d"} and "e_f" not in json.dumps(rec)
    assert rec["Feedback"].startswith("Incorrect.") and rec["Generated Outputs"] == "c_d"
    rec, shown = E.feedback(dict(ex, label="no_call", gold=[]), {"pred": "NO_CALL", "outcome": "correct_no_call"})
    assert shown == set() and rec["Feedback"].startswith("Correct.")


@pytest.mark.skipif(not GEPA_SITE.exists(), reason="isolated GEPA env not present")
def test_reflection_template_differs_only_in_one_paragraph():
    sys.path.insert(0, str(GEPA_SITE))
    try:
        import e2_common as E
        from gepa.strategies.instruction_proposal import InstructionProposalSignature as IPS
        t, d = E.reflection_template(), IPS.default_prompt_template
        assert t.replace(E.E2_PARAGRAPH, E.DEFAULT_PARAGRAPH) == d
        assert "<curr_param>" in t and "<side_info>" in t
    finally:
        sys.path.remove(str(GEPA_SITE))


@pytest.mark.skipif(not DATA, reason="local data not present")
def test_v2g_split_disjoint_and_deterministic():
    import e2_common as E
    a, b = E.split_v2g()
    a2, _ = E.split_v2g()
    assert [e["id"] for e in a] == [e["id"] for e in a2]
    assert len(a) == 300 and len(a) + len(b) == 1274
    assert not ({e["provenance"]["pid"] for e in a} & {e["provenance"]["pid"] for e in b})
    assert sum(e["label"] == "no_call" for e in a) == 80


def _c(d, lo, hi, nc=0.0, ct=0.0, fc=0.0, mc=0.0, p=0.001):
    return {"diff_pp": d, "ci95_pp": [lo, hi], "p_holm": p, "nocall_acc": {"diff_pp": nc}, "correct_tool": {"diff_pp": ct},
            "forced_choice": {"diff_pp": fc}, "missed_call": {"diff_pp": mc}}


def test_decision_mapping():
    import e2_analyze as A
    good = {"flags": {"A1": True, "A2": True, "A3": True}}
    bad = {"flags": {"A1": True, "A2": False, "A3": True}}
    pos, m = _c(4, 2, 6), {"ci95_pp": [0.5, 3]}
    assert A.decide(pos, _c(2, 1, 3), _c(2, 1, 3), m, good)[1] == "GO"
    assert A.decide(pos, _c(2, 1, 3), _c(2, 1, 3), m, bad)[1] == "GO"            # a GO needs no adequacy rescue
    assert A.decide(_c(0, -1, 1), _c(0, -1, 1), _c(0, -1, 1), None, good)[1] == "NO-GO"
    assert A.decide(_c(0, -1, 1), _c(0, -1, 1), _c(0, -1, 1), None, bad)[1] == "INCONCLUSIVE"
    assert A.decide(_c(1.5, 0.5, 2.5), _c(1, 0.2, 2), _c(1, 0.2, 2), None, good)[1] == "CONDITIONAL GO"
    assert A.decide(_c(1.5, 0.5, 2.5), _c(-1, -2, 0), _c(1, 0.2, 2), None, good)[1] == "NO-GO"
    assert A.decide(_c(2, 0.5, 4), _c(-1, -2, 0), _c(1, 0.2, 2), None, good)[1] == "CONDITIONAL GO"
    assert A.decide(_c(1, -1, 4), _c(0, -1, 1), _c(0, -1, 1), None, good)[1] == "INCONCLUSIVE"
    assert A.decide(_c(4, 2, 6, nc=-3), _c(2, 1, 3), _c(2, 1, 3), m, good)[1] == "CONDITIONAL GO"   # protected-metric regression


def test_freezes_consistent():
    f = ROOT / "results/E2_freeze.json"
    if not f.exists():
        pytest.skip("E2 not frozen yet")
    fr = json.loads(f.read_text())
    for p, h in fr["files"].items():
        if (ROOT / p).exists() and not p.startswith("reports/") and p != "paper1-post-training/skills/e2_freeze.py":
            if p.startswith(("data/", ".venv-gepa/")) and not (ROOT / p).exists():
                continue
            assert sha(ROOT / p) == h, p
    pf = ROOT / "results/E2_prompts_freeze.json"
    if pf.exists():
        for a, v in json.loads(pf.read_text())["prompts"].items():
            assert sha(ROOT / f"paper1-post-training/skills/prompts/e2/{a}.txt") == v["sha256"], a
