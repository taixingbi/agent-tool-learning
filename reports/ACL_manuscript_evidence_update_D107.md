# Paper 1 ACL extension — manuscript evidence update (D-107)

**Date:** 2026-12-29 (ET).

**Scope:** this is an evidence update only. Manuscript v1.2 is **not modified**. The full ACL manuscript revision follows after Tier 2 and Tier 3 ([next-phase plan](ACL_next_phase_plan.md)).

**Applies to:** the contribution statements in [ACL_manuscript_revision_plan.md](ACL_manuscript_revision_plan.md) §1. Seed-42 numbers; seed 43 in [ACL4_unified_results.md](ACL4_unified_results.md) §5.

## 1. Contribution statements: status after the ACL-1 holdout

| # | Statement (revision plan §1) | Bracketed condition | D-107 evidence | New wording (draft) |
|---|---|---|---|---|
| 2 | The asymmetry: SFT moves sensitivity | "pending Granite P1–P3" | P1 +5.2, P2 +6.5, P3 +6.2, all supported. M0 at M3's call rate: 57.8 vs 62.5 (Granite), 50.8 vs 62.1 (Qwen) | "In two model families (Qwen2.5-1.5B, Granite 3.1 2B), LoRA SFT raises forced-choice tool discrimination by 6.5–13.2 pp at an unchanged call rate; re-thresholding the base model does not reproduce it." |
| 3 | Generalization to unseen tools / families | "pending P4/P5" | unseen tools: +7.1 (Granite) and +15.6 (Qwen); families: P5 +10.8 supported, P4 +3.5 [−0.0, +7.1] inconclusive (7 / 8 families positive; seed-43 rerun +5.9 [+2.4, +9.7]) | "The gain transfers to tools excluded from training in both families, and to held-out tool families in Qwen; for Granite the family-level estimate is positive but not significant (+3.5 pp, 95 % CI [−0.0, +7.1])." |
| 4 | Hard negatives act on both axes | "pending P6 + secondary" | P6 +2.9 (below +3 pp); call AUROC +0.27 in both families; missed calls on unfamiliar tools +5 pp in Qwen, −5 pp in Granite at seed 42; sign flips at seed 43 | "Hard negatives mainly improve the call/no-call decision (call-score AUROC 0.54→0.81 and 0.55→0.83; NO_CALL accuracy +25 and +36 pp) and add a small tool-discrimination gain; we find no reproducible abstention cost on unfamiliar tools." **Replaces** the D-106 exploratory "abstention concentrated on unfamiliar tools". |
| 5 | Leakage-controlled benchmark protocol | — | used once; all gates passed; holdout now spent | unchanged; add "evaluated once; the evaluation set is spent" |

## 2. New items for the paper

- **Prevalence caveat for threshold baselines.**
  - A dev-fitted threshold assumes dev prevalence: 50 % NO_CALL in dev against 26 % in eval.
  - It lowered Qwen base joint accuracy by 9.5 pp.
  - The paper should report the matched-call-rate control next to the calibrated baseline, and the π-sweep figure (revision plan §4, item 5) becomes more important.
- **Candidate-set size.** Every SFT gain grows with K. Granite forced-choice M3 − M0 is 0.0 pp at K = 5 and +11.5 at K = 100; Qwen's is +5.9 and +23.7. This is a natural main-paper figure (exploratory).
- **Transferred prompt on Granite** (M2):
  - joint −2.5, forced −2.2;
  - it lowers the call rate indiscriminately.

  Report it as a transfer result only.

## 3. Figures and tables to regenerate from D-107 outputs

All from `results/ACL2_analysis.json` / `results/ACL4_secondary.json`:
- the two-axis plane, both families;
- transfer by track;
- the hard-negative table by track;
- forced choice vs K.

## 4. Claims that must not appear

- "SFT generalizes to unseen tool families" without the Granite qualifier;
- "hard negatives cause abstention on unfamiliar tools" as a general statement;
- any claim of universality across model families;
- any claim that prompt optimization cannot match SFT on Granite.
