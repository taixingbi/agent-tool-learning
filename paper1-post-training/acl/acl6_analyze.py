"""Paper 1 ACL Tier 3 (D-109): the registered holdout analysis (reports/ACL6_preregistration.md). Run ONCE after the sealed
holdout is collected.

  .venv/bin/python -I paper1-post-training/acl/acl6_analyze.py            # -> results/ACL6_analysis.json
  .venv/bin/python -I paper1-post-training/acl/acl6_analyze.py --synthetic # self-test on simulated rows (no real outputs read)

Arms per family f in {qwen, granite} (rows from pt_eval; holdout = split "test" under results/pt_runs/acl6/sealed/,
calibration = cal rows under results/pt_runs/acl6/):
  R0 base + P0 | R1 R0 + frozen D-107 tau | R2 R0 + cal tau | R3 base + P2 (GEPA seed 0, selected) | R3b base + P3 (seed 1)
  R3c R3 + cal tau | P1 base + best existing prompt | PN0 / PN1 GEPA-native (descriptive) | R4 standard SFT (seed 42)
  R5 hard-negative SFT (seed 42) | R6 R4 + cal tau | R7 R5 + cal tau | R4b R5b R6b R7b the seed-43 adapters (replication)
Uncertainty: paired, request-clustered bootstrap (10,000; seed 109201), resampling the fixed CALL-request pool and the fixed
NO_CALL-request pool separately (prevalence-reweighted quantities are functions of the class-conditional estimates).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acl2_analyze import derive_m1, fit_tau, s1  # noqa: E402
from acl5_analyze import wauroc  # noqa: E402

D6 = ROOT / "data/processed/pt/acl6"
R6D = ROOT / "results/pt_runs/acl6"
OUT = ROOT / "results/ACL6_analysis.json"
B, SEED = 10_000, 109201
MME, MISS_TOL = 3.0, 5.0
PREV = (0.0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.0)
TAU_D107 = {"granite": 2.074421847373471, "qwen": 7.387394649592379}
FAMS = {"qwen": {"short": "q", "base": "t3_q", "hbase": "t3_q"}, "granite": {"short": "g", "base": "t3_g", "hbase": "t3_gh"}}   # Granite holdout served as t3_gh
OKO = ("correct_tool", "correct_no_call")
CALLED = ("correct_tool", "wrong_tool", "unnecessary_call")
COSTS = {"A_equal": (1, 1, 1), "B_missed_call_x3": (3, 1, 1), "C_false_call_x3": (1, 1, 3)}   # (miss, wrong tool / invalid, false call)
S1_NONE = -50.0
PRIMARY = [  # id, hypothesis, family, metric, x, y, direction (+1: y - x expected > 0; 0: two-sided), threshold
    ("H1q_forced", "H1", "qwen", "forced", "R0", "R3", +1, MME), ("H1q_auroc", "H1", "qwen", "auroc", "R0", "R3", +1, MME),
    ("H1g_forced", "H1", "granite", "forced", "R0", "R3", +1, MME), ("H1g_auroc", "H1", "granite", "auroc", "R0", "R3", +1, MME),
    ("H2q_bal", "H2", "qwen", "joint@0.5", "R2", "R6", +1, MME), ("H2g_bal", "H2", "granite", "joint@0.5", "R2", "R6", +1, MME),
    ("H3q_miss", "H3", "qwen", "miss", "R4", "R5", +1, MISS_TOL), ("H3g_miss", "H3", "granite", "miss", "R4", "R5", +1, MISS_TOL),
    ("H3q_int", "H3", "qwen", "auroc_int", "R4", "R5", 0, MME), ("H3g_int", "H3", "granite", "auroc_int", "R4", "R5", 0, MME),
]
H4_PAIRS = [("R4", "R5"), ("R6", "R7"), ("R0", "R3"), ("R0", "R2"), ("R0", "R1"), ("R0", "R5"), ("R0", "R4")]
H5_SET = ("R0", "R2", "R3", "R4", "R5", "R6", "R7")


def rows(p):
    return [json.loads(l) for l in open(p)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def classify(diff, ci, p_adj, direction, thr):
    """registered evidence classes; a significantly opposite-direction effect is NEVER 'supported' (D-108 amendment A1 lesson)"""
    if diff is None or p_adj is None:
        return "not run"
    if direction == 0:
        if p_adj < 0.05:
            return "supported" if abs(diff) >= thr else "significant, below the minimum meaningful effect"
        return "not supported (CI within the minimum meaningful effect)" if (ci[0] > -thr and ci[1] < thr) else "inconclusive"
    d, lo, hi = diff * direction, *(sorted((ci[0] * direction, ci[1] * direction)))
    if p_adj < 0.05 and d < 0:
        return "not supported (significant, opposite direction)"
    if p_adj < 0.05 and d >= thr:
        return "supported"
    if p_adj < 0.05:
        return "significant, below the minimum meaningful effect"
    if hi < thr:
        return "not supported (upper bound below the minimum meaningful effect)"
    return "inconclusive"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [None] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


class Design:
    """fixed item order, request clusters per class pool, and the bootstrap weight matrix"""

    def __init__(self, items):
        self.items = items
        self.ids = sorted(items)
        self.n = len(self.ids)
        self.tool = np.array([items[i]["label"] == "tool" for i in self.ids])
        pids = [items[i]["provenance"]["pid"] for i in self.ids]
        up = sorted(set(pids))
        pix = {p: k for k, p in enumerate(up)}
        self.req = np.array([pix[p] for p in pids])
        rcls = {}
        for p, t in zip(pids, self.tool):
            rcls[p] = t
        call_req = np.array([pix[p] for p in up if rcls[p]])
        nc_req = np.array([pix[p] for p in up if not rcls[p]])
        rng = np.random.default_rng(SEED)
        cnt = np.zeros((B, len(up)), np.float32)
        for pool in (call_req, nc_req):
            draw = rng.integers(0, len(pool), size=(B, len(pool)))
            for b in range(B):
                cnt[b] += np.bincount(pool[draw[b]], minlength=len(up)).astype(np.float32)
        self.W = cnt[:, self.req]                                  # B x n item weights
        self.n_call_req, self.n_nc_req = len(call_req), len(nc_req)

    def mask(self, pred):
        return np.array([bool(pred(self.items[i])) for i in self.ids])


def arm_vectors(D, J, F):
    """per-item indicator vectors for one arm (J: id -> joint row; F: id -> forced correctness or None)"""
    oc = [J[i]["outcome"] for i in D.ids]
    v = {"ok": np.array([o in OKO for o in oc], float), "ct": np.array([o == "correct_tool" for o in oc], float),
         "miss": np.array([o == "missed_call" for o in oc], float), "wrong": np.array([o in ("wrong_tool", "invalid_output") for o in oc], float),
         "called": np.array([o in CALLED for o in oc], float), "invalid": np.array([o == "invalid_output" for o in oc], float)}
    sc = [s1(J[i]) for i in D.ids]
    v["s1"] = np.array([S1_NONE if x is None else x for x in sc])
    v["s1_none"] = sum(x is None for x in sc)
    v["forced"] = np.array([float(F[i]) if F.get(i) is not None else np.nan for i in D.ids])
    return v


def wmean(W, x, m):
    """weighted mean of x over items in mask m, for the point (unit weights) and each bootstrap row"""
    xm = np.nan_to_num(x[m])
    pt = float(xm.mean()) if m.any() else float("nan")
    Wm = W[:, m]
    return pt, (Wm @ xm) / np.maximum(Wm.sum(1), 1e-9)


def metric(D, v, name, sub=None):
    """(point, bootstrap array) of a named metric on an item subset (sub: boolean mask over items, applied to both classes)"""
    s = np.ones(D.n, bool) if sub is None else sub
    t, n_ = s & D.tool, s & ~D.tool
    if name == "joint":
        return wmean(D.W, v["ok"], s)
    if name == "call_acc":
        return wmean(D.W, v["ct"], t)
    if name == "nocall_acc":
        return wmean(D.W, v["ok"], n_)
    if name == "miss":
        return wmean(D.W, v["miss"], t)
    if name == "wrong":
        return wmean(D.W, v["wrong"], t)
    if name == "call_recall":
        return wmean(D.W, v["called"], t)
    if name == "false_call":
        return wmean(D.W, v["called"], n_)
    if name == "call_rate":
        return wmean(D.W, v["called"], s)
    if name == "invalid":
        return wmean(D.W, v["invalid"], s)
    if name == "forced":
        m = t & ~np.isnan(v["forced"])
        return wmean(D.W, v["forced"], m)
    if name.startswith("joint@"):
        p = float(name[6:])
        a, ab = wmean(D.W, v["ct"], t)
        c, cb = wmean(D.W, v["ok"], n_)
        return (1 - p) * a + p * c, (1 - p) * ab + p * cb
    if name.startswith("cost_"):
        scen, p = name[5:].rsplit("@", 1)
        p = float(p)
        cm, cw, cf = COSTS[scen]
        mi, mib = wmean(D.W, v["miss"], t)
        wr, wrb = wmean(D.W, v["wrong"], t)
        fc, fcb = wmean(D.W, v["called"], n_)
        return (1 - p) * (cm * mi + cw * wr) + p * cf * fc, (1 - p) * (cm * mib + cw * wrb) + p * cf * fcb
    if name.startswith("precision@"):
        p = float(name[10:])
        a, ab = wmean(D.W, v["ct"], t)
        r, rb = wmean(D.W, v["called"], t)
        fc, fcb = wmean(D.W, v["called"], n_)
        f = lambda a_, r_, f_: ((1 - p) * a_) / np.maximum((1 - p) * r_ + p * f_, 1e-9)  # noqa: E731
        return float(f(a, r, fc)), f(ab, rb, fcb)
    if name == "auroc":
        idx = np.flatnonzero(s)
        pt, bs = wauroc(v["s1"][idx], D.tool[idx], D.W[:, idx])
        return pt, bs
    raise KeyError(name)


def summ(pt, bs, scale=100.0):
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return {"point": round(scale * pt, 3), "ci95": [round(scale * lo, 3), round(scale * hi, 3)]}


def contrast(D, vx, vy, name, sub=None):
    if name == "auroc_int":
        hard, rand = D.mask(lambda e: e["subtype"] == "hard"), D.mask(lambda e: e["subtype"] == "rand")
        a = [metric(D, v, "auroc", m) for v in (vx, vy) for m in (hard, rand)]
        pt = (a[2][0] - a[0][0]) - (a[3][0] - a[1][0])
        bs = (a[2][1] - a[0][1]) - (a[3][1] - a[1][1])
    else:
        (px, bx), (py, by) = metric(D, vx, name, sub), metric(D, vy, name, sub)
        pt, bs = py - px, by - bx
    p = min(1.0, 2 * min(np.mean(bs <= 0), np.mean(bs >= 0)))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return {"diff_pp": round(100 * pt, 3), "ci95": [round(100 * lo, 3), round(100 * hi, 3)], "p_boot": float(p)}


def joint_point(D, v, p):
    """unit-weight (point) prevalence-reweighted joint accuracy, without the bootstrap matrix"""
    return (1 - p) * float(v["ct"][D.tool].mean()) + p * float(v["ok"][~D.tool].mean())


def with_tau(J, F, tau):
    return derive_m1(J, F, tau)


def tau_for_rate(rows_, rate):
    """development-derived matched-call-rate operating point: the S1 threshold whose cal call rate is closest to `rate`"""
    sc = np.sort(np.array([S1_NONE if s1(r) is None else s1(r) for r in rows_]))
    k = int(round((1 - rate) * len(sc)))
    k = min(max(k, 0), len(sc) - 1)
    return float(sc[k])


def analyze(cfg, items, cal_items, synthetic=False):
    D = Design(items)
    res = {"decision": "D-109", "bootstrap": {"B": B, "seed": SEED, "call_requests": D.n_call_req, "nocall_requests": D.n_nc_req},
           "holdout_items": D.n, "levels": {}, "primary": {}, "hypotheses": {}, "taus": {}, "prevalence": {}, "subsets": {},
           "matched_rate": {}, "threshold_robustness": {}, "hidden_regressions": {}, "rank_reversals": {}, "consistency": {}}
    V = {}
    subsets = {"construction_rand": D.mask(lambda e: e["subtype"] == "rand"), "construction_hard": D.mask(lambda e: e["subtype"] == "hard"),
               **{f"k{k}": D.mask(lambda e, k=k: e["k"] == k) for k in (5, 20, 50)},
               **{f"track_{t}": D.mask(lambda e, t=t: e["track"] in (t, "nocall")) for t in ("seen_tool", "unseen_tool", "unseen_family")},
               **{f"nc_{s}": D.mask(lambda e, s=s: e["label"] == "tool" or e["provenance"]["source"] == s)
                  for s in ("when2call_train", "xlam_irrelevance")},
               "call_hard_flagged_ambiguous": D.mask(lambda e: e["label"] == "no_call" or (e["subtype"] == "hard" and e["provenance"]["flag_ambiguous"])),
               "call_hard_unflagged": D.mask(lambda e: e["label"] == "no_call" or (e["subtype"] == "hard" and not e["provenance"]["flag_ambiguous"]))}
    res["subset_sizes"] = {k: {"tool_items": int((m & D.tool).sum()), "nocall_items": int((m & ~D.tool).sum())} for k, m in subsets.items()}
    for fam, fc in cfg.items():
        J, F, CJ, CF = {}, {}, {}, {}
        for arm, a in fc["observed"].items():
            jr = {r["id"]: r for r in a["holdout"]}
            assert set(D.ids) <= set(jr), f"{fam}:{arm} incomplete holdout rows"
            J[arm] = {i: jr[i] for i in D.ids}
            F[arm] = {i: (jr[i].get("forced") in items[i]["gold"]) if jr[i].get("forced") not in (None, "INVALID") else
                      (False if jr[i].get("forced") == "INVALID" else None) for i in D.ids}
            if a.get("cal"):
                cr = {r["id"]: r for r in a["cal"]}
                assert set(cal_items) <= set(cr), f"{fam}:{arm} incomplete cal rows"
                CJ[arm] = [cr[i] for i in sorted(cal_items)]
                CF[arm] = {i: (cr[i].get("forced") in cal_items[i]["gold"]) if cr[i].get("forced") else None for i in cal_items}
        taus = {"R1": ("R0", TAU_D107[fam])}
        for base_arm, new in (("R0", "R2"), ("R3", "R3c"), ("R4", "R6"), ("R5", "R7"), ("R4b", "R6b"), ("R5b", "R7b"), ("P1", "P1c")):
            if base_arm in CJ:
                taus[new] = (base_arm, fit_tau(CJ[base_arm]))
        for new, (base_arm, t) in taus.items():
            if base_arm in J and t is not None:
                J[new], F[new] = with_tau(J[base_arm], F[base_arm], t), F[base_arm]
        res["taus"][fam] = {k: {"from": b, "tau": t} for k, (b, t) in taus.items()}
        for arm in J:
            V[(fam, arm)] = arm_vectors(D, J[arm], F[arm])
        lv = {}
        for arm in J:
            v = V[(fam, arm)]
            lv[arm] = {m: summ(*metric(D, v, m)) for m in ("joint", "call_acc", "nocall_acc", "miss", "wrong", "false_call", "call_rate",
                                                          "invalid", "forced", "auroc", "joint@0.5")}
            lv[arm]["s1_missing"] = v["s1_none"]
        res["levels"][fam] = lv
        # prevalence grid
        pv = {}
        for arm in J:
            v = V[(fam, arm)]
            pv[arm] = {str(p): {"joint": summ(*metric(D, v, f"joint@{p}")),
                                "precision": summ(*metric(D, v, f"precision@{p}")) if p < 1 else None,
                                **{f"cost_{c}": summ(*metric(D, v, f"cost_{c}@{p}")) for c in COSTS},
                                "auroc": None if p in (0.0, 1.0) else "prevalence-invariant (see levels)"} for p in PREV}
        res["prevalence"][fam] = pv
        # conditional subsets
        sb = {}
        for arm in ("R0", "R2", "R3", "R4", "R5", "R6", "R7"):
            if arm not in J:
                continue
            v = V[(fam, arm)]
            sb[arm] = {k: {m: summ(*metric(D, v, m, sub=msk)) for m in ("call_acc", "nocall_acc", "joint@0.5", "auroc", "forced", "miss")}
                       for k, msk in subsets.items()}
        res["subsets"][fam] = sb
        # matched call rate (deployable: cal-derived threshold at the cal CALL share; descriptive: holdout quantiles)
        cal_rate = float(np.mean([cal_items[i]["label"] == "tool" for i in cal_items]))
        mr = {"deployable_target_rate_from_cal": round(cal_rate, 4), "deployable": {}, "retrospective_descriptive_non_deployable": {}}
        for arm in ("R0", "R3", "R4", "R5", "P1"):
            if arm in CJ:
                t = tau_for_rate(CJ[arm], cal_rate)
                Jm = with_tau(J[arm], F[arm], t)
                vm = arm_vectors(D, Jm, F[arm])
                V[(fam, arm + "_mr")] = vm
                mr["deployable"][arm] = {"tau": t, **{m: summ(*metric(D, vm, m)) for m in ("joint", "call_acc", "nocall_acc", "call_rate", "joint@0.5")}}
            if arm in J:
                allrows = [J[arm][i] for i in D.ids]
                mr["retrospective_descriptive_non_deployable"][arm] = {}
                for rate in (0.4, 0.5, 0.6, 0.7):
                    t = tau_for_rate(allrows, rate)
                    vm = arm_vectors(D, with_tau(J[arm], F[arm], t), F[arm])
                    mr["retrospective_descriptive_non_deployable"][arm][str(rate)] = {m: round(100 * metric(D, vm, m)[0], 2)
                                                                                       for m in ("joint", "call_acc", "nocall_acc", "call_rate")}
        for x, y in (("R0", "R4"), ("R0", "R5"), ("R4", "R5"), ("R0", "R3")):
            if (fam, x + "_mr") in V and (fam, y + "_mr") in V:
                mr[f"{y}-{x}_deployable"] = {m: contrast(D, V[(fam, x + "_mr")], V[(fam, y + "_mr")], m) for m in ("joint", "call_acc", "joint@0.5")}
        res["matched_rate"][fam] = mr
        # threshold robustness: native, D-107, cal, prevalence-adjusted (descriptive), oracle (descriptive upper bound)
        tr = {}
        pi_cal = 1 - cal_rate
        for arm in ("R0", "R4", "R5", "R3"):
            if arm not in J or arm not in CJ:
                continue
            tc = fit_tau(CJ[arm])
            allrows = [J[arm][i] for i in D.ids]
            scs = sorted({S1_NONE if s1(r) is None else s1(r) for r in allrows})
            grid = [-1e9] + scs[::max(1, len(scs) // 400)]
            o = {}
            for p in PREV[1:-1]:
                adj = tc - math.log((1 - p) / p) + math.log((1 - pi_cal) / pi_cal)
                va = arm_vectors(D, with_tau(J[arm], F[arm], adj), F[arm])
                best = max(grid, key=lambda t: joint_point(D, arm_vectors(D, with_tau(J[arm], F[arm], t), F[arm]), p))
                vo = arm_vectors(D, with_tau(J[arm], F[arm], best), F[arm])
                o[str(p)] = {"native": round(100 * joint_point(D, V[(fam, arm)], p), 2),
                             "d107_tau": round(100 * joint_point(D, arm_vectors(D, with_tau(J[arm], F[arm], TAU_D107[fam]), F[arm]), p), 2),
                             "cal_tau": round(100 * joint_point(D, arm_vectors(D, with_tau(J[arm], F[arm], tc), F[arm]), p), 2),
                             "prevalence_adjusted_tau": round(adj, 4),
                             "prevalence_adjusted_tau_descriptive": round(100 * joint_point(D, va, p), 2),
                             "oracle_tau": round(best, 4), "oracle_tau_descriptive_upper_bound": round(100 * joint_point(D, vo, p), 2)}
            tr[arm] = o
        res["threshold_robustness"][fam] = tr
    # primary contrasts, Holm over the ten
    raw = []
    for pid, h, fam, m, x, y, d, thr in PRIMARY:
        if (fam, x) in V and (fam, y) in V:
            c = contrast(D, V[(fam, x)], V[(fam, y)], m)
            res["primary"][pid] = dict(c, hypothesis=h, family=fam, metric=m, x=x, y=y, direction=d, threshold=thr)
            raw.append((pid, c["p_boot"]))
    adj = holm([p for _, p in raw])
    for (pid, _), a in zip(raw, adj):
        c = res["primary"][pid]
        c["p_holm"] = a
        c["class"] = classify(c["diff_pp"], c["ci95"], a, c["direction"], c["threshold"])
    # H4 hidden regressions (registered existence rule) + E5 catalogue
    for fam in cfg:
        hr = {}
        for x, y in H4_PAIRS:
            if (fam, x) in V and (fam, y) in V:
                cj = contrast(D, V[(fam, x)], V[(fam, y)], "joint")
                cb = contrast(D, V[(fam, x)], V[(fam, y)], "joint@0.5")
                cc = contrast(D, V[(fam, x)], V[(fam, y)], "call_acc")
                cn = contrast(D, V[(fam, x)], V[(fam, y)], "nocall_acc")
                ca = contrast(D, V[(fam, x)], V[(fam, y)], "auroc")
                hidden = cj["diff_pp"] >= -1.0 and cc["diff_pp"] <= -MISS_TOL and cc["ci95"][1] < 0
                hr[f"{y}-{x}"] = {"joint_natural": cj, "joint@0.5": cb, "call_acc": cc, "nocall_acc": cn, "auroc": ca,
                                  "hidden_missed_call_regression": bool(hidden)}
        res["hidden_regressions"][fam] = hr
    # H5 rank reversals (prevalence 0.1 vs 0.9; conditional: rand vs hard construction, seen vs unseen-family track)
    for fam in cfg:
        rv = []
        arms = [a for a in H5_SET if (fam, a) in V]
        for i, x in enumerate(arms):
            for y in arms[i + 1:]:
                for lab, (m1, s1_), (m2, s2_) in (("prevalence 0.1 vs 0.9", ("joint@0.1", None), ("joint@0.9", None)),
                                                  ("construction rand vs hard (joint@0.5)", ("joint@0.5", subsets["construction_rand"]), ("joint@0.5", subsets["construction_hard"])),
                                                  ("seen vs unseen-family (joint@0.5)", ("joint@0.5", subsets["track_seen_tool"]), ("joint@0.5", subsets["track_unseen_family"]))):
                    a = contrast(D, V[(fam, x)], V[(fam, y)], m1, s1_)
                    b = contrast(D, V[(fam, x)], V[(fam, y)], m2, s2_)
                    sig = lambda c: c["ci95"][0] > 0 or c["ci95"][1] < 0  # noqa: E731
                    if sig(a) and sig(b) and (a["diff_pp"] > 0) != (b["diff_pp"] > 0):
                        rv.append({"pair": f"{y}-{x}", "shift": lab, "first": a, "second": b})
        res["rank_reversals"][fam] = rv
    # H6 consistency checks (sign agreement)
    checks = []
    for pid, h, fam, m, x, y, d, thr in PRIMARY:
        other = "granite" if fam == "qwen" else "qwen"
        if fam == "qwen" and pid in res["primary"] and pid.replace("q_", "g_") in res["primary"]:
            a, b = res["primary"][pid]["diff_pp"], res["primary"][pid.replace("q_", "g_")]["diff_pp"]
            checks.append({"check": f"{pid} family sign", "agree": (a > 0) == (b > 0)})
        rep = {"R3": "R3b", "R4": "R4b", "R5": "R5b", "R6": "R6b", "R2": "R2"}
        xr, yr = rep.get(x, x), rep.get(y, y)
        if (xr, yr) != (x, y) and (fam, xr) in V and (fam, yr) in V and pid in res["primary"]:
            c2 = contrast(D, V[(fam, xr)], V[(fam, yr)], m)
            checks.append({"check": f"{pid} seed replicate ({yr} vs {xr})", "agree": (c2["diff_pp"] > 0) == (res["primary"][pid]["diff_pp"] > 0),
                           "replicate": c2})
        del other
    res["consistency"] = {"checks": checks, "agree_share": round(np.mean([c["agree"] for c in checks]), 3) if checks else None}
    res["hypotheses"] = decide(res, cfg)
    return res


def decide(res, cfg):
    P = res["primary"]
    cls = lambda k: P.get(k, {}).get("class", "not run")  # noqa: E731
    sup = lambda k: cls(k) == "supported"  # noqa: E731
    out = {}
    fam_h1 = {f: sup(f"H1{f[0]}_forced") or sup(f"H1{f[0]}_auroc") for f in ("qwen", "granite")}
    pos_small = all(cls(k).startswith("significant") for k in ("H1q_forced", "H1g_forced"))
    if all(fam_h1.values()):
        out["H1"] = "supported"
    elif any(fam_h1.values()) or pos_small:
        out["H1"] = "partially supported"
    elif all(cls(k).startswith("not supported") for k in ("H1q_forced", "H1q_auroc", "H1g_forced", "H1g_auroc")):
        out["H1"] = "not supported"
    else:
        out["H1"] = "inconclusive"
    s2 = [sup("H2q_bal"), sup("H2g_bal")]
    out["H2"] = "supported" if all(s2) else ("partially supported" if any(s2) else
                ("not supported" if all(cls(k).startswith("not supported") for k in ("H2q_bal", "H2g_bal")) else "inconclusive"))
    s3 = [sup(k) for k in ("H3q_miss", "H3g_miss", "H3q_int", "H3g_int")]
    if (s3[2] and s3[3]) or (s3[0] and s3[1] and (s3[2] or s3[3])):
        out["H3"] = "supported"
    elif any(s3):
        out["H3"] = "partially supported"
    elif all(cls(k).startswith("not supported") for k in ("H3q_miss", "H3g_miss", "H3q_int", "H3g_int")):
        out["H3"] = "not supported"
    else:
        out["H3"] = "inconclusive"
    h4 = [any(v["hidden_missed_call_regression"] for v in res["hidden_regressions"].get(f, {}).values()) for f in cfg]
    out["H4"] = "supported" if h4 and all(h4) else ("partially supported" if any(h4) else "not supported")
    h5 = [bool(res["rank_reversals"].get(f)) for f in cfg]
    out["H5"] = "supported" if h5 and all(h5) else ("partially supported" if any(h5) else "not supported")
    a = res["consistency"]["agree_share"]
    out["H6"] = "inconclusive" if a is None else ("supported" if a >= 0.8 else ("partially supported" if a >= 0.5 else "not supported"))
    # registered decision rule (preregistration §9)
    complete = all(("R3" in cfg[f]["observed"] and "R3b" in cfg[f]["observed"]) for f in cfg) and len(cfg) == 2
    main = out["H2"] in ("supported", "partially supported") or out["H4"] in ("supported", "partially supported")
    if not main:
        dec = "NO-GO for the proposed manuscript framing"
    elif complete and out["H2"] == "supported" and out["H4"] == "supported" and out["H6"] == "supported":
        dec = "GO for ACL manuscript preparation"
    else:
        dec = "CONDITIONAL GO"
    out["decision_rule_outcome"] = dec
    out["gepa_coverage_complete"] = complete
    return out


def semantic_flagged():
    """registered before inference: holdout requests with bge-m3 cosine >= 0.90 to a checkpoint-training request or to a
    project-history evaluation request (results/ACL6_contamination.json) are excluded from the PRIMARY analysis"""
    d = json.loads((ROOT / "results/ACL6_contamination.json").read_text())["holdout_semantic_flags"]
    return set(d["pids_ckpt"]) | set(d["pids_history"])


def load_cfg():
    items = {e["id"]: e for e in rows(D6 / "holdout.jsonl")}
    cal = {e["id"]: e for e in rows(D6 / "cal.jsonl")}
    cfg = {}
    for fam, f in FAMS.items():
        s, b, hb = f["short"], f["base"], f["hbase"]
        spec = {"R0": ("B", "P0"), "R3": ("B", "P2"), "R3b": ("B", "P3"), "P1": ("B", "P1"), "PN0": ("B", "PN0"), "PN1": ("B", "PN1"),
                "R4": (f"{s}_m3", "sft"), "R5": (f"{s}_m4", "sft"), "R4b": (f"{s}_m3s43", "sft"), "R5b": (f"{s}_m4s43", "sft")}
        obs = {}
        for arm, (model, tag) in spec.items():
            hp = R6D / "sealed" / f"t3h_{tag}.{hb if model == 'B' else model}.R_name.test.jsonl"
            cp = R6D / f"t3c_{tag}.{b if model == 'B' else model}.R_name.dev.jsonl"
            if hp.exists():
                obs[arm] = {"holdout": rows(hp), "cal": rows(cp) if cp.exists() else None, "files": [str(hp.relative_to(ROOT))]}
        if obs:
            cfg[fam] = {"observed": obs}
    return cfg, items, cal


def synthetic_cfg(items, cal):
    """simulated rows with known structure, for the self-test only"""
    rng = np.random.default_rng(7)

    def sim(its, acc_t, acc_n, sep):
        out = []
        for i, e in sorted(its.items()):
            if e["label"] == "tool":
                u = rng.random()
                o = "correct_tool" if u < acc_t else ("missed_call" if u < acc_t + (1 - acc_t) / 2 else "wrong_tool")
                lp = rng.normal(sep, 2)
            else:
                o = "correct_no_call" if rng.random() < acc_n else "unnecessary_call"
                lp = rng.normal(0, 2)
            pc = 1 / (1 + math.exp(-lp))
            out.append({"id": i, "label": e["label"], "outcome": o, "p_call": pc, "p_nc": 1 - pc,
                        "forced": e["gold"][0] if (e["label"] == "tool" and rng.random() < acc_t + 0.1) else e["candidates"][0]["tool_id"]})
        return out
    cfg = {}
    for fam in FAMS:
        obs = {}
        for arm, (a, n_, s) in {"R0": (.6, .6, 1), "R3": (.62, .6, 1.1), "R3b": (.61, .6, 1.0), "P1": (.6, .62, 1), "R4": (.75, .7, 2),
                                "R5": (.6, .9, 2.3), "R4b": (.74, .7, 2), "R5b": (.62, .88, 2.2)}.items():
            obs[arm] = {"holdout": sim(items, a, n_, s), "cal": sim(cal, a, n_, s)}
        cfg[fam] = {"observed": obs}
    return cfg


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    global B
    if a.synthetic:
        B = 400
        items = {e["id"]: e for e in rows(D6 / "holdout.jsonl")}
        cal = {e["id"]: e for e in rows(D6 / "cal.jsonl")}
        for e in items.values():          # never use real outputs; items only
            pass
        res = analyze(synthetic_cfg(items, cal), items, cal, synthetic=True)
        print(json.dumps({"hypotheses": res["hypotheses"], "primary": {k: (v["diff_pp"], v["class"]) for k, v in res["primary"].items()}}, indent=1))
        return 0
    freeze = json.loads((ROOT / "results/ACL6_freeze.json").read_text())
    bad = [p for p, h in freeze["files"].items() if sha(ROOT / p) != h]
    assert not bad, f"frozen files changed: {bad}"
    cfg, items, cal = load_cfg()
    flagged = semantic_flagged()
    clean = {i: e for i, e in items.items() if e["provenance"]["pid"] not in flagged}
    res = analyze(cfg, clean, cal)
    res["primary_population"] = {"name": "semantic-clean holdout (registered primary)", "excluded_requests": len(flagged),
                                 "items": len(clean)}
    full = analyze(cfg, items, cal)
    res["sensitivity_full_holdout"] = {"items": len(items), "primary": full["primary"], "hypotheses": full["hypotheses"],
                                       "levels": full["levels"]}
    res["freeze_mismatches"] = bad
    res["inputs"] = {f: {arm: v["files"] for arm, v in c["observed"].items()} for f, c in cfg.items()}
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({"hypotheses": res["hypotheses"], "primary": {k: (v["diff_pp"], v["ci95"], v["class"]) for k, v in res["primary"].items()}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
