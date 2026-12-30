#!/usr/bin/env bash
# Paper 1 D-113, workstation: evaluate one served family through tunnel 18100 (R_name, greedy, joint + forced).
#   bash scripts/d113/eval.sh <qwen|granite>
# Order: ACL-8 cal (calibration) -> sealed ACL-9 holdout (confirmatory) -> neutral-request lists (E3, exploratory) -> spent ACL-7 and
# API-Bank for the new arms only (descriptive; S0-S2 exist from D-110). Sealed rows are hashed at collection and analysed only after
# results/D113_freeze.json is committed.
set -euo pipefail
cd "$(dirname "$0")/../.."
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
OUT=results/pt_runs/d113; mkdir -p "$OUT"
case "$1" in
  qwen)    TOK=data/raw/qwen25_1p5b_tokenizer; ALL=d113_q,q_m3,q_m4,q_s3,q_s4,q_s5,q_m3s43,q_m4s43,q_s3s43,q_s4s43,q_s5s43; NEW=q_s3,q_s4,q_s5,q_s3s43,q_s4s43,q_s5s43;;
  granite) TOK=data/raw/granite31_2b_tokenizer; ALL=d113_g,g_m3,g_m4,g_s3,g_s4; NEW=g_s3,g_s4;;
  *) echo "unknown family $1"; exit 2;;
esac
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer "$TOK")
"${EV[@]}" --forced --items data/processed/pt/acl8/cal.jsonl --models "$ALL" --tag d113c
"${EV[@]}" --forced --items data/processed/pt/acl9/holdout.jsonl --models "$ALL" --tag d113h
"${EV[@]}" --items data/processed/pt/d113/neutral.jsonl --models "$ALL" --tag d113_neutral
"${EV[@]}" --forced --items data/processed/pt/acl7/holdout.jsonl --models "$NEW" --tag d113_a7
"${EV[@]}" --forced --items data/processed/pt/d110/apibank_test.jsonl --models "$NEW" --tag d113_ab
