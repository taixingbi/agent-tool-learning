"""Paper 1 ACL extension / ACL-2 + ACL-3 (D-106): the REGISTERED analysis of the sealed ACL-1 holdout.

Written and hashed (results/ACL1_freeze.json) BEFORE any model was trained or evaluated on ACL-1 data.

  .venv/bin/python -I paper1-post-training/acl/acl2_analyze.py --arms arms.json --out results/ACL2_analysis.json

arms.json: {"<family>:<arm>": {"joint": <pt_eval joint rows on acl1/eval.jsonl>, "forced": <forced rows or null>,
            "dev": <joint rows on acl1/dev.jsonl or null>}}, families "granite" / "qwen", arms M0 M2 M3 M4 M5
(M1 is DERIVED from M0: its call threshold on the S1 score log p(call) - log p(NO_CALL) is fitted on M0's dev rows;
a call keeps M0's tool when M0 called, otherwise takes M0's forced choice). Row formats are pt_eval.py's.

Metrics (all items unless stated; a K-instance is an item, a request is the independent unit):
  joint accuracy; CALL/NO_CALL decision accuracy; balanced accuracy (mean of call recall on tool items and NO_CALL
  recall); correct-tool accuracy (tool items, missed call = wrong); forced-choice accuracy (tool items); call precision
  (calls on tool items / calls); tool-call precision (correct tool / calls); call recall; false tool-call rate
  (calls on NO_CALL items); missed-call rate; invalid-output rate; call propensity (calls / items); call-score AUROC
  (S1; only when every row has p_call and p_nc); matched-call-rate joint accuracy (an arm re-thresholded on its own S1
  score to the call rate of the comparison arm; descriptive, uses the evaluation set, never a method).
Inference: paired request-clustered bootstrap (all K of a request together), 10,000 resamples, seed 106201; a
second bootstrap resamples tool families (gold cluster; NO_CALL items form one cluster per request) and is reported
for every contrast. Holm over the six registered primary contrasts P1-P6.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
B, SEED, MME = 10000, 106201, 3.0
TRACKS = ("seen_tool", "unseen_tool", "unseen_family", "nocall")
CALLED = ("correct_tool", "wrong_tool", "unnecessary_call")
PRIMARY = [  # id, family, arm_x, arm_y, metric, subset
    ("P1", "granite", "M3", "M0", "joint", "all"),
    ("P2", "granite", "M3", "M0", "forced", "tool"),
    ("P3", "granite", "M3", "M1", "joint", "all"),
    ("P4", "granite", "M3", "M0", "forced", "unseen_family"),
    ("P5", "qwen", "M3", "M0", "forced", "unseen_family"),
    ("P6", "granite", "M4", "M3", "forced", "tool"),
]
SECONDARY_PAIRS = [("M3", "M0"), ("M4", "M0"), ("M4", "M3"), ("M1", "M0"), ("M2", "M0"), ("M3", "M1"), ("M4", "M1"), ("M5", "M3"), ("M5", "M4")]


def rows(p):
    return [json.loads(l) for l in open(p)]


def s1(r):
    pc, pn = r.get("p_call"), r.get("p_nc")
    if pc is None or pn is None:
        return None
    return math.log(max(pc, 1e-12)) - math.log(max(pn, 1e-12))


def fit_tau(dev_rows, forced_ok=None):
    """the UTRB / N7 rule: the S1 threshold maximising dev joint accuracy (calls keep the arm's own tool outcome)"""
    sc = sorted({s1(r) for r in dev_rows if s1(r) is not None})
    best = (-1, None)
    for t in [-1e9] + sc:
        ok = sum((r["label"] == "no_call" and not (s1(r) is not None and s1(r) >= t)) or
                 (r["label"] == "tool" and s1(r) is not None and s1(r) >= t and r["outcome"] == "correct_tool") for r in dev_rows)
        if ok > best[0]:
            best = (ok, t)
    return best[1]


def auroc(pos, neg):
    allv = np.concatenate([np.array(pos, float), np.array(neg, float)])
    order = np.argsort(allv, kind="mergesort")
    sv = allv[order]
    r = np.empty(len(allv))
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        r[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def derive_m1(m0_joint, m0_forced, tau):
    out = {}
    for i, r in m0_joint.items():
        call = s1(r) is not None and s1(r) >= tau
        if r["label"] == "no_call":
            oc = "unnecessary_call" if call else "correct_no_call"
        elif not call:
            oc = "missed_call"
        elif r["outcome"] in ("correct_tool", "wrong_tool"):
            oc = r["outcome"]
        else:
            oc = "correct_tool" if m0_forced.get(i) else "wrong_tool"
        out[i] = dict(r, outcome=oc)
    return out


def metrics(J, F, items, ids):
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    called = {i: J[i]["outcome"] in CALLED for i in ids}
    m = lambda v: round(100 * float(np.mean(v)), 2) if len(v) else None  # noqa: E731
    calls = sum(called.values())
    rec_t = np.mean([called[i] for i in tool]) if tool else float("nan")
    rec_n = np.mean([not called[i] for i in nc]) if nc else float("nan")
    out = {"items": len(ids), "tool_items": len(tool), "nocall_items": len(nc), "requests": len({items[i]["provenance"]["pid"] for i in ids}),
           "joint": m([J[i]["outcome"] in ("correct_tool", "correct_no_call") for i in ids]),
           "call_decision_acc": m([called[i] == (items[i]["label"] == "tool") for i in ids]),
           "balanced_acc": round(100 * float(np.nanmean([rec_t, rec_n])), 2) if tool or nc else None,
           "correct_tool": m([J[i]["outcome"] == "correct_tool" for i in tool]),
           "forced": m([F[i] for i in tool]) if F is not None and tool else None,
           "call_precision": round(100 * sum(called[i] for i in tool) / calls, 2) if calls else None,
           "tool_call_precision": round(100 * sum(J[i]["outcome"] == "correct_tool" for i in tool) / calls, 2) if calls else None,
           "call_recall": round(100 * rec_t, 2) if tool else None,
           "false_call_rate": m([called[i] for i in nc]), "missed_call_rate": m([J[i]["outcome"] == "missed_call" for i in tool]),
           "invalid_rate": m([J[i]["outcome"] == "invalid_output" for i in ids]), "call_propensity": m([called[i] for i in ids])}
    sc = [s1(J[i]) for i in ids]
    if tool and nc and all(v is not None for v in sc):
        out["call_auroc"] = round(auroc([s1(J[i]) for i in tool], [s1(J[i]) for i in nc]), 4)
    return out


def matched_joint(J, F, items, ids, target_rate):
    """joint accuracy of an arm re-thresholded on its own S1 score so that its call rate equals target_rate"""
    sc = np.array([s1(J[i]) if s1(J[i]) is not None else -1e9 for i in ids])
    n_call = int(round(target_rate / 100 * len(ids)))
    order = np.argsort(-sc, kind="mergesort")
    call = np.zeros(len(ids), bool)
    call[order[:n_call]] = True
    ok = 0
    for c, i in zip(call, ids):
        if items[i]["label"] == "no_call":
            ok += not c
        elif c:
            ok += (J[i]["outcome"] == "correct_tool") if J[i]["outcome"] in ("correct_tool", "wrong_tool") else bool(F and F.get(i))
    return round(100 * ok / len(ids), 2)


def paired(x, y, ids, cluster, rng):
    by = collections.defaultdict(list)
    for i in ids:
        by[cluster(i)].append(x[i] - y[i])
    keys = sorted(by)
    s = np.array([sum(by[k]) for k in keys])
    n = np.array([len(by[k]) for k in keys])
    idx = rng.integers(0, len(keys), size=(B, len(keys)))
    bs = s[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.quantile(bs, [.025, .975])
    return {"diff_pp": round(100 * s.sum() / n.sum(), 2), "ci95": [round(100 * float(lo), 2), round(100 * float(hi), 2)],
            "p_two_sided": round(float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))), 5), "clusters": len(keys), "items": int(n.sum())}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def classify(c, adj_p):
    """registered evidence classes for a primary contrast"""
    if c is None:
        return "not run"
    if adj_p < 0.05 and c["diff_pp"] >= MME:
        return "supported"
    if adj_p < 0.05:
        return "supported, below the +3 pp minimum meaningful effect"
    if c["ci95"][1] < MME:
        return "not supported (upper bound below +3 pp)"
    return "inconclusive"


