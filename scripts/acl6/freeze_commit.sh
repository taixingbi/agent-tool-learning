#!/usr/bin/env bash
# ACL Tier 3 (D-109), workstation, inside the window after both families' selection and calibration rows: freeze the final
# prompts, selection records and calibration-row hashes, commit and push BEFORE any holdout row exists.
set -euo pipefail
cd "$(dirname "$0")/../.."
.venv/bin/python -I paper1-post-training/acl/acl6_freeze.py prompts
.venv/bin/python -I paper1-post-training/acl/acl6_gepa_summary.py
git add results/ACL6_prompt_freeze.json results/ACL6_gepa_runs.json paper1-post-training/acl/prompts/acl6
# the fail-closed sensitive-data pattern is supplied by the operator's environment (never stored in the repository)
[[ -n "${SENSITIVE_RE:-}" ]] || { echo "SENSITIVE_RE not set; not committing"; exit 1; }
if git diff --cached | grep -qE "$SENSITIVE_RE"; then echo "sensitive pattern in staged diff; not committing"; exit 1; fi
git commit -q -m "ACL6-C (D-109): frozen final prompts, dev selection records, GEPA run summary; before the sealed holdout

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q origin main
git log --oneline -1
