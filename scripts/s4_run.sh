#!/usr/bin/env bash
# S4 (D-101): stages on the SHARED Qwen2.5-7B service on gpu-node-1 (inference only; no downtime, reload or restart;
# no gpu-node-2; no paid API). The 7B is both target and optimizer.
#   bash scripts/s4_run.sh a        S4-A: P0 on O2m (feedback) and V2g (validation)
#   bash scripts/s4_run.sh opt      S4-C: Q1, Q2, Q3 (3 rounds x 3 candidates, V2g gate), Q-Control
#   bash scripts/s4_run.sh screen   S4-D: frozen UTRB-v1 screening of every arm + latency probe (after the prompt freeze is pushed)
set -uo pipefail
cd "$(dirname "$0")/.."
STAGE=$1; HOST=gpu-node-1; PORT=18000; EP="http://127.0.0.1:$PORT"; OUT=results/pt_runs/s4; PY=".venv/bin/python -I"
mkdir -p "$OUT"; LOG="$OUT/run.log"; MON="$OUT/service_monitor.tsv"
log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L $PORT:127.0.0.1:8000 "$HOST" &
TUN=$!
sleep 4
( [ -f "$MON" ] || echo -e "utc\tstage\trunning\twaiting\tkv_cache_usage\tgpu_mem_mib" > "$MON"
  n=0
  while true; do
    m=$(curl -s -m10 "$EP/metrics")
    r=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_running/ {s+=$NF} END {print s}')
    q=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_waiting/ {s+=$NF} END {print s}')
    k=$(echo "$m" | awk '$1 ~ /^vllm:kv_cache_usage_perc/ {s+=$NF} END {print s}')
    g=""; [ $((n % 8)) = 0 ] && g=$(ssh -o ConnectTimeout=10 "$HOST" "nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits" 2>/dev/null)
    echo -e "$(date -u +%FT%TZ)\t$STAGE\t$r\t$q\t$k\t$g" >> "$MON"; n=$((n + 1)); sleep 15
  done ) &
MONP=$!
trap 'kill $MONP $TUN 2>/dev/null' EXIT
h=$(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health"); [ "$h" = 200 ] || { log "STOP: health $h before $STAGE"; exit 1; }
log "start $STAGE: health 200"
T0=$(date +%s)
case $STAGE in
  a)      $PY paper1-post-training/skills/s4_opt.py a 2>>"$LOG" | tee -a "$LOG" ;;
  opt)    $PY paper1-post-training/skills/s4_opt.py opt 2>>"$LOG" | tee -a "$LOG" ;;
  screen) $PY paper1-post-training/skills/s4_screen.py 2>>"$LOG" | tee -a "$LOG" ;;
  *) log "unknown stage"; exit 2 ;;
esac
rc=${PIPESTATUS[0]}
h=$(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health")
log "end $STAGE: rc=$rc health $h; $(( $(date +%s) - T0 )) s"
exit $rc
