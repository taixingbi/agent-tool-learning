"""Paper 1 ACL Tier 2 (D-108): EXPLORATORY analyses (not in the preregistration; written after the registered run).

  .venv/bin/python -I paper1-post-training/acl/acl5_exploratory.py   -> results/ACL5_exploratory.json

X1  forced-choice accuracy by candidate count K (ckpt_clean test tool items with K >= 2), E0 / E2 / E3 / E4 / E5, with the
    E2 - E0 difference and a cluster-bootstrap CI (the registered Boot, 10,000 resamples) per K bucket: is the small BFCL
    gain a ceiling effect (base forced accuracy near 95 %)?
X2  minimal pairs (When2Call tool_call / cannot_answer with the same BFCL source item and question; MetaTool similar /
    reliability with the same query): pair-correct = the arm picks the gold tool on the CALL item AND says NO_CALL on the
    gold-removed item; also "calls both" and "abstains both". A direct, threshold-dependent view of call-decision
    discrimination on identical requests.
"""
import collections
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
from acl5_analyze import CALLED, Boot, cluster_of, summarize  # noqa: E402

A5 = ROOT / "data/processed/pt/acl5"
arms = json.load(open(ROOT / "results/ACL5_arms.json"))
cont = json.load(open(ROOT / "results/ACL5_contamination.json"))
out = {"decision": "D-108", "label": "EXPLORATORY", "X1_forced_by_k": {}, "X2_minimal_pairs": {}}


def norm(t):
    return " ".join(t.lower().split())


for b in ("bfcl", "w2c", "mt"):
    items = {e["id"]: e for e in map(json.loads, open(A5 / f"{b}_test.jsonl"))}
    excl = set(cont["subsets"][b]["ckpt_clean"]["excluded_from_official"])
    ids = [i for i in items if i not in excl]
    J = {k: {r["id"]: r for r in map(json.loads, open(ROOT / v[b]["test"]))} for k, v in arms.items()}
    # X1
    tool = [i for i in ids if items[i]["label"] == "tool" and items[i]["k"] >= 2]
    bucket = lambda k: "2" if k == 2 else "3" if k == 3 else "4" if k == 4 else "5-9" if k < 10 else "10+"  # noqa: E731
    for fam in ("granite", "qwen"):
        for kb in ("2", "3", "4", "5-9", "10+"):
            sel = [i for i in tool if bucket(items[i]["k"]) == kb]
            if len(sel) < 30:
                continue
            F = {a: {i: float(J[f"{fam}:{a}"][i]["forced"] in items[i]["gold"]) for i in sel} for a in ("E0", "E2", "E3", "E4", "E5")}
            bt = Boot(sel, lambda i: cluster_of(items[i]), 108301)
            pt, bs = bt.mean_diff(F["E2"], F["E0"])
            out["X1_forced_by_k"][f"{fam}|{b}|K={kb}"] = {"items": len(sel), **{a: round(100 * np.mean(list(v.values())), 1) for a, v in F.items()},
                                                          "E2-E0": summarize(pt, bs)}
    # X2
    if b == "bfcl":
        continue
    groups = collections.defaultdict(dict)
    for i in ids:
        e = items[i]
        if e["label"] == "rfi":
            continue
        key = (e["provenance"].get("bfcl_v2_source_id", ""), norm(e["request"]))
        groups[key][e["label"]] = i
    pairs = [(g["tool"], g["no_call"]) for g in groups.values() if "tool" in g and "no_call" in g]
    for fam in ("granite", "qwen"):
        for a in ("E0", "E2", "E3", "E4", "E5"):
            r = J[f"{fam}:{a}"]
            pc = [r[t]["outcome"] == "correct_tool" and r[n]["outcome"] == "correct_no_call" for t, n in pairs]
            cb = [r[t]["outcome"] in CALLED and r[n]["outcome"] in CALLED for t, n in pairs]
            ab = [r[t]["outcome"] not in CALLED and r[n]["outcome"] not in CALLED for t, n in pairs]
            out["X2_minimal_pairs"][f"{fam}|{b}|{a}"] = {"pairs": len(pairs), "pair_correct": round(100 * np.mean(pc), 1),
                                                         "calls_both": round(100 * np.mean(cb), 1), "abstains_both": round(100 * np.mean(ab), 1)}
(ROOT / "results/ACL5_exploratory.json").write_text(json.dumps(out, indent=1) + "\n")
for k, v in out["X1_forced_by_k"].items():
    print("X1", k, v["items"], v["E0"], v["E2"], v["E3"], v["E4"], v["E2-E0"]["diff"], v["E2-E0"]["ci95"])
for k, v in out["X2_minimal_pairs"].items():
    print("X2", k, v)
