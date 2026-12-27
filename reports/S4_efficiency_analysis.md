# S4 — Efficiency analysis (D-101)

**Source:**
- `results/S4_analysis.json` (`efficiency_cells`, `latency_probe`, `screen_meta`) and `results/S4_optimization_log.json`;
- the shared-service monitor `results/pt_runs/s4/service_monitor.tsv` (gitignored; summarized here).

**Setup:**
- Every request went to the shared Qwen2.5-7B (vLLM 0.17.1, fp16, prefix caching on) on gpu-node-1.
- No restart, reload or cache flush.
- No paid API calls and no Bedrock.

## 1. Per-cell cost at the run's concurrency (UTRB-v1, 8 workers)

| Arm | System tokens | Prompt tokens (mean) | Cached tokens (mean) | Output tokens | Latency A p50 / p95 (s) | Latency C p50 (s) | Wall (s) |
|---|---:|---:|---:|---:|---|---:|---:|
| P0 | 81 | 879 | 81 | 4.70 | 1.31 / 2.14 | 1.05 | 1,188 |
| Q3 (= P0) | 81 | 879 | 81 | 4.70 | 1.32 / 2.18 | 1.08 | 1,198 |
| Q-Control | 85 | 883 | 97 | 4.63 | 1.31 / 2.22 | 1.02 | 1,168 |
| Q1 | 94 | 892 | 97 | 4.63 | 1.35 / 2.21 | 1.08 | 1,204 |
| Q2 | 70 | 868 | 81 | 4.63 | 1.28 / 2.14 | 1.02 | 1,160 |
| P3-Transfer | 308 | 1,106 | 320 | 4.64 | 1.40 / 2.45 | 1.17 | 1,326 |

Throughput is about 2.4 items/s (7.2 requests/s) for the short prompts and 2.1 items/s for P3-Transfer.

**Readings:**
- All S4-optimized prompts are within ±13 tokens of P0, so their serving cost equals P0's.
- P3-Transfer costs about 26 % more prompt tokens and about 7 % more p50 latency (+12 % wall) under load.

## 2. Concurrency-1 latency probe

**Setup:**
- The S3 subsample: 270 items, request A only.
- Distinct prompts only (Q3 was skipped as a duplicate of P0, which also avoids S3's duplicate-prompt cache artifact).
- Arm order rotated per item.

| Arm | p50 (s) | p95 (s) | Prompt tokens | Cached |
|---|---:|---:|---:|---:|
| P0 | 0.300 | 0.635 | 870 | 80 |
| Q-Control | 0.293 | 0.617 | 874 | 96 |
| Q1 | 0.284 | 0.645 | 883 | 96 |
| Q2 | 0.286 | 0.620 | 859 | 80 |
| P3-Transfer | 0.301 | 0.660 | 1,097 | 329 |

At concurrency 1 the system prompt is served from the prefix cache. The arms differ by at most 16 ms p50, which is within noise; P3-T's extra length costs nothing visible here.

## 3. Optimization workload (S4-A + S4-C)

| Item | Value |
|---|---|
| Optimizer chat calls | 12 (all accepted on attempt 1) |
| Optimizer tokens | 11,116 prompt + 358 completion |
| Evaluations | P0.O2m (2,026 items) + 14 V2g cells (1,274 items each) |
| Evaluation requests | 6,078 + 14 × 3,822 = 59,586 |
| Wall time | S4-A 1,676 s; S4-C 9,167 s (≈ 2 h 33 min, under the 210-min cap) |

**Screening:** 6 × 8,520 requests plus 1,350 probe requests; 7,698 s.

**Total S4 load on the shared service:** about 112,000 completion requests over about 5 h. The optimizer's own generation is negligible next to the evaluation load (< 0.1 % of tokens).

## 4. Shared-service impact (monitor, 15 s samples)

| Stage | Samples | Max running | Max waiting | Max KV-cache use | GPU memory |
|---|---:|---:|---:|---:|---|
| S4-A | 111 | 8 | 6 | 13.4 % | 22,461 MiB, flat |
| S4-C | 602 | 8 | 6 | 14.2 % | flat |
| S4-D | 506 | 8 | 6 | 11.1 % | flat |

**Other clients:**
- Foreign traffic, i.e. requests not from S4, was 0 % in every evaluation, so the 4-worker back-off was never triggered.
- Health was 200 before and after every stage.
- Running + waiting never exceeded 8 in any sample, so the "waiting" peaks were S4's own requests briefly queued; the 8-request limit was respected.
