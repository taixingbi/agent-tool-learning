"""P2-004: prompts, guards, statistics, and the whole pipeline with a scripted model. (.venv-p2; the pipeline test also needs .venv-bfcl and the built requests)"""
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

P2 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P2 / "p2_004")]
import scores as Z  # noqa: E402
import gpu as G  # noqa: E402
import hints as H  # noqa: E402
import reuse as E  # noqa: E402

TOOL = {"type": "function", "function": {"name": "search_email", "parameters": {"properties": {"before": {"type": "string", "description": "Only emails before this date"}, "after": {"type": "string", "description": "Only emails on or after this date"}, "sender": {"type": "string", "description": "Sender"}}}}}
ITEM = {"item_id": "i", "group": "G.t0", "system": "s", "messages": [{"role": "user", "content": "Find emails from Ana received after January 1."}], "tools": [TOOL]}
ATT = {"call": {"name": "search_email", "arguments": {"before": "2027-01-01"}}, "obs": {"status": "ok", "result": "[]", "error": None, "state_changed": False}, "text": ""}
REF = {"name": "search_email", "arguments": {"after": "2026-12-31", "sender": "ana.silva@example.com"}}
text = lambda arm, **k: H.prompt(ITEM, ATT, arm, k.pop("other", REF), **k)[0][-1]["content"]  # noqa: E731


def test_arms_share_the_request_and_only_r7_gives_the_answer():
    t = {a: text(a, ref=REF, wrong=["before", "after"], diag="the date is wrong") for a in Z.ARMS}
    assert all(x.startswith(ITEM["messages"][0]["content"]) for x in t.values()) and t["R0"] == ITEM["messages"][0]["content"]
    assert "2026-12-31" in t["R7"] and not any("2026-12-31" in t[a] or "ana.silva" in t[a] for a in Z.ARMS if a != "R7")
    assert "Check these" not in t["R5"] and "Check these" in t["R3"] and "Definition" in t["R4"] and "the date is wrong" in t["R2"]


def test_oracle_and_practical_arms_read_different_sources():
    assert text("R4", ref={"name": "z", "arguments": {}}, wrong=["sender"]) == text("R4")
    assert text("R6", ref=REF, wrong=["sender"], other=None) == text("R6", ref=REF, wrong=["sender"])
    assert "'before'" not in text("R6", ref=REF, wrong=["sender"])


def test_guard_limits_and_clock():
    good = {"free": 50, "level": 1, "swap": 0, "speed": 100, "other": False}
    assert G.unsafe(good) == [] and all(G.unsafe({**good, **x}) for x in ({"free": 5}, {"level": 4}, {"swap": 9000}, {"speed": 50}, {"other": True}))
    n = time.mktime((2027, 1, 1, 22, 40, 0, 0, 0, -1))
    assert [round((G.until(h, n) - n) / 60) for h in ("2345", "0130", "2230")] == [65, 170, 0]


def test_decisions_and_exact_interval():
    d = lambda x, lo, hi: Z.decide({"diff": x, "ci": [lo, hi]})  # noqa: E731
    assert [d(12, 1, 20), d(4, -1, 9), d(4, 1, 12), d(12, -1, 20)] == ["GO", "NO-GO", "CONDITIONAL GO", "INCONCLUSIVE"] and Z.decide(None) == "NOT RUN"
    assert Z.exact(15, 15) == [78.2, 100.0] and Z.exact(0, 10) == [0.0, 30.8]


def test_notes_never_use_the_same_template():
    B = [{"id": str(n), "template": f"G.t{n % 3}", "request": f"r{n}", "wrong": ATT["call"], "right": {"name": "search_email" if n % 2 else "other", "arguments": {"after": str(n)}}, "signature": [["search_email", "before", "drop"]] if n % 4 == 1 else [["search_email", "after", "add"]]} for n in range(12)]
    for a in E.EARMS:
        t, use = E.note(a, ITEM, B, [1 - n / 20 for n in range(12)])
        assert all(B[n]["template"] != "G.t0" for n in use) and bool(t) == (a != "E0")
    assert E.note("E2", ITEM, B, [1 - n / 20 for n in range(12)])[1] == [1, 2]
    assert all(B[n]["right"]["name"] == "search_email" for n in E.note("E3", ITEM, B, [1 - n / 20 for n in range(12)])[1])


