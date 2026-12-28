# E1: call propensity versus tool discrimination on confirm3

**Decision:** D-104.
**Source:** `results/E1_analysis.json`, specifically the keys `matched_call_rate`, `auroc_exact`, `auroc_exact_diff` and `transitions`.

**Question:** when an arm changes joint accuracy or abstention on confirm3, is that because it changes *whether* the model calls (propensity), or *which* tool it can pick (discrimination)?

**The three registered instruments:**
1. **Forced choice** (request B): discrimination with the call decision removed.
2. **Exact AUROC of S\*** = log(1 − P(NO)) − log P(NO): how well the model's own call score separates tool from NO_CALL items, independent of any threshold.
3. **The matched-call-rate control.** The unmodified P0 is thresholded on S\* to the call rate the arm had *on development rows* (V2g; V2g-H for GEPA-native), with the threshold set on P0's development rows. The arm is then compared to that P0 on confirm3.
   - If the arm's gain disappears against this control, it was a propensity shift.

## 1. 7B prompt levers

| Arm | Call rate, all items (Δ vs P0) | Forced choice Δ | AUROC Δ [95 % CI] | Joint Δ vs P0 | Joint Δ vs P0 at matched call rate |
|---|---|---|---|---|---|
| Q2 | 48.32 (−0.82 [−1.64, −0.05]) | +0.09 [−0.82, +1.03] | +0.0002 [−0.0018, +0.0024] | +0.36 [−0.55, +1.27] | **+0.41 [−0.45, +1.27]** |
| P3T | 46.77 (−2.36 [−3.27, −1.50]) | +0.27 [−0.60, +1.19] | **+0.0034 [+0.0016, +0.0055]** | +0.50 [−0.41, +1.36] | **+0.86 [0.00, +1.68]** |
| QC2 | 49.14 (0.00) | +0.18 [−0.62, +1.01] | −0.0007 [−0.0024, +0.0009] | +0.32 [−0.50, +1.09] | +0.32 [−0.50, +1.09] |
| GEPA-native (descr.) | 50.73 (+1.59 [+0.73, +2.55]) | −0.09 [−1.29, +1.12] | −0.0012 [−0.0034, +0.0009] | −0.64 [−1.64, +0.32] | **−0.95 [−1.91, −0.05]** |

P0's own confirm3 call rate is 49.14 %.

**Findings:**
1. **Discrimination is unchanged.** No 7B prompt changes forced choice detectably (all |Δ| ≤ 0.27 pp). Only P3T changes AUROC, by +0.003, which is very small.
2. **Every NO_CALL effect is a propensity shift:**
   - Q2 and P3T call less, gaining NO_CALL accuracy (+1.09, +2.18) and losing on tool items.
   - GEPA-native calls more, losing −2.36 NO_CALL and gaining nothing that survives.
3. **The matched-call-rate control:**
   - **No prompt beats P0 by a meaningful amount.** Every upper bound is ≤ +1.68 pp.
   - **P3T's +0.86 [0.00, +1.68]** sits at the edge of significance. It is the same small residual seen on UTRB-v1 (S4: +0.88 [−0.11, +1.90]). It is far below the MME and consistent with the small AUROC gain.
   - **GEPA-native** is below P0 at its matched call rate (−0.95 [−1.91, −0.05]). This repeats E2's UTRB-v1 estimate (−0.95 [−1.97, +0.11]).
4. **P0's greedy decision already sits at the calibrated operating point.** P0-Cal − P0 = 0.00 [−0.36, +0.36], flipping 8 items each way.

**What this means for C1–C4:**
- The confirmed nulls are not threshold artifacts that calibration would rescue.
- The 7B's routing decision on confirm3 is bounded by its discrimination (forced choice 89.5 %), not by its threshold.

## 2. 1.5B base levers

