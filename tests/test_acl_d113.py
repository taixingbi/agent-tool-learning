"""D-113 invariants: matched training arms, matched holdout pairs, exposure, and the analysis helpers (skipped where gitignored data is absent)."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PT = ROOT / "data/processed/pt"
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
need = pytest.mark.skipif(not (PT / "d113/train_s3.jsonl").exists(), reason="gitignored data absent")


def rows(p):
    return [json.loads(x) for x in open(PT / p)]


def gpos(e):
    return next((i for i, c in enumerate(e["candidates"]) if c["tool_id"] in e["gold"]), None)


@pytest.fixture(scope="module")
def arms():
    return {a: rows(f"d113/train_{a}.jsonl") for a in ("s3", "s4", "s5")}


@need
def test_arms_differ_only_in_distractors(arms):
    f = lambda e: (e["id"], e["request"], e["label"], e["k"], e["track"], e["gold_name"], gpos(e))  # noqa: E731
    assert [f(e) for e in arms["s3"]] == [f(e) for e in arms["s4"]] == [f(e) for e in arms["s5"]]
    assert all(len(e["candidates"]) == e["k"] == len({c["tool_id"] for c in e["candidates"]}) for v in arms.values() for e in v)
    n = {a: sum(e["subtype"] == "NM" for e in v) for a, v in arms.items()}
    assert n == {"s3": 2280, "s4": 2280, "s5": 0}


@need
def test_association_is_kept_in_s4_and_removed_in_s3(arms):
    assert all((e["subtype"] == "NM") == (e["label"] == "tool") for e in arms["s4"])
    cell = {}
    for e in arms["s3"]:
        cell.setdefault((e["track"], e["k"]), []).append(e["subtype"] == "NM")
    assert all(abs(sum(v) - 0.57 * len(v)) <= 1.0 for v in cell.values())


@need
def test_removed_tool_is_never_offered(arms):
    for v in arms.values():
        for e in v:
            a = e["provenance"].get("anchor")
            assert a is None or a.lower() not in {c["name"].lower() for c in e["candidates"]}


@need
def test_s4_reuses_the_original_call_lists(arms):
    hn = {e["provenance"]["pid"]: e["candidates"] for e in rows("acl1/train_hn.jsonl") if e["label"] == "tool"}
    assert all(e["candidates"] == hn[e["provenance"]["pid"]] for e in arms["s4"] if e["label"] == "tool")


@need
def test_holdout_pairs_and_disjointness(arms):
    H = rows("acl9/holdout.jsonl")
    assert len({e["id"] for e in H}) == len(H)
    assert not {e["provenance"]["pid"] for e in H} & {e["provenance"]["pid"] for e in arms["s3"]}
    P = {}
    for e in H:
        if e["label"] == "tool":
            P.setdefault((e["provenance"]["pid"], e["k"]), []).append(e)
    assert all(len(v) == 2 and len({(x["request"], x["gold_name"], gpos(x)) for x in v}) == 1 for v in P.values())


def test_pair_statistics_on_a_toy_case():
    import d110_analyze as D10
    import d113_analyze as A
    D10.B, D10.SEED = 200, 1
    items = {f"{p}{t}": {"label": "tool", "track": "seen_tool", "subtype": t, "k": 5, "provenance": {"pid": p}} for p in "abcd" for t in ("rand", "hard")}
    D = D10.Design(items)
    hard = np.array([i.endswith("hard") for i in D.ids])
    v = {"called": hard.astype(float), "ok": hard.astype(float), "miss": (~hard).astype(float), "forced": np.ones(8), "s1": np.where(hard, 2.0, -1.0)}
    st, cnt = A.pair_stats(A.Pairs(D, "tool"), v, "tool")
    assert cnt["call_flip"] == cnt["missed_rand_correct_hard"] == 4 and cnt["call_on_rand_only"] == 0
    assert st["asymmetry"][0] == 100 and st["score_shift_hard_minus_rand"][0] == 3
