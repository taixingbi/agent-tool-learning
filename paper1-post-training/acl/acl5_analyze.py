"""Paper 1 ACL Tier 2 / ACL5-D,E,F (D-108): the REGISTERED analysis of the external benchmarks (BFCL, When2Call, MetaTool).

Written, tested on synthetic rows and hashed (results/ACL5_freeze.json) BEFORE any external-benchmark inference.

  .venv/bin/python -I paper1-post-training/acl/acl5_analyze.py --arms results/ACL5_arms.json --out results/ACL5_analysis.json

arms.json: {"<family>:<arm>": {"<bench>": {"test": <pt_eval rows on data/processed/pt/acl5/<bench>_test.jsonl>,
                                            "dev": <rows on <bench>_dev.jsonl or null>}}}
families granite / qwen; arms E0 (base), E2 (standard SFT s42), E3 (hard-negative SFT s42), E4 (standard s43),
E5 (hard-negative s43). Derived, never served:
  E1  = E0 with the FROZEN D-107 threshold on S1 = log p(call) - log p(NO_CALL) (Granite 2.0744, Qwen 7.3874; fitted
        on ACL-1 dev in D-107; zero-shot transfer). A call keeps E0's tool if E0 called, otherwise E0's forced choice.
  E1b = the same with a threshold fitted on E0's rows of the benchmark's OWN dev split (benchmark-specific calibration).
Rows: pt_eval.py --forced (joint decision + forced choice in one pass).

Units and clustering: a K-list item is an item; the independent unit is a cluster (BFCL: the offered function set; When2Call:
the BFCL v2 source item, all its variants together; MetaTool: the query text, the paired similar / reliability items
together). Paired cluster bootstrap, 10,000 resamples, seed 108201; a second bootstrap resamples gold tools (NO_CALL
items: their cluster) and is reported for every contrast. Holm over the ten primary contrasts. Minimum meaningful effect
+3 pp (accuracy) and +3 AUROC points (0.03).
Primary analysis subset: ckpt_clean (results/ACL5_contamination.json), test split. Other subsets are secondary.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
from acl2_analyze import classify, derive_m1, fit_tau, holm, matched_joint, s1  # noqa: E402  (frozen D-106/D-107 code)

B, SEED, MME = 10000, 108201, 3.0
TAU_D107 = {"granite": 2.074421847373471, "qwen": 7.387394649592379}   # results/ACL2_analysis.json "derived"
BENCH = ("bfcl", "w2c", "mt")
GROUP = {"bfcl": "BFCL-derived", "w2c": "BFCL-derived", "mt": "MetaTool"}     # source-independence groups
CALLED = ("correct_tool", "wrong_tool", "unnecessary_call")
CALL_TRACK = {"bfcl": None, "w2c": ("w2c_tool_call", "w2c_cannot_answer"), "mt": ("mt_similar", "mt_reliability")}
PRIMARY = [  # id, hypothesis, family, x, y, kind, bench, subset-selector
    ("T1g_bfcl", "H1", "granite", "E2", "E0", "forced", "bfcl", "forced_k2"),
    ("T1q_bfcl", "H1", "qwen", "E2", "E0", "forced", "bfcl", "forced_k2"),
    ("T1g_mt", "H1", "granite", "E2", "E0", "forced", "mt", "mt_similar"),
    ("T1q_mt", "H1", "qwen", "E2", "E0", "forced", "mt", "mt_similar"),
    ("C1g_bfcl", "H2", "granite", "E3", "E2", "auroc", "bfcl", "decision"),
    ("C1q_bfcl", "H2", "qwen", "E3", "E2", "auroc", "bfcl", "decision"),
    ("C1g_w2c", "H2", "granite", "E3", "E2", "auroc", "w2c", "decision"),
    ("C1q_w2c", "H2", "qwen", "E3", "E2", "auroc", "w2c", "decision"),
    ("C1g_mt", "H2", "granite", "E3", "E2", "auroc", "mt", "decision"),
    ("C1q_mt", "H2", "qwen", "E3", "E2", "auroc", "mt", "decision"),
]
SEED43 = {"E2": "E4", "E3": "E5"}


def rows(p):
    return [json.loads(l) for l in open(p)]


def cluster_of(e):
    b = e["provenance"]["benchmark"]
    if b == "bfcl":
        return "bfcl:" + "|".join(sorted(c["tool_id"] for c in e["candidates"]))
    if b == "w2c":
        return "w2c:" + e["provenance"]["bfcl_v2_source_id"]
    return "mt:" + " ".join(e["request"].lower().split())


def tool_cluster(e):
    return f"tool:{e['provenance']['benchmark']}:{e['gold_name']}" if e["label"] != "no_call" else cluster_of(e)


def selectors(items, bench):
    ids = sorted(items)
    lab = lambda l: [i for i in ids if items[i]["label"] == l]  # noqa: E731
    out = {"decision": lab("tool") + lab("no_call"), "tool": lab("tool"), "nocall": lab("no_call"), "rfi": lab("rfi"),
           "forced_k2": [i for i in lab("tool") if items[i]["k"] >= 2]}
    if CALL_TRACK[bench]:
        out["decision"] = [i for i in ids if items[i]["track"] in CALL_TRACK[bench]]
    for t in sorted({items[i]["track"] for i in ids}):
        out[t] = [i for i in ids if items[i]["track"] == t]
    out["decision"] = sorted(out["decision"])
    return out


class Boot:
    """paired cluster bootstrap with item weights (multiplicity of each item's cluster in a resample); the seed is a
    fixed function of the resampled subset, so results do not depend on the order in which contrasts are computed"""

    def __init__(self, ids, cl, seed):
        self.ids = list(ids)
        keys = sorted({cl(i) for i in self.ids})
        ki = {k: n for n, k in enumerate(keys)}
        self.c = np.array([ki[cl(i)] for i in self.ids])
        self.K = len(keys)
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, self.K, size=(B, self.K))
        cnt = np.bincount((idx + self.K * np.arange(B)[:, None]).ravel(), minlength=B * self.K).reshape(B, self.K)
        self.W = cnt[:, self.c].astype(np.float32)

    def mean_diff(self, x, y):
        d = np.array([x[i] - y[i] for i in self.ids], np.float64)
        bs = (self.W @ d) / self.W.sum(1)
        return float(d.mean()), bs

    def auroc_diff(self, sx, sy, pos):
        ax, bx = wauroc(np.array([sx[i] for i in self.ids]), pos, self.W)
        ay, by = wauroc(np.array([sy[i] for i in self.ids]), pos, self.W)
        return ax - ay, bx - by


def wauroc(score, pos, W):
    """AUROC (ties count one half) under item weights W (R x n); returns (unweighted point, per-row array)"""
    pos = np.asarray(pos, bool)
    order = np.argsort(score, kind="mergesort")
    s = np.asarray(score, float)[order]
    p = pos[order]
    newg = np.concatenate([[True], s[1:] != s[:-1]])
    gid = np.cumsum(newg) - 1
    starts = np.flatnonzero(newg)
    ends = np.concatenate([starts[1:], [len(s)]]) - 1

    def one(w):
        w = w[:, order]
        wn = w * ~p
        cum = np.cumsum(wn, axis=1)
        cum0 = np.concatenate([np.zeros((w.shape[0], 1)), cum], axis=1)      # cum0[:, j] = sum of wn[:, :j]
        below = cum0[:, starts]                                              # negatives strictly below each group
        eq = cum0[:, ends + 1] - cum0[:, starts]                             # negatives tied with each group
        num = (w * p * (below[:, gid] + 0.5 * eq[:, gid])).sum(1)
        return num / ((w * p).sum(1) * wn.sum(1))
    point = float(one(np.ones((1, len(s))))[0])
    W = np.atleast_2d(W)
    bs = np.concatenate([one(W[r:r + 500].astype(np.float64)) for r in range(0, W.shape[0], 500)])
    return point, bs


def summarize(point, bs, scale=100.0):
    lo, hi = np.quantile(bs, [.025, .975])
    return {"diff": round(scale * point, 2), "ci95": [round(scale * float(lo), 2), round(scale * float(hi), 2)],
            "p_two_sided": round(float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))), 5)}


def metrics(J, Fc, items, ids):
    """J: joint rows; Fc: forced-correct (0/1) for tool items"""
    if not ids:
        return {"items": 0}
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    rfi = [i for i in ids if items[i]["label"] == "rfi"]
    called = {i: J[i]["outcome"] in CALLED or (items[i]["label"] == "rfi" and J[i]["outcome"] in ("correct_tool", "wrong_tool"))
              for i in ids}
    m = lambda v: round(100 * float(np.mean(v)), 2) if len(v) else None  # noqa: E731
    dec = tool + nc
    calls = sum(called[i] for i in dec)
    rec_t = np.mean([called[i] for i in tool]) if tool else np.nan
    rec_n = np.mean([not called[i] for i in nc]) if nc else np.nan
    k2 = [i for i in tool if items[i]["k"] >= 2]
    out = {"items": len(ids), "tool_items": len(tool), "nocall_items": len(nc), "rfi_items": len(rfi),
           "clusters": len({cluster_of(items[i]) for i in ids}),
           "nocall_prevalence": m([items[i]["label"] == "no_call" for i in dec]),
           "joint": m([J[i]["outcome"] in ("correct_tool", "correct_no_call") for i in dec]),
           "forced_k2": m([Fc[i] for i in k2]) if Fc is not None else None, "forced_k2_items": len(k2),
           "correct_tool": m([J[i]["outcome"] == "correct_tool" for i in tool]),
           "call_accuracy": m([called[i] for i in tool]), "nocall_accuracy": m([not called[i] for i in nc]),
           "balanced_acc": round(100 * float(np.nanmean([rec_t, rec_n])), 2) if (tool or nc) else None,
           "tool_call_precision": round(100 * sum(J[i]["outcome"] == "correct_tool" for i in tool) / calls, 2) if calls else None,
           "tool_call_recall": m([J[i]["outcome"] == "correct_tool" for i in tool]),
           "call_precision": round(100 * sum(called[i] for i in tool) / calls, 2) if calls else None,
           "false_call_rate": m([called[i] for i in nc]), "missed_call_rate": m([J[i]["outcome"] == "missed_call" for i in tool]),
           "invalid_rate": m([J[i]["outcome"] == "invalid_output" for i in ids]),
           "forced_invalid_rate": m([J[i].get("forced") == "INVALID" for i in ids]),
           "call_propensity": m([called[i] for i in dec])}
    if rfi:
        out["rfi_call_rate"] = m([called[i] for i in rfi])
        out["rfi_target_tool_when_called"] = m([J[i]["outcome"] == "correct_tool" for i in rfi if called[i]]) if any(called[i] for i in rfi) else None
    if tool and nc:
        sc = [s1(J[i]) for i in dec]
        out["scoreless_rows"] = sum(v is None for v in sc)
        sc = np.array([v if v is not None else -1e9 for v in sc])
        out["call_auroc"] = round(wauroc(sc, [items[i]["label"] == "tool" for i in dec], np.ones((1, len(dec))))[0], 4)
    return out


def analyze(arms_cfg, subsets_path, out_path, a5=ROOT / "data/processed/pt/acl5"):
    cont = json.load(open(subsets_path))
    res = {"decision": "D-108", "tau_d107": TAU_D107, "levels": {}, "primary": {}, "hypotheses": {}, "secondary": {},
           "threshold_transfer": {}, "matched_call_rate": {}, "seed43": {}, "derived": {}, "prevalence": {}}
    fams = sorted({k.split(":")[0] for k in arms_cfg})
    data = {}
    for b in BENCH:
        items = {e["id"]: e for e in rows(a5 / f"{b}_test.jsonl")}
        dev_items = {e["id"]: e for e in rows(a5 / f"{b}_dev.jsonl")}
        sub = cont["subsets"][b]
        sets = {"official_eligible": sorted(items)}
        for name in ("ckpt_clean", "history_clean", "strict_unseen_tool"):
            s = sub[name]
            keep = set(s["included"]) if s["included"] is not None else set(items) - set(s["excluded_from_official"])
            sets[name] = sorted(i for i in items if i in keep)
        J, Fc = {}, {}
        for f in fams:
            for arm in ("E0", "E2", "E3", "E4", "E5"):
                k = f"{f}:{arm}"
                if k not in arms_cfg or b not in arms_cfg[k]:
                    continue
                jr = {r["id"]: r for r in rows(arms_cfg[k][b]["test"])}
                assert set(items) <= set(jr), f"{k} {b}: incomplete test rows"
                J[k] = {i: jr[i] for i in items}
                Fc[k] = {i: float(jr[i].get("forced") in items[i]["gold"]) for i in items if items[i]["label"] in ("tool", "rfi")}
            k0 = f"{f}:E0"
            if k0 in J:
                J[f"{f}:E1"] = derive_m1(J[k0], Fc[k0], TAU_D107[f])
                Fc[f"{f}:E1"] = Fc[k0]
                dv = arms_cfg[k0][b].get("dev")
                if dv:
                    drows = [r for r in rows(dv) if r["label"] in ("tool", "no_call") and
                             (CALL_TRACK[b] is None or r["track"] in CALL_TRACK[b])]     # the benchmark's decision items
                    assert {r["id"] for r in rows(dv)} == set(dev_items), f"{k0} {b}: incomplete dev rows"
                    tau = fit_tau(drows)
                    J[f"{f}:E1b"] = derive_m1(J[k0], Fc[k0], tau)
                    Fc[f"{f}:E1b"] = Fc[k0]
                    res["derived"][f"{f}:E1b|{b}"] = {"tau_s1_dev": tau, "dev_rows": len(drows),
                                                     "dev_nocall_prevalence": round(100 * sum(r["label"] == "no_call" for r in drows) / len(drows), 2)}
        data[b] = (items, sets, J, Fc)
        res["levels"][b] = {}
        for k in J:
            res["levels"][b][k] = {}
            for sname, sids in sets.items():
                sel = selectors({i: items[i] for i in sids}, b)
                res["levels"][b][k][sname] = {g: metrics(J[k], Fc[k], items, v) for g, v in sel.items() if v}
        res["prevalence"][b] = {s: {"nocall_prevalence_pct": round(100 * sum(items[i]["label"] == "no_call" for i in v) /
                                                                   max(1, sum(items[i]["label"] in ("tool", "no_call") for i in v)), 2),
                                    "items": len(v)} for s, v in sets.items()}
        res["prevalence"][b]["dev"] = {"nocall_prevalence_pct": round(100 * sum(e["label"] == "no_call" for e in dev_items.values()) /
                                                                      max(1, sum(e["label"] in ("tool", "no_call") for e in dev_items.values())), 2),
                                       "items": len(dev_items)}

    boots = {}

    def contrast(f, x, y, kind, b, selname, sname="ckpt_clean", tool_boot=True):
        items, sets, J, Fc = data[b]
        kx, ky = f"{f}:{x}", f"{f}:{y}"
        if kx not in J or ky not in J:
            return None
        sel = selectors({i: items[i] for i in sets[sname]}, b)[selname]
        if kind == "forced":
            sel = [i for i in sel if i in Fc[kx]]
        if not sel:
            return None
        out = {"items": len(sel)}
        for cname, cl in (("cluster", lambda i: cluster_of(items[i])), ("tool_cluster", lambda i: tool_cluster(items[i]))):
            if cname == "tool_cluster" and not tool_boot:
                continue
            key = (b, sname, selname, cname, kind == "forced")
            if key not in boots:
                if len(boots) >= 8:
                    boots.pop(next(iter(boots)))
                boots[key] = Boot(sel, cl, SEED + zlib.crc32(repr(key).encode()))
            bt = boots[key]
            if kind == "forced":
                pt, bs = bt.mean_diff(Fc[kx], Fc[ky])
            elif kind in ("joint", "call_accuracy", "nocall_accuracy"):
                good = (lambda r, i: r["outcome"] in ("correct_tool", "correct_no_call")) if kind == "joint" else \
                       (lambda r, i: r["outcome"] in CALLED)
                if kind == "nocall_accuracy":
                    good = (lambda r, i: r["outcome"] not in CALLED)
                pt, bs = bt.mean_diff({i: float(good(J[kx][i], i)) for i in sel}, {i: float(good(J[ky][i], i)) for i in sel})
            elif kind == "balanced":
                pos = np.array([items[i]["label"] == "tool" for i in bt.ids])
                cx = np.array([J[kx][i]["outcome"] in CALLED for i in bt.ids], float)
                cy = np.array([J[ky][i]["outcome"] in CALLED for i in bt.ids], float)

                def bal(c, W):
                    return 0.5 * ((W * (c * pos)).sum(-1) / (W * pos).sum(-1) + (W * ((1 - c) * ~pos)).sum(-1) / (W * ~pos).sum(-1))
                pt = float(bal(cx, np.ones(len(cx))) - bal(cy, np.ones(len(cy))))
                bs = bal(cx, bt.W) - bal(cy, bt.W)
            elif kind == "auroc":
                sx = {i: (s1(J[kx][i]) if s1(J[kx][i]) is not None else -1e9) for i in sel}
                sy = {i: (s1(J[ky][i]) if s1(J[ky][i]) is not None else -1e9) for i in sel}
                pt, bs = bt.auroc_diff(sx, sy, [items[i]["label"] == "tool" for i in bt.ids])
            else:
                raise ValueError(kind)
            s = summarize(pt, bs)
            s["clusters"] = bt.K
            if cname == "cluster":
                out.update(s)
            else:
                out["tool_cluster_bootstrap"] = s
        return out

    prim = [(p, contrast(f, x, y, kd, b, sl)) for p, h, f, x, y, kd, b, sl in PRIMARY]
    adj = holm([c["p_two_sided"] if c else 1.0 for _, c in prim])
    for (pid, c), a, spec in zip(prim, adj, PRIMARY):
        cc = {"diff_pp": c["diff"], "ci95": c["ci95"]} if c else None
        res["primary"][pid] = {"spec": dict(zip(("hypothesis", "family", "x", "y", "metric", "bench", "subset"), spec[1:])),
                               "result": c, "p_holm": round(a, 5) if c else None, "class": classify(cc, a) if c else "not run"}
    # registered robustness of each primary contrast: the same contrast on the other subsets and with seed-43 arms
    for pid, h, f, x, y, kd, b, sl in PRIMARY:
        for sname in ("official_eligible", "history_clean", "strict_unseen_tool"):
            c = contrast(f, x, y, kd, b, sl, sname, tool_boot=False)
            res["secondary"][f"{pid}|subset={sname}"] = c
        x43, y43 = SEED43.get(x, x), SEED43.get(y, y)
        res["seed43"][pid] = contrast(f, x43, y43, kd, b, sl, tool_boot=False)
    # secondary contrasts (descriptive; no multiplicity correction)
    for f in fams:
        for b in BENCH:
            for x, y in (("E2", "E0"), ("E3", "E0"), ("E3", "E2"), ("E1", "E0"), ("E1b", "E0"), ("E2", "E1"), ("E3", "E1"),
                         ("E2", "E1b"), ("E3", "E1b"), ("E4", "E0"), ("E5", "E0"), ("E5", "E4"), ("E4", "E2"), ("E5", "E3")):
                for kd, sl in (("joint", "decision"), ("forced", "forced_k2"), ("call_accuracy", "tool"), ("nocall_accuracy", "nocall"),
                               ("balanced", "decision"), ("auroc", "decision"), ("call_accuracy", "rfi")):
                    if b == "mt" and kd == "forced":
                        sl = "mt_similar"
                    c = contrast(f, x, y, kd, b, sl, tool_boot=False)
                    if c:
                        res["secondary"][f"{f}:{x}-{y}|{b}|{kd}|{sl}"] = c
            items, sets, J, Fc = data[b]
            ids = selectors({i: items[i] for i in sets["ckpt_clean"]}, b)["decision"]
            for a_, t_ in (("E0", "E2"), ("E0", "E3"), ("E0", "E4"), ("E0", "E5"), ("E2", "E3")):
                ka, kt = f"{f}:{a_}", f"{f}:{t_}"
                if ka in J and kt in J:
                    tr = metrics(J[kt], Fc[kt], items, ids)["call_propensity"]
                    res["matched_call_rate"][f"{f}|{b}|{a_}@{t_}_rate"] = {
                        "target_call_rate": tr, "joint": matched_joint(J[ka], Fc[ka], items, ids, tr),
                        "reference_joint": metrics(J[kt], Fc[kt], items, ids)["joint"]}
            res["threshold_transfer"][f"{f}|{b}"] = {
                arm: {k: metrics(J[f"{f}:{arm}"], Fc[f"{f}:{arm}"], items, ids).get(k) for k in
                      ("joint", "call_propensity", "call_accuracy", "nocall_accuracy", "balanced_acc", "false_call_rate", "missed_call_rate")}
                for arm in ("E0", "E1", "E1b", "E2", "E3", "E4", "E5") if f"{f}:{arm}" in J}
    res["hypotheses"] = decide(res)
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n")
    return res


def decide(res):
    """registered hypothesis classes and Tier 3 decision (preregistration section 8)"""
    P, S = res["primary"], res["secondary"]
    cls = lambda p: P[p]["class"]  # noqa: E731
    sup = lambda p: cls(p) == "supported"  # noqa: E731
    out = {}
    for f in ("g", "q"):
        h1 = [sup(f"T1{f}_bfcl"), sup(f"T1{f}_mt")]
        out[f"H1_{f}"] = "supported" if all(h1) else "partially supported" if any(h1) else \
            ("not supported" if all(cls(f"T1{f}_{b}").startswith("not supported") for b in ("bfcl", "mt")) else "inconclusive")
        h2g = [sup(f"C1{f}_bfcl") or sup(f"C1{f}_w2c"), sup(f"C1{f}_mt")]
        out[f"H2_{f}"] = "supported" if all(h2g) else "partially supported" if any(h2g) else \
            ("not supported" if all(cls(f"C1{f}_{b}").startswith("not supported") for b in ("bfcl", "w2c", "mt")) else "inconclusive")
    agg = lambda a, b: a if a == b else ("partially supported" if "supported" in (a, b) or "partially supported" in (a, b) else  # noqa: E731
                                         ("not supported" if {a, b} == {"not supported"} else "inconclusive"))
    out["H1"] = agg(out["H1_g"], out["H1_q"])
    out["H2"] = agg(out["H2_g"], out["H2_q"])
    rep = [out[f"H{h}_g"] == "supported" and out[f"H{h}_q"] == "supported" for h in (1, 2)]
    anyrep = [out[f"H{h}_g"] in ("supported", "partially supported") and out[f"H{h}_q"] in ("supported", "partially supported") for h in (1, 2)]
    out["H3"] = "supported" if all(rep) else "partially supported" if any(rep) or any(anyrep) else "not supported"
    # H4: E3 joint beats the benchmark-calibrated base (E1b) by >= +3 pp with CI > 0 on >= 2 of 3 benchmarks, per family
    h4 = {}
    for fam in ("granite", "qwen"):
        n = 0
        for b in BENCH:
            c = S.get(f"{fam}:E3-E1b|{b}|joint|decision")
            n += bool(c and c["diff"] >= MME and c["ci95"][0] > 0)
        h4[fam] = n
    out["H4_benchmarks_E3_beats_E1b"] = h4
    out["H4"] = "supported" if min(h4.values()) >= 2 else "partially supported" if max(h4.values()) >= 1 else "not supported"
    # H5: material regression = joint diff <= -3 pp with CI upper < 0 (E2 or E3 vs E0, per family and benchmark)
    regs = []
    for fam in ("granite", "qwen"):
        for b in BENCH:
            for x in ("E2", "E3"):
                c = S.get(f"{fam}:{x}-E0|{b}|joint|decision")
                if c and c["diff"] <= -MME and c["ci95"][1] < 0:
                    regs.append({"arm": f"{fam}:{x}", "bench": b, "diff": c["diff"], "ci95": c["ci95"]})
    out["H5_material_regressions"] = regs
    out["H5"] = "supported" if not regs else ("not supported" if len(regs) >= 3 or any(r["diff"] <= -10 for r in regs) else "partially supported")
    # robustness of supported primaries on clean subsets (direction kept, CI excluding 0)
    robust = {}
    for p, v in P.items():
        if v["class"] != "supported":
            continue
        bench = v["spec"]["bench"]
        chk = ["strict_unseen_tool"] + (["history_clean"] if bench in ("mt",) else [])
        robust[p] = all((S.get(f"{p}|subset={s}") or {}).get("ci95", [0])[0] > 0 for s in chk)
    out["primary_robust_on_clean_subsets"] = robust
    h = [out[k] for k in ("H1", "H2", "H4", "H5")]
    if out["H1_g"] in ("not supported", "inconclusive") and out["H1_q"] in ("not supported", "inconclusive"):
        dec = "NO-GO"
    elif out["H5"] == "not supported" or (robust and not any(robust.values())):
        dec = "NO-GO"
    elif out["H1"] == "supported" and out["H2_g"] != "not supported" and out["H2_q"] != "not supported" and \
            out["H2"] in ("supported", "partially supported") and out["H4"] in ("supported", "partially supported") and \
            out["H5"] == "supported" and all(robust.values()):
        dec = "GO"
    else:
        dec = "CONDITIONAL GO"
    out["decision_tier3"] = dec
    out["inputs"] = h
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", required=True)
    ap.add_argument("--subsets", default=str(ROOT / "results/ACL5_contamination.json"))
    ap.add_argument("--out", default=str(ROOT / "results/ACL5_analysis.json"))
    a = ap.parse_args()
    res = analyze(json.load(open(a.arms)), a.subsets, a.out)
    for pid, v in res["primary"].items():
        r = v["result"]
        print(pid, v["spec"]["metric"], v["spec"]["bench"], r and (r["diff"], r["ci95"]), v["p_holm"], v["class"])
    print(json.dumps({k: v for k, v in res["hypotheses"].items()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
