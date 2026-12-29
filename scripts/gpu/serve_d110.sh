#!/usr/bin/env bash
# Paper 1 D-110: serve a base model plus LoRA adapters on 127.0.0.1:8100 until the release flag appears (window job).
#   serve_d110.sh <served-name> <qwen|granite|olmo> [adapter-name=adapter-dir ...]
# Same safety model as serve_lora.sh (plan job inside p2_window.sh; the window trap restores the shared service).
# OLMo 2 has a 4,096-token context (max-model-len 4096); the longest D-110 prompt is about 2.6k tokens.
set -uo pipefail
R="$HOME/grpo-tool-calling"; W="$R/window"; NAME="$1"; FAM="$2"; shift 2
FLAG="$W/release_$NAME"; rm -f "$FLAG"
cd "$R"
case "$FAM" in
  qwen) MARGS=(--model Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --tokenizer-revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306); ML=8192;;
  granite) MARGS=(--model ibm-granite/granite-3.1-2b-instruct --revision bbc2aed595bd38bd770263dc3ab831db9794441d --tokenizer-revision bbc2aed595bd38bd770263dc3ab831db9794441d); ML=8192;;
  olmo) MARGS=(--model allenai/OLMo-2-1124-7B-Instruct --revision 470b1fba1ae01581f270116362ee4aa1b97f4c84 --tokenizer-revision 470b1fba1ae01581f270116362ee4aa1b97f4c84); ML=4096;;
  *) echo "unknown family $FAM"; exit 2;;
esac
OK=()
for kv in "$@"; do test -f "${kv#*=}/adapter_model.safetensors" && OK+=("$kv") || echo "skipping missing adapter ${kv}"; done
LARGS=()
if [[ ${#OK[@]} -gt 0 ]]; then
  sha256sum $(for kv in "${OK[@]}"; do echo "${kv#*=}/adapter_model.safetensors"; done) | tee "runs/serve_$NAME.adapters_sha256"
  LARGS=(--enable-lora --max-lora-rank 16 --max-loras 4 --max-cpu-loras 16 --lora-modules "${OK[@]}")
fi
HF_HUB_OFFLINE=1 .venv-gpu/bin/python -m vllm.entrypoints.openai.api_server "${MARGS[@]}" "${LARGS[@]}" --served-model-name "$NAME" \
  --host 127.0.0.1 --port 8100 --dtype bfloat16 --max-model-len "$ML" --gpu-memory-utilization 0.88 \
  --seed 42 --generation-config vllm --enable-prefix-caching --disable-uvicorn-access-log &
SRV=$!
echo "server pid $SRV"
trap 'kill -TERM $SRV 2>/dev/null; wait $SRV 2>/dev/null' EXIT
until [[ -f "$FLAG" ]]; do
  kill -0 "$SRV" 2>/dev/null || { echo "server exited early"; exit 1; }
  sleep 5
done
echo "release flag seen; stopping server"
curl -s -m5 127.0.0.1:8100/metrics > "runs/serve_$NAME.metrics.txt" || true
exit 0
