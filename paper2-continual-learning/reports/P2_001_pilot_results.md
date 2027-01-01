# P2-001 pilot results: how often are verified self-corrections right?

**Main finding.** For a 1.5B agent, a self-corrected first action that passed the automatic check was right about half the time: 52% over all natural sources (65 of 125) and 49% in the only source meant for training (51 of 104). This is far below the 80% that our plan set as the minimum for training. One stricter rule did better for a second agent (88% to 94%), but on at most 31 labels (section 9b).

All numbers come from `results/P2_001_qwen1.5b.json`. Brackets are 95% bootstrap intervals that resample templates, scenarios or dialogues. The rules were fixed in the [analysis plan](P2_001_analysis_plan.md) before scoring.

## 1. Setup

- **Agent:** Qwen2.5-1.5B-Instruct. **Independent check:** Qwen2.5-7B-Instruct (4-bit), a larger model from the same family. Both ran locally.
- **Requests:** 911 natural ones (471 in-house, 240 BFCL, 200 API-Bank), plus 25 in-house requests with a scripted outage, reported apart.
- **Right** means the first action has the same outcome as the hidden reference. No model saw the reference.
- **Flagged** means the call returned an error or the 7B check rejected it. This is what a running system could know.

## 2. First attempts and failure detection

| | All natural | In-house | BFCL | API-Bank |
|---|---|---|---|---|
| First attempt right | 62.0% [54.7, 69.2] | 49.9% | 69.6% | 81.5% |
| Wrong first attempts | 346 | 236 | 73 | 37 |
| ... with no error message | 53.8% | 47.5% | 72.6% | 56.8% |

Most wrong first attempts used the right tool with wrong arguments (191 of 346). Others chose a wrong tool (79), called a tool when none was needed (37), made no call when one was needed (35), or were unreadable (4).

| Detector | Precision | Recall | False alarms on right calls |
|---|---|---|---|
| Error message only | 82.5% | 46.2% | 6.0% |
| Error or the agent's own check | 61.8% | 77.7% | 29.4% |
| **Error or the 7B check (used here)** | **75.3%** | **72.3%** | **14.5%** |
| Error or a different answer from the 7B model | 72.5% | 88.4% | 20.5% |

## 3. Repair

Share of wrong first attempts that one new attempt repaired:

| Arm | All wrong | After an error | No error |
|---|---|---|---|
| B1 same prompt again, sampled | 5.8% (20/346) | 8.1% | 3.8% |
| B2 failed tool removed | 9.0% (28/311) | 6.2% | 11.9% |
| B3n told what failed | 11.0% (38/346) | 13.1% | 9.1% |
| B3 told what failed, after a diagnosis | **14.7%** (51/346) [8.8, 21.2] | 19.4% | 10.8% |
| Any of the four (best case, needs the reference) | 31.5% (109/346) | | |

- **The agent mostly repeats itself.** With the failure shown, it made the identical call again in 73% of B3n attempts.
- **Diagnosis added little.** B3 minus B3n is +3.8 points [-1.9, 9.5]. It named "wrong tool" once in the 453 recovered items, although wrong tool was the second most common failure.
- **Removing the failed tool has a cost.** When the first call was in fact right (a false alarm), B2 kept a right answer in only 27% of cases; B3n kept it in 90%.

## 4. Are accepted corrections right?

Precision of corrections on flagged requests, by acceptance rule:

| Rule (none uses a reference) | B3 alone | B4, first accepted of four | B4, in-house only |
|---|---|---|---|
| Ran without an error | 51.4% (56/109) | 34.4% (90/262) | 24.9% (43/173) |
| Agent approves its own work | 60.7% (34/56) | 55.7% (73/131) | 52.2% (36/69) |
| **7B check** | **71.4% (35/49)** | **52.0% (65/125)** [37.0, 67.6] | **49.0% (51/104)** [30.9, 67.4] |
| 7B model makes an equivalent call | 73.0% (27/37) | 65.5% (55/84) | 36.8% (14/38) |
| Both | 73.3% (11/15) | 64.9% (24/37) | 52.0% (13/25) |

- **Primary comparison:** on B3, the 7B check is 20.1 points more precise than "ran without an error" [4.7, 35.7]. Verification helps, but not enough.
- **More tries lower the precision.** B4 offers the checker up to four candidates, so it gets more chances to accept a wrong one: 52% against 71% for B3 alone. B4 does give more right labels (65 against 35).
- **A stricter threshold does not help.** Over all four arms, precision is 50% at a threshold of 0.5 and 52% at 0.99. Of the 53 accepted wrong in-house labels, 44 had a score of at least 0.95.
- **"Agree" can mislead.** Many of its accepted labels repeat a first call that was already right (32 of 84), so they teach nothing new. Counting only real repairs, its precision is 29.8%.
- **The agent misjudges itself.** Of the B3 corrections that it approved, 39% were wrong (22 of 56); for B1, 51%.

**Typical accepted errors:** the sum instead of the count; a three-hour meeting when two hours were asked for; an invented incident status; a booking made when the user gave no time.

**Are these label faults?** We read up to two accepted wrong labels per in-house template. Two arithmetic calls were valid partial steps, and one template (answer without a lookup) is a preference. Changing both in the corrections' favour gives 52% (53 of 102).

## 5. Compared with asking the larger model directly

