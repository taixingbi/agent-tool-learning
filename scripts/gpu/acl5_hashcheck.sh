#!/usr/bin/env bash
# Paper 1 ACL Tier 2 (D-108): refuse to serve unless every frozen D-107 adapter matches its recorded sha256 (no training,
# no modification; reports/ACL2_post_training_results.md). Exit 1 aborts the plan; the window trap restores the shared 7B.
set -uo pipefail
cd "$HOME/grpo-tool-calling"
ok=0
while read -r d h; do
  a=$(sha256sum "ckpt/acl/$d/adapter/adapter_model.safetensors" 2>/dev/null | cut -c1-64)
  if [[ "$a" == "$h" ]]; then echo "ok $d ${h:0:16}"; else echo "MISMATCH $d got ${a:-missing}"; ok=1; fi
done <<'H'
g_m3_s42 f5b4b9bc9f970657d0ce7eceb3cb97e709c8a50fb21ef3968083bdc442d20e20
g_m4_s42 3365e529e517009cfce2ad06da0edeacc1a41273538831c5d9b29da879883e8a
g_m3_s43 eb348ecdab9e4ce9a59adaec28b6094d6f58d311b3ea1c5bbb203f3f860c14d2
g_m4_s43 0a5be166a034f668ef60932c0fbec81b1708192143e8e4911db3615376c68f27
q_m3_s42 ed1d88564c29adfb3f9b80b78bec7acd94b585b84213dc1d9da7dcaedbb0ff95
q_m4_s42 ae2067cb08fde5a1c94659bed34523c4a1db4a726e77abfa1aa4114f0c362f33
q_m3_s43 7acb16f64ff524b62b2020986d85cf1602c605120c6dfc11dbdf9177dd5c7e9a
q_m4_s43 8c770e65af7a5d76ff8e8349dde805c8d21d48d8e9e14ed320ebdf8b12b0913a
H
exit $ok
