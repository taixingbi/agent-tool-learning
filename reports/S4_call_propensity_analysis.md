# S4 — Call propensity versus decision quality (D-101)

**Question:** do the S4 prompts make the 7B *better at telling* when to call, or do they only make it call *less often*?

**Source:** `results/S4_analysis.json` (UTRB-v1, 2,840 items). Thresholds are fitted only on development rows (O2m ∪ V2g or V2g).

## 1. The top-20 limitation is fixed

**Score:** S\* = log(1 − P(NO)) − log P(NO), where P(NO) is the exact probability of the first token "NO" (request C, `prompt_logprobs` on the appended token 8996).

**Coverage:** the exact score exists for every row of every arm (0 missing).

**What the earlier top-20 score lost:**
- The share of items where "NO" is not among the top-20 first tokens, so that the top-20 P(NO_CALL) is truncated to 0, is 35–45 % per arm (P0 39.7 %).
- The S2/S3 AUROC therefore scored about two-fifths of items with a floor value.
- P0's AUROC is **0.6725** with the exact score vs 0.6682 with the top-20 score: the ranking changes little, but the threshold analysis below needs the exact value.

## 2. Discrimination (AUROC of S\*, call vs NO_CALL label)

| Arm | AUROC | Δ vs P0 [95 % CI, 1,000 resamples] |
|---|---:|---|
| P0 | 0.6725 | — |
| P3-Transfer | 0.6836 | +0.011 [−0.001, 0.023] |
| Q1 | 0.6857 | +0.013 [0.001, 0.025] |
| Q2 | 0.6778 | +0.005 [−0.005, 0.015] |
| Q3 (= P0) | 0.6725 | 0.000 |
| Q-Control | 0.6653 | −0.007 [−0.018, 0.002] |

**Separation is weak for every prompt** (AUROC ≈ 0.67–0.69).

**Q1 improves separation slightly**, by about 1 AUROC point: its CI just excludes 0, uncorrected. That is far too small to move joint accuracy.

## 3. P0-Cal: what a calibrated threshold alone buys

**Fit:**
- τ is fitted on P0's O2m ∪ V2g rows (3,300 items), maximizing joint; ties go to the smallest τ.
- Result: **τ = 0.564** (call iff P(call) ≥ 0.64).
- Development joint: 67.27 at τ vs 66.70 greedy.

**On UTRB-v1:**
- Call rate: 90.46 % vs 90.32 %. τ barely moves P0's operating point, because the best development threshold is near the greedy one.
- Every invalid output becomes its forced tool, so invalid drops to 0.
- C6, P0-Cal − P0: **+0.25 [−0.11, 0.60]**.

**Reading:** for the 7B, the joint-optimal threshold on S\* is near greedy. The over-calling problem is **not** a miscalibrated threshold on a good score; it is a score that does not separate the classes well.

## 4. Matched call rate (arm vs P0 thresholded to the arm's V2g call rate)

| Arm | Arm's V2g call rate | τ on P0's S\* | P0-matched UTRB joint | Arm − matched P0 |
|---|---:|---:|---:|---|
| Q1 | 83.44 % | 1.201 | 62.36 | +0.11 [−0.95, 1.16] |
| Q2 | 85.56 % | 0.531 | 62.50 | +0.32 [−0.56, 1.16] |
| Q3 | 86.26 % | 0.344 | 62.50 | −0.18 [−0.49, 0.11] |
| Q-Control | 86.03 % | 0.430 | 62.50 | −0.56 [−1.48, 0.35] |
| P3-Transfer | 82.81 % | 1.432 | 62.32 | +0.88 [−0.11, 1.90] |

**Readings:**
- At the same call rate, no prompt beats P0's own score.
- The largest point estimate is P3-Transfer, +0.88, whose CI includes 0. This is consistent with its slightly higher AUROC.
- The UTRB NO_CALL gains of Q1 (+4.9 pp), Q2 (+2.7 pp) and P3-T (+5.4 pp) are almost entirely accounted for by lower call propensity. Thresholding P0 at the same rate yields the same joint within noise.

## 5. Conclusion

**The S4 prompts act on the 7B's call propensity, not on its decision quality.**
- Every prompt that reduces unnecessary calls does so by calling less often across the board. Missed calls and tool-item errors rise by nearly as much as NO_CALL accuracy improves.
- AUROC gains are ≤ 0.013.
- At a matched call rate the differences are within ±1 pp.

This matches the Q3 loop on V2g: every over-calling rule was a threshold shift (`S4_prompt_optimization_history.md` §2).
