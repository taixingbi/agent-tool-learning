"""Paper 1 D-114: Granite seed 43 of the D-113 intervention (reports/D114_preregistration.md). Run once after collection.

  .venv/bin/python -I paper1-post-training/acl/d114_analyze.py --freeze     # hashes, before training -> results/D114_freeze.json
  .venv/bin/python -I paper1-post-training/acl/d114_analyze.py              # -> results/D114_analysis.json
  .venv/bin/python -I paper1-post-training/acl/d114_analyze.py --selftest   # D-113 seed-42 rows in the seed-43 slots (code check)

All statistics come from the frozen d113_analyze.py. "seed43" puts the seed-43 rows into the arm slots of the seed-42 analysis, so every D-113
quantity exists for the new seed; "both_seeds" keeps them as S1b-S4b next to seed 42. The human-review key and the AI label files are never opened,
so the D-113 label-cleaned repeat (A1) is not repeated here.
"""
import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
import d113_analyze as A  # noqa: E402

RD = ROOT / "results/pt_runs/d114"
NEW = {"S1b": "g_m3s43", "S2b": "g_m4s43", "S3b": "g_s3s43", "S4b": "g_s4s43"}
SETS = {"acl9": "d113h", "acl7": "d113_a7", "apibank": "d113_ab"}
NOT_OPENED = "data/processed/pt/d113/review/"
FILES = ["reports/D114_preregistration.md", "paper1-post-training/acl/d114_analyze.py", "scripts/d114/eval.sh", "scripts/d114_run.sh", "scripts/gpu/plans/d114_w1.plan", "scripts/gpu/plans/d114_w1_jobs.txt"]
sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()  # noqa: E731


def check_d113():
    fr = json.loads((ROOT / "results/D113_freeze.json").read_text())["files"]
    bad = [p for p, h in fr.items() if not p.startswith(NOT_OPENED) and sha(p) != h]
    assert not bad, f"frozen D-113 files changed: {bad}"
    return sum(not p.startswith(NOT_OPENED) for p in fr)


def load(ds, selftest):
    obs = A.load("granite", ds)
    if selftest:
        return obs | {a: obs[a[:-1]] for a in NEW}
    for a, m in NEW.items():
        p, c = RD / "sealed" / f"{SETS[ds]}.{m}.R_name.test.jsonl", RD / f"d113c.{m}.R_name.dev.jsonl"
        if p.exists():
            obs[a] = (A6.rows(p), A6.rows(c) if ds == "acl9" else None)
    return obs


def job(args):
    ds, view, selftest = args
    D10.B, D10.SEED = (1000 if selftest else A.B), A.SEED
    cal = {e["id"]: e for e in A6.rows(A.PT / "acl8/cal.jsonl")}
    if ds == "acl9":
        excl = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"])
        items = {e["id"]: e for e in A6.rows(A.PT / "acl9/holdout.jsonl") if e["provenance"]["pid"] not in excl}
    else:
        items = D10.load_cfg(ds)[1]
    o = load(ds, selftest)
    if view == "seed43":
        o = {"S0": o["S0"], **{a[:-1]: o[a] for a in NEW if a in o}}
    r = A.analyze("granite", ds, o, items, cal)
    if view == "both_seeds" and ds == "acl9":                    # is the S3 - S4 effect the same size in both seeds?
        D = D10.Design(items)
        V = A.vectors(D, {a: o[a] for a in ("S3", "S4", "S3b", "S4b")}, cal)[2]
        import numpy as np
        core = np.array([items[i]["track"] in A.CORE_TRACKS for i in D.ids])
        r["effect_seed43_minus_seed42"] = {}
        for m in A.LEVELS:
            M = {a: A6.metric(D, V[a], m, core) for a in ("S3", "S4", "S3b", "S4b")}
            p, b = ((M["S3b"][k] - M["S4b"][k]) - (M["S3"][k] - M["S4"][k]) for k in (0, 1))
            r["effect_seed43_minus_seed42"][m] = {"diff_pp": round(100 * float(p), 3), "ci95": A.pctl(100 * b)}
    return ds, view, r


