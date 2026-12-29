# ACL Tier 3 (ACL-6): statistical analysis

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Code:** `paper1-post-training/acl/acl6_analyze.py`, frozen in `results/ACL6_freeze.json`, run **once** after the sealed holdout was collected. Freeze mismatches at run time: none.

**Output:** `results/ACL6_analysis.json`; tables in `results/ACL6_tables.md`.

## 1. Protocol actually applied

| Item | Value |
|---|---|
| Primary population | semantic-clean holdout: 426 requests = 240 CALL + 186 NO_CALL, each × 6 items (K ∈ {5, 20, 50} × {rand, hard}); 2,556 items |
| Sensitivity population | full holdout: 492 requests, 2,952 items (registered) |
| Independent units | requests. The CALL pool and the NO_CALL pool are resampled separately, so prevalence reweighting uses fixed class-conditional estimates |
| Bootstrap | paired (every arm on the same resample), request-clustered, 10,000 resamples, seed 109201 |
| p-value | two-sided bootstrap, 2 · min(P(Δ ≤ 0), P(Δ ≥ 0)) |
| Multiplicity | Holm over the ten registered primaries |
| Minimum meaningful effects | +3 pp accuracy, +3 AUROC points; missed-call regression tolerance 5 pp |
| Class function | registered; **a significant effect in the opposite direction is never "supported"** (`tests/test_acl6.py::test_significant_negative_is_never_supported`, which checks three cases including small ones; the D-108 A1 lesson) |

## 2. Primary contrasts

| ID | Contrast (y − x) | Δ [95 % CI] | raw p | Holm p | Class | Full-holdout Δ (class) |
|---|---|---|---|---|---|---|
| H1q_forced | Qwen R3 − R0, forced accuracy | −1.11 [−2.36, +0.07] | 0.083 | 0.250 | not supported (upper bound < 3) | −0.69 (same) |
| H1q_auroc | Qwen R3 − R0, AUROC | +1.07 [+0.03, +2.10] | 0.045 | 0.178 | not supported (upper bound < 3) | +1.04 (same) |
| H1g_forced | Granite R3 − R0 (R3 = P0) | 0.00 [0.00, 0.00] | 1.0 | 1.0 | not supported | 0.00 (same) |
| H1g_auroc | Granite R3 − R0 (R3 = P0) | +0.02 [−0.03, +0.06] | 0.49 | 0.98 | not supported | +0.02 (same) |
| H2q_bal | Qwen R6 − R2, joint @0.5 | **+8.98** [+7.09, +10.89] | < 1e-4 | < 1e-3 | **supported** | +9.38 (supported) |
| H2g_bal | Granite R6 − R2, joint @0.5 | **+6.36** [+4.54, +8.21] | < 1e-4 | < 1e-3 | **supported** | +6.00 (supported) |
| H3q_miss | Qwen R5 − R4, missed-call rate | **+26.88** [+23.89, +29.93] | < 1e-4 | < 1e-3 | **supported** | +26.54 (supported) |
| H3g_miss | Granite R5 − R4, missed-call rate | **+18.96** [+16.39, +21.60] | < 1e-4 | < 1e-3 | **supported** | +17.98 (supported) |
| H3q_int | Qwen (R5 − R4) AUROC, hard − rand | **+27.02** [+23.46, +30.48] | < 1e-4 | < 1e-3 | **supported** | +27.18 (supported) |
| H3g_int | Granite (R5 − R4) AUROC, hard − rand | **+24.12** [+20.90, +27.43] | < 1e-4 | < 1e-3 | **supported** | +23.55 (supported) |

**Hypotheses** (registered rules; the same classes on the full holdout):

| Hypothesis | Class | Basis |
|---|---|---|
| H1 (prompt optimization improves discrimination) | **not supported** | all four primaries "not supported"; Qwen's AUROC is nominally significant before correction but < +3 |
| H2 (SFT beyond threshold adjustment) | **supported** | both families |
| H3 (distribution-dependent hard-negative call-decision effects) | **supported** | both missed-call and both interaction contrasts |
| H4 (aggregate accuracy conceals class regressions) | **supported** | Qwen R5 − R0; Granite R5 − R0 and R1 − R0 |
| H5 (rank reversals under prevalence or conditional shift) | **supported** | 27 (Qwen) and 22 (Granite) significant reversals |
| H6 (consistency across families and seeds) | **supported** | agreement 0.867 = 13 / 15 checks; but see §4 |

