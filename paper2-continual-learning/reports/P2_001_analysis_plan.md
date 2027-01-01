# P2-001 analysis plan (written before any scored run)

Written 2026-12-31, before any model output was compared with a label. Only an unscored speed test (36 to 72 prompts) had been run.

## Question

When a small agent corrects its own wrong tool call, how often is the corrected first action right, and which checks that need no reference label can tell? The literature review shows that training on self-corrections is not new (CLEANER, STE). So the measured quantity is **label precision and yield**, not "recovery works".

## Data

| Source | Role | Items in the pilot |
|---|---|---|
| In-house environment, fresh tasks (`collect`) | the only source of training examples | all 471 |
| Same, with a scripted outage (`collect_injected`) | injected failures; always reported apart | all 25 |
| BFCL v4 multi-turn, turns with exactly one reference call | evaluation only, never exported | 240 sampled |
| API-Bank levels 1 and 2, executable | evaluation only, never exported | 200 sampled |
| In-house `dev`, `heldout`, `heldout_unseen_tool`, `heldout_unseen_family` | generated and hashed for Stage 2; **not run** | 0 |

Sampling is by seeded shuffle of scenarios or dialogues. Labels live in a separate file that only `score.py` opens.

## Models (local, no shared service)

- Agent: Qwen2.5-1.5B-Instruct, Paper 1's frozen base. Granite 3.1 2B follows if time allows.
- Independent verifier and second solver: Qwen2.5-7B-Instruct, 4-bit. It is a different, larger model **from the same family**, so its errors may correlate with the agent's.

## Arms

Each attempt starts from the restored state. Every recovery arm gets one new attempt.

| Arm | New attempt |
|---|---|
| B0 | none |
| B1 naive retry | same prompt, temperature 0.7 |
| B2 exclusion | failed tool removed, greedy |
| B3 diagnosis | model sees call, result or error and a notice that it failed; names a cause; then acts. The tool is removed only when the cause is WRONG_TOOL |
| B4 verified | first of B3, B2, B1 that the independent verifier accepts; otherwise "unverified" |
| Reference: direct labelling | the 7B model answers the request itself |

Recovery runs on items flagged at run time (execution error, or verifier says no) and on wrong items that were not flagged, as if a user had complained. The notice is the same text in both cases. Results are reported for each trigger.

## Rules that accept a correction (none sees a label)

1. `exec`: ran without error (what CLEANER uses).
2. `self`: `exec` and the agent itself says yes.
3. `judge`: `exec` and the 7B verifier says yes (probability at least 0.5, fixed now).
4. `agree`: `exec` and the 7B model, solving the request on its own, made an equivalent call.
5. `judge+agree`.

## Measures

- First-attempt accuracy; detection precision and recall; recovery success on wrong first attempts; correct-to-wrong changes on false alarms.
- **SFT label precision**: share of accepted corrections that pass the hidden check. **Pair precision**: also requires that the rejected first action was wrong.
- Yield per 100 requests; results by failure type; attempts, seconds and tokens.
- 95% bootstrap intervals, resampling scenarios, dialogues or templates.

## Primary comparison and predictions

Primary: label precision of `judge` minus `exec` on B3 corrections at the run-time trigger, pooled over the three natural sources.

| # | Prediction |
|---|---|
| 1 | `exec` label precision is below 60% |
| 2 | `judge` is at least 10 points more precise than `exec` |
| 3 | No single arm repairs more than 35% of wrong first attempts |
| 4 | B3 beats B1 after visible errors, not after silent ones |
| 5 | B2 is worse than B1 overall, because many failures are wrong arguments to the right tool |
| 6 | More than 60% of wrong first attempts raise no error |
| 7 | Direct labelling by the 7B model gives more correct labels than verified self-correction |

## Decision rule for offline training (Stage 2)

- **GO**: some rule reaches at least 90% label precision with a lower limit of at least 80%, and the available pool supports at least 500 distinct examples over at least 30 templates.
- **CONDITIONAL GO**: at least 80% precision, or the precision is met but the volume or coverage is not.
- **NO-GO**: otherwise.

## Known limits

- "Right" means the same outcome as the reference. A harmless first look (for example listing a folder) counts as wrong, which lowers measured precision.
- Restoring the state after a failed write is an assumption that real systems often cannot meet. We report how often it was needed.
- The agent and verifier share a model family.

## Amendment A1 (before any recovery attempt of the full run was made or scored)

A smoke test on 18 items (12 with a recovery attempt; they remain in the sample) showed a fault in our B3 prompt. It continued the failed dialogue and told the model not to call a tool while diagnosing; the model then explained itself in text in 11 of 12 cases. Two changes:

- **B3**: the diagnosis is made in a separate reply; then the original request is asked again with a note giving the failed step, what it returned and the diagnosed cause.
- **B3n (new arm)**: the same note without a diagnosis. It separates the value of the failure evidence from the value of the diagnosis.

B4 tries B3, B3n, B2, B1 in that order. The five acceptance rules apply to corrections that are tool calls; corrections that end in "no tool call" cannot be checked by execution and are reported separately.

## Amendment A2 (after first attempts were scored, before any recovery attempt)

Reading 26 first attempts labelled wrong showed one label fault: in the expense tasks a call with different arguments but the **identical result** (for example "March so far" ending on 31 instead of 11 March) was wrong. The plan defines right as "same outcome", so such calls now count as right. Three of 496 labels changed.

Added check: BFCL tools that write free text (`post_tweet`, `send_message`, `comment`, `create_ticket`, `resolve_ticket`, and similar) are judged by exact text, which is stricter than a user would be. Results are also given without them.

## Amendment A3 (exploratory; written after raw repair rates were seen, before the runs below and before any verifier score of a recovery attempt)

Raw repair rates of the main run are very low: the 1.5B agent repeated the identical failing call in 177 of 219 greedy retries with the error shown. Two exploratory checks ask why. They do not change the primary comparison or the decision rule, and are reported as exploratory.

- **X1, more samples (arm B5):** for items flagged at run time in the three natural sources, four samples at temperature 0.9 with the B3n prompt. Accepted: the first sample that passes `judge`, `agree` or `judge+agree`, in sample order; also the call that at least two samples share (`vote`).
- **X2, larger agent:** the 7B model's own first attempts that ended in an error are retried once with the B3n prompt (greedy) and once with B1. It has no independent verifier here, so only the `exec` rule is scored.

## Amendment A4 (second agent; written after the Qwen results, before any Granite output)

Granite 3.1 2B now runs as the agent on the in-house requests only (471 natural, 25 with an outage). BFCL and API-Bank are left out because their stored history uses Qwen's call format. Prompts, arms, checker, rules and thresholds stay the same. The checker is now from a **different family** than the agent. Predictions: (a) B4 label precision with the 7B check is again below 80%; (b) the check is more precise than "ran without an error" on B3; (c) no arm repairs more than 35%.

After 300 first attempts, and before any recovery attempt or score, one formatting point was corrected: Granite 3.1 writes its calls as `<tool_call>[...]`, so the diagnosis prompt now shows its failed call in that form.
