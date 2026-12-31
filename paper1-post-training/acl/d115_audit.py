"""Paper 1 D-115: independent CPU audit of the candidate-list intervention (D-113, D-114). Post hoc; no registered result is changed.

  .venv/bin/python -I paper1-post-training/acl/d115_audit.py      # -> results/D115_audit.json (about 1 minute)

Shares no code with the frozen analyses. It rescores the raw generations, recomputes the main contrasts with its own bootstrap (other seed), and asks
what the frozen analysis did not: do intervals hold when requests sharing a gold tool move together, when matched-rate thresholds are refitted in every
draw, and when training runs, not requests, are the unit? The review folder (key, AI labels) is never read.
"""
import collections
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PT, R = ROOT / "data/processed/pt", ROOT / "results/pt_runs"
B, SEED = 10_000, 115001
RUNS = {"qwen_42": ("d113", "q_s4", "q_s3", "q_m3"), "qwen_43": ("d113", "q_s4s43", "q_s3s43", "q_m3s43"),
        "granite_42": ("d113", "g_s4", "g_s3", "g_m3"), "granite_43": ("d114", "g_s4s43", "g_s3s43", "g_m3s43")}
CORE = ("seen_tool", "unseen_tool", "unseen_family")
CALLED = ("correct_tool", "wrong_tool", "unnecessary_call")
rows = lambda p: [json.loads(x) for x in open(p)]  # noqa: E731
norm = lambda s: " ".join(re.findall(r"[a-z0-9]+", s.lower()))  # noqa: E731
ci = lambda b: [round(float(x), 2) for x in np.nanpercentile(b, [2.5, 97.5])]  # noqa: E731


def rescore(e, r):
    """outcome from the raw text alone"""
    t = r["raw"].strip()
    names = {c["name"]: c["tool_id"] for c in e["candidates"]}
    pred = "NO_CALL" if t == "NO_CALL" else names.get(t)
    if pred is None:
        return "invalid_output"
    if e["label"] == "tool":
        return "missed_call" if pred == "NO_CALL" else "correct_tool" if pred in e["gold"] else "wrong_tool"
    return "correct_no_call" if pred == "NO_CALL" else "unnecessary_call"


def auroc(s, y, w):
    """weighted AUROC with ties, one weight vector"""
    o = np.argsort(s, kind="stable")
    s, y, w = s[o], y[o], w[o]
    g = np.flatnonzero(np.r_[True, s[1:] != s[:-1]])
    p, n = np.add.reduceat(w * y, g), np.add.reduceat(w * ~y, g)
    return float((p * (np.cumsum(n) - n / 2)).sum() / (p.sum() * n.sum()))


