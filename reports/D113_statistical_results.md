# D-113 statistical results

**Analysis:** `d113_analyze.py`, frozen before training and run once at 8:56 PM ET on 2026-12-30, after all collection. Paired bootstrap over 254 requests, 10,000 resamples. Points unless stated.

## Registered output: GO

| Test (S3 − S4, ACL-9 core) | Qwen, seed 42 | Granite, seed 42 | Rule | Verdict |
|---|---|---|---|---|
| **H3** relative reduction in call flips | 76 % [68, 83] | 82 % [76, 88] | ≥ 30 %, Holm p < 0.05 | **supported** in both |
| **H4** missed calls | −8.8 [−11.1, −6.4] | −15.7 [−18.2, −13.1] | ≤ −5, Holm p < 0.05 | **supported** in both |
| **H5a** false calls | −4.0 [−5.8, −2.3] | −4.7 [−6.6, −2.9] | upper bound < +3 | **within tolerance** |
| **H5b** forced choice | +0.3 [−0.7, +1.4] | −0.5 [−1.7, +0.8] | lower bound > −2 | **within tolerance** |
| **H6** hidden regression, S4 / S3 | yes / no | yes / no | present / absent | as predicted |
| Manipulation check, S4 asymmetry | 28.3 [23.9, 32.9] | 39.2 [34.4, 44.0] | ≥ 10 | passed |

All four Holm-adjusted p values are below 0.001 (no bootstrap draw crossed zero).

**Seed 43 (Qwen), replication:** missed calls −6.2 [−8.3, −4.1]; flips −65 % [52, 76]; false calls −3.2 [−5.0, −1.5]; forced choice −0.6 [−1.9, +0.7], just inside the tolerance. Replicated.

**H1, H2 (data only):** list-only AUROC is 97.6 in the original data; 97.8 in S4 and 60.3 in S3.

## Discrimination or propensity?

| Joint accuracy, S3 − S4 | Qwen | Qwen, seed 43 | Granite |
|---|---|---|---|
| native | +7.2 [5.8, 8.6] | +5.2 [3.9, 6.5] | +10.6 [8.9, 12.2] |
| development-calibrated 50 % call rate | +8.0 [6.5, 9.5] | +5.7 [4.4, 7.0] | +12.1 [10.5, 13.8] |
| one test-matched call rate | +7.3 [5.9, 8.8] | +6.1 [4.8, 7.4] | +10.7 [9.1, 12.3] |
| **matched per list type** | **−0.2 [−1.5, +1.0]** | **+0.2 [−1.0, +1.5]** | **+0.1 [−1.3, +1.5]** |
| pooled AUROC | +5.8 | +4.6 | +8.0 |

- The gain survives matching the overall call rate, so it is not a simple threshold change.
- It vanishes when rates are matched per list type. **The training data had changed the criterion by list type, and balancing repaired that.** By the preregistered rule this is reported as a criterion change.
- Matching on test items is a diagnostic. It cannot be deployed without knowing the list type.

## Balanced (S3) against the alternatives

| Contrast | Joint | Missed calls | False calls | Forced | One matched rate |
|---|---|---|---|---|---|
| S3 − S5, Qwen | −0.7 [−1.7, +0.4] | −1.1 [−2.4, +0.2] | +2.3 [+0.8, +3.8] | +0.5 | −0.2 [−1.2, +0.9] |
| S3 − S5, seed 43 | +0.2 [−0.8, +1.3] | −2.0 [−3.6, −0.4] | +1.4 [0.0, +2.8] | +0.5 | – |
| S3 − S1, Qwen | +3.7 [+2.3, +5.2] | +3.5 [+2.0, +5.3] | −10.6 [−12.8, −8.5] | +0.2 | +0.8 [−0.6, +2.2] |
| S3 − S1, seed 43 | +4.3 [+2.8, +5.8] | +4.2 [+2.6, +6.0] | −11.6 [−13.9, −9.4] | +1.1 | – |
| S3 − S1, Granite | +3.0 [+1.6, +4.4] | +2.7 [+1.0, +4.5] | −8.2 [−10.3, −6.1] | 0.0 | +0.7 [−0.7, +2.1] |
| S3 − S2, Qwen | +11.2 [+9.5, +12.8] | −22.0 [−25.1, −18.9] | +0.2 | +1.0 | +11.3 [+9.6, +12.9] |
| S3 − S2, Granite | +9.6 [+7.9, +11.2] | −17.0 [−19.7, −14.3] | −2.7 | −0.8 | +9.6 [+8.0, +11.1] |

- **Dropping near-misses works as well as balancing them.** No advantage of S3 over S5 was found in joint accuracy.
- **No demonstrated discrimination gain over standard SFT at one matched rate.** Pooled AUROC is 0.8 to 1.3 higher.
- S1 and S2 differ from the matched arms in their NO_CALL requests, so these contrasts are not causal.

## Sensitivity

| S3 − S4 false calls | Qwen | Seed 43 | Granite | Registered rule |
|---|---|---|---|---|
| all items (primary) | −4.0 [−5.8, −2.3] | −3.2 [−5.0, −1.5] | −4.7 [−6.6, −2.9] | GO |
| without items flagged ambiguous | −3.7 [−5.2, −2.2] | – | −4.0 [−5.8, −2.2] | – |
| A1 strict (no *suitable* tool offered) | −1.9 [−3.5, −0.5] | −1.6 [−3.1, −0.1] | −3.5 [−5.2, −1.8] | GO |
| A1 conservative (nor an *arguable* one) | −0.6 [−1.7, +0.6] | −1.1 [−2.4, 0.0] | −1.9 [−3.1, −0.6] | GO |

- **H5a passes on every version, but its size depends on the labels.** Part of the apparent drop in false calls was a drop in defensible calls.
- On the conservative set, Granite S4 no longer meets the hidden-regression rule against the base.
- On the cleaned sets, S3 beats S1 by 1.5 to 1.9 points when rates are matched per list type (intervals above zero). This is exploratory and below our 3-point minimum effect.
- Missed calls use CALL items only and are not affected by the cleaning.

## Training record

| Run | Steps | Train min | Mean loss | Peak reserved GB | Adapter sha256 |
|---|---:|---:|---:|---:|---|
| Qwen S4, seed 42 | 250 | 25.2 | 0.1377 | 21.9 | `4895cf6be194…` |
| Qwen S3, seed 42 | 250 | 25.2 | 0.1408 | 22.4 | `a97715822348…` |
| Qwen S4, seed 43 | 250 | 25.2 | 0.1351 | 22.1 | `c41f82a192b8…` |
| Qwen S3, seed 43 | 250 | 25.1 | 0.1408 | 21.6 | `a699c8f4778f…` |
| Qwen S5, seed 42 | 250 | 25.5 | 0.1378 | 22.3 | `5fa918fac1cf…` |
| Qwen S5, seed 43 | 250 | 25.4 | 0.1395 | 21.6 | `ebc4214d6671…` |
| Granite S4, seed 42 | 250 | 48.5 | 0.0955 | 22.3 | `8b4a7cdb41fa…` |
| Granite S3, seed 42 | 250 | 48.4 | 0.0961 | 20.7 | `9c446f3315ea…` |

Every run saw 4,000 examples once. Full hashes: `results/D113_window.json`; output hashes: `results/D113_output_hashes.sha256`.
