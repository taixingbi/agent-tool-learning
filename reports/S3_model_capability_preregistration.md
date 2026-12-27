# S3 — Model capability and agent-side prompt optimization: preregistration

**Decision:** D-100. Written, hashed (`results/S3_freeze.json`) and pushed **before any S3 7B output existed**.

**Question:** does the effectiveness of agent-side routing-prompt optimization depend on model capability? Or are the S2 negative results ([S2R_pilot_results.md](S2R_pilot_results.md)) specific to the tested 1.5B routers?

## 1. Scope (as approved)

**What runs:** inference only, on the **shared** Qwen2.5-7B-Instruct vLLM service on gpu-node-1 (port 8000).

**Excluded:**
- No downtime, reload or restart.
- No gpu-node-2.
- No training.
- No Bedrock or other paid API call.
- No new prompt optimization; the six prompts are the frozen S2 files.
- No tool-description change.
- No confirm2 or confirm3 evaluation.
- No Paper 2 work; N9 stays paused.

**Access:**
- **Path:** an ssh tunnel (`127.0.0.1:18000` → node `127.0.0.1:8000`), the same path as the 2026-12-26 7B UTRB run.
- **Bounded concurrency:** 8 client workers, each sending its two requests in sequence, so at most 8 S3 requests are in flight. That matches the earlier shared-7B run.

## 2. Matrix

**Design:** six frozen prompts × three models, on UTRB-v1, the same 2,840 items (568 requests × K 5/10/20/50/100), joint + forced.

| Prompt | sha256 (prefix) | 1.5B base | 1.5B SFT | 7B |
|---|---|---|---|---|
| P0 original R_name | 54d6a648 | S2 rows (reused) | S2 rows (reused) | **new** |
| P1 structured routing skill | ff2227ae | reused | reused | **new** |
| P2 generic length-matched rewrite | 7ca8f325 | reused | reused | **new** |
| P3 single error-driven rewrite | 9042d64a | reused | reused | **new** |
| P4 optimized skill (= P1, byte-identical) | ff2227ae | reused | reused | **new** |
| P4-flat (P4 as one paragraph) | 179f5281 | reused | reused | **new** |

**Reused rows:**
- The 12 S2 1.5B row files are reused unchanged.
- Each is checked against the sha256 recorded when it was collected (`SEALED.json`); the check is recorded in the freeze.

**P1 and P4 are byte-identical.** Their 7B cells are one prompt run twice: they measure serving noise, not two methods.

**Inputs held fixed:** only the agent-owned system message differs between arms.
- The P0 cell uses the default `C.render(R_name)`, as in S2.
- Every other arm uses `s2_prompt.render_s2`; its user message is byte-identical to R_name (tested).
- The tool catalogue, candidate order, labels, parser, decoding settings and protocol are the S2 ones.

**Single call; requests per item:**
- **Request A:** greedy, 32 tokens, top-20 first-token log-probs.
- **Request B:** decoding constrained to the candidate names, giving the forced choice.

**Rendering:** prompts are rendered with the tracked 1.5B tokenizer. The served 7B snapshot `a09a3545` has the identical `tokenizer.json`, vocabulary, merges and chat template (sha256 checked on the node). The 7B therefore receives exactly the token sequences that the 1.5B cells received.

**Development data:** the 7B also runs on V2g, the S2 validation set (1,274 items; authorized development data; disjoint from UTRB-v1 and confirm3). It runs with request A only, for P0, P4, P2, P3 and P4-flat. These rows serve only to fit matched-call-rate thresholds.

**Reproducibility reference:** the 2026-12-26 7B R_name run, `utrb7b`, sha256 `c876a96a…`, contains all 2,840 items. It is compared with the new 7B P0 cell to measure cross-day serving drift. It is not used as a cell.

## 3. Primary and secondary contrasts

All contrasts are on UTRB-v1 joint accuracy (pp), computed as paired differences on identical items.
- **CIs:** request-clustered bootstrap, 568 clusters, 4,000 resamples, seed 93001 (the S1 / S2 estimator).
- **Multiplicity:** Holm over the 9 registered contrasts (primary included).

