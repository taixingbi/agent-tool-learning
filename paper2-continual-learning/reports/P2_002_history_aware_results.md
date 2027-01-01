# P2-002 Direction A: does seeing the earlier failure help?

2027-01-01. One agent: Qwen2.5-1.5B-Instruct. Plan fixed before the run: `P2_002_analysis_plan.md`. Numbers: `results/P2_002_arms_qwen1.5b.json` and `results/P2_002_giveup_qwen1.5b.json`.

## Answer

**Asking the agent to diagnose its own failure raises recovery from 9% to 22%, but almost all of the gain comes from giving up the call, not from making a better one.** On requests that do need a tool, no form of history or diagnosis repairs calls measurably better than showing the previous call and its result. Silent parameter errors remain almost unrepaired.

## Setup

- 468 new requests, each with 6 to 14 candidate tools. The first attempt is right on 225 (48.1%) and wrong on 243: 134 wrong parameters, 78 call/no-call mistakes, 29 wrong tools, 2 format errors. 120 of the 243 ran without an error (silent).
- Every arm retries the same requests, at temperature 0.7 with the same two seeds. P2-001 compared a sampled plain retry with greedy history arms, which favoured repeating the same call.
- Recovery counts 486 retries: 243 wrong first attempts, two samples each. Intervals are 95% and resample the 59 templates.

## Recovery

| Arm | Agent also sees | Recovery | After an error (246) | Silent (240) | Same call again | Recovered by no call |
|---|---|---|---|---|---|---|
| H0 | nothing | 40 (8.2%) | 8.9% | 7.5% | 35.6% | 8 |
| H1 | previous call | 26 (5.3%) | 8.1% | 2.5% | 76.5% | 0 |
| H2 | + result or error | 44 (9.1%) | 13.0% | 5.0% | 64.2% | 2 |
| H3 | + own diagnosis | 106 (21.8%) | 15.4% | 28.3% | 46.1% | 60 |
| H4 | + action chosen from diagnosis | 84 (17.3%) | 12.6% | 22.1% | 54.3% | 53 |
| H4c (exploratory) | as H4, silent failures diagnosed by 7B checker | 78 (16.0%) | 15.4% | 16.7% | 57.8% | 43 |
| H5 (exploratory) | H2 + rule-based parameter hints | 49 (10.1%) | 14.6% | 5.4% | 57.6% | 3 |
| H4o (**oracle** category) | as H4, true failure type | 108 (22.2%) | 20.3% | 24.2% | 47.3% | 70 |

Against H2, in points: H3 **+12.8** [4.5, 21.2], H4 **+8.2** [0.8, 16.3], H5 +1.0 [−3.0, 5.4], H0 −0.8 [−5.5, 3.5], H1 −3.7 [−6.8, −0.8].

Showing only the previous call (H1) is worse than also showing its result (H2): the agent mostly copies the old call.

## Recovery by type of failure

| Arm | Tool selection (58) | Parameters (268) | Silent parameters only (130) | Call/no-call (156) |
|---|---|---|---|---|
| H0 | 6.9% | 10.4% | 8.5% | 5.1% |
| H2 | 31.0% | 7.8% | 3.1% | 1.9% |
| H3 | 24.1% | 11.2% | 6.9% | 38.5% |
| H4 | 12.1% | 8.2% | 2.3% | 34.0% |
| H4o (oracle) | 31.0% | 7.5% | 1.5% | 44.9% |

- **Tool selection:** seeing the earlier call and its error helps (H2 is 24.1 points above H0 [1.8, 46.2]; only 29 requests). Adding a diagnosis does not.
- **Parameters:** no arm differs measurably from H2. The oracle category does not help either: knowing *that* the parameters are wrong is not enough to get them right.
- **Call/no-call:** the whole gain of H3 and H4 is here.

## Is it only a habit of giving up?

Recovery is measured on first attempts that were wrong, so it cannot show the harm of giving up too often. This check was added after seeing the results.

| | Gives up when no tool is needed (166) | Gives up when a tool is needed (404) | Recovery on requests needing a tool (334) | Right after retrying a flagged request (382) |
|---|---|---|---|---|
| H2 | 1.8% | 0.0% | 12.6% | 27.7% |
| H3 | 41.6% | 17.3% | 13.8% | 32.5% |
| H4 | 38.6% | 3.7% | 9.3% | 34.3% |
| H4o (oracle) | 43.4% | 4.5% | 11.4% | 38.0% |
| Rule: never call on a retry | 100% | 100% | 0% | 27.2% |

- The agent does tell the two cases apart to some degree: it gives up more often when no tool is needed.
- But the constant rule "never call on a retry" would score **31.3%** on the primary measure, above every arm including the oracle. The primary measure therefore overstates the value of diagnosis.
- On requests that need a tool, H3 − H2 is +1.2 points [−3.9, 7.3] and H4 − H2 is −3.3 [−7.8, 0.3].
- "No call" counts as right whatever the agent then says; the text of the answer was not judged.

## Removing the suspected tool

H4 removes a tool only when the diagnosis is "wrong tool", never when only parameters were wrong. The agent never named a wrong tool for any of the 29 tool-selection failures, so removal did not happen in those cases. With the oracle category, removal was used on all of them and recovered 18 of 58, **exactly as many as H2 without removal**. So better diagnosis alone would not rescue this method.

## False alarms and cost

The trigger (an error, or a 7B check below 0.5) flags 191 requests: 149 of the 243 wrong ones (61.3%), and 42 right ones. After a retry of those 42, the answer is still right in 81.0% (H2), 73.8% (H3) and 91.7% (H4) of 84 samples; the intervals are wide.

| | Time per retry | Tokens per retry |
|---|---|---|
| H0 | 1.16 s | 2,449 |
| H2 | 1.23 s | 2,571 |
| H3 | 1.25 s | 2,588 |
| H4 | 1.33 s | 2,578 |

H3 and H4 need one extra diagnosis call per request, not included above. Times are batch averages.

How many recoveries become correct training data depends on verification: see `P2_002_verification_results.md`. An answer without a call leaves nothing to execute, so the execution-based rules cannot accept it. Most of the gain of H3 and H4 therefore adds **no** verified training calls.

## Predictions

| Prediction | Outcome |
|---|---|
| H3 and H4 within 5 points of H2 | **Wrong**: +12.8 and +8.2 |
| With matched sampling, H2 repeats less than 73% but more than H0 | Right: 64.2% against 35.6% |
| Silent parameter errors below 10% in every non-oracle arm | Right: highest 8.5% (H0) |
| The oracle category beats the agent's own diagnosis | Right, narrowly: H4o − H4 = +4.9 [0.2, 9.7] |

## Decisions

- **History-aware retry: CONDITIONAL GO.** The gain passes the numerical bar, but it holds in one failure type only, which the plan set as conditional. Use the diagnosis to decide *whether* a call is needed, not to repair one.
- **Selective tool exclusion: NO-GO.** No gain even with a perfect diagnosis.
- **Tool selection recovery: CONDITIONAL GO**, through the result or error message (H2), not through diagnosis. Only 29 failures.
- **Parameter grounding recovery: NO-GO** for this agent with prompts alone.

## Limits

One small agent, in-house tools and templated requests. Two samples per arm. Few tool-selection failures. The give-up analysis and the constant rule were not planned in advance.
