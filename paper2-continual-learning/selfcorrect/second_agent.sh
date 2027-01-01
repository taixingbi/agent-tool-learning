#!/bin/sh
# Second agent on the in-house requests (amendment A4). Usage: second_agent.sh granite2b
set -e
cd "$(dirname "$0")/../.."
A=$1; S=paper2-continual-learning/selfcorrect; M=.venv-p2/bin/python; B="env PYTHONHASHSEED=0 .venv-bfcl/bin/python"
$M $S/run.py first --agent "$A" --sources toolenv
$B $S/observe.py run "${A}_first"; $B $S/observe.py label "${A}_first"
for st in first recover; do
  if [ $st = recover ]; then
    $B $S/observe.py ids "$A"; $M $S/run.py recover --agent "$A" --sources toolenv
    $B $S/observe.py run "${A}_recover"; $B $S/observe.py label "${A}_recover"
  fi
  for by in "$A" qwen7b-4bit; do $M $S/run.py verify --agent "$A" --by $by --stage $st --sources toolenv; done
done
$M $S/analyze.py "$A"; $M $S/dataset.py "$A" judge > /dev/null
echo SECOND AGENT DONE
