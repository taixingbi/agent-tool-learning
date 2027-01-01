#!/bin/sh
# Execute and label one stage file of P2-002. Usage: observe2.sh STEM
set -e
cd "$(dirname "$0")/../.."
for m in run label; do P2_DATA=${P2_DATA:-data/processed/p2_002} PYTHONHASHSEED=0 .venv-bfcl/bin/python paper2-continual-learning/selfcorrect/observe.py $m "$1"; done
