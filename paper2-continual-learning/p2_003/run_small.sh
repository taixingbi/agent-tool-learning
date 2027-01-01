#!/bin/sh
# P2-003 stages with small models (about 5 GB at most). Resumable. Usage: run_small.sh STOPTIME(HHMM) TASK...   (tasks: see the case list)
set -e
cd "$(dirname "$0")/../.."
export P2_LIGHT=1 P2_CHUNK=24
T=paper2-continual-learning; PY=.venv-p2/bin/python; OLD=$PWD/data/processed/p2_003/old; NEW=$PWD/data/processed/p2_003/new; Q=qwen1.5b; G=granite2b; B=qwen7b-4bit
STOP=$1; shift
go() { [ "$(date +%H%M)" -lt "$STOP" ] || { echo "TIME LIMIT before: $*"; exit 0; }; echo "== $(date +%H:%M:%S) $*"; "$@"; }
rec() { D=$1; shift; go env P2_STAGE=$D $PY $T/p2_003/recover.py "$@"; }
obs() { P2_DATA=$1 sh $T/p2_002/observe2.sh $2; }
for t in "$@"; do
  case $t in
    new-first)   go env P2_STAGE=$NEW $PY $T/p2_002/stages.py first --agent $Q --only $NEW/answered.json; obs $NEW ${Q}_first; P2_DATA=$NEW .venv-bfcl/bin/python $T/p2_003/wrongparams.py $Q ;;
    old-main)    rec $OLD $Q --scope param --arms R3,R4; obs $OLD ${Q}_retry ;;
    old-r2)      rec $OLD $Q --scope param --arms R2; obs $OLD ${Q}_retry ;;
    old-oracle)  rec $OLD $Q --scope param --arms R4o,R5; obs $OLD ${Q}_retry ;;
    old-r3o)     rec $OLD $Q --scope param --arms R3o; obs $OLD ${Q}_retry ;;
    old-alarm)   rec $OLD $Q --scope alarm --arms R4; obs $OLD ${Q}_retry ;;
    new-main)    rec $NEW $Q --scope param --arms R1,R4; obs $NEW ${Q}_retry ;;
    new-r3)      rec $NEW $Q --scope param --arms R3; obs $NEW ${Q}_retry ;;
    new-r0r2)    rec $NEW $Q --scope param --arms R2,R0; obs $NEW ${Q}_retry ;;
    new-alarm)   rec $NEW $Q --scope alarm --arms R4; obs $NEW ${Q}_retry ;;
    new-oracle)  rec $NEW $Q --scope param --arms R4o,R5; obs $NEW ${Q}_retry ;;
    7b-main)     rec $OLD $B --scope param --arms R1,R4 --samples 0; obs $OLD ${B}_retry; rec $OLD $B --scope param --arms R1,R4 --samples 1; obs $OLD ${B}_retry ;;
    7b-sample0)  rec $OLD $B --scope param --arms R1,R4 --samples 0; obs $OLD ${B}_retry ;;
    old-oracle0) rec $OLD $Q --scope param --arms R4o,R5 --samples 0; obs $OLD ${Q}_retry ;;
    7b-r3)       rec $OLD $B --scope param --arms R3,R5; obs $OLD ${B}_retry ;;
    granite)     go env P2_STAGE=$OLD $PY $T/p2_002/stages.py first --agent $G; $PY $T/p2_003/lenient.py $OLD ${G}_first; obs $OLD ${G}_first
                 P2_DATA=$OLD .venv-bfcl/bin/python $T/p2_003/wrongparams.py $G; rec $OLD $G --scope param --arms R1,R4; $PY $T/p2_003/lenient.py $OLD ${G}_retry; obs $OLD ${G}_retry ;;
    experience)  $PY $T/p2_003/learn.py store; go $PY $T/p2_003/learn.py run E1,E2; obs $NEW ${Q}_exp ;;
    *) echo "unknown task $t"; exit 1 ;;
  esac
  echo "TASK DONE $t $(date +%H:%M:%S)"
done
echo QUEUE DONE
