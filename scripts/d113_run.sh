#!/usr/bin/env bash
# Paper 1 D-113 candidate-list study: workstation driver for the single gpu-node-1 maintenance window d113_w1 (SFT training + evaluation).
#   bash scripts/d113_run.sh <watchdog-minutes>
# The window itself is p3_window_local.sh + p2_window.sh. That pair handles:
# - the read-only preflight;
# - copying and verifying the plan;
# - stopping only the verified shared-7B listener;
# - restoring it through the EXIT trap, with the detached watchdog as a second line of defence.
# This driver adds the hardware guard (D113 preregistration, repository thermal rule), polling the node every 30 s:
# - GPU temperature above 85 °C on 4 consecutive samples (≥ 2 min sustained);
# - any new NVRM Xid in the kernel log;
# - less than 50 GB free on disk;
# - nvidia-smi failing.
# On any trigger it stops our own running GPU job (pidfiles under window/state). The plan then aborts and the trap restores
# the shared service. The driver never signals any process it did not start.
set -uo pipefail
cd "$(dirname "$0")/.."
MIN="${1:-200}"; HOST=gpu-node-1; RR='$HOME/grpo-tool-calling'
OUT=results/pt_runs/d113_w1; mkdir -p "$OUT" results/pt_runs/d113; HW="$OUT/hw_guard.tsv"
log(){ echo "[$(date -u +%FT%TZ)] $*" | tee -a "$OUT/driver.log"; }
xid0=$(ssh -o ConnectTimeout=15 "$HOST" "journalctl -k -b 0 2>/dev/null | grep -c 'NVRM: Xid'")
log "hardware guard armed: baseline Xid count ${xid0} (this boot), thresholds 85 C x4, disk 50 GB"
( echo -e "utc\ttemp_c\tmem_mib\tutil_pct\tpower_w\txid\tdisk_free_gb\thot_streak"
  hot=0
  while true; do
    s=$(ssh -o ConnectTimeout=15 "$HOST" "nvidia-smi --query-gpu=temperature.gpu,memory.used,utilization.gpu,power.draw --format=csv,noheader,nounits 2>/dev/null | head -1; journalctl -k -b 0 2>/dev/null | grep -c 'NVRM: Xid'; df -BG --output=avail \$HOME | tail -1 | tr -dc 0-9" 2>/dev/null)
    t=$(echo "$s" | sed -n 1p | cut -d, -f1 | tr -d ' '); x=$(echo "$s" | sed -n 2p); d=$(echo "$s" | sed -n 3p)
    rest=$(echo "$s" | sed -n 1p | cut -d, -f2- | tr -d ' ' | tr ',' '\t')
    if [[ "$t" =~ ^[0-9]+$ ]]; then (( t > 85 )) && hot=$((hot + 1)) || hot=0; fi
    echo -e "$(date -u +%FT%TZ)\t${t:-NA}\t${rest}\t${x:-NA}\t${d:-NA}\t${hot}"
    why=""
    (( hot >= 4 )) && why="temperature > 85 C sustained"
    [[ "$x" =~ ^[0-9]+$ ]] && (( x > xid0 )) && why="new NVRM Xid in kernel log"
    [[ "$d" =~ ^[0-9]+$ ]] && (( d < 50 )) && why="disk free < 50 GB"
    [[ -n "$s" && ! "$t" =~ ^[0-9]+$ ]] && why="nvidia-smi failed"
    if [[ -n "$why" ]]; then
      echo "[$(date -u +%FT%TZ)] HARDWARE STOP: $why" >> "$OUT/driver.log"
      ssh -o ConnectTimeout=15 "$HOST" "cd $RR && for f in window/state/inference_*.pid; do [ -f \$f ] && kill -TERM -- -\$(cat \$f) 2>/dev/null; done; true"
      break
    fi
    sleep 30
  done ) >> "$HW" 2>&1 &
GUARD=$!
# D-111 lesson: the workstation tunnel can die during long training. Reopen it whenever nothing listens on 18100.
( sleep 300; while true; do nc -z 127.0.0.1 18100 2>/dev/null || { echo "[$(date -u +%FT%TZ)] tunnel reopened" >> "$OUT/driver.log"
    ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=15 -o ServerAliveCountMax=4 -L 18100:127.0.0.1:8100 "$HOST"; }; sleep 20; done ) &
KEEP=$!
trap 'kill $GUARD 2>/dev/null; pkill -P $KEEP 2>/dev/null; kill $KEEP 2>/dev/null' EXIT
OUT_ROOT=results/pt_runs MODELS="d113_q d113_g" RUNPREFIX=d113 WAIT_LOOPS=5000 \
  bash scripts/p3_window_local.sh d113_w1 scripts/gpu/plans/d113_w1.plan "$MIN" scripts/gpu/plans/d113_w1_jobs.txt
rc=$?
log "window d113_w1 finished rc=$rc"
exit $rc