def main():
    out = {"decision": "D-115", "status": "post hoc audit", "bootstrap": {"B": B, "seed": SEED}}
    excl = set(json.loads((ROOT / "results/D113_contamination.json").read_text())["sets"]["acl9"]["excluded_pids"])
    allH = rows(PT / "acl9/holdout.jsonl")
    H = {e["id"]: e for e in allH if e["provenance"]["pid"] not in excl and e["track"] in CORE}
    ids = sorted(H)
    pid = np.array([H[i]["provenance"]["pid"] for i in ids])
    gold = {H[i]["provenance"]["pid"]: H[i]["gold_name"] for i in ids if H[i]["label"] == "tool"}
    call, hard = np.array([H[i]["label"] == "tool" for i in ids]), np.array([H[i]["subtype"] == "hard" for i in ids])
    k, trk = np.array([H[i]["k"] for i in ids]), np.array([H[i]["track"] for i in ids])

    # 1. design: matched pairs, matched training sets, separation
    P = collections.defaultdict(dict)
    for i in ids:
        e = H[i]
        P[e["provenance"]["pid"], e["k"], e["label"]][e["subtype"]] = i
    pairs = [(v["rand"], v["hard"]) for (p, kk, lab), v in P.items() if lab == "tool"]
    pos = lambda e: next(j for j, c in enumerate(e["candidates"]) if c["tool_id"] in e["gold"])  # noqa: E731
    T = {a: rows(PT / f"d113/train_{a}.jsonl") for a in ("s3", "s4", "s5")}
    T |= {"standard": rows(PT / "acl1/train_std.jsonl"), "hard_negative": rows(PT / "acl1/train_hn.jsonl")}
    key = lambda e: (e["request"], e["label"], e["k"], pos(e) if e["label"] == "tool" else None)  # noqa: E731
    sig = lambda e: (e["request"], tuple(sorted(c["name"] for c in e["candidates"])))  # noqa: E731
    same = [sum(sig(a) == sig(b) for a, b in zip(T["s3"], T["s4"]) if (a["label"] == "tool") == c) for c in (True, False)]
    ev = {"I5": [e for e in allH if e["provenance"]["pid"] not in excl], "I5_calibration": rows(PT / "acl8/cal.jsonl"), "I3": rows(PT / "acl7/holdout.jsonl"), "API-Bank": rows(PT / "d110/apibank_test.jsonl")}
    sep = {}
    for a, tr in T.items():
        q, tl = {norm(e["request"]) for e in tr}, {(c["name"], c["description"]) for e in tr for c in e["candidates"]}
        tn = {c[0] for c in tl}
        sep[a] = {s: {"requests_in_training": len({norm(e["request"]) for e in es} & q),
                      "unseen_track_golds_in_training_lists": len({e["gold_name"] for e in es if e["label"] == "tool" and str(e["track"]).startswith("unseen")} & tn)} for s, es in ev.items()}
    cal_core = {norm(e["request"]) for e in ev["I5_calibration"]} & {norm(e["request"]) for e in ev["I5"]}
    out["design"] = {"core_requests": len(set(pid)), "core_items": len(ids), "distinct_gold_tools": len(set(gold.values())), "call_pairs": len(pairs),
                     "pairs_same_request_and_gold_position": sum(H[a]["request"] == H[b]["request"] and pos(H[a]) == pos(H[b]) for a, b in pairs),
                     "s3_s4_s5_same_request_label_k_goldpos_in_order": all(list(map(key, T["s3"])) == list(map(key, T[a])) for a in ("s4", "s5")),
                     "s3_vs_s4_identical_lists": {"call": same[0], "no_call": same[1]},
                     "list_type_by_label": {a: {f"{l}|{t}": n for (l, t), n in sorted(collections.Counter((e["label"], e["subtype"]) for e in T[a]).items())} for a in ("s3", "s4", "s5")},
                     "separation": sep, "requests_shared_by_calibration_and_I5": len(cal_core)}

    # 2. raw outputs -> outcomes
    V, bad = {}, 0
    for run, (d, *arms) in RUNS.items():
        for role, m in zip(("cue", "bal", "std"), arms):
            r = {x["id"]: x for x in rows(R / d / f"sealed/d113h.{m}.R_name.test.jsonl")}
            oc = [rescore(H[i], r[i]) for i in ids]
            bad += sum(a != r[i]["outcome"] for a, i in zip(oc, ids))
            c = np.array([o in CALLED for o in oc])
            f = np.array([r[i].get("forced") in H[i]["gold"] for i in ids])
            s = np.array([np.log(max(r[i]["p_call"], 1e-30)) - np.log(max(r[i]["p_nc"], 1e-30)) for i in ids])
            V[run, role] = {"called": c, "miss": np.array([o == "missed_call" for o in oc]), "ok": np.array([o.startswith("correct") for o in oc]), "forced": f, "s": s}
    out["rescoring"] = {"generations": len(ids) * 3 * len(RUNS), "outcomes_that_differ_from_stored": bad}

    # 3. bootstrap weights: requests, and gold tools (requests that share a gold tool move together)
    rng, W = np.random.default_rng(SEED), {}
    for name, unit in (("request", pid), ("gold_tool", np.array([gold[p] for p in pid]))):
        u, ix = np.unique(unit, return_inverse=True)
        n = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), size=B)
        W[name] = n[:, ix].astype(np.float32)
    mean = lambda w, x, m: 100 * (w[:, m] @ x[m].astype(np.float32)) / w[:, m].sum(1)  # noqa: E731
    at = {i: j for j, i in enumerate(ids)}
    pr, ph = np.array([at[a] for a, _ in pairs]), np.array([at[b] for _, b in pairs])
    out["contrasts"], eff = {}, {}
    for run in RUNS:
        a, b, o = V[run, "cue"], V[run, "bal"], {}
        for m, x, y, s in (("miss", a["miss"], b["miss"], call), ("false_call", a["called"], b["called"], ~call), ("forced", a["forced"], b["forced"], call),
                           ("miss_random", a["miss"], b["miss"], call & ~hard), ("miss_hard", a["miss"], b["miss"], call & hard), ("false_call_hard", a["called"], b["called"], ~call & hard)):
            o[m] = {"diff": round(100 * float(y[s].mean() - x[s].mean()), 2), **{f"ci_{u}": ci(mean(w, y, s) - mean(w, x, s)) for u, w in W.items()}}
        eff[run] = {u: mean(w, b["miss"], call) - mean(w, a["miss"], call) for u, w in W.items()}
        fl = {z: v["called"][pr] != v["called"][ph] for z, v in (("a", a), ("b", b))}
        w = W["request"][:, pr]
        o["flip_relative_reduction"] = {"point": round(100 * (1 - fl["b"].mean() / fl["a"].mean()), 1), "ci_request": ci(100 * (1 - (w @ fl["b"]) / (w @ fl["a"])))}
        st = V[run, "std"]
        o["miss_vs_standard_sft"] = {"diff": round(100 * float(b["miss"][call].mean() - st["miss"][call].mean()), 2), "ci_request": ci(mean(W["request"], b["miss"], call) - mean(W["request"], st["miss"], call))}
        o["miss_by_subset"] = {n: round(100 * float(b["miss"][s & call].mean() - a["miss"][s & call].mean()), 1) for n, s in {**{t: trk == t for t in CORE}, "k5": k == 5, "k20": k == 20}.items()}
        o["requests_where_effect_is"] = dict(zip(("fewer_misses", "equal", "more_misses"), [int((np.sign([b["miss"][(pid == p) & call].sum() - a["miss"][(pid == p) & call].sum() for p in np.unique(pid)]) == z).sum()) for z in (-1, 0, 1)]))
        out["contrasts"][run] = o

    # 4. matched call rates with thresholds refitted in every draw (2,000 draws); frozen code kept the full-sample threshold fixed
    def native_ok(v, thr):                                       # call iff s >= thr, tool = forced choice
        c = v["s"] >= thr
        return np.where(call, c & v["forced"], ~c)

    def thr_for(s, w, rate):
        o = np.argsort(-s)
        j = np.searchsorted(np.cumsum(w[o]), rate * w.sum())
        return s[o][min(j, len(o) - 1)]
    out["matched_rate"] = {}
    joint = lambda ok, w: 50 * ((w * ok)[call].sum() / w[call].sum() + (w * ok)[~call].sum() / w[~call].sum())  # noqa: E731
    for run, ref in [(r, z) for z in ("cue", "std") for r in RUNS]:
        a, b, res = V[run, ref], V[run, "bal"], collections.defaultdict(list)
        for w in [np.ones(len(ids))] + list(W["request"][:2000].astype(float)):
            jb = joint(b["ok"], w)
            t = thr_for(a["s"], w, (w * b["called"]).sum() / w.sum())
            res["one_threshold"].append(jb - joint(native_ok(a, t), w))
            tt = np.zeros(len(ids))
            for h in (hard, ~hard):
                tt[h] = thr_for(a["s"][h], w[h], (w * b["called"])[h].sum() / w[h].sum())
            res["per_list_type"].append(jb - joint(native_ok(a, tt), w))
            for n, h in (("auroc_pooled", np.ones(len(ids), bool)), ("auroc_random", ~hard), ("auroc_hard", hard)):
                res[n].append(100 * (auroc(b["s"][h], call[h], w[h]) - auroc(a["s"][h], call[h], w[h])))
        out["matched_rate"][run if ref == "cue" else run + "_vs_standard"] = {m: {"diff": round(x[0], 2), "ci_threshold_refitted": ci(x[1:])} for m, x in res.items()}

    # 5. training runs as the unit. Four paired runs in two families: exact sign test, and a t interval with within-family variance (2 df)
    d = np.array([[out["contrasts"][f"{f}_{s}"]["miss"]["diff"] for s in (42, 43)] for f in ("qwen", "granite")])
    s2 = float(d.var(axis=1, ddof=1).mean())
    half = 4.303 * (s2 / 4) ** 0.5
    fam = {}
    for f, x in zip(("qwen", "granite"), d):
        z = eff[f"{f}_43"]["request"] - eff[f"{f}_42"]["request"]
        fam[f] = {"seed42": x[0], "seed43": x[1], "mean": round(float(x.mean()), 2), "seed_difference": round(float(x[1] - x[0]), 2), "ci_request_of_seed_difference": ci(z),
                  "within_seed_se": [round(float(eff[f"{f}_{s}"]["request"].std()), 2) for s in (42, 43)], "between_seed_sd_estimate_1df": round(float(x.std(ddof=1)), 2)}
    out["training_runs"] = {"families": fam, "runs": 4, "same_sign": bool((d < 0).all()), "sign_test_two_sided_p": 2 * 0.5**4, "pooled_within_family_seed_sd": round(s2**0.5, 2),
                            "mean_over_runs": round(float(d.mean()), 2), "t_interval_2df_these_two_families": [round(float(d.mean() - half), 1), round(float(d.mean() + half), 1)],
                            "note": "two seeds per family: descriptive only; families are fixed, not sampled"}

    # 6. does the hidden-regression verdict on every set depend on its cut-offs? (stored contrasts, base = S0)
    D3, D4 = (json.loads((ROOT / f"results/{f}_analysis.json").read_text()) for f in ("D113", "D114"))
    hr = {}
    for ds in ("acl9", "acl7", "apibank"):
        for fam_, r in (("qwen", D3["acl9"]["qwen"] if ds == "acl9" else D3["spent"][ds]["qwen"]), ("granite", D4["both_seeds"][ds])):
            for a in ("S1", "S1b", "S2", "S2b", "S3", "S3b", "S4", "S4b", "S5", "S5b"):
                c = r["contrasts"].get(f"{a}-S0", {}).get("core") or r["hidden_regression"].get(f"{a}-S0")
                if c:
                    f = lambda j, dr: c["joint@0.5"]["diff_pp"] >= -j and any(c[m]["diff_pp"] <= -dr and c[m]["ci95"][1] < 0 for m in ("call_acc", "nocall_acc"))  # noqa: E731, B023
                    hr[f"{ds}.{fam_}.{a}"] = {"joint": c["joint@0.5"]["diff_pp"], "call_acc": c["call_acc"]["diff_pp"], "nocall_acc": c["nocall_acc"]["diff_pp"], **{f"tol{j}_drop{dr}": bool(f(j, dr)) for j in (0, 1, 2) for dr in (3, 5, 8)}}
    out["hidden_regression_cutoffs"] = hr
    (ROOT / "results/D115_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({x: out[x] for x in ("design", "rescoring", "contrasts", "matched_rate", "training_runs")}, indent=None))
    for n, v in hr.items():
        print(n, v)


if __name__ == "__main__":
    main()
