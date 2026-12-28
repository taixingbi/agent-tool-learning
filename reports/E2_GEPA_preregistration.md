# E2 — Established prompt-optimizer baseline (GEPA) on Qwen2.5-7B: preregistration

**Decision:** D-103.

**Freeze discipline:**
- This document, the code (`e2_common.py`, `e2_gepa.py`, `e2_post.py`, `e2_screen.py`, `e2_analyze.py`, `e2_freeze.py`, `scripts/e2_run.sh`), the pinned environment and the data splits are hashed in `results/E2_freeze.json`. They are committed and pushed **before the registered GEPA run**.
- The two compatibility smoke tests (O2m only; candidates discarded; `reports/E2_GEPA_feasibility.md`) precede this freeze.
- After selection, the final prompts are frozen in `results/E2_prompts_freeze.json`, committed and pushed **before** UTRB-v1 screening. `e2_screen.py` refuses to run if any prompt hash differs.

**Question:** can an established reflective prompt optimizer (GEPA) improve Qwen2.5-7B's tool-routing accuracy beyond:
- the original prompt;
- a calibrated decision threshold;
- the S4 model-specific prompts;
- a clean length-matched generic control?

No outcome is assumed.

## 1. Frozen interface (unchanged from S2–S4, hash-verified)

**Model:**
- Qwen/Qwen2.5-7B-Instruct @ `a09a3545`, on the **shared** vLLM 0.17.1 service on gpu-node-1.
- fp16; max-model-len 4,096; prefix caching on.
- Not restarted or reloaded.

**Unchanged:**
- third-party tool names and identifiers, descriptions, schemas;
- candidate sets and their order;
- labels;
- the output protocol;
- decoding;
- the single-decision task: no arguments, no tool execution, no extra reasoning stages, no multi-agent orchestration.

**What GEPA may change:** only the agent-owned routing instructions.

**Rendering:**
- The rendered system message is **normalize(component) + " " + P0's protocol sentence** ("*Do not answer the request, do not explain, and do not write arguments: output only one tool name or NO_CALL.*").
- `normalize` removes verbatim copies of that sentence, so it appears exactly once.
- The seed component is P0 without that sentence, so the seed renders **byte-identically** to P0.

## 2. GEPA configuration (registered)

