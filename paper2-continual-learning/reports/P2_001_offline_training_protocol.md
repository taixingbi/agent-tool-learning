# Stage 2 protocol (proposed, not started): does recovery-derived data improve the first attempt?

No training was run in P2-001. This protocol needs the author's approval, a GPU window and the data conditions in section 5.

## 1. Question

With the same number of examples and the same training budget, do labels from verified self-correction raise **first-attempt accuracy on unseen requests** more than other data that is just as easy to get?

Recovery success on old requests is a secondary measure only.

## 2. Arms

All arms start from the same frozen base model and use Paper 1's LoRA recipe (rank 16, learning rate 1e-4, one epoch), the same number of examples **N**, and the same number of steps.

| Arm | Data | Why it is needed |
|---|---|---|
| A0 | none (frozen base) | starting point |
| A1 | standard SFT: reference labels, random requests | upper reference for ordinary supervised data |
| A2 | verified first-attempt successes, random | plain self-training: no failure needed |
| A3 | recovery-derived, accepted because the call ran without error | the rule used by CLEANER |
| A4 | recovery-derived, accepted by the verifier | **the method under test** |
| A5 | the larger model's direct labels on the **same failed requests** as A4 | if a larger model is available to verify, why not let it label? |
| A6 | A4's requests with reference labels | separates "which requests" from "how clean are the labels" |
| A7 | half A2 or A1, half A4 | replay against forgetting |

**Key contrasts:** A4 − A2 (do failures teach more than successes?), A4 − A3 (does verification matter for training, not only for precision?), A4 − A5 (is self-correction needed at all?), A6 − A4 (cost of label errors).

Preference training (DPO on corrected against failed calls) is a second step, only if A4 beats A2. A closely related published attempt reported no gain and a later collapse (see the [literature review](P2_001_literature_review.md)).

## 3. Controls

- **Size and budget:** same N, tokens within 5%, same steps and seeds (at least 3).
- **No-tool share:** accepted corrections are all calls. Trained alone, they would teach "always call", the kind of shift Paper 1 measured. Every arm gets the same share of no-tool examples, and missed calls and false calls are reported apart.
- **Candidate lists:** list size, order and similarity of tools are drawn the same way for every arm and every label. A classifier that sees only the list must stay near chance (Paper 1's check).
- **Template cap:** at most 5% of a training set from one template.
- **Label noise:** measured precision of every arm is reported next to its result.

## 4. Evaluation

| Measure | Set |
|---|---|
| **Primary: first-attempt accuracy** | held-out requests in new phrasing |
| First attempt, tool never needed in training | unseen-tool split |
| First attempt, unseen request family | unseen-family split |
| Transfer | BFCL executable turns, API-Bank (never trained on) |
| Forgetting | Paper 1's routing sets that are already spent; requests the base model got right |
| Missed calls, false calls, matched-call-rate comparison | all |
| Calls, seconds and tokens per solved request | all |

Resampling is by template or scenario, and by training seed. The present held-out split (88 requests) is too small. With 80% power for a 5-point paired gain, and 15 to 20% of items changing between two models, about 470 to 630 held-out requests are needed before allowing for clustering.

## 5. Conditions to start

1. Label precision meets the rule fixed in the [analysis plan](P2_001_analysis_plan.md).
2. At least 500 distinct accepted examples from at least 30 templates.
3. At least 600 held-out requests, hashed before training.
4. Results by failure type show that the data is not only easy format errors.
5. A human reads a sample of accepted labels (suggested: 100).

## 6. Stop rules

- If A4 does not beat A2 by at least 3 points with an interval above zero, recovery-derived data has no demonstrated value for the first attempt. Report that; do not move to Stage 3.
- If A5 is at least as good as A4, the claim becomes "label failures with a larger model", which is known distillation.
