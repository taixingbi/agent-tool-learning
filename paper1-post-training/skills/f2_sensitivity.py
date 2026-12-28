"""F2 (D-105): post hoc, exploratory sensitivity analysis on stored predictions (CPU only; no inference; no label changed).

  .venv/bin/python paper1-post-training/skills/f2_sensitivity.py   -> results/F2_sensitivity.json

Procedures and subsets are frozen in reports/F2_sensitivity_preregistration.md (hashes in results/F2_freeze.json,
written before this script produced any output). The registered E1 / confirm2 / UTRB-v1 results remain primary.

Statistic: pooled item-level joint-accuracy difference, paired request-clustered bootstrap (10,000 resamples, seed
104001, all requests of the set resampled; excluded items carry weight 0), percentage points.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("paper1-post-training/skills", "paper1-post-training/eval", "paper1-tool-routing", "paper1-post-training/benchmark"):
    sys.path.insert(0, str(ROOT / p))
import e1_analyze as EA  # noqa: E402
import e1_common as E  # noqa: E402
import s1_common as S  # noqa: E402
import s4_analyze as A4  # noqa: E402
import s4_common as K  # noqa: E402

OUT = ROOT / "results/F2_sensitivity.json"
F1 = ROOT / "results/F1_data_quality_audit.json"
B, SEED, NOISE_SEED, B_NOISE, DRAWS = 10000, 104001, 105001, 2000, 500
EPS = (0.01, 0.02, 0.05, 0.10, 0.20)
MME = 3.0
MIN_REQ = 20
RUNS = ROOT / "results/pt_runs"
CONTRASTS = [("C1", "7B_Q2", "7B_P0", "input"), ("C2", "7B_P3T", "7B_P0", "input"), ("C3", "7B_P0Cal", "7B_P0", "input"),
             ("C4", "7B_QC2", "7B_P0", "input"), ("C5", "B_L3", "B_P0", "input"), ("C6", "B_P3", "B_P0_s2", "input"),
             ("C7", "SFT", "B_P0", "post"), ("C8", "SFT", "B_L3", "post"), ("C9", "SFT", "7B_P0", "cross"), ("D7", "GRPO_anc", "SFT", "desc")]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p, ids):
    seal = json.loads((p.parent / "SEALED.json").read_text())
    assert seal[p.name]["sha256"] == sha(p), p
    rs = {r["id"]: r for r in S.rows(p)}
    assert set(ids) <= set(rs), p
    return {i: rs[i] for i in ids}


def arms_confirm3(items, ids):
    a = {x: load(E.SEALED / f"{x}.confirm3.jsonl", ids) for x in E.ARMS}
    a["7B_P0Cal"] = A4.calibrated(a["7B_P0"], items, E.TAU_P0CAL)
    a["SFTCal"] = EA.sft_cal(a["SFT"], items, E.TAU_SFTCAL)
    a["B_P0_s2"] = a["B_P0"]                        # one base arm on confirm3
    return a


def arms_confirm2(items, ids):
    d = RUNS / "confirm2/sealed"
    a = {"B_P0": load(d / "c2.n7sft.R_name.confirm2.jsonl", ids), "SFT": load(d / "c2.sftconv.R_name.confirm2.jsonl", ids),
         "GRPO_anc": load(d / "c2.anc025.R_name.confirm2.jsonl", ids),
         "7B_P0": load(RUNS / "confirm2_7b/sealed/c2.Qwen2.5-7B-Instruct.R_name.confirm2.jsonl", ids)}
    a["SFTCal"] = EA.sft_cal(a["SFT"], items, E.TAU_SFTCAL)
    return a


def arms_utrb(items, ids):
    a = {"B_P0": load(RUNS / "s1/sealed/s1L0.n7sft.R_name.eval.jsonl", ids), "B_L3": load(RUNS / "s1/sealed/s1L3.n7sft.R_name.eval.jsonl", ids),
         "B_P0_s2": load(RUNS / "s2/sealed/s2P0.n7sft.R_name.eval.jsonl", ids), "B_P3": load(RUNS / "s2/sealed/s2P3.n7sft.R_name.eval.jsonl", ids),
         "SFT": load(RUNS / "s1/sealed/s1L0.sftconv.R_name.eval.jsonl", ids), "7B_P0": load(RUNS / "s4/sealed/P0.utrb.jsonl", ids),
         "7B_P3T": load(RUNS / "s4/sealed/P3T.utrb.jsonl", ids), "7B_Q2": load(RUNS / "s4/sealed/Q2.utrb.jsonl", ids),
         "7B_QC2": load(RUNS / "e2/sealed/QC2.utrb.jsonl", ids), "GRPO_anc": load(RUNS / "n4g/sealed/final_eval.anc025.R_name.eval.jsonl", ids)}
    a["7B_P0Cal"] = A4.calibrated(a["7B_P0"], items, E.TAU_P0CAL)
    a["SFTCal"] = EA.sft_cal(a["SFT"], items, E.TAU_SFTCAL)
    return a


class DS:
    """one evaluation set: item arrays, cluster index and the fixed bootstrap matrix"""

    def __init__(self, name, items, arms):
        self.name, self.items = name, items
        self.ids = sorted(items)
        pid = [items[i]["provenance"]["pid"] for i in self.ids]
        self.keys = sorted(set(pid))
        k2i = {k: n for n, k in enumerate(self.keys)}
        self.cl = np.array([k2i[p] for p in pid])
        self.C = len(self.keys)
        self.idx = np.random.default_rng(SEED).integers(0, self.C, size=(B, self.C))
        self.lab = np.array([items[i]["label"] == "tool" for i in self.ids])
        self.arms = arms
        self.J = {a: np.array([float(r[i]["outcome"] in K.OK) for i in self.ids]) for a, r in arms.items()}
        self.F = {a: np.array([float(r[i].get("forced") in items[i]["gold"]) if items[i]["label"] == "tool" else np.nan for i in self.ids])
                  for a, r in arms.items()}
        self.CALL = {a: np.array([float(K.called(r[i])) for i in self.ids]) for a, r in arms.items()}

    def csum(self, v):
        return np.bincount(self.cl, weights=v, minlength=self.C)

    def diff(self, va, vb, mask, idx=None):
        idx = self.idx if idx is None else idx
        m = mask.astype(float)
        d = self.csum(np.nan_to_num((va - vb)) * m)
        n = self.csum(m)
        if n.sum() == 0:
            return None
        bs = d[idx].sum(1) / np.maximum(1, n[idx].sum(1))
        p = float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean())))
        return {"diff_pp": round(100 * d.sum() / n.sum(), 2), "ci95_pp": [round(100 * float(np.quantile(bs, .025)), 2), round(100 * float(np.quantile(bs, .975)), 2)],
                "p_boot": round(p, 5), "items": int(n.sum()), "requests": int((n > 0).sum())}

    def level(self, v, mask):
        m = mask.astype(float)
        s, n = self.csum(np.nan_to_num(v) * m), self.csum(m)
        if n.sum() == 0:
            return None
        bs = s[self.idx].sum(1) / np.maximum(1, n[self.idx].sum(1))
        return {"pp": round(100 * s.sum() / n.sum(), 2), "ci95_pp": [round(100 * float(np.quantile(bs, .025)), 2), round(100 * float(np.quantile(bs, .975)), 2)]}

    def contrast(self, a, b, mask):
        tm, nm = mask & self.lab, mask & ~self.lab
        nt, nn = len(set(self.cl[tm])), len(set(self.cl[nm]))
        out = {"tool_requests": nt, "nocall_requests": nn, "items": int(mask.sum())}
        out["feasible_joint"] = nt >= MIN_REQ and nn >= MIN_REQ
        out["joint"] = self.diff(self.J[a], self.J[b], mask)
        out["nocall_acc"] = self.diff(self.J[a], self.J[b], nm) if nn else None
        out["correct_tool"] = self.diff(self.J[a], self.J[b], tm) if nt else None
        out["forced_choice"] = self.diff(self.F[a], self.F[b], tm) if nt else None
        out["call_rate"] = self.diff(self.CALL[a], self.CALL[b], mask)
        return out


def holds(kind, ci):
    lo, hi = ci
    if kind == "input":
        return hi < MME
    if kind == "post":
        return lo > MME
    if kind == "cross":
        return lo > 0
    return None


def subsets_confirm3(ds, f1):
    it = [ds.items[i] for i in ds.ids]
    pv = [e["provenance"] for e in it]
    pid = [p["pid"] for p in pv]
    amb_req = {p["pid"] for p in pv if p.get("flag_ambiguous")}
    neardup = set(f1["sets"]["confirm3"]["flag_lists_for_F2"]["near_duplicate_pids"])
    sem = {p["pid"] for p in pv if p.get("semantic_flag")}
    sft_golds = {e["gold_name"] for e in S.rows(S.PT / "train_sft.jsonl") if e.get("label") == "tool"}
    fam = {e["provenance"]["pid"] for e in it if e["label"] == "tool" and e["gold_name"] in sft_golds}
    emb = set(f1["sets"]["confirm3"]["flag_lists_for_F2"]["embedding_gold_not_top1_every_k_pids"])
    lexnc = lexical_nocall(it)
    heur = np.array([(pid[n] in emb) or lexnc[n] for n in range(len(it))])
    A = np.ones(len(it), bool)
    m = {"S0_full": A,
         "S1a_minus_ambiguous_items": np.array([not p.get("flag_ambiguous") for p in pv]),
         "S1b_minus_ambiguous_requests": np.array([p not in amb_req for p in pid]),
         "S2a_minus_near_duplicates": np.array([p not in neardup for p in pid]),
         "S2b_minus_semantic_neighbours": np.array([p not in sem for p in pid]),
         "S3a_minus_familiar_gold": np.array([p not in fam for p in pid]),
         "S3b_minus_bfcl_exposed_nocall": np.array([not (e["label"] == "no_call" and e["provenance"].get("archived_eval_exposure")) for e in it]),
         "S3c_minus_archived_phase2_sft_rows": np.array([not p.get("archived_sft_row") for p in pv]),
         **{f"S4_k{k}": np.array([e["k"] == k for e in it]) for k in S.KS},
         "S5d_dataset_irrelevant_nocall": np.array([e["label"] == "tool" or e["provenance"].get("nocall_kind") == "dataset_irrelevant" for e in it]),
         "S5e_env_nocall": np.array([e["label"] == "tool" or e["provenance"].get("nocall_kind") == "env_no_tool" for e in it]),
         "S6_minus_heuristic_flags": ~heur}
    m["S7_minus_all_flags"] = m["S1b_minus_ambiguous_requests"] & m["S2a_minus_near_duplicates"] & m["S2b_minus_semantic_neighbours"] & m["S6_minus_heuristic_flags"]
    return m


def lexical_nocall(it):
    from routing.core import tokens
    out = []
    for e in it:
        if e["label"] != "no_call":
            out.append(False)
            continue
        rt = set(tokens(e["request"]))
        out.append(any(set(tokens(c["name"])) and set(tokens(c["name"])) <= rt for c in e["candidates"]))
    return out


def subsets_confirm2(ds, f1):
    it = [ds.items[i] for i in ds.ids]
    pid = [e["provenance"]["pid"] for e in it]
    R1 = np.array([p != "p034485" for p in pid])
    amb_req = {e["provenance"]["pid"] for e in it if e["provenance"].get("flag_ambiguous")}
    sft_golds = {e["gold_name"] for e in S.rows(S.PT / "train_sft.jsonl") if e.get("label") == "tool"}
    fam = {e["provenance"]["pid"] for e in it if e["label"] == "tool" and e["gold_name"] in sft_golds}
    emb = set(f1["sets"]["confirm2"]["flag_lists_for_F2"]["embedding_gold_not_top1_every_k_pids"])
    lexnc = lexical_nocall(it)
    nc = np.array([e["label"] == "no_call" for e in it])
    m = {"R0_all610": np.ones(len(it), bool), "R1_registered_primary_609": R1,
         "R2a_minus_ambiguous_items": R1 & np.array([not e["provenance"].get("flag_ambiguous") for e in it]),
         "R2b_minus_ambiguous_requests": R1 & np.array([p not in amb_req for p in pid]),
         "R3s_seen_tool": R1 & (nc | np.array([e.get("track") == "seen_tool" for e in it])),
         "R3u_unseen_tool": R1 & (nc | np.array([e.get("track") == "unseen_tool" for e in it])),
         "R3f_unseen_family": R1 & (nc | np.array([e.get("track") == "unseen_family" for e in it])),
         "R4x_xlam_irrelevance_nocall": R1 & (~nc | np.array([e["provenance"]["source"] == "xlam_irrelevance" for e in it])),
         "R4w_when2call_glaive_nocall": R1 & (~nc | np.array([e["provenance"]["source"] in ("when2call_train", "glaive_v2") for e in it])),
         "R5_minus_familiar_gold": R1 & np.array([p not in fam for p in pid]),
         "R6_minus_heuristic_flags": R1 & ~np.array([(pid[n] in emb) or lexnc[n] for n in range(len(it))]),
         **{f"R7_k{k}": R1 & np.array([e["k"] == k for e in it]) for k in S.KS}}
    return m


def subsets_utrb(ds, f1):
    it = [ds.items[i] for i in ds.ids]
    pid = [e["provenance"]["pid"] for e in it]
    amb_req = {e["provenance"]["pid"] for e in it if e["provenance"].get("flag_ambiguous")}
    nd = set(f1["sets"]["utrb_v1"]["flag_lists_for_F2"]["near_duplicate_pids"])
    sft_golds = {e["gold_name"] for e in S.rows(S.PT / "train_sft.jsonl") if e.get("label") == "tool"}
    fam = {e["provenance"]["pid"] for e in it if e["label"] == "tool" and e["gold_name"] in sft_golds}
    emb = set(f1["sets"]["utrb_v1"]["flag_lists_for_F2"]["embedding_gold_not_top1_every_k_pids"])
    lexnc = lexical_nocall(it)
    nc = np.array([e["label"] == "no_call" for e in it])
    hof = np.array([bool(e["provenance"].get("gold_family_held_out")) for e in it])
    grp = [e["provenance"].get("gold_group") for e in it]
    return {"U0_full": np.ones(len(it), bool),
            "U1a_minus_ambiguous_items": np.array([not e["provenance"].get("flag_ambiguous") for e in it]),
            "U1b_minus_ambiguous_requests": np.array([p not in amb_req for p in pid]),
            "U2_minus_near_duplicates": np.array([p not in nd for p in pid]),
            "U3s_seen": nc | np.array([g == "seen" and not h for g, h in zip(grp, hof)]),
            "U3u_test_unseen": nc | np.array([g == "test_unseen" and not h for g, h in zip(grp, hof)]),
            "U3f_held_out_family": nc | hof,
            "U4_minus_familiar_gold": np.array([p not in fam for p in pid]),
            "U5_minus_heuristic_flags": ~np.array([(pid[n] in emb) or lexnc[n] for n in range(len(it))])}


def noise(ds, a, b, kind, mask):
    """label-noise models on per-request disagreement sums (see the preregistration, section 4)"""
    m = mask.astype(float)
    ca, cb = ds.J[a] * m, ds.J[b] * m
    w = ds.csum(ca * (1 - cb)) - ds.csum(cb * (1 - ca))          # per-request: a-only wins minus b-only wins
    n = ds.csum(m)
    N = n.sum()
    idx = ds.idx[:B_NOISE]
    rng = np.random.default_rng(NOISE_SEED)

    def ci(v):
        bs = v[idx].sum(1) / np.maximum(1, n[idx].sum(1))
        return [100 * float(np.quantile(bs, .025)), 100 * float(np.quantile(bs, .975))]
    base = {"diff_pp": round(100 * w.sum() / N, 2), "requests_with_disagreement": int((w != 0).sum()),
            "requests_favouring_a": int((w > 0).sum()), "requests_favouring_b": int((w < 0).sum()),
            "disagreement_items_a_wins": int(ds.csum(ca * (1 - cb)).sum()), "disagreement_items_b_wins": int(ds.csum(cb * (1 - ca)).sum())}
    hk = kind if kind != "desc" else "cross"
    rand = {}
    for eps in EPS:
        res = {}
        for variant in ("symmetric", "one_sided"):
            if variant == "symmetric":
                elig = w != 0
            else:
                elig = (w > 0) if hk != "input" else (w < 0)
            est, ok = [], 0
            for _ in range(DRAWS):
                flip = elig & (rng.random(len(w)) < eps)
                v = np.where(flip, -w, w)
                est.append(100 * v.sum() / N)
                ok += bool(holds(hk, ci(v)))
            res[variant] = {"mean_pp": round(float(np.mean(est)), 2), "range95_pp": [round(float(np.quantile(est, .025)), 2), round(float(np.quantile(est, .975)), 2)],
                            "fraction_holds": round(ok / DRAWS, 3)}
        rand[str(eps)] = res
    # adversarial minimum (swap and drop)
    adv = {}
    for model in ("swap", "drop"):
        order = np.argsort(-w) if hk != "input" else np.argsort(w)
        order = [o for o in order if (w[o] > 0 if hk != "input" else w[o] < 0)]
        m_i = m_ii = None
        v = w.copy()
        target_i = 0.0 if hk != "input" else MME
        for k, o in enumerate(order, 1):
            v[o] = -w[o] if model == "swap" else 0.0
            est = 100 * v.sum() / N
            if m_i is None and ((est <= target_i) if hk != "input" else (est >= target_i)):
                m_i = k
            if m_ii is None and not holds(hk, ci(v)):
                m_ii = k
            if m_i is not None and m_ii is not None:
                break
        adv[model] = {"m_point_estimate": m_i, "m_claim_fails": m_ii, "of_requests": int((n > 0).sum()), "of_disagreement_requests": int((w != 0).sum()),
                      "m_claim_fails_pct_requests": round(100 * m_ii / int((n > 0).sum()), 2) if m_ii else None,
                      "m_claim_fails_pct_disagreement_requests": round(100 * m_ii / max(1, int((w != 0).sum())), 2) if m_ii else None,
                      "claim_holds_at_start": bool(holds(hk, ci(w)))}
    return {"base": base, "random": rand, "adversarial": adv}


def decomposition(ds, a, b, mask):
    c = collections.Counter()
    for n, i in enumerate(ds.ids):
        if not mask[n]:
            continue
        oa, ob = ds.arms[a][i]["outcome"], ds.arms[b][i]["outcome"]
        ja, jb = oa in K.OK, ob in K.OK
        if ja != jb:
            c[f"{ds.items[i]['label']}: {a}={oa} / {b}={ob}"] += 1
        elif not ja and ds.items[i]["label"] == "tool" and ds.arms[a][i].get("pred") != ds.arms[b][i].get("pred"):
            c[f"tool: both wrong, different answers"] += 1
    return dict(c.most_common())


def calibration(sets):
    """Claim E: SFT top-20 score vs the frozen tau on each set; raw vs calibrated SFT components (descriptive)"""
    out = {}
    for name, ds in sets.items():
        if "SFT" not in ds.arms:
            continue
        sc = np.array([EA.s1score(ds.arms["SFT"][i]) if EA.s1score(ds.arms["SFT"][i]) is not None else -1e9 for i in ds.ids])
        mask = ds.mask_primary
        q = lambda v: [round(float(x), 3) for x in np.quantile(v, [.05, .25, .5, .75, .95])]  # noqa: E731
        t, nc = mask & ds.lab, mask & ~ds.lab
        src = collections.defaultdict(list)
        for n, i in enumerate(ds.ids):
            if nc[n]:
                e = ds.items[i]
                src[e["provenance"].get("nocall_kind") or e["provenance"].get("source")].append(n)
        o = {"tau_top20": E.TAU_SFTCAL, "score_quantiles_tool(5,25,50,75,95)": q(sc[t]), "score_quantiles_nocall(5,25,50,75,95)": q(sc[nc]),
             "frac_tool_below_tau": round(float((sc[t] < E.TAU_SFTCAL).mean()), 4), "frac_nocall_below_tau": round(float((sc[nc] < E.TAU_SFTCAL).mean()), 4),
             "nocall_prevalence_items": round(float(nc.sum() / mask.sum()), 4),
             "SFTCal_minus_SFT": ds.contrast("SFTCal", "SFT", mask),
             "raw": {k: ds.level(v, mm) for k, v, mm in (("joint", ds.J["SFT"], mask), ("nocall_acc", ds.J["SFT"], nc), ("correct_tool", ds.J["SFT"], t))},
             "cal": {k: ds.level(v, mm) for k, v, mm in (("joint", ds.J["SFTCal"], mask), ("nocall_acc", ds.J["SFTCal"], nc), ("correct_tool", ds.J["SFTCal"], t))},
             "by_nocall_source": {}}
        for s_, ns in sorted(src.items()):
            ns = np.array(ns)
            o["by_nocall_source"][s_] = {"items": len(ns), "raw_nocall_acc": round(100 * float(ds.J["SFT"][ns].mean()), 2),
                                        "cal_nocall_acc": round(100 * float(ds.J["SFTCal"][ns].mean()), 2),
                                        "score_median": round(float(np.median(sc[ns])), 3),
                                        "mean_source_offered_tools_in_candidates": round(float(np.mean([ds.items[ds.ids[x]]["provenance"].get("n_source_offered_in_candidates") or 0 for x in ns])), 2)}
        miss_raw = np.mean([ds.arms["SFT"][ds.ids[x]]["outcome"] == "missed_call" for x in np.flatnonzero(t)])
        miss_cal = np.mean([ds.arms["SFTCal"][ds.ids[x]]["outcome"] == "missed_call" for x in np.flatnonzero(t)])
        o["missed_call_raw_vs_cal_pp"] = [round(100 * float(miss_raw), 2), round(100 * float(miss_cal), 2)]
        out[name] = o
    return out


def oracle_propensity(ds, mask):
    """Claim C / D diagnostics (post hoc oracle bounds, not methods): the reference arm re-thresholded on its own
    exact score S* (a) to the comparison arm's call rate, (b) at the joint-optimal threshold chosen on this set"""
    out = {}
    for arm, ref in (("B_P0", "SFT"), ("7B_P0", "SFT")):
        if arm not in ds.arms or ref not in ds.arms or any(ds.arms[arm][i].get("lp_no_exact") is None for i in ds.ids):
            continue
        sx = np.array([K.s_exact(ds.arms[arm][i]) for i in ds.ids])
        forced_ok = np.array([float(ds.arms[arm][i].get("forced") in ds.items[i]["gold"]) for i in ds.ids])

        def joint_at(t):
            call = sx >= t
            return np.where(ds.lab, call * forced_ok, (~call).astype(float))
        target = float(ds.CALL[ref][mask].mean())
        t_match = float(np.quantile(sx[mask], 1 - target))
        cand = np.unique(np.quantile(sx[mask], np.linspace(0, 1, 401)))
        best = max(cand, key=lambda t: joint_at(t)[mask].mean())
        res = {}
        for lab_, t in (("matched_call_rate", t_match), ("oracle_best", float(best))):
            v = joint_at(t)
            res[lab_] = {"tau": round(t, 4), "call_rate": round(100 * float((sx[mask] >= t).mean()), 2), "joint_pp": round(100 * float(v[mask].mean()), 2),
                         f"{ref}_minus_this": ds.diff(ds.J[ref], v, mask)}
        res["raw_joint_pp"] = round(100 * float(ds.J[arm][mask].mean()), 2)
        res[f"{ref}_raw_joint_pp"] = round(100 * float(ds.J[ref][mask].mean()), 2)
        res["forced_choice_pp"] = {arm: round(100 * float(np.nanmean(ds.F[arm][mask & ds.lab])), 2), ref: round(100 * float(np.nanmean(ds.F[ref][mask & ds.lab])), 2)}
        out[f"{arm}_rethresholded_vs_{ref}"] = res
    return out


