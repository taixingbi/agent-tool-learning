# D-116 analysis plan (written before any D-116 outcome was computed)

**Status: exploratory.** All data were seen in earlier studies. This plan is not a preregistration. It fixes predictions so that failures can be reported as failures. S is the model's call score, log p(tool) − log p(NO_CALL). "Homogeneity" is the mean similarity of a list's most central tool to its nearest 40 % (the feature that best separates labels in the hard-negative training data).

| # | Question | Analysis | The shortcut account predicts | It would be weakened if |
|---|---|---|---|---|
| A1 | Is there a dose-response, item by item? | On the same CALL item, S(cue kept) − S(balanced), regressed on homogeneity **within** list type and size | positive slope in all four runs, also inside random and inside hard lists | slope zero inside list types |
| A2 | What do models read: similarity among tools, or similarity to the request? | the same difference on list-only and request features together | list-only features carry the effect | request features carry it (then "the list gives away the label" misdescribes the mechanism) |
| A3 | Is it a criterion shift? | shift of S between hard and random list of one request, for CALL and for NO_CALL pairs | cue-kept minus balanced shift is about equal in both classes | shifts differ clearly between classes |
| A4 | Can it be repaired without retraining? | on the I4 calibration split, estimate the slope of S on homogeneity within label, subtract it, fit one threshold; apply to I5, I3, API-Bank | cue-kept and original hard-negative models recover most of the gap to balanced training on I5 and I3; standard SFT gains little | no recovery, or standard SFT gains as much (then the correction uses the test sets' own cue) |
| A5 | Does the cue act outside our lists? | original hard-negative minus standard SFT, S on homogeneity within data set and size: I2, I3, I4, API-Bank, BFCL, MetaTool, When2Call | positive slopes | zero or mixed slopes outside internal sets |
| A6 | What explains the API-Bank gap that remains after balancing? | balanced minus standard SFT by homogeneity, request length, request similarity, size, API | no prediction | – |
| A7 | Does "hidden regression" depend on our cut-offs? | grid over cut-offs and three alternative definitions, nine cells | – | the count changes strongly |
| A8 | Which construction rules leak? | list-only AUROC for data built from the same requests under several rules for lists without a gold tool | any rule that mines around the gold only leaks; request-centred mining leaks less | – |
| A9 | How many items does the audit need? | AUROC of the list-only classifier against sample size | – | – |

Uncertainty: bootstrap over requests; for API-Bank over gold APIs. No correction for multiple tests; no p-value will be called confirmatory. All results are reported, including null ones.

## Addition after A6, before it was run

A6 showed that one API, `GetUserToken`, carries about half of the API-Bank gap. It is a prerequisite call: the user asks for something else, and logging in must come first. **A10 (new hypothesis):** the balanced, cue-kept and no-near-miss sets contain requests whose tool was removed; standard SFT data do not. This may teach stricter matching between request and tool. *Prediction:* balanced minus standard SFT missed calls concentrate where the gold tool is weakly similar to the request, on I5, I3 and API-Bank, and the same holds for the no-near-miss set. *Weakened if* there is no such gradient.

## Second addition, before it was run

A1 found a step between kinds of list, not a slope; A4 corrected for a slope and recovered only part of the gap. **A11:** decide the kind of list from the list alone (homogeneity above or below a cut found without labels on the Removed-B calibration split, per list size, interpolated in log size), and fit one threshold per detected kind on that split. *Prediction:* for cue-kept and original hard-negative models it beats the linear correction on Paired and Removed-A and comes within 3 points of balanced training with one threshold; standard SFT and balanced models gain at most 1.5 points; nothing on API-Bank. *Weakened if* it does not beat the linear correction. *Known caveat:* near-miss test lists carry a label cue of their own, so standard SFT and balanced models are the control for that.

## Third addition, before it was run

The literature search found a published recipe with exactly this asymmetry: ToolGrad (Zhou et al., Findings of ACL 2026) fills call lists with the APIs most similar to the correct ones and gives no-call items unrelated tools. A lexical check by the search agent on the public 500-item release gave a list-only AUROC of about 71. **A12:** repeat the list-only audit there with our embedding features and classifier, folds grouped by query. *Prediction:* above 75, and below our 98 (lists hold several correct tools and the pool is different). *Control:* drop the correct tools from call lists and as many random tools from no-call lists; the mined distractors alone should still leak (above 65). *Weakened if* the control falls to about 50.
