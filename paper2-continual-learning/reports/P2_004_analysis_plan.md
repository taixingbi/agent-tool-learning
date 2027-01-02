# P2-004 analysis plan (written before any P2-004 model output)

2027-01-01. Known at this point: all results of P2-001 to P2-003, including Qwen 7B's R1 and R4 retries on 48 failures of P2-002's requests, and Mistral's answers to S2. Not known: any Qwen 7B output on S2, and any output on S3 or S4.

## Questions

1. Does a stronger agent use diagnostic evidence better?
2. If repair is poor, is the limit the diagnosis or the agent?
3. Can corrections be verified reliably when the agents come from different families?
4. Do stored repairs raise first-attempt accuracy on later requests, without training?

## Data

| Set | Requests | Role |
|---|---|---|
| S2 | 271 (P2-003's second set) | New to Qwen 7B. Natural mix: detection, verification, yield |
| S3 | 467 new, 74 templates | Weighted towards families where 7B gets parameters wrong ("hard", 272 requests); source of most parameter failures |
| S4 | 340 new, 70 templates | Experience reuse only. Includes 12 core templates never used in Paper 2 experiments and two unseen families |

Exact earlier requests are removed. S4 shares no request with S2 or S3. S3 uses template 2 of the core families, which P2-001 had set aside as a development split for training; nothing has been trained. The sealed `support` domain is not used.

**Why Mistral needs a matched test.** In 739 stored answers Mistral chose the right tool with wrong parameters only 23 times. One hundred failures of its own would need more than 3,000 requests. So Mistral repairs **Qwen 7B's** failed calls: same request, same failed call, same hint text. Its own failures are reported separately.

## Direction A and B: repair

Each retry sees the request, then one of:

| Arm | Added | Oracle |
|---|---|---|
| R0 | nothing | |
| R1 | the failed call and its result | |
| R2 | R1 + the agent's own diagnosis | |
| R3 | R1 + names of suspected parameters | |
| R4 | R3 + evidence: own value, definition, words of the request | |
| R5 | R1 + general advice | |
| R6 | as R4, for the **truly** wrong parameters | yes |
| R7 | the full right call | yes |

R4's parameter names come from comparison with the other model's own answer (Mistral's for 7B, 7B's for Mistral's own failures). Values never enter a hint. On 7B's failures, Mistral's R4 hints would come from Mistral itself, so that arm is not used for conclusions.

Settings: temperature 0.7, seeds 101 and 102 (second sample if time allows), same tools, state restored before each call.

**Population:** every first attempt with the right tool and wrong parameters. It is chosen with the hidden label; this tests repair, not a deployed system.

**Primary comparisons**, templates resampled, 98.3% intervals for three comparisons:

| | Comparison | Population |
|---|---|---|
| P1 | R4 − R1, Qwen 7B | 7B's failures in S2 and S3 |
| P2 | R6 − R1, Qwen 7B | the same |
| P3 | R6 − R1, Mistral | the same failures |

| Decision | Rule |
|---|---|
| GO | gain of at least 10 points and interval above 0 |
| NO-GO | upper end of the interval below 10 |
| CONDITIONAL GO | interval above 0, gain below 10 |
| INCONCLUSIVE | anything else |

**What limits repair** (each agent; more than one can apply):

| Limit | Rule |
|---|---|
| Feedback | R6 − R4 at least 10 points, 95% interval above 0 |
| Capability | R6 below 50% and R7 at least 80% |
| Task or format | R7 below 80% |

**Capability contrast:** (R6 − R1 for Mistral) − (R6 − R1 for 7B), on the same failures. These failures were selected because 7B made them, which favours Mistral. The level difference is therefore not a fair ranking; the response to evidence is the quantity of interest.

Secondary: R3, R2, R5, R0; errors against silent failures; *drop* against *value*; by kind of parameter; repeated calls; right parameters broken; abandoned calls.

**Predictions:** (1) P1 is positive but below 10 points or unclear. (2) P2 is at least 10. (3) Mistral gains more from R6 than 7B. (4) R7 is at least 80% for both.

## Direction C: detection and verification

- **Alarm** (fixed in P2-003): the call failed, or the other model's own answer differs. Prediction for 7B on S2: at least 85% of failures caught.
- **V3:** the other model approves the correction and its own answer matches. Prediction: at least 80% precision. GO needs at least 80% and an exact interval starting at 70% or more.
- Also compared: error only, different answer only, yes/no question, match only, approval only, and a deterministic rule without a model (the call runs and its values are found in the request).
- Yield is stated only where the detector, not the label, chose the failures. S3 is weighted towards hard requests, so its yield does not apply to S2's mix.
- Agreement that **no** call is needed is reported separately and never enters the bank: P2-002 found no good check for it, and Mistral's own "no call" was right in only 116 of 164 stored cases.

## Direction D: experience reuse

Bank: R4 corrections of alarmed requests in S2 and S3, accepted by V3, that change the call. No label is read. R6, R7 and other models' answers never enter. Not run if there are fewer than 20 repairs or 8 templates.

| Arm | Added to a later request (S4) |
|---|---|
| E0 | nothing |
| E1 | two random repairs |
| E2 | the two most similar repairs (BGE-small, identifiers masked) |
| E3 | the two most similar with an available tool and different kinds of mistake |
| E4 | up to six short rules, each supported by at least two repairs |

Repairs from the request's own template are never retrieved. Greedy decoding, Qwen 7B.

**Meaningful gain: 5 points** over E0, 98.75% intervals for four comparisons. GO: at least 5 and interval above 0. NO-GO: upper end below 5. Harm (right without, wrong with) is always reported. An arm that breaks more than 5% of the right answers cannot be better than CONDITIONAL GO.

## GPU time and priorities

Another project uses the same Mac. After the crash at 18:16 both projects agreed never to load models at the same time. At the time of writing this project has about 75 minutes of GPU time (22:30 to 23:45) instead of the planned 5 hours. Work is done in this order and stops at the limit:

1. 7B first attempts on hard S3 and on S2. Mistral's answers for 7B's parameter failures.
2. Mistral R1, R6, R7 on 7B's failures. 7B R1, R4, R6, R7.
3. Second samples; R4 on every alarmed request of S2; approvals.
4. Only with more GPU time: the rest of S3, experience reuse, R0, R2, R3, R5, Mistral's own failures, 1.5B controls.

Arms that do not run are reported as not run. Paired analyses use requests that have both arms.

**Safety limits:** stop if free memory is below 12%, memory pressure is critical, swap grows by 2.5 GB, the processor is throttled below 70%, or another GPU job appears. One model at a time. No training, paid service, remote node or human feedback.

## Amendment 1 (22:42 on 1 January, before any retry was scored)

Known at this point: Qwen 7B's first attempts (168 parameter failures, 41 on S2 and 127 on S3) and the speed of both models. No retry had been generated when the change was decided.

Mistral needs 8 to 12 seconds per request, about twice the plan. In the planned order it would have finished R1 but not R6, so no pair would exist. Changes:

- All arms of one request now run together, so an early stop leaves complete pairs.
- Mistral repairs the 41 S2 failures first. It then answers the S3 failures (needed for Qwen 7B's R4). Then it repairs a fixed sample of 40 S3 failures: 18 of 18 templates, chosen by a hash of the request id.
- The Mistral phase ends at 23:15 instead of 23:05.

Hypotheses, arms, outcomes, intervals and decision rules are unchanged. P3 will have fewer requests than P1 and P2.

## Amendment 2 (04:38 on 2 January, after the first results were seen)

The GPU became free 13 minutes before the end of the session. Qwen 7B's missing S2 retries are run (R1, R4, R6, R7 on its other 17 failures; R4 on every alarmed request). The results of 1 January stay the registered ones. The completed numbers are reported beside them as a check, because the first results were known when this was decided. V3 still cannot run: there is no time to load Mistral.