| Arm | Call rate on tool / NO_CALL items | Forced choice Δ | AUROC Δ | Joint Δ |
|---|---|---|---|---|
| base + L3 | 91.0 / 20.0 (base 92.1 / 20.3) | −0.09 [−2.22, +1.99] | −0.0010 [−0.0057, +0.0042] | −0.50 [−1.82, +0.77] |
| base + P3 | 85.1 / 12.8 | **−3.91 [−5.70, −2.23]** | −0.0064 [−0.0138, +0.0008] | −0.14 [−1.68, +1.41] |

**The P3 prompt does two things:**
- it lowers the call rate (unnecessary calls −7.45, missed calls +6.27);
- it *damages* forced choice by −3.9 pp.

Its NO_CALL gain (+7.36) is propensity; its correct-tool loss (−7.64) is both propensity and discrimination. The joint effect nets to zero.

**The L3 description library** does nothing measurable on any instrument.

The 1.5B base has no frozen development threshold, so no matched-call-rate control is registered for C5 and C6 (preregistration §9.2).

## 3. Post-training

| Contrast | Forced choice Δ | AUROC Δ | NO_CALL Δ | Correct-tool Δ |
|---|---|---|---|---|
| SFT − base | **+13.91 [+10.83, +16.94]** | **+0.051 [+0.039, +0.065]** | +16.73 | +15.64 |
| GRPO-anchoring − base (descr.) | +12.55 [+9.75, +15.35] | +0.049 [+0.035, +0.062] | +21.00 | +0.27 |
| GRPO-anchoring − SFT (descr.) | −1.36 [−3.18, +0.45] | −0.003 (descr.) | +4.27 | **−15.36** |
| SFT − 7B P0 | +2.27 [−0.27, +4.78] | +0.0055 (descr.) | 0.00 | **+5.45 [+2.86, +8.06]** |

**SFT changes discrimination.** Forced choice and AUROC both move by large, significant amounts, and its NO_CALL gain is not bought with tool-item losses: missed calls fall by −3.09.
- Transitions from base: 386 items fixed and 30 broken. Of the 223 base unnecessary calls, 187 become correct abstentions; of the 184 wrong-tool items, 130 become correct.

**GRPO-anchoring has SFT-level discrimination** (forced choice 90.4 vs 91.7; AUROC 0.985 vs 0.988) **but a much more conservative call decision.**
- It abstains on 99.1 % of NO_CALL items and misses 20.0 % of tool items.
- Its joint deficit versus SFT (−5.55) is almost entirely propensity, which repeats the confirm2 finding that GRPO after SFT moves the call decision.

**SFT − 7B P0:**
- The two models abstain equally well on NO_CALL items: 94.8 % each.
- SFT's joint lead comes from calling on tool items the 7B skips (missed 2.55 vs 6.64 %) and a non-significant forced-choice lead.
- At both models' frozen thresholds (SFT-Cal − P0-Cal, D9) the joint difference is +0.59 [−1.23, +2.32]. So the size of the C9 gap depends on the operating point.
- These are tools SFT was trained to route to (`E1_confirm3_results.md` §5).

## 4. Frozen thresholds out of distribution

**The SFT-Cal threshold** was fitted on confirm2's top-20 score and is used here unchanged.
- It over-abstains on confirm3: the call rate on tool items falls from 97.3 to 86.7 % and missed calls rise to 13.3 %. Joint accuracy drops by −2.14 [−3.73, −0.59].

**The 7B P0-Cal threshold** (from UTRB-v1 V2g) is neutral on confirm3.

**Conclusion:** a threshold learned on one NO_CALL construction may help, do nothing or hurt on another. This supports the paper's claim that abstention conclusions depend on how NO_CALL is constructed, and argues against presenting calibration as a portable fix.

## 5. Summary

On confirm3 the propensity / discrimination split replicates the development-era picture:
- **Static prompts and description libraries** move the call threshold, or for P3 on the 1.5B damage discrimination, and none improves forced choice.
- **The call-score control:** at a matched call rate on the unmodified model's own call score, no 7B prompt shows a meaningful gain (≤ +0.86 pp).
- **Post-training (SFT)** changes discrimination: forced choice +13.9, AUROC +0.05.
- **GRPO after SFT** changes the call decision.
