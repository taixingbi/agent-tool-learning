# D-111 manuscript evidence update (GRPO)

**Status of the drafts:** neither the ACL draft v2.0 (`paper1-tool-routing/paper/v2.0_acl_2026-12-29/`) nor manuscript v1.2 is modified. Changes go into a new copied version (v2.1) when the draft is revised.

**Materials:** manuscript-ready tables and figures are in `paper1-tool-routing/paper/d111_materials/`:
- `tables.md`, Tables 1–8;
- `fig_d111_prevalence.pdf`, `fig_d111_tradeoff.pdf` and `fig_d111_training.pdf`.

## 1. New evidence and how strong it is

| Evidence | Population | Strength |
|---|---|---|
| G5 (HN-SFT + GRPO) cuts missed calls by 13.4 pp and raises false calls by 8.6 pp. It has no forced-choice, AUROC or matched-rate gain. | ACL-8, fresh sealed, 190 requests | Confirmatory (Holm). Replicated by seed 43 and by reward R0. Descriptively the same on ACL-7, API-Bank and dev. |
| GRPO's own hidden regression: G5 − G2 joint +2.2 while NO_CALL −8.8. | ACL-8 | Descriptive rule on the registered contrasts. Replicated by seed 43 and R0. |
| G5's false-call cost is in hard lists: +16.6 false calls vs +0.5 on random lists. | ACL-8 subsets | Secondary, uncorrected. |
| G5 vs G2 ranking reverses across prevalence (crossover at 59 % NO_CALL). | ACL-8 | Secondary; ends tests both significant, in opposite directions. |
| G4 (SFT + GRPO): every discrimination and matched-rate contrast is bounded below the 3 pp MME. G4 is below SFT + calibrated threshold (−2.6). | ACL-8 | Confirmatory (bounded nulls; not equivalence tests). |
| G3 (base + GRPO): forced choice +3.2 (supported); AUROC +2.1 and matched rate +2.2, significant but below the MME. | ACL-8 | Confirmatory, single seed. Present on ACL-7 and dev, absent on API-Bank. |
| A cost-sensitive reward (R1) moves G5 further along the same trade-off than R0 (−3.2 missed, +2.2 false, joint +0.3). | ACL-8 | Secondary. |
| GRPO cost: 44 GPU-minutes per 100-step arm; 60–85 % of groups carry no signal from SFT starts. | training logs | Measured. |

## 2. Claims to strengthen

- **Hidden regression is a general property of single-metric post-training selection, not of hard-negative SFT alone.**
  - Hard-negative SFT hides a CALL-accuracy loss behind a joint gain (D-110, three families).
  - GRPO from that checkpoint hides the mirror-image NO_CALL loss behind a joint gain (D-111).
  - Suggested sentence: "Both supervised and reinforcement post-training improved aggregate accuracy while degrading one decision class by 9–17 pp."
- **Attribution needs the decomposition.**
  - GRPO's apparent recovery from over-abstention is fully explained by call propensity: AUROC −0.1, matched rate +0.7 [−0.5, +1.8], oracle-rate threshold within +0.9.
  - This extends the D-109 finding about GEPA (criterion shift) to RL.
- **Ranking reversal depends on prevalence and list construction.**
  - A new GRPO instance: G5 beats G2 at low NO_CALL prevalence and loses at high prevalence (crossover 59 %).
  - Its false-call cost appears almost only on near-miss lists.

## 3. Claims to add (bounded)

- "Routing GRPO with group-relative advantages, applied after SFT, did not change tool-selection or call-decision discrimination on a fresh holdout. All discrimination and matched-rate contrasts were bounded below 3 pp (one model, Qwen2.5-1.5B; seed 42, with a seed-43 replication for the hard-negative start)."
- "From the base model, GRPO improved forced-choice tool selection by 3.2 pp, about half of standard SFT's gain, at roughly twice its GPU time (single seed)."
- "A cost-sensitive reward that penalised missed calls more than false calls changed how far GRPO moved the call threshold, not whether it discriminated better."

## 4. Claims to narrow

- **Any reading that RL "fixes" the over-abstention of hard-negative training:** it trades missed calls for false calls, beyond the registered 5 pp tolerance.
- **Any statement about GRPO in general:** results are for one model and one reward family (group-relative, per-outcome weights), with a 100-step budget. Say so explicitly.
- **Comparisons with the calibrated threshold:** GRPO beats a dev-calibrated threshold only where calibration fails under cal-to-holdout shift (hard-negative start). After standard SFT the threshold wins.

## 5. Claims to remove

None. No earlier claim is contradicted.
- The earlier GRPO findings (PT-E S3 fail; N7 "threshold effect") are consistent with D-111, which now confirms them on a fresh holdout with a cost-sensitive reward.

## 6. Disclosures to keep or add

- **Keep:** API-Bank was evaluated twice because of the D-110 item-id defect (A3). D-111 uses API-Bank only descriptively.
- **Add:**
  - ACL-8 contamination audit: 147 exact overlaps with discontinued pre-ACL training files (none with any D-107/D-111 training file or any evaluation set); 26 near-duplicates excluded.
  - ACL-8's unseen-tool track is short (56 / 80).
  - Pool/evaluation NO_CALL construction mismatch: the pool uses dataset-irrelevance NO_CALL, the evaluation uses gold-removed twins.
  - The R1 pilot is a prefix of the G5 trajectory.
  - The SSH-tunnel deviation (infrastructure only).

## 7. Suggested placement in v2.1

- **Results:** a short "Reinforcement post-training" paragraph, plus the trade-off figure (`fig_d111_tradeoff.pdf`) and one row group in the main results table (G3–G5).
- **Hidden-regression section:** add the G5 mirror-image regression next to hard-negative SFT.
- **Appendix:**
  - the reward table and diagnostics (Table 8, `fig_d111_training.pdf`);
  - the R0/R1 ablation;
  - the cost table (`D111_intervention_cost_comparison.md` §1);
  - the ACL-8 audit.
- **Limitations:** single model for GRPO; one seed except G5; one reward family; fixed step budget.
