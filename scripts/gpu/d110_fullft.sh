#!/usr/bin/env bash
# Paper 1 D-110 Phase C (exploratory): one full fine-tuning run of Qwen2.5-1.5B-Instruct on gpu-node-1 (window job).
#   d110_fullft.sh <std|hn> [max_steps]      (max_steps: bounded memory / throughput smoke test; never an arm)
set -uo pipefail
ARM=$1; MS=${2:-}
R="$HOME/grpo-tool-calling"; cd "$R"
case $ARM in std) A=m3;; hn) A=m4;; *) echo "unknown arm $ARM"; exit 2;; esac
if [[ -n "$MS" ]]; then OUT="ckpt/d110/smoke_q_full_${A}"; rm -rf "$OUT"; EX=(--max-steps "$MS"); else OUT="ckpt/d110/q_full_${A}_s42"; EX=(); fi
[[ -z "$MS" && -e "$OUT/model/model.safetensors" ]] && { echo "refusing: $OUT already holds a model"; exit 3; }
mkdir -p ckpt/d110
LOG="runs/d110_fullft_q_${A}${MS:+_smoke}.log"
HF_HUB_OFFLINE=1 .venv-gpu/bin/python src/training/d110_fullft_train.py --train "data/processed/pt/acl1/inputs/sft_${ARM}.qwen.jsonl.gz" \
  --val-dir data/processed/pt/acl1/inputs/val_qwen --out "$OUT" "${EX[@]}" > "$LOG" 2>&1; rc=$?
tail -25 "$LOG"
exit $rc
