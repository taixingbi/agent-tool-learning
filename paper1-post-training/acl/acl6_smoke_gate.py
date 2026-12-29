"""ACL Tier 3 (D-109): smoke-test gate before the main GEPA runs (development data only).
  .venv-gepa/bin/python paper1-post-training/acl/acl6_smoke_gate.py <fam>   -> JSON on stdout; exit 0 = pass
Pass: the smoke run finished; >= 3 non-empty reflections; no reflection errors from the context limit on more than half;
the share of proposals rejected for asking for extra output (the E2 defect class) <= 25 %; no proposal contains the E2
sentence "This is the selected tool"."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
fam = sys.argv[1]
rd = ROOT / f"results/pt_runs/acl6/gepa_{fam}_smoke"
led = [json.loads(l) for l in open(rd / "ledger.jsonl")] if (rd / "ledger.jsonl").exists() else []
refl = [json.loads(l) for l in open(rd / "reflections.jsonl")] if (rd / "reflections.jsonl").exists() else []
ev = [r for r in led if r.get("kind") == "evaluate"]
seed_sha = ev[0]["system_sha256"] if ev else None
props = {}
for r in ev:
    if r["system_sha256"] != seed_sha:
        props.setdefault(r["system_sha256"], r["violations"])
fmt = [s for s, v in props.items() if any(x.startswith("asks for output beyond") for x in v)]
e2_sentence = sum("this is the selected tool" in (x.get("response") or "").lower() for x in refl)
out = {"fam": fam, "finished": (rd / "result.json").exists(), "reflections": len(refl),
       "nonempty_reflections": sum(bool(x.get("response")) for x in refl), "reflection_errors": sum(bool(x.get("error")) for x in refl),
       "proposals": len(props), "proposals_with_any_violation": sum(bool(v) for v in props.values()),
       "proposals_format_violation": len(fmt), "reflections_containing_e2_sentence": e2_sentence,
       "violation_examples": sorted({x for v in props.values() for x in v})[:12]}
ok = (out["finished"] and out["nonempty_reflections"] >= 3 and out["reflection_errors"] * 2 <= max(1, len(refl))
      and (len(fmt) <= 0.25 * max(1, len(props))) and e2_sentence == 0)
out["pass"] = bool(ok)
print(json.dumps(out, indent=1))
sys.exit(0 if ok else 1)