| | Right |
|---|---|
| 7B model answers the 346 requests that the agent got wrong | 160 |
| Any of the four self-corrections (best case) | 109 |
| 7B labels on flagged requests (its call ran) | 63.6% (131/206) |
| B4 labels on flagged requests | 52.0% (65/125) |

If a 7B model is available to check, its own answer gives twice as many right labels, at higher precision. Self-correction was right where the 7B model was wrong in 44 cases, but no rule tested here could pick those out reliably.

## 6. Cost

| | Seconds per request | Tokens per request |
|---|---|---|
| First attempt | 1.9 | 3,097 |
| B4 recovery, per flagged request (3.3 attempts) | 7.9 more | 14,179 more |

Times are shares of batched local runs and exclude the 7B check.

## 7. Scripted outages (reported apart)

In 19 of 25 outage requests the first call was right and only the service failed. Accepting "ran without an error" would have marked that right call as the rejected action in 17 of them, and in 7 the replacement was a different call. The dataset builder blocks such pairs.

## 8. Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | "Ran without an error" is below 60% precise | Held: 51.4% (B3), 34.4% (B4) |
| 2 | The 7B check is at least 10 points better | Held as an estimate: +20.1; the interval starts at 4.7 |
| 3 | No arm repairs more than 35% | Held: highest 14.7% |
| 4 | B3 beats B1 after errors but not after silent failures | Unclear: +11.2 [0.0, 23.5] and +7.0 [-0.5, 15.7] |
| 5 | Removing the tool is worse than a plain retry | Not supported: +3.2 [-2.4, 9.5] |
| 6 | Over 60% of failures are silent | Not supported: 53.8% [41.5, 65.6] |
| 7 | Direct 7B labels give more right labels | Held: 131 against 65 |

## 9. Attempts to do better (exploratory)

**Checking that argument values appear in the request (post hoc, no new inference).** Many accepted errors used invented values, so we added a rule check. B4 precision stayed about the same: 53.2% (33 of 62) against 52.0%. On B3 alone it reached 82.4%, but on only 17 labels [60.0, 100.0], from a rule written after the errors had been read. It is a lead to test on new data, not a result.

**Four more samples per failure (X1).** At least one of four sampled corrections was right for 22.0% of flagged wrong first attempts (55 of 250). Taking the first one that the 7B check accepts gives 46 right labels at 48.9% precision (46 of 94). Agreement between samples does not help: a call made by at least two of four samples was right in 42.1% of cases. More sampling gives more labels, not better ones.

**A larger agent correcting its own errors (X2).** The 7B model retried its own first calls that had failed with an error. Told what failed, it repaired 16.7% (13 of 78) of the wrong ones. Of its retries that ran without an error, 28.9% were right (13 of 45). So weak self-correction is not only a problem of the 1.5B model.

## 9b. Second agent: Granite 3.1 2B, in-house requests only

Here the checker comes from a different family than the agent. The analysis is in `results/P2_001_granite2b.json`.

**A scoring problem, found after the run.** When told about a failure, Granite usually wrote its corrected call as JSON inside ordinary text (271 of 308 B3n replies). A runtime does not execute that. Scored strictly, these replies count as "no call", and where no tool was needed they were wrongly counted as right. **The strict B3 and B3n repair rates for Granite (about 18%) are therefore not valid.** We added a post hoc "lenient" reading that treats such JSON as the call (`results/P2_001_granite2b-lenient.json`). Qwen is not affected: it did this once, and that call was scored wrong.

| Granite, in-house | Strict (as planned) | Lenient (post hoc) |
|---|---|---|
| First attempt right | 45.4% (214/471) | same |
| Repair by B3 | not valid | 22.6% (58/257) |
| B4, ran without an error | 21.7% (28/129) | 35.9% (55/153) |
| B4, 7B check | 32.0% (24/75) | 54.2% (52/96) |
| B4, 7B model makes an equivalent call | 76.2% (16/21) | 78.9% (30/38) |
| **B4, both** | **88.2% (15/17)** [63.6, 100.0] | **93.5% (29/31)** [82.3, 100.0] |

- **The 7B check alone is again too weak** (32% or 54%), so prediction (a) held.
- **Requiring both gives clean labels, but few:** 3 to 6 right labels per 100 requests, from 8 to 14 templates.
- **The same double rule gave only 52% for Qwen** (13 of 25). Ten of its 12 wrong labels are one email-search family in which both Qwen models made an equivalent mistake. A checker from another family may be what makes the difference. With one agent of each kind, this is a hypothesis.
- **Limit of the double rule:** an accepted label is, by definition, a call that the 7B model also made. It selects good labels from the larger model; it does not produce knowledge that model lacks.
- Predictions (b) and (c): strict B3 has too few executed calls to test (b); leniently the check is 11.6 points better than "ran without an error" [4.1, 24.0]. No arm repaired more than 35%.

## 10. Limits

- Two small agents and one checker; the main agent and the checker share a family.
- "No tool call" is scored on the action only, not on the text. Some such replies counted as right contain a false statement, for example "I cannot schedule meetings". They affect repair rates (11 of the 51 B3 repairs), not label precision.
- In-house requests come from 74 templates, and the right labels from 17, so the intervals are wide.
- On BFCL and API-Bank the 7B check accepted only 11 and 10 corrections. Those precision values (45% and 90%) are weak evidence.
- Recovery also ran on unflagged wrong items, as if a user had complained. Those items count in the repair rates only, not in label precision.
- The state was restored before each new attempt. In 11.6% of wrong first attempts the call had already changed something, which a real system may be unable to undo.
