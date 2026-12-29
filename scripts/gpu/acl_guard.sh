#!/usr/bin/env bash
# Paper 1 ACL-2 (D-107): time guard for the optional seed-43 block.
#   acl_guard.sh <served-name> <max-minutes-since-service-stop>
# If more than <max> minutes have passed since the shared service was stopped, the block is skipped.
# It writes window/skip_<served-name>, so the node plan skips the block's jobs and the workstation skips its jobs.
set -uo pipefail
R="$HOME/grpo-tool-calling"; W="$R/window"; S="$W/state"
el=$(( ( $(date +%s) - $(cat "$S/stopped_at") ) / 60 ))
if (( el > $2 )); then touch "$W/skip_$1"; echo "time guard: ${el} min > $2: skipping $1"
else echo "time guard ok: ${el} min <= $2: running $1"; fi
exit 0
