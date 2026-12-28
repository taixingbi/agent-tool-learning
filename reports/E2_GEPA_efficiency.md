# E2 — Efficiency, workload and serving impact

**Decision:** D-103.

**Sources:** `results/E2_optimization_log.json` (workload; monitor), `results/E2_post_log.json`, `results/E2_screen_meta.json`, `results/E2_analysis.json` (efficiency cells, latency probe).

**Times:** New York time on 2026-12-27.

## 1. Optimization workload

| | Target model (routing) | Reflection model |
|---|---|---|
| Requests | 4,917 | 200 |
| Prompt tokens | 6,428,773 | 149,366 |
| Output tokens | 34,050 | 45,272 |
| Notes | 5,004 metric calls; 87 item-evaluations were rejected by the content checks without inference | median latency 4.6 s; 0 errors; 0 truncated |

**Wall time:** stage 1 took **2,238 s (37.3 min)**, 7:26–8:04 PM ET, against a 6-hour cap.

**Smoke tests** (2 × 201 metric calls, O2m only):

| | Target requests | Target prompt tokens | Reflections | Wall time |
|---|---|---|---|---|
| Smoke 1 | 129 | 145,400 | 24 | 354 s |
| Smoke 2 | 153 | 172,747 | 24 | 139 s |

**Post-optimization (validation only):**
- **Stage time:** 2,975 s (49.6 min) in total.
- **Deployability evaluations:** 5 candidates were in the check. Four needed full evaluations on V2g-H, at 974 items × 3 requests, 557–579 s each. The seed reused its S4 rows.
- **Clean control:** QC2 took 5 generation calls (1,955 prompt and 220 output tokens) and one full V2g evaluation (1,274 items, 675 s).

**Screening:**
- QC2 and GEPAN on UTRB-v1, at 2,840 items × 3 requests each: 1,148 s and 1,293 s.
- A concurrency-1 latency probe followed (270 items × 3 prompts).
- The stage took 2,698 s (45.0 min). GEPA needed no rows, being identical to P0.

**External API spend:** $0.

## 2. Comparison with S4 and with the GEPA paper

| | S4 (Q1 + Q2 + Q3 + QC) | E2 GEPA |
|---|---|---|
| Optimizer calls | 12 | 200 reflections |
| Candidates proposed | 12 | 200 (171 usable) |
| Candidates validated on a full set | 9 (V2g, 1,274 items each) | 12 (D_pareto, 300 items each) + 4 on V2g-H (974 items) |
| Target item-evaluations during optimization | 19,862 in 15 evaluations (A + B + C) | 5,004 (A only) + 3,896 deployability items (A + B + C) |
| Optimization wall time | 2 h 33 min (S4-C) | 37 min (+ 50 min deployability and QC2) |

**Against the GEPA paper:**
- The paper used 1,839–7,051 rollouts per benchmark with Qwen3-8B, and 17–90 reflection calls.
- E2's 5,004 metric calls lie inside that range.
- E2's 200 reflection calls are above it: many 3-item minibatches tie, and GEPA reflects on each iteration.

## 3. Prompt-token overhead and latency of the screened arms (UTRB-v1)

| Arm | System prompt tokens | Mean prompt tokens per request | Mean output tokens | Latency A p50 / p95 under load (s) | Concurrency-1 probe p50 / p95 (s) |
|---|---:|---:|---:|---|---|
| P0 (= GEPA) | 81 | 879 | 4.70 | 1.31 / 2.14 | 0.244 / 0.566 |
| QC2 | 63 | 861 | 4.69 | 1.31 / 2.08 | 0.249 / 0.578 |
| GEPAN (candidate 8) | 241 | 1,039 (+18 %) | **7.81 (+66 %)** | 1.55 / 2.84 | **0.339 / 0.656** (+39 % p50) |

**GEPA-native's extra cost:**
- **Input:** 160 more system tokens on every request.
- **Output:** longer answers, from the appended sentence.
- **Net:** about +39 % median latency at concurrency 1, with no accuracy benefit.

**The registered GEPA arm:** it adds no overhead, because it is P0.

## 4. Serving impact on the shared 7B

Sampled every 15 s; GPU every 60 s.

| Stage | Samples | Running max | Waiting max | KV-cache use mean / max | GPU utilization mean / max | GPU memory max |
|---|---:|---:|---:|---|---|---|
| GEPA stage 1 | 147 | 8 | 4 | 4.8 % / 16.7 % | 93.5 % / 100 % | 22,461 MiB |
| Post (deployability, QC2) | 196 | 8 | 6 | 6.9 % / 14.3 % | 97.6 % / 100 % | 22,461 MiB |
| Screening | 177 | 8 | 5 | 4.3 % / 10.9 % | 94.6 % / 100 % | 22,461 MiB |

**Other clients:**
- **No other client traffic was detected:** 0 foreign requests in every full evaluation.
- So concurrency stayed at 8 and was never reduced.

**Service state:**
- `/health` returned 200 before and after every stage.
- The service was **not restarted, reloaded or flushed**, and gpu-node-2 was not contacted.

**GPU memory:** it stayed at the service's own reservation (about 22.5 GB, gpu-memory-utilization 0.80), which E2 does not change.
