# Paper 2 roadmap

| Stage | Question | Status |
|---|---|---|
| 1a. Collect data automatically (P2-001) | Are verified self-corrections right often enough to train on? | **Done: with one check, about half are right** |
| 1b. Better retry and verification (P2-002) | Does seeing the failure help? Can accepted corrections be trusted? | **Done: verification works (45 of 47 right); repair does not. [Report](reports/P2_002_final_report.md)** |
| 1c. Repair of parameters (P2-003) | Can the agent fix a value when told which one is wrong? | **Next, proposed** |
| 2. Train offline | Does such data raise first-attempt accuracy on new requests? | **Do not start yet**. [Protocol](reports/P2_001_offline_training_protocol.md) ready |
| 3. Learn online | Can it be repeated without forgetting? | Not started; depends on Stage 2 |

## P2-003, proposed

1. Repeat detection and verification by the larger model's own answer on new requests, as rules fixed in advance.
2. On parameter failures, compare: result shown; result plus a pointer to the wrong value; full corrected call as the upper bound.
3. Two agents. Two people judge 50 stored corrections.

**Stop rule:** if the pointer does not raise parameter recovery by at least 10 points, stop self-correction for small agents.

## Before Stage 2

| Condition | State after P2-002 |
|---|---|
| Label precision of at least 80% on new requests | Met in the new data: 28 of 29, interval 87% to 100% |
| At least 500 right labels from at least 30 templates | **Not met:** 28 labels from 15 templates; about 8,000 requests needed at 6 per 100 |
| A check for answers without a call | **Not met** |
| At least 600 held-out requests, hashed before training | Not started |
| Human check of about 100 accepted labels | Page ready; no reviewer yet |

## Questions for the author

1. Is distillation from a larger model acceptable for Paper 2, or must the data come from the agent's own recovery?
2. Who can review 50 to 100 stored corrections?
