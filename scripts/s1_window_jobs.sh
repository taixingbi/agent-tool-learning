#!/usr/bin/env bash
# S1 (D-097) workstation-side helpers for the single gpu-node-1 window (called from scripts/gpu/plans/s1_w1_jobs.txt).
#   s1_window_jobs.sh t0                 record the window clock (first job)
#   s1_window_jobs.sh kimi_start         start the Kimi K3.1 library generation in the background (Bedrock; $ cap in the ledger)
#   s1_window_jobs.sh kimi_wait <min>    wait for it; fail (the window then closes) if it fails or is not done <min> minutes after t0
#   s1_window_jobs.sh guard <min>        exit 1 if more than <min> minutes have passed since t0 (used to skip secondary cells)
set -uo pipefail
R=results/pt_runs/s1; mkdir -p "$R"
BEDROCK_PY=../../model-serving/bedrock-runtime/.venv/bin/python
elapsed_min(){ echo $(( ( $(date +%s) - $(cat $R/window_t0) ) / 60 )); }
case "$1" in
  t0) date +%s > $R/window_t0; echo "t0 $(date -u +%FT%TZ)";;
  kimi_start)
    rm -f $R/kimi.rc
    ( nohup bash -c "$BEDROCK_PY paper1-post-training/skills/s1c_kimi.py --jobs data/processed/pt/s1/kimi_jobs.json \
        --out-dir paper1-post-training/skills/libraries --cap-usd 28 --label generation --workers 20 > $R/kimi.log 2>&1; echo \$? > $R/kimi.rc" \
        >/dev/null 2>&1 </dev/null & )
    echo "kimi generation started";;
  kimi_wait)
    while [[ ! -f $R/kimi.rc ]]; do
      (( $(elapsed_min) >= $2 )) && { echo "kimi generation not finished ${2} min after t0: aborting the window"; exit 1; }
      sleep 5
    done
    rc=$(cat $R/kimi.rc); tail -2 $R/kimi.log; echo "kimi rc=$rc after $(elapsed_min) min"; [[ "$rc" == 0 ]];;
  guard)
    e=$(elapsed_min); (( e < $2 )) || { echo "time guard: ${e} min since t0 >= $2: skipping"; exit 1; }; echo "time guard ok (${e} min)";;
  *) echo "unknown $1"; exit 2;;
esac
