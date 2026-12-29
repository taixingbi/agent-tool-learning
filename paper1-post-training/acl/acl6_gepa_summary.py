"""ACL Tier 3 (D-109): compact, committable summary of every GEPA run (budget / cost records; no third-party text).
  .venv/bin/python -I paper1-post-training/acl/acl6_gepa_summary.py   -> results/ACL6_gepa_runs.json"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "results/pt_runs/acl6"
out = {"decision": "D-109", "runs": {}}
for rd in sorted(RUNS.glob("gepa_*")):
    if not rd.is_dir():
        continue
    led = [json.loads(l) for l in open(rd / "ledger.jsonl")] if (rd / "ledger.jsonl").exists() else []
    refl = [json.loads(l) for l in open(rd / "reflections.jsonl")] if (rd / "reflections.jsonl").exists() else []
    ev = [r for r in led if r.get("kind") == "evaluate"]
    res = json.loads((rd / "result.json").read_text()) if (rd / "result.json").exists() else None
    shas = []
    for r in ev:
        if r["system_sha256"] not in shas:
            shas.append(r["system_sha256"])
    rec = {"finished": res is not None,
           "target_calls": sum(r["target_requests"] for r in ev), "evaluate_batches": len(ev),
           "target_prompt_tokens": sum(r["prompt_tokens"] for r in ev), "target_completion_tokens": sum(r["completion_tokens"] for r in ev),
           "reflection_calls": len(refl), "reflection_errors": sum(bool(x.get("error")) for x in refl),
           "reflection_prompt_tokens": sum(x.get("prompt_tokens") or 0 for x in refl),
           "reflection_completion_tokens": sum(x.get("completion_tokens") or 0 for x in refl),
           "proposed_candidates": max(0, len(shas) - 1),
           "proposals_rejected_by_validator": len({r["system_sha256"] for r in ev if r["violations"]}),
           "proposals_format_violation": len({r["system_sha256"] for r in ev if any(v.startswith("asks for output beyond") for v in r["violations"])}),
           "violation_kinds": sorted({v.split(" (")[0].split("('")[0].strip() for r in ev for v in r["violations"]})}
    if res:
        a = res["acl6"]
        rec.update({"accepted_candidates": len(a["system_texts"]) - 1, "wall_s": a["wall_s"], "stop": a["stop"],
                    "best_idx": res.get("best_idx"), "total_metric_calls": res.get("total_metric_calls"),
                    "pareto_aggregate": [round(x, 4) for x in res.get("val_aggregate_scores", [])],
                    "candidate_tokens": [next((r["system_tokens"] for r in ev if r["system_sha256"] == s), None) for s in a["system_sha256"]],
                    "candidate_sha256": a["system_sha256"], "candidate_validator_clean": [not v for v in a["violations"]]})
        start = next((r for r in led if r.get("kind") == "start"), {})
        rec["budget"] = start.get("budget")
        rec["result_sha256"] = hashlib.sha256((rd / "result.json").read_bytes()).hexdigest()
    out["runs"][rd.name] = rec
for f in sorted(RUNS.glob("gepa_*_status.json")) + sorted(RUNS.glob("gepa_*_gate.json")):
    try:
        out.setdefault("status", {})[f.name] = json.loads(f.read_text())
    except json.JSONDecodeError:
        out.setdefault("status", {})[f.name] = f.read_text()[:500]
(ROOT / "results/ACL6_gepa_runs.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: {kk: v.get(kk) for kk in ("finished", "target_calls", "reflection_calls", "proposed_candidates", "accepted_candidates")}
                  for k, v in out["runs"].items()}, indent=1))
