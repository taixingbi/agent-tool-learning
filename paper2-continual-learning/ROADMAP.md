# Paper 2 roadmap

| Stage | Question | Status |
|---|---|---|
| 1a. Collect data automatically (P2-001) | Are verified self-corrections right often enough to train on? | **Done: with one check, about half are right** |
| 1b. Better retry and verification (P2-002) | Does seeing the failure help? Can accepted corrections be trusted? | **Done: verification works (45 of 47 right); repair does not. [Report](reports/P2_002_final_report.md)** |
| 1c. Repair of parameters (P2-003) | Can the agent fix a value when told which one is wrong? | **Done: not the 1.5B agent (+4.2 points, target 10); 7B inconclusive. [Report](reports/P2_003_final_report.md)** |
| 1d. Repair by stronger agents (P2-004) | Is the limit the agent's size or the hints? | **Done: evidence adds 21.1 points for 7B, but a stronger model's own answer is far better. [Report](reports/P2_004_final_report.md)** |
| 1e. Evidence without a stronger model (P2-005) | Can the agent repair its calls when no better model has already answered? | **Next, proposed** |
| 2. Train offline | Does such data raise first-attempt accuracy on new requests? | **Do not start yet**. [Protocol](reports/P2_001_offline_training_protocol.md) ready |
| 3. Learn online | Can it be repeated without forgetting? | Not started; depends on Stage 2 |

## P2-005, proposed

1. Build evidence from tool definitions, the request, error messages and two answers of the 7B agent itself. Compare with R1 and with "use the stronger model's answer".
2. Test two fixes outside the model on new requests: removing empty optional fields, and a calendar helper for dates.
3. Run the registered V3 check on every alarmed request, and report the yield.
4. If at least 20 verified repairs from 8 templates result, run the reuse experiment on S4 (ready).

**Stop rule:** if evidence without a stronger model adds less than 10 points for the 7B agent, stop self-correction as a source of training data.

**Needed:** several hours of GPU time without interruption.

## Before Stage 2

| Condition | State after P2-004 |
|---|---|
| Label precision of at least 80% on new requests | Met in the new data: 28 of 29 in P2-002. In P2-003, matching alone: 15 of 15; the full rule was not run on new requests. P2-004: 25 of 25 by matching alone, on known failures only |
| At least 500 right labels from at least 30 templates | **Not met:** P2-003 adds 13 genuine repairs from 271 new requests; 500 need about 10,000 requests |
| A check for answers without a call | **Not met** |
| At least 600 held-out requests, hashed before training | Not started |
| Human check of about 100 accepted labels | Blind packet of 80 cases ready; no reviewer yet |

## Questions for the author

1. Is distillation from a larger model acceptable for Paper 2, or must the data come from the agent's own recovery?
2. Who can review 50 to 100 stored corrections?