| ID | Contrast | Role |
|---|---|---|
| **C1** | **P4 − P0, 7B** | **primary** |
| C2 | P1 − P0, 7B | secondary |
| C3 | P2 − P0, 7B | secondary (H1: imperfect length / generic-rewrite control) |
| C4 | P3 − P0, 7B | secondary |
| C5 | P4 − P2, 7B | secondary (beyond the generic-rewrite control) |
| C6 | P4 − P4-flat, 7B | secondary (H5 organization) |
| **I1** | (P4 − P0)₇B − (P4 − P0)₁.₅B base | **key secondary: model × prompt interaction** |
| I2 | (P2 − P0)₇B − (P2 − P0)₁.₅B base | secondary (H1 interaction) |
| I3 | (P4 − P0)₇B − (P4 − P0)₁.₅B SFT | secondary |

**Interaction estimator:** each interaction is a difference of paired differences, computed per item and resampled by request. All three models are scored on the same items.

**Every contrast also reports its components:**
- NO_CALL accuracy, correct-tool accuracy and forced-choice accuracy;
- missed-call, unnecessary-call, wrong-tool and invalid rates;
- call rate, by-K values, items fixed and broken, and the negative-flip rate.

**Descriptive only (not tested):**
- every arm − P0 for every model;
- all-arm interactions against base and against SFT;
- the serving-noise pairs (P4 vs P1 7B; P0 7B vs `utrb7b`);
- subgroups;
- efficiency.

**Thresholds:**
- **Minimum meaningful effect (MME):** +3.0 pp joint, as in S2.
- **Regression tolerances for P4 vs P0 on 7B,** all required for an improvement claim:
  - correct-tool CI lower bound > −2.0 pp;
  - forced-choice difference ≥ −2.0 pp;
  - invalid-output difference ≤ +1.0 pp;
  - missed-call difference ≤ +3.0 pp.

**Precision:** the S2 C1 interval half-width was about 1.7 pp; the 7B C1 interval should be about the same. An interaction interval is roughly √2 wider, about ±2.4 pp. That is enough to separate "no harm" from the 1.5B base effect (−2.68 pp) only if the true difference is large. A non-significant interaction is **not** read as equivalence.

## 4. Hypotheses and how each is measured

**H1 — Instruction sensitivity.**
- **Measures:** C3 and I2, with C2 and C4 alongside.
- **Caveat:** P2 is an *imperfect* length control. It also adds one mild policy sentence. No causal prompt-length claim is made, because there is no controlled length ablation.

**H2 — Call propensity versus decision quality.** Measured per cell:
- NO_CALL accuracy, correct-tool accuracy, unnecessary-call rate, missed-call rate, forced choice and call rate;
- the AUROC of S1 = log P(call) − log P(NO_CALL) on tool vs NO_CALL items, with the difference vs P0 on 7B for P4, P2, P3 and P4-flat (1,000 request-level resamples).

Matched call rate:
1. τ is fitted on **7B P0's V2g rows** so that P0's V2g call rate equals the arm's V2g greedy call rate.
2. On UTRB-v1, P0 then calls iff S1 ≥ τ, using P0's forced-choice tool.
3. The arm is compared with this matched P0.

Thresholds come from development data only.

On 7B, P(NO_CALL) often falls outside the top-20 first-token log-probs. In the 2026-12-26 run, 1,216 of 3,000 rows had `p_nc = 0`. For those rows S1 is floored, and their ranking comes from P(call) alone. The truncated share is reported per cell.

**H3 — Tool discrimination.** P4 − P0 and per-arm joint and forced choice are reported for:
- K;
- track: seen tool, unseen tool, unseen family, NO_CALL;
- the UTRB-v1 ambiguity flag;
- high density;
- a similar distractor present (`density70` > 0);
- error categories (wrong tool split by similar distractor present or absent).

**H4 — Cross-model transfer.**
- **What is tested:** the prompts were optimized for 1.5B base and are only *transferred* to 7B.
- **Possible results:** a negative or null result is a failure of transfer. It does **not** show that a prompt optimized for 7B would fail.
- **Error attribution:** 1.5B base P0 errors fixed by the prompt, by SFT, or by the 7B.

