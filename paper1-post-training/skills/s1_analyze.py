"""S1 (D-097): registered analysis of the minimum skill-optimization pilot (CPU). Written and hashed in the freeze
(results/S1B_freeze.json) BEFORE any S1 prediction existed.

  .venv/bin/python paper1-post-training/skills/s1_analyze.py   -> results/S1_analysis.json

Cells (UTRB-v1, 2,840 items, identical in all eight): E0-E3 = base x L0-L3, E4-E7 = SFT x L0-L3 (joint + forced).
Secondary: V (held-out train-region requests; joint only), same cells where collected.
Statistics: paired, request-clustered bootstrap (4,000 resamples, seed 93001) on common items; Holm over the six
registered S1-F contrasts; the primary contrast (E3 - E0, joint, all items) is also judged alone.
Never reads confirm3 or confirm2.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_common as S  # noqa: E402

OK = ("correct_tool", "correct_no_call")
B, SEED = 4000, 93001
MODELS = {"base": "n7sft", "sft": "sftconv"}
CELLS = {f"E{i + 4 * j}": (m, f"L{i}") for j, m in enumerate(("base", "sft")) for i in range(4)}
STORED = {"base": ("n4/sealed/final_eval.n3sft.R_name.eval", "n7b/sealed/t1.n7sft.R_name.eval"),
          "sft": ("n4/sealed/final_eval.sftconv.R_name.eval", "n7b/sealed/t1.sftconv.R_name.eval")}
CONTRASTS = [  # (id, a, b, question) ; difference = a - b
    ("C1_struct_vs_orig_base", "E1", "E0", "structured descriptions vs original (base)"),
    ("C2_generic_vs_orig_base", "E2", "E0", "generic rewrite vs original (base)"),
    ("C3_error_vs_generic_base", "E3", "E2", "error-driven vs generic rewrite (base)"),
    ("C4_PRIMARY_error_vs_orig_base", "E3", "E0", "base + optimized skills vs base + original"),
    ("C5_error_vs_orig_sft", "E7", "E4", "SFT + optimized (transferred) skills vs SFT + original"),
    ("C6_base_opt_vs_sft_orig", "E3", "E4", "base + optimized skills vs SFT + original"),
]
EXTRA = [("D1_struct_vs_orig_sft", "E5", "E4"), ("D2_generic_vs_orig_sft", "E6", "E4"), ("D3_error_vs_generic_sft", "E7", "E6"),
         ("D4_error_vs_struct_base", "E3", "E1"), ("D5_sft_vs_base_orig", "E4", "E0")]
CRIT = {"min_effect_pp": 3.0, "regression_tolerance_pp": 2.0}


def path(lib, model, split):
    if split == "eval":
        return S.RUNS / "sealed" / f"s1{lib}.{MODELS[model]}.R_name.eval.jsonl"
    return S.RUNS / f"s1{lib}v.{MODELS[model]}.R_name.s1_val.jsonl"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [None] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


class Boot:
    def __init__(self, pids):
        self.keys = sorted(set(pids.values()))
        self.k2i = {k: i for i, k in enumerate(self.keys)}
        self.idx = np.random.default_rng(SEED).integers(0, len(self.keys), size=(B, len(self.keys)))
        self.pids = pids

    def agg(self, vals, ids):
        s, n = np.zeros(len(self.keys)), np.zeros(len(self.keys))
        for i in ids:
            v = vals(i)
            if v is None:
                continue
            k = self.k2i[self.pids[i]]
            s[k] += v
            n[k] += 1
        return s, n

    def mean(self, vals, ids):
        s, n = self.agg(vals, ids)
        if n.sum() == 0:
            return None
        bs = s[self.idx].sum(1) / np.maximum(1, n[self.idx].sum(1))
        return {"pp": round(100 * s.sum() / n.sum(), 2), "ci95_pp": [round(100 * float(np.quantile(bs, .025)), 2), round(100 * float(np.quantile(bs, .975)), 2)], "n": int(n.sum())}

    def diff(self, fa, fb, ids):
        sa, na = self.agg(fa, ids)
        sb, nb = self.agg(fb, ids)
        n = na
        if n.sum() == 0:
            return None
        d = (sa - sb)
        bs = d[self.idx].sum(1) / np.maximum(1, n[self.idx].sum(1))
        obs = d.sum() / n.sum()
        p = float(min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean())))
        return {"diff_pp": round(100 * obs, 2), "ci95_pp": [round(100 * float(np.quantile(bs, .025)), 2), round(100 * float(np.quantile(bs, .975)), 2)],
                "p_boot": round(p, 5), "items": int(n.sum()), "clusters": int((n > 0).sum())}

    def ratio(self, fnum_a, fnum_b, fden_a, fden_b, ids):
        sa, n = self.agg(fnum_a, ids)
        sb, _ = self.agg(fnum_b, ids)
        ta, _ = self.agg(fden_a, ids)
        tb, _ = self.agg(fden_b, ids)
        num, den = sa - sb, ta - tb
        bs = num[self.idx].sum(1) / np.where(den[self.idx].sum(1) == 0, np.nan, den[self.idx].sum(1))
        return {"ratio": round(float(num.sum() / den.sum()), 4) if den.sum() else None,
                "ci95": [round(float(np.nanquantile(bs, .025)), 4), round(float(np.nanquantile(bs, .975)), 4)]}


def metrics(rows, ids, items, bt):
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]

    def o(i):
        return rows[i]["outcome"]
    m = {"joint": bt.mean(lambda i: float(o(i) in OK), ids),
         "nocall_acc": bt.mean(lambda i: float(o(i) == "correct_no_call"), nc),
         "correct_tool": bt.mean(lambda i: float(o(i) == "correct_tool"), tool),
         "unnecessary_call": bt.mean(lambda i: float(o(i) == "unnecessary_call"), nc),
         "missed_call": bt.mean(lambda i: float(o(i) == "missed_call"), tool),
         "wrong_tool": bt.mean(lambda i: float(o(i) == "wrong_tool"), tool),
         "invalid": bt.mean(lambda i: float(o(i) == "invalid_output"), ids)}
    if all("forced" in rows[i] for i in tool):
        m["forced_choice"] = bt.mean(lambda i: float(rows[i]["forced"] in items[i]["gold"]), tool)
    m["call_rate_tool_items"] = bt.mean(lambda i: float(o(i) not in ("missed_call", "invalid_output") and rows[i]["pred"] != "NO_CALL"), tool)
    m["call_rate_nocall_items"] = bt.mean(lambda i: float(o(i) == "unnecessary_call"), nc)
    lat = [rows[i].get("latency_a") for i in ids if rows[i].get("latency_a") is not None]
    npr = [rows[i].get("n_prompt") for i in ids if rows[i].get("n_prompt") is not None]
    m["latency_s"] = {"p50": round(float(np.quantile(lat, .5)), 4), "p95": round(float(np.quantile(lat, .95)), 4)} if lat else None
    m["prompt_tokens_mean"] = round(float(np.mean(npr)), 1) if npr else None
    return m


def main() -> int:
    items = {e["id"]: e for e in S.utrb_items()}
    ann = json.load(open(S.ROOT / "paper1-post-training/benchmark/manifests/utrb_v1.json"))["annotations"]
    pids = {i: items[i]["provenance"]["pid"] for i in items}
    bt = Boot(pids)
    ids = sorted(items)
    rows, missing = {}, []
    for c, (m, lib) in CELLS.items():
        p = path(lib, m, "eval")
        if p.exists():
            rows[c] = {r["id"]: r for r in S.rows(p)}
            assert set(rows[c]) == set(items), (c, len(rows[c]))
        else:
            missing.append(c)
    out = {"decision": "D-097", "status": "screening on UTRB-v1 (development-era; previously inspected); NOT confirmation",
           "cells": {c: {"model": m, "library": lib} for c, (m, lib) in CELLS.items()}, "missing_cells": missing}
    # libraries and partitions (modified tools: the union of L1-L3 modified sets; reported per library as well)
    libs = {lib: S.library_map(S.load_library(lib)) for lib in ("L1", "L2", "L3") if (S.LIBDIR / f"{lib}.json").exists()}
    modset = set().union(*libs.values()) if libs else set()
    l3set = set(libs.get("L3", {}))

    def part(i, ms):
        e = items[i]
        keys = {(c["name"], c["description"]) for c in e["candidates"]}
        gold = next(((c["name"], c["description"]) for c in e["candidates"] if c["tool_id"] in e["gold"]), None)
        if gold is not None and gold in ms:
            return "direct_gold_modified"
        if keys & ms:
            return "exposed_modified_distractor"
        return "untouched"
    P = {i: part(i, l3set) for i in ids}
    out["partition_L3_items"] = dict(collections.Counter(P.values()))
    out["partition_L3_requests_any_touched"] = len({pids[i] for i in ids if P[i] != "untouched"})
    # ------------------------------------------------ compatibility with the stored L0 predictions (D-094)
    comp = {}
    for m in ("base", "sft"):
        c = "E0" if m == "base" else "E4"
        if c not in rows:
            continue
        j = {r["id"]: r for r in S.rows(S.ROOT / f"results/pt_runs/{STORED[m][0]}.jsonl")}
        f = {r["id"]: r for r in S.rows(S.ROOT / f"results/pt_runs/{STORED[m][1]}.jsonl")}
        comp[m] = {"joint_pred_agreement": round(np.mean([rows[c][i]["pred"] == j[i]["pred"] for i in ids]), 4),
                   "joint_outcome_agreement": round(np.mean([rows[c][i]["outcome"] == j[i]["outcome"] for i in ids]), 4),
                   "forced_agreement_tool_items": round(np.mean([rows[c][i].get("forced") == f[i]["forced"] for i in ids if i in f]), 4),
                   "stored_joint": round(100 * np.mean([j[i]["outcome"] in OK for i in ids]), 2),
                   "rerun_joint": round(100 * np.mean([rows[c][i]["outcome"] in OK for i in ids]), 2)}
    out["l0_compatibility_vs_stored"] = comp
    # ------------------------------------------------ per-cell metrics
    out["metrics"] = {}
    for c in rows:
        out["metrics"][c] = {"all": metrics(rows[c], ids, items, bt)}
        for k in S.KS:
            out["metrics"][c][f"k{k}"] = {"joint": bt.mean(lambda i: float(rows[c][i]["outcome"] in OK), [i for i in ids if items[i]["k"] == k])}
        for pn in ("direct_gold_modified", "exposed_modified_distractor", "untouched"):
            sub = [i for i in ids if P[i] == pn]
            out["metrics"][c][pn] = {"joint": bt.mean(lambda i: float(rows[c][i]["outcome"] in OK), sub)}
        for an, flag in (("ambiguous", True), ("unambiguous", False)):
            sub = [i for i in ids if bool(ann[i]["flag_ambiguous"]) is flag]
            out["metrics"][c][an] = {"joint": bt.mean(lambda i: float(rows[c][i]["outcome"] in OK), sub)}
    # ------------------------------------------------ contrasts
    def J(c):
        return lambda i: float(rows[c][i]["outcome"] in OK)
    tool = [i for i in ids if items[i]["label"] == "tool"]
    nc = [i for i in ids if items[i]["label"] == "no_call"]
    res, ps = {}, []
    for cid, a, b, q in CONTRASTS:
        if a in rows and b in rows:
            d = bt.diff(J(a), J(b), ids)
            d["question"] = q
            d["nocall_acc"] = bt.diff(J(a), J(b), nc)
            d["correct_tool"] = bt.diff(J(a), J(b), tool)
            if all("forced" in rows[x][i] for x in (a, b) for i in tool[:5]):
                d["forced_choice"] = bt.diff(lambda i: float(rows[a][i]["forced"] in items[i]["gold"]), lambda i: float(rows[b][i]["forced"] in items[i]["gold"]), tool)
            d["call_rate_tool_items"] = bt.diff(lambda i: float(rows[a][i]["pred"] != "NO_CALL" and rows[a][i]["outcome"] != "invalid_output"),
                                                lambda i: float(rows[b][i]["pred"] != "NO_CALL" and rows[b][i]["outcome"] != "invalid_output"), tool)
            d["call_rate_nocall_items"] = bt.diff(lambda i: float(rows[a][i]["outcome"] == "unnecessary_call"), lambda i: float(rows[b][i]["outcome"] == "unnecessary_call"), nc)
            d["by_partition"] = {pn: bt.diff(J(a), J(b), [i for i in ids if P[i] == pn]) for pn in ("direct_gold_modified", "exposed_modified_distractor", "untouched")}
            d["by_k"] = {k: bt.diff(J(a), J(b), [i for i in ids if items[i]["k"] == k]) for k in S.KS}
            res[cid] = d
            ps.append((cid, d["p_boot"]))
    if ps:
        adj = holm([p for _, p in ps])
        for (cid, _), pa in zip(ps, adj):
            res[cid]["p_holm"] = round(pa, 5)
    out["contrasts"] = res
    out["extra_contrasts_descriptive"] = {cid: bt.diff(J(a), J(b), ids) for cid, a, b in EXTRA if a in rows and b in rows}
    # recovered fraction of the SFT gain: (E3 - E0) / (E4 - E0)
    if all(c in rows for c in ("E0", "E3", "E4")):
        out["recovered_fraction_of_sft_gain"] = bt.ratio(J("E3"), J("E0"), J("E4"), J("E0"), ids)
        out["recovered_fraction_of_sft_gain_by_library"] = {lib: bt.ratio(J(c), J("E0"), J("E4"), J("E0"), ids) for lib, c in (("L1", "E1"), ("L2", "E2"), ("L3", "E3")) if c in rows}
    # ------------------------------------------------ interference (library level; not per-edit causal)
    inter = {}
    for m, (c0, c3) in (("base", ("E0", "E3")), ("sft", ("E4", "E7"))):
        if c0 not in rows or c3 not in rows:
            continue
        r0, r3 = rows[c0], rows[c3]

        def chosen_key(r, i):
            e = items[i]
            c = next((c for c in e["candidates"] if c["tool_id"] == r[i]["pred"]), None)
            return (c["name"], c["description"]) if c else None
        tr = collections.Counter()
        by_part = collections.defaultdict(collections.Counter)
        for i in ids:
            a_ok, b_ok = r0[i]["outcome"] in OK, r3[i]["outcome"] in OK
            t = "fixed" if (not a_ok and b_ok) else "broken" if (a_ok and not b_ok) else "same_correct" if a_ok else "same_wrong"
            tr[t] += 1
            by_part[P[i]][t] += 1
        new_unnec = [i for i in nc if r0[i]["outcome"] == "correct_no_call" and r3[i]["outcome"] == "unnecessary_call"]
        new_missed = [i for i in tool if r0[i]["outcome"] != "missed_call" and r3[i]["outcome"] == "missed_call"]
        other_err = [i for i in tool if P[i] != "direct_gold_modified" and r0[i]["outcome"] == "correct_tool" and r3[i]["outcome"] != "correct_tool"]
        attracted = [i for i in other_err if chosen_key(r3, i) in l3set]
        conf0 = collections.Counter()
        conf3 = collections.Counter()
        cat = collections.Counter()
        for i in tool:
            g = next(((c["name"], c["description"]) for c in items[i]["candidates"] if c["tool_id"] in items[i]["gold"]))
            for rr, cc, tag in ((r0, conf0, "L0"), (r3, conf3, "L3")):
                o = rr[i]["outcome"]
                if o == "wrong_tool":
                    k_ = chosen_key(rr, i)
                    cc[(g[0], k_[0])] += 1
                    pc = "wrong_modified_tool" if k_ in l3set else "wrong_unmodified_tool"
                else:
                    pc = {"correct_tool": "correct", "missed_call": "NO_CALL", "invalid_output": "invalid"}.get(o, o)
                cat[(tag, "gold_modified" if g in l3set else "gold_unmodified", pc)] += 1
        inter[m] = {"transitions": dict(tr), "net_pp": round(100 * (tr["fixed"] - tr["broken"]) / len(ids), 2),
                    "regression_rate_on_L0_correct": round(tr["broken"] / max(1, tr["broken"] + tr["same_correct"]), 4),
                    "transitions_by_partition": {k: dict(v) for k, v in by_part.items()},
                    "new_unnecessary_calls": len(new_unnec),
                    "new_unnecessary_calls_to_modified_tool": sum(chosen_key(r3, i) in l3set for i in new_unnec),
                    "new_missed_calls": len(new_missed),
                    "errors_introduced_on_unmodified_gold_tools": len(other_err),
                    "of_which_attracted_to_a_modified_tool": len(attracted),
                    "confusion_matrix_tool_items": [{"library": a, "gold": b, "prediction": c, "n": n} for (a, b, c), n in sorted(cat.items())],
                    "top_confusions_L0": [{"gold": g, "chosen": p, "n": n} for (g, p), n in conf0.most_common(15)],
                    "top_confusions_L3": [{"gold": g, "chosen": p, "n": n} for (g, p), n in conf3.most_common(15)]}
        # per modified tool (library-level ledger): as gold (accuracy) and as attractor (wrong picks)
        led = []
        for t in sorted(l3set):
            gi = [i for i in tool if any((c["name"], c["description"]) == t and c["tool_id"] in items[i]["gold"] for c in items[i]["candidates"])]
            pres = [i for i in ids if any((c["name"], c["description"]) == t for c in items[i]["candidates"])]
            fp0 = sum(chosen_key(r0, i) == t and r0[i]["outcome"] in ("wrong_tool", "unnecessary_call") for i in pres)
            fp3 = sum(chosen_key(r3, i) == t and r3[i]["outcome"] in ("wrong_tool", "unnecessary_call") for i in pres)
            if gi or fp0 or fp3:
                led.append({"tool": t[0], "items_as_gold": len(gi), "gold_correct_L0": sum(r0[i]["outcome"] == "correct_tool" for i in gi),
                            "gold_correct_L3": sum(r3[i]["outcome"] == "correct_tool" for i in gi), "items_present": len(pres),
                            "wrong_picks_L0": fp0, "wrong_picks_L3": fp3})
        inter[m]["per_modified_tool_ledger"] = led
    out["interference_L0_to_L3"] = inter
    # ------------------------------------------------ error attribution: base L0 errors fixed by skills / SFT
    if all(c in rows for c in ("E0", "E3", "E4")):
        att = collections.defaultdict(collections.Counter)
        for i in ids:
            o = rows["E0"][i]["outcome"]
            if o in OK:
                continue
            s_, f_ = rows["E3"][i]["outcome"] in OK, rows["E4"][i]["outcome"] in OK
            att[o]["both" if s_ and f_ else "skills_only" if s_ else "sft_only" if f_ else "neither"] += 1
        out["error_attribution_base_L0_errors"] = {k: dict(v) for k, v in att.items()}
    # ------------------------------------------------ V (secondary, joint only)
    vrows = {}
    for c, (m, lib) in CELLS.items():
        p = path(lib, m, "val")
        if p.exists():
            vrows[c] = {r["id"]: r for r in S.rows(p)}
    if vrows:
        vitems = {e["id"]: e for e in S.rows(S.S1 / "s1_val.jsonl")}
        vb = Boot({i: vitems[i]["provenance"]["pid"] for i in vitems})
        vids = sorted(vitems)
        vm = {c: vb.mean(lambda i, c=c: float(vrows[c][i]["outcome"] in OK), vids) for c in vrows}
        vc = {cid: vb.diff(lambda i, a=a: float(vrows[a][i]["outcome"] in OK), lambda i, b=b: float(vrows[b][i]["outcome"] in OK), vids)
              for cid, a, b, _ in CONTRASTS if a in vrows and b in vrows}
        out["validation_V"] = {"items": len(vids), "joint": vm, "contrasts": vc}
    # ------------------------------------------------ registered screening criteria (S1B)
    if "C4_PRIMARY_error_vs_orig_base" in res:
        p4 = res["C4_PRIMARY_error_vs_orig_base"]
        c3 = res.get("C3_error_vs_generic_base")
        crit = {
            "1_primary_effect_ge_3pp": p4["diff_pp"] >= CRIT["min_effect_pp"],
            "2_primary_ci_excludes_0": p4["ci95_pp"][0] > 0,
            "3_error_driven_beats_generic": bool(c3 and c3["ci95_pp"][0] > 0),
            "4a_nocall_no_material_regression": p4["nocall_acc"]["ci95_pp"][0] > -CRIT["regression_tolerance_pp"],
            "4b_correct_tool_no_material_regression": p4["correct_tool"]["ci95_pp"][0] > -CRIT["regression_tolerance_pp"],
            "5_not_length_alone": bool(c3 and c3["diff_pp"] > 0),
        }
        crit = {k: bool(v) for k, v in crit.items()}
        out["screening_criteria"] = crit
        out["screening_pass"] = all(crit.values())
    p = S.ROOT / "results/S1_analysis.json"
    p.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"missing": missing, "contrasts": {k: (v["diff_pp"], v["ci95_pp"]) for k, v in res.items()}, "criteria": out.get("screening_criteria")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
