#!/usr/bin/env bash
# Paper 1 D-110, workstation: evaluate one family on both new sets through tunnel 18100 (calibration splits first, then the
# ONE-TIME sealed test splits; joint + forced). Requires results/D110_freeze.json committed (checked).
#   bash scripts/d110/eval.sh <q|g|o>
set -euo pipefail
cd "$(dirname "$0")/../.."
F="$1"; OUT=results/pt_runs/d110
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
git ls-files --error-unmatch results/D110_freeze.json >/dev/null && git diff --quiet HEAD -- results/D110_freeze.json || { echo "freeze not committed"; exit 1; }
case "$F" in
  q) B=t4_q; TOK=data/raw/qwen25_1p5b_tokenizer; M="t4_q,q_m3,q_m4,q_m3s43,q_m4s43";;
  g) B=t4_g; TOK=data/raw/granite31_2b_tokenizer; M="t4_g,g_m3,g_m4,g_m3s43,g_m4s43";;
  o) B=t4_o; TOK=data/raw/olmo2_7b_tokenizer; M="t4_o,o_m3,o_m4";;
esac
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer "$TOK" --forced)
for pair in "apibank_cal:d110a_cal" "acl7/cal:d110i_cal" "apibank_test:d110a" "acl7/holdout:d110i"; do
  f="${pair%%:*}"; tag="${pair##*:}"
  case "$f" in apibank_*) IT="data/processed/pt/d110/$f.jsonl";; *) IT="data/processed/pt/$f.jsonl";; esac
  "${EV[@]}" --items "$IT" --models "$M" --tag "$tag"
  if [[ "$F" == q ]]; then "${EV[@]}" --items "$IT" --models "$B" --tag "${tag}_P2" --system-file paper1-post-training/acl/prompts/acl6/q_P2.txt; fi
done
