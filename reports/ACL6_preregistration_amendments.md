# ACL Tier 3 (ACL-6): preregistration amendments

**Decision:** D-109.

**Rule:** each amendment is recorded before the evaluation it affects. Post-hoc changes are labelled as such.

## A1: serving memory shares (infrastructure only; before any ACL-6 inference output existed)

**Recorded:** 2026-12-29, 14:52 ET.

**What happened.** The first start of window `acl6_w1` (14:45 ET) aborted in its first serve job.
- **The reflector started correctly.** Qwen2.5-7B-Instruct with FP8 weight-only quantization (Marlin on Ampere): 8.14 GiB of weights, 2.56 GiB of KV cache.
- **But it overshot its share.** It used 12.47 GiB against its nominal 0.50 share (11.8 GiB), because of CUDA graphs and non-PyTorch memory.
- **The target then ran out of memory.** The Granite target (share 0.40, 4 LoRA adapters) hit an out-of-memory error in its sampler warm-up.

**Effect.** The plan aborted, and the EXIT trap restored the shared 7B: **102 s of downtime**, verified (model id, max_model_len 4096, test inference, GPU 20,205 MiB). **No row of any ACL-6 partition was produced.**

**Change.** Only `scripts/gpu/serve_acl6.sh`:

| Server | Memory share | max-num-seqs |
|---|---|---|
| reflector | 0.45 | 16 |
| target | 0.36 | 64 |

The evaluation clients use 48 concurrent workers, and GEPA's reflection concurrency is at most 2.

**Unchanged:** models, decoding, data, arms, budgets and analysis. The protocol freeze is regenerated with the new script hash.
