#!/bin/sh
# Execute calls, then label them, for stage files of P2-004.  observe.sh SET STEM...   Stems run side by side; for *_first files the wrong parameters are found too.
cd "$(dirname "$0")/../.." || exit 1
D=${P2_004:-$PWD/data/processed/p2_004}/$1; shift
export P2_DATA=$D PYTHONHASHSEED=0
T=paper2-continual-learning; PY=.venv-bfcl/bin/python; pids=""
for s in "$@"; do
  ( $PY $T/selfcorrect/observe.py run "$s" && $PY $T/selfcorrect/observe.py label "$s" && case $s in *_first) $PY $T/p2_003/wrongparams.py "${s%_first}" ;; esac ) & pids="$pids $!"
done
rc=0; for p in $pids; do wait "$p" || rc=1; done; exit $rc
