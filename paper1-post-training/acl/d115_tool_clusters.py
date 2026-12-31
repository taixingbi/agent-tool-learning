"""Paper 1 D-115 (post hoc): do conclusions hold when items that share a GOLD TOOL are resampled together, and how much of the original regression
does the cue explain?

  .venv/bin/python -I paper1-post-training/acl/d115_tool_clusters.py      # -> results/D115_tool_clusters.json (about 2 minutes)

API-Bank's 212 dialogues use 49 gold APIs, so dialogues are not independent draws of tools. This reruns the 24 registered D-110 tests (API-Bank and I3)
and the D-113/D-114 contrasts on API-Bank with the gold tool (or removed gold tool) as the bootstrap unit. Metrics come from the frozen modules; only the
unit changes. No registered result is replaced. The review folder is never read.
"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
import d110_analyze as D10  # noqa: E402
import d113_analyze as A13  # noqa: E402
import d114_analyze as A14  # noqa: E402

D10.B, D10.SEED = 10_000, 115002


def by_tool(items):
    out = {}
    for i, e in items.items():
        e = copy.copy(e)
        e["provenance"] = dict(e["provenance"], pid=e["gold_name"] or e["provenance"]["removed_gold"])
        out[i] = e
    return out


def registered(ds):
    """the arms and contrasts of d110_analyze.run_dataset that the registered tests and the main text use; calibration thresholds unchanged"""
    cfg, clean, cal, _, _ = D10.load_cfg(ds)
    items, V = by_tool(clean), {}
    D = D10.Design(items)
    for f, arms in cfg.items():
        for a, new in (("R0", "R1"), ("SFT", "SFTt"), ("HN", None), ("SFTb", None), ("HNb", None)):
            if a not in arms:
                continue
            jr = {r["id"]: r for r in arms[a]["test"]}
            J = {i: jr[i] for i in D.ids}
            F = {i: None if J[i].get("forced") is None else J[i]["forced"] in items[i]["gold"] for i in D.ids}
            V[f, a] = A6.arm_vectors(D, J, F)
            if new:
                cr = {r["id"]: r for r in arms[a]["cal"]}
                V[f, new] = A6.arm_vectors(D, A6.with_tau(J, F, D10.fit_tau([cr[i] for i in sorted(cal) if i in cr])), F)
    prim = {p: A6.contrast(D, V[f, x], V[f, y], m) | {"direction": d, "threshold": t} for p, _, d_, f, m, x, y, d, t in D10.primaries() if d_ == ds}
    sec = {f: {f"{y}-{x}": {m: A6.contrast(D, V[f, x], V[f, y], m) for m in ("miss", "forced", "auroc", "call_acc", "joint@0.5")} for x, y in (("R0", "SFT"), ("SFT", "HN"), ("R0", "HN"), ("SFTb", "HNb")) if (f, y) in V} for f in cfg}
    return "registered", ds, {"clusters": D.n_clusters, "largest_cluster_share": round(float(np.bincount(D.req).max() / D.n), 3), "primary": prim, "secondary": sec}


def intervention(fam):
    items = by_tool(D10.load_cfg("apibank")[1])
    o = A13.load(fam, "apibank")
    if fam == "granite":
        o |= {a: v for a, v in A14.load("apibank", False).items() if a in A14.NEW}
    o = {a: (test, None) for a, (test, _) in o.items()}          # native decisions only; no calibration thresholds needed
    D = D10.Design(items)
    J, F, V, _ = A13.vectors(D, o, {})
    pairs = [(y + s, x + s) for s in ("", "b") for y, x in (("S3", "S4"), ("S3", "S1"), ("S5", "S1"), ("S5", "S4"))] + [(a, "S0") for a in ("S3", "S3b", "S4", "S4b")]
    res = {f"{y}-{x}": {m: A6.contrast(D, V[x], V[y], m) for m in ("miss", "false_call", "forced", "auroc", "joint@0.5", "call_acc")} for y, x in pairs if x in V and y in V}
    lev = {a: {m: round(100 * A6.metric(D, V[a], m)[0], 1) for m in ("miss", "false_call", "forced", "auroc", "joint@0.5")} for a in V}
    for s in ("", "b"):                                          # one test-matched call rate, threshold refitted in every draw
        for x in ("S4", "S1"):
            a, b, c = o.get(x + s), V.get("S3" + s), []
            if a is None or b is None:
                continue
            v = V[x + s]
            for w in [np.ones(D.n)] + list(D.W[:2000].astype(float)):
                q = np.argsort(-v["s1"])
                t = v["s1"][q][min(np.searchsorted(np.cumsum(w[q]), (w * b["called"]).sum()), D.n - 1)]
                ok = np.where(D.tool, (v["s1"] >= t) & (v["forced"] > 0), v["s1"] < t)
                c.append(50 * sum((w * (b["ok"] - ok))[m].sum() / w[m].sum() for m in (D.tool, ~D.tool)))
            res[f"S3{s}-{x}{s}"]["joint_one_matched_rate"] = {"diff_pp": round(c[0], 2), "ci95": [round(float(z), 2) for z in np.nanpercentile(c[1:], [2.5, 97.5])]}
    return "intervention", fam, {"levels": lev, "contrasts": res}


def decomposition():
    """I5 missed calls: original hard-negative -> cue-kept (new NO_CALL mix, cue intact) -> balanced (cue removed); shares of the excess over standard SFT"""
    D3, D4 = (json.loads((ROOT / f"results/{f}_analysis.json").read_text()) for f in ("D113", "D114"))
    out = {}
    for run, r, s in (("qwen_42", D3["acl9"]["qwen"], ""), ("qwen_43", D3["acl9"]["qwen"], "b"), ("granite_42", D4["both_seeds"]["acl9"], ""), ("granite_43", D4["both_seeds"]["acl9"], "b")):
        m = {a: r["levels"][a + s]["core"]["miss"]["point"] for a in ("S1", "S2", "S3", "S4")}
        out[run] = {"standard": m["S1"], "original_hard_negative": m["S2"], "cue_kept": m["S4"], "balanced": m["S3"],
                    "share_of_control_excess_removed": round((m["S4"] - m["S3"]) / (m["S4"] - m["S1"]), 3), "share_of_original_excess_due_to_cue_step": round((m["S4"] - m["S3"]) / (m["S2"] - m["S1"]), 3),
                    "share_of_original_excess_due_to_new_no_call_mix": round((m["S2"] - m["S4"]) / (m["S2"] - m["S1"]), 3), "share_of_original_excess_remaining": round((m["S3"] - m["S1"]) / (m["S2"] - m["S1"]), 3)}
    return "decomposition", "I5", out


def main():
    res = {"decision": "D-115", "status": "post hoc sensitivity", "bootstrap": {"B": D10.B, "seed": D10.SEED, "unit": "gold tool"}}
    with ProcessPoolExecutor(4) as ex:
        for k, n, r in [f.result() for f in [ex.submit(registered, "apibank"), ex.submit(registered, "acl7"), ex.submit(intervention, "qwen"), ex.submit(intervention, "granite"), ex.submit(decomposition)]]:
            res.setdefault(k, {})[n] = r
    P = {p: c for ds in res["registered"].values() for p, c in ds["primary"].items()}
    old = json.loads((ROOT / "results/D110_analysis.json").read_text())["primary"]
    for (p, c), q in zip(P.items(), A6.holm([c["p_boot"] for c in P.values()])):
        c.update(p_holm=q, class_tool_clusters=D10.classify(c["diff_pp"], c["ci95"], q, c["direction"], c["threshold"]), ci95_registered=old[p]["ci95"], class_registered=old[p]["class"])
    res["changed_classes"] = [p for p, c in P.items() if c["class_tool_clusters"] != c["class_registered"]]
    (ROOT / "results/D115_tool_clusters.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for p, c in P.items():
        print(p, c["diff_pp"], c["ci95_registered"], "->", c["ci95"], round(c["p_holm"], 4), c["class_tool_clusters"], "" if c["class_tool_clusters"] == c["class_registered"] else "  CHANGED from " + c["class_registered"])
    for f, r in res["intervention"].items():
        print(f, json.dumps(r["levels"]))
        for k, c in r["contrasts"].items():
            print("  ", k, {m: (round(x["diff_pp"], 1), x["ci95"]) for m, x in c.items()})
    print({k: (v["clusters"], v["largest_cluster_share"]) for k, v in res["registered"].items()}, json.dumps(res["decomposition"], indent=0))
    for f, r in res["registered"]["apibank"]["secondary"].items():
        print(f, {c: {m: (x["diff_pp"], x["ci95"]) for m, x in v.items() if m in ("forced", "auroc", "call_acc", "miss", "joint")} for c, v in r.items()})


if __name__ == "__main__":
    main()
