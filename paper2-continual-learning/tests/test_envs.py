"""Labels: every reference call must pass the hidden check, known wrong calls must fail, and hidden fields stay hidden."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "selfcorrect"))
E = pytest.importorskip("envs")
pytest.importorskip("bfcl_eval")
D = E.ROOT / "data/processed/p2"
if not (D / "items_hidden.jsonl").exists():
    pytest.skip("items not built", allow_module_level=True)
PUB = [json.loads(x) for x in open(D / "items_public.jsonl")]
HID = [json.loads(x) for x in open(D / "items_hidden.jsonl")]


def ref(it, g):
    if it["source"] == "toolenv":
        s = g["task"]["hidden"]["oracle"]["steps"]
        return {"name": s[0]["tool"], "arguments": s[0]["arguments"]} if s else None
    if it["source"] == "apibank":
        return {"name": g["gold_name"], "arguments": g["gold_args"]}
    import build_items as B
    return B._parse(g["gold_calls"][0], {t["function"]["name"]: t["function"] for t in it["tools"]})


@pytest.mark.parametrize("src,floor", [("toolenv", 1.0), ("bfcl", 1.0), ("apibank", 1.0)])
def test_reference_calls_pass(src, floor):
    rows = [(i["item_id"], E.judge_gold(i, g, ref(i, g))) for i, g in zip(PUB, HID) if i["source"] == src]
    bad = [k for k, ok in rows if not ok]
    print(src, len(rows), "failing", len(bad), bad[:12])
    assert 1 - len(bad) / len(rows) >= floor


def test_known_wrong_calls_fail():
    bad = []
    for i, g in zip(PUB, HID):
        if i["source"] != "toolenv" or g["injected"]:
            continue
        for n in g["task"]["hidden"]["negatives"]:
            s = n["steps"]
            r = ref(i, g)
            if len(s) == 1 and r and (s[0]["tool"], s[0]["arguments"]) != (r["name"], r["arguments"]):
                if E.judge_gold(i, g, {"name": s[0]["tool"], "arguments": s[0]["arguments"]}):
                    bad.append((i["item_id"], n["label"]))
    print(len(bad), bad[:10])
    assert not bad


def test_missing_call_is_wrong_unless_no_tool_fits():
    for i, g in zip(PUB, HID):
        assert E.judge_gold(i, g, None) == (ref(i, g) is None)


def test_public_file_has_no_labels():
    for i in PUB:
        assert set(i) == {"item_id", "source", "split", "group", "family", "system", "messages", "tools"}
        assert i["messages"][-1]["role"] in ("user", "assistant", "tool")


def test_execute_is_repeatable_and_does_not_leak_state():
    for src in ("toolenv", "bfcl", "apibank"):
        i, g = next((a, b) for a, b in zip(PUB, HID) if a["source"] == src and ref(a, b))
        assert E.execute(i, g, ref(i, g)) == E.execute(i, g, ref(i, g))
