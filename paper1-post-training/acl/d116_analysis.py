"""Paper 1 D-116 (exploratory): does the size of the effect follow the list cue item by item, what do the models read, and can it be repaired without
retraining? Plan: reports/D116_analysis_plan.md (A1 to A7).

  .venv/bin/python -I paper1-post-training/acl/d116_analysis.py      # -> results/D116_analysis.json (about 1 minute; needs d116_features.py)
"""
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RUNS, B, SEED = ROOT / "results/pt_runs", 2000, 116001
X = ("k", "hub_top40", "jac_hub", "req_max", "req_second", "req_mean")
RUN = {"qwen_42": ("q_s3", "q_s4", "q_m3", "q_m4", "q_s5"), "qwen_43": ("q_s3s43", "q_s4s43", "q_m3s43", "q_m4s43", "q_s5s43"),
       "granite_42": ("g_s3", "g_s4", "g_m3", "g_m4", None), "granite_43": ("g_s3s43", "g_s4s43", "g_m3s43", "g_m4s43", None)}
ARM = ("balanced", "cue_kept", "standard", "original_hn", "no_near_miss")
TAG = {"I5": ("d113h",), "I3": ("d113_a7", "d110i"), "API-Bank": ("d113_ab", "d110a"), "I4cal": ("d113c",), "I2": ("t3h_sft",), "BFCL": ("t2_bfcl",), "MetaTool": ("t2_mt",), "When2Call": ("t2_w2c",)}
CORE = ("seen_tool", "unseen_tool", "unseen_family", "apibank")
FE = None


def feats():
    global FE
    if FE is None:
        FE = json.loads((ROOT / "data/processed/pt/d116/features.json").read_text())
    return FE


def rows(ds, model):
    for d in ("d113", "d114", "d110", "acl6", "acl5"):
        for t in TAG[ds]:
            for p in (RUNS / d / "sealed" / f"{t}.{model}.R_name.test.jsonl", RUNS / d / f"{t}.{model}.R_name.dev.jsonl"):
                if p.exists():
                    return {r["id"]: r for r in map(json.loads, open(p))}
    return None


def table(ds, models):
    """aligned arrays for the core items of one data set: features, label, clusters, and per model S, called, correct, forced-correct"""
    ex = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"]) if ds == "I5" else set()
    if ds in ("I3", "API-Bank"):                                  # exactly the item population of the registered analyses
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import d110_analyze as D10
        keep = set(D10.load_cfg("acl7" if ds == "I3" else "apibank")[1])
    F = [f for f in feats()[ds] if (ds in ("I2", "BFCL", "MetaTool", "When2Call") or f["track"] in CORE) and f["pid"] not in ex and (ds not in ("I3", "API-Bank") or f["id"] in keep)]
    R = {m: rows(ds, m) for m in models if m}
    F = [f for f in F if all(f["id"] in r for r in R.values())]
    if not F:
        return None
    t = {c: np.array([f[c] for f in F], float) for c in X + ("jac_nn", "nn_mean", "req_n_near")}
    t.update(label=np.array([f["label"] for f in F], bool), type=np.array([f["type"] for f in F]), pid=np.array([f["pid"] for f in F]), tool=np.array([str(f["tool"]) for f in F]), id=[f["id"] for f in F])
    for m, r in R.items():
        q = [r[i] for i in t["id"]]
        S = np.array([math.log(max(x.get("p_call") or 0, 1e-12)) - math.log(max(x.get("p_nc") or 0, 1e-12)) if x.get("p_call") is not None else -30.0 for x in q])
        o = [x["outcome"] for x in q]
        gold = [x.get("forced") is not None and x["outcome"] == "correct_tool" for x in q]
        t[m] = {"S": S, "miss": np.array([x == "missed_call" for x in o], float), "called": np.array([x not in ("missed_call", "correct_no_call") for x in o], float), "ok": np.array([x in ("correct_tool", "correct_no_call") for x in o], float), "gold": gold}
    t["forced_ids"] = {m: [r[i].get("forced") for i in t["id"]] for m, r in R.items()}
    return t


def goldmap(ds):
    f = {"I5": "acl9/holdout", "I3": "acl7/holdout", "API-Bank": "d110/apibank_test", "I4cal": "acl8/cal"}[ds]
    return {e["id"]: set(e["gold"]) for e in map(json.loads, open(ROOT / f"data/processed/pt/{f}.jsonl"))}


