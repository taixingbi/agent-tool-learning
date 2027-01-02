# P2-003: can the agent repair its own wrong parameters?

2027-01-01. Rules were fixed in the [analysis plan](P2_003_analysis_plan.md) before any output. Numbers: [results file](../results/P2_003_recovery_qwen1.5b.json).

**Answer: rarely, for a 1.5B agent.** Evidence about its error raises recovery from 8.4% to 12.6%. The target was 10 points; the gain is 4.2.

## Test

Qwen2.5-1.5B made 214 first calls with the right tool and wrong parameters, on 35 request templates (134 in the earlier set S1, 80 in the new set S2). It retried each one twice per arm.

| Arm | What the agent sees besides the request |
|---|---|
| R0 | nothing |
| R1 | its previous call and the result or error |
| R3 | R1, the failure type, general advice, and the **names** of the suspected parameters |
| R4 | R3 and **evidence** for each: its own value, the public definition, the matching words of the request |

Suspected parameters are those named in the error message and those where the call differs from Mistral 24B's own call. The agent never sees Mistral's values or the right answer (leak audit: 0 cases).

## Main result

| Arm | Recovered | Rate [95% CI] |
|---|---|---|
| R0 (S1 only) | 28 / 268 | 10.4% |
| R1 | 36 / 428 | 8.4% [4.2, 13.9] |
| R3 | 46 / 428 | 10.7% [7.0, 15.1] |
| R4 | 54 / 428 | 12.6% [7.6, 18.9] |

| Registered comparison | Gain, points [97.5% CI] | Decision |
|---|---|---|
| R3 − R1 | +2.3 [−2.3, 7.3] | **NO-GO** |
| R4 − R1 | +4.2 [−0.3, 9.3] | **NO-GO** |

Both upper ends are below 10, so a 10-point gain is ruled out for this agent and these requests. The two sets agree: R4 − R1 is +4.9 in S1 and +3.1 in S2.

## By failure category

Secondary; not corrected for multiple comparisons.

| Category | Retries per arm | R1 | R3 | R4 | R3 − R1 [95% CI] | R4 − R1 [95% CI] |
|---|---|---|---|---|---|---|
| The call failed with an error | 232 | 13.8% | 14.2% | 14.7% | +0.4 | +0.9 [−4.4, 5.5] |
| The call ran (silent) | 196 | 2.0% | 6.6% | 10.2% | +4.6 [0, 10.9] | **+8.2 [2.8, 14.7]** |
| *Drop*: wrong parameters should be left out | 78 | 10.3% | 29.5% | 12.8% | **+19.2 [8.8, 34.5]** | +2.6 |
| *Change or add*: a value is needed | 350 | 8.0% | 6.6% | 12.6% | −1.4 [−4.8, 1.4] | **+4.6 [0.3, 9.7]** |

- **Names help the agent delete; evidence helps it find a value.** Naming a parameter mostly leads to leaving it out. Evidence makes deletion less likely (R4 − R3 on *drop*: −16.7 [−27.8, −7.7]) and a new value more likely (+6.0 [2.1, 11.0]).
- **Evidence helps most when there was no error.** An error message already says much of the same.

## Why most retries fail

| | R1 | R3 | R4 |
|---|---|---|---|
| Same call again | 271 (63%) | 215 (50%) | 206 (48%) |
| Parameters changed | 157 | 210 | 209 |
| … and now right | 36 (23%) | 46 (22%) | 54 (26%) |
| … but a right parameter was changed too | 51 | 52 | 61 |

Hints make the agent change its call more often. They do not make a change much more likely to be right.

**The diagnosis is not the main limit.** It named at least one truly wrong parameter in 195 of 214 cases (91.1%), all of them in 177 (82.7%), and exactly the right set in 129 (60.3%). The error message alone did so for at least one in 54.2%. The oracle arms that would measure how much is lost to wrong hints were not run.

## Limits

- One small agent, 35 templates, one family of generated tools. This does not show that self-correction fails in general.
- The 214 failures were selected with the hidden label, as planned. In use, the agent would also retry other failures and some right calls; see the [verification results](P2_003_verification_results.md).
- Not run: R2 (advice without names), the oracle arms R3o, R4o and R5, and R0 on S2. So the effect of naming cannot be separated from that of advice.
- Some S2 retries ran on the CPU. In a check, 7 of 8 calls were identical to the GPU's.
