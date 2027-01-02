# P2-004: detection and verification

Numbers: [`P2_004_verification.json`](../results/P2_004_verification.json).

## Finding failures

Only S2 (271 requests) has answers from both models for every request. In S3 Mistral answered only known failures, so detection cannot be measured there.

| Alarm for Qwen 7B on S2 | Precision | Failures caught | Silent failures caught | False alarms on right calls |
|---|---|---|---|---|
| The call raised an error | 65.7% | 29.1% | 0 of 56 | 6.2% |
| Error, or Mistral's answer differs | 57.5% [40.9, 73.2] | **92.4% [82.6, 98.9]** (73 of 79) | 50 of 56 (89.3%) | 28.1% [17.0, 39.6] |

The prediction was at least 85%, so it holds. In P2-003 the same rule caught 96.0% of the 1.5B agent's failures. It now holds for two agents of one family, with Mistral as the second model.

With the roles reversed, Qwen 7B's answer catches 87.8% of Mistral's failures (43 of 49), at 37.8% false alarms.

## Accepting corrections

**The registered rule (V3: Mistral approves and its own answer matches) was not run.** Its decision is INCONCLUSIVE. Cheaper rules, on the 127 R4 retries of **known parameter failures** that raised an alarm:

| Rule | Accepted | Right | Share of retries accepted |
|---|---|---|---|
| The call runs | 83 | 32 (38.6%) | 65.4% |
| It runs and its values appear in the request | 30 | 11 (36.7%) | 23.6% |
| It runs and equals Mistral's answer | 25 | **25 (100%, exact 95% CI 86.3 to 100)** | 19.7% |

- **"It ran" is not verification.** More than half of the accepted calls are wrong.
- Matching looks precise, but these are failures chosen with the label. A real detector also passes on false alarms, where the first call was right. Precision there was not measured.
- The evidence and the check come from the same Mistral answer, so they are not independent.
- One more failure raised no alarm, because both models made the same mistake (they read a period as the last month; the reference wants February). Agreement cannot see shared mistakes.

## Yield

Genuine verified repairs per 100 requests **cannot be stated**. That needs retries of every alarmed S2 request (127); only 24, all known failures, were retried. P2-003's 4.8 per 100 was for the 1.5B agent.

## Cost

An R4 retry uses about 2,920 tokens and R1 about 2,780, plus Mistral's own answer. Mistral took about 8 to 14 seconds per request and Qwen 7B about 2 to 2.6. The times depend on the length of the tool list and on batching.
