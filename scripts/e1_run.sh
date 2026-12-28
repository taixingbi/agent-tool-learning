#!/usr/bin/env bash
# E1 (D-104): one-time confirm3 evaluation. Shared 7B arms (no downtime) and one 1.5B maintenance window (<= 60 min).
#   bash scripts/e1_run.sh 7b       the five 7B arms on the shared service (<= 8 requests in flight; 15-s service monitor)
#   bash scripts/e1_run.sh window   the 1.5B arms in one gpu-node-1 window (p3_window_local.sh; watchdog 55 min; the
#                                   node-side EXIT trap and watchdog restore the original 7B service)
set -uo pipefail
cd "$(dirname "$0")/.."
STAGE=$1; HOST=gpu-node-1; OUT=results/pt_runs/e1; mkdir -p "$OUT"; LOG="$OUT/run.log"; MON="$OUT/service_monitor.tsv"
log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
case $STAGE in
  7b)
    PORT=18000; EP="http://127.0.0.1:$PORT"
    ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L $PORT:127.0.0.1:8000 "$HOST" &
    TUN=$!; sleep 4
    ( [ -f "$MON" ] || echo -e "utc\tstage\trunning\twaiting\tkv_cache_usage\trequest_success_total\tgpu_util_pct\tgpu_mem_mib" > "$MON"
      n=0
      while true; do
        m=$(curl -s -m10 "$EP/metrics")
        r=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_running/ {s+=$NF} END {print s}')
        q=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_waiting/ {s+=$NF} END {print s}')
        k=$(echo "$m" | awk '$1 ~ /^vllm:kv_cache_usage_perc/ {s+=$NF} END {print s}')
        ok=$(echo "$m" | awk '$1 ~ /^vllm:request_success_total\{/ {s+=$NF} END {printf "%d", s}')
        g=$'\t'; [ $((n % 4)) = 0 ] && g=$(ssh -o ConnectTimeout=10 "$HOST" "nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits" 2>/dev/null | tr -d ' ' | tr ',' '\t')
        echo -e "$(date -u +%FT%TZ)\t7b\t$r\t$q\t$k\t$ok\t$g" >> "$MON"; n=$((n + 1)); sleep 15
      done ) &
    MONP=$!
    trap 'kill $MONP $TUN 2>/dev/null' EXIT
    h=$(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health"); [ "$h" = 200 ] || { log "STOP: health $h"; exit 1; }
    log "start 7b: health 200"
    for A in 7B_P0 7B_P3T 7B_Q2 7B_QC2 7B_GEPAN; do
      PT_S1_CONFIRM3_APPROVED=1 .venv/bin/python -I paper1-post-training/skills/e1_eval.py --arm $A 2>>"$LOG" | tee -a "$LOG"
      rc=${PIPESTATUS[0]}; [ $rc = 0 ] || { log "arm $A rc=$rc; stopping"; exit $rc; }
    done
    log "end 7b: health $(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health")"
    ;;
  window)
    log "start window e1_w1"
    OUT_ROOT=$OUT MODELS="n7sft n7grpo" RUNPREFIX=e1 bash scripts/p3_window_local.sh e1_w1 scripts/gpu/plans/e1_w1.plan 55 scripts/gpu/plans/e1_w1_jobs.txt
    rc=$?; log "end window rc=$rc"; exit $rc
    ;;
  window2)   # second attempt after the e1_w1 OOM abort (prereg section 11); requires the user's approval of a second window
    log "start window e1_w2"
    OUT_ROOT=$OUT MODELS="n7sft n7grpo" RUNPREFIX=e1w2 bash scripts/p3_window_local.sh e1_w2 scripts/gpu/plans/e1_w2.plan 55 scripts/gpu/plans/e1_w2_jobs.txt
    rc=$?; log "end window2 rc=$rc"; exit $rc
    ;;
  *) log "unknown stage"; exit 2 ;;
esac
