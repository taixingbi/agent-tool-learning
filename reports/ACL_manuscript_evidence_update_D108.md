# Paper 1 ACL extension: manuscript evidence update (D-108, Tier 2)

**Date:** 2026-12-29 (ET).

**Scope:** an evidence update only. Manuscript v1.2 is **not modified**, and the D-107 update ([ACL_manuscript_evidence_update_D107.md](ACL_manuscript_evidence_update_D107.md)) is kept as written. This file states how the Tier 2 external results change the D-107 wording. The full ACL revision follows the conditions in [ACL5_research_decision.md](ACL5_research_decision.md).

**Status line to use whenever Tier 2 numbers appear:**

> "routing-only evaluation of official BFCL v4 single-turn and MetaTool items, and an adapted evaluation of When2Call (tool_call vs cannot_answer); not official benchmark scores".

## 1. Contribution statements: D-107 draft wording → D-108 wording

| # | D-107 draft (evidence update D-107 §1) | D-108 external evidence | New wording (draft) |
|---|---|---|---|
| 2 | "In two model families …, LoRA SFT raises forced-choice tool discrimination by 6.5–13.2 pp at an unchanged call rate; re-thresholding the base model does not reproduce it." | BFCL +2.2 / +2.9 (base at 92–94 %); MetaTool Granite +7.3 at seed 42, +0.5 at seed 43; Qwen −2.0 / −3.4 | Keep the in-distribution sentence. **Add:** "On external benchmarks with short candidate lists (BFCL, When2Call) the forced-choice gain is small (+2–3 pp) because base models are near ceiling. On MetaTool (K = 10, similar distractors) it is seed- and family-dependent; we therefore do not claim external transfer of the discrimination gain." |
| 3 | "The gain transfers to tools excluded from training in both families, and to held-out tool families in Qwen …" | strict-unseen external subsets: same as above | Keep, scoped to "within the ACL-1 distribution". **Add:** "This transfer does not carry over at the same size to independently built tool inventories (BFCL, MetaTool)." |
| 4 | "Hard negatives mainly improve the call/no-call decision (AUROC 0.54→0.81 and 0.55→0.83 …); we find no reproducible abstention cost on unfamiliar tools." | External AUROC E3 − E2: BFCL −3.4 / −3.0; When2Call +0.5 / −2.1; MetaTool +1.9 / +1.5. CALL accuracy E3 − E2: −4 to −28 pp, both families, both seeds. Standard SFT alone raises external AUROC (+1.5 to +11.0). | **Replace with:** "On the in-distribution holdout, hard negatives were the only arm that made the call score informative. On external benchmarks, standard SFT already raises call-decision AUROC, and hard negatives add little (≤ +1.9 points) or reduce it (−3 points on BFCL); their main external effect is more abstention, which costs 4–28 pp of CALL accuracy on tool-requiring requests, consistently across both families and both seeds." |
| 5 | Leakage-controlled protocol; holdout spent | Tier 2 adds an external contamination audit with three exposure forms; all Tier 2 test splits are spent | Add one sentence on the external audit, and state that BFCL items are not project-history-clean. |

## 2. New items for the paper

1. **External validity section (main text or appendix).**
   - One table: E0 / E2 / E3 × three benchmarks × two families, giving joint, forced, CALL accuracy, NO_CALL accuracy and AUROC ([ACL5_external_benchmark_results.md](ACL5_external_benchmark_results.md), "Levels").
   - One figure: CALL vs NO_CALL accuracy per arm, showing the abstention shift.
   - Wording: "partial external support".
2. **Standard SFT's joint-accuracy gain is external and not a threshold artefact.** It is +2.3 to +17.3 pp on all six family × benchmark cells. It beats a benchmark-calibrated base threshold (E1b) with CI > 0 in 5 of 6 cells, and the matched-rate base by +2.4 to +11.4. This is the most robust positive Tier 2 result.
3. **Threshold transfer goes both ways.** The frozen D-107 Qwen threshold costs −11.6 pp on BFCL and gains +10.2 on MetaTool. This extends the D-107 prevalence caveat; the π-sweep figure stays.
4. **Benchmark relations.** When2Call test is derived from BFCL v2 live, so the two are reported as one source group. MetaTool is the independent check.
5. **Ceiling and K.** BFCL forced-choice gains are larger where the base has headroom (exploratory: Qwen K = 4, +7.6). This is consistent with the D-107 K figure, so the K figure stays and gets an external point.

## 3. Claims that must not be made

- "Post-training generalizes to public benchmarks" (unqualified).
- "Hard negatives improve call-decision discrimination" (unqualified), or "hard negatives have no abstention cost".
- Any Tier 2 number presented as an official BFCL / When2Call / MetaTool score.
- "Uncontaminated" for any external benchmark (pre-training exposure is unknown, and BFCL is part of project history).
- Two families and two seeds as "universal" generalization.
- That the transferred prompt is an optimized prompt baseline. Unchanged; Tier 3 is the place for that.

## 4. Reviewer concerns after Tier 2

| Concern | Status |
|---|---|
| External validity | partially addressed: three benchmarks in two source groups; mixed results reported in full |
| Contamination | addressed for direct exposure. BFCL / When2Call are project-history exposed; pre-training is unknown. |
| Abstention trade-off | **new concern**, quantified |
| Seeds / families | two of each. MetaTool's seed disagreement shows two seeds are not enough for that claim. |
| Prompt-optimization baseline | open (Tier 3) |
| Human validation, LaTeX port, 8-page limit | open (unchanged) |
