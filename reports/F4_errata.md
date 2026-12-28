# F4 — Errata and claim revisions for Paper 1 (D-105)

This record lists every correction made in manuscript v1.2 relative to v1.0 and v1.1, and the reason for each.
- **Earlier versions are not edited.** v1.0 (`v1.0_2026-12-27/`), v1.1 (`v1.1_2026-12-28/`), the E2 supplement and
  all historical reports keep their original text. This file is the record of what changed.
- **Two kinds of entry.**
  - **Erratum:** a statement that was wrong when written.
  - **Claim revision:** a statement that was correct for the evidence at the time, and is revised because of the
    post hoc F1 / F2 analyses.

## Errata

| Id | Location (v1.0 / v1.1) | Was | Correct | Effect |
|---|---|---|---|---|
| E-01 | §3.1 Problem formulation | "Each request is instantiated at K ∈ {5, 10, 20, 50, 100} with the same gold tool and nested distractors." | The same gold tool appears at every K. Each K's distractors are drawn separately: about 75 % of K = 5 tool distractors reappear at K = 10, and no request's K = 5 set is contained in its K = 10 set (F1 §1). | Wording only. The five K-variants are still one cluster, so every CI is unaffected. |
| E-02 | §4.2, Table 2 (UTRB-v1 row) | "Annotations … These are annotations, not exclusions." with "an ambiguity flag" | Unchanged, plus: the ambiguity flag covers 465 items / 93 requests on UTRB-v1, 207 / 62 on confirm2 and 62 / 14 on confirm3 (F1). | Adds counts; no change of meaning. |
| E-03 | §6 and §11 vs Fig. 11 (v1.1) | UTRB-v1 SFT − base given as +13.5 in the text and +13.38 in Fig. 11 without explanation | Two stored runs of the same checkpoints give +13.49 and +13.38. v1.2 states both. | Presentation. |
| E-04 | Table 4 vs §9 (v1.0 / v1.1) and Fig. 11 (v1.1) | UTRB-v1 7B − SFT printed as −1.5 [−3.6, +0.6] (Table 4) and −1.6 [−3.6, +0.5] (§9); SFT − 7B +1.65 [−0.39, +3.70] (Fig. 11) | Different stored runs and bootstraps of the same contrast give +1.48 to +1.65, and every CI includes 0. v1.2 reports the range once and keeps the registered counterpart in the figure. | Presentation; no conclusion changes. |
| E-05 | Execution and decision reports (E1) | "196 items / 114 requests decide C9" | Correct as stated (requests with any disagreement item). F2's noise analysis uses the 108 requests with a nonzero net. Both definitions are now given. | Clarification. |
| E-06 | `reports/F2_sensitivity_preregistration.md` §0 (frozen; not edited) | "D-091 on confirm2" | The confirm2 decision is D-095 (`results/PT_confirm2_freeze.json`). The reference is a label only; the file path it gives is correct, and no procedure is affected. Corrected in the unfrozen F2 / F4 reports. | Clarification |

## Claim revisions (from F1 / F2; rules frozen before the F2 results)

| Id | Location (v1.1) | v1.1 statement | v1.2 statement | Basis |
|---|---|---|---|---|
| R-01 | Abstract, §1 findings, §11.2, §12, §14 | "On the newest set, the post-trained 1.5B exceeded the prompted 7B by +2.7 pp [+1.0, +4.4] … a small advantage for the fine-tuned router on seen tools" | "On confirm3 the fine-tuned 1.5B router at least matched the prompted 7B. The registered +2.7 pp was confined to tool items whose gold tools mostly occurred in SFT's training data. It was not detected without them (+0.3 [−1.6, +2.1]), was fragile to a few label errors, and was not detected on the two other sets." Removed from the abstract's main findings; kept as a secondary result. | F2 §1.3 / §3: the familiar-gold exclusion loses significance, and an adversarial m of 3 requests ≤ 5 %. The frozen downgrade rule fired (F3 Claim D). |
| R-02 | Abstract, §7.5, §11.4 | "Every input-side contrast was a confirmed null … Prompts changed only propensity." | Kept, and qualified: the null holds at the evaluated 50 % NO_CALL mix and in every flag-based exclusion. Because the prompts' effects are call-propensity shifts, joint-accuracy effects depend on the NO_CALL share. On a NO_CALL-dominated subset (88 % NO_CALL) the 1.5B P3 prompt exceeded +3 pp while lowering correct-tool accuracy. | F2 §1.3: the frozen rule for Claim A fired on C6 in S3a. |
| R-03 | §8.1 | "Frozen thresholds do not transfer reliably." | Kept, and the documented NO_CALL score distributions that account for the reversal are added. The construction-based explanation is labelled a hypothesis. | F2 §5; F3 Claim E. |
| R-04 | §13 Labels | "Proposed check: a targeted human audit of those items, not performed (§14)." | "The research owner decided not to conduct human annotation. In its place we report automated data-quality checks (F1) and post hoc sensitivity analyses (F2). Automated checks cannot establish semantic label validity." Removed from "open steps". | The owner's decision (D-105 brief). |
| R-05 | §14 Open steps | The human label audit is listed as the first open step | Removed; human validation is recorded as an accepted limitation, not as pending work. | The owner's decision. |
| R-06 | §1 Findings; abstract | "a hard-negative gain of +7.7 pp on the development benchmark reversed on an independent set (−5.0 pp)" | Kept, and moved to the secondary findings. | F4 evidence matrix G (secondary). |

## Not errors, recorded for completeness

- **Confirm2 CIs in F2 differ from the registered CIs by ≤ 0.09 pp.** The cause is the bootstrap seed. The
  registered values are printed.
- **F1 internal fields.** The `invalid` field in `results/F1_data_quality_audit.json` reads 0. Correct counts are in
  `results/F1_prediction_outcomes.json`. A draft count of 8 "exact duplicates" in confirm3 was an ASCII-tokenizer
  artifact on non-English requests; it was corrected before any report used it, and the corrected count is 0.
- **F2 UTRB-v1 GRPO-anchoring forced-choice values are invalid.** The file used carries no forced-choice field. They
  are not used anywhere.