def boots(cl, n=B, seed=SEED):
    u, ix = np.unique(cl, return_inverse=True)
    rng = np.random.default_rng(seed)
    return np.stack([np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u))[ix] for _ in range(n)]).astype(float)


def ci(b):
    return [round(float(x), 3) for x in np.nanpercentile(b, [2.5, 97.5])]


def strata(*cols):
    k = np.array(["|".join(map(str, c)) for c in zip(*cols)])
    return np.unique(k, return_inverse=True)[1]


def fe_ols(y, Z, g, W):
    """weighted least squares with stratum fixed effects; W: draws x n; returns the coefficients per draw. Z is standardised by the caller"""
    G = np.eye(g.max() + 1)[g]
    D = np.hstack([Z, G])
    A = np.einsum("bn,ni,nj->bij", W, D, D, optimize=True) + 1e-8 * np.eye(D.shape[1])
    b = np.einsum("bn,ni,n->bi", W, D, y, optimize=True)
    return np.linalg.solve(A, b[..., None])[:, : Z.shape[1], 0]


def slope(y, cols, t, m, g, W):
    """standardised within strata: change of y (nats) per one within-stratum SD of each feature"""
    g = np.unique(g[m], return_inverse=True)[1]
    Z = []
    for c in cols:
        x = t[c][m].copy()
        mu = np.bincount(g, x) / np.bincount(g)
        r = x - mu[g]
        Z.append(r / r.std())
    Z = np.stack(Z, 1)
    c = fe_ols(y[m], Z, g, np.vstack([np.ones(m.sum()), W[:, m]]))
    return {k: {"slope": round(float(c[0, j]), 3), "ci95": ci(c[1:, j])} for j, k in enumerate(cols)}


