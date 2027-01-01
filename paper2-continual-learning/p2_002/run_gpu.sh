#!/bin/sh
# All model stages of P2-002 in order of value. Every step resumes; no step starts after the clock time in $1 (HHMM). Usage: run_gpu.sh 1500
set -e
cd "$(dirname "$0")/../.."
S=paper2-continual-learning/p2_002; M=".venv-p2/bin/python $S/stages.py"; B7=qwen7b-4bit; BIG=mistral24b-4bit
go() { [ "$(date +%H%M)" -lt "$STOP" ] || { echo "TIME LIMIT before: $*"; exit 0; }; echo "== $(date +%H:%M:%S) $*"; "$@"; }
STOP=${1:-2359}
go $M check --by $B7 --steps qwen1.5b_first --q all
go $M retry --agent qwen1.5b --arms H0,H1,H2,H3,H4
go $M retry --agent qwen1.5b --arms H4o,H4c,H5
go sh $S/observe2.sh qwen1.5b_retry
go $M check --by $B7 --steps qwen1.5b_retry --q all --arms H2,H3,H4 --only qwen1.5b
go $M first --agent $B7
go sh $S/observe2.sh ${B7}_first
go $M solve --by $BIG --only qwen1.5b
go sh $S/observe2.sh ${BIG}_first
go $M check --by $BIG --steps qwen1.5b_retry --q all --arms H2,H3,H4 --only qwen1.5b
P1=data/processed/p2; ID=data/processed/p2_002/p2001_ids.json                 # stored P2-001 corrections, in-house
go .venv-p2/bin/python $S/stored.py ids
go $M check --by $BIG --steps qwen1.5b_recover --base $P1 --only $ID --arms B1,B2,B3n,B3
go $M solve --by $BIG --base $P1 --only $ID
W=data/processed/p2_002/p2001; mkdir -p $W; for f in public hidden; do ln -sf ../../p2/items_$f.jsonl $W/items_$f.jsonl; done   # these calls run against P2-001's items
cp data/processed/p2_002/${BIG}_p2001.jsonl $W/
go env P2_DATA=$W sh $S/observe2.sh ${BIG}_p2001
go .venv-p2/bin/python $S/detect.py ids qwen1.5b
go $M solve --by $BIG --only data/processed/p2_002/unflagged_ids.json
go sh $S/observe2.sh ${BIG}_first
echo PART 1 DONE
go $M first --agent granite2b
go sh $S/observe2.sh granite2b_first
go $M check --by $B7 --steps granite2b_first --q all
go $M retry --agent granite2b --arms H2,H3,H4
go sh $S/observe2.sh granite2b_retry
go $M check --by $B7 --steps granite2b_retry --q all --only granite2b
go $M check --by $BIG --steps granite2b_retry --q overall --only granite2b
go $M solve --by $BIG --only granite2b
go sh $S/observe2.sh ${BIG}_first
echo PART 2 DONE
