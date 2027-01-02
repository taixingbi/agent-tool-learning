#!/bin/sh
# Replaces window.sh from 22:42 on 1 January, before any retry existed: Mistral is twice as slow as planned, so arms of one request run together and Mistral repairs a fixed sample of S3.
# window2.sh STOP(HHMM) MID(HHMM)
set -e
cd "$(dirname "$0")/../.."
STOP=$1; MID=$2
T=paper2-continual-learning/p2_004; PY=.venv-p2/bin/python; Q=qwen7b-4bit; M=mistral24b-4bit
echo "#### mistral $(date +%H:%M:%S)"
$PY $T/gpu.py $M $MID retry:s2:$Q:R1+R6:0:param first:s3:param.json retry:s3:$Q:R1+R6:0:param_s1.json retry:s2:$Q:R7:0:param retry:s3:$Q:R1+R6:0:param_s2.json
echo "#### main $(date +%H:%M:%S)"
sh $T/observe.sh s3 ${M}_first
$PY $T/gpu.py $Q $STOP retry:s3:$Q:R1+R4+R6+R7:0:param retry:s2:$Q:R1+R4+R6+R7:0:param retry:s2:$Q:R4:0:alarm retry:s3:$Q:R1+R4+R6:1:param retry:s2:$Q:R1+R4+R6:1:param
echo "PHASE DONE main $(date +%H:%M:%S)"
