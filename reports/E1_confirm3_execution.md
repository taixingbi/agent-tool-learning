# E1: confirm3 execution record

**Decision:** D-104.
**Protocol:** `reports/E1_confirm3_preregistration.md` (§1–§9; technical amendments §10 and §11).
**Freeze:** `results/E1_freeze.json` (commit `9fa4bd5`; amendment A1 `69d1e64`; amendment A2 `8eac185`).
**Audit:** `results/E1_audit.json` (`paper1-post-training/skills/e1_audit.py`), with `all_checks_pass: true`.

**Status: confirm3 is SPENT.** It was evaluated exactly once: one complete pass per arm, 10 arms × 2,200 items. It must not be used for any further selection, tuning or confirmation.

All times are New York time (ET).

## 1. Timeline

| Time (ET) | Event |
|---|---|
| 12-27 22:06 | E1 start, under the user's approval with an 8-hour autonomous budget |
| 22:08 | Read-only node checks: checkpoint hashes equal to the confirm2 freeze; window scripts byte-identical; `CHECK_ONLY` preflight passes |
| 22:14 | Freeze committed and pushed (`9fa4bd5`) |
| 22:14 | First 7B start stops in prompt rendering (thread-unsafe lazy tokenizer import). **No request sent, no row written** (§10) |
| 22:16 | Amendment A1 (prompts rendered in the main thread) committed and pushed (`69d1e64`); threaded path smoke-tested on 16 development items |
| 22:16:44 | 7B stage starts on the shared service (≤ 8 concurrent requests) |
| 22:31 – 23:35 | 7B_P0, 7B_P3T, 7B_Q2, 7B_QC2 and 7B_GEPAN sealed, at 897–1,021 s each |
| 23:35:55 | Window e1_w1 opens (shared 7B stopped) |
| 23:36:23 | 1.5B engine: CUDA out-of-memory in request C's prompt log-softmax; `B_P0` client stops. **No 1.5B row persisted** (§11) |
| 23:36:58 | Shared 7B restored and verified (downtime **62 s**) |
| 23:39 | Amendment A2 (`GPU_UTIL=0.65` for the 1.5B server) committed and pushed (`8eac185`) **before any analysis** |
| ≈23:52 | Second window requested from the user |
| 12-28 07:47 | User approves the second window ("Approved, open the second window with the 0.65 setting") |
| 07:47:49 | Window e1_w2 opens |
| 07:48 – 08:14 | B_P0, B_L3, B_P3 and SFT sealed (n7sft server); then GRPO_anc (n7grpo server); 283–331 s each |
| 08:14:32 | Shared 7B restored and verified (downtime **1,602 s**) |
| 08:15 | Frozen `e1_analyze.py` run, unchanged; results committed (`b5ff6b8`) |

**Time accounting:**
- Wall-clock time from start to analysis: 10 h 9 min.
- Of that, 7 h 55 min (23:52 → 07:47) was spent waiting for the user's approval of the second window, with nothing running.
- Active execution time up to the analysis was about 2 h 15 min.
- This exceeds the 8-hour wall-clock ceiling. The user's approval at 07:47 authorized continuing past it.

## 2. One-time policy (§4)

| Check | Result |
|---|---|
| confirm3 sha256 `68c084d0…41046` verified before each arm and in the audit | yes |
| Exactly one complete pass per arm | yes: 10 × 2,200 rows; no resume record in `SEALED.json` |
| Missing / duplicate / extra / label-mismatch rows | 0 / 0 / 0 / 0 in every arm |
| Skipped requests, in-pass technical retries, missing exact scores | 0, 0, 0 in every arm |
| Seals | each file's sha256 equals `SEALED.json`, `E1_analysis.json` and, for the 7B files, the hashes recorded in amendment A2 *before* the 1.5B run |
| System-prompt hash in every row equals the frozen prompt file | yes |
| Prompt, threshold, model or arm change after any confirm3 row existed | none: A2 changed only the 1.5B server's memory headroom |
| Reruns of disappointing results | none (no result had been computed when A1 or A2 was made) |
| Frozen-file integrity after the run | 0 changed files (49 hashed, after both amendments) |