def analyze(arms_cfg, items_path, out_path):
    items = {e["id"]: e for e in rows(items_path)}
    ids = sorted(items)
    tool_ids = [i for i in ids if items[i]["label"] == "tool"]
    fam = {i: (f"nc:{items[i]['provenance']['pid']}" if items[i]["label"] == "no_call" else
               f"f{items[i]['provenance'].get('gold_family') if items[i]['provenance'].get('gold_family') is not None else 'c' + str(items[i]['provenance'].get('gold_cluster'))}")
           for i in ids}
    J, F, meta = {}, {}, {}
    for key, cfg in arms_cfg.items():
        jr = {r["id"]: r for r in rows(cfg["joint"])}
        assert set(ids) <= set(jr), f"{key}: incomplete joint rows"
        J[key] = {i: jr[i] for i in ids}
        if cfg.get("forced"):
            fr = {r["id"]: r for r in rows(cfg["forced"])}
            F[key] = {i: float(fr[i].get("forced_outcome") == "correct_tool" if "forced_outcome" in fr[i] else fr[i]["forced"] in items[i]["gold"])
                      for i in tool_ids}
        elif all("forced" in jr[i] for i in tool_ids):
            F[key] = {i: float(jr[i]["forced"] in items[i]["gold"]) for i in tool_ids}
    for famname in sorted({k.split(":")[0] for k in arms_cfg}):
        k0 = f"{famname}:M0"
        if k0 in J and arms_cfg[k0].get("dev") and k0 in F:
            tau = fit_tau(rows(arms_cfg[k0]["dev"]))
            J[f"{famname}:M1"] = derive_m1(J[k0], F[k0], tau)
            F[f"{famname}:M1"] = F[k0]
            meta[f"{famname}:M1"] = {"derived_from": k0, "tau_s1_dev": tau}
    subsets = {"all": ids, "tool": tool_ids, **{t: [i for i in ids if items[i]["track"] == t] for t in TRACKS}}
    res = {"decision": "D-106", "items_file": str(items_path), "arms": sorted(J), "derived": meta, "levels": {}, "matched_call_rate": {},
           "primary": {}, "secondary": {}, "family_level": {}}
    for k in J:
        res["levels"][k] = {s: metrics(J[k], F.get(k), items, v) for s, v in subsets.items()}
    rng = np.random.default_rng(SEED)
    req = lambda i: items[i]["provenance"]["pid"]  # noqa: E731

    def contrast(fx, ax, ay, metric, sub):
        kx, ky = f"{fx}:{ax}", f"{fx}:{ay}"
        if kx not in J or ky not in J:
            return None
        sel = subsets[sub]
        if metric == "forced":
            if kx not in F or ky not in F:
                return None
            sel = [i for i in sel if i in F[kx]]
            X, Y = F[kx], F[ky]
        else:
            X = {i: float(J[kx][i]["outcome"] in ("correct_tool", "correct_no_call")) for i in sel} if metric == "joint" else \
                {i: float(J[kx][i]["outcome"] == "correct_tool") for i in sel}
            Y = {i: float(J[ky][i]["outcome"] in ("correct_tool", "correct_no_call")) for i in sel} if metric == "joint" else \
                {i: float(J[ky][i]["outcome"] == "correct_tool") for i in sel}
        if not sel:
            return None
        c = paired(X, Y, sel, req, rng)
        c["family_cluster_bootstrap"] = paired(X, Y, sel, lambda i: fam[i], rng)
        return c
    prim = [(pid, contrast(f, x, y, m, s)) for pid, f, x, y, m, s in PRIMARY]
    adj = holm([c["p_two_sided"] if c else 1.0 for _, c in prim])
    for (pid, c), a, spec in zip(prim, adj, PRIMARY):
        res["primary"][pid] = {"spec": dict(zip(("family", "x", "y", "metric", "subset"), spec[1:])), "result": c,
                               "p_holm": round(a, 5) if c else None, "class": classify(c, a)}
    for famname in ("granite", "qwen"):
        for x, y in SECONDARY_PAIRS:
            for metric in ("joint", "correct_tool", "forced"):
                for sub in ("all", "tool") + TRACKS:
                    if metric != "joint" and sub in ("all", "nocall"):
                        continue
                    c = contrast(famname, x, y, metric, sub)
                    if c:
                        res["secondary"][f"{famname}:{x}-{y}|{metric}|{sub}"] = c
        # matched call rate: M0 re-thresholded to M3's / M4's call rate, and the reverse
        for a, b in (("M0", "M3"), ("M0", "M4"), ("M3", "M0")):
            ka, kb = f"{famname}:{a}", f"{famname}:{b}"
            if ka in J and kb in J:
                tr = res["levels"][kb]["all"]["call_propensity"]
                res["matched_call_rate"][f"{ka}@{b}_rate"] = {"target_call_rate": tr, "joint": matched_joint(J[ka], F.get(ka), items, ids, tr),
                                                              "reference_joint": res["levels"][kb]["all"]["joint"]}
        # family level: forced-choice M3 - M0 per held-out family (registered: families with >= 10 requests)
        for x in ("M3", "M4"):
            kx, k0 = f"{famname}:{x}", f"{famname}:M0"
            if kx in F and k0 in F:
                per = collections.defaultdict(list)
                for i in subsets["unseen_family"]:
                    per[items[i]["provenance"]["gold_family"]].append(F[kx][i] - F[k0][i])
                fl = {str(f): {"diff_pp": round(100 * float(np.mean(v)), 1), "requests": len({req(i) for i in subsets["unseen_family"]
                                                                                            if items[i]["provenance"]["gold_family"] == f})}
                      for f, v in sorted(per.items())}
                elig = [v for v in fl.values() if v["requests"] >= 10]
                res["family_level"][f"{kx}-M0|forced"] = {"per_family": fl, "eligible_families": len(elig),
                                                          "eligible_positive": sum(v["diff_pp"] > 0 for v in elig)}
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n")
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", required=True)
    ap.add_argument("--items", default=str(ROOT / "data/processed/pt/acl1/eval.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "results/ACL2_analysis.json"))
    a = ap.parse_args()
    res = analyze(json.load(open(a.arms)), a.items, a.out)
    for pid, v in res["primary"].items():
        print(pid, v["spec"], v["result"] and (v["result"]["diff_pp"], v["result"]["ci95"]), v["p_holm"], v["class"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
