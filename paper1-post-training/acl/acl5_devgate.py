"""Paper 1 ACL Tier 2 (D-108): dev gate before the sealed external test splits. DEV ROWS ONLY.

  .venv/bin/python -I paper1-post-training/acl/acl5_devgate.py --dir results/pt_runs/acl5 --models t2_g,g_m3,...

Per model and benchmark dev split (bfcl, w2c, mt): every item has exactly one row; no row skipped (HTTP error); every row
carries p_call / p_nc and a forced choice. Output-defect check (registered, preregistration section 6): forced-choice
INVALID rate <= 1 % (constrained decoding should never be invalid) and greedy invalid-output rate <= 20 %. A failure is a
critical evaluation defect: exit 1 stops the job list before any test row is generated (the node trap restores the service).
Prints dev invalid rates and scorer coverage only; no accuracy.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--models", required=True)
    a = ap.parse_args()
    ok = True
    for b in ("bfcl", "w2c", "mt"):
        items = {json.loads(l)["id"] for l in open(ROOT / f"data/processed/pt/acl5/{b}_dev.jsonl")}
        for m in a.models.split(","):
            p = Path(a.dir) / f"t2_{b}_dev.{m}.R_name.dev.jsonl"
            if not p.exists():
                print(json.dumps({"bench": b, "model": m, "error": "missing"}))
                ok = False
                continue
            rs = [json.loads(l) for l in open(p)]
            ids = [r["id"] for r in rs]
            rep = {"bench": b, "model": m, "rows": len(rs), "ids_match": sorted(ids) == sorted(items), "duplicates": len(ids) - len(set(ids)),
                   "skipped": sum(r.get("outcome") == "skipped" for r in rs),
                   "missing_scores": sum(r.get("p_call") is None or r.get("p_nc") is None for r in rs),
                   "missing_forced": sum("forced" not in r for r in rs),
                   "forced_invalid_pct": round(100 * sum(r.get("forced") == "INVALID" for r in rs) / max(1, len(rs)), 2),
                   "greedy_invalid_pct": round(100 * sum(r.get("outcome") == "invalid_output" for r in rs) / max(1, len(rs)), 2)}
            cov = [r["p_call"] + r["p_nc"] for r in rs if r.get("p_call") is not None and r.get("p_nc") is not None]
            rep["scorer_coverage_median"] = round(statistics.median(cov), 4) if cov else None
            rep["pass"] = (rep["ids_match"] and not rep["duplicates"] and not rep["skipped"] and not rep["missing_scores"]
                           and not rep["missing_forced"] and rep["forced_invalid_pct"] <= 1.0 and rep["greedy_invalid_pct"] <= 20.0)
            ok &= rep["pass"]
            print(json.dumps(rep), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
