# S3 — Efficiency, production relevance and shared-service impact

**Decision:** D-100.

**Sources:**
- `results/S3_analysis.json`: `efficiency_cells`, `latency_probe_q7_concurrency1` and `run_meta`;
- `results/S3_unified.json`: `latency_probe_corrected`;
- `results/pt_runs/s3/service_monitor.tsv` (gitignored).

## 1. Tokens

Prompt tokens are the mean per UTRB-v1 item. They are identical across models because the tokenizer is identical.

| Prompt | System tokens | Prompt tokens (mean) | vs P0 | 7B output tokens (mean / p95) |
|---|---:|---:|---:|---|
| P0 | 81 | 879 | — | 4.70 / 9 |
| P1 = P4 | 298 | 1,096 | +217 (+24.7 %) | 4.61 / 9 |
| P2 | 320 | 1,118 | +239 (+27.2 %) | 4.57 / 9 |
| P3 | 308 | 1,106 | +227 (+25.8 %) | 4.65 / 9 |
| P4-flat | 263 | 1,061 | +182 (+20.7 %) | 4.61 / 9 |

**Output length:** unchanged. The decision is a single tool name or NO_CALL.

**Input cost:** every non-P0 prompt adds about 21–27 % prefill tokens per routing call, with no accuracy gain on 7B (see the transfer report) and a loss on 1.5B.

## 2. Latency and throughput on the shared 7B

**Throughput:** in the main cells, with 8 workers and requests A + B per item, throughput was 4.8–4.9 items/s for **every** prompt (wall time 578–597 s per 2,840 items).

**Latency under that load (request A):**
- p50 0.95–0.99 s and p95 1.54–1.63 s for every prompt;
- P0 had p50 0.99 s and p95 1.58 s, so the longer prompts were **not** slower.

**Latency probe** (one request in flight, warm prefix cache, 270 items × 6 prompts, order rotated):

| Prompt | p50 (s) | p95 (s) | Cached prompt tokens (mean) |
|---|---:|---:|---:|
| P0 | 0.251 | 0.574 | 80 |
| P1 / P4, first sent of the pair | 0.246 | 0.567 | 303 |
| P2 | 0.265 | 0.572 | 319 |
| P3 | 0.254 | 0.569 | 319 |
| P4-flat | 0.257 | 0.582 | 272 |

**Correction:**
- **The problem:** P1 and P4 are byte-identical. For each item, whichever of the two is sent second finds its whole prompt in the prefix cache: p50 0.122 s, with 1,078 cached tokens.
- **What the probe's own summary does:** it averages both copies, so it reports a spurious −32 % latency for P1 / P4.
- **The fix:** only the first-sent copy is comparable with the other arms. The correction is post hoc and descriptive, in `s3_unified.py`.

**Why the extra tokens cost so little:**
- The shared service runs with `--enable-prefix-caching`, and the system prompt is the same for every request of an arm.
- The extra ~220 system tokens are therefore served from the cache. The uncached part (≈ 780–790 tokens: the tool list and request) is the same for all arms.
- The result is a p50 difference of about 0–6 % (+0.014 s at most) and no measurable p95 or throughput difference.

**Without prefix caching (not measured):** the extra prefill would scale with the +21–27 % prompt tokens.

## 3. Invalid outputs and serving variability

**Invalid outputs (7B):** P0 0.70 %, P1 / P4 0.63 %, P2 0.60 %, P3 0.77 %, P4-flat 0.81 %. These are not significantly different (C1 invalid −0.07 [−0.39, +0.25]).

**Serving variability:**

| Pair | Model | Δ joint pp [95 % CI] | Greedy prediction differences |
|---|---|---|---|
| P4 vs P1 (same bytes) | 7B | +0.04 [−0.07, +0.18] | 4 / 2,840 |
| P0 today vs P0 on 2026-12-26 | 7B | −0.04 [−0.11, 0.00] | 1 / 2,840 |
| P4 vs P1 (same bytes) | 1.5B base (S2 window server) | −0.14 [−0.49, +0.25] | — |
| P4 vs P1 (same bytes) | 1.5B SFT (S2 window server) | +0.11 [−0.11, +0.35] | — |

**Reading:** the serving noise floor is an order of magnitude below every registered effect, so none of the S3 conclusions is a serving artifact.

## 4. Production relevance

**Accuracy:** on 7B the agent-side prompts buy no routing accuracy. P4 vs P0 is +0.21 pp, with a meaningful gain excluded.

**What they do change:** they shift the call rate down by about 2.4 pp. The same shift is available from a P0 call threshold at no token cost: the matched-call-rate P0 scores 62.32 %, equal to P4.

**Cost:** about 25 % more prompt tokens. With prefix caching the latency overhead is negligible. Without it, token cost and prefill grow with that 25 %.

**Recommendation for a deployment on this stack:** keep P0 and, if a lower call rate is wanted, tune a threshold on development data.

## 5. Shared-service impact

**Footprint:**
- 1 h 32 min of inference: 8:33–10:04 AM ET, 2026-12-27.
- At most 8 S3 requests in flight; the peak requests running, from all users, was 8.
- KV-cache use was at most 14.4 %.
- 0 failed requests and 0 skipped rows (client retries are not logged). Health was 200 before every cell and at the end.

**Other users:** in every cell, the server's request counter rose by exactly the S3 request count (for example 5,680 / 5,680 per UTRB cell). No other client sent requests during the run, so no other user was delayed. The monitor's non-zero "waiting" readings, at most 6, were S3's own requests queued for chunked prefill.

**Service state:**
- The vLLM process was not restarted; its uptime was 12 h 47 min at the end.
- GPU memory stayed 20.2 GB.
- No downtime, reload or configuration change.
