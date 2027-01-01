#!/bin/sh
# Direction A with the 1.5B agent and the 7B checker. Every step resumes.
set -e
cd "$(dirname "$0")/../.."
S=paper2-continual-learning/p2_002; M=".venv-p2/bin/python $S/stages.py"
$M first --agent qwen1.5b
sh $S/observe2.sh qwen1.5b_first
$M check --by qwen7b-4bit --steps qwen1.5b_first --q all
$M retry --agent qwen1.5b --arms H0,H1,H2,H3,H4,H4c,H4o,H5
sh $S/observe2.sh qwen1.5b_retry
$M check --by qwen7b-4bit --steps qwen1.5b_retry --q all
$M first --agent qwen7b-4bit
sh $S/observe2.sh qwen7b-4bit_first
echo QWEN CHAIN DONE
