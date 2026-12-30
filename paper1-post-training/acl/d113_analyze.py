"""Paper 1 D-113: registered analysis of the candidate-list intervention (reports/D113_preregistration.md). Run ONCE after collection.

  .venv/bin/python -I paper1-post-training/acl/d113_analyze.py              # -> results/D113_analysis.json
  .venv/bin/python -I paper1-post-training/acl/d113_analyze.py --selftest   # spent ACL-8 rows: G1 plays S3, G2 plays S4 (code check, power)

Arms: S0 base | S1 standard SFT | S2 original hard-negative SFT | S3 balanced | S4 matched control (cue kept) | S5 no near-miss lists;
suffix b = seed 43; X+t = development-calibrated threshold (ACL-8 cal, unchanged D-107 rule); X_mr = cal threshold at a 50 % call rate.
CORE population = CALL items and their gold-removed twins (50 % NO_CALL) outside the exposure-audit exclusions. The irrelevant and
intrinsic NO_CALL kinds are reported separately. Unit of resampling: the request (all its items together), 10,000 draws.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
from acl2_analyze import fit_tau  # noqa: E402

PT, RD, OUT = ROOT / "data/processed/pt", ROOT / "results/pt_runs/d113", ROOT / "results/D113_analysis.json"
B, SEED = 10_000, 113201
ARMS = {"qwen": {"S0": "d113_q", "S1": "q_m3", "S2": "q_m4", "S3": "q_s3", "S4": "q_s4", "S5": "q_s5", "S1b": "q_m3s43", "S2b": "q_m4s43", "S3b": "q_s3s43", "S4b": "q_s4s43", "S5b": "q_s5s43"},
        "granite": {"S0": "d113_g", "S1": "g_m3", "S2": "g_m4", "S3": "g_s3", "S4": "g_s4"}}
MISS_MIN, FLIP_REL, FC_TOL, SEL_TOL, HR_DROP, CUE_MIN = 5.0, 30.0, 3.0, 2.0, 5.0, 10.0
CORE_TRACKS = ("seen_tool", "unseen_tool", "unseen_family")
LEVELS = ("joint@0.5", "call_acc", "nocall_acc", "miss", "false_call", "call_rate", "forced", "auroc", "invalid")
PREV = [round(0.1 * i, 1) for i in range(1, 10)]


def pctl(b):
    return [round(float(q), 3) for q in np.nanpercentile(b, [2.5, 97.5])]


def pboot(b):
    return float(min(1.0, 2 * min(np.mean(b <= 0), np.mean(b >= 0))))


class Pairs:
    """matched rand / hard items: same request, K and label"""

    def __init__(self, D, label):
        ix, P = {i: k for k, i in enumerate(D.ids)}, {}
        for i in D.ids:
            e = D.items[i]
            if e["label"] == label and e["track"] in CORE_TRACKS and e["subtype"] in ("rand", "hard"):
                P.setdefault((e["provenance"]["pid"], e["k"]), {})[e["subtype"]] = ix[i]
        P = [p for p in P.values() if len(p) == 2]
        self.r, self.h = np.array([p["rand"] for p in P]), np.array([p["hard"] for p in P])
        self.W = D.W[:, self.r]
        self.n = len(P)

    def rate(self, x):
        x = np.asarray(x, float)
        return 100 * x.mean(), 100 * (self.W @ x) / self.W.sum(1)


def pair_stats(P, v, label):
    c, ok = v["called"] > 0, v["ok"] > 0
    q = {"call_flip": c[P.r] != c[P.h], "call_on_hard_only": c[P.h] & ~c[P.r], "call_on_rand_only": c[P.r] & ~c[P.h],
         "correct_rand_wrong_hard": ok[P.r] & ~ok[P.h], "wrong_rand_correct_hard": ok[P.h] & ~ok[P.r]}
    if label == "tool":
        f = v["forced"] > 0
        m = v["miss"] > 0
        q.update(missed_rand_correct_hard=m[P.r] & ok[P.h], missed_hard_correct_rand=m[P.h] & ok[P.r], forced_flip=f[P.r] != f[P.h])
    out = {k: P.rate(x) for k, x in q.items()}
    out["asymmetry"] = tuple(a - b for a, b in zip(out["call_on_hard_only"], out["call_on_rand_only"]))
    ds = v["s1"][P.h] - v["s1"][P.r]
    out["score_shift_hard_minus_rand"] = (float(ds.mean()), (P.W @ ds) / P.W.sum(1))
    return out, {k: int(x.sum()) for k, x in q.items()}


def load(fam, ds):
    """arm -> (test rows, cal rows); ds: acl9 | acl7 | apibank"""
    tag = {"acl9": "d113h", "acl7": "d113_a7", "apibank": "d113_ab"}[ds]
    obs = {}
    for arm, m in ARMS[fam].items():
        p, c = RD / "sealed" / f"{tag}.{m}.R_name.test.jsonl", RD / f"d113c.{m}.R_name.dev.jsonl"
        if p.exists():
            obs[arm] = (A6.rows(p), A6.rows(c) if c.exists() else None)
    if ds != "acl9":                                             # S0-S2 were evaluated on these spent sets in D-110
        cfg = D10.load_cfg(ds)[0][fam]
        for a, b in {"S0": "R0", "S1": "SFT", "S2": "HN", "S1b": "SFTb", "S2b": "HNb"}.items():
            if b in cfg:
                obs[a] = (cfg[b]["test"], None)
    return obs


def vectors(D, obs, cal_items):
    J, F, V, CJ, taus = {}, {}, {}, {}, {}
    for a, (test, cal) in obs.items():
        jr = {r["id"]: r for r in test}
        assert set(D.ids) <= set(jr), (a, "incomplete rows")
        J[a] = {i: jr[i] for i in D.ids}
        F[a] = {i: (jr[i].get("forced") in D.items[i]["gold"]) if jr[i].get("forced") is not None else None for i in D.ids}
        V[a] = A6.arm_vectors(D, J[a], F[a])
        if cal:
            cr = {r["id"]: r for r in cal}
            CJ[a] = [cr[i] for i in sorted(cal_items)]
            taus[a + "+t"], taus[a + "_mr"] = fit_tau(CJ[a]), A6.tau_for_rate(CJ[a], 0.5)
            for s in ("+t", "_mr"):
                V[a + s] = A6.arm_vectors(D, A6.with_tau(J[a], F[a], taus[a + s]), F[a])
    return J, F, V, taus


def analyze(fam, ds, obs, items, cal_items):
    D = D10.Design(items)
    J, F, V, taus = vectors(D, obs, cal_items)
    trk = np.array([items[i]["track"] for i in D.ids])
    typ = np.array([str(items[i].get("subtype")) for i in D.ids])
    core = np.isin(trk, CORE_TRACKS) if ds != "apibank" else np.ones(D.n, bool)
    C = lambda x, y, m, s=core: A6.contrast(D, V[x], V[y], m, s)  # noqa: E731
    subs = {"core": core}
    if ds != "apibank":
        subs.update({t: core & (typ == t) for t in ("rand", "hard")})
        subs.update({f"{t}_{l}": core & (trk == t) & (typ == l) for t in CORE_TRACKS for l in ("rand", "hard")})
        subs.update({t: trk == t for t in CORE_TRACKS})
        subs["unflagged"] = core & np.array([not items[i]["provenance"]["flag_ambiguous"] for i in D.ids])
    subs.update({f"k{k}": core & np.array([items[i]["k"] == k for i in D.ids]) for k in sorted({e["k"] for e in items.values()})})
    r = {"items": D.n, "requests": D.n_clusters, "core_items": int(core.sum()), "core_requests": len({items[i]["provenance"]["pid"] for i, m in zip(D.ids, core) if m}), "taus": taus,
         "levels": {}, "extra_nocall_false_call": {}, "contrasts": {}, "pairs": {}, "prevalence": {}, "hidden_regression": {}, "matched": {}}
    obs_arms = list(obs)
    for a in V:
        r["levels"][a] = {s: {m: A6.summ(*A6.metric(D, V[a], m, k)) for m in LEVELS} for s, k in subs.items() if (s in ("core", "rand", "hard") or a in obs_arms) and k.any()}
        for kind in ("irrelevant", "intrinsic"):
            for t in ("rand", "hard"):
                k = (trk == kind) & (typ == t)
                if k.any():
                    r["extra_nocall_false_call"].setdefault(a, {})[f"{kind}_{t}"] = A6.summ(*A6.metric(D, V[a], "false_call", k))
    PAIR = [("S4", "S3"), ("S2", "S3"), ("S2", "S4"), ("S1", "S3"), ("S0", "S3"), ("S5", "S3"), ("S4", "S5"), ("S1", "S5"), ("S0", "S4"), ("S0", "S2"), ("S0", "S1"), ("S0", "S5"), ("S1", "S4"),
            ("S4b", "S3b"), ("S2b", "S3b"), ("S1b", "S3b"), ("S0", "S3b"), ("S0", "S4b"), ("S5b", "S3b"), ("S0", "S5b"), ("S4b", "S5b"), ("S3", "S3b"), ("S4", "S4b"),
            ("S4+t", "S3"), ("S4+t", "S3+t"), ("S4_mr", "S3_mr"), ("S2+t", "S3"), ("S2_mr", "S3_mr"), ("S1+t", "S3+t"), ("S1_mr", "S3_mr"), ("S5_mr", "S3_mr"), ("S5+t", "S3+t"),
            ("S4b+t", "S3b"), ("S4b_mr", "S3b_mr"), ("S5b_mr", "S3b_mr"), ("S0+t", "S3+t")]
    for x, y in PAIR:
        if x in V and y in V:
            r["contrasts"][f"{y}-{x}"] = {s: {m: C(x, y, m, subs[s]) for m in LEVELS} for s in ("core", "rand", "hard", "unflagged") if s in subs}
            for kind in ("irrelevant", "intrinsic"):
                for t in ("rand", "hard", "all"):
                    k = (trk == kind) & ((typ == t) | (t == "all"))
                    if k.any():
                        r["contrasts"][f"{y}-{x}"][f"{kind}_{t}"] = {"false_call": C(x, y, "false_call", k)}
    if ds != "apibank":
        PS = {}
        for lab in ("tool", "no_call"):
            P = Pairs(D, lab)
            r["pairs"][lab] = {"n": P.n, "arms": {}, "contrasts": {}}
            for a in V:
                st, cnt = pair_stats(P, V[a], lab)
                PS[lab, a] = st
                r["pairs"][lab]["arms"][a] = {k: {"point": round(float(p), 3), "ci95": pctl(b)} for k, (p, b) in st.items()} | {"counts": cnt}
            for x, y in PAIR:
                if (lab, x) in PS and (lab, y) in PS:
                    c = {}
                    for k in PS[lab, x]:
                        (px, bx), (py, by) = PS[lab, x][k], PS[lab, y][k]
                        c[k] = {"diff": round(float(py - px), 3), "ci95": pctl(by - bx), "p_boot": pboot(by - bx)}
                    (px, bx), (py, by) = PS[lab, x]["call_flip"], PS[lab, y]["call_flip"]
                    rel = 100 * (1 - by / np.maximum(bx, 1e-9))
                    c["call_flip_relative_reduction_pct"] = {"point": round(float(100 * (1 - py / max(px, 1e-9))), 2), "ci95": pctl(rel), "p_boot": pboot(rel)}
                    r["pairs"][lab]["contrasts"][f"{y}-{x}"] = c
    for y in ("S1", "S2", "S3", "S4", "S5", "S3b", "S4b", "S5b"):
        for x in ("S0", "S1"):
            if x in V and y in V and x != y:
                cs = {m: C(x, y, m) for m in ("joint@0.5", "call_acc", "nocall_acc")}
                dr = [m for m in ("call_acc", "nocall_acc") if cs[m]["diff_pp"] <= -HR_DROP and cs[m]["ci95"][1] < 0]
                r["hidden_regression"][f"{y}-{x}"] = dict(cs, declining=dr, hidden_regression=bool(cs["joint@0.5"]["diff_pp"] >= -1 and dr))
    rank = [a for a in ("S0", "S1", "S2", "S3", "S4", "S5") if a in V]
    for s in ("core", "rand", "hard"):
        if s in subs:
            pt = lambda a, p, k=subs[s]: A6.metric(D, V[a], f"joint@{p}", k)[0]  # noqa: E731
            e = {"levels": {a: {str(p): round(100 * pt(a, p), 2) for p in PREV} for a in rank}}
            e["ranking"] = {str(p): sorted(rank, key=lambda a, p=p: -e["levels"][a][str(p)]) for p in PREV}  # noqa: B023
            e["ends"] = {}
            for x, y in (("S4", "S3"), ("S2", "S3"), ("S1", "S3"), ("S5", "S3"), ("S1", "S4"), ("S1", "S2")):
                if x in V and y in V:
                    a, b = (A6.metric(D, V[y], m, subs[s])[0] - A6.metric(D, V[x], m, subs[s])[0] for m in ("call_acc", "nocall_acc"))
                    e["ends"][f"{y}-{x}"] = {"at_0.1": C(x, y, "joint@0.1", subs[s]), "at_0.9": C(x, y, "joint@0.9", subs[s]), "crossover_nocall_share": round(float(a / (a - b)), 3) if a * b < 0 else None}
            r["prevalence"][s] = e
    # matched-rate diagnostics on the holdout itself (not deployable): X re-thresholded to Y's call rate, overall and per list type
    for x, y in (("S4", "S3"), ("S2", "S3"), ("S4b", "S3b"), ("S5", "S3"), ("S1", "S3")):
        if x in V and y in V:
            t = A6.tau_for_rate([J[x][i] for i, m in zip(D.ids, core) if m], float(V[y]["called"][core].mean()))
            v1 = A6.arm_vectors(D, A6.with_tau(J[x], F[x], t), F[x])
            o = {"one_threshold": {m: A6.contrast(D, v1, V[y], m, core) for m in ("joint@0.5", "call_acc", "nocall_acc")}}
            if "rand" in subs:
                jj = {}
                for s in ("rand", "hard"):
                    ids = [i for i, m in zip(D.ids, subs[s]) if m]
                    ts = A6.tau_for_rate([J[x][i] for i in ids], float(V[y]["called"][subs[s]].mean()))
                    jj.update(A6.with_tau({i: J[x][i] for i in ids}, {i: F[x][i] for i in ids}, ts))
                v2 = A6.arm_vectors(D, {i: jj.get(i, J[x][i]) for i in D.ids}, F[x])
                o["one_threshold_per_list_type"] = {m: A6.contrast(D, v2, V[y], m, core) for m in ("joint@0.5", "call_acc", "nocall_acc")}
            r["matched"][f"{y}-{x}"] = o
    return r


def neutral(fam):
    """E3: call score and call rate on development lists after the request is replaced by an uninformative sentence"""
    from acl2_analyze import auroc
    out = {}
    for a, m in ARMS[fam].items():
        p = RD / f"d113_neutral.{m}.R_name.dev.jsonl"
        if p.exists():
            rs = A6.rows(p)
            s = {t: [A6.s1(r) for r in rs if r["subtype"] == t and A6.s1(r) is not None] for t in ("rand", "hard")}
            c = {t: 100 * float(np.mean([r["outcome"] in A6.CALLED for r in rs if r["subtype"] == t])) for t in s}
            out[a] = {"call_rate": {t: round(v, 1) for t, v in c.items()}, "mean_score": {t: round(float(np.mean(v)), 3) for t, v in s.items()},
                      "auroc_hard_vs_rand_list": round(100 * auroc(s["hard"], s["rand"]), 1), "n": len(rs)}
    return out


def registered(R):
    """primary tests (Holm over the superiority tests), noninferiority bounds, manipulation check and the frozen decision rule"""
    T = {}
    for fam, r in R.items():
        if "S3-S4" not in r["contrasts"]:
            continue
        c, p = r["contrasts"]["S3-S4"]["core"], r["pairs"]["tool"]["contrasts"]["S3-S4"]["call_flip_relative_reduction_pct"]
        T[f"{fam}.miss"] = dict(c["miss"], ok_size=c["miss"]["diff_pp"] <= -MISS_MIN)
        T[f"{fam}.flip"] = dict(p, ok_size=p["point"] >= FLIP_REL)
    for k, q in zip(T, A6.holm([t["p_boot"] for t in T.values()])):
        T[k]["p_holm"] = q
        d = T[k].get("diff_pp", -T[k].get("point", 0))
        T[k]["class"] = "supported" if q < 0.05 and d < 0 and T[k]["ok_size"] else ("significant, below the minimum effect" if q < 0.05 and d < 0 else "opposite direction" if q < 0.05 else "inconclusive")
    G = {}
    for fam, r in R.items():
        for y, x in (("S3", "S4"), ("S3b", "S4b")):
            if f"{y}-{x}" not in r["contrasts"]:
                continue
            c, k = r["contrasts"][f"{y}-{x}"]["core"], fam + ("" if y == "S3" else "_seed43")
            fc, se, cue = c["false_call"], c["forced"], r["pairs"]["tool"]["arms"][x]["asymmetry"]
            G[k] = {"false_call": dict(fc, status="within tolerance" if fc["ci95"][1] < FC_TOL else "exceeds tolerance" if fc["ci95"][0] > 0 and fc["diff_pp"] >= FC_TOL else "inconclusive"),
                    "selection": dict(se, status="within tolerance" if se["ci95"][0] > -SEL_TOL else "exceeds tolerance" if se["ci95"][1] < 0 and se["diff_pp"] <= -SEL_TOL else "inconclusive"),
                    "manipulation_check_control_asymmetry": dict(cue, passed=cue["point"] >= CUE_MIN and cue["ci95"][0] > 0),
                    "hidden_regression": {a: r["hidden_regression"].get(f"{a}-S0", {}).get("hidden_regression") for a in (y, x)}}
    sup = lambda f: all(T.get(f"{f}.{m}", {}).get("class") == "supported" for m in ("miss", "flip"))  # noqa: E731
    guard = lambda k: k in G and all(G[k][m]["status"] == "within tolerance" for m in ("false_call", "selection"))  # noqa: E731
    q = R["qwen"]
    s43 = "S3b-S4b" in q["contrasts"] and q["contrasts"]["S3b-S4b"]["core"]["miss"]["ci95"][1] < 0 and q["pairs"]["tool"]["contrasts"]["S3b-S4b"]["call_flip_relative_reduction_pct"]["ci95"][0] > 0
    if not G["qwen"]["manipulation_check_control_asymmetry"]["passed"]:
        dec = "INCONCLUSIVE"
    elif sup("qwen") and guard("qwen") and s43 and sup("granite") and guard("granite") and not G["qwen"]["hidden_regression"]["S3"]:
        dec = "GO"
    elif T["qwen.miss"]["class"] != "supported" and T["qwen.flip"]["class"] != "supported":
        dec = "NO-GO"
    else:
        dec = "CONDITIONAL GO"
    return {"tests": T, "guards": G, "seed43_replicates": bool(s43), "decision": dec}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    D10.B, D10.SEED = (2000 if a.selftest else B), SEED
    cal = {e["id"]: e for e in A6.rows(PT / "acl8/cal.jsonl")}
    if a.selftest:
        import d111_analyze as D11
        o, items, _, _ = D11.load("acl8", False)
        obs = {y: (o[x]["test"], o[x]["cal"]) for x, y in (("G0", "S0"), ("G1", "S3"), ("G2", "S4"), ("G4", "S1"), ("G5", "S2"))}
        r = analyze("qwen", "acl9", obs, items, cal)
        res = registered({"qwen": r})
        print(json.dumps(res, indent=1), json.dumps(r["pairs"]["tool"]["arms"]["S4"]), json.dumps(r["matched"]["S3-S4"]), r["prevalence"]["core"]["ends"]["S3-S4"])
        return
    fr = json.loads((ROOT / "results/D113_freeze.json").read_text())
    bad = [p for p, h in fr["files"].items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    assert not bad, f"frozen files changed: {bad}"
    excl = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"])
    H = {e["id"]: e for e in A6.rows(PT / "acl9/holdout.jsonl") if e["provenance"]["pid"] not in excl}
    res = {"decision": "D-113", "bootstrap": {"B": B, "seed": SEED, "unit": "request"}, "excluded_requests": len(excl), "acl9": {}, "spent": {}, "neutral": {}}
    jobs = {}
    with ThreadPoolExecutor(3) as ex:
        for fam in ARMS:
            if (o := load(fam, "acl9")):
                jobs["acl9", fam] = ex.submit(analyze, fam, "acl9", o, H, cal)
            for ds in ("acl7", "apibank"):
                o = load(fam, ds)
                if "S3" in o:
                    jobs[ds, fam] = ex.submit(analyze, fam, ds, o, D10.load_cfg(ds)[1], cal)
        for (ds, fam), j in jobs.items():
            (res["acl9"] if ds == "acl9" else res["spent"].setdefault(ds, {}))[fam] = j.result()
    res["neutral"] = {f: neutral(f) for f in ARMS}
    res["registered"] = registered(res["acl9"])
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res["registered"], indent=1))


if __name__ == "__main__":
    main()
