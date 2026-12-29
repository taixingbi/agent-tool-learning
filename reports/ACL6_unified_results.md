# Paper 1 ACL extension: unified results, Tiers 1–3 (D-107, D-108, D-109)

**Date:** 2026-12-29 (ET).

**Principle:** results from incompatible tasks and benchmarks are reported side by side and **never pooled** into one accuracy. Every number names its tier, population and status (confirmatory or secondary).

**Sources:**
- Tier 1: `ACL4_unified_results.md` (D-107; ACL-1 sealed holdout, now spent);
- Tier 2: `ACL5_external_benchmark_results.md` (D-108; routing-only BFCL v4 and MetaTool, adapted When2Call; spent);
- Tier 3: `ACL6_*` (D-109; the ACL-6 sealed holdout, semantic-clean primary; spent).

**Fixed across tiers:**
- models: Qwen2.5-1.5B-Instruct and Granite 3.1 2B Instruct;
- the same frozen D-107 LoRA adapters: standard SFT (M3 / R4) and hard-negative SFT (M4 / R5), seeds 42 and 43;
- condition R_name, greedy decoding with first-token logprobs, and forced choice.

## 1. The three capability dimensions, by intervention and tier

**Tool-selection discrimination** (forced-choice accuracy on CALL items, intervention − base, pp):

| Intervention | Tier 1 (ACL-1, in distribution) | Tier 2 (external) | Tier 3 (ACL-6, new sealed) |
|---|---|---|---|
| Standard SFT | Granite +6.5, Qwen +13.2 (supported) | BFCL +2.2 / +2.9 (below +3, ceiling); MetaTool Granite +7.3 (seed 43 +0.5), Qwen −2.0 | **Qwen +7.9, Granite +5.3** (secondary levels; every track and K) |
| Hard-negative SFT | about standard SFT's (+2.9 more, P6) | preserved (≈ standard SFT) | Qwen +8.0, Granite +5.9 (≈ standard SFT) |
| Corrected GEPA | — | — | Qwen −1.1 [−2.4, +0.1]; Granite 0 (no prompt beat P0) — **H1 not supported** |
| Transferred / hand-written prompt | Granite M2 −2.2 | — | Qwen P1 −1.2, Granite P1 −0.1 |

**Call-decision discrimination** (AUROC of S1, points):

| Intervention | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Standard SFT vs base | small | +1.5 to +11.0 (all cells) | **+6.0 (Qwen), +4.5 (Granite)** |
| Hard-negative vs standard SFT | **+25 to +27** (0.54 → 0.81; 0.55 → 0.83) | −3.4 to +1.9 | pooled +2.2 / +0.4; **hard lists +27 / +24 (interaction, supported); random lists ≈ 0** |
| Corrected GEPA vs P0 | — | — | +1.1 [+0.0, +2.1] (Qwen; below +3) / 0 (Granite) |
| Threshold calibration | 0 by construction | 0 | 0 |

**Call propensity** (call rate) **and its consequences:**

| Intervention | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Hard-negative SFT | NO_CALL +25 / +36 pp | CALL accuracy −4 to −28 pp vs standard SFT | **missed calls +26.9 (Qwen) / +19.0 (Granite) vs standard SFT (supported)**; call rate 52.9 / 58.2 % vs 75.5 / 74.7 %; at matched call rate only −1.0 (n.s.) / −3.2 joint |
| Corrected GEPA (Qwen) | — | — | call rate −4.7 pp; NO_CALL +7.3, CALL −2.8; matched rate +0.4 (n.s.) |
| Frozen D-107 τ | dev 50 % vs eval 26 % NO_CALL caveat | Qwen −11.6 (BFCL) / +10.2 (MetaTool) | Qwen CALL −31.0, joint −5.0; Granite CALL −6.7, joint −0.5 (hidden regression) |
| Development-calibrated τ | M1 baseline | E1b baseline | base +1.7 / +0.3 joint; cannot create discrimination |

## 2. Joint routing accuracy

**These figures are not comparable across columns** (different tasks, K and prevalence).

**Standard SFT − base:**
- **Tier 1:** the main supported gain.
- **Tier 2:** +2.3 to +17.3 on all six family × benchmark cells; beats the benchmark-calibrated base in 5 of 6.
- **Tier 3:** natural prevalence +10.8 / +6.5. Beyond the calibrated threshold (R6 − R2 at p = 0.5): **+9.0 / +6.4 (H2 supported)**. At matched call rate: +9.6 / +9.5.

**Hard-negative SFT − base (Tier 3):**
- **Natural prevalence:** +4.0 / +1.5, while CALL accuracy is −15.9 / −7.4. **This is a hidden regression (H4).**
- **Sign depends on prevalence:**
  - against base: −11.3 / −5.4 at p = 0.1, +25.1 / +11.0 at p = 0.9;
  - against standard SFT: −21.3 / −15.9 at p = 0.1, +13.2 / +9.9 at p = 0.9 (H5).

## 3. Generalization axes

| Axis | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Unseen tools (SFT forced choice) | +7.1 / +15.6, supported | small or seed-dependent on independent inventories | forced Qwen +7.5, Granite +4.9 (secondary) |
| Unseen families (SFT) | Qwen supported (+10.8); Granite inconclusive (+3.5 [−0.0, +7.1]) | — | Qwen CALL +11, forced +9; **Granite CALL +12, forced +6** (secondary; 84 requests) |
| Candidate-set size | SFT gain grows with K | ceiling at small K (BFCL) | SFT CALL gain +7 at K = 5 → +14 / +16 at K = 50 |
| Negative construction | hard negatives make the call score informative (in distribution) | no external AUROC gain | **gain only on hard (dataset-offered near-miss) lists; cost on random lists** |
| Prevalence | dev / eval mismatch hurts the fitted τ | τ transfers both ways | registered sweep: 27 / 22 significant reversals |

## 4. What is robust across all three tiers

1. **Standard SFT improves tool selection and routing beyond what threshold calibration or input-side optimization reproduces.** It holds in two families, at two seeds, in distribution, on new sealed data, and on three external benchmarks (smaller where base models are near ceiling).
2. **Hard-negative SFT mainly shifts the decision criterion towards NO_CALL.** Its discrimination gain is real but specific to near-miss negative lists. Its missed-call cost replicates in Tiers 2 and 3, in both families and both seeds, and joint accuracy can hide it.
3. **Input-side optimization moves the criterion, not discrimination.** This holds for S1–S4 and E2 on the 7B, and for the corrected, model-specific GEPA on the 1.5B / 2B routers.
4. **Fixed thresholds do not transfer across prevalence.** A development-calibrated threshold is the minimum baseline, and a prevalence sweep plus CALL-only metrics are needed to rank methods.

## 5. What is not robust or not shown

- **External transfer of the tool-discrimination gain** is near ceiling on BFCL and seed-dependent on MetaTool (Tier 2).
- **Granite unseen-family transfer** is significant only in Tier 3's secondary subset, never in a registered test.
- **Prompt optimization with a stronger, thinking or frontier reflector,** with description rewriting, or with JTPRO-style joint optimization, is untested.
- **Human validation of labels** is not done; this matters most for the hard NO_CALL lists.
- **Foundation-model exposure** of every source is unknown.
