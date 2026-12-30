"""Paper 1 D-112: paired list flips on ACL-7 (POST HOC, descriptive; CPU, stored predictions only).

  .venv/bin/python -I paper1-post-training/acl/d112_flips.py      # -> results/D112_flips.json

Each ACL-7 CALL request appears with a random and a hard candidate list at the same K. Counts request x K pairs in which a model
answers correctly on one list and misses the call on the other.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d110_analyze as D10  # noqa: E402

cfg, items, _, _, _ = D10.load_cfg("acl7")
pairs = {}
for i, e in items.items():
    if e["label"] == "tool":
        pairs.setdefault((e["provenance"]["pid"], e["k"]), {})[e["subtype"]] = i
pairs = [p for p in pairs.values() if len(p) == 2]
res = {"decision": "D-112", "status": "POST HOC, EXPLORATORY (not registered)", "pairs": len(pairs), "arms": {}}
for fam, obs in cfg.items():
    for arm in ("R0", "SFT", "HN", "SFTb", "HNb"):
        if arm in obs:
            o = {r["id"]: r["outcome"] for r in obs[arm]["test"]}
            res["arms"][f"{fam}.{arm}"] = {
                "missed_on_random_correct_on_hard": sum(o[p["rand"]] == "missed_call" and o[p["hard"]] == "correct_tool" for p in pairs),
                "missed_on_hard_correct_on_random": sum(o[p["hard"]] == "missed_call" and o[p["rand"]] == "correct_tool" for p in pairs)}
(ROOT / "results/D112_flips.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res))