def test_sets_do_not_overlap():
    if not (G.DATA / "s4/items_public.jsonl").exists():
        pytest.skip("requests not built")
    q = {d: {i["messages"][-1]["content"].strip().lower() for i in G.rd(d, "items_public")} for d in ("s2", "s3", "s4")}
    assert not (q["s2"] & q["s3"] or q["s2"] & q["s4"] or q["s3"] & q["s4"])
    assert not any(i["split"] == "support" or "support" in i["group"] for d in q for i in G.rd(d, "items_public"))


class Fake:
    """Scripted model: breaks the reference call on first attempts; repairs when a hint names parameters or gives the call."""
    def __init__(self, key, hid):
        self.key, self.hid, self.batch = key, hid, 8

    def act(self, jobs, temp, seed):
        out = []
        for j in jobs:
            s = self.hid[j["key"].split("|")[0]]["task"]["hidden"]["oracle"]["steps"]
            c = {"name": s[0]["tool"], "arguments": dict(s[0]["arguments"])} if s else None
            last = j["messages"][-1]["content"]
            if c and self.key == "qwen7b-4bit" and hash_(j["key"].split("|")[0]) % 3 and "Check th" not in last and "The correct call" not in last and "Experience" not in last:
                k = sorted(c["arguments"])[0]
                c["arguments"][k] = "zzz"
            out.append({"text": "" if c else "No tool is needed.", "call": c, "n_calls": int(bool(c)), "n_prompt": 10, "n_out": 5, "s": .1})
        return out


def hash_(s):
    import hashlib
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


