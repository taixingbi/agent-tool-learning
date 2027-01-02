# Paper 2 roadmap

| Stage | Question | Status |
|---|---|---|
| 1a. Collect data automatically (P2-001) | Are verified self-corrections right often enough to train on? | **Done: with one check, about half are right** |
| 1b. Better retry and verification (P2-002) | Does seeing the failure help? Can accepted corrections be trusted? | **Done: verification works (45 of 47 right); repair does not. [Report](reports/P2_002_final_report.md)** |
| 1c. Repair of parameters (P2-003) | Can the agent fix a value when told which one is wrong? | **Done: not the 1.5B agent (+4.2 points, target 10); 7B inconclusive. [Report](reports/P2_003_final_report.md)** |
| 1d. Repair by stronger agents (P2-004) | Is the limit the agent's size or the hints? | **Next, proposed** |
| 2. Train offline | Does such data raise first-attempt accuracy on new requests? | **Do not start yet**. [Protocol](reports/P2_001_offline_training_protocol.md) ready |
| 3. Learn online | Can it be repeated without forgetting? | Not started; depends on Stage 2 |

## P2-004, proposed

1. Repeat R1 against R4 with agents of at least 7B from two model families, on at least 150 parameter failures from 35 templates each.
2. Add the oracle arms (true wrong parameter; full right call) to separate wrong hints from weak repair.
3. Finish the registered V3 check on new requests.
4. Only if step 1 succeeds: test reuse of stored repairs on templates never seen before.

**Stop rule:** if evidence does not add 10 points for any agent, stop self-correction as a source of training data.

## Before Stage 2

| Condition | State after P2-003 |
|---|---|
| Label precision of at least 80% on new requests | Met in the new data: 28 of 29 in P2-002. In P2-003, matching alone: 15 of 15; the full rule was not run on new requests |
| At least 500 right labels from at least 30 templates | **Not met:** P2-003 adds 13 genuine repairs from 271 new requests; 500 need about 10,000 requests |
| A check for answers without a call | **Not met** |
| At least 600 held-out requests, hashed before training | Not started |
| Human check of about 100 accepted labels | Blind packet of 80 cases ready; no reviewer yet |

## Questions for the author

1. Is distillation from a larger model acceptable for Paper 2, or must the data come from the agent's own recovery?
2. Who can review 50 to 100 stored corrections?
