#!/usr/bin/env bash
# Paper 1 D-111: one routing-GRPO run on gpu-node-1 (window job; reports/D111_preregistration.md).
#   [SEED=43] d111_grpo.sh <out-name> <init: base|merged-dir> <reward: r0|r1|chosen> [steps|pilot]
# SEED (optional) = the replication seed (trainer --seed: LoRA initialisation, prompt order and sampling); default = config seed 42.
# reward "chosen" = the reward the registered dev gate wrote to window/d111_reward.txt (r1 or r1b); the step budget S is
# window/d111_steps.txt (same S for every registered arm). "pilot" = the bounded 30-step reward pilot (not an arm).
# Time guard: --max-minutes 70; a run that stops early is INCOMPLETE (link "inc", never "final").
set -uo pipefail
NAME=$1; INIT=$2; RW=$3; ST=${4:-}
R="$HOME/grpo-tool-calling"; cd "$R"; mkdir -p ckpt/d111 runs
[[ "$RW" == chosen ]] && RW=$(cat window/d111_reward.txt)
case "$RW" in r0|r1|r1b) ;; *) echo "bad reward '$RW'"; exit 2;; esac
if [[ "$ST" == pilot ]]; then S=30; MM=20; else S=${ST:-$(cat window/d111_steps.txt)}; MM=70; fi
[[ "$S" =~ ^[0-9]+$ ]] || { echo "bad steps '$S'"; exit 2; }
OUT="ckpt/d111/$NAME"
[[ -e "$OUT/run_summary.json" ]] && { echo "refusing: $OUT already holds a run"; exit 3; }
echo "d111 grpo $NAME init=$INIT reward=$RW steps=$S max_minutes=$MM seed=${SEED:-42}" | tee "runs/d111_$NAME.args"
PYTORCH_ALLOC_CONF=expandable_segments:True PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1 \
  .venv-gpu/bin/python paper1-post-training/train/grpo_routing.py --config "paper1-post-training/configs/d111_grpo_${RW}.yaml" \
  --init "$INIT" --pool data/processed/pt/acl1/inputs/grpo_pool_hn.qwen.jsonl --out "$OUT" --steps "$S" --max-minutes "$MM" ${SEED:+--seed "$SEED"} \
  > "runs/d111_$NAME.log" 2>&1; rc=$?
tail -3 "runs/d111_$NAME.log"
L=$(ls -d "$OUT"/step* 2>/dev/null | sort | tail -1)
if [[ -n "$L" ]]; then
  ln -sfn "$(basename "$L")" "$OUT/last"
  if [[ -e "$OUT/$(printf 'step%03d' "$S")/adapter_model.safetensors" ]]; then ln -sfn "$(printf 'step%03d' "$S")" "$OUT/final"; else ln -sfn "$(basename "$L")" "$OUT/inc"; fi
  sha256sum "$L/adapter_model.safetensors" | tee "runs/d111_$NAME.adapter_sha256"
fi
cp "$OUT/train_log.jsonl" "runs/d111_$NAME.train_log.jsonl" 2>/dev/null; cp "$OUT/run_summary.json" "runs/d111_$NAME.run_summary.json" 2>/dev/null
exit $rc
