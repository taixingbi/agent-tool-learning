# S3 — Cross-model prompt transfer: results

**Decision:** D-100. The design was preregistered in [S3_model_capability_preregistration.md](S3_model_capability_preregistration.md) and frozen and pushed (`fed7873`) before any 7B output existed.

**Data and code:**
- **Analysis:** `results/S3_analysis.json`, produced by `s3_analyze.py`, the registered analysis.
- **Descriptive comparison:** `results/S3_unified.json`, produced by `s3_unified.py`.

**Status:** this is screening on UTRB-v1, a development-era set. It is **not a confirmation**.

## 1. What ran

**Run:**
- Six frozen S2 prompts on the **shared** Qwen2.5-7B-Instruct service, 2026-12-27, 8:33–10:04 AM ET.
- 1 h 32 min in total.
- No downtime, reload or restart; no Bedrock; no training; no new optimization.

**Cells:**
- 6 UTRB-v1 cells (2,840 items each, joint + forced);
- 5 V2g development cells (1,274 items, request A only), used only to fit matched-call-rate thresholds;
- a concurrency-1 latency probe (270 items × 6 prompts).
- Every cell had 0 skipped rows and 0 errors.

**Reused rows:** the 12 S2 1.5B cells, reused and seal-verified.

**Inputs:** the 7B received exactly the token sequences that the 1.5B cells did; the tokenizer and chat-template hashes are identical.

**Serving noise on 7B is negligible:**
- **P4 vs P1 (byte-identical prompts):** +0.04 pp [−0.07, +0.18]. Greedy predictions differ on 4 of 2,840 items.
- **New P0 vs the 2026-12-26 P0 run:** −0.04 pp [−0.11, 0.00]. Predictions differ on 1 item.

## 2. Identical-item results (UTRB-v1 joint accuracy, %)

| Prompt | 1.5B base | 1.5B SFT | 7B |
|---|---:|---:|---:|
| P0 original | 50.35 | 63.98 | 62.32 |
| P1 structured skill | 47.82 | 62.46 | 62.50 |
| P2 generic rewrite (length control) | 48.06 | 62.61 | 61.76 |
| P3 error-driven rewrite | 48.52 | 63.06 | 63.20 |
| P4 optimized skill (= P1) | 47.68 | 62.57 | 62.54 |
| P4-flat | 48.77 | 62.64 | 62.99 |

**Improvement relative to each model's own P0** (pp; request-clustered 95 % CI):

| Prompt | 1.5B base | 1.5B SFT | 7B |
|---|---|---|---|
| P1 | −2.54 [−4.23, −0.88] | −1.51 [−2.25, −0.81] | +0.18 [−0.81, +1.13] |
| P2 | −2.29 [−3.45, −1.13] | −1.37 [−2.01, −0.81] | −0.56 [−1.48, +0.35] |
| P3 | −1.83 [−3.27, −0.39] | −0.92 [−1.58, −0.28] | +0.88 [−0.11, +1.90] |
| **P4** | **−2.68 [−4.33, −1.02]** | −1.41 [−2.15, −0.70] | **+0.21 [−0.81, +1.16]** |
| P4-flat | −1.58 [−2.99, −0.18] | −1.34 [−2.08, −0.63] | +0.67 [−0.32, +1.62] |

## 3. Registered contrasts on 7B and model × prompt interactions (Holm over 9)

| ID | Contrast | Δ pp [95 % CI] | Holm p |
|---|---|---|---|
| **C1 (primary)** | P4 − P0, 7B | **+0.21 [−0.81, +1.16]** | 1.00 |
| C2 | P1 − P0, 7B | +0.18 [−0.81, +1.13] | 1.00 |
| C3 | P2 − P0, 7B | −0.56 [−1.48, +0.35] | 0.73 |
| C4 | P3 − P0, 7B | +0.88 [−0.11, +1.90] | 0.48 |
| C5 | P4 − P2, 7B | +0.77 [−0.21, +1.76] | 0.64 |
| C6 | P4 − P4-flat, 7B | −0.46 [−1.02, +0.11] | 0.64 |
| **I1** | (P4 − P0)₇B − (P4 − P0)₁.₅B base | **+2.89 [+1.06, +4.68]** | **0.018** |
| I2 | (P2 − P0)₇B − (P2 − P0)₁.₅B base | +1.73 [+0.28, +3.17] | 0.15 |
| I3 | (P4 − P0)₇B − (P4 − P0)₁.₅B SFT | +1.62 [+0.35, +2.85] | 0.11 |

