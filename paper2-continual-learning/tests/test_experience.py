"""Experience Store and review queue (.venv-p2)."""
import json
import sqlite3
import sys
from pathlib import Path

import pytest

P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "experience"))
import review as V  # noqa: E402
from store import Store  # noqa: E402

TOOLS = [{"type": "function", "function": {"name": n, "description": n, "parameters": {"type": "object", "properties": {"x": {}}}}} for n in ("get_a", "create_b")]


def exp(req="do it", first="get_a", fix="create_b", split="fresh", err=None):
    return {"request": req, "candidate_tools": TOOLS, "initial": {"call": {"name": first, "arguments": {"x": 1}}, "result": {"result": None if err else "r", "error": err}},
            "failure_evidence": "execution_error" if err else "checker_rejected", "diagnosis": "WRONG_TOOL",
            "retries": [{"arm": "H2", "call": {"name": fix, "arguments": {"x": 2}}, "result": {"result": "ok", "error": None}}], "model_version": "m@1", "provenance": {"split": split, "group": "g"}}


@pytest.fixture
def s(tmp_path):
    return Store(tmp_path / "e.sqlite")


def test_same_experience_is_stored_once_and_survives_reopening(s, tmp_path):
    a, new = s.add(exp())
    assert new and s.add(exp()) == (a, False) and s.add(exp("other"))[1]
    t = Store(tmp_path / "e.sqlite")
    assert len(t.ids()) == 2 and t.get(a)["corrected_tool"] == "create_b" and t.get(a)["tool_schema_version"]


def test_nothing_is_trusted_without_evidence(s):
    i, _ = s.add(exp())
    assert s.get(i)["status"] == "unverified"
    with pytest.raises(ValueError):
        s.training_rows(("unverified",))
    assert s.training_rows() == ([], [])


def test_every_rule_must_accept(s):
    i, _ = s.add(exp())
    s.add_check(i, "V1", "c", True, {"p": .9})
    assert s.get(i)["status"] == "auto_verified"
    s.add_check(i, "V3", "c", False, {"p": .2})
    assert s.get(i)["status"] == "unverified"
    assert s.training_rows() == ([], [])                                    # automatic trust must be asked for by name


def test_human_outranks_checks_and_simulated_never_counts(s):
    i, _ = s.add(exp())
    s.add_check(i, "V1", "c", True, {"p": 1})
    s.add_feedback(i, "oracle", "positive", simulated=True)
    assert s.get(i)["status"] == "auto_verified" and s.get(i)["human_status"] == "not_reviewed"
    s.add_feedback(i, "ann", "negative")
    assert s.get(i)["status"] == "rejected"
    s.add_check(i, "V9", "c", True, {"p": 1})
    assert s.get(i)["status"] == "rejected"
    s.add_feedback(i, "ann", "partial")
    assert s.get(i)["status"] == "unverified"
    with pytest.raises(ValueError):
        s.add_feedback(i, " ", "positive")


def test_evidence_is_append_only(s):
    i, _ = s.add(exp())
    s.add_check(i, "V1", "c", True, {})
    for q in ("UPDATE checks SET accepted=0", "DELETE FROM checks"):
        with pytest.raises(sqlite3.DatabaseError):
            s.db.execute(q)


def test_labels_are_refused(s):
    with pytest.raises(ValueError):
        s.add({**exp(), "audit": {"ok": True}})


def test_training_rows(s):
    a, b, c = (s.add(e)[0] for e in (exp(), exp("outage", err="TIMEOUT: x"), exp("test only", split="orders")))
    for i in (a, b, c):
        s.add_feedback(i, "ann", "positive")
    s.add_feedback(a, "ann", "positive", parameters={"x": 9})
    sft, pref = s.training_rows()
    assert {r["id"] for r in sft} == {a, b} and [r["id"] for r in pref] == [a]           # test-only split is never exported; an outage is never a rejected action
    assert pref[0]["chosen"]["arguments"] == {"x": 9}


def test_review_round_trip(s, tmp_path):
    i, _ = s.add(exp("</script><b>x"))
    s.add(exp("second", fix="get_a"))
    s.add_check(i, "V1", "c", True, {"p": .6})
    s.add_check(i, "V2", "c", False, {"p": .4})
    assert [q["id"] for q in V.queue(s, "disagreement")] == [q["id"] for q in V.queue(s, "high_risk")] == [q["id"] for q in V.queue(s, "low_confidence")] == [i]
    assert len(V.queue(s)) == 2
    h = V.page(V.queue(s), "k")
    assert h.count("</script>") == 2 and "gold" not in h
    f = tmp_path / "f.json"
    f.write_text(json.dumps({"reviewer": "ann", "feedback": [{"id": i, "verdict": "positive"}]}))
    assert V.load_feedback(s, f) == 1 and s.counts()["human_verified"] == 1 and len(V.queue(s)) == 1
