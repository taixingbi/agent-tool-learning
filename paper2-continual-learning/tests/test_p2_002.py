"""P2-002 retry prompts, diagnosis rules and parsing (.venv-p2)."""
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P2 / "p2_002"), str(P2 / "selfcorrect")]
import stages as S  # noqa: E402

TOOLS = [{"type": "function", "function": {"name": n, "description": n, "parameters": {"type": "object", "properties": {"x": {"type": "string"}, "n": {"type": "integer"}}, "required": ["x"]}}} for n in ("t1", "t2")]
ITEM = {"system": "sys", "messages": [{"role": "user", "content": "find apples"}], "tools": TOOLS}


def att(call, status="ok", result="R1", error=None):
    return {"call": call, "text": "hello", "obs": {"status": status, "result": result, "error": error}}


BAD = att({"name": "t1", "arguments": {"x": "pears", "zz": 1}}, "error", None, "SCHEMA_VALIDATION_ERROR: nope")
SILENT = att({"name": "t1", "arguments": {"x": "pears"}})
text = lambda m: m[-1]["content"]  # noqa: E731


def test_each_arm_adds_only_its_own_information():
    h0, h1, h2, h3 = (text(S.prompt(ITEM, BAD, a, "D: because", "WRONG_ARGUMENTS")[0]) for a in ("H0", "H1", "H2", "H3"))
    assert h0 == "find apples"
    assert '"zz": 1' in h1 and "SCHEMA" not in h1 and "got" not in h1
    assert "SCHEMA" in h2 and "because" not in h2
    assert "SCHEMA" in h3 and "because" in h3
    assert ITEM["messages"][0]["content"] == "find apples"                  # the request itself is never edited in place


def test_tool_removed_only_for_a_wrong_tool():
    names = lambda c: [t["function"]["name"] for t in S.prompt(ITEM, SILENT, "H4", None, c)[1]]  # noqa: E731
    assert names("WRONG_TOOL") == ["t2"]
    assert names("WRONG_ARGUMENTS") == names("NO_TOOL_NEEDED") == names("TRANSIENT") == ["t1", "t2"]
    assert "Keep the tool t1" in text(S.prompt(ITEM, SILENT, "H4", None, "WRONG_ARGUMENTS")[0])


def test_rules_read_the_error_only():
    e = lambda m: S.rule_cause(att({"name": "t1", "arguments": {}}, "error", None, m), TOOLS)  # noqa: E731
    assert e("TEMPORARY_UNAVAILABLE: later") == "TRANSIENT" and e("unknown tool 'q'") == "WRONG_TOOL" and e("SCHEMA_VALIDATION_ERROR: x") == "WRONG_ARGUMENTS"
    assert S.rule_cause(SILENT, TOOLS) is None


def test_feedback_uses_schema_and_request():
    f = S.feedback(ITEM, BAD["call"])
    assert "no parameter zz" in f and 'x="pears"' in f
    assert S.feedback(ITEM, {"name": "t1", "arguments": {"x": "apples"}}) == ""
    assert "missing: x" in S.feedback(ITEM, {"name": "t1", "arguments": {}})


def test_checker_questions_share_their_beginning():
    a, b = (S.question(ITEM, SILENT, q)[1]["content"] for q in ("overall", "args"))
    assert a.rsplit("\n\n", 1)[0] == b.rsplit("\n\n", 1)[0] and a != b


def test_mistral_calls():
    L = __import__("local")
    w = {"name": "f", "arguments": {"a": 1}}
    for s in ('[TOOL_CALLS]f{"a": 1}', '[TOOL_CALLS]f[ARGS]{"a": 1}', '[TOOL_CALLS][{"name": "f", "arguments": {"a": 1}}]', '[TOOL_CALLS]f[CALL_ID]abc123[ARGS]{"a": 1}', '[TOOL_CALLS]f<SPECIAL_32>{"a": 1}'):
        assert L.parse_mistral(s) == w
    assert L.parse_mistral("When?") is None
