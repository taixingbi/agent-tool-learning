"""Paper 1 ACL extension / ACL-2 (D-107, amendment A1): integrity gate for pt_eval outputs. It checks COMPLETENESS ONLY.

  .venv/bin/python -I paper1-post-training/acl/acl2_check.py --items data/processed/pt/acl1/dev.jsonl \
      --dir results/pt_runs/acl2 --tag acl_dev --models acl_g,g_m3,g_m4 [--forced] [--sealed]

Checks per model:
- every item has exactly one row;
- no row was skipped (HTTP error);
- every joint row carries p_call / p_nc;
- with --forced, every tool row carries a forced choice.

It reads only bookkeeping fields: id, outcome == "skipped", the presence of p_call / p_nc / forced. It computes and prints
no accuracy, outcome distribution or invalid rate, so running it on the sealed eval rows does not unseal them.

Exit 1 on any failure (the window job list then stops, and the node trap restores the shared service).
The first-token scorer coverage (p_call + p_nc) is printed for dev rows only, as a diagnostic. It is not a gate.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--forced", action="store_true")
    ap.add_argument("--sealed", action="store_true")
    a = ap.parse_args()
    items = {json.loads(l)["id"]: json.loads(l)["label"] for l in open(a.items)}
    split = json.loads(open(a.items).readline())["split"]
    ok = True
    for m in a.models.split(","):
        p = Path(a.dir) / ("sealed" if a.sealed else "") / f"{a.tag}.{m}.R_name.{split}.jsonl"
        if not p.exists():
            print(json.dumps({"model": m, "file": p.name, "error": "missing"}))
            ok = False
            continue
        rows = [json.loads(l) for l in open(p)]
        ids = [r["id"] for r in rows]
        rep = {"model": m, "file": p.name, "rows": len(rows), "expected": len(items),
               "ids_match": sorted(ids) == sorted(items), "duplicates": len(ids) - len(set(ids)),
               "skipped": sum(r.get("outcome") == "skipped" for r in rows),
               "missing_scores": sum(r.get("p_call") is None or r.get("p_nc") is None for r in rows)}
        if a.forced:
            rep["missing_forced"] = sum("forced" not in r for r in rows if items.get(r["id"]) == "tool")
        if not a.sealed:
            cov = [r["p_call"] + r["p_nc"] for r in rows if r.get("p_call") is not None and r.get("p_nc") is not None]
            rep["scorer_coverage_median"] = round(statistics.median(cov), 4) if cov else None
        good = rep["ids_match"] and rep["duplicates"] == 0 and rep["skipped"] == 0 and rep["missing_scores"] == 0 \
            and rep.get("missing_forced", 0) == 0
        rep["pass"] = good
        ok &= good
        print(json.dumps(rep), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
