#!/usr/bin/env bash
# E2 (D-103): GEPA stages on the SHARED Qwen2.5-7B service on gpu-node-1 (inference only; no downtime, reload or restart;
# no gpu-node-2; no paid API). The 7B is both the target and the GEPA reflection model. Isolated env: .venv-gepa.
#   bash scripts/e2_run.sh gepa5000     registered stage 1 (max 5,000 metric calls)
#   bash scripts/e2_run.sh gepa9500     registered extension (only if the preregistered rule fires; same run_dir, resumed)
#   bash scripts/e2_run.sh post         deployability check (V2g-H), development rows for GEPA-Cal, clean control QC2
#   bash scripts/e2_run.sh screen       frozen UTRB-v1 screening of the new arms + latency probe (after the prompt freeze is pushed)
set -uo pipefail
cd "$(dirname "$0")/.."
STAGE=$1; HOST=gpu-node-1; PORT=18000; EP="http://127.0.0.1:$PORT"; OUT=results/pt_runs/e2; PY=".venv-gepa/bin/python -I"
mkdir -p "$OUT"; LOG="$OUT/run.log"; MON="$OUT/service_monitor.tsv"
log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L $PORT:127.0.0.1:8000 "$HOST" &
TUN=$!
sleep 4
( [ -f "$MON" ] || echo -e "utc\tstage\trunning\twaiting\tkv_cache_usage\trequest_success_total\tprompt_tokens_total\tgpu_util_pct\tgpu_mem_mib" > "$MON"
  n=0
  while true; do
    m=$(curl -s -m10 "$EP/metrics")
    r=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_running/ {s+=$NF} END {print s}')
    q=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_waiting/ {s+=$NF} END {print s}')
    k=$(echo "$m" | awk '$1 ~ /^vllm:kv_cache_usage_perc/ {s+=$NF} END {print s}')
    ok=$(echo "$m" | awk '$1 ~ /^vllm:request_success_total\{/ {s+=$NF} END {printf "%d", s}')
    pt=$(echo "$m" | awk '$1 ~ /^vllm:prompt_tokens_total\{/ {s+=$NF} END {printf "%d", s}')
    g=$'\t'; [ $((n % 4)) = 0 ] && g=$(ssh -o ConnectTimeout=10 "$HOST" "nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits" 2>/dev/null | tr -d ' ' | tr ',' '\t')
    echo -e "$(date -u +%FT%TZ)\t$STAGE\t$r\t$q\t$k\t$ok\t$pt\t$g" >> "$MON"; n=$((n + 1)); sleep 15
  done ) &
MONP=$!
trap 'kill $MONP $TUN 2>/dev/null' EXIT
h=$(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health"); [ "$h" = 200 ] || { log "STOP: health $h before $STAGE"; exit 1; }
log "start $STAGE: health 200"
T0=$(date +%s)
case $STAGE in
  gepa5000) $PY paper1-post-training/skills/e2_gepa.py run 5000 2>>"$LOG" | tee -a "$LOG" ;;
  gepa9500) $PY paper1-post-training/skills/e2_gepa.py run 9500 2>>"$LOG" | tee -a "$LOG" ;;
  post)     $PY paper1-post-training/skills/e2_post.py 2>>"$LOG" | tee -a "$LOG" ;;
  screen)   $PY paper1-post-training/skills/e2_screen.py 2>>"$LOG" | tee -a "$LOG" ;;
  *) log "unknown stage"; exit 2 ;;
esac
rc=${PIPESTATUS[0]}
h=$(curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health")
log "end $STAGE: rc=$rc health $h; $(( $(date +%s) - T0 )) s"
exit $rc
