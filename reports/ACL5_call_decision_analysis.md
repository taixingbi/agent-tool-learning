# ACL5: call propensity and call-decision discrimination on external benchmarks (D-108)

This report separates three things that D-107 showed can move independently:
- **call propensity:** how often the model calls;
- **call-decision discrimination:** whether its call score ranks CALL items above NO_CALL items (AUROC), and balanced accuracy;
- **tool selection:** covered in [ACL5_tool_discrimination_analysis.md](ACL5_tool_discrimination_analysis.md).

**Data and status.** Test splits, ckpt_clean subset, from `results/ACL5_analysis.json` (registered) and `results/ACL5_exploratory.json` (exploratory, labelled). Status: BFCL and MetaTool are routing-only; When2Call is adapted. None are official scores.

## 1. Propensity: post-training lowers calling, hard negatives much more

| Family | Benchmark | Call propensity E0 / E2 / E3 / E5 | CALL acc E0 / E2 / E3 | NO_CALL acc E0 / E2 / E3 |
|---|---|---|---|---|
| Granite | BFCL | 70.7 / 70.2 / 68.4 / 69.5 | 93.9 / 94.9 / 90.9 | 69.8 / 73.0 / 71.0 |
| Granite | When2Call | 73.2 / 67.9 / 63.9 / 65.2 | 90.1 / 91.8 / 87.3 | 48.1 / 62.0 / 65.4 |
| Granite | MetaTool | 38.3 / 36.0 / 32.8 / 29.9 | 74.2 / 71.5 / 65.4 | 97.7 / 99.5 / 99.9 |
| Qwen | BFCL | 77.7 / 72.9 / 61.7 / 65.6 | 96.0 / 96.0 / 82.6 | 54.4 / 67.4 / 74.9 |
| Qwen | When2Call | 85.2 / 67.4 / 52.9 / 57.9 | 95.0 / 92.8 / 77.6 | 27.1 / 64.4 / 78.0 |
| Qwen | MetaTool | 68.4 / 35.5 / 27.3 / 29.9 | 94.6 / 70.3 / 54.7 | 57.7 / 99.2 / 100.0 |

The base models behave very differently:
- **Base Qwen over-calls.** NO_CALL accuracy is 27–58 %, and it calls on 85 % of When2Call decision items, whose CALL share is 56 %.
- **Base Granite** is closer to calibrated on BFCL and When2Call, and *under*-calls on MetaTool (CALL accuracy 74 %).

Standard SFT moves Qwen strongly towards abstaining. Hard-negative SFT moves both families further.

## 2. Discrimination: standard SFT already raises external AUROC; hard negatives add little or lose

Registered call-score AUROC contrasts (points ×100):

| Family | Benchmark | E2 − E0 | E3 − E0 | **E3 − E2 (primary C1)** | E5 − E4 (seed 43) |
|---|---|---|---|---|---|
| Granite | BFCL | +1.8 [+0.6, +3.0] | −1.6 [−3.1, −0.3] | **−3.4 [−4.8, −2.1]** | −2.9 [−4.4, −1.5] |
| Granite | When2Call | +7.1 [+5.9, +8.3] | +7.6 [+6.3, +8.9] | **+0.5 [−0.7, +1.7]** | +3.8 [+2.3, +5.3] |
| Granite | MetaTool | +1.5 [+0.6, +2.4] | +3.4 [+2.6, +4.2] | **+1.9 [+1.4, +2.5]** | +1.4 [+0.9, +1.9] |
| Qwen | BFCL | +4.4 [+3.0, +5.9] | +1.4 [−0.3, +3.0] | **−3.0 [−4.6, −1.7]** | −2.6 [−4.0, −1.3] |
| Qwen | When2Call | +11.0 [+9.8, +12.3] | +9.0 [+7.4, +10.6] | **−2.1 [−3.2, −1.0]** | +0.5 [−0.7, +1.6] |
| Qwen | MetaTool | +3.8 [+2.9, +4.8] | +5.3 [+4.2, +6.4] | **+1.5 [+0.8, +2.1]** | +2.0 [+1.4, +2.7] |

Balanced accuracy, E3 − E2 (registered secondary):
- Granite: BFCL −3.0, When2Call −0.5, MetaTool −2.8;
- Qwen: −2.9, −0.8 and −7.5.

**Reading.**

1. **In D-107, standard SFT left the call score uninformative** (holdout AUROC about 0.55), and only hard negatives raised it (0.81–0.83). **Externally, standard SFT raises AUROC by itself** (+1.5 to +11.0), and **hard negatives add nothing beyond it:**
   - BFCL: significantly negative in both families and both seeds;
   - When2Call: mixed;
   - MetaTool: positive but below the +3-point minimum, near ceiling at 0.96 → 0.98.

   H2 (beyond standard SFT) is **inconclusive** by the registered rule. Its direction is negative on the BFCL-derived group and small and positive on MetaTool.
