"""Rules for what may become training data, and the schemas (.venv-p2)."""
import json
import sys
from pathlib import Path

import jsonschema
import pytest

P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "selfcorrect"))
import analyze as A  # noqa: E402
import dataset as DS  # noqa: E402
import prompts as P  # noqa: E402

TOOLS = [{"type": "function", "function": {"name": n, "description": n, "parameters": {"type": "object", "properties": {"x": {}}, "required": ["x"]}}} for n in ("t3", "t5")]


def traj(first_err=None, first=("t3", 1), good=("t5", 1), status="verified_recovery", trainable=True, first_ok=False):
    c = lambda t: None if t is None else {"name": t[0], "arguments": {"x": t[1]}}  # noqa: E731
    return {"id": "a", "provenance": {"trainable": trainable, "agent": "m", "verifier": "v", "group": "g"}, "request": [{"role": "user", "content": "do"}], "candidate_tools": TOOLS,
            "first": {"call": c(first), "error": first_err, "text": "sorry"}, "attempts": [{"call": c(good), "strategy": "B3"}], "outcome": {"status": status, "accepted_strategy": "B3"},
            "audit": {"first_correct": first_ok, "accepted_correct": True}}


def test_example_keeps_only_the_original_request():
    sft, pref = DS.rows([traj()], "judge")
    assert sft[0]["messages"] == [{"role": "user", "content": "do"}] and sft[0]["target"] == {"name": "t5", "arguments": {"x": 1}}
    assert pref[0]["rejected"]["name"] == "t3"
    s = json.loads((P2 / "schemas/training.schema.json").read_text())
    for r in sft + pref:
        jsonschema.validate(r, s)
        assert "audit" not in json.dumps(r)


@pytest.mark.parametrize("e", ["TIMEOUT: request timed out", "TEMPORARY_UNAVAILABLE: try again", "PERMANENT_FAILURE: down"])
def test_outage_never_makes_a_rejected_action(e):
    assert DS.rows([traj(first_err=e)], "judge")[1] == []


def test_same_call_is_not_a_pair_and_unverified_is_not_exported():
    assert DS.rows([traj(good=("t3", 1))], "judge")[1] == []
    assert DS.rows([traj(status="unverified_recovery")], "judge") == ([], [])


def test_evaluation_sources_are_never_exported():
    assert DS.rows([traj(trainable=False)], "judge") == ([], [])


def test_equivalence_uses_runtime_facts():
    s = lambda a, res, ch=False, st="ok": {"call": {"name": "t", "arguments": a}, "obs": {"status": st, "result": res, "state_changed": ch}}  # noqa: E731
    assert A.same(s({"q": "A"}, "r1"), s({"q": "a"}, "r2"))              # same arguments
    assert A.same(s({"q": 1}, "r"), s({"q": 2}, "r"))                    # read with the same result
    assert not A.same(s({"q": 1}, "success", True), s({"q": 2}, "success", True))    # writes may both say "success"
    assert not A.same(s({"q": 1}, None, st="error"), s({"q": 1}, None, st="error"))


def test_verifier_and_agent_prompts_show_no_label():
    it = {"system": None, "messages": [{"role": "user", "content": "do"}], "tools": TOOLS, "family": "SECRET", "group": "SECRET", "item_id": "SECRET"}
    a = {"call": {"name": "t3", "arguments": {"x": 1}}, "text": "", "obs": {"status": "ok", "result": "r", "error": None}}
    assert "SECRET" not in json.dumps([P.verifier(it, a), P.diagnosis(it, a), P.correction(it, a, "WRONG_TOOL: no", "WRONG_TOOL")])
    assert it["messages"] == [{"role": "user", "content": "do"}]           # the item is not modified


def test_exported_trajectories_match_the_schema():
    f = A.D / "export/qwen1.5b/trajectories.jsonl"
    if not f.exists():
        pytest.skip("not exported yet")
    v = jsonschema.Draft202012Validator(json.loads((P2 / "schemas/trajectory.schema.json").read_text()))
    for x in open(f):
        e = list(v.iter_errors(json.loads(x)))
        assert not e, e[0].message


def test_granite_call_format():
    import run as R
    want = ({"name": "f", "arguments": {"a": 1}}, 1)
    assert R.parse('<|tool_call|>[{"name": "f", "arguments": {"a": 1}}]') == want
    assert R.parse('<|tool_call|>[{"name": "f", "arguments": {"a": 1}}]<|end_of_text|>') == want
    assert R.parse('<tool_call>\n{"name": "f", "arguments": {"a": 1}}\n</tool_call>') == want
    assert R.parse("Which day do you mean?") == (None, 0)