def registered(r):
    """the D-113 seed-replication rule, plus its size thresholds, guards and manipulation check, applied to Granite seed 43"""
    c, p, m = r["contrasts"]["S3-S4"]["core"], r["pairs"]["tool"]["contrasts"]["S3-S4"]["call_flip_relative_reduction_pct"], r["contrasts"]["S3-S4"]["core"]["miss"]
    q = dict(zip(("miss", "flip"), A6.holm([m["p_boot"], p["p_boot"]])))
    cue = r["pairs"]["tool"]["arms"]["S4"]["asymmetry"]
    g = {"miss": dict(m, p_holm=q["miss"], replicates=m["ci95"][1] < 0, meets_minimum=m["diff_pp"] <= -A.MISS_MIN),
         "flip": dict(p, p_holm=q["flip"], replicates=p["ci95"][0] > 0, meets_minimum=p["point"] >= A.FLIP_REL),
         "false_call": dict(c["false_call"], within_tolerance=c["false_call"]["ci95"][1] < A.FC_TOL),
         "selection": dict(c["forced"], within_tolerance=c["forced"]["ci95"][0] > -A.SEL_TOL),
         "manipulation_check": dict(cue, passed=cue["point"] >= A.CUE_MIN and cue["ci95"][0] > 0),
         "hidden_regression_vs_base": {a: r["hidden_regression"][f"{a}-S0"]["hidden_regression"] for a in ("S3", "S4")}}
    both = [g["miss"], g["flip"]]
    if not g["manipulation_check"]["passed"]:
        v = "INCONCLUSIVE"
    elif all(x["replicates"] and x["meets_minimum"] for x in both) and g["false_call"]["within_tolerance"] and g["selection"]["within_tolerance"] and not g["hidden_regression_vs_base"]["S3"]:
        v = "REPLICATED"
    elif any(x["replicates"] for x in both):
        v = "PARTLY REPLICATED"
    else:
        v = "NOT REPLICATED"
    return dict(g, verdict=v)


def drift():
    a, b = ({r["id"]: r for r in A6.rows(p)} for p in (A.RD / "d113c.g_s4.R_name.dev.jsonl", RD / "drift/d113c.g_s4.R_name.dev.jsonl"))
    assert set(a) == set(b)
    return {"items": len(a), "same_prediction": sum(a[i]["pred"] == b[i]["pred"] for i in a), "same_forced_choice": sum(a[i].get("forced") == b[i].get("forced") for i in a)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    n = check_d113()
    if a.freeze:
        have = sorted(p.name for p in RD.rglob("*.jsonl")) if RD.exists() else []
        assert not have, "result rows exist"
        (ROOT / "results/D114_freeze.json").write_text(json.dumps({"decision": "D-114", "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "result_rows_present_at_freeze": have,
                                                                   "d113_frozen_files_verified": n, "not_opened": NOT_OPENED, "files": {p: sha(p) for p in FILES}}, indent=1) + "\n")
        return
    if not a.selftest:
        fr = json.loads((ROOT / "results/D114_freeze.json").read_text())["files"] | json.loads((ROOT / "results/D114_freeze_A1.json").read_text())["files"]
        assert all(sha(p) == h for p, h in fr.items()), "frozen D-114 files changed"
    J = [(ds, v, a.selftest) for ds in SETS for v in ("seed43", "both_seeds")]
    res = {"decision": "D-114", "bootstrap": {"B": A.B, "seed": A.SEED, "unit": "request"}, "seed43": {}, "both_seeds": {}}
    with ProcessPoolExecutor(6) as ex:
        for ds, v, r in ex.map(job, J):
            res[v][ds] = r
    res["registered"] = registered(res["seed43"]["acl9"])
    old = json.loads(A.OUT.read_text())
    if a.selftest:
        s, t = res["seed43"]["acl9"]["contrasts"]["S3-S4"]["core"], old["acl9"]["granite"]["contrasts"]["S3-S4"]["core"]
        assert all(s[m]["diff_pp"] == t[m]["diff_pp"] for m in s), "selftest does not reproduce the D-113 points"
        print(json.dumps(res["registered"], indent=1, default=float), res["both_seeds"]["acl9"]["effect_seed43_minus_seed42"]["miss"])
        return
    keep = lambda r: {k: r["levels"][k] for k in ("S0", "S1", "S2", "S3", "S4")} | {k: r["contrasts"][k] for k in ("S3-S4", "S3-S1", "S3-S2")}  # noqa: E731
    now, was = keep(res["both_seeds"]["acl9"]), keep(old["acl9"]["granite"])
    res["seed42_reproduces_D113"] = json.loads(json.dumps(now, default=float)) == was
    res["serving_drift"] = drift()                               # amendment A1: before A.RD is redirected
    A.RD, A.ARMS = RD, {"granite": NEW}
    res["neutral"] = {"seed42": old["neutral"]["granite"], "seed43": A.neutral("granite")}
    (ROOT / "results/D114_analysis.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: res[k] for k in ("registered", "seed42_reproduces_D113", "serving_drift")}, indent=1, default=float))


if __name__ == "__main__":
    main()
