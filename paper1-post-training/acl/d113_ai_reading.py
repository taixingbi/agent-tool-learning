"""Paper 1 D-113: score the blinded AI reading of the 100-item packet against the automatic labels (NOT human validation).
  .venv/bin/python -I paper1-post-training/acl/d113_ai_reading.py  -> results/D113_ai_label_reading.json"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / "data/processed/pt/d113/review"
K = {k["n"]: k for k in json.loads((O / "key.json").read_text())}
R = {r["n"]: r for r in map(json.loads, open(O / "ai_reading.jsonl"))}
P = {r["n"]: r for r in map(json.loads, open(O / "packet.jsonl"))}
assert set(K) == set(R) and len(R) == 100
S, dis = {}, []
for n, k in K.items():
    s, r = S.setdefault(k["stratum"], {"n": 0, "agree": 0, "partial_only": 0, "disagree": 0}), R[n]
    s["n"] += 1
    if k["label"] == "tool":
        v = "agree" if r["suitable"] == [k["gold"]] else ("partial_only" if k["gold"] in r["suitable"] + r.get("partial", []) else "disagree")
    else:
        v = "disagree" if r["suitable"] else ("partial_only" if r.get("partial") else "agree")
    s[v] += 1
    if v != "agree":
        dis.append({"n": n, "stratum": k["stratum"], "label": k["label"], "gold": k["gold"], "removed": k["removed_gold"], "suitable": r["suitable"], "partial": r.get("partial"), "conf": r.get("confidence"), "request": P[n]["request"][:160]})
(ROOT / "results/D113_ai_label_reading.json").write_text(json.dumps({"decision": "D-113", "status": "blinded AI reading, not human validation", "strata": S, "non_agreements": dis}, indent=1) + "\n")
print(json.dumps(S, indent=0))
for d in dis:
    print(d["n"], d["stratum"], "|", d["request"], "| gold", d["gold"], "rm", d["removed"], "| suit", d["suitable"], "| part", d["partial"], d["conf"])
