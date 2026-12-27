# S4 — Model-specific agent prompt optimization on Qwen2.5-7B: preregistration

**Decision:** D-101.

**Freeze discipline:**
- This document, the code and the parameters are frozen in `results/S4_freeze.json`, then committed and pushed **before any candidate prompt or S4 output exists**.
- The final prompts are frozen again in `results/S4_prompts_freeze.json`, committed and pushed **before** the UTRB-v1 screening. `s4_screen.py` refuses to run if any prompt hash differs from that freeze.

**Question:** can optimizing the agent-owned routing instructions with Qwen2.5-7B's *own* failure feedback improve its routing beyond its original prompt **and** beyond a calibrated decision threshold?

## 1. Scope and frozen interface

**What runs:**
- Inference only, on the **shared** vLLM Qwen2.5-7B-Instruct service on gpu-node-1. It is the same snapshot and flags as S3 (snapshot `a09a3545`; fp16; max-model-len 4096; prefix caching on).
- The same 7B is the target router **and** the prompt optimizer.

**Excluded:**
- No training.
- No downtime, reload or restart.
- No gpu-node-2.
- No paid API.
- No confirm3.
- No Paper 2; N9 stays paused.

**Unchanged and hash-verified:**
- tool names and identifiers, descriptions, schemas, candidate sets and their order, labels (S2 catalogue manifest `results/S2_catalogue_hashes.json`, re-checked by `tests/test_s2.py`);
- the model and its serving configuration;
- the output protocol;
- the single-decision task.

**What may change:** only the agent-owned system message, through `s2_prompt.render_s2` (P0 uses the default R_name render, byte-identical).

**Output protocol:** every S4 prompt ends with P0's own protocol sentence, *"Do not answer the request, do not explain, and do not write arguments: output only one tool name or NO_CALL."* The decoding is unchanged.

## 2. Data (authorized; contamination-checked)

| Set | Items / requests | Role |
|---|---|---|
| **O2m** | 2,026 / 1,426 (826 NO_CALL + K = 20 / 100 of 600 tool requests) | **optimization feedback only** (errors shown to the optimizer); P0-Cal fit (with V2g) |
| **V2g** | 1,274 / 806 (338 NO_CALL + K = 20 / 100 of 468 tool requests) | **validation gate** (candidate acceptance) and matched-call-rate thresholds; P0-Cal fit (with O2m) |
| **UTRB-v1** | 2,840 / 568 | **screening only** (after the prompt freeze); never optimization feedback |

**Contamination checks** (recomputed in the freeze, all 0):
- O2m vs V2g, by pid and by normalized text;
- O2m ∪ V2g vs UTRB-v1, by pid and by text.

**confirm3:** O2m and V2g are unchanged subsets of S2's O2 and V2 (sha256 re-verified against `results/S2A_data_audit.json`). That audit found 0 pid and 0 text overlap with confirm3. S4 does not read confirm3.

## 3. Measurement (every evaluation, every arm)

Each item gets three requests. At most 8 items are in flight; this drops to 4 if other clients' traffic exceeds 2 % of S4's requests during an evaluation.
- **A:** greedy, 32 tokens, top-20 first-token log-probs, giving the decision. This is S2 / S3 request A.
- **B:** decoding constrained to the candidate names, giving the forced choice.
- **C (new; fixes the S3 limitation):** prompt log-probs of *[rendered prompt + the token "NO" (id 8996, the first token of NO_CALL)]*. This gives the **exact** log P("NO" | prompt) at any rank.
  - **Score:** the call score is S\* = log(1 − P(NO)) − log P(NO).
  - **Validation:** checked against the top-20 value where the "NO" token is in the top 20: identical (top-20 P(NO_CALL) also counts other prefix tokens such as "N", so it can differ slightly).
  - **Missing values:** recorded as missing and never imputed.
  - **Comparison:** the S1-style top-20 AUROC is reported for P0 alongside, to show the S3 limitation.

**Metrics reported per evaluation:**
- joint, NO_CALL and correct-tool accuracy;
- forced choice;
- unnecessary-call, missed-call, wrong-tool and invalid rates;
- call propensity;
- AUROC of S\*;
- prompt, output and cached tokens;
- latency of A and C.

## 4. Experimental arms

