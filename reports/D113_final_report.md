# D-113 final report: does a candidate-list shortcut cause the missed calls?

**Decision: GO.** Freeze manuscript v3.1 for external human review. It is not submitted.

**Answer.** Yes, for this recipe and these two model families. Mining negatives around the gold tool makes the candidate list predict the label. Training on such lists causes missed calls when the offered tools are unrelated. Breaking the association removes most of these misses, with no increase in false calls.

| Balanced − cue kept (ACL-9, 254 requests) | Qwen | Qwen, seed 43 | Granite |
|---|---|---|---|
| Missed calls | −8.8 [−11.1, −6.4] | −6.2 [−8.3, −4.1] | −15.7 [−18.2, −13.1] |
| Call flips, relative reduction | 76 % | 65 % | 82 % |
| False calls | −4.0 [−5.8, −2.3] | −3.2 [−5.0, −1.5] | −4.7 [−6.6, −2.9] |
| Forced choice | +0.3 [−0.7, +1.4] | −0.6 [−1.9, +0.7] | −0.5 [−1.7, +0.8] |
| Joint, rates matched per list type | −0.2 | +0.2 | +0.1 |

## The sixteen questions

1. **Measurable shortcuts in the original data?** Yes. Near-miss lists occur only on CALL items.
2. **How strong is list-only prediction?** AUROC 97.6 [95.9, 98.9], accuracy 92.5 % against a 57.0 % majority class. One similarity feature reaches 96.2.
3. **Does balancing reduce it?** Yes, to 60.3 [57.6, 62.7]. A small residue remains.
4. **Does the original hard-negative SFT show list sensitivity?** Yes. Qwen misses the call only on the random list in 185 of 508 pairs, with 0 the other way; Granite 152 and 0.
5. **Does balanced training reduce it?** Yes: 7 and 15 pairs in Qwen, 6 and 11 in Granite.
6. **Fewer missed calls?** Yes, by 6 to 16 points against the matched control.
7. **More false calls?** No. They fall by 3 to 5 points; on label-cleaned items by 2 to 4, and by a non-significant 0.6 for Qwen under the most cautious cleaning.
8. **Tool selection preserved?** Yes, within the registered 2-point tolerance.
9. **Does it survive a matched call rate?** Yes at one overall rate (+6 to +11 points of joint accuracy). It vanishes when rates are matched per list type, so it is a repair of the criterion, not better discrimination.
10. **Replicated?** Across two families, and across two seeds in Qwen. Granite has one seed. OLMo was not tested.
11. **Causal effect supported?** Yes, for the effect of the training data on behaviour, for this recipe. Not for the internal mechanism.
12. **Remaining alternatives?** The number of near-miss CALL items differs between arms; which list property is read is unknown; Granite has one seed. "Harder refusals" is ruled out as necessary, because the set without near-misses does as well.
13. **Stronger novelty?** Yes. A correlational explanation became a registered intervention. Balanced lists themselves are not new.
14. **Main or Findings?** Findings is well supported. Main is a reasonable target, not a safe one.
15. **Further experiments?** Essential: a human check of the 100-item label packet. Desirable: Granite seed 43, and the cause of Qwen's misses on API-Bank. Unjustified: more GRPO, more prompt optimization, more families for their own sake.
16. **Can Paper 1 be frozen for human review?** Yes, v3.1.

## Negative results

- Balanced training is **not better than leaving near-misses out** (joint −0.7 and +0.2, both intervals include 0).
- It is **not shown to be better than standard SFT** at one matched call rate (+0.8 and +0.7, not significant), and it misses 3 to 4 points more calls.
- **On near-miss lists it misses 3 to 5 points more calls** than the cue-kept control.
- **On API-Bank, balanced Qwen still misses 10 points more calls than standard SFT** (13 with seed 43) and still shows a hidden regression against the base.
- **Labels:** an AI reader found a suitable tool in 35 % of near-miss lists whose gold was removed. False-call rates on such lists, in this and earlier sets, are overstated.

## Execution record

| Item | Value |
|---|---|
| Session | 3:49 PM to 9:15 PM ET, 5 h 26 min of the 8 h limit |
| Service downtime | 4:02:52 PM to 8:55:29 PM ET, 4 h 53 min |
| Completed arms | Qwen S3, S4, S5 (seeds 42, 43); Granite S3, S4 (seed 42); all 250 steps; none failed |
| Reused | S0, S1, S2 (D-107), hashes verified |
| GPU | peak 75 °C, 23.2 GB; 0 new Xid errors |
| Dataset sha256 | `train_s3` `c3f74127…`, `train_s4` `7ad766b3…`, `train_s5` `dc15c91c…`, holdout `b15505cd…`; full values in `results/D113_freeze.json` |
| Checkpoints | adapter hashes in `results/D113_window.json`; weights stay on the node |
| Service restored | health 200; Qwen2.5-7B-Instruct; context 4,096; identical launch arguments; correct test answer; 20,205 MiB; no leftover processes |
| Tests | 330 passed, 6 skipped |
| Manuscript | v3.1, `paper1-tool-routing/paper/v3.1_acl_2026-12-30/main.pdf`; 21 pages, main text 8 |
| Reproduction | local anonymized bundle unpacked in an empty directory: 107,090 stored values recomputed, 0 differ (6.5 min on 6 cores); identity scan clean |

## Deviations

1. **Amendment A1** (label-cleaned analysis) was written after training had started, before any holdout inference. It changes no registered test.
2. **Holdout shortfall:** 13 unseen-tool, 34 unseen-family and 21 irrelevant requests are missing. They were not back-filled.
3. **265 of 412 holdout requests occur in training files of discontinued checkpoints,** none in those of a compared model.
4. **The Qwen holdout rows existed while Granite was training.** They were not opened, and nothing was changed in between.

## Human review and blockers

- **Human review: not done.** The label reading was by an AI. The author packet is `data/processed/pt/d113/review/packet.md` (local); do not open `key.json` first.
- **Before submission:** author approval, the human label check, a repeated literature search, and a decision on where to host the anonymous archive. The archive exists only locally; nothing was published.

## Other D-113 reports

[decision](D113_research_decision.md) · [statistics](D113_statistical_results.md) · [counterfactuals](D113_counterfactual_analysis.md) · [hidden regression](D113_hidden_regression_analysis.md) · [dataset audit](D113_dataset_shortcut_audit.md) · [evidence audit](D113_shortcut_evidence_audit.md) · [literature](D113_focused_literature_review.md) · [preregistration](D113_preregistration.md) · [amendment](D113_preregistration_amendments.md) · [manuscript changes](D113_manuscript_evidence_update.md)
