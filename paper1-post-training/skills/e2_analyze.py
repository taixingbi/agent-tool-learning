"""E2-E (D-103): registered screening analysis on UTRB-v1 (CPU; project .venv).

  .venv/bin/python paper1-post-training/skills/e2_analyze.py   -> results/E2_analysis.json

Hashed in results/E2_freeze.json before GEPA ran. Same estimators as S4 (s4_analyze / s3_analyze / s1_analyze):
request-clustered paired bootstrap over the 568 UTRB-v1 requests (4,000 resamples, s1_analyze seed), Holm over the six
registered contrasts. Arms (Qwen2.5-7B, identical 2,840 items):
  reused S4 rows: P0, Q1, Q2, Q3 (= P0 text), QC (S4 Q-Control, flawed: duplicated protocol sentence), P3T
  new E2 rows:    GEPA, QC2 (clean length-matched generic control), GEPAN (GEPA-native, only if != GEPA)
  derived:        P0-Cal (S4 threshold: fit on P0's O2m + V2g rows), GEPA-Cal (threshold fit on GEPA's O2m + V2g rows)
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import s1_common as S  # noqa: E402
import s1_analyze as A1  # noqa: E402
import s2_analyze as A2  # noqa: E402
import s3_analyze as A3  # noqa: E402
import s4_analyze as A4  # noqa: E402
import s4_common as K  # noqa: E402

ROOT = S.ROOT
E2 = ROOT / "results/pt_runs/e2"
S4S, S4V = K.RUNS / "sealed", K.RUNS / "val"
OK = K.OK
MME_PP, TOL_PP = 3.0, 2.0
CONTRASTS = [("C1_PRIMARY_GEPA_vs_P0", "GEPA", "P0"), ("C2_CRIT_GEPA_vs_P0Cal", "GEPA", "P0Cal"), ("C3_GEPA_vs_Q1", "GEPA", "Q1"),
             ("C4_GEPA_vs_Q2", "GEPA", "Q2"), ("C5_CRIT_GEPA_vs_QC2", "GEPA", "QC2"), ("C6_GEPACal_vs_P0Cal", "GEPACal", "P0Cal")]
DESCRIPTIVE = [("D1_GEPA_vs_QC_S4", "GEPA", "QC"), ("D2_GEPA_vs_P3T", "GEPA", "P3T"), ("D3_QC2_vs_P0", "QC2", "P0"),
               ("D4_GEPAN_vs_P0", "GEPAN", "P0"), ("D5_GEPACal_vs_GEPA", "GEPACal", "GEPA"), ("D6_GEPA_vs_Q3", "GEPA", "Q3")]
OUT = ROOT / "results/E2_analysis.json"
META = ROOT / "results/E2_screen_meta.json"
GEPA_TXT = ROOT / "paper1-post-training/skills/prompts/e2/GEPA.txt"
ADEQ = {"min_metric_calls_stage1": 4500, "min_nonseed_pool": 3, "min_usable_proposal_share": 0.5}


def adequacy():
    led = [json.loads(l) for l in open(E2 / "gepa/ledger.jsonl")]
    res = json.loads((E2 / "gepa/result.json").read_text())
    refl = [json.loads(l) for l in open(E2 / "gepa/reflections.jsonl")]
    ev = [x for x in led if x["kind"] == "evaluate"]
    first = ev[0]["system_sha256"]
    child = [x for x in ev if x["n"] <= 10 and x["system_sha256"] != first]
    # a proposal is usable if its first (child) evaluation was not rejected by the content checks
    seen, usable, total = set(), 0, 0
    for x in child:
        if x["system_sha256"] in seen:
            continue
        seen.add(x["system_sha256"])
        total += 1
        usable += not x["violations"]
    ends = [x for x in led if x["kind"] == "stage_end"]
    calls1 = ends[0]["total_metric_calls"] if ends else res["total_metric_calls"]
    a = {"metric_calls_stage1": calls1, "metric_calls_total": res["total_metric_calls"], "nonseed_pool": len(res["candidates"]) - 1,
         "proposals_evaluated": total, "usable_proposal_share": round(usable / max(1, total), 4), "reflection_calls": len(refl),
         "health_stops": [x.get("health_stop") for x in ends if x.get("health_stop")]}
    a["flags"] = {"A1_budget_used": calls1 >= ADEQ["min_metric_calls_stage1"] and not a["health_stops"],
                  "A2_search_moved": a["nonseed_pool"] >= ADEQ["min_nonseed_pool"],
                  "A3_reflection_usable": a["usable_proposal_share"] >= ADEQ["min_usable_proposal_share"]}
    return a


def decide(c1, c2, c5, mc, adeq):
    tol = (c1["nocall_acc"]["diff_pp"] >= -TOL_PP and c1["correct_tool"]["diff_pp"] >= -TOL_PP and c1["forced_choice"]["diff_pp"] >= -TOL_PP
           and c1["missed_call"]["diff_pp"] <= TOL_PP)
    crit = {"1_C1_ge_MME_ci_gt_0_holm": c1["diff_pp"] >= MME_PP and c1["ci95_pp"][0] > 0 and c1.get("p_holm", 1) < 0.05,
            "2_beats_P0Cal": bool(c2 and c2["ci95_pp"][0] > 0), "3_beats_QC2": bool(c5 and c5["ci95_pp"][0] > 0),
            "4_protected_metrics_within_2pp": bool(tol), "5_beats_P0_at_matched_call_rate": bool(mc and mc["ci95_pp"][0] > 0),
            "6_C1_ci_upper_lt_MME": c1["ci95_pp"][1] < MME_PP, "7_C1_ci_gt_0": c1["ci95_pp"][0] > 0,
            "8_adequate": all(adeq["flags"].values())}
    crit = {k: bool(v) for k, v in crit.items()}
    if all(crit[k] for k in ("1_C1_ge_MME_ci_gt_0_holm", "2_beats_P0Cal", "3_beats_QC2", "4_protected_metrics_within_2pp", "5_beats_P0_at_matched_call_rate")):
        return crit, "GO"
    if not crit["8_adequate"]:
        return crit, "INCONCLUSIVE"
    if crit["6_C1_ci_upper_lt_MME"]:
        if all(crit[k] for k in ("7_C1_ci_gt_0", "2_beats_P0Cal", "3_beats_QC2", "4_protected_metrics_within_2pp")):
            return crit, "CONDITIONAL GO"
        return crit, "NO-GO"
    if crit["7_C1_ci_gt_0"]:
        return crit, "CONDITIONAL GO"
    return crit, "INCONCLUSIVE"


def load(p):
    return {r["id"]: r for r in S.rows(p)}


def main():
    items = {e["id"]: e for e in S.utrb_items()}
    ids = sorted(items)
    ann = json.load(open(ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))["annotations"]
    pids = {i: items[i]["provenance"]["pid"] for i in ids}
    bt = A1.Boot(pids)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    seal4 = json.loads((S4S / "SEALED.json").read_text())
    seal2 = json.loads((E2 / "sealed/SEALED.json").read_text()) if (E2 / "sealed/SEALED.json").exists() else {}
    meta = json.loads(META.read_text())
    rows, files = {}, {}
    for a in ("P0", "Q1", "Q2", "Q3", "QC", "P3T"):
        p = S4S / f"{a}.utrb.jsonl"
        rows[a] = load(p)
        files[a] = {"file": str(p.relative_to(ROOT)), "sha256": S.sha(p), "seal_verified": seal4[p.name]["sha256"] == S.sha(p), "source": "S4 (reused)"}
    for a in ("GEPA", "QC2", "GEPAN"):
        p = E2 / f"sealed/{a}.utrb.jsonl"
        if p.exists():
            rows[a] = load(p)
            files[a] = {"file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else p.name, "sha256": S.sha(p), "seal_verified": seal2[p.name]["sha256"] == S.sha(p), "source": "E2"}
        elif a in meta.get("aliases", {}):
            rows[a] = rows[meta["aliases"][a]]
            files[a] = {"alias_of": meta["aliases"][a]}
    for a in rows:
        assert set(rows[a]) == set(items), a
    # ---------------- calibrated arms (development data only)
    dev_items = {e["id"]: e for f in (K.O2M, K.V2G) for e in S.rows(f)}
    p0dev = S.rows(S4V / "P0.O2m.jsonl") + S.rows(S4V / "P0.V2g.jsonl")
    tau0, acc0 = A4.fit_tau(p0dev, dev_items)
    rows["P0Cal"] = A4.calibrated(rows["P0"], items, tau0)
    gtext = GEPA_TXT.read_text()
    if gtext == K.P0:
        gdev, taug, accg = p0dev, tau0, acc0
    else:
        gdev = S.rows(E2 / "val/GEPA.O2m.jsonl") + S.rows(E2 / "val/GEPA.Dpareto.jsonl") + S.rows(E2 / "val/GEPA.V2gH.jsonl")
        taug, accg = A4.fit_tau(gdev, dev_items)
    assert len(gdev) == len(dev_items)
    rows["GEPACal"] = A4.calibrated(rows["GEPA"], items, taug)
    out = {"decision": "D-103", "status": "screening on UTRB-v1 (development-era); NOT confirmation", "row_files": files,
           "calibration": {"P0Cal": {"tau": tau0, "dev_joint_at_tau": round(100 * acc0, 2)}, "GEPACal": {"tau": taug, "dev_joint_at_tau": round(100 * accg, 2)},
                           "dev_items": len(dev_items)}}
    J = lambda c: (lambda i: float(rows[c][i]["outcome"] in OK))  # noqa: E731
    R = lambda c: rows[c]  # noqa: E731
    out["metrics"] = {a: A1.metrics(rows[a], ids, items, bt) for a in rows}
    for a in rows:
        out["metrics"][a]["by_k"] = {k: bt.mean(J(a), [i for i in ids if items[i]["k"] == k])["pp"] for k in S.KS}
        out["metrics"][a]["call_rate_all"] = round(100 * float(np.mean([K.called(rows[a][i]) for i in ids])), 2)
    res, ps = {}, []
    for cid, a, b in CONTRASTS:
        if a in rows and b in rows:
            res[cid] = A3.components(bt, a, b, ids, items, tool, nc, J, R)
            ps.append((cid, res[cid]["p_boot"]))
    for (cid, _), pa in zip(ps, A1.holm([p for _, p in ps])):
        res[cid]["p_holm"] = round(pa, 5)
    out["contrasts"] = res
    out["descriptive"] = {cid: A3.components(bt, a, b, ids, items, tool, nc, J, R) for cid, a, b in DESCRIPTIVE if a in rows and b in rows}
    # ---------------- propensity vs discrimination
    lab = np.array([1 if items[i]["label"] == "tool" else 0 for i in ids])
    k2i = {k: n for n, k in enumerate(bt.keys)}
    cl = np.array([k2i[pids[i]] for i in ids])
    members = [np.flatnonzero(cl == c) for c in range(len(bt.keys))]
    raw = [a for a in rows if a not in ("P0Cal", "GEPACal")]
    sx = {a: np.array([K.s_exact(rows[a][i]) if K.s_exact(rows[a][i]) is not None else -1e9 for i in ids]) for a in raw}
    out["exact_score_missing"] = {a: int(sum(rows[a][i].get("lp_no_exact") is None for i in ids)) for a in raw}
    out["auroc_exact"] = {a: round(A2.auroc_vec(s, lab), 4) for a, s in sx.items()}
    ad = {}
    for a in raw:
        if a == "P0":
            continue
        ds = [A2.auroc_vec(sx[a][ix], lab[ix]) - A2.auroc_vec(sx["P0"][ix], lab[ix]) for ix in (np.concatenate([members[c] for c in r_]) for r_ in bt.idx[:1000])]
        ad[a] = {"diff": round(out["auroc_exact"][a] - out["auroc_exact"]["P0"], 4), "ci95": [round(float(np.quantile(ds, .025)), 4), round(float(np.quantile(ds, .975)), 4)]}
    out["auroc_exact_diff_vs_P0"] = ad
    # forced-choice (tool discrimination) is in contrasts[...]["forced_choice"]; matched call rate: P0 thresholded on S* to
    # the arm's V2g call rate (threshold from P0's V2g rows; development data only)
    p0v = S.rows(S4V / "P0.V2g.jsonl")
    sc = np.sort([K.s_exact(r) for r in p0v if K.s_exact(r) is not None])
    v2g = {"GEPA": (S.rows(E2 / "val/GEPA.Dpareto.jsonl") + S.rows(E2 / "val/GEPA.V2gH.jsonl")) if gtext != K.P0 else p0v,
           "QC2": S.rows(E2 / "val/QC2.V2g.jsonl") if (E2 / "val/QC2.V2g.jsonl").exists() else None}
    for a in ("Q1", "Q2", "QC", "P3T"):
        v2g[a] = S.rows(S4V / f"{a}.V2g.jsonl")
    mcr = {}
    for a, vr in v2g.items():
        if not vr or a not in rows:
            continue
        target = float(np.mean([K.called(r) for r in vr]))
        t = float(np.quantile(sc, 1 - target)) if 0 < target < 1 else (-1e9 if target >= 1 else 1e9)
        cal = A4.calibrated(rows["P0"], items, t)
        mcr[a] = {"arm_V2g_call_rate": round(target, 4), "tau": round(t, 4), "P0_matched_utrb_call_rate": round(float(np.mean([K.called(cal[i]) for i in ids])), 4),
                  "P0_matched_utrb_joint": round(100 * float(np.mean([cal[i]["outcome"] in OK for i in ids])), 2),
                  "arm_minus_P0_matched": bt.diff(J(a), lambda i, cal=cal: float(cal[i]["outcome"] in OK), ids),
                  "arm_minus_P0_matched_components": A3.components(bt, a, "_m", ids, items, tool, nc,
                                                                   lambda c: (J(a) if c == a else (lambda i, cal=cal: float(cal[i]["outcome"] in OK))),
                                                                   lambda c: rows[a] if c == a else cal)}
    out["matched_call_rate"] = mcr
    # errors GEPA corrects that P0-Cal does not (and vice versa)
    tr = collections.Counter()
    for i in ids:
        g, c = rows["GEPA"][i]["outcome"], rows["P0Cal"][i]["outcome"]
        tr[(("GEPA_ok" if g in OK else "GEPA_" + g), ("P0Cal_ok" if c in OK else "P0Cal_" + c))] += 1
    out["GEPA_vs_P0Cal_cells"] = {f"{a}|{b}": n for (a, b), n in sorted(tr.items())}
    # ---------------- subgroups (candidate count, ambiguity, density, track)
    groups = {"ambiguous": [i for i in ids if ann[i]["flag_ambiguous"]], "unambiguous": [i for i in ids if not ann[i]["flag_ambiguous"]],
              "high_density": [i for i in ids if ann[i]["high_density"]], **{f"track_{t}": [i for i in ids if items[i]["track"] == t] for t in ("seen_tool", "unseen_tool", "unseen_family", "nocall")},
              **{f"k{k}": [i for i in ids if items[i]["k"] == k] for k in S.KS}}
    out["subgroups"] = {g: {a: bt.diff(J(a), J("P0"), s)["diff_pp"] for a in rows if a != "P0"} | {"P0_joint": bt.mean(J("P0"), s)["pp"], "n": len(s)} for g, s in groups.items()}
    out["subgroup_ci_GEPA"] = {g: bt.diff(J("GEPA"), J("P0"), s) for g, s in groups.items()}
    out["subgroup_ci_GEPA_vs_P0Cal"] = {g: bt.diff(J("GEPA"), J("P0Cal"), s) for g, s in groups.items()}
    out["transitions_P0_to"] = {}
    for a in rows:
        if a == "P0":
            continue
        t = collections.defaultdict(collections.Counter)
        for i in ids:
            t[rows["P0"][i]["outcome"]][rows[a][i]["outcome"]] += 1
        out["transitions_P0_to"][a] = {k: dict(v) for k, v in t.items()}
    # ---------------- efficiency
    eff = {}
    for a in raw:
        c = rows[a]
        q = lambda k, p: round(float(np.quantile([c[i][k] for i in ids if c[i].get(k) is not None], p)), 4)  # noqa: E731
        eff[a] = {"prompt_tokens_mean": round(float(np.mean([c[i]["n_prompt"] for i in ids])), 1), "output_tokens_mean": round(float(np.mean([c[i]["n_out"] for i in ids])), 3),
                  "latency_a_p50_s": q("latency_a", .5), "latency_a_p95_s": q("latency_a", .95), "cached_tokens_mean": round(float(np.mean([c[i].get("cached") or 0 for i in ids])), 1)}
    out["efficiency_cells"] = eff
    lp = E2 / "latency_probe.jsonl"
    if lp.exists():
        pr = collections.defaultdict(list)
        for r in S.rows(lp):
            if r["latency_s"] is not None:
                pr[r["arm"]].append(r)
        out["latency_probe"] = {a: {"n": len(x), "p50_s": round(float(np.median([r["latency_s"] for r in x])), 4), "p95_s": round(float(np.quantile([r["latency_s"] for r in x], .95)), 4),
                                    "prompt_tokens_mean": round(float(np.mean([r["prompt_tokens"] for r in x])), 1)} for a, x in pr.items()}
    out["screen_meta"] = meta
    out["adequacy"] = adq = adequacy()
    if all(c in res for c in ("C1_PRIMARY_GEPA_vs_P0", "C2_CRIT_GEPA_vs_P0Cal", "C5_CRIT_GEPA_vs_QC2")):
        out["criteria"], out["registered_outcome"] = decide(res["C1_PRIMARY_GEPA_vs_P0"], res["C2_CRIT_GEPA_vs_P0Cal"], res["C5_CRIT_GEPA_vs_QC2"],
                                                            mcr.get("GEPA", {}).get("arm_minus_P0_matched"), adq)
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"tau": out["calibration"], "contrasts": {k: (v["diff_pp"], v["ci95_pp"], v.get("p_holm")) for k, v in res.items()},
                      "matched": {k: (v["arm_minus_P0_matched"]["diff_pp"], v["arm_minus_P0_matched"]["ci95_pp"]) for k, v in mcr.items()},
                      "auroc": ad, "adequacy": adq, "criteria": out.get("criteria"), "outcome": out.get("registered_outcome")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
