#!/usr/bin/env bash
# Paper 1 D-113: one registered LoRA SFT run on gpu-node-1 (reports/D113_preregistration.md).
#   d113_train.sh <qwen|granite> <s3|s4|s5> <seed> [pilot]
# The frozen D-107 configs (acl1_sft_<model>.yaml: r16 / alpha 32, lr 1e-4 cosine, 2 x 8 = 16 effective, 250 steps = 1 epoch), the D-107
# trainer and validation file. The step-250 adapter is the arm; there is no checkpoint selection. "pilot" = 5 steps, not an arm.
# Registered memory fallback, as in D-107: on CUDA OOM rerun once with --batch 1 (1 x 16).
set -uo pipefail
M=$1; ARM=$2; SEED=$3; PILOT=${4:-}
R="$HOME/grpo-tool-calling"; cd "$R"
if [[ $M == granite ]]; then
  MA=(--model ibm-granite/granite-3.1-2b-instruct --revision bbc2aed595bd38bd770263dc3ab831db9794441d --eot "<|end_of_text|>"); P=g
elif [[ $M == qwen ]]; then
  MA=(--model Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --eot "<|im_end|>"); P=q
else echo "unknown model $M"; exit 2; fi
[[ $ARM == s3 || $ARM == s4 || $ARM == s5 ]] || { echo "unknown arm $ARM"; exit 2; }
OUT="ckpt/d113/${P}_${ARM}_s${SEED}${PILOT:+_pilot}"; T1="runs/d113_train_${P}_${ARM}_s${SEED}${PILOT:+_pilot}.log"
[[ -e "$OUT/adapter/adapter_model.safetensors" ]] && { echo "refusing: $OUT already holds a trained adapter"; exit 3; }
mkdir -p ckpt/d113
CMD=(.venv-gpu/bin/python src/training/sft_train.py --config "paper1-post-training/configs/acl1_sft_${M}.yaml"
     --train "data/processed/pt/d113/inputs/sft_${ARM}.${M}.jsonl.gz" --val-dir "data/processed/pt/acl1/inputs/val_${M}"
     --out "$OUT" --no-merge --seed "$SEED" "${MA[@]}" ${PILOT:+--max-steps 5 --eval-steps 5})
echo "run: ${CMD[*]}"
"${CMD[@]}" > "$T1" 2>&1; rc=$?
tail -5 "$T1"
if [[ $rc != 0 ]] && grep -qE "OutOfMemoryError|CUDA out of memory" "$T1"; then
  echo "CUDA OOM: registered fallback --batch 1 (1 x 16)"; rm -rf "$OUT"
  "${CMD[@]}" --batch 1; rc=$?
fi
exit $rc
