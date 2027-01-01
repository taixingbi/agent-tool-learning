#!/bin/sh
# Whole pilot for one agent model. Every step resumes. Usage: pipeline.sh qwen1.5b
set -e
cd "$(dirname "$0")/../.."
A=$1; S=paper2-continual-learning/selfcorrect; M=.venv-p2/bin/python; B="env PYTHONHASHSEED=0 .venv-bfcl/bin/python"
$M $S/run.py first --agent "$A"
$B $S/observe.py run "${A}_first"; $B $S/observe.py label "${A}_first"
$M $S/run.py verify --agent "$A" --by "$A" --stage first
$M $S/run.py verify --agent "$A" --by qwen7b-4bit --stage first
$B $S/observe.py ids "$A"
$M $S/run.py recover --agent "$A"
$B $S/observe.py run "${A}_recover"; $B $S/observe.py label "${A}_recover"
$M $S/run.py verify --agent "$A" --by "$A" --stage recover
$M $S/run.py verify --agent "$A" --by qwen7b-4bit --stage recover
$M $S/run.py solve --agent qwen7b-4bit
$B $S/observe.py run qwen7b-4bit_first; $B $S/observe.py label qwen7b-4bit_first
echo PIPELINE DONE
