#!/bin/sh
# The registered queue for one exclusive GPU window.  window.sh STOP(HHMM) [PHASE...]   One model process at a time; resumable; refuses to start beside another GPU job.
# The Mistral phase ends at MID so that Qwen 7B keeps enough time for its own four arms.
set -e
cd "$(dirname "$0")/../.."
STOP=$1; shift; MID=${MID:-$STOP}
T=paper2-continual-learning/p2_004; PY=.venv-p2/bin/python; D=$PWD/data/processed/p2_004; Q=qwen7b-4bit; M=mistral24b-4bit; L=qwen1.5b
obs() { sh $T/observe.sh "$@"; }
both() { obs s2 "$@" & a=$!; obs s3 "$@" & b=$!; wait $a; wait $b; }
fails() { $PY -c "
import json,sys
d='$D/s3/'; w=[r['key'] for r in map(json.loads,open(d+'${Q}_wrongparams.jsonl')) if r['wrong']]
json.dump(w,open(d+'param.json','w')); print(len(w),'parameter failures in S3')"; }
for p in "$@"; do
  echo "#### $p $(date +%H:%M:%S)"
  case $p in
    first)    $PY $T/gpu.py $Q $STOP first:s3:hard first:s2; both ${Q}_first; fails ;;
    mistral)  $PY $T/gpu.py $M $MID first:s3:param.json retry:s3:$Q:R1,R6:0:param retry:s2:$Q:R1,R6:0:param retry:s3:$Q:R7:0:param retry:s2:$Q:R7:0:param ;;
    main)     obs s3 ${M}_first; $PY $T/gpu.py $Q $STOP retry:s3:$Q:R1,R4,R6,R7:0:param retry:s2:$Q:R1,R4,R6,R7:0:param retry:s2:$Q:R4:0:alarm retry:s3:$Q:R1,R4,R6:1:param retry:s2:$Q:R1,R4,R6:1:param ;;
    approve)  obs s2 ${Q}_retry; $PY $T/gpu.py $M $STOP approve:s2:$Q:$Q retry:s3:$Q:R7:0:param retry:s2:$Q:R7:0:param ;;
    rest)     $PY $T/gpu.py $Q $STOP first:s3:rest; obs s3 ${Q}_first; $PY $T/gpu.py $M $STOP first:s3; obs s3 ${M}_first ;;
    alarm)    $PY $T/gpu.py $Q $STOP retry:s2:$Q:R4:0,1:alarm retry:s3:$Q:R4:0,1:alarm; both ${Q}_retry; $PY $T/gpu.py $M $STOP approve:s2:$Q:$Q approve:s3:$Q:$Q ;;
    reuse)    $PY $T/reuse.py bank && $PY $T/reuse.py prompts && $PY $T/gpu.py $Q $STOP exp:s4:E0,E1,E2,E3,E4 && obs s4 ${Q}_exp ;;
    extra)    $PY $T/gpu.py $Q $STOP retry:s3:$Q:R3,R5,R2,R0:0:param retry:s2:$Q:R3,R5,R2,R0:0:param ;;
    own)      $PY $T/gpu.py $M $STOP retry:s2:$M:R1,R4,R6,R7:0,1:param retry:s3:$M:R1,R4,R6,R7:0,1:param ;;
    small)    $PY $T/gpu.py $L $STOP retry:s3:$Q:R1,R6,R7:0,1:param retry:s2:$Q:R1,R6,R7:0,1:param ;;
    *) echo "unknown phase $p"; exit 1 ;;
  esac
  echo "PHASE DONE $p $(date +%H:%M:%S)"
done
