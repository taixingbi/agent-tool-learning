"""Human review policies, estimated on stored corrections with an ORACLE reviewer (the hidden label). No human reviewed anything.

  workload.py p2001 AGENT             stored P2-001 corrections, in-house, 7B checker
  workload.py p2002 AGENT                    new corrections, 7B: yes against its own answer (the P2-001 definition)
  workload.py p2002 AGENT CHECKER2           7B yes against CHECKER2 yes
  workload.py p2002 AGENT CHECKER2 match     CHECKER2 yes against its own answer
Every policy starts from one proposed correction per flagged request: the first one that ran (order of the verification pipeline).
Cases the policy sends to review are kept if the oracle says right and dropped if wrong. Other cases are kept only if the automated rule accepts them."""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "selfcorrect")]
import analyze as A  # noqa: E402

WRITE = ("create", "update", "book", "schedule", "dispatch")


def cases_p2001(agent):
    for r in A.load(agent):
        if r["source"] != "toolenv" or r["injected"] or not r["flag"] or not r["arms"]:
            continue
        x = next((r["arms"][a] for a in A.ORDER if r["arms"].get(a) and r["arms"][a]["exec"]), None)
        if x:
            yield {"group": r["group"], "ok": x["ok"], "tool": x["call"]["name"], "p": [x["pj"]], "signals": [x["judge"], x["agree"]], "auto": x["judge"]}


def cases_p2002(agent, c2=None, match=False):
    import analyze2 as Z
    R = Z.rules(c2)
    for r in Z.load(agent, c2):
        if not r["flag"] or not r["arms"]["H2"]:
            continue
        x = Z.pick(r, R["V0"])
        if x:
            m = c2 or Z.BIG7
            yield {"group": r["group"], "ok": x["ok"], "tool": x["call"]["name"], "p": [x["p"][k]["overall"] for k in ((Z.BIG7, c2) if c2 else (Z.BIG7,))],
                   "signals": [R["V2"](x), x["agree"][c2]] if match else [R["V1"](x), R["V2"](x)] if c2 else [R["V1"](x), x["agree"][Z.BIG7]], "auto": R["V3-strong" if match else "V2" if c2 else "V1"](x), "m": m}


def policies(C, n_requests, seed=0):
    rng = random.Random(seed)
    au = [rng.random() < .2 for _ in C]
    send = {"no review (automated rule only)": lambda i, c: False, "review all recovered cases": lambda i, c: True, "review checker disagreements": lambda i, c: len(set(c["signals"])) > 1,
            "review low-confidence cases (0.05 to 0.95)": lambda i, c: any(.05 < p < .95 for p in c["p"] if p is not None), "review high-risk cases (calls that change something)": lambda i, c: c["tool"].startswith(WRITE),
            "audit 20% of accepted cases": lambda i, c: c["auto"] and au[i], "review every accepted case": lambda i, c: c["auto"], "review every rejected case": lambda i, c: not c["auto"]}
    out = {}
    for n, f in send.items():
        rev = [f(i, c) for i, c in enumerate(C)]
        kept = [c for v, c in zip(rev, C) if (c["ok"] if v else c["auto"])]
        q = A.ratio(kept, lambda c: c["ok"], lambda c: True)
        base = sum(c["ok"] for c in C if c["auto"])
        out[n] = {"reviewed": sum(rev), "reviews_per_100_requests": round(100 * sum(rev) / n_requests, 1), "kept": q["n"], "right": q["k"], "precision": q["pct"], "ci": q["ci"], "right_labels_gained_over_no_review": q["k"] - base,
                  "reviews_per_right_label": round(sum(rev) / q["k"], 2) if q["k"] else None}
    return {"cases": len(C), "right_cases": sum(c["ok"] for c in C), "policies": out}


if __name__ == "__main__":
    src, agent, c2 = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
    if src == "p2001":
        C, n = list(cases_p2001(agent)), 471
    else:
        C, n = list(cases_p2002(agent, c2, len(sys.argv) > 4)), 468
    o = {"reviewer": "ORACLE (hidden benchmark label), not a human", "source": src, "agent": agent, **policies(C, n)}
    (A.RES / f"P2_002_review_workload_{'_'.join(sys.argv[1:])}.json").write_text(json.dumps(o, indent=1, default=float) + "\n")
    print(src, agent, o["cases"], o["right_cases"])
    for k, v in o["policies"].items():
        print(f"{k:55s}", v)
