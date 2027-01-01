# P2-001 final report: learning from verified self-correction

**2026-12-31, local models only, no training.** The pipeline works. The data it collected does **not** justify training yet.

- With the planned check, about half of the accepted corrections were wrong: 52% right over all sources, 49% in the training source.
- A stricter double check gave 88% to 94% right labels for a second agent, but only 17 to 31 labels. This is the lead to follow.
- The general idea is already published. A narrower measurement question remains open.

## Eight decisions

| # | Topic | Decision | Reason |
|---|---|---|---|
| 1 | Research novelty | **CONDITIONAL GO** | NO-GO as a new training method (CLEANER, STE). Open: how often accepted corrections are right, and whether that predicts the training gain |
| 2 | Reuse of Paper 1 assets | **GO** | Environment, parser, base models, stored episodes and audit methods were reused; Paper 1 unchanged |
| 3 | Benchmark suitability | **CONDITIONAL GO** | Three executable sources work. In-house data has only 2 tool lists, and the held-out sets are too small |
| 4 | Failure detection | **CONDITIONAL GO** | 75% precision, 72% recall with the 7B check. Errors alone find 46% |
| 5 | Verified self-correction | **NO-GO** as built | Best single attempt repairs 14.7% of wrong calls; the 7B check lets through about as many wrong labels as right ones |
| 6 | Automatic data collection | **CONDITIONAL GO** | The collection code works. Accept data only under the double check, after a repeat on new requests |
| 7 | Offline training | **CONDITIONAL GO; do not start** | See below |
| 8 | Online continual learning | **NO-GO** | Depends on a positive offline result |

**Decision 7 in detail.** The plan allows CONDITIONAL GO when some rule reaches 80% precision but volume or coverage is missing. For Granite, the double check does (15 of 17 as planned; 29 of 31 with a post hoc reading of its output). For Qwen, in the training source, no rule does on the full procedure (best: 52%). We tested five rules on two agents, so the best cell may be partly luck. Needed first: the double check repeated on new requests, 500 right labels from 30 templates, 600 held-out requests, and a human check of a sample.

## What worked

- The full chain from request to training row runs locally and resumes after a stop. Hidden labels never reach the agent or the checker.
- The check improves on the published rule "the corrected call ran without an error": +20.1 points on B3 [4.7, 35.7].
- Two safeguards mattered. Outage failures never become rejected actions (the simple rule would have rejected a right call in 17 of 25 scripted outages). 422 generated requests already used in earlier work were removed.

## What failed

- **Self-correction is weak.** Told what failed, Qwen repeated the identical call in 73% of cases.
- **Diagnosis and tool removal** gave no clear gain over simpler retries. Removing the tool broke most calls that had been right.
- **The checker is confidently wrong.** 44 of 53 wrong in-house labels scored 0.95 or higher, so a stricter threshold does not help.
- **More samples, and a larger agent,** did not solve it: 48.9% precision with four extra samples; the 7B model repaired 16.7% of its own failed calls.
- **Granite's repair rates as planned are not valid,** because it wrote calls inside ordinary text. Both readings are reported.

**Older episodes agree.** In stored runs of the base and SFT models, the "last different call that ran" was the right first call in 42% (28 of 66) and 27% (7 of 26) of cases (`results/P2_001_stored_traces.json`).

## Answers to the plan's questions

| Question | Answer (Qwen) |
|---|---|
| Which failures give useful examples? | Wrong tool: 21 of 31 labels right. Wrong arguments: 30 of 60. Calls when none was needed: 0 of 9 |
| How often does self-correction succeed? | 5.8% to 14.7% per attempt; 31.5% if the best of four could be known |
| How often does the agent wrongly believe it succeeded? | 39% of the B3 corrections it approved; 51% for a plain retry |
| Does verification improve quality? | Yes, but not enough with one check |
| Does excluding failed tools help? | Slightly after silent failures; harmful after false alarms |
| Is the data diverse enough? | No: right labels from 17 templates, 2 tool lists, no "no tool" example |
| Is self-correction better than asking the larger model? | No. The 7B model is right on 160 of the 346 failed requests; the best of four corrections on 109 |

## Reused and new

- **Reused:** in-house environment and validators, BFCL simulators, tool-call parser, base models, stored episodes of earlier models, grouped bootstrap, artifact check. API-Bank's official code was downloaded.
- **New:** one interface for three executable sources, local batched inference, recovery arms, checker, dataset builder with audit, schemas, 17 tests, and the offline protocol.

## Deviations from the plan

Four amendments are dated in the [analysis plan](P2_001_analysis_plan.md). The B3 prompt was redesigned after a smoke test; three labels were corrected before recovery; the exploratory checks and the second agent were added later. The value check and the lenient reading are post hoc. The SFT and GRPO models were not run, because they are only on the GPU node; their stored episodes were analysed instead.

## Recommended next step

Repeat the double check on a few thousand new requests with many more tool lists, using an agent and a checker from different families, and compare it with simply using the larger model's own answers. If precision falls below 80%, stop this line.

**Details:** [results](P2_001_pilot_results.md), [data audit](P2_001_data_quality_audit.md), [novelty](P2_001_novelty_assessment.md), [benchmarks](P2_001_benchmark_report.md), [offline protocol](P2_001_offline_training_protocol.md).
