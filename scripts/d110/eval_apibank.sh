#!/usr/bin/env bash
# Paper 1 D-110 amendment A3: re-evaluate the REBUILT API-Bank test split (unique item ids) once, for one family.
#   bash scripts/d110/eval_apibank.sh <q|g|o>
set -euo pipefail
cd "$(dirname "$0")/../.."
F="$1"; OUT=results/pt_runs/d110
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
git ls-files --error-unmatch results/D110_freeze.json >/dev/null && git diff --quiet HEAD -- results/D110_freeze.json data/manifests/derived/pt_d110_apibank.json || { echo "freeze not committed"; exit 1; }
case "$F" in
  q) B=t6_q; TOK=data/raw/qwen25_1p5b_tokenizer; M="t6_q,q_m3,q_m4,q_m3s43,q_m4s43";;
  g) B=t6_g; TOK=data/raw/granite31_2b_tokenizer; M="t6_g,g_m3,g_m4,g_m3s43,g_m4s43";;
  o) B=t6_o; TOK=data/raw/olmo2_7b_tokenizer; M="t6_o,o_m3,o_m4";;
esac
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer "$TOK" --forced)
"${EV[@]}" --items data/processed/pt/d110/apibank_test.jsonl --models "$M" --tag d110a
[[ "$F" == q ]] && "${EV[@]}" --items data/processed/pt/d110/apibank_test.jsonl --models "$B" --tag d110a_P2 --system-file paper1-post-training/acl/prompts/acl6/q_P2.txt
exit 0
