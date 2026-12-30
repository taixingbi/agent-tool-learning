# D-113 preregistration amendments

## A1. Label-cleaned analysis (written before any inference on ACL-9)

**Status when written:** training had just started. No model had been run on ACL-9, and no D-113 result row existed.

**Reason.** A blinded AI reading of the 100-item packet (`results/D113_ai_label_reading.json`) suggests that many near-miss NO_CALL items on the holdout have a tool that does what is asked:

| Stratum | Items | A usable tool is offered | Only an arguable tool |
|---|---:|---:|---:|
| holdout, unavailable, near-miss list | 22 | 8 | 7 |
| holdout, irrelevant, near-miss list | 6 | 5 | 0 |
| holdout, unavailable, random list | 10 | 1 | 2 |
| training S3, unavailable, near-miss list | 18 | 3 | 0 |
| training S3, irrelevant, near-miss list | 18 | 1 | 1 |
| intrinsic (training and holdout) | 14 | 0 | 0 |

A "false call" on such an item may be a correct call. The list rules are those of ACL-7 and ACL-8, so the same concern applies to earlier results.

**What is added:**
1. A blinded AI reading covers every core and irrelevant request of the primary population. The reader sees the request and the plausible tools from its NO_CALL lists. It does not see labels, the removed tool or any model output.
2. **Strict clean set:** NO_CALL items whose list contains a tool read as *suitable* are dropped. **Conservative clean set:** items with a *suitable or arguable* tool are dropped. CALL items are unchanged.
3. H5a and all false-call, NO_CALL and AUROC contrasts are repeated on both sets.

**What is not changed:** the primary population, tests, thresholds and decision rule. If H5a gets a different verdict on the strict clean set, both verdicts are reported and H5a is described as label-sensitive.

**Limits:** this is one pass by an AI reader, not human validation. The reader may also be wrong.
