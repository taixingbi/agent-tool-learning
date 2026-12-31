#!/usr/bin/env bash
# Paper 1 D-114, workstation: the D-113 evaluation protocol (scripts/d113/eval.sh, same order, prompts, decoding) for the Granite seed-43
# adapters. The base and seed-42 rows are those of D-113. First: seed-42 S4 again on development data, to check that serving has not drifted.
set -euo pipefail
cd "$(dirname "$0")/../.."
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
OUT=results/pt_runs/d114; mkdir -p "$OUT/drift"
ALL=g_m3s43,g_m4s43,g_s3s43,g_s4s43; NEW=g_s3s43,g_s4s43
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --cond R_name --tokenizer data/raw/granite31_2b_tokenizer)
"${EV[@]}" --out-dir "$OUT/drift" --forced --items data/processed/pt/acl8/cal.jsonl --models g_s4 --tag d113c
EV+=(--out-dir "$OUT")
"${EV[@]}" --forced --items data/processed/pt/acl8/cal.jsonl --models "$ALL" --tag d113c
"${EV[@]}" --forced --items data/processed/pt/acl9/holdout.jsonl --models "$ALL" --tag d113h
"${EV[@]}" --items data/processed/pt/d113/neutral.jsonl --models "$ALL" --tag d113_neutral
"${EV[@]}" --forced --items data/processed/pt/acl7/holdout.jsonl --models "$NEW" --tag d113_a7
"${EV[@]}" --forced --items data/processed/pt/d110/apibank_test.jsonl --models "$NEW" --tag d113_ab
