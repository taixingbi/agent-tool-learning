"""E1 (D-104): registered analysis of the one-time confirm3 evaluation (CPU; project .venv).

  .venv/bin/python paper1-post-training/skills/e1_analyze.py   -> results/E1_analysis.json

Hashed in results/E1_freeze.json before any confirm3 output existed. Unit: 440 independent requests, each at five
candidate counts (2,200 items). Paired request-clustered bootstrap, 10,000 resamples, seed 104001; Holm over the nine
registered contrasts. Joint correctness: correct tool or correct NO_CALL; an invalid output is an error; a row still
missing after the pass and its one technical retry counts as an error and is reported (an arm with > 1 % missing makes
its contrasts INCONCLUSIVE). Thresholds are copied from earlier freezes, never refit on confirm3.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "eval"),
                str(Path(__file__).resolve().parents[2] / "paper1-tool-routing")]
import e1_common as E  # noqa: E402
import s1_analyze as A1  # noqa: E402
import s1_common as S  # noqa: E402
import s2_analyze as A2  # noqa: E402
import s3_analyze as A3  # noqa: E402
import s4_analyze as A4  # noqa: E402
import s4_common as K  # noqa: E402

ROOT = S.ROOT
OUT = ROOT / "results/E1_analysis.json"
B, SEED = 10000, 104001
ITEMS_FILE, N_ITEMS, N_REQ, SEALED_DIR = E.CONFIRM3, 2200, 440, E.SEALED     # constants (a CPU dry run on UTRB-v1 rows patches them)
MME_PP, TOL_PP, MISSING_MAX = 3.0, 2.0, 0.01
CONTRASTS = [("C1_7B_Q2_vs_P0", "7B_Q2", "7B_P0", "input"), ("C2_7B_P3T_vs_P0", "7B_P3T", "7B_P0", "input"),
             ("C3_7B_P0Cal_vs_P0", "7B_P0Cal", "7B_P0", "input"), ("C4_7B_QC2_vs_P0", "7B_QC2", "7B_P0", "input"),
             ("C5_B_L3_vs_B_P0", "B_L3", "B_P0", "input"), ("C6_B_P3_vs_B_P0", "B_P3", "B_P0", "input"),
             ("C7_SFT_vs_B_P0", "SFT", "B_P0", "post"), ("C8_SFT_vs_B_L3", "SFT", "B_L3", "post"), ("C9_SFT_vs_7B_P0", "SFT", "7B_P0", "cross")]
CAL_REF = {"7B_Q2": "7B_P0Cal", "7B_P3T": "7B_P0Cal", "7B_QC2": "7B_P0Cal"}       # 7B prompt levers must also beat calibrated P0
DESCRIPTIVE = [("D1_7B_GEPAN_vs_P0", "7B_GEPAN", "7B_P0"), ("D2_7B_GEPAN_vs_P0Cal", "7B_GEPAN", "7B_P0Cal"),
               ("D3_7B_Q2_vs_P0Cal", "7B_Q2", "7B_P0Cal"), ("D4_7B_P3T_vs_P0Cal", "7B_P3T", "7B_P0Cal"),
               ("D5_7B_QC2_vs_P0Cal", "7B_QC2", "7B_P0Cal"), ("D6_SFTCal_vs_SFT", "SFTCal", "SFT"),
               ("D7_GRPOanc_vs_SFT", "GRPO_anc", "SFT"), ("D8_GRPOanc_vs_B_P0", "GRPO_anc", "B_P0"),
               ("D9_SFTCal_vs_7B_P0Cal", "SFTCal", "7B_P0Cal"), ("D10_SFT_vs_B_P3", "SFT", "B_P3")]
# matched call rate (7B prompt arms): P0 thresholded on S* (threshold from P0's S4 V2g rows) to the arm's development call rate
DEV_CALL_ROWS = {"7B_Q2": [K.RUNS / "val/Q2.V2g.jsonl"], "7B_P3T": [K.RUNS / "val/P3T.V2g.jsonl"],
                 "7B_QC2": [ROOT / "results/pt_runs/e2/val/QC2.V2g.jsonl"], "7B_GEPAN": [ROOT / "results/pt_runs/e2/val/cand8.V2gH.jsonl"]}


class Boot10k(A1.Boot):
    def __init__(self, pids):
        self.keys = sorted(set(pids.values()))
        self.k2i = {k: i for i, k in enumerate(self.keys)}
        self.idx = np.random.default_rng(SEED).integers(0, len(self.keys), size=(B, len(self.keys)))
        self.pids = pids


def s1score(r):
    pc, pn = r.get("p_call"), r.get("p_nc")
    if pc is None or pn is None:
        return None
    return math.log(max(pc, 1e-12)) - math.log(max(pn, 1e-12))


def sft_cal(rows, items, tau):
    """confirm2's derived calibrated SFT: call iff top-20 score >= tau (missing -> no call), then SFT's forced choice"""
    out = {}
    for i, r in rows.items():
        x = s1score(r)
        call = x is not None and x >= tau
        e = items[i]
        if call:
            o = ("correct_tool" if r.get("forced") in e["gold"] else "wrong_tool") if e["label"] == "tool" else "unnecessary_call"
            pred = r.get("forced")
        else:
            o, pred = ("missed_call" if e["label"] == "tool" else "correct_no_call"), "NO_CALL"
        out[i] = dict(r, pred=pred, outcome=o)
    return out


def verdict(c, cal, missing_bad):
    prot = (c["nocall_acc"]["diff_pp"] >= -TOL_PP and c["correct_tool"]["diff_pp"] >= -TOL_PP and c["forced_choice"]["diff_pp"] >= -TOL_PP
            and c["missed_call"]["diff_pp"] <= TOL_PP)
    if missing_bad:
        return "INCONCLUSIVE (missing rows)", prot
    pos = c["diff_pp"] >= MME_PP and c["ci95_pp"][0] > 0 and c["p_holm"] < 0.05 and prot and (cal is None or cal["ci95_pp"][0] > 0)
    if pos:
        return "CONFIRMED POSITIVE", prot
    if c["ci95_pp"][1] < MME_PP:
        return "CONFIRMED NULL (CI excludes a +3 pp benefit)", prot
    return "INCONCLUSIVE", prot


def main():
    items = {e["id"]: e for e in S.rows(ITEMS_FILE)}
    assert len(items) == N_ITEMS and (ITEMS_FILE != E.CONFIRM3 or E.sha_file(E.CONFIRM3) == E.CONFIRM3_SHA)
    ids = sorted(items)
    pids = {i: items[i]["provenance"]["pid"] for i in ids}
    assert len(set(pids.values())) == N_REQ
    bt = Boot10k(pids)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    seal = json.loads((SEALED_DIR / "SEALED.json").read_text())
    rows, files, missing = {}, {}, {}
    for a in E.ARMS:
        p = SEALED_DIR / f"{a}.confirm3.jsonl"
        if not p.exists():
            continue
        rs = S.rows(p)
        ids_a = [r["id"] for r in rs]
        assert len(ids_a) == len(set(ids_a)), f"duplicate rows in {a}"
        assert set(ids_a) == set(items), f"incomplete rows in {a}"
        rows[a] = {r["id"]: r for r in rs}
        missing[a] = sum(r["outcome"] == "skipped" for r in rs)
        files[a] = {"file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else p.name, "sha256": E.sha_file(p), "seal_verified": seal[p.name]["sha256"] == E.sha_file(p),
                    "system_sha256": rs[0]["system_sha256"], "model": rs[0]["model"], "skipped": missing[a]}
    if "7B_P0" in rows:
        rows["7B_P0Cal"] = A4.calibrated(rows["7B_P0"], items, E.TAU_P0CAL)
        missing["7B_P0Cal"] = missing["7B_P0"]
    if "SFT" in rows:
        rows["SFTCal"] = sft_cal(rows["SFT"], items, E.TAU_SFTCAL)
        missing["SFTCal"] = missing["SFT"]
    out = {"decision": "D-104", "status": "one-time independent confirmation on confirm3 (440 requests, 2,200 items)", "row_files": files,
           "missing_rows": missing, "thresholds": {"7B_P0Cal_tau_exact": E.TAU_P0CAL, "SFTCal_tau_top20": E.TAU_SFTCAL},
           "bootstrap": {"resamples": B, "seed": SEED, "clusters": N_REQ}, "arms_absent": [a for a in E.ARMS if a not in rows]}
    J = lambda c: (lambda i: float(rows[c][i]["outcome"] in K.OK))  # noqa: E731
    R = lambda c: rows[c]  # noqa: E731
    out["metrics"] = {a: A1.metrics(rows[a], ids, items, bt) for a in rows}
    for a in rows:
        out["metrics"][a]["by_k"] = {k: bt.mean(J(a), [i for i in ids if items[i]["k"] == k])["pp"] for k in S.KS}
        out["metrics"][a]["call_rate_all"] = round(100 * float(np.mean([K.called(rows[a][i]) for i in ids])), 2)
    res, ps = {}, []
    for cid, a, b, _ in CONTRASTS:
        if a in rows and b in rows:
            res[cid] = A3.components(bt, a, b, ids, items, tool, nc, J, R)
            ps.append((cid, res[cid]["p_boot"]))
    for (cid, _), pa in zip(ps, A1.holm([p for _, p in ps])):
        res[cid]["p_holm"] = round(pa, 5)
    cal = {}
    for cid, a, b, kind in CONTRASTS:
        if cid not in res:
            continue
        cref = CAL_REF.get(a)
        cal[cid] = bt.diff(J(a), J(cref), ids) if cref and cref in rows else None
        bad = any(missing.get(x, 0) > MISSING_MAX * len(ids) for x in (a, b))
        if kind == "input":
            res[cid]["vs_calibrated_reference"] = cal[cid]
            res[cid]["verdict"], res[cid]["protected_within_2pp"] = verdict(res[cid], cal[cid], bad)
        else:
            sig = res[cid]["ci95_pp"][0] > 0 or res[cid]["ci95_pp"][1] < 0
            res[cid]["verdict"] = ("INCONCLUSIVE (missing rows)" if bad else
                                   ("DIFFERENCE DETECTED" if (sig and res[cid]["p_holm"] < 0.05) else "NO DIFFERENCE DETECTED (not an equivalence result)"))
    out["contrasts"] = res
    out["descriptive"] = {cid: A3.components(bt, a, b, ids, items, tool, nc, J, R) for cid, a, b in DESCRIPTIVE if a in rows and b in rows}
    # ---------------- propensity vs discrimination
    lab = np.array([1 if items[i]["label"] == "tool" else 0 for i in ids])
    k2i = {k: n for n, k in enumerate(bt.keys)}
    cl = np.array([k2i[pids[i]] for i in ids])
    members = [np.flatnonzero(cl == c) for c in range(len(bt.keys))]
    raw = [a for a in rows if a not in ("7B_P0Cal", "SFTCal")]
    sx = {a: np.array([K.s_exact(rows[a][i]) if K.s_exact(rows[a][i]) is not None else -1e9 for i in ids]) for a in raw}
    out["exact_score_missing"] = {a: int(sum(rows[a][i].get("lp_no_exact") is None for i in ids)) for a in raw}
    out["auroc_exact"] = {a: round(A2.auroc_vec(s, lab), 4) for a, s in sx.items()}
    ref = {a: ("7B_P0" if E.ARMS[a][0] == "7B" else "B_P0") for a in raw}
    ad = {}
    for a in raw:
        r0 = ref[a]
        if a == r0 or r0 not in sx:
            continue
        ds = [A2.auroc_vec(sx[a][ix], lab[ix]) - A2.auroc_vec(sx[r0][ix], lab[ix]) for ix in (np.concatenate([members[c] for c in r_]) for r_ in bt.idx[:2000])]
        ad[a] = {"vs": r0, "diff": round(out["auroc_exact"][a] - out["auroc_exact"][r0], 4),
                 "ci95": [round(float(np.quantile(ds, .025)), 4), round(float(np.quantile(ds, .975)), 4)]}
    out["auroc_exact_diff"] = ad
    mcr = {}
    if "7B_P0" in rows:
        p0v = S.rows(K.RUNS / "val/P0.V2g.jsonl")
        for a, files_ in DEV_CALL_ROWS.items():
            if a not in rows:
                continue
            vr = [r for f in files_ for r in S.rows(f)]
            vid = {r["id"] for r in vr}
            sc = np.sort([K.s_exact(r) for r in p0v if r["id"] in vid and K.s_exact(r) is not None])
            target = float(np.mean([K.called(r) for r in vr]))
            t = float(np.quantile(sc, 1 - target))
            calr = A4.calibrated(rows["7B_P0"], items, t)
            rows_m = {a: rows[a], "_m": calr}
            Jm = lambda c, rows_m=rows_m: (lambda i: float(rows_m[c][i]["outcome"] in K.OK))  # noqa: E731
            comp = A3.components(bt, a, "_m", ids, items, tool, nc, Jm, lambda c, rows_m=rows_m: rows_m[c])
            mcr[a] = {"dev_call_rate": round(target, 4), "dev_rows": [str(f.relative_to(ROOT)) for f in files_], "tau": round(t, 4),
                      "P0_matched_confirm3_call_rate": round(float(np.mean([K.called(calr[i]) for i in ids])), 4),
                      "arm_minus_P0_matched": {k: comp[k] for k in ("diff_pp", "ci95_pp", "p_boot", "nocall_acc", "correct_tool", "forced_choice", "missed_call", "invalid")}}
    out["matched_call_rate"] = mcr
    # ---------------- subgroups (descriptive)
    groups = {**{f"k{k}": [i for i in ids if items[i]["k"] == k] for k in S.KS},
              "ambiguous": [i for i in ids if items[i]["provenance"].get("flag_ambiguous")],
              "unambiguous": [i for i in ids if not items[i]["provenance"].get("flag_ambiguous")],
              "fine_grained_tool": [i for i in tool if items[i]["provenance"].get("fine_grained")],
              **{f"nocall_{k}": [i for i in nc if (items[i]["provenance"].get("nocall_kind") or "other") == k]
                 for k in sorted({items[i]["provenance"].get("nocall_kind") or "other" for i in nc})}}
    out["subgroup_n"] = {g: len(s) for g, s in groups.items()}
    out["subgroups"] = {g: {a: (bt.mean(J(a), s)["pp"] if s else None) for a in rows} for g, s in groups.items()}
    out["transitions"] = {}
    for a, b in (("SFT", "B_P0"), ("7B_Q2", "7B_P0"), ("7B_P3T", "7B_P0"), ("B_L3", "B_P0"), ("B_P3", "B_P0"), ("7B_GEPAN", "7B_P0")):
        if a in rows and b in rows:
            t = collections.defaultdict(collections.Counter)
            for i in ids:
                t[rows[b][i]["outcome"]][rows[a][i]["outcome"]] += 1
            out["transitions"][f"{b}->{a}"] = {k: dict(v) for k, v in t.items()}
    eff = {}
    for a in raw:
        c = rows[a]
        lat = [c[i]["latency_a"] for i in ids if c[i].get("latency_a") is not None]
        eff[a] = {"prompt_tokens_mean": round(float(np.mean([c[i]["n_prompt"] for i in ids if c[i].get("n_prompt")])), 1),
                  "output_tokens_mean": round(float(np.mean([c[i]["n_out"] for i in ids if c[i].get("n_out") is not None])), 3),
                  "latency_a_p50_s": round(float(np.quantile(lat, .5)), 4) if lat else None, "latency_a_p95_s": round(float(np.quantile(lat, .95)), 4) if lat else None}
    out["efficiency_cells"] = eff
    # ---------------- registered summary decision
    inp = [res[c[0]]["verdict"] for c in CONTRASTS if c[3] == "input" and c[0] in res]
    if len(inp) < 6:
        summ = "INCOMPLETE (input-side contrasts missing)"
    elif any(v.startswith("CONFIRMED POSITIVE") for v in inp):
        summ = "POSITIVE: at least one input-side lever confirmed"
    elif all(v.startswith("CONFIRMED NULL") for v in inp):
        summ = "INPUT-SIDE NULL CONFIRMED: every input-side contrast excludes a +3 pp benefit"
    else:
        summ = "PARTIAL: some input-side contrasts INCONCLUSIVE"
    out["registered_summary"] = {"input_side": summ, "post_training_C7": res.get("C7_SFT_vs_B_P0", {}).get("verdict"),
                                 "post_training_vs_input_C8": res.get("C8_SFT_vs_B_L3", {}).get("verdict"), "cross_C9": res.get("C9_SFT_vs_7B_P0", {}).get("verdict")}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"contrasts": {k: (v["diff_pp"], v["ci95_pp"], v["p_holm"], v["verdict"]) for k, v in res.items()},
                      "summary": out["registered_summary"], "missing": missing, "absent": out["arms_absent"]}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
