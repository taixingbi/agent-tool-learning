"""P2-005: bank, retrieval, prompts, decisions and the sequential run. No model is loaded."""
import json
import sys
from pathlib import Path

import pytest

P2 = Path(__file__).resolve().parents[1]
DATA = P2.parent / "data/processed/p2_005"
MODS = ("memory", "scores", "settings", "run", "gpu", "hints", "clean", "build")


@pytest.fixture(autouse=True)
def own_modules(monkeypatch):
    """P2-004 and P2-005 use the same file names; load P2-005's and restore afterwards."""
    old = {m: sys.modules.pop(m, None) for m in MODS}
    monkeypatch.setenv("P2_004", str(DATA))
    monkeypatch.syspath_prepend(str(P2 / "p2_004"))
    monkeypatch.syspath_prepend(str(P2 / "p2_005"))
    yield
    for m in MODS:
        sys.modules.pop(m, None)
        if old[m]:
            sys.modules[m] = old[m]


def tool(n, **p):
    return {"type": "function", "function": {"name": n, "description": "d", "parameters": {"properties": p, "required": []}}}


def exp(n, family="F1", template="F1.t0", sig=("f", "a", "drop"), right="f"):
    return {"item": f"i{n}", "seq": n, "template": template, "family": family, "request": f"request number {n}", "wrong": {"name": sig[0], "arguments": {"a": 1}}, "right": {"name": right, "arguments": {}}, "error": None, "signature": [list(sig)]}


ITEM = {"item_id": "x", "family": "F1", "group": "F1.t0", "system": "S", "messages": [{"role": "user", "content": "do it"}], "tools": [tool("f", a={})]}
CFG = {"k": 2, "lessons": 3, "place": "before"}


def test_arms_pick_what_they_say():
    import memory as M
    B = [exp(0), exp(1, "F2", "F2.t0"), exp(2, sig=("g", "b", "drop"), right="g"), exp(3)]
    sim = [.9, .5, .95, .8]
    assert M.note("M0", ITEM, B, sim, CFG) == ("", [])
    assert M.note("M2", ITEM, B, sim, CFG)[1] == [2, 0]
    assert M.note("M2x", ITEM, B, sim, CFG)[1] == [1]
    assert M.note("M3", ITEM, B, sim, CFG)[1] == [0]                          # g is not available; the other repairs show the same mistake
    assert M.note("M2@1", ITEM, B, sim, CFG)[1] == [0]                        # only the first experience exists yet
    assert M.note("M1", ITEM, B, sim, CFG) == M.note("M1", ITEM, B, [0] * 4, CFG)
    t, use = M.note("M4", ITEM, B, sim, CFG)
    assert "leave out 'a'" in t and "'b'" not in t and use == [0, 1, 3]       # one repair is not enough support, and g is not available


def test_no_memory_prompt_is_the_usual_prompt():
    import memory as M
    assert M.messages(ITEM, "") == M.P.base(ITEM)
    assert M.messages(ITEM, "note", "before")[-1]["content"].endswith("Current request: do it") and ITEM["messages"][0]["content"] == "do it"


def test_signatures():
    import memory as M
    it = {**ITEM, "tools": [tool("f", a={"enum": ["sum", "count"]}, d={"pattern": r"^\d{4}$"})]}
    c = lambda **a: {"name": "f", "arguments": a}  # noqa: E731
    assert M.signature(it, c(a="sum"), c(a="count")) == [["f", "a", "choice"]]
    assert M.signature(it, c(d="1", b=2), c(d="2026")) == [["f", "b", "drop"], ["f", "d", "form"]]
    assert M.signature(it, c(), None) == [["f", "", "no call needed"]] and M.signature(it, None, c()) == [["f", "", "missed call"]]


def test_decisions():
    import scores as X
    assert [X.gain({"diff": d, "ci": c}) for d, c in ((6, [1, 9]), (2, [-1, 4]), (3, [1, 8]), (6, [-1, 12]))] == ["GO", "NO-GO", "CONDITIONAL GO", "INCONCLUSIVE"]
    assert [X.harm({"diff": d, "ci": c}) for d, c in ((-1, [-4, 2]), (-1, [-7, 2]), (-6, [-9, -3]), (-3, [-7, 1]))] == ["GO", "CONDITIONAL GO", "NO-GO", "INCONCLUSIVE"]
    assert X.fewer({"ci": [-5, -1]}) == "GO" and X.fewer({"ci": [-1, 3]}) == "NO-GO" and X.better({"diff": -1, "ci": [-3, 2]}) == "NO-GO"


rd = lambda p: [json.loads(x) for x in open(p)] if p.exists() else []  # noqa: E731
need = pytest.mark.skipif(not (DATA / "ev/items_public.jsonl").exists(), reason="local data")


