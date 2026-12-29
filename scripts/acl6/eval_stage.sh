#!/usr/bin/env bash
# ACL Tier 3 (D-109), workstation: evaluate one family at one stage through tunnel 18100.
#   bash scripts/acl6/eval_stage.sh <q|g> sel      # P0 + every validator-clean GEPA candidate + the two existing prompts (joint)
#   bash scripts/acl6/eval_stage.sh <q|g> cal      # frozen arms on the calibration partition (joint + forced)
#   bash scripts/acl6/eval_stage.sh <q|g> holdout  # ONE-TIME sealed holdout (joint + forced), only after the prompt freeze
set -euo pipefail
cd "$(dirname "$0")/../.."
F="$1"; ST="$2"; OUT=results/pt_runs/acl6
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
if [[ "$F" == q ]]; then BASE=t3_q; TOK=data/raw/qwen25_1p5b_tokenizer; else BASE=t3_g; TOK=data/raw/granite31_2b_tokenizer; fi
BASE="${BASE_OVERRIDE:-$BASE}"
EV=(.venv/bin/python -I paper1-post-training/eval/pt_eval.py --out-dir "$OUT" --cond R_name --tokenizer "$TOK")
PD=paper1-post-training/acl/prompts/acl6
case "$ST" in
  sel)
    "${EV[@]}" --items data/processed/pt/acl6/sel.jsonl --models "$BASE" --tag t3s_P0
    .venv-gepa/bin/python paper1-post-training/acl/acl6_select.py write-candidates "$F"
    for f in $(.venv/bin/python -I -c "import json,sys;d=json.load(open('$PD/candidates/${F}_index.json'));print(' '.join(c['name'] for c in d['candidates'] if not c.get('missing') and (c.get('baseline') or (c.get('violations')==[] and not c.get('is_seed_candidate')))))"); do
      "${EV[@]}" --items data/processed/pt/acl6/sel.jsonl --models "$BASE" --tag "t3s_$f" --system-file "$PD/candidates/$f.txt"
    done
    .venv-gepa/bin/python paper1-post-training/acl/acl6_select.py select "$F" ;;
  cal|holdout)
    if [[ "$ST" == cal ]]; then IT=data/processed/pt/acl6/cal.jsonl; T=t3c; else IT=data/processed/pt/acl6/holdout.jsonl; T=t3h
      .venv/bin/python -I paper1-post-training/acl/acl6_freeze.py verify-prompts; fi
    "${EV[@]}" --items "$IT" --models "$BASE" --tag "${T}_P0" --forced
    for A in P1 P2 P3 PN0 PN1; do
      [[ -f "$PD/${F}_$A.txt" ]] && "${EV[@]}" --items "$IT" --models "$BASE" --tag "${T}_$A" --forced --system-file "$PD/${F}_$A.txt"
    done
    "${EV[@]}" --items "$IT" --models "${F}_m3,${F}_m4,${F}_m3s43,${F}_m4s43" --tag "${T}_sft" --forced ;;
  *) exit 2 ;;
esac
