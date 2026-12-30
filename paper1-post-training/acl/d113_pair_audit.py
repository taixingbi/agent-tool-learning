"""Paper 1 D-113 Phase A: re-derive the D-112 paired-list evidence from stored ACL-7 predictions and check what differs inside a pair.
  .venv/bin/python -I paper1-post-training/acl/d113_pair_audit.py   -> results/D113_pair_audit.json  (CPU, spent data, descriptive)"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d110_analyze as D10  # noqa: E402

cfg, items, _, _, _ = D10.load_cfg("acl7")
P = {}
for i, e in items.items():
    if e["label"] == "tool":
        P.setdefault((e["provenance"]["pid"], e["k"]), {})[e["subtype"]] = e
pairs = [p for p in P.values() if len(p) == 2]
gp = lambda e: next(k for k, c in enumerate(e["candidates"]) if c["tool_id"] in e["gold"])  # noqa: E731
gd = lambda e: next(c["description"] for c in e["candidates"] if c["tool_id"] in e["gold"])  # noqa: E731
ln = lambda e: sum(len(c["name"]) + len(c["description"][:400]) for c in e["candidates"])  # noqa: E731
chk = {"pairs": len(pairs), "requests": len({k[0] for k in P}), "same_request": sum(p["rand"]["request"] == p["hard"]["request"] for p in pairs),
       "same_gold_name_and_description": sum(p["rand"]["gold_name"] == p["hard"]["gold_name"] and gd(p["rand"]) == gd(p["hard"]) for p in pairs),
       "same_list_size": sum(len(p["rand"]["candidates"]) == len(p["hard"]["candidates"]) for p in pairs),
       "same_gold_position": sum(gp(p["rand"]) == gp(p["hard"]) for p in pairs),
       "mean_gold_position": {t: round(float(np.mean([gp(p[t]) / (p[t]["k"] - 1) for p in pairs])), 3) for t in ("rand", "hard")},
       "mean_list_chars": {t: round(float(np.mean([ln(p[t]) for p in pairs])), 1) for t in ("rand", "hard")},
       "hard_flagged_ambiguous": sum(p["hard"]["provenance"]["flag_ambiguous"] for p in pairs)}
out = {"decision": "D-113", "checks": chk, "arms": {}}
for fam, obs in cfg.items():
    for arm in ("R0", "SFT", "HN", "SFTb", "HNb"):
        if arm not in obs:
            continue
        o = {r["id"]: r["outcome"] for r in obs[arm]["test"]}
        f = lambda p, t: o[p[t]["id"]]  # noqa: E731,B023
        A = [p for p in pairs if f(p, "rand") == "missed_call" and f(p, "hard") == "correct_tool"]
        B = [p for p in pairs if f(p, "hard") == "missed_call" and f(p, "rand") == "correct_tool"]
        sub = lambda c: [sum(map(c, A)), sum(map(c, B)), sum(map(c, pairs))]  # noqa: E731,B023
        a, b = len(A), len(B)
        n = a + b
        p2 = min(1.0, 2 * sum(math.comb(n, j) for j in range(0, min(a, b) + 1)) / 2 ** n) if n else 1.0
        out["arms"][f"{fam}.{arm}"] = {
            "missed_rand_correct_hard": a, "missed_hard_correct_rand": b, "requests_in_a": len({p["rand"]["provenance"]["pid"] for p in A}), "sign_test_p_pairs": p2,
            "restricted [a, b, pairs]": {"gold_earlier_in_rand": sub(lambda p: gp(p["rand"]) < gp(p["hard"])), "gold_later_or_equal_in_rand": sub(lambda p: gp(p["rand"]) >= gp(p["hard"])),
                                         "rand_list_longer": sub(lambda p: ln(p["rand"]) > ln(p["hard"])), "rand_list_not_longer": sub(lambda p: ln(p["rand"]) <= ln(p["hard"])),
                                         "k5": sub(lambda p: p["rand"]["k"] == 5), "k20": sub(lambda p: p["rand"]["k"] == 20),
                                         "hard_unflagged": sub(lambda p: not p["hard"]["provenance"]["flag_ambiguous"])}}
(ROOT / "results/D113_pair_audit.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(chk)); [print(k, v["missed_rand_correct_hard"], v["missed_hard_correct_rand"], v["sign_test_p_pairs"], v["restricted [a, b, pairs]"]) for k, v in out["arms"].items()]
