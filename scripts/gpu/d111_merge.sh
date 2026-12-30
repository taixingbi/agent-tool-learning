#!/usr/bin/env bash
# Paper 1 D-111: merge the frozen D-107 Qwen seed-42 adapters (standard / hard-negative SFT) into bf16 start checkpoints for
# GRPO (the arm-D convention of PT-E). Window job; refuses if the outputs already exist.
set -uo pipefail
cd "$HOME/grpo-tool-calling"; mkdir -p ckpt/d111 runs
for p in "std q_m3_s42" "hn q_m4_s42"; do
  set -- $p; O="ckpt/d111/${1}_merged"
  [[ -e "$O/model.safetensors" ]] && { echo "exists: $O"; continue; }
  HF_HUB_OFFLINE=1 .venv-gpu/bin/python scripts/gpu/merge_lora.py --init base --adapter "ckpt/acl/$2/adapter" --out "$O" || exit 1
  cp "$O/merge_info.json" "runs/d111_merge_$1.json"
done
