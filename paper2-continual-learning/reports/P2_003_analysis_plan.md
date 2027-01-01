# P2-003 analysis plan (written before any P2-003 model output)

2027-01-01. Known at this point: all P2-001 and P2-002 results, including P2-002's R0- and R1-type retries and Mistral's answers on its 468 requests.

## Question

Can an agent repair its own wrong parameters when it is told **which** parameter is wrong and shown evidence, but never the right value?

## Data

| Set | Requests | Role |
|---|---|---|
| S1 | P2-002's 468 requests and their stored first attempts | First test. Its R0 and R1 retries are reused from P2-002 (H0 and H2: same prompts, settings and seeds) |
| S2 | 352 new requests, 21 candidate lists (`results/P2_003_items_manifest.json`) | Repeat on new requests; prospective test of detection and verification |

S2 uses the same templates as S1 with new values. Every exact earlier request was removed. P2-001's data served to check the code only.

## Direction A: retries

Agent: Qwen2.5-1.5B. Every arm: temperature 0.7, two samples, seeds 101 and 102, same tools, state restored before each call.

| Arm | Added to the request |
|---|---|
| R0 | nothing |
| R1 | the previous call and its result or error |
| R2 | R1 + failure type + general advice |
| R3 | R2 + **names** of the suspected parameters |
| R4 | R3 + **evidence** for each: the agent's own value, the public definition, the matching words of the request |
| R3o, R4o | as R3, R4, with the truly wrong parameters (**oracle localisation**) |
| R5 | the full correct call (**oracle upper bound**) |

**Practical localisation** uses run-time information only: parameters named in the error message, and parameters whose value differs between the agent's call and Mistral's own call. Mistral's values never enter a hint; a test and an audit check this. **Oracle localisation:** a parameter is wrong if the call still fails when all others are set to the reference.

**Population:** every first attempt with the right tool and wrong parameters, whatever the practical diagnosis says about it.

**Primary comparisons:** R3 − R1 and R4 − R1, S1 and S2 pooled, recovery averaged over two samples, template-clustered bootstrap. Two comparisons, so 97.5% intervals.

| Decision | Rule |
|---|---|
| GO | gain of at least 10 points and interval above 0 |
| NO-GO | upper end of the interval below 10 |
| CONDITIONAL GO | interval above 0, gain below 10 |
| INCONCLUSIVE | anything else |

**Secondary:** R3 − R2 (does naming help beyond advice?), R4 − R3, oracle minus practical, S1 and S2 alone, error against silent, and by kind of repair:

- *drop*: every wrong parameter should be left out. Here naming the parameter almost gives the answer.
- *change or add*: at least one wrong parameter needs a value the agent must produce. **This is the harder and more relevant test.**

Also reported: unchanged calls, changes that break a parameter that was right, tool switches, wrong "no call".

**Predictions:** (1) R3 and R4 beat R1 by at least 10 points. (2) R4 beats R3. (3) The gain is smaller for *change or add* than for *drop*. (4) Oracle localisation adds less than 10 points to practical localisation.

## Direction B: detection and verification on S2, rules fixed in advance

- **Alarm:** the call failed, or Mistral's own answer differs. Prediction from S1: at least 85% of failures caught. Compared with errors only.
- **V3:** Mistral approves the correction, and its own answer matches. Prediction: at least 80% precision.
- **New risk:** R3 and R4 hints come from Mistral's answer, so a match is no longer fully independent evidence. Precision is therefore reported per arm.
- **Yield:** genuine verified repairs per 100 requests: alarm raised, first attempt wrong, correction accepted and right.
- Mistral stops writing after 12 tokens if it has not started a call. In 641 stored answers this would change 2.

## Direction C: other agents, on S1

Qwen2.5-7B (67 parameter failures, first attempts stored) and Granite 3.1 2B (new first attempts), arms R1, R3, R4. Granite's calls inside prose are read leniently. The question is whether R4 − R1 has the same sign. 7B shares its family with the agent; Granite does not.

## Direction D: using experience, exploratory

Verified repairs from S1 (alarm raised, call changed, V3 accepts; no hidden label used) are stored. On S2 first attempts, greedy:

- E0 no experience; E1 the most similar repair for a tool in the list; E2 short rules derived from repairs by a fixed procedure, each supported by at least 3 repairs.
- Measures: first-attempt accuracy; harm (right without, wrong with). If fewer than 20 repairs exist, not run. Requests never repeat, but templates overlap, so a gain would show transfer within templates only.

## Limits set in advance

No training, no paid service. No human feedback: reviewer numbers are an oracle simulation. The GPU is shared with another project; Mistral has one 40-minute window. If it is too short: S2 answers first, then V3 checks. Time per call is not reported as a result, because the GPU is shared.
