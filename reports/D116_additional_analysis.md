# D-116 additional analysis: what the stored results still had to say

**All of this is exploratory.** Every data set had been seen before. The analyses and predictions were written down first ([plan](D116_analysis_plan.md), commit `80f262a`); A10 was added after A6 and before it was run. No model was trained or run. Outputs: `results/D116_analysis.json`, `results/D116_rules.json`.

**Terms.** *Balanced* and *cue kept* are the two matched training sets of the intervention. *S* is the call score, log p(tool) − log p(NO_CALL), in nats. *Homogeneity* is the similarity of a list's most central tool to its nearest 40 %. Runs: Qwen and Granite, seeds 42 and 43.

## Summary

| # | Question | Outcome | Prediction |
|---|---|---|---|
| A1 | Dose-response inside a list type? | **Not on random lists**; weak on near-miss lists. The effect looks like a step between list types | **partly failed** |
| A2 | List or request? | The list. The request adds almost nothing | held |
| A3 | Equal score shift in both classes? | No. But the balanced models' score is insensitive to list type | **failed**; useful by-product |
| A4 | Repair without retraining? | +3.4 to +6.2 points on I5 and I3; 36 to 69 % of the gap to balanced training; nothing reliable on API-Bank | **partly failed** ("most of the gap" was predicted) |
| A5 | Does the cue act on public sets? | Yes on BFCL and When2Call; weak on MetaTool; none on API-Bank | mixed |
| A6 | API-Bank gap | **One prerequisite API carries about half of it** in the three runs that have a gap | no prediction |
| A7 | Definition of hidden regression | 7 or 8 of 9 cells under all 12 cut-offs; 6 to 8 under three other definitions | robust |
| A8 | Which construction rules leak? | Any that mines around the gold for CALL. Adding tool-removed lists does not fix it | held |
| A9 | Size of audit | About 100 items find a severe leak | – |
| A12 | Does a published recipe leak? | ToolGrad: 67.9, and 49.2 without the correct tools | **failed** |
| A11 | One threshold per detected kind of list? | **+5.7 to +8.7 points on Paired and Removed-A**, better than the linear correction; **+0.3 to −6.6 on API-Bank** | **partly failed** (not always within 3 points of balanced) |
| A10 | Stricter matching as the cause of the API-Bank gap? | **Inconclusive** | mixed |

## A1. The effect is a step, not a slope

S(cue kept) − S(balanced) on the same CALL item, per standard deviation of homogeneity:

| Run | all lists | random lists only | near-miss lists only |
|---|---|---|---|
| Qwen 42 | +1.37 [1.28, 1.46] | −0.07 [−0.27, 0.08] | +0.20 [0.06, 0.33] |
| Qwen 43 | +0.99 [0.88, 1.12] | −0.07 [−0.31, 0.11] | +0.21 [0.12, 0.32] |
| Granite 42 | +2.08 [1.94, 2.22] | +0.09 [−0.11, 0.31] | +0.34 [0.18, 0.51] |
| Granite 43 | +1.34 [1.25, 1.43] | −0.01 [−0.15, 0.14] | +0.22 [0.11, 0.34] |

List type alone explains more of the variation (31 to 57 %) than any continuous feature we tried (25 to 46 %). By quintile, cue-kept models miss 14 to 36 points more in the two least homogeneous fifths and 2 to 8 points **fewer** in the two most homogeneous. This fits training data with two kinds of list and nothing in between. It does not show how models behave on lists between the two.

## A2. The models react to the list, not to the request

With homogeneity and the similarity of the second-best tool to the request in one model, homogeneity keeps 86 to 99 % of its slope in the four runs. Adding three request features to the list features raises explained variance by 0.01 to 0.03. Embedding similarity matters; word overlap adds nothing consistent. The two features correlate at 0.60, so this is strong evidence, not proof.

## A3. The balanced models' score is insensitive to the list type

Shift of S between the near-miss and the random list of the **same request**, CALL items (508 pairs):

| | Qwen 42 | Qwen 43 | Granite 42 | Granite 43 |
|---|---|---|---|---|
| **Balanced** | −0.01 [−0.20, 0.17] | −0.12 [−0.29, 0.03] | −0.10 [−0.31, 0.10] | +0.11 [−0.04, 0.27] |
| Cue kept | +3.10 | +2.07 | +4.49 | +3.11 |
| Standard SFT | −0.95 | −0.88 | −1.31 | −0.99 |
| Original hard-negative | +3.96 | +3.58 | +3.35 | +3.33 |

This is the clearest single signature in the project. The cue-kept and balanced values of two runs (Qwen 42, Granite 43) were recomputed with separate code and agree.

