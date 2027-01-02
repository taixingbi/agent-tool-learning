# P2-004 final report: stronger agents, evidence and experience

2027-01-01, one session on one Mac mini (32 GB). No training, no distillation, no paid service, no GPU node, no human feedback. Paper 1 is unchanged.

## 1. Summary

1. **Evidence helps a 7B agent repair wrong parameters.** Repairs rise from 5 to 32 of 128 failures (3.9% to 25.0%). The gain is 21.1 points [7.1, 44.7]; the target was 10.
2. **Using the stronger model's answer works much better.** The evidence comes from comparing with Mistral 24B's own answer. On the same 128 requests that answer was right 107 times; Qwen 7B's repair was right 32 times.
3. **Better hints would add little.** Naming exactly the wrong parameters adds 4.7 points [0.0, 11.1].
4. **The kind of mistake decides.** Evidence fixed 22 of 33 counting and totals failures and 0 of 38 date failures.
5. **Verification and experience reuse were not tested.** The GPU was available for 85 minutes instead of about 5 hours. There is no evidence of continual learning.

## 2. Registered results

Rules were [fixed before any output](P2_004_analysis_plan.md). One amendment changed the order of work, before any retry existed.

| Comparison | Gain, points [98.3% CI] | Requests, templates | Decision |
|---|---|---|---|
| P1: evidence − failed call only, Qwen 7B | +21.1 [7.1, 44.7] | 128, 16 | **GO** |
| P2: true parameters + evidence − failed call only, Qwen 7B | +29.8 [13.2, 58.0] | 151, 18 | **GO** |
| P3: as P2, Mistral on the same failures | +29.3 [2.3, 53.8] | 41, 12 | **GO** |
| Difference in gain, Mistral − Qwen 7B (95%) | +29.2 [−18.8, 59.4] | 24, 8 | Unclear |

GO here means "the gain is real and large enough". It does not mean "use this in a system".

Two of four predictions failed: P1 was expected below 10 points, and Qwen 7B was expected to succeed at least 80% of the time when given the full call (76.8%).

## 3. Answers to the research questions

| Question | Answer |
|---|---|
| Does capability limit repair? | Mistral repairs more of the same failures (19 against 4 of 24, exploratory). Whether it gains more from evidence is unclear |
| Does feedback quality limit repair? | Having evidence matters. Making the named parameters perfect matters little |
| Can verification be trusted? | The full rule was not run. Matching Mistral's answer: 25 of 25 right, on known failures only |
| Does experience help later requests? | Not tested |

Details: [capability](P2_004_model_capability.md), [repair](P2_004_parameter_recovery.md), [verification](P2_004_verification.md), [reuse](P2_004_experience_reuse.md).

**By-product (exploratory).** Removing empty optional fields, without any model, fixed 21 of 168 failures and broke none of 543 first attempts. On the ordinary mix (S2) it fixed 2 of 271. With this rule in both arms, P1 is still +16.4 [3.6, 38.5].

## 4. Comparison with P2-003

| | P2-003 | P2-004 |
|---|---|---|
| Evidence − failed call, 1.5B | +4.2 [−0.3, 9.3], 214 failures | not run |
| Evidence − failed call, 7B | +12.5 [0.0, 35.3], 48 failures | **+21.1 [7.1, 44.7], 128 failures** |
| Failures caught on new requests | 96.0% (1.5B) | 92.4% (7B), on the same requests |
| Oracle arms | not run | run |

The 1.5B result stands. S3 is weighted towards hard requests, so the levels in the two studies are not directly comparable.

## 5. Decisions

| # | Topic | Decision | Reason |
|---|---|---|---|
| 1 | Self-correction, Qwen 7B | **CONDITIONAL GO** | Alone it repairs 4%. It needs evidence from outside |
| 2 | Self-correction, Mistral 24B | **INCONCLUSIVE** | Only Qwen 7B's failures were repaired; its own are too rare |
| 3 | Capability or feedback quality | **INCONCLUSIVE** | Better naming adds little; the capability contrast is unclear |
| 4 | Evidence-guided parameter repair | **GO** | P1 passes the registered rule. Does not help with dates |
| 5 | Two model families | **CONDITIONAL GO** | P2 and P3 agree, but P3 uses the hidden label. The practical hints (R4) were not run on Mistral |
| 6 | Failure detection | **GO** | 92.4% [82.6, 98.9]; costs a strong model and 28.1% false alarms |
| 7 | Verification of corrections | **INCONCLUSIVE** | V3 not run |
| 8 | Collecting verified experience | **INCONCLUSIVE** | Yield not measured |
| 9 | Experience reuse | **INCONCLUSIVE** | Not run |
| 10 | Continual learning without training | **INCONCLUSIVE** | Depends on 8 and 9 |
| 11 | Offline training later | **NO-GO now** | No verified data set, no measured yield |

