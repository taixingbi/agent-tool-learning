"""E1 (D-104): evaluate ONE registered arm once on the sealed confirm3 set (inference only).

  PT_S1_CONFIRM3_APPROVED=1 .venv/bin/python -I paper1-post-training/skills/e1_eval.py --arm 7B_P0
  ... --arm B_P0 --resume      (only after a technical interruption: re-runs missing / skipped ids, logged in SEALED.json)

Refuses unless the E1 freeze is committed and pushed and every frozen file is unchanged (e1_common.gate). Writes the
rows to results/pt_runs/e1/sealed/<arm>.confirm3.jsonl and their sha256 to SEALED.json; prints no accuracy.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e1_common as E  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=sorted(E.ARMS))
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args()
    E.gate()
    rec = E.run_arm(a.arm, a.resume)
    print(json.dumps({k: rec[k] for k in ("arm", "items", "requests", "skipped", "exact_score_missing", "wall_s", "foreign_requests", "sha256")}), flush=True)


if __name__ == "__main__":
    main()
