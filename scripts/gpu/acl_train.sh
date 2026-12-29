#!/usr/bin/env bash
# Paper 1 ACL-2 (D-107, amendment A1): one registered LoRA SFT run on gpu-node-1.
#   acl_train.sh <granite|qwen> <std|hn> <seed>
# std = arm M3 (train_std, random distractors); hn = arm M4 (train_hn, hard negatives).
# Config: the frozen acl1_sft_<model>.yaml (r16 / alpha 32, lr 1e-4 cosine, 2 x 8 = 16 effective, 250 steps).
# The final adapter (<out>/adapter, step 250) is the arm. There is no checkpoint selection.
# Registered memory fallback (preregistration §2): if the run fails with a CUDA OOM, rerun once with
# --batch 1 (1 x 16, the same effective batch). Any other failure is returned unchanged.
set -uo pipefail
M=$1; ARM=$2; SEED=$3
R="$HOME/grpo-tool-calling"; cd "$R"
if [[ $M == granite ]]; then
  MA=(--model ibm-granite/granite-3.1-2b-instruct --revision bbc2aed595bd38bd770263dc3ab831db9794441d --eot "<|end_of_text|>"); P=g
elif [[ $M == qwen ]]; then
  MA=(--model Qwen/Qwen2.5-1.5B-Instruct --revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 --eot "<|im_end|>"); P=q
else echo "unknown model $M"; exit 2; fi
case $ARM in std) A=m3;; hn) A=m4;; *) echo "unknown arm $ARM"; exit 2;; esac
OUT="ckpt/acl/${P}_${A}_s${SEED}"; T1="runs/acl_train_${P}_${A}_s${SEED}.try1.log"
[[ -e "$OUT/adapter/adapter_model.safetensors" ]] && { echo "refusing: $OUT already holds a trained adapter"; exit 3; }
CMD=(.venv-gpu/bin/python src/training/sft_train.py --config "paper1-post-training/configs/acl1_sft_${M}.yaml"
     --train "data/processed/pt/acl1/inputs/sft_${ARM}.${M}.jsonl.gz" --val-dir "data/processed/pt/acl1/inputs/val_${M}"
     --out "$OUT" --no-merge --seed "$SEED" "${MA[@]}")
echo "run: ${CMD[*]}"
"${CMD[@]}" > "$T1" 2>&1; rc=$?
tail -40 "$T1"
if [[ $rc != 0 ]] && grep -qE "OutOfMemoryError|CUDA out of memory" "$T1"; then
  echo "CUDA OOM: registered fallback --batch 1 (1 x 16)"; rm -rf "$OUT"
  "${CMD[@]}" --batch 1; rc=$?
fi
exit $rc
