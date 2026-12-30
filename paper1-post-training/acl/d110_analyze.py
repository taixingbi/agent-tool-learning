"""Paper 1 D-110: registered analysis of the two new sealed sets (reports/D110_preregistration.md). Run ONCE after collection.

  .venv/bin/python -I paper1-post-training/acl/d110_analyze.py               # -> results/D110_analysis.json
  .venv/bin/python -I paper1-post-training/acl/d110_analyze.py --synthetic   # self-test on simulated rows

Datasets: API-Bank level-1 test (independent benchmark; k5 / k10 CALL + gold-removed NO_CALL items; native items are a
CALL-only secondary) and the ACL-7 internal holdout (CALL + gold-removed NO_CALL, K 5 / 20, rand / hard). Primary population:
clusters not flagged by results/D110_contamination.json. Families: qwen, granite (frozen D-107 adapters, both seeds) and
olmo (new D-110 adapters). Arms: R0 base | R1 base + cal tau | R2 base + the D-109 selected GEPA prompt (Qwen only) |
SFT (m3) | HN (m4) | SFT+tau | HN+tau | seed-43 replicates (qwen, granite).
Bootstrap: 10,000 resamples of whole clusters (a cluster holds the CALL and the gold-removed NO_CALL items of one request,
or one API-Bank dialogue), seed 110201. Metric, contrast and class functions are those of acl6_analyze.py (frozen, D-109).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import acl6_analyze as A6  # noqa: E402
from acl2_analyze import fit_tau  # noqa: E402

PT = ROOT / "data/processed/pt"
RD = ROOT / "results/pt_runs/d110"
OUT = ROOT / "results/D110_analysis.json"
B, SEED = 10_000, 110201
PREV = tuple(round(0.1 * i, 1) for i in range(1, 10))
FAMS = {"qwen": "q", "granite": "g", "olmo": "o"}
BASE = {"qwen": "t4_q", "granite": "t4_g", "olmo": "t4_o"}
DS = {"apibank": ("d110a", PT / "d110/apibank_test.jsonl", PT / "d110/apibank_cal.jsonl"),
      "acl7": ("d110i", PT / "acl7/holdout.jsonl", PT / "acl7/cal.jsonl")}
MME, MISS_TOL = 3.0, 5.0


class Design(A6.Design):
    """cluster bootstrap over whole clusters (both classes of a request / dialogue resampled together)"""

    def __init__(self, items):
        self.items = items
        self.ids = sorted(items)
        self.n = len(self.ids)
        self.tool = np.array([items[i]["label"] == "tool" for i in self.ids])
        pids = [items[i]["provenance"]["pid"] for i in self.ids]
        up = sorted(set(pids))
        pix = {p: k for k, p in enumerate(up)}
        self.req = np.array([pix[p] for p in pids])
        rng = np.random.default_rng(SEED)
        draw = rng.integers(0, len(up), size=(B, len(up)))
        cnt = np.zeros((B, len(up)), np.float32)
        for b in range(B):
            cnt[b] = np.bincount(draw[b], minlength=len(up))
        self.W = cnt[:, self.req]
        self.n_clusters = len(up)
        self.n_call_req = self.n_nc_req = None


def primaries():
    out = []
    for ds in DS:
        for fam, s in FAMS.items():
            out += [(f"{ds}.{s}.H1_bal", "H1", ds, fam, "joint@0.5", "R1", "SFTt", +1, MME),
                    (f"{ds}.{s}.H2_miss", "H2", ds, fam, "miss", "SFT", "HN", +1, MISS_TOL),
                    (f"{ds}.{s}.H3_p01", "H3", ds, fam, "joint@0.1", "HN", "SFT", +1, 0.0),
                    (f"{ds}.{s}.H3_p09", "H3", ds, fam, "joint@0.9", "SFT", "HN", +1, 0.0)]
    return out


def classify(diff, ci, p_adj, direction, thr):
    if thr == 0.0:            # H3 ends: registered as a directional significance test (a reversal needs both ends)
        if p_adj is None:
            return "not run"
        if p_adj < 0.05:
            return "supported" if diff * direction > 0 else "not supported (significant, opposite direction)"
        return "inconclusive"
    return A6.classify(diff, ci, p_adj, direction, thr)


def run_dataset(ds, cfg, items, cal_items):
    D = Design(items)
    res = {"items": D.n, "clusters": D.n_clusters, "levels": {}, "prevalence": {}, "matched_rate": {}, "subsets": {}, "contrasts": {}, "taus": {}}
    V = {}
    for fam, fc in cfg.items():
        J, F, CJ = {}, {}, {}
        for arm, a in fc.items():
            jr = {r["id"]: r for r in a["test"]}
            if not set(D.ids) <= set(jr):
                res.setdefault("incomplete", []).append(f"{fam}:{arm}")
                continue
            J[arm] = {i: jr[i] for i in D.ids}
            F[arm] = {i: (jr[i].get("forced") in items[i]["gold"]) if jr[i].get("forced") not in (None, "INVALID") else
                      (False if jr[i].get("forced") == "INVALID" else None) for i in D.ids}
            if a.get("cal"):
                cr = {r["id"]: r for r in a["cal"]}
                CJ[arm] = [cr[i] for i in sorted(cal_items) if i in cr]
        for base_arm, new in (("R0", "R1"), ("SFT", "SFTt"), ("HN", "HNt"), ("SFTb", "SFTbt"), ("HNb", "HNbt"), ("R2", "R2t")):
            if base_arm in J and base_arm in CJ and len(CJ[base_arm]) == len(cal_items):
                t = fit_tau(CJ[base_arm])
                J[new], F[new] = A6.with_tau(J[base_arm], F[base_arm], t), F[base_arm]
                res["taus"].setdefault(fam, {})[new] = t
        for arm in J:
            V[(fam, arm)] = A6.arm_vectors(D, J[arm], F[arm])
        res["levels"][fam] = {arm: {m: A6.summ(*A6.metric(D, V[(fam, arm)], m)) for m in
                                    ("joint", "joint@0.5", "call_acc", "nocall_acc", "miss", "false_call", "call_rate", "forced", "auroc", "invalid")}
                              for arm in J}
        res["prevalence"][fam] = {arm: {str(p): A6.summ(*A6.metric(D, V[(fam, arm)], f"joint@{p}")) for p in PREV} for arm in J}
        # matched call rate (deployable: cal-derived tau at the cal CALL share)
        rate = float(np.mean([cal_items[i]["label"] == "tool" for i in cal_items]))
        for arm in ("R0", "SFT", "HN"):
            if arm in CJ and len(CJ[arm]) == len(cal_items):
                t = A6.tau_for_rate(CJ[arm], rate)
                V[(fam, arm + "_mr")] = A6.arm_vectors(D, A6.with_tau(J[arm], F[arm], t), F[arm])
        mr = {}
        for x, y in (("R0", "SFT"), ("SFT", "HN"), ("R0", "HN")):
            if (fam, x + "_mr") in V and (fam, y + "_mr") in V:
                mr[f"{y}-{x}"] = {m: A6.contrast(D, V[(fam, x + "_mr")], V[(fam, y + "_mr")], m) for m in ("joint", "call_acc", "nocall_acc", "joint@0.5")}
        res["matched_rate"][fam] = mr
        # secondary contrasts
        sc = {}
        for x, y, ms in (("R0", "SFT", ("forced", "auroc", "call_acc", "nocall_acc", "joint")), ("SFT", "HN", ("forced", "auroc", "call_acc", "nocall_acc", "joint", "call_rate")),
                         ("R0", "HN", ("joint", "call_acc", "nocall_acc")), ("R0", "R2", ("forced", "auroc", "joint@0.5", "call_acc", "nocall_acc")),
                         ("R1", "R2t", ("joint@0.5",)), ("SFTb", "HNb", ("miss", "joint@0.1", "joint@0.9")), ("R1", "SFTbt", ("joint@0.5",))):
            if (fam, x) in V and (fam, y) in V:
                sc[f"{y}-{x}"] = {m: A6.contrast(D, V[(fam, x)], V[(fam, y)], m) for m in ms}
        res["contrasts"][fam] = sc
        if ds == "acl7":
            subs = {k: D.mask(lambda e, k=k: e["subtype"] == k) for k in ("rand", "hard")}
            subs.update({f"track_{t}": D.mask(lambda e, t=t: e["track"] == t) for t in ("seen_tool", "unseen_tool", "unseen_family")})
            subs.update({f"k{k}": D.mask(lambda e, k=k: e["k"] == k) for k in (5, 20)})
        else:
            subs = {f"k{k}": D.mask(lambda e, k=k: e["subtype"] == f"k{k}") for k in (5, 10)}
        res["subsets"][fam] = {}
        for k, msk in subs.items():
            res["subsets"][fam][k] = {arm: {m: A6.summ(*A6.metric(D, V[(fam, arm)], m, sub=msk)) for m in ("call_acc", "nocall_acc", "auroc", "forced", "joint@0.5")}
                                      for arm in ("R0", "SFT", "HN") if (fam, arm) in V}
            if (fam, "SFT") in V and (fam, "HN") in V:
                res["subsets"][fam][k]["HN-SFT"] = {m: A6.contrast(D, V[(fam, "SFT")], V[(fam, "HN")], m, msk) for m in ("joint@0.1", "joint@0.9", "miss", "auroc")}
    return res, V, D


def decide(prim):
    out = {}
    for ds in DS:
        for h in ("H1", "H2", "H3"):
            per = {}
            for fam, s in FAMS.items():
                if h == "H3":
                    a, b = prim.get(f"{ds}.{s}.H3_p01"), prim.get(f"{ds}.{s}.H3_p09")
                    if not a or not b:
                        per[fam] = "not run"
                    elif a["class"] == "supported" and b["class"] == "supported":
                        per[fam] = "supported (reversal)"
                    elif "opposite" in a["class"] or "opposite" in b["class"]:
                        per[fam] = "not supported (no reversal; one end opposite)"
                    else:
                        per[fam] = "inconclusive"
                else:
                    k = f"{ds}.{s}.{'H1_bal' if h == 'H1' else 'H2_miss'}"
                    per[fam] = prim[k]["class"] if k in prim else "not run"
            run = {f: c for f, c in per.items() if c != "not run"}
            sup = [f for f, c in run.items() if c.startswith("supported")]
            opp = [f for f, c in run.items() if "opposite" in c]
            if run and len(sup) == len(run):
                cls = "supported"
            elif opp and not sup:
                cls = "contradicted"
            elif sup:
                cls = "partially supported"
            else:
                cls = "inconclusive"
            out[f"{ds}.{h}"] = {"class": cls, "per_family": per}
    return out


def rekey(rows_list, ref):
    """Amendment A2 (post hoc): API-Bank test item ids repeat (the dataset's own per-dialogue 'id' restarts at 0), so every
    item and output row is keyed by its line position; pt_eval writes rows in item order, which is asserted here."""
    assert len(rows_list) == len(ref) and all(a["id"] == b["id"] and a["label"] == b["label"] for a, b in zip(rows_list, ref)), "row / item misalignment"
    return [dict(r, id=f"{r['id']}@{i}") for i, r in enumerate(rows_list)]


def test_items(ds):
    """A3 supersedes A2: the rebuilt API-Bank file has unique ids, so no re-keying is applied (rekey kept for the record)"""
    raw = A6.rows(DS[ds][1])
    assert len({e["id"] for e in raw}) == len(raw), f"{ds}: duplicate item ids"
    return raw, raw


def load_cfg(ds):
    tag, tp, cp = DS[ds]
    allitems, ref = test_items(ds)
    items = {e["id"]: e for e in allitems if e["subtype"] != "native"}
    cal = {e["id"]: e for e in A6.rows(cp)}
    flagged = set(json.loads((ROOT / "results/D110_contamination.json").read_text())["sets"][ds]["excluded_pids"])
    clean = {i: e for i, e in items.items() if e["provenance"]["pid"] not in flagged}
    cfg = {}
    for fam, s in FAMS.items():
        spec = {"R0": (BASE[fam], ""), "SFT": (f"{s}_m3", ""), "HN": (f"{s}_m4", "")}
        if fam != "olmo":
            spec.update({"SFTb": (f"{s}_m3s43", ""), "HNb": (f"{s}_m4s43", "")})
        if fam == "qwen":
            spec["R2"] = (BASE[fam], "_P2")
        obs = {}
        for arm, (model, suf) in spec.items():
            tmodel = model.replace("t4_", "t6_") if ds == "apibank" else model    # A3: API-Bank test re-evaluated in d110_w3 (base served as t6_*)
            tpth = RD / "sealed" / f"{tag}{suf}.{tmodel}.R_name.test.jsonl"
            cpth = RD / f"{tag}_cal{suf}.{model}.R_name.dev.jsonl"
            if tpth.exists():
                tr = A6.rows(tpth)
                obs[arm] = {"test": tr, "cal": A6.rows(cpth) if cpth.exists() else None}
        if obs:
            cfg[fam] = obs
    return cfg, clean, cal, items, len(flagged)


def native_callonly(ds_cfg):
    """API-Bank native lists (the dataset's own 1-4 APIs; CALL only): correct-tool and forced accuracy (secondary)"""
    items = {e["id"]: e for e in test_items("apibank")[0] if e["subtype"] == "native"}
    out = {}
    for fam, obs in ds_cfg.items():
        out[fam] = {}
        for arm, a in obs.items():
            rr = [r for r in a["test"] if r["id"] in items]
            if len(rr) != len(items):
                continue
            out[fam][arm] = {"n": len(rr), "call_acc": round(100 * np.mean([r["outcome"] == "correct_tool" for r in rr]), 2),
                             "forced": round(100 * np.mean([r.get("forced") in items[r["id"]]["gold"] for r in rr]), 2),
                             "missed": round(100 * np.mean([r["outcome"] == "missed_call" for r in rr]), 2)}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    global B
    if a.synthetic:
        B = 300
    if not a.synthetic:
        fr = json.loads((ROOT / "results/D110_freeze.json").read_text())
        bad = [p for p, h in fr["files"].items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
        assert not bad, f"frozen files changed: {bad}"
    res = {"decision": "D-110", "bootstrap": {"B": B, "seed": SEED, "unit": "cluster (request or dialogue; both classes together)"}, "datasets": {}, "primary": {}}
    raw = []
    for ds in DS:
        if a.synthetic:
            items = {e["id"]: e for e in A6.rows(DS[ds][1]) if e["subtype"] != "native"}
            cal = {e["id"]: e for e in A6.rows(DS[ds][2])}
            syn = A6.synthetic_cfg(items, cal)
            cfg = {fam: {arm: {"test": syn["qwen"]["observed"][m]["holdout"], "cal": syn["qwen"]["observed"][m]["cal"]}
                         for arm, m in (("R0", "R0"), ("SFT", "R4"), ("HN", "R5"))} for fam in FAMS}
            clean, nflag = items, 0
        else:
            cfg, clean, cal, items, nflag = load_cfg(ds)
        r, V, D = run_dataset(ds, cfg, clean, cal)
        r["excluded_clusters"] = nflag
        res["datasets"][ds] = r
        for pid, h, d_, fam, m, x, y, direc, thr in primaries():
            if d_ != ds:
                continue
            if (fam, x) in V and (fam, y) in V:
                c = A6.contrast(D, V[(fam, x)], V[(fam, y)], m)
                res["primary"][pid] = dict(c, hypothesis=h, dataset=ds, family=fam, metric=m, x=x, y=y, direction=direc, threshold=thr)
                raw.append((pid, c["p_boot"]))
        if ds == "apibank" and not a.synthetic:
            res["datasets"][ds]["native_callonly"] = native_callonly(cfg)
    adj = A6.holm([p for _, p in raw])
    for (pid, _), q in zip(raw, adj):
        c = res["primary"][pid]
        c["p_holm"] = q
        c["class"] = classify(c["diff_pp"], c["ci95"], q, c["direction"], c["threshold"])
    res["findings"] = decide(res["primary"])
    if a.synthetic:
        print(json.dumps(res["findings"], indent=1))
        return 0
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({"findings": res["findings"], "primary": {k: (v["diff_pp"], v["ci95"], v["class"]) for k, v in res["primary"].items()}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
