# S1 — Cost and efficiency

**Decision:** D-097.

**Sources:**
- `results/pt_runs/s1_w1/{local,orchestrator}.log` (gitignored logs; the figures are copied here);
- `results/S1_bedrock_ledger.json`;
- `results/S1_analysis.json`;
- `paper1-post-training/skills/manifests/s1_items.json`.

## 1. GPU (gpu-node-1 only; gpu-node-2 never contacted)

| Item | Value |
|---|---|
| Windows | **1** (approved: 1) |
| Shared-7B downtime (SIGTERM → health 200) | **2,467 s = 41.1 min** (limit 60 min; watchdog armed at 57 min, not triggered) |
| Window wall, workstation side | 2,479 s |
| Server start (stop → 1.5B served) | 26 s |
| 7B restore (launch → health 200) | 25 s |
| Training | **none** (0 GPU-h) |

**After the window, verified twice** (by `window_close.sh` and again independently):
- health HTTP 200;
- `/v1/models` lists `Qwen/Qwen2.5-7B-Instruct`;
- test inference answered correctly;
- GPU memory 20,205 MiB (pre-window 20,207 MiB);
- no listener left on :8100.

**Window timeline** (t0 = 1.5B served, 23:57:23Z):

| Job | Wall | Finished at (t0 +) |
|---|---:|---:|
| Base on O (5,834 items, joint) | 230 s | 3.8 min |
| Selection + start Kimi in the background | 1 s | 3.8 min |
| UTRB-v1 L0, base + SFT (joint + forced) | 251 s | 8.0 min |
| V L0, base + SFT (joint) | 203 s | 11.4 min |
| Wait for Kimi (done 12 min after t0) + render | 99 s | 13.1 min |
| UTRB-v1 L3 / L2 / L1 (joint + forced) | 268 / 275 / 276 s | 26.7 min |
| V L3 / L2 / L1 (joint) | 256 / 272 / 280 s | 40.2 min |

**Inference workload:**
- 5,834 (O) + 8 × 2,840 joint + 8 × 2,840 forced (UTRB-v1; `pt_eval --forced` sends the constrained request for every item and scores it on the tool items) + 8 × 2,416 (V) = **70,602 requests**.
- About 16–26 items/s per model at 48 concurrent workers.

**The window ran about 9 min longer than the ~32 min estimate.** V cells with the long rewritten descriptions ran at 16–19 items/s, against 25 items/s estimated. Every registered cell was collected, and the time guards were never triggered.

## 2. Bedrock (Kimi K3.1, optimizer only; `research-user` least-privilege profile; no root credentials)

| Run | Calls | Attempts | Failed after retries | Input tokens (uncached + cache write) | Output tokens | Est. cost |
|---|---:|---:|---:|---:|---:|---:|
| Smoke test 1 (N2-dev jobs; discarded) | 12 | 12 | 0 | 84 + 6,342 | 13,898 | $0.256 |
| Smoke test 2 (judge confirmation check; discarded) | 15 | 15 | 0 | 105 + 5,496 (+ 2,153 cache read) | 17,512 | $0.313 |
| **Generation** (200 tools, L3 + L1 + L2 + judge) | 891 | 2,009 | 22 (all `ThrottlingException`) | 6,083 + 421,452 | 927,230 | **$17.058** |
| **Total S1** | 918 | 2,036 | 22 | | | **$17.63** (cap $30; ledger stop at $28 never reached) |

**Generation cost by call type:**

| Call type | Calls | Cost |
|---|---:|---:|
| L3 | 214 | $2.96 |
| L1 | 203 | $5.37 |
| L2 | 202 | $4.41 |
| Judge | 197 | $3.58 |
| Judge confirmation | 75 | $0.75 |

The no-feedback controls cost more than L3: longer reasoning traces.

**Prices** are Kimi K3 list prices (AWS Price List API, us-east-1) used as a **proxy for K3.1**, which is not listed:
- $3.30 / M input;
- $4.125 / M cache write;
- $0.33 / M cache read;
- $16.50 / M output.

The cost is an **estimate, not billing**.

**Other Bedrock checks:**
- Throttling: the 1M-tokens-per-minute quota was hit at 20 concurrent pipelines. The 22 calls that still failed after retries left 3 tools unchanged in every library (L3 failed twice).
- No Kimi routing evaluation was run.
- The Bedrock reservation window (2027-01-04 / 05) was not touched.

## 3. Prompt tokens and latency (UTRB-v1; same window)

| Library | Mean prompt tokens | Δ vs L0 | Latency p50, base / SFT (s) |
|---|---:|---:|---|
| L0 | 879 | — | 1.046 / 1.153 |
| L1 | 960 | +9.2% | 1.144 / 1.296 |
| L2 | 952 | +8.3% | 1.145 / 1.268 |
| L3 | 938 | +6.8% | 1.136 / 1.263 |

**Inference cost of the longer cards:** L3 raises prompt tokens by 6.8% on every routed request, permanently, with no accuracy gain on UTRB-v1. Latency is per request under 48-way concurrency on one RTX 3090; it is comparable within the window only.

## 4. Efficiency comparison with post-training

| Route | One-time cost | Per-request cost | UTRB-v1 joint gain |
|---|---|---|---|
| Original SFT (D-076) | 8,000 labelled rows; 0.348 GPU-h (RTX 3090) | none | **+13.38 pp** [+11.30, +15.46] |
| L3 single error-driven rewrite (169 tools) | 5,834 base forward passes (≈ 4 min on the 3090) + ≈ $4.90 of Kimi (L3 calls $2.96 plus about a third of the judge calls and 70 of the 75 confirmation calls) | +6.8% prompt tokens | +0.00 pp [−0.81, +0.81] |
| All three libraries (this pilot) | ≈ $17.06 Kimi + the window | +6.8 to 9.2% | ≤ +0.07 pp |

At this model size, skill optimization is cheaper per run than SFT in GPU time. It buys no accuracy, and it adds a recurring per-request token cost.