2. **What hard-negative SFT does externally is shift the threshold:** more abstention at a similar or worse ranking. At matched call rates, E2 re-thresholded to E3's call rate is as good as or better than E3 in joint accuracy (registered matched-call-rate):

   | | BFCL | When2Call | MetaTool |
   |---|---|---|---|
   | Granite | E2 better by 4.2 | E2 better by 2.4 | E2 better by 0.6 |
   | Qwen | E2 better by 4.9 | E2 better by 3.0 | E3 better by 0.2 |

## 3. Missed calls: the abstention cost of hard negatives is large externally and replicates across seeds

CALL accuracy, E3 − E2 (registered secondary; tool items):

| Family | BFCL | When2Call | MetaTool (similar + scenario) |
|---|---|---|---|
| Granite, s42 (E3 − E2) | −4.0 [−7.1, −1.2] | −4.4 [−6.5, −2.5] | −15.6 [−17.7, −13.4] |
| Granite, s43 (E5 − E4) | −6.1 [−9.2, −3.3] | −5.1 [−7.1, −3.3] | −23.9 [−26.2, −21.7] |
| Qwen, s42 (E3 − E2) | −13.4 [−17.4, −9.6] | −15.2 [−17.5, −12.9] | −28.1 [−30.5, −25.7] |
| Qwen, s43 (E5 − E4) | −8.4 [−11.3, −5.8] | −9.8 [−11.8, −7.9] | −21.0 [−23.2, −18.6] |

On the all-CALL MetaTool scenario items, E3's joint accuracy is 41.9 (Granite; base 53.7) and 22.5 (Qwen; base 65.2).

The D-107 claim "the hard-negative abstention cost on unfamiliar tools does not replicate" concerned held-out families *within* the ACL-1 data. **On external tool distributions, a large and seed-reproducible abstention cost appears in both families.** The cost is hidden in joint accuracy, because the benchmarks' NO_CALL items reward the same abstention. Registered H5 (joint accuracy) is "supported", but this trade-off is a material external regression for any use where missed calls matter.

Standard SFT also lowers Qwen's MetaTool CALL accuracy, from 94.6 to 70.3. Base Qwen's MetaTool CALL accuracy is inflated by its over-calling, so this is partly a correction of indiscriminate calling. On the all-CALL scenario items, though, Qwen E2 falls from 65.2 to 56.3.

## 4. `request_for_info` (When2Call; descriptive, never scored as NO_CALL)

The right action for these items is a clarifying question, and the router does not see parameter schemas.

| | Call rate E0 / E2 / E3 / E5 | E3 − E0 |
|---|---|---|
| Granite | 85.7 / 88.4 / 82.9 / 85.9 | −2.7 |
| Qwen | 93.7 / 89.7 / 75.6 / 79.0 | −18.2 |

Every arm calls on most of these items. Lower calling here comes with lower calling on genuine `tool_call` items, so it is not evidence of detecting missing arguments.

## 5. Minimal pairs (EXPLORATORY, `results/ACL5_exploratory.json`)

On When2Call (826 pairs) and MetaTool (792), each pair is the same request with the gold tool present (CALL) and removed (NO_CALL). The pair is correct when the arm picks the gold on the first item and abstains on the second.

| | When2Call pair-correct E0 / E2 / E3 | "abstains both" E0 / E2 / E3 | MetaTool pair-correct E0 / E2 / E3 | "abstains both" |
|---|---|---|---|---|
| Granite | 40.0 / 56.5 / 52.4 | 7.6 / 5.1 / 12.2 | 56.3 / 61.9 / 52.0 | 28.2 / 27.0 / 38.3 |
| Qwen | 21.4 / 58.2 / 54.1 | 2.8 / 5.2 / 22.5 | 37.9 / 58.7 / 42.8 | 5.2 / 29.3 / 50.4 |

Standard SFT gives the largest pair gain. Hard negatives convert "calls both" errors into "abstains both" errors rather than into correct pairs.

## 6. Summary for the manuscript

| Quantity | D-107 (in-distribution) | D-108 (external) |
|---|---|---|
| Call propensity | hard negatives lower it | both SFT arms lower it; hard negatives much more |
| Call-decision discrimination (AUROC) | only hard negatives raise it (0.54 → 0.81) | standard SFT raises it; hard negatives add ≤ +1.9 (MetaTool) or lose (BFCL −3) |
| Abstention cost on unfamiliar tools | not reproducible | **large, both families, both seeds** (−4 to −28 pp CALL accuracy vs standard SFT) |
