"""Paper 1 D-113: blinded, stratified label-review packet (100 items) for later HUMAN review. No model output is read.
  .venv/bin/python -I paper1-post-training/acl/d113_review_packet.py  -> data/processed/pt/d113/review/{packet.jsonl,packet.md,key.json}
Reviewers see the request and the tools (shuffled, no label, no stratum) and name every tool that could do what is asked."""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PT = ROOT / "data/processed/pt"
R = lambda p: [json.loads(x) for x in open(PT / p)]  # noqa: E731
S3, H = R("d113/train_s3.jsonl"), R("acl9/holdout.jsonl")
core = ("seen_tool", "unseen_tool", "unseen_family")
ST = {"train_NM_unavailable": (S3, 18, lambda e: e["track"] == "unavailable" and e["subtype"] == "NM" and e["k"] <= 20),
      "train_NM_irrelevant": (S3, 18, lambda e: e["track"] == "irrelevant" and e["subtype"] == "NM" and e["k"] <= 20),
      "train_NM_intrinsic": (S3, 8, lambda e: e["track"] == "intrinsic" and e["subtype"] == "NM" and e["k"] <= 20),
      "hold_hard_unavailable": (H, 22, lambda e: e["track"] in core and e["label"] == "no_call" and e["subtype"] == "hard"),
      "hold_rand_unavailable": (H, 10, lambda e: e["track"] in core and e["label"] == "no_call" and e["subtype"] == "rand"),
      "hold_hard_irrelevant": (H, 6, lambda e: e["track"] == "irrelevant" and e["subtype"] == "hard"),
      "hold_hard_intrinsic": (H, 6, lambda e: e["track"] == "intrinsic" and e["subtype"] == "hard"),
      "hold_hard_call": (H, 12, lambda e: e["label"] == "tool" and e["subtype"] == "hard")}
rng, out, used = random.Random(113301), [], set()
for s, (D, n, f) in ST.items():
    c = [e for e in D if f(e)]
    rng.shuffle(c)
    for e in c:
        p = e["provenance"]["pid"]
        if n and p not in used:
            used.add(p)
            n -= 1
            t = [{"name": x["name"], "description": x["description"][:400]} for x in e["candidates"]]
            rng.shuffle(t)
            out.append((s, e, t))
rng.shuffle(out)
O = PT / "d113/review"
O.mkdir(parents=True, exist_ok=True)
(O / "packet.jsonl").write_text("".join(json.dumps({"n": i + 1, "request": e["request"], "tools": t}) + "\n" for i, (_, e, t) in enumerate(out)))
(O / "key.json").write_text(json.dumps([{"n": i + 1, "stratum": s, "id": e["id"], "label": e["label"], "gold": e.get("gold_name"), "removed_gold": e["provenance"].get("removed_gold") or e["provenance"].get("anchor")} for i, (s, e, _) in enumerate(out)], indent=1))
md = ["# Label review packet\n", "For each request, list every tool that could do what is asked (possibly none), and rate your confidence 1-3. Do not open key.json first.\n"]
for i, (_, e, t) in enumerate(out):
    md += [f"\n## {i+1}\n", f"**Request:** {e['request']}\n"] + [f"- `{x['name']}`: {x['description']}" for x in t] + ["\nSuitable tools: ____  Confidence: ____\n"]
(O / "packet.md").write_text("\n".join(md))
print(len(out), "items; tools shown", sum(len(t) for *_, t in out))
