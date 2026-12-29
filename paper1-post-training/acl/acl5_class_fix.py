"""Paper 1 ACL Tier 2 (D-108), amendment A1 (written AFTER the registered run; reports/ACL5_preregistration_amendments.md).

  .venv/bin/python -I paper1-post-training/acl/acl5_class_fix.py   -> results/ACL5_class_correction.json

The frozen evidence-class function (acl2_analyze.classify, D-106) assumes a non-negative effect: a significant NEGATIVE
effect falls into "supported, below the +3 pp minimum meaningful effect". In D-107 every significant primary effect was
positive, so this never mattered; in D-108 three primary contrasts are significantly negative. This script relabels a
primary contrast whose Holm p < 0.05 and whose effect is < 0 as "not supported (significant effect in the opposite
direction)", leaves every other label unchanged, and recomputes the registered hypothesis classes and decision with the
frozen acl5_analyze.decide. It does not touch results/ACL5_analysis.json and computes no new statistic.
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/acl"))
from acl5_analyze import decide  # noqa: E402

R = json.load(open(ROOT / "results/ACL5_analysis.json"))
P = copy.deepcopy(R["primary"])
changed = {}
for p, v in P.items():
    r = v["result"]
    if r and v["p_holm"] is not None and v["p_holm"] < 0.05 and r["diff"] < 0:
        changed[p] = {"registered_label": v["class"], "corrected_label": "not supported (significant effect in the opposite direction)",
                      "diff": r["diff"], "ci95": r["ci95"], "p_holm": v["p_holm"]}
        v["class"] = changed[p]["corrected_label"]
new = decide({"primary": P, "secondary": R["secondary"]})
out = {"decision": "D-108", "amendment": "A1 (post-run label correction)", "relabelled": changed,
       "registered_hypotheses": R["hypotheses"], "corrected_hypotheses": new,
       "decision_changed": new["decision_tier3"] != R["hypotheses"]["decision_tier3"],
       "hypothesis_classes_changed": {k: [R["hypotheses"][k], new[k]] for k in ("H1_g", "H1_q", "H1", "H2_g", "H2_q", "H2", "H3", "H4", "H5")
                                      if R["hypotheses"][k] != new[k]}}
(ROOT / "results/ACL5_class_correction.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: out[k] for k in ("relabelled", "decision_changed", "hypothesis_classes_changed")}, indent=1))
print("decision:", new["decision_tier3"])
