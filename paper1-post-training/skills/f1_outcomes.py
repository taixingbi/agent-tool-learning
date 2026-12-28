"""F1 (D-105) supplement: outcome census of the stored prediction files on each evaluation set (CPU; read-only).

  .venv/bin/python paper1-post-training/skills/f1_outcomes.py   -> results/F1_prediction_outcomes.json

results/F1_data_quality_audit.json counts `invalid` under a label that no row uses (the scorer writes
`invalid_output`), so that field reads 0 everywhere. This file gives the correct per-outcome counts. Completeness,
uniqueness and seal checks in the audit file are unaffected.
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "paper1-post-training/skills"))
import f1_audit as A  # noqa: E402
import s1_common as S  # noqa: E402


def main():
    out = {"decision": "D-105", "note": __doc__.strip().splitlines()[2], "sets": {}}
    for name in A.SETS:
        its = A.items_of(name)
        ids = {e["id"] for e in its}
        res = {}
        for d in A.PRED_DIRS[name]:
            sd = ROOT / "results/pt_runs" / d / "sealed"
            for f in sorted(sd.glob("*.jsonl")):
                if name == "utrb_v1" and not (".eval." in f.name or ".utrb." in f.name):
                    continue
                oc = collections.Counter(r["outcome"] for r in S.rows(f) if r["id"] in ids)
                res[f"{d}/{f.name}"] = dict(sorted(oc.items()))
        out["sets"][name] = res
    (ROOT / "results/F1_prediction_outcomes.json").write_text(json.dumps(out, indent=1) + "\n")
    print({n: {k: v.get("invalid_output", 0) for k, v in s.items() if v.get("invalid_output")} for n, s in out["sets"].items()})


if __name__ == "__main__":
    main()
