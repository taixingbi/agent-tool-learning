# ACL Tier 3 (ACL-6): preregistration

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Freeze.** This document and every file in `results/ACL6_freeze.json` were frozen and pushed **before any ACL-6 inference**:
- no optimizer run;
- no evaluation of the selection, calibration or holdout partitions.

A second freeze, `results/ACL6_prompt_freeze.json`, records the final prompts, the selection records and the calibration rows. It is committed and pushed **before the holdout is opened**. The holdout runner refuses to start without both freezes committed.

## 1. Questions and scope

**Research questions:**
- RQ1: strong prompt optimization;
- RQ2: intervention attribution;
- RQ3: prevalence shift;
- RQ4: conditional distribution shift;
- RQ5: hidden regressions;
- RQ6: robustness.

**Scope:**
- **Task:** single-decision tool routing, answering exactly one tool identifier or NO_CALL (condition R_name).
- **Fixed:** the D-107 Qwen2.5-1.5B-Instruct and Granite 3.1 2B Instruct base models and adapters, all used unchanged.
- **No training:** no SFT, GRPO or other training.
- **Optimized:** only the agent-owned routing instructions. Tool names, descriptions, schemas, candidate sets and labels are frozen.

## 2. Data (`acl6_build.py`; `reports/ACL6_dataset_and_contamination_audit.md`)

| Partition | Use | Requests | Items | Composition |
|---|---|---:|---:|---|
| `holdout` (**sealed**) | one-time evaluation | 492 | 2,952 | 100 seen-tool (gold is a D-107 training gold), 100 unseen-tool (U), 92 unseen-family (H, ≤ 12 per family), 200 NO_CALL (When2Call train 100, xLAM irrelevance 99, Glaive 1); each request × K ∈ {5, 20, 50} × construction {rand, hard} |
| `cal` | threshold calibration | 220 | 1,320 | 80 seen T, 40 U, 100 NO_CALL; the holdout grid |
| `sel` | prompt-candidate selection | 220 | 440 | 100 T, 40 U, 80 NO_CALL; one K per request, rand + hard |
| `opt` | GEPA feedback set | 360 | 360 | from the D-107 SFT training inputs (ACL-1 train_std / train_hn) |
| `pareto` | GEPA's D_pareto | 107 | 107 | the same source, request-disjoint from opt |

**Spent sets (historical analysis only):** UTRB-v1, confirm2, confirm3, the ACL-1 sealed holdout and the Tier 2 test splits.

**Holdout prevalence:** 200 of 492 requests are NO_CALL (40.7 %).

**Primary population (registered before any inference): the semantic-clean holdout.**
- **The finding:** the bge-m3 audit (`results/ACL6_contamination.json`) found requests that passed every lexical rule but have cosine ≥ 0.90 to a request:
  - 51 holdout requests to a checkpoint-training request (ACL-1 train inputs);
  - 23 to a project-history evaluation request (ACL-1 eval/dev, Tier 2 test/dev);
  - 66 in the union.
- **The rule:** the primary analysis excludes all 66.
  - **The primary population:** **426 requests**: 74 seen tool, 82 unseen tool, 84 unseen family and 186 NO_CALL (240 CALL), × 6 items each.
  - **The full 492-request holdout** is a registered sensitivity analysis.
  - Nothing is relabelled.

## 3. Arms

