# P2-004: parameter repair

Population: Qwen 7B's 168 first attempts with the right tool and wrong parameters (41 in S2, 127 in S3, 20 templates; 104 raised no error). They were chosen with the hidden label. One retry per arm. Intervals resample templates.

## Registered comparisons

| | Gain, points [98.3% CI] | Requests, templates | Decision |
|---|---|---|---|
| P1: evidence (R4) − failed call only (R1), Qwen 7B | **+21.1 [7.1, 44.7]** | 128, 16 | **GO** |
| P2: true parameters + evidence (R6) − R1, Qwen 7B | **+29.8 [13.2, 58.0]** | 151, 18 | **GO** |
| P3: R6 − R1, Mistral on the same failures | **+29.3 [2.3, 53.8]** | 41, 12 | **GO** |

R4 names parameters by comparing with Mistral's own answer. R4 never shows a value from Mistral. R6 uses the hidden label, so it is a control, not a method.

## Level of repair

| Arm | Qwen 7B | Mistral 24B |
|---|---|---|
| R1: failed call and result | 6 of 151 (4.0%) | 21 of 41 (51.2%) |
| R4: suspected parameters and evidence | 32 of 128 (25.0%) | not run |
| R6: truly wrong parameters and evidence | 51 of 151 (33.8%) | 33 of 41 (80.5%) |
| R7: full right call | 116 of 151 (76.8%) | not run |

Without evidence, Qwen 7B repeats the same call in 88 of 151 retries. With R4 it repeats 33 of 128.

## What limits Qwen 7B

- **Not the choice of parameters to name.** Perfect naming adds 4.7 points [0.0, 11.1] to R4. The hints already name a wrong parameter in 93.1% of cases and all of them in 82.8%.
- **Task or format, by the registered rule.** Given the full right call, Qwen 7B still fails 35 times: 22 dates, 11 email filters, 2 others. None of the 35 copied the given arguments exactly.
- **The kind of parameter matters most:**

| Kind | R1 | R4 | R6 | R7 |
|---|---|---|---|---|
| Aggregation and date range | 4 of 42 | 22 of 33 | 33 of 42 | 42 of 42 |
| Metric windows | 0 of 8 | 3 of 8 | 5 of 8 | 8 of 8 |
| Unit conversion | 0 of 4 | not run | 4 of 4 | 4 of 4 |
| Email filters | 2 of 54 | 7 of 49 | 7 of 54 | 41 of 54 |
| Dates and times | 0 of 43 | **0 of 38** | 2 of 43 | 21 of 43 |

Evidence works when the answer can be read from the request, such as "count" instead of "sum". It does not work when the agent must calculate a date. This table is exploratory.

## Checks added after the results

1. **Few kinds of task.** The 128 requests cover 6 families. Resampling families gives +21.1 [5.4, 46.6] (95%). Leaving out the most helpful family (counting expenses) still gives +13.5.
2. **Empty fields.** Qwen 7B often fills unused optional fields with `null` or an empty string, which the tool rejects. Removing them needs no model:

| Rule applied to | Right before | Right after | Broken |
|---|---|---|---|
| First attempts, S2 (271) | 192 | 194 | 0 |
| First attempts, S3, hard families (272) | 135 | 154 | 0 |
| The 168 parameter failures | 0 | 21 | 0 |
| R1 retries (151) | 6 | 25 | 0 |
| R4 retries (128) | 32 | 40 | 0 |

   With the rule applied to both arms, the gain of R4 over R1 is **+16.4 [3.6, 38.5]**, and of R6 over R1 +21.9 [5.9, 48.7] (98.3%). Part of the original gain was formatting; most was not. The rule was written after reading failures from these sets, so it needs a test on new requests.

3. **The strong baseline.** On the 128 requests with an R4 retry, Mistral's first answer was right **107** times and Qwen 7B's repair **32** times: 58.6 points [40.9, 71.1] in favour of using Mistral's answer. R4 needs that answer to build its hint. So R4 costs more and repairs less than using the answer directly.

## Predictions

| Registered prediction | Outcome |
|---|---|
| P1 positive but below 10 points, or unclear | **Wrong**: +21.1 |
| P2 at least 10 points | **Right**: +29.8 |
| Mistral gains more from R6 than Qwen 7B | Not established |
| R7 at least 80% for both | **Wrong** for Qwen 7B (76.8%); not run for Mistral |

## Limits

- One retry per arm; no second samples. R0, R2, R3 and R5 were not run, so the effect of evidence over names alone (R4 − R3) is unknown.
- Time ran out on S2 (24 of 41 failures retried) and on Mistral's S3 answers (104 of 127). Work went through the tool lists in order, so the missing requests are not a random sample.
- S3 contains only families where failures were expected. Repair rates do not apply to an ordinary mix of requests.
