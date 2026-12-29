# Paper 1 ACL extension: manuscript evidence update (D-109, Tier 3)

**Date:** 2026-12-29 (ET).

**Scope:** an evidence update only. Manuscript v1.2 is **not modified**. The D-107 and D-108 updates are kept as written; this file states how Tier 3 changes them. The claim-by-claim status is in [ACL_final_claim_matrix.md](ACL_final_claim_matrix.md); the plan is in [ACL_manuscript_revision_plan.md](ACL_manuscript_revision_plan.md).

**Status line for every Tier 3 number:**

> "ACL-6 sealed holdout (new requests; evaluated once), registered primary population excluding semantic near-duplicates of training or earlier evaluation requests (426 requests); routing decision only (tool identifier or NO_CALL)".

## 1. Proposed narrative

**Provisional title:** *Beyond Joint Accuracy: Disentangling Tool Discrimination and Call Decisions in LLM Tool Routing*.

**Thesis:** routing quality has three separable components:
- **tool-selection discrimination:** forced choice;
- **call-decision discrimination:** call-score AUROC;
- **call criterion:** call rate.

A single joint-accuracy number at one prevalence mixes them. In two small model families and three evaluation tiers:
1. **Standard SFT raises discrimination.** The gain survives a development-calibrated threshold and matched call rates, and it holds in distribution, on a new sealed set and (more weakly) externally.
2. **Input-side optimization and thresholds move only the criterion.** That covers a corrected, model-specific GEPA.
3. **Hard-negative SFT moves the criterion strongly towards NO_CALL.** It adds call-decision discrimination only on near-miss negative lists. Its large missed-call cost is invisible to joint accuracy and reverses method rankings as prevalence changes.

**Framing rules:**
- **SDT is the lens, not the contribution.** Cite Green & Swets, Cacioli 2026, AgentAbstain 2026 and Gupta 2026.
- **Prevalence reweighting and prior-adjusted thresholds are standard tools.** Cite Saerens 2002, Lipton 2018 and Brabec 2020.

## 2. Changes to the contribution statements

| # | D-108 wording (summary) | D-109 evidence | New wording (draft) |
|---|---|---|---|
| 1 | Controlled attribution study | Tier 3 adds a corrected GEPA and a new sealed holdout | "We attribute the effects of prompt optimization (including a corrected, model-specific GEPA), standard SFT, hard-negative SFT and threshold calibration to three separate quantities, on the same items and on a fresh sealed holdout." |
| 2 | SFT raises forced-choice discrimination in distribution; small or seed-dependent externally | forced +7.9 / +5.3; H2 +9.0 / +6.4 beyond the calibrated threshold; +9.6 / +9.5 at matched rate | Keep the D-108 sentence. **Add:** "On a new sealed holdout, standard SFT improves joint accuracy at 50 % NO_CALL by 9.0 (Qwen) and 6.4 (Granite) points beyond a development-calibrated base threshold, and by 9.5 points at a matched call rate." |
| 3 | Transfer to unseen tools (both), unseen families (Qwen) | Tier 3 secondary: unseen family Qwen +11 CALL / +9 forced, Granite +12 / +6 | Keep as is; Granite family transfer as "positive in a secondary analysis of a second holdout (84 requests); not a registered test". |
| 4 | Hard negatives: external effect is abstention; CALL −4 to −28 | **H3 supported:** missed calls +26.9 / +19.0; AUROC interaction +27.0 / +24.1 (hard − rand lists); matched-rate cost −1.0 (n.s.) / −3.2 | **Replace with:** "Hard-negative SFT mainly moves the call criterion towards NO_CALL. Missed calls rise by 19–27 points on tool-requiring requests, in both families and both seeds, while forced-choice selection is unchanged. Its call-decision discrimination improves only on candidate lists of near-miss tools (AUROC from chance to 0.76–0.79). At a matched call rate most of its cost disappears." |
| 5 | Leakage-controlled protocol | ACL-6 adds a semantic-near-duplicate rule (bge-m3 ≥ 0.90, registered before inference) | Add one sentence; report the 66 excluded requests and the full-holdout sensitivity (identical classes). |
| **6 (new)** | — | H4 and H5 supported | "Joint accuracy conceals operationally important regressions: hard-negative SFT raises joint accuracy over the base model by 4.0 / 1.5 points while losing 15.9 / 7.4 points on tool-requiring requests, and the ranking of standard vs hard-negative SFT reverses between 10 % and 90 % NO_CALL (−21 → +13 points; −16 → +10)." |
| **7 (new; scoped null)** | E2 GEPA NO-GO (7B, one configuration) | H1 not supported (both families) | "A corrected, model-specific GEPA (official implementation, local 7B reflector, two seeds per model) did not improve tool-selection or call-decision discrimination; its one selected gain was a criterion shift reproduced by a calibrated threshold." |

## 3. New main-paper material

1. **Figure: the three dimensions per intervention** (Tier 3), shown as forced accuracy, AUROC and call rate. This replaces the joint-accuracy bar chart.
2. **Figure: joint accuracy vs NO_CALL prevalence**, one panel per family, arms R0, R2, R3, R4, R5, R6 and R7. Show the crossover at p ≈ 0.59 and label it "reweighted from fixed class pools".
3. **Table: the matched-rate comparison** (deployable, cal-derived τ).
4. **Table: hidden regressions**, the H4 pairs with joint vs CALL accuracy.
5. **Figure: hard vs random negative lists** (AUROC and CALL accuracy, R0 / R4 / R5). This is the mechanism.
6. **Prompt-optimization paragraph and table**, covering E2 plus ACL-6:
   - the corrected defect;
   - the budget and the empty-reflection rate;
   - the selection outcome (3 of 4 runs gave no improvement);
   - the holdout null.

## 4. Claims that must not be made

- That separating criterion and discrimination, or reweighting prevalence, is novel.
- "Prompt optimization cannot improve tool routing" (only this GEPA configuration was tested).
- "Hard negatives improve call decisions" without the near-miss-list qualifier, or "hard negatives cost only abstention" without the matched-rate result.
- Any pooled accuracy across ACL-1, ACL-6 and the external benchmarks.
- "Uncontaminated" for any data, or "unseen" without "excluded from this study's training inputs".
- Equivalence of the GEPA prompt and P0 (not registered).
- That optimizer robustness was shown (only 1 of 4 runs changed the prompt).
- That compute was matched between prompt optimization and SFT.
  - **GEPA:** 4–6 min per run on a shared GPU; 1.2–1.4 M target prompt tokens and about 90 k reflection tokens per run.
  - **SFT:** 24–47 min of training per adapter.
  - Report this descriptively.

## 5. Compute to report (Responsible NLP checklist C1)

- **D-109:** one gpu-node-1 window, 1 h 55 min 36 s of exclusive RTX 3090 use, including a 102 s failed start, all inference.
  - **GEPA:** 4 runs + 2 smoke runs; 11,733 target requests; 312 reflections.
  - **Evaluations:** 36,520 selection rows; 26,400 calibration rows; 59,040 holdout rows (each calibration and holdout row = greedy + forced).
- **Cumulative ACL extension:** D-107 about 5.6 GPU-h; D-108 about 0.35 GPU-h; D-109 about 1.9 GPU-h.
