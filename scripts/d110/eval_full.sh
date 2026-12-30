#!/usr/bin/env bash
# Paper 1 D-110 Phase C, workstation: evaluate one full-FT Qwen model (served name) on both sets (cal first; joint + forced).
set -euo pipefail
cd "$(dirname "$0")/../.."
M="$1"; OUT=results/pt_runs/d110
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer data/raw/qwen25_1p5b_tokenizer --forced)
"${EV[@]}" --items data/processed/pt/d110/apibank_cal.jsonl --models "$M" --tag d110a_cal
"${EV[@]}" --items data/processed/pt/acl7/cal.jsonl --models "$M" --tag d110i_cal
"${EV[@]}" --items data/processed/pt/d110/apibank_test.jsonl --models "$M" --tag d110a
"${EV[@]}" --items data/processed/pt/acl7/holdout.jsonl --models "$M" --tag d110i
