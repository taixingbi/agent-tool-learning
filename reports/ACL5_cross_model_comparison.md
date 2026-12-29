# ACL5: Qwen2.5-1.5B vs Granite 3.1 2B on external benchmarks (D-108)

**Models:** Qwen2.5-1.5B-Instruct @ `989aa79` and Granite 3.1 2B Instruct @ `bbc2aed`.

**Frozen D-107 adapters:**
- Granite: `g_m3_s42` `f5b4b9bc…`, `g_m4_s42` `3365e529…`, `g_m3_s43` `eb348ecd…`, `g_m4_s43` `0a5be166…`;
- Qwen: `q_m3_s42` `ed1d8856…`, `q_m4_s42` `ae2067cb…`, `q_m3_s43` `7acb16f6…`, `q_m4_s43` `8c770e65…`.

**Inputs.** Both families saw identical semantic inputs: the same items, the frozen `R_name` prompt, and each model's own chat template. Output constraints were the same: greedy decoding plus a forced choice constrained to the same candidate names.

**Data.** Test splits, ckpt_clean subset. Status: routing-only (BFCL, MetaTool) or adapted (When2Call).

## 1. The base models differ more externally than in-distribution

| | Granite E0 | Qwen E0 |
|---|---|---|
| Forced choice: BFCL / When2Call / MetaTool similar | 94.4 / 92.7 / 67.7 | 92.8 / 91.2 / 76.6 |
| NO_CALL accuracy: BFCL / When2Call / MetaTool | 69.8 / 48.1 / 97.7 | 54.4 / 27.1 / 57.7 |
| Call propensity: BFCL / When2Call / MetaTool | 70.7 / 73.2 / 38.3 | 77.7 / 85.2 / 68.4 |
| Call AUROC: BFCL / When2Call / MetaTool | 0.901 / 0.790 / 0.945 | 0.864 / 0.762 / 0.926 |

- **Qwen over-calls everywhere.**
- **Granite over-calls on BFCL / When2Call and under-calls on MetaTool:** CALL accuracy 74 %, with NO_CALL at 98 %.
- **Qwen's base picks tools better on MetaTool** (76.6 vs 67.7).

These differences decide how large each family's post-training gain can look.

## 2. Effects of the D-107 post-training by family (registered contrasts; 95 % CI)

| Contrast | Benchmark | Granite | Qwen | Same direction and class? |
|---|---|---|---|---|
| **T1** E2 − E0 forced | BFCL | +2.2 (below +3) | +2.9 (below +3) | yes (both small) |
| **T1** E2 − E0 forced | MetaTool | **+7.3 (supported)** | −2.0 (not supported) | **no** |
| E2 − E0 joint | BFCL / When2Call / MetaTool | +2.5 / +8.0 / +2.3 | +6.0 / +17.3 / +14.7 | yes (all positive; Qwen larger) |
| **C1** AUROC E3 − E2 | BFCL | −3.4 | −3.0 | yes (both negative) |
| **C1** AUROC E3 − E2 | When2Call | +0.5 (n.s.) | −2.1 | no |
| **C1** AUROC E3 − E2 | MetaTool | +1.9 (below +3) | +1.5 (below +3) | yes (both small) |
| E3 − E2 CALL accuracy | BFCL / When2Call / MetaTool | −4.0 / −4.4 / −15.6 | −13.4 / −15.2 / −28.1 | yes (both negative; Qwen larger) |
| E3 − E2 NO_CALL accuracy | BFCL / When2Call / MetaTool | −2.0 / +3.4 / +0.4 | +7.5 / +13.6 / +0.8 | mostly (Qwen larger) |

**H3 (cross-family replication) is not supported** by the registered rule. H1 is partially supported for Granite and inconclusive for Qwen; H2 is inconclusive in both.

Still, several *non-primary* patterns do replicate in both families:
- standard SFT raises joint accuracy and AUROC on all three benchmarks;
- hard negatives cost CALL accuracy on all three, at both seeds;
- hard negatives lower AUROC on BFCL.

Two things do **not** replicate across families:
- the only meaningful tool-selection gain (MetaTool, Granite only, seed 42 only);
- hard negatives' AUROC effect on When2Call.

## 3. Why Qwen's joint gains are larger

Base Qwen over-calls (NO_CALL accuracy 27–58 %), and both SFT arms remove much of that:
- **Joint gains:** Qwen E2 − E0 is +17.3 on When2Call and +14.7 on MetaTool, largely from NO_CALL accuracy (+37.3 / +41.5).
- **Threshold-only baseline:** benchmark-calibrated thresholds on the base (E1b) recover part of this, +6.7 / +13.5.
- **Beyond the threshold:** after it, the post-training margin is +10.6 on When2Call and +1.2 (n.s.) on MetaTool for Qwen, against +8.4 / +2.2 for Granite.

## 4. Training-seed robustness by family

| | Granite | Qwen |
|---|---|---|
| BFCL forced E2 / E4 − E0 | +2.2 / +2.0 | +2.9 / +2.9 |
| MetaTool forced E2 / E4 − E0 | **+7.3 / +0.5** | −2.0 / −3.4 |
| AUROC E3 − E2 / E5 − E4, BFCL | −3.4 / −2.9 | −3.0 / −2.6 |
| AUROC E3 − E2 / E5 − E4, When2Call | +0.5 / **+3.8** | −2.1 / +0.5 |
| CALL acc E3 − E2 / E5 − E4, MetaTool | −15.6 / −23.9 | −28.1 / −21.0 |

The BFCL effects and the hard-negative abstention cost are seed-stable. The MetaTool tool-selection gain (Granite) and the When2Call AUROC difference are not.

Two seeds per family and two families do not establish universal generalization; the manuscript must not claim it.