**What failed.** A pure criterion shift would move CALL and NO_CALL scores equally. It does not: the class difference is −2.8, −0.5, +1.6 and +1.4 nats, with no common sign. So "criterion" describes the decisions (thresholds per list type close the gap), not a constant added to every score.

## A4. A correction without retraining recovers part of the loss

On the 80-request calibration set of I4 we estimated how S changes with homogeneity **within** each label, subtracted that, and fitted one threshold.

| Joint accuracy, corrected minus one plain threshold | I5 | I3 | API-Bank |
|---|---|---|---|
| Cue kept (4 runs) | +4.6 to +5.9 | +3.4 to +5.3 | −2.3 to +3.1; one of four clear |
| Original hard-negative (4 runs) | +3.7 to +6.2 | +5.3 to +6.0 | −1.1 to +2.3; none clear |
| Standard SFT (4 runs) | −0.8 to −0.1 | −1.3 to −0.4 | −1.4 to +0.1; none clear |

- All 16 internal intervals for the two cue-trained kinds exclude zero. Standard SFT gains nothing, so the correction does not simply exploit a cue in the test lists.
- Corrected models stay 2.3 to 9.5 points below balanced training. **Fixing the data is better than fixing the scores.**

## A5. The cue acts on two public benchmarks

Original hard-negative minus standard SFT. Extra missed calls (points) in the least and most homogeneous third of the lists, at equal list size:

| | Qwen 42 | Qwen 43 | Granite 42 | Granite 43 |
|---|---|---|---|---|
| I3, for scale | 49 / 1 | 44 / −2 | 41 / 0 | 42 / 0 |
| **BFCL** | 28 / 10 | 18 / 6 | 13 / 3 | 16 / 4 |
| **When2Call** | 25 / 10 | 17 / 6 | 12 / 3 | 12 / 3 |
| MetaTool | 25 / 27 | 17 / 20 | 13 / 16 | 21 / 24 |
| API-Bank | 33 / 32 | 19 / 22 | 11 / 7 | 23 / 27 |

- On BFCL and When2Call the score slopes are positive in all eight cases with intervals above zero (0.6 to 1.1 nats per SD). They stay positive with request similarity in the model. In missed calls the contrast is clear only for Qwen on BFCL; six of eight intervals include zero.
- When2Call is derived from BFCL, so the two are one source.
- These are the original models, not the matched pair. The balanced models were never run on these sets, so **this is not external validation of the intervention**.

## A6. About half of the API-Bank gap is one prerequisite call

`GetUserToken` is the right answer when the user asks for something else and must log in first. It supplies 164 of 798 CALL items (21 %).

| Balanced − standard SFT, missed calls | All | `GetUserToken` | Other 48 APIs | Share of the gap |
|---|---|---|---|---|
| Qwen 42 | +10.4 [3.4, 16.6] | +26.8 | +6.2 [2.5, 10.0] | 53 % |
| Qwen 43 | +12.9 [5.9, 19.0] | +29.3 | +8.7 [5.3, 12.8] | 47 % |
| Granite 42 | −0.8 [−5.4, 3.2] | +9.1 | −3.3 [−6.2, −0.5] | no gap |
| Granite 43 | +15.8 [6.7, 24.9] | +39.6 | +9.6 [5.6, 14.4] | 52 % |

- Without it, the benefit over cue-kept training becomes **more uniform**: −12.8, −14.5, −10.7, −11.5, all intervals below zero (with it: −8.0 to −11.9).
- Standard SFT also misses this call often (55, 59, 44 and 14 %). One API, and one seed of the reference, drive much of the disagreement between Granite's seeds.
- **What stays unexplained:** 6 to 10 points in three runs, and the opposite sign in Granite 42.
- The split was found by looking at the results. It is a lead, not a test.

## A7. The hidden regression does not depend on our cut-offs

Hard-negative SFT against the base model, nine cells: 8 count for class drops of 3 or 5, and 7 for 8 or 10, at joint tolerances of 0, 1 and 2. By interval-based definitions: 8 (joint not significantly lower), 6 (joint within one point by its interval, drop above 5 by its interval), 6 (joint significantly higher, same drop). Granite on API-Bank is the exception throughout.

## A8. Which construction rules give away the label

Same 4,000 requests, sizes and filters. Only the choice of distractors changes. No router was trained on these variants, so this measures **leak, not harm**.

