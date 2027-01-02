# P2-003 final report: evidence-guided self-correction

2027-01-01, one 4-hour session on one Mac mini (32 GB). No training, no paid service, no GPU node, no human feedback. Paper 1 is unchanged.

## 1. Summary

1. **Evidence about its own error does not make a 1.5B agent a good repairer.** Recovery of wrong parameters rises from 8.4% to 12.6%. The gain is 4.2 points [−0.3, 9.3]; the target was 10.
2. **This is not a verdict on the idea.** A 7B agent gained 12.5 points [0.0, 35.3], on only 48 failures. That is inconclusive.
3. **Finding failures works on new requests.** An error, or a different answer from Mistral 24B, catches 145 of 151 failures (96.0%), including 63 of 69 that raised no error. The cost is 31% false alarms on right calls.
4. **Verification looks good but is not fully confirmed.** Corrections equal to Mistral's own answer were right 15 of 15 times. The full registered rule was not run on the new requests.
5. **Reuse of repairs was not tested.** There is no evidence of continual learning.

## 2. Hypotheses and controlled comparisons

Rules and predictions were [fixed before any output](P2_003_analysis_plan.md). Each retry arm adds one kind of information: nothing (R0), the failed call and its result (R1), names of suspected parameters with advice (R3), and evidence for each (R4). The agent never saw a right value.

| Comparison | Gain, points [97.5% CI] | Decision |
|---|---|---|
| R3 − R1, 1.5B, 214 failures | +2.3 [−2.3, 7.3] | NO-GO |
| R4 − R1, 1.5B, 214 failures | +4.2 [−0.3, 9.3] | NO-GO |
| R4 − R1, 7B, 48 failures | +12.5 [0.0, 35.3] | INCONCLUSIVE |

| Prediction | Outcome |
|---|---|
| R3 and R4 beat R1 by 10 points | **Wrong** |
| R4 beats R3 | Not established: +1.9 [−3.0, 6.9] |
| Smaller gain for *change or add* than for *drop* | Right for R3, not for R4 |
| Oracle localisation adds less than 10 points | Not tested |
| Detection catches at least 85% | **Right**: 96.0% |
| V3 at least 80% precise on new requests | Not tested; matching alone 15 of 15 |
| Another agent shows the same sign | Same sign for 7B, interval touches 0; other family not run |

## 3. Results by failure category (1.5B)

| Category | R1 | R3 | R4 | Reading |
|---|---|---|---|---|
| Error raised | 13.8% | 14.2% | 14.7% | The error message already says it |
| Silent | 2.0% | 6.6% | 10.2% | Evidence helps: +8.2 [2.8, 14.7] |
| Parameter should be left out | 10.3% | 29.5% | 12.8% | Naming it is enough: +19.2 [8.8, 34.5] |
| A value is needed | 8.0% | 6.6% | 12.6% | Evidence helps a little: +4.6 [0.3, 9.7] |

About half of the R3 and R4 retries repeat the same call. The suspected parameters included a truly wrong one in 91% of cases, so the hints are mostly right and the agent mostly fails to use them. How much the wrong hints cost is unknown, because the oracle arms were not run. Details: [parameter recovery](P2_003_parameter_recovery_results.md), [second agent](P2_003_cross_model_results.md).

## 4. Comparison with P2-001 and P2-002

| | P2-001 | P2-002 | P2-003 |
|---|---|---|---|
| Requests | 471 in-house | 468 new | 271 new, plus P2-002's 468 |
| Parameter recovery, 1.5B | not comparable | 7.5% to 11.2% | 8.4% to 12.6% |
| Failures caught | not measured this way | 93.8%, rule found afterwards | **96.0%, rule fixed in advance** |
| Precision of accepted corrections | 49.0% (7B says yes); 17 of 18 (V3) | 28 of 29 (V3) | 15 of 15 (match only, new requests) |
| Genuine repairs per 100 requests | not comparable | 4.3 | 4.8 |

Prompts and requests differ, so only the detection rule is a direct replication.

## 5. Genuine self-correction data

