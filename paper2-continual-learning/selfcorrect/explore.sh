#!/bin/sh
# Exploratory checks X1 and X2; run after pipeline.sh qwen1.5b. Every step resumes.
set -e
cd "$(dirname "$0")/../.."
S=paper2-continual-learning/selfcorrect; M=.venv-p2/bin/python; B="env PYTHONHASHSEED=0 .venv-bfcl/bin/python"
$M $S/explore.py gen
for s in qwen1.5b_b5 qwen7b-4bit_x2; do $B $S/observe.py run $s; $B $S/observe.py label $s; done
$M $S/explore.py verify
$M $S/explore.py report
echo EXPLORE DONE
