#!/usr/bin/env bash
# ACL Tier 3 (D-109), workstation: dev-only smoke test, smoke gate, then the two registered GEPA seeds concurrently for one
# family. Never fails the window: a missing reflector, a failed gate or a crashed run is recorded and selection handles it.
#   bash scripts/acl6/gepa_pair.sh <q|g>
set -uo pipefail
cd "$(dirname "$0")/../.."
F="$1"; OUT=results/pt_runs/acl6; mkdir -p "$OUT"
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
PY=.venv-gepa/bin/python
if ! curl -s -m5 http://127.0.0.1:18101/v1/models | grep -q reflector; then
  echo "{\"fam\":\"$F\",\"gepa\":\"not run: reflector unavailable\"}" | tee "$OUT/gepa_${F}_status.json"; exit 0
fi
$PY paper1-post-training/acl/acl6_gepa.py smoke "$F" > "$OUT/gepa_${F}_smoke.log" 2>&1
if ! $PY paper1-post-training/acl/acl6_smoke_gate.py "$F" > "$OUT/gepa_${F}_gate.json"; then
  echo "{\"fam\":\"$F\",\"gepa\":\"not run: smoke gate failed\"}" | tee "$OUT/gepa_${F}_status.json"; exit 0
fi
$PY paper1-post-training/acl/acl6_gepa.py run "$F" 0 > "$OUT/gepa_${F}_s0.log" 2>&1 &
A=$!
sleep 20
$PY paper1-post-training/acl/acl6_gepa.py run "$F" 1 > "$OUT/gepa_${F}_s1.log" 2>&1 &
Bp=$!
wait $A; ra=$?; wait $Bp; rb=$?
echo "{\"fam\":\"$F\",\"gepa\":\"ran\",\"rc_s0\":$ra,\"rc_s1\":$rb}" | tee "$OUT/gepa_${F}_status.json"
exit 0
