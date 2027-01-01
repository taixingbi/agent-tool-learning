"""Exploratory: does an independent answer detect wrong first attempts better than a yes/no check?   (.venv-p2)
  detect.py ids AGENT                 -> data/processed/p2_002/unflagged_ids.json
  detect.py analyse AGENT [CHECKER2]  -> results/P2_002_detection_<agent>.json
An alarm means: judge the first attempt as wrong. "answers": the model's own answer differs from the first attempt, or the call failed."""
import json
import sys

import analyze2 as Z
import stages as S

A = Z.A


def main(what, agent, c2=None):
    if what == "ids":
        ids = [k for k, v in S.flags(agent).items() if not v]
        (S.D / "unflagged_ids.json").write_text(json.dumps(ids))
        print(len(ids), "requests")
        return
    R = Z.load(agent, c2)
    raw = {r["key"]: r for r in S.rd(f"{agent}_first_obs.jsonl")}
    diff = lambda r, m: r["err"] or not A.same(raw[r["id"]], r["solver"][m][0])  # noqa: E731
    wrong, o = (lambda r: not r["first"]["ok"]), {"agent": agent}
    sets = {"all requests": R}
    if c2:
        # lists for which the larger model answered every request
        miss = {r["item"]["list_id"] for r in R if r["solver"][c2][0] is None}
        sets["lists fully answered by " + c2] = [r for r in R if r["item"]["list_id"] not in miss]
    for name, rows in sets.items():
        D = {"error only": lambda r: r["err"], "error or 7B says no (the trigger)": lambda r: r["flag"], "error or 7B answers differently": lambda r: diff(r, Z.BIG7)}
        if name != "all requests":
            D |= {"error or Mistral answers differently": lambda r: diff(r, c2), "error, or both answer differently": lambda r: diff(r, c2) and diff(r, Z.BIG7)}
        o[name] = {"n": len(rows), "detectors": {n: {"alarms": sum(map(f, rows)), "precision": A.ratio(rows, wrong, f), "recall": A.ratio(rows, f, wrong), "silent_recall": A.ratio(rows, f, lambda r: wrong(r) and not r["err"]),
                   "false_alarm_rate": A.ratio(rows, f, lambda r: not wrong(r)), "right_when_no_alarm": A.ratio(rows, lambda r: r["first"]["ok"], lambda r, f=f: not f(r))} for n, f in D.items()}}
        if name != "all requests":
            s = lambda r, m: r["solver"][m][0]  # noqa: E731
            ran = lambda r, m: s(r, m)["obs"]["status"] == "ok"  # noqa: E731
            o[name]["own_answer_right"] = {m: A.ratio(rows, lambda r, m=m: r["solver"][m][1], lambda r: True) for m in (Z.BIG7, c2)} | {agent: A.ratio(rows, lambda r: r["first"]["ok"], lambda r: True)}
            o[name]["labels"] = {"Mistral's call ran": A.ratio(rows, lambda r: r["solver"][c2][1], lambda r: ran(r, c2)), "Mistral and 7B make the same call": A.ratio(rows, lambda r: r["solver"][c2][1], lambda r: ran(r, c2) and A.same(s(r, c2), s(r, Z.BIG7)))}
    (A.RES / f"P2_002_detection_{agent}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    g = lambda q: f"{q['k']}/{q['n']}={float(q['pct'])} {q['ci']}" if q.get("n") else "-"  # noqa: E731
    for n, x in o.items():
        if isinstance(x, dict):
            print("##", n, x["n"])
            for d, v in x["detectors"].items():
                print("  ", d, v["alarms"], {k: g(q) for k, q in v.items() if k != "alarms"})
            print({k: {a: g(b) for a, b in x[k].items()} for k in ("own_answer_right", "labels") if k in x})


if __name__ == "__main__":
    main(*sys.argv[1:])