**Descriptive interactions for the other arms:** against base, every arm's interaction is positive: P1 +2.71, P3 +2.71, P4-flat +2.25; each CI excludes 0 (unadjusted). Against SFT they run from +0.81 to +2.01.

**Components of the primary contrast:**
- **The interaction is all in tool handling.** In I1, correct tool is +5.65 [+3.63, +7.69] and forced choice +5.37 [+3.42, +7.26], while NO_CALL accuracy is −5.03 [−8.57, −1.41].
- **What that means:** the 7B loses almost no tool discrimination under the longer instructions, but it also gains only about half as much NO_CALL accuracy as 1.5B base did.

## 4. Registered outcome: **B — negative-to-null transfer with reduced harm**

| Criterion | Result |
|---|---|
| 1. C1 ≥ +3 pp, CI > 0, Holm < 0.05 | **fail** (+0.21 [−0.81, +1.16]) |
| 2. P4 beats P2 | **fail** (+0.77 [−0.21, +1.76]) |
| 3. Better decisions (matched call rate CI > 0, **or** AUROC CI > 0) | **pass**, via AUROC only (+0.017 [+0.006, +0.027]); matched call rate +0.21 [−0.74, +1.16] |
| 4. Regression tolerances | **fail**: the correct-tool CI lower bound is −2.49, below −2.0 |
| 5. C1 CI upper bound < MME (+3 pp) | **pass**: a meaningful improvement is excluded |
| 6. I1 CI > 0 (less harm on 7B) | **pass** |

**Reading the outcome:**
- **The prompts don't help the 7B.** The transferred 1.5B-optimized prompts give the 7B no meaningful benefit; an effect of +3 pp or more is excluded.
- **They also do not hurt it measurably.** The 7B is significantly more robust to them than 1.5B base. A null C1 is **not** read as equivalence: the 7B interval is [−0.81, +1.16].

## 5. Cross-model transfer: what this does and does not show

**Transfer failure versus optimization failure.**
- **What was tested:** these prompts were produced and gated on 1.5B base. In S2, none of the six candidate edits passed even there: the "optimized" P4 is the unedited structured skill P1.
- **What it shows:** S3 tests *transfer* of those prompts to 7B. On 7B they are neutral.
- **What it does not show:** it is **not** evidence that a prompt optimized against the 7B would also fail. That would need a 7B-specific optimization pilot, which is not approved and not run.

**Base → SFT transfer (S2) versus 1.5B → 7B transfer (S3).**
- **On SFT:** the same prompts cost 0.9–1.5 pp. The SFT model was trained only with P0, so any deviation from its training prompt is a distribution shift.
- **On 7B:** with no training on any prompt, the 7B tolerates the change.

**Capability versus prompt.**
- **The capability gap:** 7B P0 − 1.5B base P0 = +11.97 pp [+9.75, +14.26]. The best transferred prompt adds at most +0.88 on top.
- **SFT versus 7B:** the 1.5B SFT model with P0 is level with the 7B: +1.65 pp [−0.39, +3.70].
- **Checkpoints, not size:** 1.5B and 7B are two checkpoints. The robustness difference is **not** attributed causally to parameter count.

See [S3_prompt_failure_mechanism_analysis.md](S3_prompt_failure_mechanism_analysis.md) for H1–H5, [S3_unified_comparison.md](S3_unified_comparison.md), [S3_efficiency_analysis.md](S3_efficiency_analysis.md), and [S3_research_decision.md](S3_research_decision.md).
