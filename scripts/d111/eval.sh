#!/usr/bin/env bash
# Paper 1 D-111, workstation: evaluate the models of one served group through tunnel 18100 (joint + forced, R_name, greedy).
#   bash scripts/d111/eval.sh <pilot|base|std|hn>
# pilot: ACL-1 dev only (the registered gate). Others: ACL-1 dev, ACL-8 cal, then the sealed ACL-8 holdout (fresh,
# confirmatory) and the spent ACL-7 holdout / API-Bank test (descriptive only). Sealed rows go to <out>/sealed/ with their
# sha256 recorded at collection; they are analysed only after results/D111_freeze.json is committed.
set -euo pipefail
cd "$(dirname "$0")/../.."
G="$1"; OUT=results/pt_runs/d111
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer data/raw/qwen25_1p5b_tokenizer --forced)
case "$G" in
  pilot) "${EV[@]}" --items data/processed/pt/acl1/dev.jsonl --models d111_hn,pilot --tag d111p_dev; exit 0;;
  base) ALL="d111_base,g3,g3_inc"; NEWONLY="q_m3,q_m4";;
  std)  ALL="d111_std,g4,g4_inc"; NEWONLY="";;
  hn)   ALL="d111_hnf,g5,g5_inc,g5r0,g5r0_inc,g5s43,g5s43_inc"; NEWONLY="";;
  *) echo "unknown group $G"; exit 2;;
esac
M="$ALL${NEWONLY:+,$NEWONLY}"
"${EV[@]}" --items data/processed/pt/acl1/dev.jsonl --models "$M" --tag d111_dev
"${EV[@]}" --items data/processed/pt/acl8/cal.jsonl --models "$M" --tag d111c
"${EV[@]}" --items data/processed/pt/acl8/holdout.jsonl --models "$M" --tag d111h
if [[ "$G" == base ]]; then   # corrected model-specific GEPA prompt (D-109) on the base model: the prompt-optimisation baseline
  for pair in "acl8/cal:d111c_P2" "acl8/holdout:d111h_P2"; do
    "${EV[@]}" --items "data/processed/pt/${pair%%:*}.jsonl" --models d111_base --tag "${pair##*:}" --system-file paper1-post-training/acl/prompts/acl6/q_P2.txt
  done
fi
"${EV[@]}" --items data/processed/pt/acl7/holdout.jsonl --models "$ALL" --tag d111_a7
"${EV[@]}" --items data/processed/pt/d110/apibank_test.jsonl --models "$ALL" --tag d111_ab
