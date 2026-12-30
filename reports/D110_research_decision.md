# D-110: research decision

**Date:** 2026-12-29 (ET).

**Basis:**
- `D110_cross_model_generalization.md`;
- `D110_statistical_analysis.md`;
- `D110_full_finetuning_vs_lora.md`;
- `D110_independent_benchmark_audit.md`;
- amendments A1–A3.

## 1. Answers to the brief's final assessment

1. **Does the independent benchmark strengthen external generalization?** Yes, for two of the three findings.
   - **What replicates:** on API-Bank (independent provenance, routing-only), standard SFT's gain beyond a calibrated threshold (H1) and the hard-negative missed-call cost (H2) are supported in all three families.
   - **Partial:** the ranking reversal (H3) holds in two of three.
   - **Scope:** API-Bank NO_CALL items are gold-removed lists. The evaluation is not the official API-Bank metric. The test set was evaluated twice because of a pipeline defect (A3; first run invalid and unreported).
2. **Do the three findings replicate on a third model family?** H1 and H2 do, on both datasets. H3 holds on API-Bank and is inconclusive on ACL-7 (OLMo's 90 % end +1.8 [−0.7, +4.3]).
3. **Do they hold at 7B?** OLMo 2 7B shows H1 and H2 at sizes similar to the 1.5–2B models. Family and size change together, so this is evidence at 7B, not an isolated scale effect.
4. **Is the hidden regression specific to LoRA?** **No (exploratory).** Full fine-tuning of Qwen2.5-1.5B shows:
   - the same missed-call cost (−22.6 to −25.4 CALL);
   - a matched-rate gap (−7.3 / −8.9);
   - the reversal.

   One seed and an untuned learning rate.
5. **Is the ranking reversal consistent across datasets and models?** Only partly.
   - **Consistent:** the low-prevalence end (standard SFT better at 10 % NO_CALL) holds in 6 of 6 cells.
   - **Mixed:** the high-prevalence end (hard negatives better at 90 %) holds in 4 of 6: inconclusive for OLMo on ACL-7, opposite for Granite on API-Bank.
   - **What drives it:** on ACL-7 the reversal comes entirely from hard candidate lists. On random lists, hard negatives never win.
   - **Conclusion:** the reversal depends on prevalence **and** on how NO_CALL lists are constructed.
6. **Claims that must be narrowed:**
   - "the hard-negative cost is mostly a criterion shift" (D-109 matched-rate result): it holds on ACL-6's dataset-offered NO_CALL lists, but **not** on gold-removed lists, where a 4.6–11.9-point gap remains at a matched call rate and pooled AUROC falls;
   - "hard negatives improve discrimination on near-miss lists": large on ACL-6 (+24 to +27 AUROC), small on ACL-7 (+1 to +4.5);
   - "rankings reverse with prevalence" becomes "reverse in most model × dataset cells; the direction at high prevalence depends on the base model's criterion and on the construction of NO_CALL lists".
7. **Remaining reviewer objections:**
   - NO_CALL constructions are dataset-labelled (T1 / T3) or gold-removed (D-110), and no human label audit has been done;
   - one OLMo seed;
   - only small and 7B models; no frontier models;
   - routing-only evaluation;
   - Phase C is exploratory;
   - the API-Bank re-evaluation must be disclosed;
   - foundation-model exposure is unknown;
   - the prompt-optimization baseline uses one optimizer with a local reflector (D-109).
8. **Additional experiments, if any, genuinely necessary:**
   - **Not necessary** for the narrowed claims.
   - **Would materially help:**
     - a second OLMo seed (about 2.8 GPU-h);
     - a human audit of a sample of NO_CALL items in both constructions;
     - one natural no-tool NO_CALL source on an independent benchmark.
   - **Optional:** a two-seed full-FT comparison with a development-tuned learning rate.

## 2. Decision

**GO for ACL manuscript preparation with the narrowed claims** (`D110_manuscript_evidence_update.md`).

Tier 1–3 plus D-110 give replicated, construction-scoped evidence for:
- **(a)** standard SFT moving discrimination beyond thresholds;
- **(b)** hard-negative SFT causing large missed-call regressions that joint accuracy can hide;
- **(c)** distribution-dependent rankings.

The evidence covers three families (two small, one at 7B), five evaluation sets and two update methods (LoRA, and full fine-tuning as exploratory).

**Completing the experiments is not the same as being ready to publish.** The manuscript still needs:
- the claim rewrite and LaTeX revision;
- the Responsible NLP checklist, including compute (D-110: 4.9 GPU-h exclusive);
- disclosure of the API-Bank defect and re-evaluation.

## 3. ACL Main vs ACL Findings (evidence-based)

**For Main:**
- a careful, preregistered attribution study, with replication across datasets and models;
- a concrete, replicated, practically important failure mode: hard-negative SFT's missed calls, which joint accuracy hides;
- an independent benchmark and a third family at 7B;
- strong statistical hygiene: freezes, amendments, Holm correction, cluster bootstrap.

**Against Main:**
- **No conceptual novelty:** SDT and prior-shift are established.
- **Findings depend on how NO_CALL is constructed:** the mechanism differs between dataset-offered and gold-removed lists. That is honest, but it complicates the story.
- **Scope:** routing-only evaluation and small models.
- **One optimizer** for prompt optimization.
- **A reviewer may read the main result as expected:** "hard negatives make the model more conservative".

**Assessment:**
- **Findings** is the realistic, well-supported target.
- **Main is possible** if the paper leads with the hidden-regression and attribution evidence across five sets and three families, and treats construction dependence as a finding, not a caveat.
- **Venue choice is the owner's.** The January 2027 ARR deadline (4 Jan) is too close.
