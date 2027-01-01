#!/bin/sh
# P2-003 stages with small models (at most about 5 GB). Resumable. Usage: run_small.sh before|after STOPTIME(HHMM)
set -e
cd "$(dirname "$0")/../.."
export P2_LIGHT=1
T=paper2-continual-learning; PY=.venv-p2/bin/python; OLD=$PWD/data/processed/p2_003/old; NEW=$PWD/data/processed/p2_003/new; Q=qwen1.5b; G=granite2b
STOP=$2
go() { [ "$(date +%H%M)" -lt "$STOP" ] || { echo "TIME LIMIT before: $*"; exit 0; }; echo "== $(date +%H:%M:%S) $*"; "$@"; }
rec() { D=$1; shift; go env P2_STAGE=$D $PY $T/p2_003/recover.py "$@"; }
obs() { echo "== $(date +%H:%M:%S) label $2"; P2_DATA=$1 sh $T/p2_002/observe2.sh $2; }
if [ "$1" = before ]; then
  rec $OLD $Q --scope param --arms R3,R4
  obs $OLD ${Q}_retry
  echo S1 MAIN DONE
  go env P2_STAGE=$NEW $PY $T/p2_002/stages.py first --agent $Q
  obs $NEW ${Q}_first
  P2_DATA=$NEW .venv-bfcl/bin/python $T/p2_003/wrongparams.py $Q
  rec $OLD $Q --scope param --arms R2
  rec $OLD $Q --scope alarm --arms R4
  rec $OLD $Q --scope param --arms R5,R4o,R3o
  obs $OLD ${Q}_retry
  echo S1 ALL DONE
else
  rec $NEW $Q --scope param --arms R1,R3,R4,R2,R0
  rec $NEW $Q --scope alarm --arms R1,R4
  obs $NEW ${Q}_retry
  echo S2 MAIN DONE
  rec $NEW $Q --scope param --arms R5,R4o,R3o
  obs $NEW ${Q}_retry
  echo S2 ALL DONE
  go env P2_STAGE=$OLD $PY $T/p2_002/stages.py first --agent $G
  $PY $T/p2_003/lenient.py $OLD ${G}_first
  obs $OLD ${G}_first
  P2_DATA=$OLD .venv-bfcl/bin/python $T/p2_003/wrongparams.py $G
  rec $OLD $G --scope param --arms R1,R4,R3
  $PY $T/p2_003/lenient.py $OLD ${G}_retry
  obs $OLD ${G}_retry
  echo GRANITE DONE
  rec $OLD $Q --scope alarm --arms R1
  obs $OLD ${Q}_retry
fi