| Arm | Definition | Optimizer input | Token budget (whole system prompt) |
|---|---|---|---|
| **P0** | original R_name prompt (81 tokens) | — | — |
| **P0-Cal** | P0 with a calibrated decision: call iff S\* ≥ τ_cal, then the forced-choice tool, else NO_CALL. τ_cal maximizes P0's joint accuracy on O2m ∪ V2g (development data only; ties go to the smallest τ). No new inference. | — | — |
| **P3-Transfer** | the frozen S2 P3 (developed on 1.5B errors) | — | 308 |
| **Q1** | one whole-prompt rewrite of P0 by the 7B from the 7B's own P0 errors on O2m (counts plus up to 8 examples per category); one pass, no gate | O2m errors | 40–200 |
| **Q2** | a concise 7B-specific routing skill: four to six general rules from the 7B's O2m error-category **counts only** (no examples) | category counts | 40–160 |
| **Q3** | validation-gated iterative optimization (§5) | O2m errors of the current version | 40–200 |
| **Q-Control** | a generic rewrite of P0 by the 7B ("clearer; same decision policy; no new criteria"), length-matched to the final Q3 (± max(12 tokens, 10 %)); generated **after** Q3 is final | — | matched |

**Generation:**
- **Model and settings:** the served 7B via `/v1/chat/completions`, temperature 0.7, top-p 0.9, max 450 tokens.
- **Seeds:** Q1 4101, Q2 4201, Q-Control 4301, Q3 candidate *j* of round *r* 4401 + 10*r* + *j*; a retry adds 1.
- **Optimizer system prompt:** frozen in the freeze.
- **Content checks** (S2 checks, at most 2 corrective retries). The prompt must contain:
  - no specific tool names (the registry's identifier-like names, plus the names shown in examples);
  - no 5-grams copied from any O2 / V2 / UTRB request or registry description;
  - no digits;
  - no quoted values except NO_CALL;
  - no request for reasoning in the answer;
  - nothing outside the token budget.
- **When generation fails:** an arm or candidate that fails all attempts is recorded as failed and not evaluated.

**GEPA is excluded.**
- **Budget:** its reflective-mutation and Pareto search needs many rollouts and candidates. The registered budget is at most 9 iterative candidates; at that budget GEPA reduces to a reflective edit loop equivalent to Q3.
- **Dependency:** no GEPA package is installed or vetted for this workload.

## 5. Q3 — validation-gated iterative optimization

**Start:** v0 = P0. Each candidate inserts **one** new general rule of 5–50 tokens before the protocol sentence. Accepted rules accumulate.

**Each round (exactly 3 rounds, unless the 210-minute stage cap is reached):**
1. Categorize the current version's O2m errors:
   - unnecessary call;
   - missed call;
   - wrong tool, similar (bge-m3 cosine ≥ 0.70 between gold and chosen);
   - wrong tool, other;
   - invalid output.
2. The **3 most frequent** categories are the targets, giving **3 candidates per round** and **≤ 9 in total**. For each target, the 7B sees the current prompt, the category description and count, and up to 6 O2m examples, then proposes one rule.
3. Evaluate every candidate on V2g against the current version. A candidate **passes the gate** iff:
   - joint ≥ current + 0.5 pp;
   - NO_CALL accuracy ≥ current − 1.0 pp;
   - correct tool ≥ current − 1.0 pp;
   - forced choice ≥ current − 1.0 pp;
   - missed-call rate ≤ current + 1.0 pp;
   - invalid ≤ current + 0.5 pp.
4. **Accept** the passing candidate with the highest V2g joint, at most one per round. Re-collect the new version's O2m errors for the next round.
5. **If none passes:** keep the current version. If no candidate is accepted in any round, **Q3 = P0** and the failed optimization is reported as such.

**Logging:** every candidate prompt, check result, V2g metric set, delta, fixed and broken count and decision is logged in `results/S4_optimization_log.json`.

**Gate versus success:** passing the V2g gate is validation-stage acceptance. It is **not** screening success, which is decided only on UTRB-v1 (§6).

**Known gate weakness (computed from S3's 7B V2g rows before S4):**
- A candidate's paired V2g joint difference has an SE of about 0.7 pp, so +0.5 pp is within noise. A null edit passes the joint part of the gate about 24 % of the time.
- The gate's protection therefore rests on the four protected metrics and on the independent UTRB-v1 screening.

## 6. Screening analysis (UTRB-v1, `s4_analyze.py`, registered)

**Items:** all arms run on the same 2,840 items.

**Estimator:** paired request-clustered bootstrap (568 clusters, 4,000 resamples, seed 93001).

**Multiplicity:** Holm over 8 contrasts.

| ID | Contrast | Role |
|---|---|---|
| **C1** | **Q3 − P0** | **primary** |
| **C2** | **Q3 − P0-Cal** | **critical secondary** |
| **C3** | **Q3 − Q-Control** | **critical secondary** |
| C4 | Q1 − P0 | secondary |
| C5 | Q2 − P0 | secondary |
| C6 | P0-Cal − P0 | secondary (what calibration alone buys) |
| C7 | Q3 − P3-Transfer | secondary (model-specific vs transferred) |
| C8 | Q-Control − P0 | secondary |

**Per contrast:** joint, NO_CALL, correct tool, forced choice, missed and unnecessary calls, invalid, call rate, by-K values, items fixed and broken.

**Also reported:**
- every arm against P0-Cal and against Q-Control;
- subgroups (K, track, ambiguous / unambiguous, high density; descriptive, uncorrected);
- error categories and P0 → arm transitions.

**Decision versus propensity (§7 of the brief):**
- the AUROC of S\* for every arm, and arm − P0 with a 1,000-resample CI;
- **matched call rate:** τ is fitted on P0's V2g S\* so that P0's V2g call rate equals the arm's V2g greedy call rate. On UTRB-v1, P0 then calls iff S\* ≥ τ, using its forced tool. The arm is compared with this matched P0.

**Compatibility checks:**
- **P0 and P3-Transfer** are re-run, because the S3 rows lack S\*. Their greedy and forced predictions are compared with the S3 rows (`results/pt_runs/s3/…`, hashed in the freeze).
- **The V2g P0 rows** are re-run for the same reason; the S3 V2g rows had no forced choice and no S\*.

**Efficiency:**
- prompt, output and cached tokens, and latency p50 / p95 per cell, at the run's concurrency;
- throughput (items / s);
- a concurrency-1 latency probe: the S3 subsample of 270 items, request A, distinct prompts only, order rotated;
- the optimizer's workload: chat calls and tokens, plus every evaluation's requests and wall time;
- the shared-service monitor: requests running and waiting, KV cache and GPU memory.

The shared cache is never flushed.

## 7. Thresholds, outcome mapping and power

**Thresholds:**
- **MME:** +3.0 pp joint.
- **Protected metrics** (C1, point estimates): NO_CALL accuracy, correct tool and forced choice each ≥ −2.0 pp; missed calls ≤ +2.0 pp; invalid ≤ +1.0 pp.

**Outcome mapping (`s4_analyze.decide`):**

**GO** requires all of:
1. C1 ≥ +3 pp, with CI lower bound > 0 and Holm p < 0.05;
2. C2 CI lower bound > 0 (beats calibrated P0);
3. C3 CI lower bound > 0 (beats the length-matched generic rewrite);
4. every protected metric within tolerance;
5. Q3 beats P0 at a matched call rate (CI lower bound > 0).

**Otherwise, when C1's CI upper bound is below +3 pp** (the MME is excluded):
- **CONDITIONAL GO** only if C1, C2 and C3 all have CI lower bound > 0 and the tolerances hold (a small but real improvement beyond both controls);
- else **NO-GO**.

**Otherwise, when C1's CI lower bound is above 0:** **CONDITIONAL GO** (meaningful-size improvement over P0 that is not clearly beyond calibration, the control or the tolerances).

**Otherwise:** **INCONCLUSIVE** (underpowered; never read as no effect).

**How the outcome is read:**
- A propensity-only change that calibration reproduces never supports expansion.
- Benefits confined to error categories are reported descriptively.

**Power (from S3's 7B UTRB-v1 rows, computed before S4):**
- **Primary contrast:** the paired SE of a 7B prompt-vs-prompt joint difference is 0.50 pp. The 80 %-power minimum detectable effect is 1.4 pp at α = 0.05 and 1.8 pp at the worst Holm level (α = 0.05 / 8). Power at 3 pp is ≈ 1.00.
- **Protected-metric SEs:** NO_CALL 1.00, correct tool 0.56, forced choice 0.54, missed calls 0.39 pp.
- **Detecting a 2 pp regression:** the probability is ≈ 0.64 for NO_CALL and ≈ 0.97 for correct tool. **The NO_CALL tolerance is underpowered**, and this is disclosed now.

## 8. Run plan and stopping rules (`scripts/s4_run.sh`)

**Stages:**
1. `a`: P0 on O2m and V2g, then the S4-A failure analysis.
2. `opt`: Q1, Q2, Q3, Q-Control, and validation of Q1, Q2, Q-Control, P3-Transfer and the final Q3.
3. **Freeze the prompts, then commit and push.**
4. `screen`: all arms on UTRB-v1, then the latency probe.
5. Analysis.

**Expected inference:**
- about 1 h for `a` plus the start of `opt`;
- about 2 h for `opt` (cap 210 min);
- about 1.7 h for `screen`.

**Stop and save completed work if:**
- health is not 200 (re-checked after 20 s) before an evaluation;
- more than 1 % of an evaluation's rows are skipped;
- the `opt` stage cap is reached (the remaining rounds are skipped and reported).

**Outcomes never stop a stage.** No UTRB-v1 accuracy is computed before every arm is collected.
