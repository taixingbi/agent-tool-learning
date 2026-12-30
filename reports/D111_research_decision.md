# D-111 research decision

## Decision

**GO: there is sufficient evidence to finalize Paper 1.**

**And NO-GO for further GRPO expansion within the tested reward family.** This is a recommendation, not a separate registered outcome.

This follows the rule fixed in the preregistration (§11) before any result existed. The analysis's rule output is **GO**, for these reasons:
- **G3 has a discrimination effect.** Base + GRPO raises forced choice by +3.2 [+1.7, +4.7], supported after Holm.
- **The G5 pattern is clear and replicated.**
  - The missed-call reduction is supported (−13.4).
  - The false-call regression exceeds tolerance (+8.6).
  - Matched-rate, AUROC and forced-choice effects are bounded below the 3 pp MME.
  - The seed-43 run reproduces every G5 quantity within about 1 pp: missed −14.2, false call +9.5, forced +0.7, AUROC +0.1.
- **No single replication would change a central claim.**
  - CONDITIONAL GO was reserved for a G5 effect supported at seed 42 but not replicated. The relevant G5 effects are the threshold shift and the absence of any discrimination gain, and they replicate.
  - The only unreplicated positive effect is G3's forced-choice gain. It is small, just above the MME. It is inconsistent on the spent API-Bank set (−0.5) and is not central to the paper. It is reported as a single-seed secondary finding, not as a claim needing replication before submission.

## Why no further GRPO

1. **Mechanism.**
   - Group-relative advantages compare rollouts of the same prompt, so missed calls (CALL prompts) and false calls (NO_CALL prompts) never compete within a group.
   - Per-outcome reward weights therefore move the call threshold but cannot teach which prompts need a tool.
   - The registered R0/R1 ablation confirms this: R1 versus R0 moves G5 −3.2 missed and +2.2 false calls, with no discrimination change.
2. **Saturation.** From SFT starts, 60–85 % of GRPO groups carry no signal, as in PT-E, PT-R and N4-G.
3. **Calibration does as well or better.**
   - After standard SFT, a dev-calibrated threshold beats GRPO (−2.6 pp), and calibrated they tie.
   - After hard-negative SFT, an oracle-rate threshold reproduces G5 within +0.9 pp.
4. **Cost.** Each GRPO arm cost 44 GPU-minutes, for discrimination changes that are none (from SFT starts) or half of what 24 minutes of SFT delivers (from base).
5. **Any new GRPO work would be a different study,** not something Paper 1 needs. Examples: cross-prompt or paired CALL/NO_CALL rewards, learned critics, other models.

## What would change the decision

- **A fresh-holdout result that GRPO raises call AUROC or forced choice by ≥ 3 pp from an SFT start, at a matched call rate.** No such evidence exists across D-111's five runs, or across N4-G / N7.
- **A failure of the G5 seed-43 replication on a new population.** No new population is planned; the seed replication already agrees.

## Paper 1 readiness

- **Experiments:** complete for the three central contributions.
  1. **Intervention and attribution:** SFT, threshold, GEPA, and now GRPO, decomposed into propensity and discrimination.
  2. **Hidden regression:** hard-negative SFT across three families (D-110), plus GRPO's mirror-image regression (D-111).
  3. **Prevalence- and construction-dependent ranking reversal:** D-109 and D-110, plus the G5 vs G2 crossover at 59 % NO_CALL, with the false-call cost concentrated in hard lists.
- **Publication readiness:** not equated with experimental completion. The remaining work is writing:
  - integrate the D-111 bounded GRPO result into the ACL draft (a v2.1 copy; v2.0 untouched);
  - state the single-seed and single-model GRPO limitation;
  - keep the API-Bank double-evaluation disclosure (D-110 A3).
- **Venue:** the D-110 assessment is unchanged. Findings is the realistic target; Main is possible with hidden-regression-led framing, which D-111 strengthens.
