"""Exploratory, written after the first arm results: is the gain of the diagnosis arms only a habit of giving up the call? -> results/P2_002_giveup_<agent>.json   (.venv-p2)   giveup.py AGENT

For requests the agent retried: how often each arm ends without a call when the request needs none, and when it needs one; recovery on requests that need a tool;
and two constant rules as controls: never call on a retry, and never call on a flagged request."""
import json
import sys

import analyze2 as Z

A = Z.A


def main(agent):
    rows = [r for r in Z.load(agent) if r["arms"]["H2"]]
    W, FL = [r for r in rows if not r["first"]["ok"]], [r for r in rows if r["flag"]]
    need = lambda r: r["gt"] is not None  # noqa: E731
    gave, ok = (lambda r: r["x"]["call"] is None), (lambda r: r["x"]["ok"])
    ev = lambda r: True  # noqa: E731
    o = {"retried": len(rows), "retried_needing_a_tool": sum(map(need, rows)), "constant_no_call": {"wrong_first_attempts": A.ratio(W, lambda r: not need(r), ev), "flagged": A.ratio(FL, lambda r: not need(r), ev)},
         "keep_first_attempt_flagged": A.ratio(FL, lambda r: r["first"]["ok"], ev), "arms": {}}
    for a in Z.ARMS:
        X, XW, XF = Z.flat(rows, a), Z.flat(W, a), Z.flat(FL, a)
        wn = [r for r in W if need(r)]
        o["arms"][a] = {"no_call_when_none_needed": A.ratio(X, gave, lambda r: not need(r)), "no_call_when_tool_needed": A.ratio(X, gave, need), "recovery_tool_needed": A.ratio(XW, ok, need),
                        "recovery_tool_needed_vs_H2": Z.paired(wn, a, "H2"), "recovery_tool_needed_after_error": A.ratio(XW, ok, lambda r: need(r) and r["err"]), "recovery_tool_needed_silent": A.ratio(XW, ok, lambda r: need(r) and not r["err"]),
                        "right_after_retrying_flagged": A.ratio(XF, ok, ev)}
    o["contrasts"] = {f"{a}-{b}": {"all": Z.paired(W, a, b), "tool_needed": Z.paired([r for r in W if need(r)], a, b)} for a, b in (("H4o", "H4"), ("H3", "H0"), ("H3", "H4"), ("H4c", "H4"), ("H2", "H0"))}
    (A.RES / f"P2_002_giveup_{agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    f = lambda x: f"{x['k']}/{x['n']}={float(x['pct'])} {x['ci']}" if "pct" in x else str(x)  # noqa: E731
    for k, v in o.items():
        if k == "arms":
            for a, d in v.items():
                print(a, {n: f(x) for n, x in d.items()})
        else:
            print(k, {n: f(x) for n, x in v.items()} if k in ("constant_no_call", "contrasts") else f(v) if isinstance(v, dict) else v)


if __name__ == "__main__":
    main(sys.argv[1])
