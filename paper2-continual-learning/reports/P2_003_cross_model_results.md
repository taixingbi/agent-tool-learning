# P2-003: does evidence help another agent?

2027-01-01. Numbers: [results file](../results/P2_003_recovery_qwen7b-4bit.json).

**INCONCLUSIVE.** A 7B agent gains 12.5 points from evidence, the same sign as the 1.5B agent and a larger estimate, but on 48 failures from 10 templates.

| Agent | R1 | R4 | R4 − R1 [97.5% CI] | Decision |
|---|---|---|---|---|
| Qwen2.5-1.5B, 214 failures, 2 samples | 8.4% | 12.6% | +4.2 [−0.3, 9.3] | NO-GO |
| Qwen2.5-7B (4-bit), 48 failures, 1 sample | 1 / 48 = 2.1% | 7 / 48 = 14.6% | **+12.5 [0.0, 35.3]** | INCONCLUSIVE |

R1 was run on all 67 failures and recovered 1 (1.5%). The comparison uses the 48 that have both arms.

| 7B, R4 − R1 by category | Points [95% CI] |
|---|---|
| Change or add a value | +14.3 [1.7, 34.4] |
| Silent | +12.8 [−3.6, 34.2] |
| After an error (9 cases) | +11.1 [0.0, 23.1] |
| Drop (6 cases) | 0 |

- **What this allows:** the NO-GO for the 1.5B agent must not be extended to larger agents.
- **What it does not allow:** a claim that evidence works for 7B, or that the gain grows with size. The 7B agent saw only S1 requests and mostly other failures than the 1.5B agent.
- The diagnosis was slightly worse for 7B: at least one wrong parameter named in 83.6%, all in 74.6%.

## Not run

- **Granite 3.1 2B**, the only agent from another family. There is no cross-family evidence.
- The 7B agent's second samples, 19 of its 67 first R4 samples, and R3. The missing 19 were cut by time, not chosen by result, but they are not a random sample.
