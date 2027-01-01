"""Phase A: reproduce P2-001 and split its failures by category.  .venv-p2/bin/python .../failures.py -> results/P2_002_failure_analysis.json"""
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "selfcorrect")]
import analyze as A  # noqa: E402

CATS = ("tool_selection", "parameter_grounding", "call_no_call", "invalid_format", "other_execution")


def category(r):
    """Five categories of the P2-002 plan, from the reference (for reporting only)."""
    t = r["type"]
    return {"wrong tool": "tool_selection", "wrong arguments": "parameter_grounding", "missing arguments": "parameter_grounding",
            "call when none fits": "call_no_call", "missed call": "call_no_call", "unreadable or unknown tool": "invalid_format"}.get(t, "other_execution")


def change(first, new):
    """How a retry differs from the first step."""
    if new is None or first is None:
        return "identical" if new is None and first is None else "to_no_call" if new is None else "to_call"
    if new["name"] != first["name"]:
        return "tool_changed"
    return "identical" if A.norm(new["arguments"] or {}) == A.norm(first["arguments"] or {}) else "parameters_changed"


def table(W, arm):
    o = {}
    for c in ("all", *CATS):
        R = [r for r in W if c in ("all", category(r)) and r["arms"].get(arm)]
        ch = lambda r: change(r["first"]["call"], r["arms"][arm]["call"])  # noqa: E731
        o[c] = {"failures": sum(c in ("all", category(r)) for r in W), "tried": len(R), "recovered": A.ratio(R, lambda r: r["arms"][arm]["ok"], lambda r: True),
                **{k: A.ratio(R, lambda r, k=k: ch(r) == k, lambda r: True)["pct"] for k in ("identical", "tool_changed", "parameters_changed", "to_no_call", "to_call")},
                "right_after": {k: f"{sum(r['arms'][arm]['ok'] for r in R if ch(r) == k)}/{sum(ch(r) == k for r in R)}" for k in ("identical", "tool_changed", "parameters_changed", "to_no_call", "to_call")}}
    return o


def main():
    rows = [r for r in A.load("qwen1.5b") if not r["injected"]]
    W = [r for r in rows if not r["first"]["ok"]]
    flagged_all = [r for r in rows if r["arms"]]
    acc = [r for r in rows if r["flag"] and r["arms"] and A.b4(r)[0]]
    rep = {"first_attempt": A.ratio(rows, lambda r: r["first"]["ok"], lambda r: True), "best_single_retry_B3": A.ratio(W, lambda r: r["arms"]["B3"]["ok"], lambda r: True),
           "B3n_identical_call_all_retried": A.ratio(flagged_all, lambda r: r["arms"]["B3n"]["call"] == r["first"]["call"], lambda r: True),
           "B3n_identical_call_wrong_first_only": A.ratio(W, lambda r: r["arms"]["B3n"]["call"] == r["first"]["call"], lambda r: True),
           "B4_judge_precision": A.ratio(acc, lambda r: A.b4(r)[0]["ok"], lambda r: True), "B4_judge_precision_inhouse": A.ratio([r for r in acc if r["source"] == "toolenv"], lambda r: A.b4(r)[0]["ok"], lambda r: True)}
    b3 = [r for r in W if r["arms"]["B3"]["ok"]]
    acc3 = [r for r in rows if r["flag"] and r["arms"] and r["arms"]["B3"]["judge"]]
    par = [r for r in W if category(r) == "parameter_grounding"]
    sub = collections.Counter("schema violation" if r["err"] and "SCHEMA" in (r["error_text"] or "") else "other error" if r["err"] else "ran, wrong value" for r in par)
    sub3 = collections.Counter("schema violation" if r["err"] and "SCHEMA" in (r["error_text"] or "") else "other error" if r["err"] else "ran, wrong value" for r in par if r["arms"]["B3"]["ok"])
    out = {"reproduced": rep, "by_category": {a: table(W, a) for a in A.ARMS}, "by_category_inhouse_B3": table([r for r in W if r["source"] == "toolenv"], "B3"),
           "parameter_failures": dict(sub), "parameter_failures_repaired_by_B3": dict(sub3),
           "b3_recoveries": {"n": len(b3), "by_source": dict(collections.Counter(r["source"] for r in b3)), "by_category": dict(collections.Counter(map(category, b3))), "were_flagged_at_run_time": sum(r["flag"] for r in b3),
                             "ended_in_no_call": sum(r["arms"]["B3"]["nocall"] for r in b3), "accepted_by_7b": sum(r["flag"] and r["arms"]["B3"]["judge"] for r in b3), "templates": len({r["group"] for r in b3})},
           "b3_accepted": {"n": len(acc3), "right": sum(r["arms"]["B3"]["ok"] for r in acc3)},
           "diagnosis": {c: dict(collections.Counter(r["arms"]["B3"]["cause"] for r in W if category(r) == c)) for c in CATS},
           "wrong_rows_by_visibility": {c: {"error": sum(r["err"] for r in W if category(r) == c), "silent": sum(not r["err"] for r in W if category(r) == c)} for c in CATS}}
    (A.RES / "P2_002_failure_analysis.json").write_text(json.dumps(out, indent=1) + "\n")
    return out, rows


def rows_with_error():
    """A.load drops the error text; put it back for sub-typing."""
    err = {r["key"]: r["obs"]["error"] for r in A.rd("qwen1.5b_first_obs.jsonl")}
    old = A.load

    def load(agent, judge="qwen7b-4bit"):
        rows = old(agent, judge)
        for r in rows:
            r["error_text"] = err.get(r["id"])
        return rows
    A.load = load


if __name__ == "__main__":
    rows_with_error()
    o, _ = main()
    f = lambda x: f"{x['k']}/{x['n']}={x['pct']} {x['ci']}"  # noqa: E731
    for k, v in o["reproduced"].items():
        print(k, f(v))
    for a, t in o["by_category"].items():
        for c, v in t.items():
            print(a, c, v["failures"], f(v["recovered"]), {k: v[k] for k in ("identical", "tool_changed", "parameters_changed", "to_no_call", "to_call")}, v["right_after"])
    for k in ("parameter_failures", "parameter_failures_repaired_by_B3", "b3_recoveries", "b3_accepted", "diagnosis", "wrong_rows_by_visibility"):
        print(k, o[k])