**The two technical interruptions:**
- **A1 (7B):** stopped before any request was sent.
- **A2 (1.5B):** the client did send requests for `B_P0` (about 25 s of traffic), and the server answered some of them. `run_arm` writes only at the end of a pass, so **none of those responses was stored, printed or inspected**. The `B_P0` pass that counts is the single complete pass in window e1_w2.

Treating every 1.5B request as missing and running the full pass is the §4 resume rule applied to a pass with zero persisted rows.

## 3. GPU safety (§5)

**Shared 7B during the 7B stage:**
- 15-second monitor, 312 samples (`results/pt_runs/e1/service_monitor.tsv`, git-ignored).
- Running requests 0–8, waiting 0–6; KV cache ≤ 10.8 %.
- `request_success_total` rose by 33,006: our 33,000 requests (11,000 items × 3) plus 6 others.
- No other client was affected, and no reload or flush took place.

**Downtime of the shared 7B:**

| Window | Opened | Restored | Downtime | Outcome |
|---|---|---|---|---|
| e1_w1 | 23:35:55 | 23:36:58 | 62 s | aborted (1.5B OOM); plan trap restored the service |
| e1_w2 | 07:47:49 | 08:14:32 | 1,602 s (26.7 min) | complete |

Each window stayed far below the 60-minute limit, with a forced-restore watchdog at 55 min.
- The first window used the one approved window and could not complete safely, so the service was restored and the failure reported.
- The second window ran only after the user's separate approval.

**After e1_w2, verified twice:**
- by the window close script;
- independently from the workstation at 08:15 ET:
  - `/health` 200;
  - `/v1/models` = `Qwen/Qwen2.5-7B-Instruct` (`max_model_len` 4096);
  - a test completion answered;
  - 0 running requests, KV cache 0 %;
  - GPU 20,205 MiB (the post-restart idle level, identical to the last S-phase restores);
  - no 1.5B server left on port 8100.

**Startup config restored:** the original argv recorded at 22:08 (`--dtype float16 --max-model-len 4096 --gpu-memory-utilization 0.80 --enable-prefix-caching --enable-prompt-tokens-details`).

**gpu-node-2:** not accessed.

## 4. Runtime and cost

| Arm | Wall (s) | Prompt tokens (mean) | Latency A p50 / p95 (s) |
|---|---|---|---|
| 7B_P0 | 902 | 893 | 1.26 / 2.04 |
| 7B_P3T | 1,016 | 1,120 | 1.38 / 2.30 |
| 7B_Q2 | 897 | 882 | 1.26 / 2.09 |
| 7B_QC2 | 897 | 875 | 1.28 / 2.04 |
| 7B_GEPAN | 1,021 | 1,053 | 1.46 / 2.55 |
| B_P0 | 283 | 893 | 0.35 / 0.62 |
| B_L3 | 331 | 1,079 | 0.42 / 0.71 |
| B_P3 | 318 | 1,120 | 0.39 / 0.68 |
| SFT | 295 | 893 | 0.39 / 0.65 |
| GRPO_anc | 286 | 893 | 0.38 / 0.63 |

**Notes:**
- Latencies on the shared 7B include queueing at 8 concurrent requests. The 1.5B latencies were measured on a dedicated GPU, so the two families are not directly comparable.
- External spend: $0 (no Bedrock or other paid API).

## 5. Artifacts

**Committed:**
- `results/E1_freeze.json`, `results/E1_analysis.json`, `results/E1_generalization.json`, `results/E1_audit.json`.
- The registered code in `paper1-post-training/skills/e1_*.py`.
- `scripts/e1_run.sh` and the plans `scripts/gpu/plans/e1_w{1,2}.plan` / `_jobs.txt`.

**Preserved locally, git-ignored with all earlier run outputs (`results/pt_runs/`):**
- the raw sealed predictions, `results/pt_runs/e1/sealed/*.confirm3.jsonl`, and `SEALED.json`, with timestamps and per-arm metadata;
- `run.log` and the service monitor;
- the window logs `e1_w1/`, `e1_w2/`.

The raw rows contain confirm3 request ids and model outputs, and the node logs contain host paths.
