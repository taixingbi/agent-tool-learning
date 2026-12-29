# ACL Tier 3 (ACL-6): corrected, model-specific GEPA results

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Population:** the registered primary is the **semantic-clean holdout**: 426 requests (240 CALL / 186 NO_CALL), 2,556 items. The full 492-request holdout is the sensitivity analysis.

**Sources:**
- `results/ACL6_analysis.json` and `results/ACL6_tables.md`;
- history: `ACL6_prompt_optimization_history.md`.

**Status:** the holdout was evaluated **once** and is now **spent**.

## 1. Bottom line

**H1, "corrected prompt optimization improves genuine discrimination", is not supported in either family.**

| Family | Run outcome | Holdout contrast vs P0 |
|---|---|---|
| **Granite** | both GEPA seeds produced **no prompt that beat P0** on the development selection partition, so the registered optimized arms are P0 ("no improvement") | 0 by construction: forced 0.0, AUROC +0.015, the evaluation-noise floor (§4) |
| **Qwen** | seed 0 produced a prompt (P2) that beat P0 by +1.1 pp on `sel`; seed 1 did not | forced −1.1 [−2.4, +0.1]; AUROC +1.1 [+0.0, +2.1] (Holm p = 0.18); both upper bounds below the +3 minimum meaningful effect |

**Qwen P2's gain is a criterion shift.** It raised holdout joint accuracy by +1.6 pp at the natural prevalence, through **NO_CALL +7.3, CALL −2.8**:
- the calibrated base threshold (R2) reaches the same joint accuracy (64.4 vs 64.4);
- at a development-derived matched call rate, P2 − P0 is **+0.4 [−0.9, +1.8]**.

The first fully model-specific optimization of the 1.5B / 2B routers therefore repeats the E2 / S1–S4 pattern: **input-side optimization moves the decision criterion and does not improve discrimination.** This is consistent with Gupta 2611.11074 (system prompts move response bias more than discriminability).

## 2. Holdout levels (primary population; %, 95 % CI in `ACL6_tables.md`)

| Arm | Qwen joint | CALL | NO_CALL | Forced | AUROC | Granite joint | CALL | NO_CALL | Forced | AUROC |
|---|---|---|---|---|---|---|---|---|---|---|
| R0 base + P0 | 62.7 | 80.0 | 40.4 | 83.1 | 72.3 | 68.2 | 79.7 | 53.4 | 87.4 | 75.6 |
| R2 base + cal τ | 64.4 | 77.2 | 47.9 | 83.1 | 72.3 | 68.5 | 79.7 | 54.1 | 87.4 | 75.6 |
| P1 (S2-P3 / PNC) | 64.0 | 77.2 | 47.1 | 81.9 | 72.2 | 68.7 | 78.4 | 56.1 | 87.3 | 75.8 |
| **R3 GEPA s0 (selected)** | **64.4** | 77.2 | 47.8 | 81.9 | 73.3 | **68.2** (= P0) | 79.7 | 53.3 | 87.4 | 75.6 |
| R3b GEPA s1 (selected) | 63.1 (= P0) | 80.1 | 41.0 | 83.3 | 72.3 | 68.2 (= P0) | 79.7 | 53.4 | 87.4 | 75.6 |
| R3c R3 + cal τ | 65.1 | 74.1 | 53.6 | 81.9 | 73.3 | 68.6 | 79.6 | 54.5 | 87.4 | 75.6 |
| PN0 GEPA-native s0 (descriptive) | 61.8 | 78.3 | 40.5 | 81.0 | 73.2 | 67.8 | 81.5 | 50.3 | 86.7 | 75.9 |
| PN1 GEPA-native s1 (descriptive) | 62.5 | 77.7 | 42.8 | 80.6 | 73.0 | 67.1 | 84.1 | 45.3 | 87.7 | 75.4 |
| R4 standard SFT | 73.5 | 89.7 | 52.6 | 91.0 | 78.2 | 74.8 | 91.4 | 53.3 | 92.7 | 80.2 |
| R5 hard-negative SFT | 66.7 | 64.1 | 70.1 | 91.0 | 80.4 | 69.8 | 72.3 | 66.5 | 93.3 | 80.5 |

## 3. Comparisons the brief asks for

**Optimized prompt vs standard SFT (R3 vs R4):**
- **Qwen:** SFT is ahead by **+9.2 joint**, **+12.5 CALL**, **+9.0 forced** and **+4.9 AUROC**.
- **Granite:** the optimized arm is P0, and R4 − R0 is **+6.5 joint** [+4.8, +8.3], **+11.7 CALL**, **+5.3 forced** and **+4.5 AUROC**.
- **At a matched call rate,** SFT − base is +9.6 (Qwen) and +9.5 (Granite). The optimized prompt reaches +0.4 and 0.0.

**Optimized prompt vs hard-negative SFT (R3 vs R5):**
- **Hard-negative SFT** beats the optimized prompt on forced choice (+9.1 / +5.9) and AUROC (+7.0 / +4.9).
- **It loses on CALL accuracy** (−13.1 / −7.4).
- **Its joint-accuracy advantage depends on prevalence.** At NO_CALL prevalence 0.1, R5 is **below** R3: Qwen −9.6 [−13.1, −6.2], Granite −5.4 [−8.5, −2.1]. At 0.9 it is above: +18.8 / +11.1. Both reversals are significant (`ACL6_distribution_shift_analysis.md`).

**Optimized prompt vs the existing hand-written prompts (P1):**
- **Qwen:** indistinguishable (R3 64.4 vs P1 64.0; both shift the criterion towards NO_CALL).
- **Granite:** P1 (PNC) 68.7 vs P0 68.2.

## 4. Evaluation-noise floor (an unplanned but informative check)

**Why Granite's arms give a free check.** The Granite R3 and R3b arms render P0 through a second code path (`render_s2` with the P0 text), which is byte-identical by assertion, and were evaluated in separate requests.

**What they differ by:**
- 0.0 forced;
- +0.015 AUROC points;
- −0.04 joint;
- −0.09 NO_CALL.

That is batch-level nondeterminism of vLLM logprobs. Differences of a few hundredths of a point are noise; every effect claimed here is at least 100× larger.

## 5. Why this is not a generalized "prompt optimization does not work" result

- **One optimizer.** GEPA was run with a local, non-thinking 7B reflector (FP8). **33–46 % of its reflections were empty**, so each run made only about 40–45 usable proposals.
- **One budget.** 3,000 metric calls per run; it was never increased.
- **Agent-owned instructions only.** Description and schema rewriting (PA-Tool, JTPRO, Trace-Free+) is outside Tier 3 by design.
- **Small development sets.** The Pareto and selection partitions are small (107 / 220 requests), and the Pareto gains (+3–5 points) did not carry over to `sel` in any run.

**The supportable claim is narrow.** "A corrected, model-specific GEPA with a local 7B reflector, at a registered budget, did not improve tool-selection or call-decision discrimination of 1.5B / 2B routers on a fresh sealed holdout. Its only selected gain was a decision-criterion shift that a calibrated threshold reproduces."
