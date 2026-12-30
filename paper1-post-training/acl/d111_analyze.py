"""Paper 1 D-111: registered analysis of the GRPO study (reports/D111_preregistration.md §7-§11). Run ONCE after collection.

  .venv/bin/python -I paper1-post-training/acl/d111_analyze.py               # -> results/D111_analysis.json
  .venv/bin/python -I paper1-post-training/acl/d111_analyze.py --synthetic   # self-test on simulated rows (no real outputs)

Confirmatory: the fresh sealed ACL-8 holdout (primary population = clusters not flagged by results/D111_contamination.json),
calibration = ACL-8 cal. Descriptive only (spent): ACL-7 holdout and API-Bank test (D-110 primary populations; API-Bank was
evaluated twice in D-110, amendment A3), ACL-1 dev. Arms: G0 base | G1 / G2 the merged D-107 standard / hard-negative SFT
starts | G3 / G4 / G5 GRPO (chosen reward) from G0 / G1 / G2 | G5R0 (reward R0) | G5s43 (seed 43) | P2 GEPA prompt on G0 |
A1 / A2 the unmerged D-107 adapters (merge check) | X+t = X with the cal-fitted threshold | X_mr = X at the matched-call-rate
rule. Metric, contrast, class and Holm functions are those of acl6_analyze.py and d110_analyze.py (frozen, unchanged).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
from acl2_analyze import fit_tau  # noqa: E402

PT = ROOT / "data/processed/pt"
RD = ROOT / "results/pt_runs/d111"
OUT = ROOT / "results/D111_analysis.json"
B, SEED = 10_000, 111201
PREV = tuple(round(0.1 * i, 1) for i in range(1, 10))
MME, FC_TOL, HR_DROP = 3.0, 5.0, 5.0
ARMS = {"G0": ("d111_base", ""), "G1": ("d111_std", ""), "G2": ("d111_hnf", ""), "G3": ("g3", ""), "G4": ("g4", ""),
        "G5": ("g5", ""), "G5R0": ("g5r0", ""), "G5s43": ("g5s43", ""), "P2": ("d111_base", "_P2"), "A1": ("q_m3", ""),
        "A2": ("q_m4", ""), "G3inc": ("g3_inc", ""), "G4inc": ("g4_inc", ""), "G5inc": ("g5_inc", ""), "G5R0inc": ("g5r0_inc", ""),
        "G5s43inc": ("g5s43_inc", "")}
# dataset -> (test tag, test split file, cal tag or None, contamination file / set name, test rows sealed?)
DS = {"acl8": ("d111h", PT / "acl8/holdout.jsonl", "d111c", ("D111", "acl8"), True),
      "acl7": ("d111_a7", PT / "acl7/holdout.jsonl", None, ("D110", "acl7"), True),
      "apibank": ("d111_ab", PT / "d110/apibank_test.jsonl", None, ("D110", "apibank"), True),
      "dev": ("d111_dev", PT / "acl1/dev.jsonl", None, None, False)}
PAIRS = [("G2", "G5"), ("G1", "G4"), ("G0", "G3")]
PRIM_METRICS = [("miss", "miss", -1, MME), ("fc", "false_call", 0, FC_TOL), ("forced", "forced", +1, MME), ("auroc", "auroc", +1, MME),
                ("mr", "joint", +1, MME), ("vt", "joint", +1, MME)]
LEVELS = ("joint", "call_acc", "nocall_acc", "miss", "false_call", "call_rate", "forced", "auroc", "invalid")


class Design(D10.Design):
    pass


def rows_of(ds, arm, which):
    tag, _, ctag, _, sealed = DS[ds]
    model, suf = ARMS[arm]
    if which == "test":
        split = "dev" if ds == "dev" else "test"
        p = (RD / "sealed" if sealed else RD) / f"{tag}{suf}.{model}.R_name.{split}.jsonl"
    else:
        if ctag is None:
            return None
        p = RD / f"{ctag}{suf}.{model}.R_name.dev.jsonl"
    return A6.rows(p) if p.exists() else None


def items_of(ds):
    raw = A6.rows(DS[ds][1])
    assert len({e["id"] for e in raw}) == len(raw), f"{ds}: duplicate item ids"
    items = {e["id"]: e for e in raw if e.get("subtype") != "native"}
    for e in items.values():   # ACL-1 dev items: one cluster per request (no twin)
        e.setdefault("provenance", {}).setdefault("pid", e["id"])
    flagged = set()
    if DS[ds][3]:
        dec, name = DS[ds][3]
        flagged = set(json.loads((ROOT / f"results/{dec}_contamination.json").read_text())["sets"][name]["excluded_pids"])
    clean = {i: e for i, e in items.items() if e["provenance"]["pid"] not in flagged}
    return clean, len(flagged)


def fc_class(c, p_adj):
    d, lo, hi = c["diff_pp"], *c["ci95"]
    if p_adj < 0.05 and d >= FC_TOL:
        return "regression"
    if hi < FC_TOL:
        return "within tolerance"
    if p_adj < 0.05 and d > 0:
        return "increase below tolerance"
    return "inconclusive"


def build(ds, obs, items, cal_items):
    D = Design(items)
    J, F, CJ, V = {}, {}, {}, {}
    res = {"items": D.n, "clusters": D.n_clusters, "arms": [], "incomplete_rows": [], "levels": {}, "prevalence": {}, "taus": {}}
    for arm, a in obs.items():
        jr = {r["id"]: r for r in a["test"]}
        if not set(D.ids) <= set(jr):
            res["incomplete_rows"].append(arm)
            continue
        J[arm] = {i: jr[i] for i in D.ids}
        F[arm] = {i: (jr[i].get("forced") in items[i]["gold"]) if jr[i].get("forced") not in (None, "INVALID") else
                  (False if jr[i].get("forced") == "INVALID" else None) for i in D.ids}
        if a.get("cal") and cal_items:
            cr = {r["id"]: r for r in a["cal"]}
            if all(i in cr for i in cal_items):
                CJ[arm] = [cr[i] for i in sorted(cal_items)]
    for arm in list(J):
        V[arm] = A6.arm_vectors(D, J[arm], F[arm])
        if arm in CJ:
            t = fit_tau(CJ[arm])
            res["taus"][arm + "+t"] = t
            V[arm + "+t"] = A6.arm_vectors(D, A6.with_tau(J[arm], F[arm], t), F[arm])
            rate = float(np.mean([cal_items[i]["label"] == "tool" for i in sorted(cal_items)]))
            tm = A6.tau_for_rate(CJ[arm], rate)
            res["taus"][arm + "_mr"] = tm
            V[arm + "_mr"] = A6.arm_vectors(D, A6.with_tau(J[arm], F[arm], tm), F[arm])
    res["arms"] = sorted(V)
    res["levels"] = {arm: {m: A6.summ(*A6.metric(D, V[arm], m)) for m in LEVELS} for arm in V}
    res["prevalence"] = {arm: {str(p): A6.summ(*A6.metric(D, V[arm], f"joint@{p}")) for p in PREV} for arm in V}
    return D, J, F, V, res


def analyze_ds(ds, obs, items, cal_items, confirmatory):
    D, J, F, V, res = build(ds, obs, items, cal_items)
    C = lambda x, y, m, sub=None: A6.contrast(D, V[x], V[y], m, sub)  # noqa: E731
    have = lambda *a: all(x in V for x in a)  # noqa: E731
    prim = {}
    for x, y in PAIRS:
        for key, m, direc, thr in PRIM_METRICS:
            xx, yy = (x + "_mr", y + "_mr") if key == "mr" else ((x + "+t", y) if key == "vt" else (x, y))
            if have(xx, yy):
                prim[f"{ds}.{y}.{key}"] = dict(C(xx, yy, m), pair=f"{y}-{x}", key=key, metric=m, x=xx, y=yy, direction=direc, threshold=thr)
    res["primary_like"] = prim
    # H3: hidden regressions of each GRPO arm vs its start and vs base (descriptive)
    hr = {}
    for x, y in PAIRS + [("G0", "G4"), ("G0", "G5"), ("G0", "G1"), ("G0", "G2"), ("G2", "G5R0"), ("G2", "G5s43")]:
        if have(x, y):
            cs = {m: C(x, y, m) for m in ("joint", "call_acc", "nocall_acc", "miss", "false_call", "forced", "auroc", "call_rate")}
            drops = [m for m in ("call_acc", "nocall_acc") if cs[m]["diff_pp"] <= -HR_DROP and cs[m]["ci95"][1] < 0]
            cs["hidden_regression"] = bool(cs["joint"]["diff_pp"] >= 0 and drops)
            cs["declining_class"] = drops
            hr[f"{y}-{x}"] = cs
    res["hidden_regression"] = hr
    # H4: prevalence rankings, crossover points, ends tests, list construction and tracks
    rank_arms = [a for a in ("G0", "G1", "G2", "G3", "G4", "G5", "P2", "G0+t", "G1+t", "G2+t") if a in V]
    res["rankings"] = {str(p): sorted(rank_arms, key=lambda a: -A6.joint_point(D, V[a], p)) for p in PREV}
    ends = {}
    for x, y in (("G4", "G5"), ("G2", "G5"), ("G1", "G4"), ("G1", "G5"), ("G0", "G3")):
        if have(x, y):
            e = {f"joint@{p}": C(x, y, f"joint@{p}") for p in (0.1, 0.9)}
            lo, hi = e["joint@0.1"], e["joint@0.9"]
            e["reversal"] = bool(lo["p_boot"] < 0.05 and hi["p_boot"] < 0.05 and np.sign(lo["diff_pp"]) != np.sign(hi["diff_pp"]))
            pts = [(p, A6.joint_point(D, V[y], p) - A6.joint_point(D, V[x], p)) for p in [round(0.01 * k, 2) for k in range(0, 101)]]
            e["crossover_prevalence"] = [p for (p, a), (_, b) in zip(pts, pts[1:]) if np.sign(a) != np.sign(b) and a != 0]
            ends[f"{y}-{x}"] = e
    res["ends"] = ends
    subs = {}
    if any(e.get("subtype") in ("rand", "hard") for e in items.values()):
        subs.update({k: D.mask(lambda e, k=k: e["subtype"] == k) for k in ("rand", "hard")})
    tracks = sorted({e["track"] for e in items.values() if e["label"] == "tool"})
    if ds != "dev":
        subs.update({f"track_{t}": D.mask(lambda e, t=t: e["track"] == t) for t in tracks})
    subs.update({f"k{k}": D.mask(lambda e, k=k: e["k"] == k) for k in sorted({e["k"] for e in items.values()})})
    res["subsets"] = {}
    for k, msk in subs.items():
        if not (msk & D.tool).any() or not (msk & ~D.tool).any():
            continue
        s = {arm: {m: A6.summ(*A6.metric(D, V[arm], m, sub=msk)) for m in ("call_acc", "nocall_acc", "miss", "false_call", "auroc", "forced", "joint@0.5")}
             for arm in ("G0", "G1", "G2", "G3", "G4", "G5", "G5R0") if arm in V}
        for x, y in PAIRS + [("G4", "G5")]:
            if have(x, y):
                s[f"{y}-{x}"] = {m: C(x, y, m, msk) for m in ("miss", "false_call", "auroc", "forced", "joint@0.1", "joint@0.9")}
        res["subsets"][k] = s
    # secondary contrasts
    sec = {}
    for x, y, ms in (("G5R0", "G5", ("miss", "false_call", "joint", "forced", "auroc", "call_rate")),
                     ("G2", "G5R0", ("miss", "false_call", "joint", "forced", "auroc", "call_rate")),
                     ("G2", "G5s43", ("miss", "false_call", "joint", "forced", "auroc")),
                     ("G5", "G4", ("joint", "miss", "false_call", "forced", "auroc")), ("G1", "G3", ("joint", "forced", "auroc", "call_acc", "nocall_acc")),
                     ("G2", "G3", ("joint", "forced", "auroc", "call_acc", "nocall_acc")), ("G0", "P2", ("joint", "forced", "auroc", "call_acc", "nocall_acc")),
                     ("G2+t", "G5+t", ("joint",)), ("G1+t", "G4+t", ("joint",)), ("G0+t", "G3+t", ("joint",)),
                     ("G2_mr", "G5s43_mr", ("joint",)), ("G1", "A1", ("joint", "forced", "auroc")), ("G2", "A2", ("joint", "forced", "auroc"))):
        if have(x, y):
            sec[f"{y}-{x}"] = {m: C(x, y, m) for m in ms}
    for x, y in PAIRS:   # oracle-matched (diagnostic, not deployable): X thresholded to Y's observed holdout call rate
        if have(x, y):
            rate = float(V[y]["called"].mean())
            t = A6.tau_for_rate(list(J[x].values()), rate)
            vo = A6.arm_vectors(D, A6.with_tau(J[x], F[x], t), F[x])
            sec[f"{y}-{x}@oracle_rate"] = {m: A6.contrast(D, vo, V[y], m) for m in ("joint", "call_acc", "nocall_acc")}
            sec[f"{y}-{x}@oracle_rate"]["rate"] = rate
    for x, y in (("G1", "A1"), ("G2", "A2")):   # merge check: prediction agreement of merged vs adapter serving
        if have(x, y):
            sec[f"agreement_{y}_{x}"] = float(np.mean([J[x][i]["pred"] == J[y][i]["pred"] for i in D.ids]))
    res["secondary"] = sec
    return res, prim


def decide(prim):
    cls = {k: v["class"] for k, v in prim.items()}
    out = {"H1": {}, "H2": {}, "H5": {}}
    for x, y in PAIRS:
        f, a = cls.get(f"acl8.{y}.forced", "not run"), cls.get(f"acl8.{y}.auroc", "not run")
        out["H1"][y] = "supported" if "supported" in (f, a) else (
            "not supported" if f.startswith("not supported") and a.startswith("not supported") else
            ("not run" if f == a == "not run" else "inconclusive"))
        out["H5"][y] = cls.get(f"acl8.{y}.mr", "not run")
    run = {k: v for k, v in out["H1"].items() if v != "not run"}
    sup = [k for k, v in run.items() if v == "supported"]
    out["H1"]["overall"] = ("supported" if run and len(sup) == len(run) and len(run) == 3 else "partially supported" if sup else
                            "not supported" if run and all(v == "not supported" for v in run.values()) else "inconclusive")
    m, fc = cls.get("acl8.G5.miss", "not run"), cls.get("acl8.G5.fc", "not run")
    if m == "supported":
        h2 = "supported" if fc == "within tolerance" else "recovery with a false-call cost"
    elif m == "not run":
        h2 = "not run"
    else:
        h2 = m
    mr, au = cls.get("acl8.G5.mr", "not run"), cls.get("acl8.G5.auroc", "not run")
    threshold_like = all(not c.startswith("supported") for c in (mr, au))
    out["H2"] = {"class": h2, "miss": m, "false_call": fc, "threshold_like": threshold_like}
    return out


def research_decision(fin, sec, s43_present):
    disc = [y for y in ("G3", "G4", "G5") if fin["H1"].get(y) == "supported" or fin["H5"].get(y) == "supported"]
    if not disc:
        return {"decision": "NO-GO for further GRPO expansion", "why": "H1 and H5 are not supported for any GRPO arm (call propensity only)"}
    g5_pos = fin["H2"]["class"] == "supported" or fin["H5"].get("G5") == "supported"
    if g5_pos and not s43_present:
        return {"decision": "CONDITIONAL GO", "why": "G5 effect supported at seed 42; seed 43 replication not run"}
    if g5_pos and s43_present:
        c = sec.get("G5s43-G2", {})
        rep = bool(c) and c["miss"]["diff_pp"] < 0 and c["miss"]["ci95"][1] < 0
        return {"decision": "GO" if rep else "CONDITIONAL GO", "why": "seed-43 replication " + ("agrees" if rep else "does not agree")}
    return {"decision": "GO", "why": f"discrimination / matched-rate effects for {disc}; G5 pattern bounded"}


def load(ds, synthetic):
    items, nflag = items_of(ds)
    cal_items = {e["id"]: e for e in A6.rows(PT / "acl8/cal.jsonl")} if DS[ds][2] else None
    if synthetic:
        cal = cal_items or {}
        syn = A6.synthetic_cfg(items, cal) if cal else A6.synthetic_cfg(items, dict(list(items.items())[:200]))
        o = syn["qwen"]["observed"]
        m = {"G0": "R0", "G1": "R4", "G2": "R5", "G3": "R4", "G4": "R4", "G5": "R4", "G5R0": "R5", "P2": "R0"}
        obs = {arm: {"test": o[k]["holdout"], "cal": o[k]["cal"] if cal else None} for arm, k in m.items()}
        return obs, items, cal_items, nflag
    obs = {}
    for arm in ARMS:
        t = rows_of(ds, arm, "test")
        if t is not None:
            obs[arm] = {"test": t, "cal": rows_of(ds, arm, "cal")}
    return obs, items, cal_items, nflag


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    global B
    if a.synthetic:
        B = 300
        D10.B = B
    else:
        D10.B, D10.SEED = B, SEED                  # the D-110 cluster Design reads its module constants
        fr = json.loads((ROOT / "results/D111_freeze.json").read_text())
        bad = [p for p, h in fr["files"].items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
        assert not bad, f"frozen files changed: {bad}"
    D10.SEED = SEED
    res = {"decision": "D-111", "bootstrap": {"B": B, "seed": SEED, "unit": "cluster (request; CALL item and gold-removed twin together)"},
           "datasets": {}, "primary": {}}
    raw = []
    for ds in (("acl8",) if a.synthetic else DS):
        obs, items, cal_items, nflag = load(ds, a.synthetic)
        if not obs:
            res["datasets"][ds] = {"not_run": True}
            continue
        r, prim = analyze_ds(ds, obs, items, cal_items, ds == "acl8")
        r["excluded_clusters"] = nflag
        r["confirmatory"] = ds == "acl8"
        res["datasets"][ds] = r
        if ds == "acl8":
            for k, c in prim.items():
                res["primary"][k] = c
                raw.append((k, c["p_boot"]))
    adj = A6.holm([p for _, p in raw])
    for (k, _), q in zip(raw, adj):
        c = res["primary"][k]
        c["p_holm"] = q
        c["class"] = fc_class(c, q) if c["key"] == "fc" else A6.classify(c["diff_pp"], c["ci95"], q, c["direction"], c["threshold"])
    res["n_primary"] = len(raw)
    res["findings"] = decide(res["primary"])
    sec8 = res["datasets"].get("acl8", {}).get("secondary", {})
    res["research_decision_rule"] = research_decision(res["findings"], sec8, "G5s43" in res["datasets"].get("acl8", {}).get("arms", []))
    if a.synthetic:
        print(json.dumps({"n_primary": res["n_primary"], "findings": res["findings"], "rule": res["research_decision_rule"],
                          "classes": {k: v["class"] for k, v in res["primary"].items()}}, indent=1))
        return 0
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({"findings": res["findings"], "rule": res["research_decision_rule"],
                      "primary": {k: (v["diff_pp"], v["ci95"], round(v["p_holm"], 4), v["class"]) for k, v in res["primary"].items()}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