**H5 — Instruction organization.**
- **Measures:** C6, invalid outputs, prompt tokens and latency, comparing P4 with P4-flat.
- **Caveat:** the two inputs differ in their actual text: numbered titled sections versus one paragraph, 298 versus 263 tokens. Any difference is attributed to the format difference between those two inputs, not to modularity in general.

**Capability caveat:** 1.5B and 7B are two checkpoints. They differ in pretraining compute and possibly in data as well as in size. No observed difference is attributed causally to model size.

## 5. Efficiency and shared-service measurement

**Per cell:**
- prompt tokens and output tokens (mean and p95);
- request-A latency p50 / p95 under the run's concurrency;
- throughput (rows / s, from the `pt_eval` wall time);
- invalid outputs.

**Latency probe (`s3_latency.py`):**
- **Sample:** the requests with sha256("s3lat:" + pid) mod 10 = 0, all five K each.
- **Method:** request A only, one request in flight. The six prompts are sent back to back per item, in an order rotated by item index.
- **Recorded:** latency, prompt tokens, `cached_tokens` and completion tokens.
- **Caveat:** prefix caching is on in the shared service, so the probe measures warm-cache latency. Uncached prompt tokens are reported separately.

**Shared-service impact:**
- A background monitor polls `/metrics` (requests running and waiting, KV-cache use) every 15 s.
- Each cell records the server's request-count delta (which exposes other users' traffic), prefix-cache deltas, and health before and after.

## 6. Registered outcome mapping (`s3_analyze.decide`)

**Outcome A — meaningful improvement on 7B.** All of:
1. C1 ≥ +3.0 pp, with CI lower bound > 0 and Holm p < 0.05;
2. C5 CI lower bound > 0 (P4 beats the generic rewrite);
3. better decisions: the matched-call-rate difference CI lower bound > 0, **or** the AUROC difference CI lower bound > 0;
4. all regression tolerances in §3 met.

**Otherwise, when C1's CI upper bound is below +3.0 pp** (a meaningful improvement is excluded):
- **Outcome B — less harm, no improvement:** the I1 CI lower bound > 0. 7B is less harmed than 1.5B base, but there is no meaningful improvement.
- **Outcome C — no meaningful improvement and no evidence of reduced harm:** I1's CI includes 0 or is below it.

**Otherwise — INCONCLUSIVE:** the meaningful effect can neither be claimed nor excluded.

**Reading the outcome:**
- Statistical non-significance is never read as equivalence.
- B and C are both "no meaningful benefit from the transferred prompts". They differ only in whether the 7B is shown to be more robust.

## 7. Run order and stopping criteria (`scripts/s3_run.sh`)

**Order:**
1. UTRB-v1 cells: P0, P4, P2, P3, P1, P4-flat.
2. V2g cells: P0, P4, P2, P3, P4-flat.
3. The latency probe.

**No interim peeking:** `pt_eval` writes UTRB rows into `sealed/` and prints only counts and timing. No accuracy is computed until all cells are collected. Results never stop the run early.

**Stop, saving completed cells, if:**
- the service health is not 200 (re-checked once after 20 s) before a cell;
- `pt_eval` exits non-zero;
- more than 1 % of a cell's rows are skipped;
- the total time cap of 150 min is reached (the remaining cells are reported, not run).

**Other users' load:** if other users have queued requests, the driver waits, up to 10 min per cell.

**Stopping at the end:** the run never stops, reloads or reconfigures the service. Health is verified at the end.

## 8. Integrity

**Reused files:** the reused 1.5B rows and the 2026-12-26 7B run are seal-checked and hashed in the freeze.

**Unchanged:**
- **Catalogue:** the S2 manifest `results/S2_catalogue_hashes.json`, re-checked by `tests/test_s2.py`.
- **UTRB-v1:** the manifest hash.
- **The prompts.**

**Not read:**
- confirm2 and confirm3 are never read;
- UTRB-v1 errors are not used to change any prompt; no prompt is changed.

**Predictions:** the row files are gitignored, as in S1 and S2. Their sha256 hashes are committed in `results/S3_analysis.json`.