def dose(run):
    """A1 to A3 on I5"""
    s3, s4, s1, s2, _ = RUN[run]
    t = table("I5", (s3, s4, s1, s2))
    W = boots(t["pid"])
    y = t[s4]["S"] - t[s3]["S"]
    L, hard = t["label"], t["type"] == "hard"
    gk, gt = strata(t["k"]), strata(t["k"], t["type"])
    r = {"items": int(L.sum()), "A1": {"call_all": slope(y, ["hub_top40"], t, L, gk, W), "call_within_type": slope(y, ["hub_top40"], t, L, gt, W), "call_random": slope(y, ["hub_top40"], t, L & ~hard, gk, W), "call_hard": slope(y, ["hub_top40"], t, L & hard, gk, W),
                                       "no_call_all": slope(y, ["hub_top40"], t, ~L, gk, W), "no_call_within_type": slope(y, ["hub_top40"], t, ~L, gt, W)}}
    dm = t[s4]["miss"] - t[s3]["miss"]
    r["A1_miss_by_homogeneity_quintile"] = []
    q = np.zeros(len(L), int)
    for k in np.unique(t["k"]):
        m = L & (t["k"] == k)
        q[m] = np.minimum(4, (np.argsort(np.argsort(t["hub_top40"][m])) * 5) // m.sum())
    for j in range(5):
        m = L & (q == j)
        r["A1_miss_by_homogeneity_quintile"].append({"q": j + 1, "share_hard": round(float(hard[m].mean()), 2), "homogeneity": round(float(t["hub_top40"][m].mean()), 3), "miss": {a: round(100 * float(t[x]["miss"][m].mean()), 1) for a, x in zip(ARM, (s3, s4, s1, s2))},
                                                    "cue_minus_balanced": round(100 * float(dm[m].mean()), 1), "ci95": ci(100 * (W[:, m] @ dm[m]) / W[:, m].sum(1))})
    list_, req = ["hub_top40", "jac_hub"], ["req_max", "req_second", "req_mean"]
    r["A2"] = {"call_joint_all": slope(y, ["hub_top40", "req_second"], t, L, gk, W), "call_joint_within_type": slope(y, ["hub_top40", "req_second"], t, L, gt, W), "no_call_joint_all": slope(y, ["hub_top40", "req_second"], t, ~L, gk, W),
               "semantic_vs_lexical": slope(y, list_, t, L, gk, W), "correlation_hub_second": round(float(np.corrcoef(t["hub_top40"][L], t["req_second"][L])[0, 1]), 3)}

    def r2(cols, m, g):
        g = np.unique(g[m], return_inverse=True)[1]
        G = np.eye(g.max() + 1)[g]
        f = lambda D: float(((y[m] - D @ np.linalg.lstsq(D, y[m], rcond=None)[0]) ** 2).sum())  # noqa: E731
        return 1 - f(np.hstack([G] + [t[c][m][:, None] for c in cols])) / f(G)
    r["A2_r2"] = {n: {"list": round(r2(list_, m, gk), 3), "request": round(r2(req, m, gk), 3), "both": round(r2(list_ + req, m, gk), 3), "list_type_only": None} for n, m in (("call", L), ("no_call", ~L))}
    for n, m in (("call", L), ("no_call", ~L)):
        a, b = y[m] - np.array([y[m & (gk == g)].mean() for g in gk[m]]), y[m] - np.array([y[m & (gt == g)].mean() for g in gt[m]])
        r["A2_r2"][n]["list_type_only"] = round(1 - float((b ** 2).sum() / (a ** 2).sum()), 3)
    ix = {}
    for i, (p, k, l, h) in enumerate(zip(t["pid"], t["k"], L, hard)):
        ix.setdefault((p, k, l), {})[h] = i
    r["A3"] = {}
    acc = {}
    for lab in (True, False):
        P = [(v[False], v[True]) for (p, k, l), v in ix.items() if l == lab and len(v) == 2]
        a, h = np.array(P).T
        w = W[:, a]
        for n, m in zip(ARM, (s3, s4, s1, s2)):
            d = t[m]["S"][h] - t[m]["S"][a]
            acc[n, lab] = (d.mean(), (w @ d) / w.sum(1))
            r["A3"].setdefault(n, {})["call" if lab else "no_call"] = {"shift": round(float(d.mean()), 2), "ci95": ci(acc[n, lab][1])}
    for n in ("cue_kept", "original_hn"):
        ref = "balanced" if n == "cue_kept" else "standard"
        d = {l: (acc[n, l][0] - acc[ref, l][0], acc[n, l][1] - acc[ref, l][1]) for l in (True, False)}
        r["A3"][f"{n}_minus_{ref}"] = {"call": {"shift": round(float(d[True][0]), 2), "ci95": ci(d[True][1])}, "no_call": {"shift": round(float(d[False][0]), 2), "ci95": ci(d[False][1])},
                                       "call_minus_no_call": {"shift": round(float(d[True][0] - d[False][0]), 2), "ci95": ci(d[True][1] - d[False][1])}}
    return "dose", run, r


def tau_max(S, L, fo):
    """threshold with the best class-balanced joint accuracy on the calibration items (forced choice supplies the tool)"""
    c = np.concatenate([[-1e9], np.unique(S)])
    a = [0.5 * ((S >= x) & fo)[L].mean() + 0.5 * (S < x)[~L].mean() for x in c]
    return c[int(np.argmax(a))]


def repair(run):
    """A4: remove the within-label slope of S on homogeneity (learned on the I4 calibration split), then one threshold"""
    out = {}
    models = [m for m in RUN[run] if m]
    cal = table("I4cal", models)
    gc = goldmap("I4cal")
    tests = {d: (table(d, models), goldmap(d)) for d in ("I5", "I3", "API-Bank")}
    for arm, m in zip(ARM, RUN[run]):
        if m is None:
            continue
        fo = np.array([f in gc[i] for f, i in zip(cal["forced_ids"][m], cal["id"])])
        S, L, h, k = cal[m]["S"], cal["label"], cal["hub_top40"], np.log(cal["k"])
        g = strata(L)
        D = np.hstack([h[:, None], k[:, None], np.eye(2)[g]])
        b = np.linalg.lstsq(D, S, rcond=None)[0]
        t0, t1 = tau_max(S, L, fo), tau_max(S - b[0] * h, L, fo)
        o = {"slope_nats_per_unit": round(float(b[0]), 2)}
        for d, (t, gt) in tests.items():
            T, H = t[m]["S"], t["hub_top40"]
            f = np.array([x in gt[i] for x, i in zip(t["forced_ids"][m], t["id"])])
            W = boots(t["tool"] if d == "API-Bank" else t["pid"])
            U = np.vstack([np.ones(len(T)), W])
            wm = lambda x, q: (U[:, q] @ x[q].astype(float)) / U[:, q].sum(1)  # noqa: E731,B023
            v = {"native": (t[m]["called"] > 0, None), "one_threshold": (T >= t0, None), "cue_corrected": (T - b[0] * H >= t1, None)}
            res = {}
            for n, (c, _) in v.items():
                okc = c & f if n != "native" else t[m]["ok"] > 0
                miss, fc, j = 100 * wm(~c if n != "native" else t[m]["miss"], t["label"]), 100 * wm(c, ~t["label"]), 50 * wm(okc, t["label"]) + 50 * wm(~c if n != "native" else t[m]["ok"], ~t["label"])
                res[n] = (miss, fc, j)
            o[d] = {n: {"miss": round(float(a[0]), 1), "false_call": round(float(c[0]), 1), "joint": round(float(j[0]), 1)} for n, (a, c, j) in res.items()}
            e = [x - y for x, y in zip(res["cue_corrected"], res["one_threshold"])]
            o[d]["corrected_minus_one_threshold"] = {n: {"diff": round(float(x[0]), 1), "ci95": ci(x[1:])} for n, x in zip(("miss", "false_call", "joint"), e)}
            o[d]["_joint"] = {n: x[2] for n, x in res.items()}
        out[arm] = o
    for d in tests:
        ref = out["balanced"][d]["_joint"]["one_threshold"]
        for arm in out:
            for n in ("one_threshold", "cue_corrected"):
                x = out[arm][d]["_joint"][n] - ref
                out[arm][d].setdefault("joint_minus_balanced_one_threshold", {})[n] = {"diff": round(float(x[0]), 1), "ci95": ci(x[1:])}
    for arm in out:
        for d in tests:
            del out[arm][d]["_joint"]
    return "repair", run, out


def external(run):
    """A5: S(original hard-negative) - S(standard SFT) on homogeneity, inside each data set and list size"""
    _, _, s1, s2, _ = RUN[run]
    out = {}
    for d in ("I2", "I3", "API-Bank", "BFCL", "MetaTool", "When2Call"):
        t = table(d, (s1, s2))
        cl = t["tool"] if d == "API-Bank" else t["pid"] if d in ("I2", "I3") else np.array([a if a != "None" else b for a, b in zip(t["tool"], t["id"])])
        W = boots(cl)
        y, L, g = t[s2]["S"] - t[s1]["S"], t["label"], strata(t["k"])
        n = np.bincount(g)[g]
        o = {"items": len(y), "homogeneity_mean_call": round(float(t["hub_top40"][L].mean()), 3), "homogeneity_mean_no_call": round(float(t["hub_top40"][~L].mean()), 3), "mean_shift_call": round(float(y[L].mean()), 2), "mean_shift_no_call": round(float(y[~L].mean()), 2),
             "extra_missed": round(100 * float((t[s2]["miss"] - t[s1]["miss"])[L].mean()), 1)}
        for nme, m in (("call", L & (n >= 10)), ("no_call", ~L & (n >= 10))):
            if m.sum() > 50:
                o[nme] = slope(y, ["hub_top40"], t, m, g, W)["hub_top40"]
                o[nme + "_with_request"] = slope(y, ["hub_top40", "req_second"], t, m, g, W)
        q = np.zeros(len(L), int) - 1
        for k in np.unique(t["k"]):
            m = L & (t["k"] == k)
            if m.sum() >= 10:
                q[m] = np.minimum(2, (np.argsort(np.argsort(t["hub_top40"][m], kind="stable")) * 3) // m.sum())
        e = t[s2]["miss"] - t[s1]["miss"]
        z = [np.concatenate([[e[q == j].mean()], (W[:, q == j] @ e[q == j]) / np.maximum(W[:, q == j].sum(1), 1e-9)]) * 100 for j in range(3)]
        o["extra_missed_by_homogeneity_tercile"] = [{"diff": round(float(x[0]), 1), "ci95": ci(x[1:])} for x in z] + [{"lowest_minus_highest": round(float(z[0][0] - z[2][0]), 1), "ci95": ci(z[0][1:] - z[2][1:])}]
        out[d] = o
    return "external", run, out


def apibank(run):
    """A6: balanced - standard SFT on API-Bank against item properties; bootstrap over gold APIs"""
    s3, s4, s1, s2, _ = RUN[run]
    t = table("API-Bank", (s3, s4, s1, s2))
    L, W = t["label"], boots(t["tool"])
    ln = {e["id"]: len(e["request"]) for e in map(json.loads, open(ROOT / "data/processed/pt/d110/apibank_test.jsonl"))}
    t["req_len"] = np.log([ln[i] for i in t["id"]])
    g = strata(t["k"])
    n = np.bincount(g)[g]
    m = L & (n >= 10)
    y = t[s3]["S"] - t[s1]["S"]
    d = t[s3]["miss"] - t[s1]["miss"]
    o = {"call_items": int(m.sum()), "S_slopes": {c: slope(y, [c], t, m, g, W)[c] for c in ("hub_top40", "req_max", "req_second", "req_len")}, "S_joint": slope(y, ["hub_top40", "req_max", "req_second", "req_len"], t, m, g, W),
         "miss_slopes_pp": {c: slope(100 * d, [c], t, m, g, W)[c] for c in ("hub_top40", "req_max", "req_second", "req_len")}}
    per = {u: (int((L & (t["tool"] == u)).sum()), round(100 * float(d[L & (t["tool"] == u)].mean()), 1)) for u in np.unique(t["tool"][L])}
    tot = d[L].sum()
    top = sorted(per.items(), key=lambda x: -abs(x[1][0] * x[1][1]))[:6]
    tok = t["tool"] == "GetUserToken"                             # the prerequisite call: found by looking at the table below, hence post hoc
    U = np.vstack([np.ones(len(L)), W])
    wm = lambda x, q: 100 * (U[:, q] @ x[q]) / np.maximum(U[:, q].sum(1), 1e-9)  # noqa: E731
    o["prerequisite_call"] = {"share_of_call_items": round(float(tok[L].mean()), 3)}
    for nme, (a, b) in {"balanced_minus_standard": (s3, s1), "original_hn_minus_standard": (s2, s1), "balanced_minus_cue_kept": (s3, s4)}.items():
        e = t[a]["miss"] - t[b]["miss"]
        x, y_, z = wm(e, L & tok), wm(e, L & ~tok), wm(e, L)
        o["prerequisite_call"][nme] = {"all": {"diff": round(float(z[0]), 1), "ci95": ci(z[1:])}, "get_user_token": {"diff": round(float(x[0]), 1), "note": "one API, no interval over APIs"}, "other_apis": {"diff": round(float(y_[0]), 1), "ci95": ci(y_[1:])}, "share_of_gap_from_token": round(float(e[L & tok].sum() / e[L].sum()), 2) if e[L].sum() else None}
    o["prerequisite_call"]["missed_token"] = {n_: round(100 * float(t[m_]["miss"][L & tok].mean()), 1) for n_, m_ in zip(ARM, (s3, s4, s1, s2))}
    o["prerequisite_call"]["missed_other"] = {n_: round(100 * float(t[m_]["miss"][L & ~tok].mean()), 1) for n_, m_ in zip(ARM, (s3, s4, s1, s2))}
    o["by_api_top"] = [{"api": u, "items": a, "extra_miss_pp": b, "share_of_net_gap": round(a * b / 100 / tot, 2) if tot else None} for u, (a, b) in top]
    o["apis_worse"], o["apis_better"], o["net_gap_pp"] = sum(b > 0 for _, b in per.values()), sum(b < 0 for _, b in per.values()), round(100 * float(d[L].mean()), 1)
    return "apibank", run, o


def strictness(run):
    """A10: missed calls of the arms trained with tool-removed requests, minus standard SFT, by similarity of gold tool and request"""
    s3, s4, s1, s2, s5 = RUN[run]
    out = {}
    for d in ("I5", "I3", "API-Bank"):
        t = table(d, [m for m in (s3, s4, s1, s2, s5) if m])
        fx = {f["id"]: f.get("gold_req_cos") for f in feats()[d]}
        t["gold_cos"] = np.array([np.nan if fx[i] is None else fx[i] for i in t["id"]])
        L, g = t["label"], strata(t["k"], t["type"])
        W = boots(t["tool"] if d == "API-Bank" else t["pid"])
        groups = {"all": L} | ({"without_get_user_token": L & (t["tool"] != "GetUserToken")} if d == "API-Bank" else {})
        o = {}
        for gn, m0 in groups.items():
            v = t["gold_cos"][m0]
            cut = np.quantile(v, [1 / 3, 2 / 3])
            q = np.where(m0, np.searchsorted(cut, np.nan_to_num(t["gold_cos"])), -1)
            o[gn] = {"cuts": [round(float(c), 3) for c in cut]}
            for n, m in (("balanced", s3), ("no_near_miss", s5), ("original_hn", s2)):
                if m is None:
                    continue
                e = t[m]["miss"] - t[s1]["miss"]
                z = [np.concatenate([[e[q == j].mean()], (W[:, q == j] @ e[q == j]) / np.maximum(W[:, q == j].sum(1), 1e-9)]) * 100 for j in range(3)]
                o[gn][n] = {"low": [round(float(z[0][0]), 1), ci(z[0][1:])], "mid": [round(float(z[1][0]), 1), ci(z[1][1:])], "high": [round(float(z[2][0]), 1), ci(z[2][1:])], "low_minus_high": [round(float(z[0][0] - z[2][0]), 1), ci(z[0][1:] - z[2][1:])],
                            "S_slope": slope(t[m]["S"] - t[s1]["S"], ["gold_cos"], t, m0, g, W)["gold_cos"]}
            o[gn]["missed_standard_by_tercile"] = [round(100 * float(t[s1]["miss"][q == j].mean()), 1) for j in range(3)]
        out[d] = o
    return "strictness", run, out


def definitions():
    """A7: how many of the nine hard-negative cells (against the base model) count as a hidden regression under other cut-offs and definitions"""
    D6, D10, D11 = (json.loads((ROOT / f"results/{f}_analysis.json").read_text()) for f in ("ACL6", "D110", "D111"))
    fam = {"q": "qwen", "g": "granite", "o": "olmo"}
    cells = {f"I2.{s}": D6["hidden_regressions"][fam[s]]["R5-R0"] for s in "qg"}
    cells = {k: (v["joint_natural"], v["call_acc"], v["nocall_acc"]) for k, v in cells.items()}
    for ds, nm in (("acl7", "I3"), ("apibank", "API-Bank")):
        for s in "qgo":
            h = D10["datasets"][ds]["contrasts"][fam[s]]["HN-R0"]
            cells[f"{nm}.{s}"] = (h["joint"], h["call_acc"], h["nocall_acc"])
    h = D11["datasets"]["acl8"]["hidden_regression"]["G2-G0"]
    cells["I4.q"] = (h["joint"], h["call_acc"], h["nocall_acc"])
    grid = {f"joint_tolerance_{a}_class_drop_{b}": sum(j["diff_pp"] >= -a and c["diff_pp"] <= -b and c["ci95"][1] < 0 for j, c, _ in cells.values()) for a in (0, 1, 2) for b in (3, 5, 8, 10)}
    alt = {"joint_not_significantly_lower_and_call_significantly_lower": sum(j["ci95"][1] >= 0 and c["ci95"][1] < 0 for j, c, _ in cells.values()),
           "joint_noninferior_within_1_point_by_interval_and_call_drop_5_by_interval": sum(j["ci95"][0] > -1 and c["ci95"][1] < -5 for j, c, _ in cells.values()),
           "joint_significantly_higher_and_call_drop_5_by_interval": sum(j["ci95"][0] > 0 and c["ci95"][1] < -5 for j, c, _ in cells.values())}
    return "definitions", "original_hn_vs_base", {"cells": len(cells), "count_by_cutoff": grid, "count_by_alternative_definition": alt, "values": {k: [x["diff_pp"] for x in v] for k, v in cells.items()}}


def main():
    res = {"decision": "D-116", "status": "exploratory; plan in reports/D116_analysis_plan.md", "bootstrap": {"B": B, "seed": SEED}}
    with ProcessPoolExecutor(6) as ex:
        for k, n, r in [f.result() for f in [ex.submit(f, run) for f in (dose, repair, external, apibank, strictness) for run in RUN] + [ex.submit(definitions)]]:
            res.setdefault(k, {})[n] = r
    (ROOT / "results/D116_analysis.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
