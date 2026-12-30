# D-110: cross-dataset and cross-model generalization of the three findings

**Date:** 2026-12-29 (ET).

**Sources:**
- `results/D110_analysis.json` (the registered analysis, final run after amendment A3);
- tables in `paper1-tool-routing/paper/d110_materials/tables.md`;
- figures `fig_d110_prevalence.pdf` and `fig_d110_tradeoff.pdf`.

**The three findings tested:**
- **H1, intervention and attribution:** standard SFT helps beyond threshold calibration.
- **H2, hidden regression:** hard-negative SFT raises missed calls.
- **H3, distribution-dependent ranking reversal:** the ranking of standard vs hard-negative SFT flips with NO_CALL prevalence.

**Populations:**
- **API-Bank test:** 212 dialogues, 1,596 k5 / k10 items; independent provenance; routing-only. Its native lists are a CALL-only secondary.
- **ACL-7 holdout:** 207 requests after excluding 33 semantic near-duplicates; 1,656 items.

**Common to both:** NO_CALL items are **gold-removed** candidate lists, and the cluster bootstrap uses 10,000 resamples.

## 1. Registered outcome

| Finding | API-Bank (independent) | ACL-7 (fresh internal) |
|---|---|---|
| **H1** SFT + τ − base + τ at 50 % NO_CALL (≥ +3) | **supported**: Qwen +11.8, Granite +12.5, OLMo +11.8 | **supported**: +8.9, +10.0, +13.8 |
| **H2** HN − SFT missed-call rate (≥ +5) | **supported**: +32.8, +8.9, +23.8 | **supported**: +25.2, +20.2, +22.7 |
| **H3** reversal (SFT better at 10 % NO_CALL **and** HN better at 90 %) | **partially supported**: Qwen and OLMo reverse; **Granite does not** (SFT still ahead at 90 %, −4.0 [−5.7, −2.4]) | **partially supported**: Qwen and Granite reverse; OLMo's 90 % end is +1.8 [−0.7, +4.3], inconclusive |

**Every H1 and H2 primary is supported** in all three families on both datasets. Holm over 24; p < 0.001 for each of these.

**The H3 "SFT ahead at 10 % NO_CALL" end is supported in 6 of 6 cells.** The "HN ahead at 90 %" end is supported in 4 of 6, inconclusive in 1 and opposite in 1.

**Seed 43** (Qwen, Granite; secondary) reproduces H2: HN − SFT missed calls +22.2 and +23.3 on API-Bank.

## 2. Mechanism (secondary)

**Standard SFT moves discrimination.** In every cell, forced-choice accuracy and AUROC rise:

| | API-Bank | ACL-7 |
|---|---|---|
| Forced-choice accuracy | +3.6 to +8.3 | +4.0 to +6.9 |
| AUROC | +8.9 to +11.6 | +8.1 to +10.9 |

At a deployable matched call rate, SFT − base is +11.0 to +12.9 (API-Bank) and +9.1 to +14.4 (ACL-7).

**Hard-negative SFT lowers the call rate and also loses discrimination on these sets.**
- **Call rate:** HN − SFT is −3.3 to −22.8 points.
- **Pooled AUROC is lower:** −3.7 to −7.7 in all six cells.
- **The regression survives propensity control:** at a matched call rate HN − SFT is still −4.6 to −9.0 (API-Bank) and −10.5 to −11.9 (ACL-7).
- **A divergence from D-109:**
  - **D-109 (ACL-6):** there the matched-rate gap nearly vanished (−1.0 / −3.2), and hard negatives gained +24 to +27 AUROC on hard lists led by dataset-offered near-miss tools.
  - **Here:** with gold-removed NO_CALL lists, the hard-list AUROC gain is small (ACL-7: +2.0, +4.5, +1.1) and the random-list loss dominates.
  - **The construction of the NO_CALL list decides whether hard negatives look like a pure criterion shift.** That is a narrowing of the D-109 mechanism claim.

**Candidate-list difficulty (ACL-7; H3 secondary):**
- **On random lists:** HN − SFT is −36 to −42 at 10 % NO_CALL and −2 at 90 %, so there is no reversal. Hard negatives abstain from easy calls; missed calls rise +40 to +47.
- **On hard lists:** HN − SFT is about 0 at 10 % and +5.8 to +13.7 at 90 %.
- **Conclusion:** the reversal comes from hard lists. Candidate-list difficulty, not only prevalence, decides the ranking.

**Hidden regression vs the base model.** This is the D-109 H4 pattern, reported as a secondary result.

| | Joint accuracy | CALL accuracy |
|---|---|---|
| API-Bank, Qwen | +12.2 | −29.3 |
| API-Bank, OLMo | +14.0 | −20.9 |
| ACL-7, Qwen | +3.6 | −18.2 |
| ACL-7, Granite | +0.1 | −12.2 |
| ACL-7, OLMo | +7.4 | −13.4 |

- **Five of six cells show the pattern:** hard-negative SFT matches or beats the base on joint accuracy while losing many tool-requiring requests.
- **Granite on API-Bank is the exception.** Its base model already misses 47.7 % of calls, and hard negatives *improve* CALL accuracy (+15.8).

**API-Bank native lists (CALL only, the dataset's own 1–4 APIs; secondary):**

| Family | Correct tool: base → SFT → HN | Missed calls: SFT → HN |
|---|---|---|
| Qwen | 81.2 → 88.0 → 65.9 | 5.5 → 21.8 |
| Granite | 58.9 → 73.2 → 70.7 | |
| OLMo | 76.9 → 74.7 → 64.2 | 7.0 → 20.8 |

**The existing GEPA prompt (Qwen; D-109's selected prompt, not re-optimized):**
- **Against base:** joint +2.2 on API-Bank and +2.4 on ACL-7 at 50 %, with CALL −1.8 and −4.7.
- **Against the calibrated base:** −2.7 and −0.8.
- **Reading:** once more, a criterion shift and no discrimination gain (forced −0.1 / −2.3; AUROC −0.5 / +0.4).

## 3. Interpretation (kept separate, as registered)

**Cross-dataset (API-Bank vs earlier sources).**
- **What replicates:** H1 and H2 replicate on CALL requests from an independent provenance (hand-written APIs, dialogue context) in all three families.
- **What depends on construction:** H3 replicates only partly, and depends on how NO_CALL lists are built.
- **Scope:** API-Bank NO_CALL items are gold-removed lists, not natural no-tool requests, so conclusions about natural NO_CALL behaviour still rest on Tiers 1–3.

**Cross-model (third family).**
- **OLMo 2 7B** reproduces H1 and H2 on both datasets, and H3 on API-Bank. It was trained with the identical LoRA recipe on the identical frozen data.
- **Three families are not universality.**

**Scale.**
- **OLMo is 3.5–4.7× larger** than the other two, and its effects are the same size, not systematically different: H1 +11.8 / +13.8; H2 +23.8 / +22.7.
- **This is no isolated scale effect.** OLMo changes family **and** size together, so it is evidence that the findings hold at 7B, not a test of scale.

**What does not replicate:**
- the D-109 claim that the hard-negative cost is "mostly a criterion shift";
- the claim that hard negatives' discrimination gain on near-miss lists is large.

Both depend on the NO_CALL construction and should be stated conditionally.
