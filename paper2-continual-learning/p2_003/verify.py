"""Detection, verification and yield (.venv-p2) -> results/P2_003_verification_<agent>.json     verify.py AGENT [SETS]
Counts one correction per request and arm: the first sample the rule accepts. Labels are used for scoring only."""
import json
import sys

import numpy as np

import recovery as Z

A = Z.A
ARMS = ("R1", "R3", "R4")
RULES = {"ran": lambda y: y["run"], "match": lambda y: y["run"] and y["match"], "approval": lambda y: y["run"] and (y["p"] or 0) >= .5, "V3 (approval and match)": lambda y: y["run"] and y["match"] and (y["p"] or 0) >= .5}


def main(agent, sets=("old", "new")):
    o = {"agent": agent}
    for s in sets:
        R = [r for r in Z.load(agent, s) if r["big"]]
        wrong, T = (lambda r: not r["ok"]), (lambda r: True)
        u = {"requests": len(R), "first_attempt_right": A.ratio(R, lambda r: r["ok"], T), "mistral_right": A.ratio(R, lambda r: r["big_ok"], T), "detection": {}, "corrections": {}}
        for n, f in {"error only": lambda r: r["err"], "error or Mistral answers differently": lambda r: r["alarm"]}.items():
            u["detection"][n] = {"alarms": sum(map(f, R)), "precision": A.ratio(R, wrong, f), "recall": A.ratio(R, f, wrong), "silent_recall": A.ratio(R, f, lambda r: wrong(r) and not r["err"]), "false_alarm_rate": A.ratio(R, f, lambda r: r["ok"])}
        for a in ARMS:
            X = [r for r in R if r["alarm"] and a in r["arms"]]
            if not X:
                continue
            u["corrections"][a] = {"alarmed_and_retried": len(X), "rules": {}}
            Y = [{**r, "y": y} for r in X for y in r["arms"][a] if y["run"]]
            for n, f in RULES.items():
                if n in ("approval",) and any(r["y"]["p"] is None for r in Y):
                    continue
                if n.startswith("V3") and any(r["y"]["p"] is None and r["y"]["match"] for r in Y):
                    continue
                pick = [(r, next((y for y in r["arms"][a] if f(y)), None)) for r in X]
                Q = [{**r, "y": y} for r, y in pick if y]
                changed = [q for q in Q if q["y"]["change"] != "identical"]
                good = [q for q in Q if q["y"]["ok"] and not q["ok"]]
                u["corrections"][a]["rules"][n] = {"accepted": len(Q), "precision": A.ratio(Q, lambda r: r["y"]["ok"], T), "precision_changed_calls": A.ratio(changed, lambda r: r["y"]["ok"], T), "recall": A.ratio(Y, lambda r, f=f: f(r["y"]), lambda r: r["y"]["ok"]),
                                                   "false_acceptance": A.ratio(Y, lambda r, f=f: f(r["y"]), lambda r: not r["y"]["ok"]), "genuine_repairs": len(good), "genuine_parameter_repairs": sum(q["param"] for q in good), "repair_templates": len({q["group"] for q in good}),
                                                   "genuine_repairs_per_100": round(100 * len(good) / len(R), 1)}
        o[s] = u
    (A.RES / f"P2_003_verification_{agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    g = lambda q: f"{q['k']}/{q['n']}={float(q['pct'])} {q['ci']}" if q.get("n") else "-"  # noqa: E731
    for s in sets:
        print("##", s, {k: g(v) if isinstance(v, dict) else v for k, v in o[s].items() if k not in ("detection", "corrections")})
        for n, v in o[s]["detection"].items():
            print("  ", n, {k: g(x) if isinstance(x, dict) else x for k, x in v.items()})
        for a, v in o[s]["corrections"].items():
            for n, x in v["rules"].items():
                print("  ", a, v["alarmed_and_retried"], n, {k: g(y) if isinstance(y, dict) else y for k, y in x.items()})


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("old", "new"))
