#!/usr/bin/env bash
# S3 (D-100): inference-only run of the six frozen S2 prompts on the SHARED Qwen2.5-7B service on gpu-node-1.
# No downtime, no reload, no gpu-node-2, no Bedrock. Bounded concurrency (8 workers; <= 8 requests in flight).
# Registered in reports/S3_model_capability_preregistration.md (order, stopping rules); hashed in results/S3_freeze.json.
#   bash scripts/s3_run.sh            (from the repo root)
set -uo pipefail
cd "$(dirname "$0")/.."
HOST=gpu-node-1; PORT=18000; EP="http://127.0.0.1:$PORT"; OUT=results/pt_runs/s3; M=Qwen/Qwen2.5-7B-Instruct
W=8; CAP_S=$((150 * 60)); PY=".venv/bin/python -I"
mkdir -p "$OUT/sealed"; LOG="$OUT/run.log"; META="$OUT/run_meta.jsonl"; MON="$OUT/service_monitor.tsv"
log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
T0=$(date +%s)

ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L $PORT:127.0.0.1:8000 "$HOST" &
TUN=$!
trap 'kill $MONP $TUN 2>/dev/null' EXIT
sleep 4

metric() {   # name -> summed value over label sets
  curl -s -m10 "$EP/metrics" | awk -v n="$1" 'index($1, n"{") == 1 || $1 == n {s+=$NF} END {printf "%.0f", s}'
}
health() { curl -s -m10 -o /dev/null -w '%{http_code}' "$EP/health"; }

# background monitor: shared-service load every 15 s
( echo -e "utc\trunning\twaiting\tkv_cache_usage" > "$MON"
  while true; do
    m=$(curl -s -m10 "$EP/metrics")
    r=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_running/ {s+=$NF} END {print s}')
    q=$(echo "$m" | awk '$1 ~ /^vllm:num_requests_waiting/ {s+=$NF} END {print s}')
    k=$(echo "$m" | awk '$1 ~ /^vllm:kv_cache_usage_perc/ {s+=$NF} END {print s}')
    echo -e "$(date -u +%FT%TZ)\t$r\t$q\t$k" >> "$MON"; sleep 15
  done ) &
MONP=$!

[ "$(health)" = 200 ] || { log "STOP: health != 200 before start"; exit 1; }
curl -s -m10 "$EP/v1/models" | grep -q "\"$M\"" || { log "STOP: $M not listed"; exit 1; }
log "start: health 200, $M listed"

cell() {   # tag items forced(0/1) [system file]
  local tag=$1 items=$2 forced=$3 sys=${4:-}
  local el=$(( $(date +%s) - T0 ))
  [ $el -lt $CAP_S ] || { log "STOP: time cap reached before $tag (remaining cells not run)"; exit 2; }
  # wait (max 10 min) while other users have queued requests
  for _ in $(seq 40); do [ "$(metric vllm:num_requests_waiting)" = 0 ] && break; log "other load queued; waiting"; sleep 15; done
  local h; h=$(health); [ "$h" = 200 ] || { sleep 20; h=$(health); }
  [ "$h" = 200 ] || { log "STOP: health $h before $tag"; exit 3; }
  local ok0 q0 h0 s0; ok0=$(metric vllm:request_success_total); q0=$(metric vllm:prefix_cache_queries_total); h0=$(metric vllm:prefix_cache_hits_total)
  s0=$(date -u +%FT%TZ)
  local args=(--endpoint "$EP" --out-dir "$OUT" --cond R_name --items "$items" --models "$M" --tag "$tag" --workers $W)
  [ "$forced" = 1 ] && args+=(--forced)
  [ -n "$sys" ] && args+=(--system-file "$sys")
  log "cell $tag: ${args[*]}"
  local res; res=$($PY paper1-post-training/eval/pt_eval.py "${args[@]}" 2>>"$LOG" | tail -1); rc=$?
  local ok1 q1 h1; ok1=$(metric vllm:request_success_total); q1=$(metric vllm:prefix_cache_queries_total); h1=$(metric vllm:prefix_cache_hits_total)
  log "cell $tag rc=$rc $res"
  local f; f=$(ls "$OUT"/sealed/"$tag".*.eval.jsonl "$OUT"/"$tag".*.s1_val.jsonl 2>/dev/null | head -1)
  local n sk; n=$(wc -l < "$f" | tr -d ' '); sk=$(grep -c '"outcome": "skipped"' "$f")
  echo "{\"cell\": \"$tag\", \"file\": \"$f\", \"rows\": $n, \"skipped\": $sk, \"start_utc\": \"$s0\", \"end_utc\": \"$(date -u +%FT%TZ)\", \"pt_eval\": ${res:-null}, \"rc\": $rc, \"server_success_delta\": $((ok1 - ok0)), \"our_requests\": $(( n * (forced + 1) )), \"prefix_cache_queries_delta\": $((q1 - q0)), \"prefix_cache_hits_delta\": $((h1 - h0)), \"workers\": $W}" >> "$META"
  [ $rc = 0 ] || { log "STOP: pt_eval rc=$rc in $tag"; exit 4; }
  [ $(( sk * 100 )) -le "$n" ] || { log "STOP: skipped $sk / $n > 1% in $tag"; exit 5; }
}

U=data/processed/pt/s1/items/utrb_L0.jsonl; V=data/processed/pt/s2/V2g.jsonl; P=paper1-post-training/skills/prompts
# UTRB-v1 cells (joint + forced), registered order: primary pair first
cell s3P0 $U 1
cell s3P4 $U 1 $P/P4.txt
cell s3P2 $U 1 $P/P2.txt
cell s3P3 $U 1 $P/P3.txt
cell s3P1 $U 1 $P/P1.txt
cell s3P4flat $U 1 $P/P4flat.txt
# V2g cells (request A only): matched-call-rate thresholds fitted on authorized development data
cell s3P0g $V 0
cell s3P4g $V 0 $P/P4.txt
cell s3P2g $V 0 $P/P2.txt
cell s3P3g $V 0 $P/P3.txt
cell s3P4flatg $V 0 $P/P4flat.txt
# concurrency-1 latency / token probe
[ $(( $(date +%s) - T0 )) -lt $CAP_S ] || { log "STOP: time cap reached before the latency probe"; exit 2; }
log "latency probe"
$PY paper1-post-training/skills/s3_latency.py --endpoint "$EP" --model "$M" --out "$OUT/latency_probe.jsonl" 2>>"$LOG" | tee -a "$LOG"
[ "$(health)" = 200 ] && log "end: health 200; total $(( $(date +%s) - T0 )) s" || log "end: health NOT 200"
