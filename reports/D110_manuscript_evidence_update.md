# D-110: manuscript evidence update and recommended claim revisions

**Scope.** This is an evidence update. The current manuscript (`paper1-tool-routing/paper/v2.0_acl_2026-12-29/`) and manuscript v1.2 are **not modified**. A revised draft should be a new version, `v2.1` or `v3.0`, per `paper1-tool-routing/paper/README.md`.

**Manuscript-ready materials** (separate files in `paper1-tool-routing/paper/d110_materials/`):
- `tables.md`: Tables 1–7, generated from `results/D110_*.json`;
- `fig_d110_prevalence.pdf`: joint accuracy vs NO_CALL prevalence, three families × two datasets;
- `fig_d110_tradeoff.pdf`: CALL vs NO_CALL accuracy per arm;
- generator scripts.

**Status line for every D-110 number:**

> "D-110 sealed sets: API-Bank level-1 test (routing-only adaptation; independent provenance; NO_CALL = gold-removed lists; re-evaluated once after a pipeline defect, see appendix) and ACL-7 (fresh internal holdout; NO_CALL = gold-removed lists); cluster bootstrap, Holm over 24 primaries".

## 1. Claim revisions (relative to `reports/ACL_final_claim_matrix.md`)

| Claim | Before D-110 | After D-110 | Recommended wording |
|---|---|---|---|
| A2 SFT beyond threshold calibration | strongly supported (2 families) | **strengthened**: 3 families × 2 new sets, including API-Bank and a 7B model (+8.9 to +13.8) | "...in three model families (1.5B–7B) and on an independent benchmark" |
| A1 SFT raises forced choice / AUROC | strongly supported | strengthened (forced +3.6 to +8.3; AUROC +8.1 to +11.6 on the D-110 sets) | keep |
| A5 external transfer of the discrimination gain | inconclusive (D-108) | **partially strengthened**: API-Bank forced +3.6 to +8.3 in all families | "transfers to an independent benchmark (API-Bank) but is small near ceiling (BFCL)" |
| A9 hard negatives raise missed calls | strongly supported | **strengthened**: 3 families × 2 sets (+8.9 to +32.8); seed 43; also under full FT (exploratory) | keep, add "in three families and under full fine-tuning (exploratory)" |
| A10 HN cost mostly a criterion shift | restricted (ACL-6) | **narrowed**: not on gold-removed NO_CALL lists (matched-rate gap −4.6 to −11.9; pooled AUROC −3.7 to −7.7) | "on dataset-labelled NO_CALL lists the cost is largely a criterion shift; on gold-removed lists hard negatives also lose discrimination" |
| A8 HN discrimination gain on near-miss lists | restricted (ACL-6, +24 to +27) | **narrowed**: +1.1 to +4.5 on ACL-7 hard lists (gold-removed) | "depends on how near-miss NO_CALL lists are constructed" |
| C1 joint accuracy hides missed-call regressions | strongly supported | **strengthened**: HN vs base +0.1 to +14.0 joint with CALL −12.2 to −29.3 in 5 of 6 D-110 cells | keep; note the exception (Granite on API-Bank, whose base already misses 48 %) |
| C2 rankings reverse with prevalence | strongly supported (ACL-6) | **narrowed**: the low-prevalence end in 6 / 6 cells; the high-prevalence end in 4 / 6; on ACL-7 only on hard lists | "the ranking of standard vs hard-negative SFT depends on prevalence and on NO_CALL construction; at low NO_CALL prevalence standard SFT is better in every cell" |
| C7 beyond two families / small models | inconclusive | **partially addressed**: a third family at 7B (OLMo 2) | "three families; not universal; family and size confounded" |
| New: LoRA-specificity | — | **exploratory**: full FT shows the same HN pattern (Qwen 1.5B, 1 seed) | "an exploratory full fine-tuning comparison shows the same pattern" (appendix) |
| B2 / B4 prompt optimization | restricted | unchanged; the existing GEPA prompt again equals a criterion shift on both D-110 sets | keep |

## 2. Suggested additions to the paper

1. **External and cross-model replication table:** Table 1 of `tables.md`, condensed to H1–H3 × 3 families × {ACL-6, API-Bank, ACL-7}.
2. **Figure:** `fig_d110_prevalence.pdf`, next to the ACL-6 prevalence figure.
3. **Mechanism paragraph:** construction dependence (ACL-6 dataset-offered vs gold-removed NO_CALL), Table 5 of `tables.md`.
4. **Appendix:**
   - API-Bank adaptation and audit;
   - the duplicate-id defect and re-evaluation (amendment A3);
   - the OLMo training record (reload-check amendment A1);
   - the Phase C exploratory table.
5. **Compute:**
   - D-110: 4 h 55 min exclusive (training 2 × 83 min OLMo LoRA + 2 × 19 min full FT; evaluation; restarts);
   - cumulative: D-107 5.6, D-108 0.35, D-109 1.9, D-110 4.9 GPU-h.

## 3. Must not claim

- Universal generalization across model families or scales.
- An isolated effect of model size.
- That hard negatives' cost is always only a criterion shift.
- Official API-Bank scores.
- That Phase C establishes LoRA-independence confirmatorily.
- That the API-Bank test set was evaluated only once.