def test_pipeline_with_a_scripted_model(tmp_path, monkeypatch):
    if not (G.DATA / "s4/items_public.jsonl").exists() or not (P2.parent / ".venv-bfcl").exists():
        pytest.skip("requests or .venv-bfcl missing")
    for d in ("s2", "s3", "s4"):
        (tmp_path / d).mkdir()
        for n in ("items_public", "items_hidden"):
            x = (G.DATA / d / f"{n}.jsonl").read_text().splitlines()[::4]
            (tmp_path / d / f"{n}.jsonl").write_text("\n".join(x) + "\n")
    monkeypatch.setattr(G, "DATA", tmp_path)
    monkeypatch.setattr(Z, "RES", tmp_path)
    monkeypatch.setattr(G, "act", lambda e, jobs, temp=0.0, seed=0: e.act(jobs, temp, seed))
    monkeypatch.setattr(Z, "NB", 200)
    hid = {}
    use = lambda d: (hid.clear(), hid.update({h["item_id"]: h for h in G.rd(d, "items_hidden")}))  # noqa: E731  (item ids repeat across sets)
    g, q, b = type("g", (), {"ok": lambda s: True})(), Fake("qwen7b-4bit", hid), Fake(G.BIG, hid)
    for f in (q, b):
        f.render = lambda m, tools=None: m
        f.run = lambda p, *a, score=None, **k: [{"p_yes": .9, "n_prompt": 1, "s": .1, "text": "x", "n_out": 1} for _ in p]
    env = {"P2_004": str(tmp_path), "PATH": "/usr/bin:/bin"}

    def obs(*jobs):
        ps = [subprocess.Popen(["sh", str(P2 / "p2_004/observe.sh"), *j], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for j in jobs]
        for p in ps:
            assert p.wait() == 0, p.stderr.read()[-800:]
    for d in ("s2", "s3"):
        use(d)
        assert G.run(q, g, q.key, f"first:{d}") and G.run(b, g, b.key, f"first:{d}")
    obs(*((d, f"{q.key}_first", f"{b.key}_first") for d in ("s2", "s3")))
    for d in ("s2", "s3"):
        use(d)
        assert G.run(q, g, q.key, f"retry:{d}:{q.key}:R1,R2,R4,R6,R7:0,1:param") and G.run(q, g, q.key, f"retry:{d}:{q.key}:R4:0:alarm") and G.run(b, g, b.key, f"retry:{d}:{q.key}:R1,R6,R7:0:param")
    obs(*((d, f"{q.key}_retry", f"{b.key}@{q.key}_retry") for d in ("s2", "s3")))
    for d in ("s2", "s3"):
        assert G.run(b, g, b.key, f"approve:{d}:{q.key}:{q.key}")
    Z.recovery()
    Z.verification()
    r = json.loads((tmp_path / "P2_004_recovery.json").read_text())
    assert r["primary"]["P2 7B, R6-R1"]["diff"] > 80 and r["own_7b"]["arms"]["R7"]["all"]["pct"] == 100 and r["own_7b"]["arms"]["R1"]["all"]["pct"] == 0
    assert json.loads((tmp_path / "P2_004_verification.json").read_text())["qwen7b-4bit:s2"]["detection"]["error or different answer"]["recall"]["pct"] == 100
    B = E.bank()
    assert B and all("R4" and x["wrong"] != x["right"] for x in B)
    monkeypatch.setattr(E, "MIN_BANK", 2)
    monkeypatch.setattr(E, "MIN_TEMPLATES", 2)
    fake = type(sys)("embed")
    fake.embed = lambda t: __import__("numpy").ones((len(t), 4))
    monkeypatch.setitem(sys.modules, "embed", fake)
    use("s4")
    assert E.prompts() == 0 and G.run(q, g, q.key, "exp:s4:E0,E1,E2,E3,E4")
    obs(("s4", f"{q.key}_exp"))
    E.analyse()
    assert json.loads((tmp_path / "P2_004_experience.json").read_text())["arms"]["E2"]["difference"]["diff"] > 0


def test_arms_joined_with_plus_keep_pairs_together(tmp_path, monkeypatch):
    import gpu as G
    monkeypatch.setattr(G, "DATA", tmp_path)
    (tmp_path / "s2").mkdir()
    (tmp_path / "s2" / "items_public.jsonl").write_text('{"item_id": "a"}\n{"item_id": "b"}\n')
    monkeypatch.setattr(G, "retry_jobs", lambda d, it, source, arm, s, scope, diag=None: [{"key": f"{k}|{arm}.{s}", "l": "x"} for k in it])
    seen = []
    monkeypatch.setattr(G, "stage", lambda path, jobs, fn, g, c: seen.extend(j["key"] for j in jobs) or True)
    assert G.run(None, None, "qwen7b-4bit", "retry:s2:qwen7b-4bit:R1+R6:0:param")
    assert seen == ["a|R1.0", "a|R6.0", "b|R1.0", "b|R6.0"]


def test_clean_drops_only_empty_optional_parameters():
    from clean import clean
    tools = [{"type": "function", "function": {"name": "f", "parameters": {"properties": {}, "required": ["q"]}}}]
    call = {"name": "f", "arguments": {"q": "", "a": None, "b": [], "c": "", "d": 0, "e": False, "g": "x"}}
    assert clean(call, tools)["arguments"] == {"q": "", "d": 0, "e": False, "g": "x"}
    assert clean(None, tools) is None and call["arguments"]["a"] is None


def test_cluster_mean_and_leave_one_out():
    import scores as X
    c = X.cluster([({"family": "a"}, 1), ({"family": "a"}, 1), ({"family": "b"}, 0), ({"family": "b"}, 0)])
    assert c["diff"] == 50 and c["leave_one_out_min"] == 0 and c["clusters_above_zero"] == 1
    assert X.cluster([({"family": "a"}, 1)]) is None