| How distractors are chosen | List-only AUROC |
|---|---|
| Random for both labels | 49.8 [48.2, 51.5] |
| Near-misses independent of the label (gold or stand-in) | 59.2 [57.4, 61.1] |
| Nearest tools to the request, both labels (what a retriever returns) | 61.6 [59.9, 63.3] |
| 40 % nearest to the request, both labels | 68.7 [67.1, 70.2] |
| Mined around the gold, or around a stand-in for every NO_CALL item | 71.0 [69.5, 72.5] |
| Mined around the gold, for half of the CALL items | 73.9 [72.2, 75.4] |
| Mined around the gold, 10 % of slots | 77.0 [75.4, 78.3] |
| **Mined around the gold, plus lists with the gold removed** | **81.5** [80.0, 82.8] |
| Mined around the gold, 20 % of slots | 92.1 [91.2, 92.9] |
| Mined around the gold, 40 % of slots (as in our original data) | 98.8 [98.5, 99.0] |

- **Removing the gold tool is not a full fix.** The list loses its centre, and that shows.
- **Mining around the request** leaks less. Part of what remains is that requests needing no tool have no close tools.
- A lower leak is not proof of a better router.

## A9. The audit is cheap

With 100 items, the median AUROC over 20 draws was 95.8 (5th percentile 91.9) for the 40 % recipe, against 45.4 (95th percentile 56.9) for random lists. Milder leaks need more: at 100 items, 10 % near-misses give 64.9 [49.4, 77.0], which overlaps with chance. Use 400 or more to rule out a mild leak.

## A10. Stricter matching: inconclusive

*Idea:* the new sets contain requests whose tool was removed, which may teach models to demand a closer match. Extra misses against standard SFT do concentrate on weakly matching tools on API-Bank in the three runs with a gap (low minus high third: +7.9, +11.3, +18.0). They do not in Granite 42 (−5.3). But **scores** shift almost evenly (slopes −0.25 to −0.11 nats per SD on API-Bank, −0.23 to +0.03 on I5). The simpler reading: a general shift towards declining, which tips items that were already near the threshold. Prerequisite calls are such items. Separating the two needs new training.

## A11. A threshold per kind of list repairs our sets and not API-Bank

Planned after A1 and A4, before it was run (`results/D116_kind.json`, script `d116_kind.py`). The kind of list is detected from homogeneity with a cut found without labels on the Removed-B (I4) calibration split; it is right for 91 to 92 % of lists on Paired (I5) and Removed-A (I3) and 85 % on API-Bank. One threshold is fitted per detected kind.

| Joint accuracy, change against one threshold | Paired and Removed-A | API-Bank |
|---|---|---|
| Cue kept, original hard-negative | +5.7 to +8.7; all 16 intervals above 0 | +0.3 to −6.6 |
| Standard SFT, balanced (control) | −1.3 to +2.5 | −4.3 to −0.7 |

It beats the linear correction of A4 in all 16 comparisons (14 intervals above 0) and ends 0.3 to 6.6 points below balanced training with one threshold.

**Reading.** This supports two claims: the effect is a step between kinds of list, and most of the damage on our sets is a list-dependent threshold. It also shows a limit: a threshold repair depends on calibration lists that look like the deployed ones. Balanced training helps on API-Bank and this repair does not.

**What failed.** We predicted a remaining gap of at most 3 points and a control gain of at most 1.5. The gap reaches 6.6 for the original hard-negative models, and balanced models gain up to 2.5.

## A12. A published recipe has the asymmetry, but leaks little through it

ToolGrad (Zhou et al., Findings of ACL 2026) mines neighbours of the correct tools for call items and gives no-call items unrelated tools. Public sample, train split: 500 call and 100 no-call items, 10 tools each, 3.37 correct tools per call item. Script `d116_toolgrad.py`, output `results/D116_toolgrad.json`.

| List-only classifier | AUROC | Predicted |
|---|---|---|
| All tools | 67.9 [62.6, 73.2] | above 75 |
| Correct tools removed (and as many random tools from no-call lists) | 49.2 [42.8, 55.7] | above 65 |

**Both predictions failed.** The cue comes from several correct tools that belong together. With 100 no-call items a weak cue from the distractors could be missed. Consequence: the construction rule alone does not say how much a data set leaks, so it must be measured. We still lack a public data set with a strong leak of our kind.

## What this changes in the paper

1. The API-Bank gap is no longer wholly unexplained; about half sits in one kind of call.
2. New evidence that the list, not the request, drives the effect, and that balancing removes it at the score level.
3. Practical advice with numbers: which rules leak, and how many items to audit.
4. A caution: the one published recipe with our asymmetry leaks moderately and for another reason (A12).
5. The effect is a contrast between two kinds of list. No dose-response is claimed.
