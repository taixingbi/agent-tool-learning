# P2-003: detecting failures and verifying corrections on new requests

2027-01-01. Agent: Qwen2.5-1.5B. Checker: Mistral Small 3.2 24B. Numbers: [results file](../results/P2_003_verification_qwen1.5b.json).

**Detection holds on new requests. The simple matching rule was right 15 of 15 times, but the full registered rule was not tested on them.**

## Detection (rule fixed in advance)

An alarm is raised if the call failed or Mistral's own answer differs. The new set has 271 requests; 151 first attempts were wrong, 69 of them without an error.

| Rule | Failures caught | Silent failures caught | Alarms that were right | False alarms on right calls |
|---|---|---|---|---|
| Error only | 82 / 151 = 54.3% | 0 / 69 | 82 / 92 = 89.1% | 10 / 120 = 8.3% |
| **Error, or Mistral differs** | **145 / 151 = 96.0% [92.1, 99.3]** | **63 / 69 = 91.3% [83.1, 98.4]** | 145 / 182 = 79.7% [70.1, 88.7] | 37 / 120 = 30.8% [17.9, 45.0] |

The prediction was at least 85% caught. P2-002 gave 93.8% and 87.5% (silent), where the rule was found after looking. **Cost:** nearly a third of right calls are questioned too.

## Verification

All 182 alarmed requests were retried with evidence (R4), two samples each. No hidden label was used to choose them.

| Accept a correction if … | Accepted and right | Right corrected calls it accepts (both samples) |
|---|---|---|
| it runs without an error | 39 / 116 = 33.6% [22.2, 45.9] | 62 / 62 |
| **it equals Mistral's own answer** | **15 / 15** | 17 / 62 = 27.4% |

- Precision counts one correction per request. Right answers without a call cannot be accepted by either rule.
- With 15 cases, the exact 95% interval is 78% to 100%. **15 of 15 does not prove more than 80%.**
- **Not finished:** the registered rule V3 also needs Mistral's approval. That was not run on the new set, because Mistral's GPU window ended before these corrections existed. V3 can only accept a subset of the matching corrections.
- On S1, V3 accepted 16/16 (R1), 17/17 (R3) and 22/22 (R4) right corrections. R3 and R4 were run there only on failures chosen with the hidden label, so these two are optimistic.
- **Not fully independent:** R3 and R4 hints come from comparing with Mistral. A correction pushed towards Mistral's view matches more easily. R1 has no such hint and was right 4 of 4 times on S2 (parameter failures only).

## Does retrying cause harm?

| First attempt | Retries | Right after retry |
|---|---|---|
| Wrong parameters | 160 | 20 (12.5%) |
| Wrong in another way | 130 | 9 (6.9%) |
| **Right (false alarm)** | 74 | **57 (77.0%)** |

Nearly a quarter of retries after a false alarm break a right call. The verification step is therefore necessary: without it, these 364 retries would lose 17 right answers and gain 29.

## Genuine self-correction data

| | Accepted genuine repairs | Per 100 requests |
|---|---|---|
| P2-002, V3 | 20 of 468 requests | 4.3 |
| P2-003 S2, R4, match only | 13 of 271 requests, 11 templates | 4.8 |

*Genuine* means: an alarm was raised, the first attempt was wrong, and the accepted correction is right. Eleven of the 13 repair parameters. The yield has not clearly improved. At this rate, 500 repairs need about 10,000 requests.

## Human review

A blind packet of 80 cases is ready, 16 from each of five groups ([summary](../results/P2_003_review_packet.json)). **No person has reviewed any case.** The page is kept locally and not committed.