def main():
    f1 = json.loads(F1.read_text())
    c3i = {e["id"]: e for e in S.rows(E.CONFIRM3)}
    assert sha(E.CONFIRM3) == E.CONFIRM3_SHA
    c2i = {e["id"]: e for e in S.rows(S.PT / "n8/confirm2.jsonl")}
    ui = {e["id"]: e for e in S.utrb_items()}
    sets = {"confirm3": DS("confirm3", c3i, arms_confirm3(c3i, sorted(c3i))),
            "confirm2": DS("confirm2", c2i, arms_confirm2(c2i, sorted(c2i))),
            "utrb_v1": DS("utrb_v1", ui, arms_utrb(ui, sorted(ui)))}
    subs = {"confirm3": subsets_confirm3(sets["confirm3"], f1), "confirm2": subsets_confirm2(sets["confirm2"], f1), "utrb_v1": subsets_utrb(sets["utrb_v1"], f1)}
    sets["confirm3"].mask_primary = subs["confirm3"]["S0_full"]
    sets["confirm2"].mask_primary = subs["confirm2"]["R1_registered_primary_609"]
    sets["utrb_v1"].mask_primary = subs["utrb_v1"]["U0_full"]
    out = {"decision": "D-105", "status": "post hoc exploratory sensitivity analysis; registered results remain primary",
           "freeze": "results/F2_freeze.json", "bootstrap": {"resamples": B, "seed": SEED, "noise_resamples": B_NOISE, "noise_draws": DRAWS, "noise_seed": NOISE_SEED},
           "subset_sizes": {}, "contrasts": {}}
    for sn, ds in sets.items():
        out["subset_sizes"][sn] = {k: {"items": int(m.sum()), "requests": len(set(ds.cl[m])), "tool_requests": len(set(ds.cl[m & ds.lab])),
                                       "nocall_requests": len(set(ds.cl[m & ~ds.lab]))} for k, m in subs[sn].items()}
        out["contrasts"][sn] = {}
        for cid, a, b, kind in CONTRASTS:
            if a not in ds.arms or b not in ds.arms:
                continue
            r = {}
            for k, m in subs[sn].items():
                c = ds.contrast(a, b, m)
                c["holds"] = holds(kind, c["joint"]["ci95_pp"]) if c["feasible_joint"] and kind != "desc" else None
                r[k] = c
            out["contrasts"][sn][cid] = {"a": a, "b": b, "kind": kind, "subsets": r}
        print(sn, "done", flush=True)
    c3 = sets["confirm3"]
    out["label_noise"] = {"confirm3": {cid: noise(c3, a, b, kind, subs["confirm3"]["S0_full"]) for cid, a, b, kind in CONTRASTS},
                          "confirm2": {cid: noise(sets["confirm2"], a, b, kind, sets["confirm2"].mask_primary)
                                       for cid, a, b, kind in CONTRASTS if cid in ("C7", "C9", "D7")}}
    # forced choice under label noise (Claim C): tool items only, SFT vs base
    fc = DS.__new__(DS)
    fc.__dict__.update(c3.__dict__)
    fc.J = {k: np.nan_to_num(v) for k, v in c3.F.items()}
    out["label_noise"]["confirm3"]["C7_forced_choice"] = noise(fc, "SFT", "B_P0", "post", c3.lab)
    out["label_noise"]["confirm3"]["C9_forced_choice"] = noise(fc, "SFT", "7B_P0", "cross", c3.lab)
    print("noise done", flush=True)
    out["disagreement_C9"] = {sn: decomposition(sets[sn], "SFT", "7B_P0", sets[sn].mask_primary) for sn in sets}
    out["disagreement_C7"] = {sn: decomposition(sets[sn], "SFT", "B_P0", sets[sn].mask_primary) for sn in sets}
    out["calibration"] = calibration(sets)
    out["oracle_propensity"] = {sn: oracle_propensity(sets[sn], sets[sn].mask_primary) for sn in sets}
    out["levels_primary"] = {sn: {a: ds.level(ds.J[a], ds.mask_primary) for a in ds.arms} for sn, ds in sets.items()}
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