| Setting | Value |
|---|---|
| Implementation | `gepa==0.1.4` (official, MIT), core `gepa.optimize`, custom `GEPAAdapter`; environment `.venv-gepa` pinned by `requirements-e2.txt` |
| Target model | the shared 7B, request A of S4 (greedy, 32 tokens, top-20 log-probs) |
| Reflection model | **the same shared 7B**, `/v1/chat/completions`, temperature 0.6, top-p 0.95, top-k 20, ≤ 1,024 output tokens (capped by the 4,096-token context), seed 5001 + call index |
| Optimized component | `routing_instructions` (one component) |
| Metric (GEPA objective) | per item 1 if the routing decision is correct (correct tool or correct NO_CALL), else 0. GEPA's mean over D_pareto = joint accuracy, the same task objective as S2–S4 |
| Feedback μ_f | the request, the number of offered tools, the relevant offered tools (gold and chosen, with descriptions), the router's output and a one-sentence verdict (`e2_common.feedback`) |
| Reflection meta-prompt | GEPA's default template **verbatim except its fourth paragraph**, replaced by a generality constraint (`E2_PARAGRAPH`; reason in feasibility §5, Finding 1). Template sha256 in the freeze |
| Candidate selection | `pareto`, instance frontier |
| Reflection minibatch | 3, `epoch_shuffled` |
| Module selector | `round_robin` (single component) |
| Merge | off (`use_merge=False`; the paper's "GEPA" row; merge needs more than one component to recombine) |
| Acceptance | `strict_improvement` on the minibatch (default) |
| Other | `skip_perfect_score=True`, `perfect_score=1.0`, `val_evaluation_policy=full_eval`, `cache_evaluation=False`, `raise_on_exception=False`. **GEPA seed: 0. One run.** |
| Prompt-length constraint | whole system message 40–600 tokens (P0 = 81; S2 P3 = 308) |
| Content constraints (adapter) | A candidate is rejected before use (score 0 on every item, no model call) if it contains any of the following: a registry identifier-like tool name; a tool name shown in feedback (identifier-like as substring, plain names of ≥ 9 characters as whole words); a 5-gram copied from any O2 / V2 / UTRB request or registry description; a digit (list numbering allowed); a quoted value of ≤ 3 words other than NO_CALL; a request for reasoning in the answer; a duplicated sentence; text outside the length band |

**GEPA's core search is not modified.** In particular, no S4-style gate is inserted into the search.

## 3. Data (authorized; contamination-checked in the freeze)

| Set | Items / requests | Role |
|---|---|---|
| **O2m** | 2,026 / 1,426 | GEPA trainset (D_feedback: minibatch reflection); development rows for the calibration fits |
| **D_pareto** (part of V2g) | 300 / 190 (80 NO_CALL + 110 tool requests × K = 20 / 100) | GEPA valset (Pareto tracking; GEPA's own final choice) |
| **V2g-H** (rest of V2g) | 974 / 616 | deployability check (protected metrics) **after** GEPA; never seen by GEPA |
| **UTRB-v1** | 2,840 / 568 | screening only, after the prompt freeze; never optimization or selection feedback |
| **confirm3** | — | not read |

- **The split:** D_pareto and V2g-H are a deterministic request-level split of V2g (`split_v2g`, seed 2027, sha256 ordering).
- **V2g's prior use:** V2g was the S4 gate set, so it is development data, not untouched.

## 4. Budget, stopping rules and serving safety

**Smoke tests (done):**
- 402 metric calls in total (201 + 201), on O2m only.
- They count toward the 10,000-call total cap.

**Stage 1:**
- `max_metric_calls = 5,000`.
- Concurrency: 8 workers, reduced to 4 if other clients' traffic exceeds 2 % of an evaluation's requests.

**Registered extension:** the same `run_dir` is resumed up to `max_metric_calls = 9,500` (total with smoke tests ≤ 10,000) **if and only if both** hold:
1. stage 1 ended on its metric-call budget (not on time or health);
2. a new best D_pareto candidate was discovered after metric call 3,500 of stage 1, i.e. GEPA was still improving.

Otherwise there is no extension, and the budget is not increased further without approval.

**Stops:**
- **Wall-clock:** 6 hours in total over both stages (`TimeoutStopCondition`).
- **Service health:** a graceful stop if `/health` fails twice in a row, or if more than 5 % of an evaluation's rows are skipped.
- **Shared-service etiquette:** the service is never restarted or flushed, and concurrency is reduced if other clients are affected.

**External API spend:** $0.

**Accounting:**
- metric calls;
- target requests and their prompt and output tokens;
- reflection requests and their tokens;
- wall time;
- a 15-second monitor of vLLM running and waiting requests, KV-cache use, request and token counters;
- GPU utilization and memory (every 60 s).

## 5. Final-prompt selection (validation data only)

1. **GEPA-native:** GEPA's returned candidate, i.e. the best mean score on D_pareto.
2. **Deployability check** (distinct from GEPA's objective; protected-metric regression):
   - **Candidates checked:** the native candidate first, then the next candidates in D_pareto order, up to 5 in total.
   - **Evaluation:** each is evaluated in full (requests A, B, C) on **V2g-H**, against P0's S4 rows on the same items.
   - **Pass condition:** the first candidate with all of:
     - NO_CALL accuracy ≥ P0 − 2 pp;
     - correct-tool accuracy ≥ P0 − 2 pp;
     - forced choice ≥ P0 − 2 pp;
     - missed-call rate ≤ P0 + 2 pp;
     - invalid rate ≤ P0 + 1 pp.
   - **Result:** that candidate is the **GEPA arm**.
   - **If none passes:** GEPA = GEPA-native, flagged "no deployable candidate".
   - **If GEPA ≠ GEPA-native:** GEPA-native is also screened, descriptively (arm GEPAN).
3. **Development rows for GEPA-Cal:** the GEPA prompt's rows (A, B, C) on O2m and D_pareto, plus its V2g-H rows.
4. **No UTRB-v1 information is used** at any step.

## 6. Arms (identical 2,840 UTRB-v1 items)

| Arm | Definition | Rows |
|---|---|---|
| **P0** | original routing prompt | S4 (reused) |
| **P0-Cal** | P0, call iff S\* ≥ τ₀, then its forced-choice tool, else NO_CALL. τ₀ maximizes P0's joint accuracy on O2m ∪ V2g (the S4 threshold) | derived |
| **Q1** | S4 one-shot model-specific rewrite | S4 (reused) |
| **Q2** | S4 concise routing skill | S4 (reused) |
| **Q3** | S4 gated optimization; text identical to P0, so it is not a separate arm (D6 is reported for completeness) | S4 (reused) |
| **QC** | S4 Q-Control. **Historical; flawed:** it contains the protocol sentence twice. Descriptive only (D1) | S4 (reused) |
| **P3T** | S2 P3 transferred (descriptive, D2) | S4 (reused) |
| **GEPA** | §5 | **new** |
| **GEPA-Cal** | the GEPA prompt with its **own** threshold τ_G, fitted the same way on the GEPA prompt's O2m ∪ V2g rows | derived |
| **QC2** | **clean generic length-matched control**. See below | **new** |
| **GEPAN** | GEPA-native, only if it differs from GEPA (descriptive, D4) | new (conditional) |

**QC2 details:**
- **Generator:** a rewrite of P0 by the same 7B: "clearer; exactly the same decision policy; no new criteria".
- **Length:** matched to the GEPA prompt within ± max(12 tokens, 10 %).
- **Protocol sentence:** appended exactly once. A duplicated sentence or any content-check failure is rejected.
- **Attempts:** ≤ 5 (seeds 4501–4505), with S4's generator system prompt and sampling.
- **If no attempt is in the length band:** the closest-length content-clean attempt is used, and the miss is reported.
- **Order:** generated after GEPA's selection, before the prompt freeze.

**Identical texts:** a frozen E2 prompt identical to an existing arm is not re-run; that arm's rows are used.

**Why reusing S4 rows is valid:** P0's S4 rows were re-scored for this purpose. The 258 P0 rows evaluated in the smoke tests had **0** decision disagreements with S4.

## 7. Metrics (every arm, as S4)

**Rates and accuracies:**
- joint accuracy, NO_CALL accuracy, correct-tool accuracy, forced choice;
- unnecessary-call, missed-call, wrong-tool and invalid rates;
- call propensity.

**Call-score separation:** AUROC of the **exact** call score S\* = log(1 − P(NO)) − log P(NO), from request C's prompt log-probs (the S4 method).

**Efficiency:** prompt, output and cached tokens; latency.

## 8. Statistical analysis (`e2_analyze.py`, registered)

**Estimator:** paired request-clustered bootstrap (568 clusters, 4,000 resamples; the `s1_analyze` seed).

**Multiplicity:** Holm over the six registered contrasts:

| ID | Contrast | Role |
|---|---|---|
| **C1** | **GEPA − P0** | **primary** |
| **C2** | **GEPA − P0-Cal** | **critical secondary** |
| C3 | GEPA − Q1 | secondary |
| C4 | GEPA − Q2 | secondary |
| **C5** | **GEPA − QC2** (clean control) | **critical secondary** |
| C6 | GEPA-Cal − P0-Cal | secondary |

**Descriptive, not in Holm:** D1 GEPA − QC (S4, flawed); D2 GEPA − P3T; D3 QC2 − P0; D4 GEPAN − P0; D5 GEPA-Cal − GEPA; D6 GEPA − Q3.

**Components of every contrast:** NO_CALL, correct tool, forced choice, missed, unnecessary, wrong, invalid, call rate, by K, fixed and broken.

**Propensity vs discrimination (mandatory):**
- **Matched call rate:** P0 thresholded on S\* (threshold from P0's V2g rows) to the GEPA prompt's **V2g** call rate (D_pareto + V2g-H), compared with GEPA on UTRB-v1.
- **Discrimination measures:** exact-score AUROC differences vs P0 (bootstrap CI), and forced choice (tool discrimination at a fixed call decision).
- **Missed calls:** the missed-call component of C1.
- **What calibration cannot correct:** the GEPA × P0-Cal correctness cross-table, i.e. what GEPA fixes that P0-Cal does not, and the reverse.

**Subgroups (reported, not tested for the decision):**
- K ∈ {5, 10, 20, 50, 100};
- ambiguous vs unambiguous;
- high-density;
- track.

**Minimum meaningful effect:** 3 pp joint, as in S2–S4.

**Protected-metric tolerance:** 2 pp (NO_CALL accuracy, correct tool and forced choice may not drop by more; missed-call rate may not rise by more).

## 9. Power (computed before the run from S4's UTRB-v1 rows)

**Paired SE of S4 prompt variants vs P0:**

| Arm vs P0 | Paired SE (request-clustered) | Discordant items |
|---|---|---|
| Q1 | 0.53 pp | 181 |
| Q2 | 0.44 pp | 145 |
| QC | 0.47 pp | 154 |
| P3T | 0.50 pp | 174 |

**Minimum detectable effect** (80 % power, two-sided α = 0.05 / 6, Holm's strictest step): **1.5–1.8 pp**.

**If GEPA changes more decisions:**
- The SE grows roughly with √(discordant items).
- The MDE stays below 3 pp up to about 500 discordant items (≈ 18 % of items).
- The realized SE and MDE will be reported. If C1's interval is too wide to exclude 3 pp, the outcome cannot be NO-GO.

## 10. Decision rules (registered; `e2_analyze.decide`)

**Adequacy flags (implementation and budget):**
- **A1:** stage 1 used ≥ 4,500 metric calls without a health stop.
- **A2:** ≥ 3 non-seed candidates entered GEPA's pool.
- **A3:** ≥ 50 % of evaluated proposals passed the content checks.

**GO** — all of:
- C1 ≥ +3 pp, CI > 0, Holm p < 0.05;
- C2 CI > 0 (beyond calibrated P0);
- C5 CI > 0 (beyond the clean control);
- protected metrics in C1 within 2 pp;
- GEPA − P0 at matched call rate CI > 0.

GEPA would then be carried into the proposed confirm3 matrix as a positive candidate.

**INCONCLUSIVE** — not GO, and any adequacy flag fails (an implementation, budget or reflection limitation).

**CONDITIONAL GO:**
- **Case 1:** C1's CI upper bound < 3 pp, C1 CI > 0, and the arm also beats P0-Cal and QC2 within protected tolerances (a small real gain); or
- **Case 2:** C1's CI upper bound ≥ 3 pp and C1 CI > 0, but not all GO criteria are met.

The remaining uncertainty is stated.

**NO-GO** — adequate run, C1's CI upper bound < 3 pp, and not CONDITIONAL GO. It is reported **for this configuration** only: GEPA 0.1.4, a 7B reflector, the registered meta-prompt, 5,000–9,500 calls, one seed and UTRB-v1. It is not generalized to other GEPA configurations, reflection models or optimizers.

**INCONCLUSIVE** — otherwise (e.g. C1's CI spans both 0 and 3 pp).

**Subgroups:** they are descriptive and **do not change** the registered outcome. A subgroup-specific benefit with CI > 0 is reported as remaining uncertainty, to be tested in a confirmation.

## 11. Checks on every candidate (logged)

Each candidate is checked for:
- output-protocol preservation (the protocol sentence exactly once; no instruction to add text);
- benchmark-answer leakage and request-specific memorization (tool-name, 5-gram, digit and quote checks; plus a manual audit of the final candidates);
- unauthorized tool-description changes (impossible by construction: only the system message changes);
- unsupported tool functionality and extra inference requirements (reasoning-request check; manual audit).

## 12. Screening status

- **What UTRB-v1 is:** a development-era screening benchmark, already inspected in S1–S4. E2 results on it are **screening**, never independent confirmation.
- **confirm3:** sealed and not read. An E1 confirmation protocol is **proposed only** (`reports/E1_confirm3_proposed_protocol.md`) and waits for approval.

## 13. Deliverables

**Reports:**
- `reports/E2_GEPA_{feasibility,preregistration,optimization_history,screening_results,call_propensity_analysis,efficiency,research_decision}.md`
- `reports/E1_confirm3_proposed_protocol.md`

**Results:**
- `results/E2_{freeze,prompts_freeze,optimization_log,post_log,analysis,screen_meta}.json`

**Prompts:** `paper1-post-training/skills/prompts/e2/*.txt`

**Manuscript:** an E2 evidence supplement, in a new version directory (v1.0 is not modified).
