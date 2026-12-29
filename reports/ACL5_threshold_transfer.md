# ACL5: threshold transfer and calibration robustness (D-108)

**Question.** Can a call threshold on the base model explain the post-training gains, and does a threshold fitted in one distribution transfer to another?

**The S1 call score** is log p(call) − log p(NO_CALL), taken from the first-token top-20 log-probabilities.

**Arms compared** (`acl2_analyze.derive_m1`; a call keeps E0's tool or its forced choice):

| Arm | What it is | Threshold τ (S1) |
|---|---|---|
| E0 | base model, greedy decision | — |
| E1 | base model, **frozen D-107 threshold** (fitted on ACL-1 dev, where NO_CALL was 50 %) | Granite 2.074, Qwen 7.387 |
| E1b | base model, threshold fitted on the **benchmark's own dev split**, decision items only | Granite: BFCL 1.077, When2Call 4.148, MetaTool 0.628. Qwen: 0.875, 3.375, 4.376 |
| matched | an arm re-thresholded on its own score to a target arm's test call rate | descriptive only |

**Data.** Test splits, ckpt_clean subset, decision items. Values are joint accuracy, with call propensity in brackets.

## 1. Threshold-transfer table

| Family / benchmark (NO_CALL prevalence) | E0 | E1 frozen τ | E1b dev τ | E2 std SFT | E3 hard-neg SFT |
|---|---|---|---|---|---|
| Granite / BFCL (36 %) | 82.8 (70.7) | 81.4 (62.9) | 82.8 (67.3) | **85.3** (70.2) | 81.7 (68.4) |
| Granite / When2Call (44 %) | 68.5 (73.2) | 68.7 (62.5) | 68.0 (49.9) | **76.5** (67.9) | 75.3 (63.9) |
| Granite / MetaTool (50 %) | 78.0 (38.3) | 76.6 (33.3) | 78.0 (37.4) | **80.2** (36.0) | 77.8 (32.8) |
| Qwen / BFCL (36 %) | 77.8 (77.7) | 66.2 (39.6) | 79.1 (75.2) | **83.8** (72.9) | 78.0 (61.7) |
| Qwen / When2Call (44 %) | 60.3 (85.2) | 64.2 (36.5) | 67.0 (62.4) | **77.7** (67.4) | 75.4 (52.9) |
| Qwen / MetaTool (50 %) | 64.3 (68.4) | 74.6 (30.1) | 77.8 (41.1) | **79.0** (35.5) | 73.7 (27.3) |

Joint-accuracy contrasts with 95 % CIs (registered secondary):

| Family | E1 − E0 (BFCL / When2Call / MetaTool) | E1b − E0 (same) |
|---|---|---|
| Granite | −1.4 / +0.3 / −1.3 | 0.0 / −0.4 / +0.1 |
| Qwen | **−11.6** [−16.2, −7.2] / +3.8 / **+10.2** | +1.3 / +6.7 / **+13.5** |

### Reading

1. **The frozen D-107 threshold transfers erratically.** Qwen's τ = 7.39 was fitted where the base model over-called hard negatives. Externally it makes Qwen call on only 30–40 % of items:
   - on BFCL, which is 64 % CALL, joint accuracy falls by **11.6** pp;
   - on MetaTool and When2Call, where base Qwen over-calls even more, it **helps** (+10.2 / +3.8).

   The same threshold is harmful or helpful depending on how far the benchmark's prevalence and base behaviour sit from where it was fitted. As registered, this is **not** read as calibration being ineffective in general.
2. **Benchmark-specific calibration (E1b) helps base Qwen a lot** (+1.3 / +6.7 / +13.5) and does nothing for Granite, whose greedy decisions are already near its best threshold.
3. **Post-training still beats the calibrated base.**

   | E2 − E1b | BFCL | When2Call | MetaTool |
   |---|---|---|---|
   | Granite | +2.6 [+1.1, +4.1] | +8.4 [+6.6, +10.3] | +2.2 [+0.9, +3.5] |
   | Qwen | +4.7 [+3.4, +6.1] | +10.6 [+8.9, +12.4] | +1.2 [−0.3, +2.7] |

   | E3 − E1b (registered H4) | BFCL | When2Call | MetaTool |
   |---|---|---|---|
   | Granite | −1.0 | **+7.3** [+5.5, +9.0] | −0.3 |
   | Qwen | −1.2 | **+8.4** [+6.3, +10.4] | −4.0 [−5.8, −2.2] |

   **H4 (registered, for E3) is partially supported:** E3 clears +3 pp with CI > 0 only on When2Call. Standard SFT is the arm whose gains a threshold cannot explain (5 of 6 cells with CI > 0). The hard-negative arm's gains are largely what a calibrated threshold on the base model also achieves, except on When2Call.

## 2. Matched call rate (registered, descriptive)

The base model (E0) is re-thresholded to each SFT arm's test call rate. The gap is the SFT arm's joint accuracy minus the re-thresholded E0's.

| Family | Benchmark | E0 at E2's rate (gap) | E0 at E3's rate (gap) |
|---|---|---|---|
| Granite | BFCL | 83.0 (+2.4) | 83.0 (−1.3) |
| Granite | When2Call | 69.1 (+7.4) | 69.0 (+6.3) |
| Granite | MetaTool | 77.7 (+2.6) | 76.5 (+1.3) |
| Qwen | BFCL | 80.2 (+3.7) | 77.7 (+0.3) |
| Qwen | When2Call | 66.2 (+11.4) | 67.4 (+8.0) |
| Qwen | MetaTool | 76.6 (+2.4) | 73.2 (+0.5) |

At the same call rate, standard SFT is better than the base model by +2.4 to +11.4 pp. Hard-negative SFT is better by −1.3 to +8.0, and only When2Call shows a clear advantage.

These are oracle comparisons: the rate is set on the test split. They are reported, never used as methods.

## 3. Prevalence of every benchmark and subset (NO_CALL share of non-RFI items)

| | official | ckpt_clean | history_clean | strict_unseen_tool | dev |
|---|---|---|---|---|---|
| BFCL | 36.5 % | 36.4 % | — (empty) | 33.2 % | 36.4 % |
| When2Call | 44.4 % | 44.4 % | 25.0 % (302 items, mostly RFI) | 42.7 % | 44.9 % |
| MetaTool, all items | 27.3 % | 27.3 % | 27.3 % | 25.0 % | 22.7 % |
| MetaTool, decision items | 50.0 % | 50.0 % | 50.0 % | — | 50.0 % |

The D-107 holdout was 26 % NO_CALL, and ACL-1 dev 50 %.

## 4. Claim update

- **Unchanged and broadened:** "a fixed call threshold does not transfer under prevalence or distribution shift". D-107 showed it on the ACL-1 dev → eval shift. D-108 adds external shifts in both directions (Qwen: −11.6 on BFCL, +10.2 on MetaTool).
- **Strengthened:** "standard SFT's gains are not a threshold effect". It beats a benchmark-calibrated base and a matched-rate base on all benchmarks, by a wide margin on When2Call.
- **Weakened:** "hard-negative SFT's call-decision gains are not a threshold effect" holds externally only on When2Call.
