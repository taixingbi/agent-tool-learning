#!/usr/bin/env bash
# Paper 1 D-110 Phase B: one registered LoRA SFT run of OLMo 2 7B Instruct on gpu-node-1 (inference-window job).
#   d110_train.sh <std|hn> <seed> [max_steps]
# Config: paper1-post-training/configs/d110_sft_olmo.yaml (the D-107 recipe). Final adapter = <out>/adapter (step 250).
# Registered memory fallback: on CUDA OOM rerun once with --batch 1 (1 x 16, same effective batch). An optional third
# argument runs a bounded smoke test (writes to ckpt/d110/smoke_*; never used as an arm).
set -uo pipefail
ARM=$1; SEED=$2; MS=${3:-}
R="$HOME/grpo-tool-calling"; cd "$R"
MA=(--model allenai/OLMo-2-1124-7B-Instruct --revision 470b1fba1ae01581f270116362ee4aa1b97f4c84 --eot "<|endoftext|>")
case $ARM in std) A=m3;; hn) A=m4;; *) echo "unknown arm $ARM"; exit 2;; esac
if [[ -n "$MS" ]]; then OUT="ckpt/d110/smoke_o_${A}_s${SEED}"; rm -rf "$OUT"; EXTRA=(--max-steps "$MS"); else OUT="ckpt/d110/o_${A}_s${SEED}"; EXTRA=(); fi
[[ -z "$MS" && -e "$OUT/adapter/adapter_model.safetensors" ]] && { echo "refusing: $OUT already holds a trained adapter"; exit 3; }
mkdir -p ckpt/d110
T1="runs/d110_train_o_${A}_s${SEED}${MS:+_smoke}.try1.log"
CMD=(.venv-gpu/bin/python src/training/sft_train.py --config paper1-post-training/configs/d110_sft_olmo.yaml
     --train "data/processed/pt/d110/inputs/sft_${ARM}.olmo.jsonl.gz" --val-dir data/processed/pt/d110/inputs/val_olmo
     --out "$OUT" --no-merge --seed "$SEED" "${MA[@]}" "${EXTRA[@]}")
echo "run: ${CMD[*]}"
HF_HUB_OFFLINE=1 "${CMD[@]}" > "$T1" 2>&1; rc=$?
tail -30 "$T1"
# Amendment A1 (D-110): sft_train.py's post-training reload check loads a SECOND copy of the base model on the GPU; for a
# 7B model that check runs out of memory after training has finished and the adapter has been saved. Such a run is
# accepted (the adapter is the registered arm; its integrity is checked by sha256 and by serving it); the memory
# fallback applies only to an out-of-memory error DURING training (no train_runtime line, no saved adapter).
if [[ $rc != 0 && -z "$MS" && -e "$OUT/adapter/adapter_model.safetensors" ]] && grep -q "train_runtime" "$T1" && grep -qE "OutOfMemoryError|CUDA out of memory" "$T1"; then
  echo "post-training reload check ran out of memory; training completed and the adapter is saved (amendment A1)"
  sha256sum "$OUT/adapter/adapter_model.safetensors" | tee "$OUT/adapter.sha256"
  exit 0
fi
if [[ $rc != 0 && -n "$MS" ]] && grep -q "train_runtime" "$T1"; then
  echo "smoke: training steps completed (post-training check status rc=$rc)"; rm -rf "$OUT/adapter" "$OUT/merged"; exit 0
fi
if [[ $rc != 0 ]] && grep -qE "OutOfMemoryError|CUDA out of memory" "$T1"; then
  echo "CUDA OOM: registered fallback --batch 1 (1 x 16)"; rm -rf "$OUT"
  HF_HUB_OFFLINE=1 "${CMD[@]}" --batch 1 > "${T1%.try1.log}.try2.log" 2>&1; rc=$?; tail -30 "${T1%.try1.log}.try2.log"
fi
[[ -n "$MS" ]] && rm -rf "$OUT/adapter" "$OUT/merged" 2>/dev/null
exit $rc