13 accepted repairs of wrong first attempts from 271 new requests, 11 templates: **4.8 per 100**. Eleven repair parameters. P2-002 gave 4.3, so evidence has not clearly raised the yield. 500 repairs would need about 10,000 requests. Mistral's own answers were never counted as the agent's repairs.

Another 38 repairs from P2-002's requests are [stored](P2_003_experience_learning_results.md). Most come from failures chosen with the hidden label, so they say nothing about yield.

## 6. Decisions

| Topic | Decision | Reason |
|---|---|---|
| Evidence-guided parameter repair, 1.5B | **NO-GO** | A 10-point gain is ruled out |
| The same, 7B | **INCONCLUSIVE** | 48 failures, 10 templates |
| Failure detection by an independent answer | **GO** | 96.0% [92.1, 99.3]. Needs a strong model and accepts 31% false alarms |
| Verification | **CONDITIONAL GO** | 15 of 15, but the exact interval starts at 78%, and V3 was not run on new requests |
| Consistency across models | **INCONCLUSIVE** | Two agents of one family |
| Reuse of stored repairs | **INCONCLUSIVE** | Not tested |
| Skills | **Not generated** | Too little evidence |
| Human review | **CONDITIONAL GO** | Blind packet of 80 cases ready; 0 reviewed |
| Offline training | **NO-GO** for this session | Set in advance; the yield is also too low |
| Distillation | **Out of scope** | |

## 7. Limits, deviations, unfinished work

**Limits**
- One main agent, 35 templates. S1 and S2 share templates, so "new requests" does not mean new kinds of request.
- Hints come from Mistral, and so does the check. A match is not fully independent evidence.
- Results by category are secondary and not corrected for multiple comparisons.

**Deviations**
- 81 of the 352 new requests were dropped: Mistral's GPU window was too short to answer them.
- After the first S1 results, the 7B agent was moved ahead of other arms. Retries of all alarmed requests (R4) replaced V3 as the main check on S2.
- Some S2 retries ran on the CPU (7 of 8 test calls identical to the GPU's).
- Two claims were corrected during the work: S1's stored repairs depend on the hidden label, and the review page no longer shows Mistral's hint as the agent's diagnosis.

**Unfinished:** R2, R3o, R4o, R5; R0 on S2; Granite; 7B's R3, second samples and 19 R4 retries; V3 on S2; reuse of repairs; human review.

**Incident.** The computer restarted after a kernel panic at 18:16. The panic report gives no cause. Two projects' models may have been loaded at the time, so a link to our load cannot be excluded. No data was damaged; about 75 minutes were lost.

## 8. Next research direction

**Find out whether the limit is the agent or the hints, before building anything on repairs.**

1. R1 against R4 with agents of at least 7B from two families, on at least 150 parameter failures each.
2. The oracle arms: if they fail too, better diagnosis cannot help.
3. V3 on new requests.
4. Only if step 1 succeeds: reuse of repairs on templates never seen before.

If evidence adds less than 10 points for every agent, stop self-correction as a source of training data. Detection by an independent answer would remain a usable result.

## 9. Runtime, resources, tests, commits

| Period (ET) | Work |
|---|---|
| 15:41 – 15:46 | Plan, new requests, hints |
| 15:46 – 16:22 | 1.5B retries |
| 16:22 – 17:00 | Mistral window |
| 17:00 – 18:16 | S2 retries, 7B agent, alarmed requests |
| 18:16 – 19:31 | Kernel panic; session stopped |
| 19:31 – end | Last analysis, reports, tests |

- **Memory:** 1.5B up to 3.9 GB, 7B up to 5.0 GB, Mistral about 13 GB. Free memory fell to 33%. The GPU was shared, so times per call are not reported.
- **Tokens per retry:** about 2,634 (R1), 2,676 (R3), 2,777 (R4).
- **Tests:** all pass after the last change: 36 for Paper 2, 367 for the repository (6 skipped). No broken links; no secrets or weights in the commit.
- **Commits:** `7757ba4` plan, requests and hints before any output; `a865221` analyses; `64a7bda` first Mistral results; `17a0371` first results for two agents; the commit that adds this report.
