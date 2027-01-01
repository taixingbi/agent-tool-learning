# P2-002 Direction B: can we trust an accepted correction?

2027-01-01. Plan fixed before the run: `P2_002_analysis_plan.md`. Numbers: `results/P2_002_verification_qwen1.5b.json`, `results/P2_002_verification_robustness_qwen1.5b.json`, `results/P2_002_verification_stored_p2001.json`, `results/P2_002_store_precision.json`.

## Answer

**Asking a model "is this right?" is not enough, even with a larger model from another family. Having that model solve the request itself, and accepting only corrections that match, is.** Mistral Small 3.2 24B as a yes/no checker reaches 60.7% precision. With a match to its own answer as well, precision is 96.6% (28 of 29).

**But the same model's own answer gives more than three times as many right labels (20.5 against 6.0 per 100 requests), at lower precision (80.7%).** As a source of training data, self-correction is the expensive route.

An *accepted* correction below means the rule said yes. *Right* means it passes the hidden reference, which no rule or model saw.

## Setup

- **Corrections:** of the 191 requests the trigger flagged, 107 have at least one correction (from H2, H3 or H4) that ran. There are 148 different corrections, 52 of them right.
- **Checkers:** Qwen2.5-7B (4-bit, same family as the agent) and Mistral Small 3.2 24B (4-bit, another family), run locally one at a time.
- **Pipeline precision** takes the first correction a rule accepts for each request, in a fixed order (H4, H3, H2). Intervals are 95% and resample request templates.

## New corrections

| Rule: the call ran and ... | Precision (pipeline) | 95% CI | Right labels per 100 requests | Right corrections it keeps (of 52) | Wrong corrections it lets through (of 96) |
|---|---|---|---|---|---|
| V0 nothing else | 42/107 = 39.3% | 24.5 to 54.0 | 9.0 | 100% | 100% |
| V1 7B says yes | 32/67 = 47.8% | 30.4 to 69.0 | 6.8 | 71.2% | 50.0% |
| V4-7B four separate yes | 25/55 = 45.5% | 23.9 to 69.0 | 5.3 | 53.8% | 43.8% |
| V3-7B yes, and matches the 7B's own answer | 22/30 = 73.3% | 48.3 to 100 | 4.7 | 42.3% | 8.3% |
| V2 Mistral says yes | 34/56 = 60.7% | 38.2 to 79.6 | 7.3 | 69.2% | 27.1% |
| V4-Mistral four separate yes | 28/41 = 68.3% | 40.6 to 88.9 | 6.0 | 55.8% | 14.6% |
| V3-mixed Mistral yes, matches the 7B's own answer | 27/34 = 79.4% | 55.9 to 100 | 5.8 | 51.9% | 7.3% |
| **V3-Mistral** yes, and matches Mistral's own answer | **28/29 = 96.6%** | 87.0 to 100 | 6.0 | 55.8% | 1.0% |
| Match with Mistral's own answer only (exploratory) | 38/42 = 90.5% | 78.8 to 98.1 | **8.1** | 75.0% | 6.2% |

Differences in precision, in points, resampling templates:

| | Difference | 95% CI |
|---|---|---|
| V2 − V1 (larger checker, same question) | +13.0 | −5.0 to 31.8 |
| V3-Mistral − V1 | +48.8 | 27.0 to 68.1 |
| V3-Mistral − V2 (adding the independent answer) | +35.8 | 17.2 to 56.6 |
| V4-7B − V1 (splitting the question) | −2.3 | −13.8 to 7.0 |
| V4-Mistral − V2 (splitting the question) | +7.6 | −5.1 to 20.8 |

- **The independent answer is what helps.** A larger checker alone gives a gain that could be zero.
- **Splitting the question into four does not help** measurably.
- **Moving the threshold does not rescue the 7B:** between 0.5 and 0.99 its precision stays between 46% and 49%. Mistral's rises to 84.2% (16/19) at 0.99, with only 3.4 right labels per 100 requests.
- **Mistral ranks corrections better:** it scores a right one above a wrong one 82% of the time, the 7B 64%.
- **Many accepted labels are not repairs.** For V3-Mistral, 20 of 29 fixed a wrong first attempt; the other right ones were false alarms.

## The same rules on the stored P2-001 corrections

221 of 471 in-house P2-001 requests were flagged; 173 have a correction that ran. These are different requests, but most new requests reuse P2-001's task templates with new values. So this is a second test, not a fully independent one. The `orders` part of the new set has its own templates and tools: V3-Mistral accepted 9 corrections there, all right, from 3 templates.