**Registered decision-rule outcome:** "GO for ACL manuscript preparation". The research decision discusses it in `ACL6_research_decision.md`.

## 3. Precision and minimum detectable effects

**Minimum detectable effects** at 80 % power, using each contrast's Holm step α and the bootstrap SE (≈ CI width / 3.92):

| Contrast | SE | MDE (80 %) |
|---|---|---|
| H1q_forced | 0.62 | 2.0 pp |
| H1q_auroc | 0.53 | 1.8 points |
| H2 | 0.93–0.97 | 3.4–3.5 pp |
| H3 missed-call | 1.33–1.54 | 4.7–5.5 pp |
| H3 interaction | 1.66–1.79 | 5.7–6.2 points |

**What that means for each hypothesis:**
- **H1's null is precise.** It excludes the +3 minimum meaningful effect. The design could have detected a 2-point discrimination gain from the Qwen prompt.
- **The supported effects are far above their MDEs.** They are 2× to 5× the MDE.

## 4. Seed-level variability and caveats on the consistency score

**Seed 43 vs seed 42 (adapters; primary population):**

| Family | Std-SFT joint | Std-SFT forced | HN-SFT CALL | HN-SFT NO_CALL | HN-SFT AUROC |
|---|---|---|---|---|---|
| Qwen | 73.0 vs 73.5 | 90.3 vs 91.0 | **69.5 vs 64.1** | 65.9 vs 70.1 | 79.6 vs 80.4 |
| Granite | 74.4 vs 74.8 | 92.0 vs 92.7 | 71.0 vs 72.3 | 67.2 vs 66.5 | 79.8 vs 80.5 |

- **Standard SFT is seed-stable** (within 1 pp).
- **The hard-negative criterion varies by about 5 pp across seeds in Qwen.** The cost persists either way: R5b − R4b missed-call rate is +19.3 [+16.7, +22.0] (Qwen) and +21.0 [+18.3, +23.7] (Granite).
- **The seed replicates of the H3 interaction:** +25.4 and +21.8.

**The H6 agreement score (0.867) overstates GEPA consistency.**
- **The checks:** 15 sign-agreement checks.
- **Six concern H1 and are degenerate:**
  - the Granite GEPA arms are both P0;
  - Qwen's seed-1 arm is P0;
  - so they compare noise around zero, or zero with zero.
  - **Two of these six "disagree".**
- **The nine non-degenerate checks** (H2, H3; families and adapter seeds) **all agree.**
- **The corrected reading:** H6 is supported for the post-training findings. For prompt optimization it is **not assessable**, because only one of four runs produced a prompt that differs from P0.

## 5. Things the analysis does not license

- **No pooling across benchmarks or tiers into one accuracy.** Tier 1 (ACL-1), Tier 2 (BFCL / When2Call / MetaTool) and Tier 3 (ACL-6) are reported side by side, never averaged (`ACL6_unified_results.md`).
- **No equivalence claims.** "Not supported (upper bound < 3)" means a gain of ≥ 3 is excluded. It does not mean the prompt is equivalent to P0. Equivalence was not registered.
- **Prevalence points are not independent experiments.** Every point on a prevalence curve is a deterministic function of the same two class-conditional estimates.
- **The full holdout is a sensitivity analysis, not a second test.** It contains the primary population plus 66 semantically flagged requests.
- **Everything outside the ten primaries is secondary or descriptive.** That covers subsets, costs, matched-rate, threshold and retrospective analyses. They carry 95 % CIs, without multiplicity control.
- **Analyses added after the holdout opened are labelled exploratory.** The only ones are the evaluation-noise floor (`ACL6_corrected_GEPA_results.md` §4) and the per-K cost differences.

## 6. Verification performed

- `tests/test_acl6.py`: class function (negative never supported; two-sided; boundaries), Holm, the prevalence formula, the format validator (catches all 11 E2 candidates), the reflection-paragraph phrase and freeze hashes. The full suite passes (`pytest tests`).
- **Freeze hashes:** 41 files verified by the analysis at run time, plus 0 changed prompt-freeze files (`acl6_freeze.py verify-prompts`, run before the holdout).
- **Completeness:** 20 sealed files × 2,952 rows; 0 skipped; no missing score or forced output (SFT arms checked by `acl2_check --sealed`; prompt arms by row count).
- **Synthetic self-test** of the analysis before the freeze (`acl6_analyze.py --synthetic`).