## 6. Limits

- The failures were chosen with the hidden label, mostly from families where failures were expected. This tests repair, not a deployed system.
- 16 templates from 6 families carry P1. Leaving out the most helpful family gives +13.5.
- One retry per arm, and one pair of models. Hints and the matching check both come from Mistral.
- Breakdown by kind, the baseline with Mistral's answer, and the empty-field rule are exploratory and not corrected for multiple comparisons.

## 7. Deviations and unfinished work

- **GPU time.** Another project on the same Mac was told to train overnight. Both projects agreed never to load models together. P2-004 had the GPU from 22:17 to 23:43.
- **Mistral was about half as fast as planned.** It repaired 41 failures instead of 168, and answered 104 of 127 in S3. Qwen 7B retried 24 of 41 failures in S2.
- Each tool list was finished before the next, so the missing requests are not a random sample.
- S3 uses template 2 of the core families, which P2-001 had set aside for development. Nothing has been trained.
- Mistral answered S2 one request at a time (P2-003) and S3 in batches of four.
- **Not run:** R0, R2, R3, R5; R7 for Mistral; second samples; Mistral's own failures; 1.5B controls; V3; retries of every alarmed request; experience reuse.
- **Human review:** the blind packet of 80 cases is unchanged and still has no reviewer. No label in this report comes from a person.

## 8. Hardware

No incident. Lowest free memory 31%, swap at most 171 MB, no thermal slowdown. Peak model memory: Mistral 17.3 GB, Qwen 7B 7.8 GB. Models ran one at a time. The cause of the crash at 18:16, before this session, is still unknown.

## 9. Recommendation for P2-005

**Ask whether self-correction can work without a stronger model that already knows the answer.** If a stronger model must answer first, use its answer. Evidence from cheaper sources would change that.

1. **Always include the baseline "use the other model's answer".** Repair must beat it, or cost clearly less.
2. **Evidence without a stronger model:** tool definitions, words of the request, error messages, and disagreement between two answers of Qwen 7B itself.
3. **Fix simple causes outside the model:** the empty-field rule, and a calendar helper for dates. Test both on new requests.
4. **Finish what is ready:** V3 on every alarmed request, then reuse on S4. This needs several hours of GPU time without interruption.

**Stop rule:** if evidence without a stronger model adds less than 10 points for Qwen 7B, stop using self-correction as a source of training data. Detection by a second model remains useful.

## 10. Tests and commits

- **Tests:** Paper 2: 39 passed, 1 skipped. Repository: 367 passed, 6 skipped.
- **Commits:** `59d183b` plan, requests and code before any output; `f0ac978` script fix before any output; `cc36600` amendment 1, before any retry was scored; `16cc8e7` first results; the commit that adds this report.

## 11. Completion check, 2 January

The GPU became free at 04:33, and 7 minutes of it were used (amendment 2). Qwen 7B's missing S2 retries were added. The first results were already known, so **sections 1 to 5 stay the registered results**. Numbers: [`P2_004_recovery_completed.json`](../results/P2_004_recovery_completed.json), [`P2_004_verification_completed.json`](../results/P2_004_verification_completed.json).

| | First results | Completed |
|---|---|---|
| P1: evidence − failed call only, Qwen 7B | +21.1 [7.1, 44.7], 128 failures | +21.4 [6.5, 45.8], 145 |
| P2: true parameters + evidence, Qwen 7B | +29.8 [13.2, 58.0], 151 | +29.2 [12.1, 57.6], 168 |
| Difference in gain, Mistral − Qwen 7B (95%) | +29.2 [−18.8, 59.4], 24 | +12.2 [−28.1, 41.2], 41 |
| Right: Qwen 7B's repair against Mistral's own answer | 32 against 107 of 128 | 37 against 119 of 145 |
| Date failures repaired with evidence | 0 of 38 | 0 of 43 |

- No decision changes. The capability contrast is smaller and still unclear.
- **Alarmed requests:** 105 of the 127 were retried before time ran out, including false alarms. Corrections equal to Mistral's answer: 6 of 6 right (exact 95% CI 54.1 to 100), all genuine repairs. Any correction that ran: 30 of 61 right. Six cases are too few for a decision, and the yield per 100 requests still cannot be stated.
