# D-113 research decision: GO

**Registered rule output: GO.** H3, H4, H5a and H5b hold in Qwen and Granite, Qwen seed 43 replicates, and balanced training shows no hidden regression on the confirmatory holdout.

**Meaning:** Paper 1 can be frozen as v3.1 for external human review. GO does not mean "submit": author approval and human label checks are outstanding.

## What we now claim

1. **Causal, for this recipe and these two families.** Mining negatives around the gold tool ties list type to the label. This association causes missed calls on lists of unrelated tools. With requests, labels, list sizes and list counts fixed, removing it cuts missed calls by 6 to 16 points.
2. **The damage is to the criterion, not to discrimination.** The difference disappears when call rates are matched per list type.
3. **The fix is simple.** Assign near-misses independently of the label, or leave them out. Test the list alone against the label before training.

## What we do not claim

- Balanced training is not a better method than standard SFT: no gain was shown at one matched call rate.
- Balanced lists are not new (When2Call, TwIntent-Bench, SQuAD 2.0, MuSiQue).
- The cue is not the only cause. Qwen's extra missed calls on API-Bank remain.
- No statement about the internal mechanism, other recipes, larger models or production traffic.

## Remaining alternative explanations

| Explanation | Status |
|---|---|
| Harder NO_CALL items, not cue removal, produce the gain | **Ruled out as necessary** in Qwen: S5 adds no near-misses to NO_CALL and gains as much |
| S3 has fewer near-miss CALL items than S4 (1,300 against 2,280) | Consistent with the cue account; dose was not separated |
| Different tools in the lists | Inherent in the intervention; request, gold, K and position fixed |
| Training randomness | Unlikely for Qwen (two seeds); one Granite seed |
| Wrong NO_CALL labels | Cannot affect missed calls; false-call result holds on cleaned labels, smaller |

## Venue

- **Findings:** well supported.
- **Main:** now a reasonable target, not a safe one. The central claim is a registered causal result with a clear mechanism at the level of the data. Weak points: small models, one source of requests, no human labels, and balanced lists known from earlier work. No acceptance probability is given.

## Further experiments

| Experiment | Status |
|---|---|
| Human check of the 100-item packet | **essential** before submission (no GPU) |
| Granite seed 43 for S3 and S4 | desirable (about 1 h 40 min GPU) |
| Cause of Qwen's API-Bank misses | desirable; otherwise stays a stated limitation |
| OLMo intervention, dose–response of the association | desirable only if reviewers ask |
| More GRPO, more prompt optimization, more families for their own sake | unjustified |
