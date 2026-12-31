# D-113 manuscript evidence update (v3.0 to v3.1)

**Draft:** `paper1-tool-routing/paper/v3.1_acl_2026-12-30/`. v3.0 and earlier versions are unchanged.

## Claims that changed

| v3.0 | v3.1 | Evidence |
|---|---|---|
| The label cue is "one plausible reason"; post hoc, correlational | A preregistered intervention shows that it causes most of the regression on internal sets, in two families | `D113_statistical_results.md` |
| "Whether symmetric mining avoids it is untested" | Tested: it does, and so does dropping near-misses | same |
| A list-dependent criterion is a post hoc reading | Confirmed: the S3 − S4 gap closes when rates are matched per list type | same |
| Cue measured by one lexical score (AUROC 75.9) | A list-only classifier reaches 97.6; balanced data 60.3 | `D113_dataset_shortcut_audit.md` |
| "Some hard lists may contain a tool that could serve the request" | Quantified by a blinded AI reading: 35 % of hard gold-removed lists. Not human validation | same |
| Tools Inside-Out: "live-call accuracy falls" | "in two of its three models" | `D113_focused_literature_review.md` |
| Flip analysis on I3 did not mention gold position | Stated: position matched in 55 of 414 pairs; fixed in all 508 pairs of I5 | `D113_shortcut_evidence_audit.md` |

## Claims kept with their limits

- The hidden regression of the *original* recipe (8 of 9 cells, 3 families) is unchanged. I5 adds supporting cells that are not counted in the 9.
- The cue analysis on MetaTool and API-Bank still does not fit. The new API-Bank rows make that limit sharper.

## Structure

- New §5.4 with Figure 4; Appendix B with Tables 6 to 8.
- GRPO is condensed, and its figure and the within-list table moved to the appendix. The GRPO claims are unchanged.
- The main text ends on page 8.
- New related-work paragraph on shortcuts and matched negatives. It says that balanced lists are not new.

## Novelty (updates `D112_novelty_assessment.md`)

- **Stronger.** The weakest link of v3.0, a correlational mechanism, is now a registered causal test on fresh items.
- **Defensible wording:** "We are not aware of prior work that tests, by intervention, whether label-dependent list construction causes missed calls in tool routing."
- **Limits:** the literature check used search engines, and the two closest papers are under ten days old. Repeat it before submission.
