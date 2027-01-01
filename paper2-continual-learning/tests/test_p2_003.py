"""Hints: no hidden or checker value leaks, types are right, arms differ only as planned. (.venv-p2)"""
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P2 / "p2_003"), str(P2 / "p2_002")]
import evidence as V  # noqa: E402
import recover as C  # noqa: E402

TOOL = {"type": "function", "function": {"name": "search_email", "parameters": {"properties": {"before": {"type": "string", "description": "Only emails before this date"}, "after": {"type": "string", "description": "Only emails on or after this date"},
        "sender": {"type": "string", "description": "Sender"}, "limit": {"type": "integer", "default": 10, "description": "Maximum results"}}}}}
ITEM = {"system": "s", "messages": [{"role": "user", "content": "Find emails from Ana received after January 1."}], "tools": [TOOL]}


def att(args, name="search_email", error=None):
    return {"call": {"name": name, "arguments": args}, "obs": {"status": "error" if error else "ok", "result": "[]", "error": error, "state_changed": False}, "text": ""}


def test_locates_by_difference_and_error():
    a = att({"before": "2027-01-01", "sender": "Ana", "limit": 10})
    assert V.locate(ITEM, a, {"name": "search_email", "arguments": {"after": "2027-01-01", "sender": "ana"}}) == ("WRONG_ARGUMENTS", ["before", "after"])          # default and case are ignored
    assert V.locate(ITEM, a, None) == ("NO_TOOL_NEEDED", [])
    assert V.locate(ITEM, a, {"name": "other", "arguments": {}}) == ("WRONG_TOOL", [])
    assert V.locate(ITEM, att({"limit": 99}, error="SCHEMA_VALIDATION_ERROR: limit: 99 is greater than the maximum"), {"name": "other", "arguments": {}}) == ("WRONG_ARGUMENTS", ["limit"])


def test_checker_value_never_enters_the_hint():
    a, o = att({"before": "2027-01-01", "sender": "Bob"}), {"after": "2026-12-31", "sender": "ana.silva@example.com"}
    k, ps = V.locate(ITEM, a, {"name": "search_email", "arguments": o})
    for arm in ("R2", "R3", "R4"):
        t = V.hint(arm, ITEM, a, k, ps, o)
        assert "2026-12-31" not in t and "ana.silva" not in t and not V.leaks(ITEM, a, t, o)
    assert V.leaks(ITEM, a, "use 2026-12-31", o) == ["after"]


def test_arms_are_nested_and_share_the_request():
    a, big = att({"before": "2027-01-01"}), {"name": "search_email", "arguments": {"after": "2027-01-01"}}
    text = {r: C.prompt(ITEM, a, r, big)[0][-1]["content"] for r in ("R0", "R1", "R2", "R3", "R4")}
    assert text["R0"] == ITEM["messages"][0]["content"] and all(t.startswith(text["R0"]) for t in text.values())
    assert "before" in text["R1"] and "looks wrong" not in text["R1"]
    assert "Check these parameters" not in text["R2"] and V.ADVICE in text["R2"]
    assert "Check these parameters: before, after." in text["R3"] and "Definition" not in text["R3"]
    assert "Definition" in text["R4"] and "January 1" in text["R4"]


def test_practical_arms_ignore_hidden_arguments():
    a, big = att({"before": "2027-01-01"}), {"name": "search_email", "arguments": {"after": "2027-01-01"}}
    assert C.prompt(ITEM, a, "R4", big, ref={"name": "x", "arguments": {"z": 1}}, wrong=["z"]) == C.prompt(ITEM, a, "R4", big)


def test_alarm():
    a = att({"after": "2027-01-01"})
    assert not C.alarm(a, att({"after": "2027-01-01"})) and C.alarm(att({}, error="E"), a)
