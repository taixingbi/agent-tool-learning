#!/usr/bin/env bash
# S2 pilot (D-099) workstation-side helpers for the single approved gpu-node-1 window (scripts/gpu/plans/s2_w1_jobs.txt).
#   s2_window_jobs.sh t0                window clock
#   s2_window_jobs.sh p3_start          generate P3 from P0's O2m errors (Kimi via the $25 ledger) in the background
#   s2_window_jobs.sh p3_wait <min>     wait for P3; exit 1 (cell skipped, window continues) if not ready <min> min after t0
#   s2_window_jobs.sh guard <min>       exit 1 if <min> minutes have passed since t0 (registered drop order for late cells)
set -uo pipefail
R=results/pt_runs/s2; mkdir -p "$R"
el(){ echo $(( ( $(date +%s) - $(cat $R/window_t0 | cut -d. -f1) ) / 60 )); }
case "$1" in
  t0) date +%s > $R/window_t0; echo "t0 $(date -u +%FT%TZ)";;
  p3_start) rm -f $R/p3.rc
    ( nohup bash -c ".venv/bin/python paper1-post-training/skills/s2_gen.py p3 --preds $R/s2P0m.n7sft.R_name.s1_opt.jsonl > $R/p3.log 2>&1; echo \$? > $R/p3.rc" >/dev/null 2>&1 </dev/null & )
    echo "P3 generation started";;
  p3_wait) while [[ ! -f $R/p3.rc ]]; do (( $(el) >= $2 )) && { echo "P3 not ready after $2 min: skipping its cells"; exit 1; }; sleep 5; done
    tail -1 $R/p3.log; [[ "$(cat $R/p3.rc)" == 0 ]];;
  guard) e=$(el); (( e < $2 )) || { echo "time guard: ${e} min >= $2: skipping"; exit 1; }; echo "time guard ok (${e} min)";;
  *) echo "unknown $1"; exit 2;;
esac
