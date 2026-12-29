# ACL5 preregistration amendments (D-108)

The preregistration ([ACL5_preregistration.md](ACL5_preregistration.md)) is frozen by hash in `results/ACL5_freeze.json`. Amendments live in this separate file so the frozen hash stays valid.

## A1: direction of the evidence-class labels (written after the registered run)

**Defect.** The registered analysis reuses the frozen D-106 class function `acl2_analyze.classify`. It checks Holm p < 0.05 before checking the sign, so a **significantly negative** effect gets the label "supported, below the +3 pp minimum meaningful effect".

The preregistration text has the same gap ("supported, below …: p < 0.05 but effect < +3"). The hypotheses, however, are one-directional (an improvement), and the intended class for a significant effect in the wrong direction is "not supported".

The defect was invisible in D-107: every significant primary effect there was positive, so the D-107 labels are unaffected.

**Correction.** `paper1-post-training/acl/acl5_class_fix.py` (output `results/ACL5_class_correction.json`) does three things:
1. It relabels a primary contrast with Holm p < 0.05 **and** a negative effect as "not supported (significant effect in the opposite direction)".
2. It leaves every other label as registered.
3. It recomputes the hypothesis classes and the decision with the frozen `acl5_analyze.decide`.

It does not modify `results/ACL5_analysis.json` and computes no new statistic.

**Affected contrasts:**

| Contrast | Effect [95 % CI], Holm p | Registered label | Corrected label |
|---|---|---|---|
| C1g_bfcl (Granite AUROC E3 − E2, BFCL) | −3.4 [−4.8, −2.1], < 0.001 | supported, below +3 | not supported (opposite direction) |
| C1q_bfcl (Qwen, BFCL) | −3.0 [−4.6, −1.7], < 0.001 | supported, below +3 | not supported (opposite direction) |
| C1q_w2c (Qwen, When2Call) | −2.1 [−3.2, −1.0], < 0.001 | supported, below +3 | not supported (opposite direction) |

**Consequence:** no hypothesis class changes (H1 partially supported, H2 inconclusive, H3 not supported, H4 partially supported, H5 supported), and the registered decision stays **CONDITIONAL GO**. Every D-108 report uses the corrected labels and names this amendment.

## Other disclosures (no amendment needed)

- **Degenerate history-clean bootstraps.** The When2Call history_clean subset has 6 tool and 2 NO_CALL decision items. Its AUROC bootstrap is degenerate (resamples without positives or negatives), so the two robustness intervals are NaN. The registered robustness rule never uses that subset, because it applies history_clean to MetaTool only.
- **Exploratory analyses.** `acl5_exploratory.py` (forced choice by K; minimal pairs) was written after the registered run and is labelled exploratory everywhere.
- **Dev accuracy in the job log.** The dev splits printed dev joint accuracy in the job log (the harness's standard dev line). Dev results were used only for the gate and the E1b thresholds. No model, prompt, threshold or subset was changed in response.
