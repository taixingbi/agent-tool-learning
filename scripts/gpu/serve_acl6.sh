#!/usr/bin/env bash
# Paper 1 ACL Tier 3 (D-109): serve a target router on 127.0.0.1:8100 (with the frozen D-107 LoRA adapters) and, optionally,
# THIS project's own reflection model on 127.0.0.1:8101 (Qwen2.5-7B-Instruct, the cached snapshot of the shared service's
# model, vLLM on-the-fly FP8 weight quantization so that it fits beside the 2B target; loopback only), until the release flag.
#   serve_acl6.sh <served-names> <qwen|granite> <with-reflector 0|1> [adapter-name=adapter-dir ...]
# <served-names>: comma-separated; the first is the release-flag name. vLLM 0.17 accounts memory per instance:
# reflector 0.45 + target 0.36 of the 24 GB card, max-num-seqs 16 / 64 (amendment A1: 0.50 + 0.40 ran out of memory at start-up;
# CUDA-graph and LoRA warm-up exceed the nominal shares); target 0.85 without the reflector. The target starts after the reflector.
# Both servers are this script's children; only they are signalled. Same safety model as serve_lora.sh (plan job inside
# p2_window.sh; the window trap restores the shared service).
set -uo pipefail
R="$HOME/grpo-tool-calling"; W="$R/window"; NAMES="$1"; FAM="$2"; REFL="$3"; shift 3
NAME="${NAMES%%,*}"; FLAG="$W/release_$NAME"; rm -f "$FLAG"
cd "$R"
if [[ "$FAM" == qwen ]]; then
  MARGS=(--model Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --tokenizer-revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306)
else
  MARGS=(--model ibm-granite/granite-3.1-2b-instruct --revision bbc2aed595bd38bd770263dc3ab831db9794441d --tokenizer-revision bbc2aed595bd38bd770263dc3ab831db9794441d)
fi
OK=()
for kv in "$@"; do test -f "${kv#*=}/adapter_model.safetensors" && OK+=("$kv") || echo "skipping missing adapter ${kv}"; done
LARGS=()
if [[ ${#OK[@]} -gt 0 ]]; then
  sha256sum $(for kv in "${OK[@]}"; do echo "${kv#*=}/adapter_model.safetensors"; done) | tee "runs/serve_$NAME.adapters_sha256"
  LARGS=(--enable-lora --max-lora-rank 16 --max-loras 4 --max-cpu-loras 16 --lora-modules "${OK[@]}")
fi
P1=""; P2=""
trap 'kill -TERM $P1 $P2 2>/dev/null; wait $P1 $P2 2>/dev/null' EXIT
TU=0.85; TS=()
if [[ "$REFL" == 1 ]]; then
  TU=0.36; TS=(--max-num-seqs 64)
  .venv-gpu/bin/python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen2.5-7B-Instruct --revision a09a35458c702b33eeacc393d103063234e8bc28 \
    --tokenizer-revision a09a35458c702b33eeacc393d103063234e8bc28 --served-model-name reflector --host 127.0.0.1 --port 8101 \
    --dtype float16 --quantization fp8 --max-model-len 8192 --gpu-memory-utilization 0.45 --max-num-seqs 16 --seed 42 --generation-config vllm \
    --enable-prefix-caching --disable-uvicorn-access-log &
  P1=$!
  echo "reflector pid $P1"
  for _ in $(seq 1 120); do
    curl -s -m3 127.0.0.1:8101/v1/models >/dev/null 2>&1 && break
    kill -0 "$P1" 2>/dev/null || { echo "reflector exited early"; exit 1; }
    sleep 5
  done
  if ! curl -s -m3 127.0.0.1:8101/v1/models >/dev/null 2>&1; then
    # not fatal: the target is served alone and GEPA for this family is recorded as not run (no fp16 fallback fits)
    echo "reflector not up; serving the target alone"; kill -TERM $P1 2>/dev/null; wait $P1 2>/dev/null; P1=""; TU=0.85; TS=()
    touch "$W/no_reflector_$NAME"
  fi
fi
.venv-gpu/bin/python -m vllm.entrypoints.openai.api_server "${MARGS[@]}" "${LARGS[@]}" --served-model-name ${NAMES//,/ } \
  --host 127.0.0.1 --port 8100 --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization "$TU" "${TS[@]}" \
  --seed 42 --generation-config vllm --enable-prefix-caching --disable-uvicorn-access-log &
P2=$!
echo "target pid $P2 (util $TU)"
until [[ -f "$FLAG" ]]; do
  if [[ -n "$P1" ]] && ! kill -0 "$P1" 2>/dev/null; then echo "reflector exited (target keeps serving)"; P1=""; touch "$W/no_reflector_$NAME"; fi
  kill -0 "$P2" 2>/dev/null || { echo "target server exited early"; exit 1; }
  sleep 5
done
echo "release flag seen; stopping servers"
curl -s -m5 127.0.0.1:8100/metrics > "runs/serve_$NAME.metrics.txt" || true
[[ -n "$P1" ]] && { curl -s -m5 127.0.0.1:8101/metrics > "runs/serve_${NAME}_reflector.metrics.txt" || true; }
nvidia-smi --query-gpu=memory.used --format=csv,noheader > "runs/serve_${NAME}.gpu_mem.txt" 2>/dev/null || true
exit 0
