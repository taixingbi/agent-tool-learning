"""Paper 1 D-116, A11 (exploratory): repair without retraining by detecting the kind of list and using one threshold per detected kind.
Plan: reports/D116_analysis_plan.md, second addition. Reuses d116_analysis.py unchanged.

  OMP_NUM_THREADS=2 .venv/bin/python -I paper1-post-training/acl/d116_kind.py      # -> results/D116_kind.json (seconds)
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d116_analysis as A  # noqa: E402


def cut(h):
    """two-group split of one variable with the least within-group variance; no labels"""
    x = np.sort(h)
    c = (x[1:] + x[:-1]) / 2
    return float(min(c, key=lambda t: sum(((g - g.mean()) ** 2).sum() for g in (h[h < t], h[h >= t]) if len(g))))


def run(r):
    models = [m for m in A.RUN[r] if m]
    cal, gc = A.table("I4cal", models), A.goldmap("I4cal")
    ks = np.unique(cal["k"])
    cuts = [cut(cal["hub_top40"][cal["k"] == k]) for k in ks]
    kind = lambda t: t["hub_top40"] >= np.interp(np.log(t["k"]), np.log(ks), cuts)  # noqa: E731
    near = lambda t: np.array([x not in ("random", "rand") for x in t["type"]])  # noqa: E731
    kc = kind(cal)
    out = {"cuts": {int(k): round(c, 3) for k, c in zip(ks, cuts)}, "types_in_calibration": sorted(set(cal["type"])), "arms": {}}
    J = {}
    tests = {d: (A.table(d, models), A.goldmap(d)) for d in ("I5", "I3", "API-Bank")}
    out["kind_detected_correctly"] = {d: round(100 * float((kind(t) == near(t)).mean()), 1) for d, (t, _) in {"I4cal": (cal, gc), **tests}.items()}
    for arm, m in zip(A.ARM, A.RUN[r]):
        if m is None:
            continue
        fo = np.array([f in gc[i] for f, i in zip(cal["forced_ids"][m], cal["id"])])
        S, L, h = cal[m]["S"], cal["label"], cal["hub_top40"]
        b = np.linalg.lstsq(np.hstack([h[:, None], np.log(cal["k"])[:, None], np.eye(2)[A.strata(L)]]), S, rcond=None)[0][0]
        t0, t1 = A.tau_max(S, L, fo), A.tau_max(S - b * h, L, fo)
        tk = [A.tau_max(S[kc == q], L[kc == q], fo[kc == q]) for q in (False, True)]
        o = {"thresholds": {"one": round(float(t0), 2), "random_kind": round(float(tk[0]), 2), "near_miss_kind": round(float(tk[1]), 2)}}
        for d, (t, gt) in tests.items():
            T, y = t[m]["S"], t["label"]
            f = np.array([x in gt[i] for x, i in zip(t["forced_ids"][m], t["id"])])
            W = A.boots(t["tool"] if d == "API-Bank" else t["pid"])
            U = np.vstack([np.ones(len(T)), W])
            wm = lambda x, q: (U[:, q] @ x[q].astype(float)) / U[:, q].sum(1)  # noqa: E731,B023
            call = {"one": T >= t0, "linear": T - b * t["hub_top40"] >= t1, "per_kind": T >= np.where(kind(t), tk[1], tk[0])}
            R = {n: (100 * wm(~c, y), 100 * wm(c, ~y), 50 * wm(c & f, y) + 50 * wm(~c, ~y)) for n, c in call.items()}
            J[arm, d] = R
            o[d] = {n: dict(zip(("miss", "false_call", "joint"), (round(float(v[0]), 1) for v in x))) for n, x in R.items()}
            for a, c in (("one", "per_kind"), ("linear", "per_kind")):
                e = R[c][2] - R[a][2]
                o[d][f"joint_{c}_minus_{a}"] = {"diff": round(float(e[0]), 1), "ci95": A.ci(e[1:])}
        out["arms"][arm] = o
    for (arm, d), R in J.items():
        e = R["per_kind"][2] - J["balanced", d]["one"][2]
        out["arms"][arm][d]["joint_per_kind_minus_balanced_one"] = {"diff": round(float(e[0]), 1), "ci95": A.ci(e[1:])}
        e = R["per_kind"][2] - J["balanced", d]["per_kind"][2]
        out["arms"][arm][d]["joint_per_kind_minus_balanced_per_kind"] = {"diff": round(float(e[0]), 1), "ci95": A.ci(e[1:])}
    return r, out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as X:
        D = dict(X.map(run, A.RUN))
    (A.ROOT / "results/D116_kind.json").write_text(json.dumps(D, indent=1) + "\n")
    for r, o in D.items():
        print(r, o["cuts"], o["kind_detected_correctly"], o["types_in_calibration"])
        for a, v in o["arms"].items():
            for d in ("I5", "I3", "API-Bank"):
                x = v[d]
                print(f"  {a:12s} {d:8s} one {x['one']['joint']} lin {x['linear']['joint']} kind {x['per_kind']['joint']} (miss {x['one']['miss']}->{x['per_kind']['miss']}, fc {x['one']['false_call']}->{x['per_kind']['false_call']})  kind-one {x['joint_per_kind_minus_one']}  kind-lin {x['joint_per_kind_minus_linear']}  vs bal {x['joint_per_kind_minus_balanced_one']}")
