# P2-004: model capability

Question: how do a 7B and a 24B agent compare at first attempts and at repairing wrong parameters? Rules are in the [analysis plan](P2_004_analysis_plan.md); numbers are in [`P2_004_recovery.json`](../results/P2_004_recovery.json).

## First attempts

The same 271 requests (S2), one greedy attempt:

| Agent | Right | Right tool, wrong parameters |
|---|---|---|
| Qwen2.5 1.5B (reference) | 120 (44.3%) | 80 |
| Qwen2.5 7B, 4-bit | 192 (70.8%) | 41 |
| Mistral Small 3.2 24B, 4-bit | 222 (81.9%) | 9 |

On 272 new requests from hard families (S3), Qwen 7B was right on 135 and had 127 parameter failures. Mistral answered only requests that Qwen 7B had failed, so S3 gives no first-attempt accuracy for Mistral.

Mistral rarely makes the mistake this study is about. Its own failures were too few to test (17 in all), and no repair of them was run.

## Repair of the same failed calls

Both agents saw the same request, the same failed call (made by Qwen 7B) and the same hint. R1 shows the failed call. R6 also names the truly wrong parameters and gives evidence; it uses the hidden label.

| 24 failures repaired by both | Qwen 7B | Mistral 24B | Difference, points [95% CI] |
|---|---|---|---|
| R1 | 1 | 9 | +33.3 [10.7, 70.0] |
| R6 | 4 | 19 | +62.5 [29.2, 87.1] |
| Gain from R6 (registered contrast) | +12.5 | +41.7 | **+29.2 [−18.8, 59.4]** |

- Mistral repairs far more. This comparison is exploratory and favours Mistral: the failures were chosen because Qwen 7B made them.
- Whether Mistral **gains more from evidence** is unclear. The interval includes zero, with 8 templates.
- For Mistral this is repair of another agent's call, not self-correction.

## Seeing the failed call may hurt Mistral

On the 41 failures Mistral repaired:

| Mistral | Right |
|---|---|
| Fresh answer, without the failed call | 29 |
| R1: with the failed call | 21 |
| R6: with the failed call and the truly wrong parameters named | 33 |

Fresh answers beat R1 by 19.5 points [−14.8, 38.9]. This is a hint that the failed call pulls the model towards the same mistake, not a finding. The fresh answers are greedy and the retries use temperature 0.7, so the settings also differ.

## Conclusion

Capability matters for the **level** of repair. Its effect on the **response to evidence** is not established. The registered rule for a capability limit in Qwen 7B (R6 below 50%, R7 at least 80%) is not met: R6 is 33.8%, but R7 is 76.8%.