@need
def test_evaluation_does_not_overlap_with_collection():
    import settings as T
    text = lambda d: {i["messages"][-1]["content"].strip().lower() for i in rd(DATA / d / "items_public.jsonl")}  # noqa: E731
    assert not text("ev") & text("c") and not text("ev") & text("dev") and not text("dev") & text("c")
    c = rd(DATA / "c/items_public.jsonl")
    assert not {i["family"] for i in c} & set(T.HELD) and "orders" not in {i["split"] for i in c}
    ref = lambda d: {(s[-1]["tool"], json.dumps(s[-1]["arguments"], sort_keys=True)) for h in rd(DATA / d / "items_hidden.jsonl") if (s := h["task"]["hidden"]["oracle"]["steps"]) and s[-1]["arguments"]}  # noqa: E731
    assert not ref("ev") & ref("c")


@need
@pytest.mark.skipif(not (DATA / "bank.json").exists(), reason="no bank yet")
def test_bank_holds_only_genuine_practical_repairs():
    B, gold = json.loads((DATA / "bank.json").read_text()), {r["key"]: r["ok"] for r in rd(DATA / "c/qwen7b-4bit_retry_gold.jsonl")}
    first = {r["key"]: r["ok"] for r in rd(DATA / "c/qwen7b-4bit_first_gold.jsonl")}
    assert B and [e["seq"] for e in B] == sorted(e["seq"] for e in B)
    for e in B:
        assert not first[e["item"]] and gold[f"{e['item']}|{e['arm']}"] and e["arm"].split(".")[0] in ("R1", "R4", "R4s") and e["wrong"] != e["right"]
    import sqlite3
    db = sqlite3.connect(DATA / "experience.sqlite")
    assert db.execute("SELECT COUNT(*) FROM experience").fetchone()[0] == len(B)
    assert db.execute("SELECT COUNT(*) FROM feedback WHERE simulated=0").fetchone()[0] == 0 == db.execute("SELECT COUNT(*) FROM experience WHERE status='human_verified'").fetchone()[0]


@need
def test_sequential_run_never_uses_the_future(tmp_path, monkeypatch):
    import shutil

    import memory as M
    import numpy as np
    import run as X
    for n in ("c", "on"):
        (tmp_path / n).mkdir()
    gold = {r["key"]: r["ok"] for r in rd(DATA / "c/qwen7b-4bit_first_gold.jsonl")}
    big = {r["key"] for r in rd(DATA / "c/mistral24b-4bit_first_obs.jsonl")}
    keep = [r["key"] for r in rd(DATA / "c/qwen7b-4bit_first.jsonl") if r["key"] in big and not gold[r["key"]]][:12]
    for f in (DATA / "c").glob("*.jsonl"):
        if f.stem in ("items_public", "items_hidden", "qwen7b-4bit_first", "mistral24b-4bit_first_obs"):
            (tmp_path / "c" / f.name).write_text("".join(x for x in open(f) if json.loads(x).get("item_id", json.loads(x).get("key")) in keep))
    (tmp_path / "on/stream.json").write_text(json.dumps(keep))
    monkeypatch.setattr(M.G, "DATA", tmp_path)
    monkeypatch.setattr(M, "D", tmp_path)
    monkeypatch.setattr(X, "D", tmp_path)
    monkeypatch.setattr(M, "similarity", lambda t, B: np.ones((len(t), len(B))))
    ref = {h["messages" if 0 else "item_id"]: h["task"]["hidden"]["oracle"]["steps"] for h in rd(tmp_path / "c/items_hidden.jsonl")}
    ask = {i["messages"][-1]["content"]: i["item_id"] for i in rd(tmp_path / "c/items_public.jsonl")}

    def act(e, jobs, temp=0.0, seed=0):                                        # wrong first, right when repairing
        out = []
        for j in jobs:
            s = ref[next(v for k, v in ask.items() if k in j["messages"][-1]["content"].split("Current request: ")[-1])]
            c = ({"name": s[-1]["tool"], "arguments": s[-1]["arguments"]} if s else None) if temp else {"name": "nothing", "arguments": {}}
            out.append({"text": "x", "call": c, "n_calls": 1, "n_prompt": 1, "n_out": 1, "s": .1})
        return out
    monkeypatch.setattr(X.G, "act", act)
    monkeypatch.setattr(X.G.R, "act", act)
    guard = type("g", (), {"ok": lambda self: True})()
    assert X.online(None, guard, 4)
    steps, seen = rd(tmp_path / "on/steps.jsonl"), set()
    assert [s["bank_before"] for s in steps][0] == 0 and steps[-1]["bank_before"] > 0
    for s in steps:
        assert all(u in seen for a in s["answers"] for u in a["used"]) and not any(a["ok"] for a in s["answers"])
        seen |= {e["item"] for e in s["new"]}
    assert len(seen) == 12
    shutil.rmtree(tmp_path)