| Rule | Precision (pipeline) | 95% CI | Right labels per 100 requests |
|---|---|---|---|
| V0 ran without error | 43/173 = 24.9% | 12.6 to 41.6 | 9.1 |
| V1 7B says yes | 51/104 = 49.0% | 30.9 to 67.4 | 10.8 |
| V2 Mistral says yes | 36/88 = 40.9% | 25.2 to 63.3 | 7.6 |
| V3-7B | 13/25 = 52.0% | 20.0 to 94.1 | 2.8 |
| V3-mixed | 13/21 = 61.9% | 27.6 to 100 | 2.8 |
| Match with Mistral's own answer only | 19/24 = 79.2% | 50.0 to 100 | 4.0 |
| **V3-Mistral** | **17/18 = 94.4%** | 77.8 to 100 | 3.6 |
| Mistral's own answer, call ran | 101/129 = 78.3% | 59.5 to 90.5 | 21.4 |

- **V3-Mistral replicates:** 94.4% here, 96.6% on new requests, together 45 of 47.
- **Mistral's yes alone does not:** here it is no better than the 7B's yes. The gain of V2 over V1 on new requests should not be relied on.
- Matching alone is weaker here than on new requests, so the yes/no check still adds something on top of a match.

## Against simply asking the stronger model

Same 191 flagged requests. "Call ran" counts only answers that could be used as a tool-call label.

| Source of the label | Precision | 95% CI | Right labels per 100 requests |
|---|---|---|---|
| V3-Mistral on self-corrections | 28/29 = 96.6% | 87.0 to 100 | 6.0 |
| 7B's own answer, call ran | 79/115 = 68.7% | 51.5 to 82.6 | 16.9 |
| **Mistral's own answer, call ran** | 96/119 = 80.7% | 70.8 to 88.8 | **20.5** |
| 7B and Mistral give the same answer (exploratory) | 57/63 = 90.5% | 79.2 to 97.9 | 12.2 |

Including answers without a call, Mistral is right on 153 of 191 (80.1%) and the 7B on 125 (65.4%).

**All 468 new requests, flagged or not.** Mistral's own answer is right on 81.0% (379), the 7B's on 69.7% (326), the agent's on 48.1% (225). Where Mistral and the 7B make the same call and it runs, it is right in **189 of 200 (94.5%, 88.5 to 98.5)**, which is 40 right labels per 100 requests.

V3-Mistral already needs Mistral's own answer, so the self-correction step adds cost and loses labels. Two models agreeing on their own answers gives about twice as many right labels at similar precision, with no retry at all.

## An independent answer also detects failures better (exploratory)

Found after seeing the results. An alarm is raised when the call fails or the condition holds.

| Alarm | Failures caught (243) | Silent failures caught (120) | Right attempts wrongly flagged (225) | Right when no alarm |
|---|---|---|---|---|
| Error only | 50.6% | 0% | 9.8% | 62.8% |
| 7B says no (the trigger used) | 61.3% | 21.7% | 18.7% | 66.1% |
| 7B answers differently | 86.8% | 73.3% | 32.0% | 82.7% |
| Mistral answers differently | **93.8%** | **87.5%** | 32.4% | **91.0%** |

Source: `results/P2_002_detection_qwen1.5b.json`.

## Which wrong corrections still get through

Inspected by the assistant running this experiment, not by a human annotator.

- **Yes/no checks accept invented details.** "Add a note to INC-3848" came back with an invented assignee, severity and status; Mistral said yes. Bookings with an invented time were accepted although the user gave none.
- **Matching can be fooled by reads.** Two read calls count as equal when they return the same result. "Before March 1" was called with *after March 1*, and still matched.
- **Shared mistakes remain.** Some requests already contain the answer ("the receipt says ... which category?"). Both models looked it up anyway, which the reference counts as wrong.

## Cost

| | Time per request |
|---|---|
| 7B solves the request (batched) | 3.6 s |
| Mistral solves the request | 15.3 s |
| Mistral, all five questions about one correction | about 11 s |

Mistral used 13.2 GB at its peak on a 32 GB Mac mini, and swap stayed level. No paid service was used.

## Predictions

| Prediction | Outcome |
|---|---|
| V2 at least 10 points more precise than V1 | Estimate +13.0, but the interval includes zero: **not established** |
| V3 with a cross-family model reaches 80% | Right for V3-Mistral (96.6%, interval above 80%); V3-mixed just misses (79.4%) |
| Mistral's own answers give more right labels than any self-correction rule | Right: 20.5 against at most 9.0 per 100 |

## Decision

**Stronger cross-family verification: GO**, in the form "independent answer plus match" and not as a yes/no checker.

## Limits

- 29 accepted corrections from 16 templates: the interval is honest about sampling, but one agent and one in-house tool set were tested.
- The rule "match only" and "two models agree" were not planned in advance.
- The reference accepts one first step. A sensible look-up before acting counts as wrong, which slightly penalises the larger model.
- Granite, the second agent, was not run.