| Arm | Configuration |
|---|---|
| R0 | base model, P0 (frozen R_name prompt), native decision |
| R1 | R0 with the frozen D-107 S1 threshold (Granite 2.0744, Qwen 7.3874) |
| R2 | R0 with the S1 threshold fitted on `cal` (`fit_tau`: maximizes cal joint accuracy; the D-107 rule) |
| P1 | base + the better of {PNC = P0 + the project's hand-written NO_CALL rule; S2-P3, the D-107 transferred prompt}, by `sel` joint accuracy |
| R3 (P2) | base + the GEPA seed-0 prompt selected by the §5 rule |
| R3b (P3) | base + the GEPA seed-1 prompt selected by the §5 rule (independent optimization seed) |
| R3c | R3 with a cal-fitted threshold (secondary) |
| PN0 / PN1 | GEPA-native: each run's own best candidate on D_pareto (**descriptive**) |
| R4 / R5 | standard / hard-negative SFT adapters, seed 42, P0, native decision |
| R6 / R7 | R4 / R5 with cal-fitted thresholds |
| R4b, R5b, R6b, R7b | the same with the seed-43 adapters (replication) |

**P4 is not run.** A second optimizer is out of scope: JTPRO-style optimization rewrites tool descriptions, which are frozen here.

**Evaluation per arm:** joint (greedy + first-token logprobs) **and** forced choice (constrained over the candidate identifiers), on `cal` and `holdout`; joint only on `sel`.

## 4. GEPA protocol (`acl6_gepa.py`)

**Software:** official `gepa` 0.1.4, core `gepa.optimize`. One component, `routing_instructions`. The seed renders byte-identically to P0 (asserted in code).

**Reflection LM:**
- Qwen2.5-7B-Instruct, the cached snapshot of the shared model;
- served by this project in the window with vLLM on-the-fly FP8 weight quantization;
- 8,192-token context;
- temperature 0.6, top-p 0.95, top-k 20, max 1,024 new tokens;
- seed 109500 + 1000 × run seed + call index.

**Reflection meta-prompt:** GEPA's default, with paragraph 4 replaced by `ACL6_PARAGRAPH`. It contains no reference to an appended sentence.

**Configuration:**
- Pareto selection, instance frontier;
- minibatch 6, epoch-shuffled;
- round-robin, no merge;
- strict-improvement acceptance;
- `seed` ∈ {0, 1}.

**Score:** 0.9 · 1[correct routing decision] + 0.1 · P(correct call decision), where the probability is the call or NO_CALL share of the first-token probability mass.

**Budget per run:** 3,000 metric calls **or** 40 minutes wall clock, whichever comes first. The two seeds of a family run concurrently. **The budget is not increased** after seeing results.

**Validator** (a violating candidate scores 0 and cannot be accepted):
- whole system message 40–400 tokens;
- no registry identifier name or shown tool name;
- no 5-gram copied from S2/UTRB requests, registry descriptions or the ACL-6 opt/pareto requests and descriptions;
- no digit, no quoted value of ≤ 3 words;
- no request for reasoning;
- protocol sentence exactly once; no duplicated sentence;
- **format validator**: no request for any output beyond one identifier or NO_CALL.

**Smoke gate** (`acl6_smoke_gate.py`):
- **The run:** ≤ 150 metric calls, ≤ 12 min, feedback = opt, 24 Pareto items; development data only.
- **Pass:**
  - it finished;
  - ≥ 3 non-empty reflections;
  - ≤ 50 % reflection errors;
  - ≤ 25 % of proposals rejected for extra-output requests;
  - **no reflection containing "This is the selected tool"**.
- **On failure:** that family's GEPA is recorded as not run. There is no retry with a changed configuration.

**Recorded per run** (`results/ACL6_gepa_runs.json`):
- target calls;
- reflection calls;
- input and output tokens;
- proposed and accepted candidates;
- validator rejections by kind;
- wall time;
- candidate lengths;
- D_pareto scores;
- candidate hashes.

## 5. Candidate selection (`acl6_select.py`; `sel` partition only)

**Eligible:**
- validator-clean;
- `sel` invalid-output rate ≤ P0's + 1 pp;
- `sel` CALL accuracy ≥ P0's − 5 pp (missed-call tolerance);
- ≤ 400 tokens.

**P2 / P3:** for seed 0 / seed 1, the eligible non-seed candidate with the highest `sel` joint accuracy (ties: fewer tokens, then lower index).

**If it does not beat P0** on `sel` joint accuracy, the deployable choice is **P0**. The arm is then reported as "no improvement" and **not** as an optimized prompt. GEPA's native choice is still reported separately (PN).

**P1:** the better of PNC and S2-P3 by `sel` joint accuracy.

**Freeze:** all final prompts are frozen (`ACL6_prompt_freeze.json`, committed and pushed) before the holdout.

## 6. Thresholds

**Deployable:**
- frozen D-107 τ (R1);
- cal-fitted τ (R2, R3c, R6, R7, R6b, R7b);
- cal-derived **matched-call-rate** τ: the τ whose `cal` call rate equals `cal`'s CALL share.

**Descriptive only:**
- the prevalence-adjusted τ_p = τ_cal − log((1 − p)/p) + log((1 − π_cal)/π_cal), the Saerens-type log-prior shift, which assumes a calibrated S1;
- the retrospective oracle τ*(p) on holdout scores, as an upper bound;
- retrospective matched-call-rate curves on holdout scores, which are non-deployable.

Holdout labels are never used to choose a deployable threshold.

## 7. Hypotheses and primary contrasts (holdout; Holm over the ten primaries)

**Minimum meaningful effect:** +3 pp accuracy, +3 AUROC points.

**Missed-call regression tolerance:** an increase of **5 pp** in the missed-call rate on CALL items (or a CALL-accuracy drop of 5 pp) is a *material* regression.

| ID | Hypothesis | Family | Contrast (y − x) | Metric | Direction / threshold |
|---|---|---|---|---|---|
| H1q_forced | H1 | Qwen | R3 − R0 | forced-choice tool accuracy (CALL items) | + / 3 |
| H1q_auroc | H1 | Qwen | R3 − R0 | call-score AUROC (S1, CALL vs NO_CALL) | + / 3 |
| H1g_forced, H1g_auroc | H1 | Granite | the same | | + / 3 |
| H2q_bal, H2g_bal | H2 | both | R6 − R2 | joint accuracy at NO_CALL prevalence 0.5 (reweighted) | + / 3 |
| H3q_miss, H3g_miss | H3 | both | R5 − R4 | missed-call rate on CALL items (the D-108 cost) | + / 5 |
| H3q_int, H3g_int | H3 | both | (R5 − R4)_hard − (R5 − R4)_rand | AUROC interaction by negative construction | two-sided / 3 |

**Classes** (`acl6_analyze.classify`; `tests/test_acl6.py`):

| Class | Rule |
|---|---|
| **supported** | Holm p < 0.05 and the effect ≥ threshold in the registered direction |
| **significant, below the minimum meaningful effect** | Holm p < 0.05, correct direction, below the threshold |
| **not supported (significant, opposite direction)** | Holm p < 0.05 in the opposite direction; never labelled supported (the D-108 A1 lesson) |
| **not supported (upper bound below …)** | not significant; the 95 % upper bound is below the threshold |
| **inconclusive** | otherwise |

Two-sided contrasts:
- supported if p < 0.05 and |effect| ≥ 3;
- not supported if the CI lies inside ±3.

**Hypothesis classes:**

| Hypothesis | Supported | Partially supported | Not supported | Inconclusive |
|---|---|---|---|---|
| **H1** (prompt optimization improves discrimination) | each family has a supported forced or AUROC contrast | one family does, or both forced contrasts are significant but below 3 | all four primaries are "not supported" | otherwise |
| **H2** (SFT beyond threshold adjustment) | both supported | one | both "not supported" | otherwise |
| **H3** (distribution-dependent hard-negative call-decision effects) | both interactions supported, or both missed-call contrasts and one interaction supported | any of the four supported | all four "not supported" | otherwise |

The other three hypotheses use these rules:
- **H4** (aggregate accuracy hides class regressions): a registered existence rule.
  - **Hidden regression in a family:** at least one pair from {R5 − R4, R7 − R6, R3 − R0, R2 − R0, R1 − R0, R5 − R0, R4 − R0} where:
    - joint accuracy at the natural holdout prevalence is ≥ −1 pp;
    - CALL accuracy is ≤ −5 pp, with 95 % CI upper bound < 0.
  - **Classes:** supported if both families have a hidden regression; partially supported if one does; otherwise not supported.
- **H5** (ranking reversals): at least one pair among {R0, R2, R3, R4, R5, R6, R7} whose difference has CIs excluding 0 **with opposite signs** in one of these comparisons:
  - joint accuracy at p = 0.1 vs p = 0.9;
  - joint@0.5 on the rand vs hard construction;
  - joint@0.5 on the seen-tool vs unseen-family track.
  - **Classes:** supported if both families show a reversal; partially supported if one does; otherwise not supported.
- **H6** (consistency): sign agreement of each primary contrast:
  - across families;
  - with its replicate (GEPA seed 1 for R3; seed-43 adapters for R4, R5 and R6).
  - **Classes:** supported if ≥ 80 % agree; partially supported 50–80 %; not supported < 50 %.

**Registered vs exploratory.** Only the ten primaries and H1–H6 above are confirmatory. Everything else in the analysis output is **secondary or descriptive**:
- levels;
- prevalence curves;
- costs;
- subsets;
- matched-rate and threshold-robustness tables.

Any analysis added after the holdout is opened is **exploratory** and labelled as such.

## 8. Statistics and infrastructure

**Statistics:**
- **Bootstrap:** paired, request-clustered, 10,000 resamples, seed 109201.
- **Pools resampled separately:** the CALL-request pool (240 primary; 292 full) and the NO_CALL-request pool (186 primary; 200 full), so prevalence-reweighted quantities are functions of class-conditional estimates. Different prevalence values are **not** independent experiments.
- **Undefined metrics:** AUROC is undefined at p = 0 and p = 1, and reported as such.
- **Costs:** expected operational error cost under three stated cost vectors (miss, wrong tool, false call): A (1, 1, 1), B (3, 1, 1), C (1, 1, 3).
- **p-value:** two-sided bootstrap p = 2 · min(P(Δ ≤ 0), P(Δ ≥ 0)).
- **Equivalence:** a non-significant difference is never read as equivalence.

**Conditional subsets (secondary):**
- construction rand / hard;
- K = 5 / 20 / 50;
- track seen / unseen tool / unseen family (each with all NO_CALL items);
- NO_CALL source (When2Call train, xLAM irrelevance);
- CALL hard items with and without an ambiguous (0.80 ≤ cos < 0.88) distractor.

The four shift mechanisms are kept separate:
- **pure prevalence shift:** reweighting;
- **tool-distribution shift:** tracks;
- **request-distribution shift:** NO_CALL sources;
- **negative-construction shift:** rand vs hard.

**Window (`acl6_w1`; `scripts/acl6_run.sh`, plan `scripts/gpu/plans/acl6_w1.plan`):**
- **Node:** gpu-node-1 only; never gpu-node-2.
- **Before stopping the shared 7B:** read-only preflight (health, running and waiting requests, client connections, GPU, Xid, disk) and the adapter hash check (8 D-107 adapters).
- **Order:**
  1. Granite target + own reflector (reflector 0.45 + target 0.36 of the card; amendment A1);
  2. Qwen target + reflector, then the prompt freeze commit, then the Qwen holdout;
  3. Granite target alone, then the Granite holdout.
- **Estimated downtime:** about 2 h 45 min (bounded by the watchdog).
- **Hardware guard:** > 85 °C for 2 min, a new Xid, < 50 GB disk or an nvidia-smi failure stops our jobs, and the trap restores the service.
- **After the window:** restore the original launch command and verify:
  - HTTP 200;
  - model id and context 4096;
  - test inferences;
  - GPU memory and 60 s stability;
  - downtime reported.
- **No stronger reflector:** no Bedrock, SageMaker, cloud GPU or paid API.

## 9. Decision rule (for manuscript preparation)

**NO-GO for the proposed framing** if any of:
- H2 and H4 are both not supported or inconclusive;
- the holdout comparison is invalid (completeness failure, contamination finding).

**GO** requires all of:
- H2 = supported, H4 = supported, H6 = supported;
- GEPA evaluated in both families with both seeds;
- no critical validity defect.

**CONDITIONAL GO** otherwise.

Also:
- a positive GEPA result is not required for GO, and a negative one is not sufficient;
- novelty is judged separately (`ACL6_novelty_update.md`) and can lower the decision, never raise it.

## 10. Stopping rules and amendments

**GEPA failures.** If GEPA fails for a family (no reflector, smoke-gate failure, crash), that family's R3 is P0 and is reported as **incomplete optimizer coverage**. Nothing is re-run with a changed configuration.

**The holdout is evaluated once.** If the minimum valid comparison cannot be completed, the holdout stays **sealed**. The minimum is R0, R2, R4 and R5 in at least one family, plus the dev gates.

**Gates before the holdout:**
- `acl2_check` completeness on `cal` for the SFT arms;
- the prompt freeze committed.

**Amendments** are recorded in `reports/ACL6_preregistration_amendments.md` before the affected evaluation, or labelled post hoc.
