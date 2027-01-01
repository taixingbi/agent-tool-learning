# P2-001 audit of the collected data

**Result: the data does not justify training.** About half of the labels are wrong, they cover few templates, and they contain no example where the right action is to call no tool.

**One exception worth following up:** with Granite as the agent, labels accepted by both the 7B check and the 7B model's own answer were 88% to 94% right, but there were only 17 to 31 of them ([results, section 9b](P2_001_pilot_results.md)). The tables below are for the main agent, Qwen.

Only the in-house `collect` split can become training data. Numbers are in `results/P2_001_dataset_audit_qwen1.5b.json`. The rule is B4 with the 7B check unless stated.

| Question | Finding | Verdict |
|---|---|---|
| Are the labels right? | 51 of 104 (49%) | **Fail** |
| Is the verifier reliable? | 44 of 53 wrong labels had a score of 0.95 or more | **Fail** |
| Are the pairs right? | 51 of 104; in 4 pairs the rejected call was in fact right | **Fail** |
| Is there enough data? | 104 rows, 51 right, from 471 requests. At this rate, 500 right rows need about 4,600 requests | Weak |
| Does it cover the failures? | Right labels from 17 of the 46 templates with failures; one arithmetic template gives 13 of 51 | **Fail** |
| Does it cover the tools? | `get_incident`, the most needed tool, never appears | Weak |
| Are there duplicates? | None among the requests | Pass |
| Does it leak into evaluation? | No exact match; highest word overlap with a held-out request is 0.64 | Pass |
| Can a model learn a shortcut? | Only 2 different tool lists, each in a fixed order | **Fail** |
| Could training cause forgetting? | No row teaches "no tool", though 12.7% of requests need none | **Fail** |

## Which failures give useful examples

| Failure | Wrong first attempts | Collected | Right |
|---|---|---|---|
| Right tool, wrong arguments | 135 | 60 | 30 |
| Wrong tool | 58 | 31 | 21 |
| Call when no tool was needed | 37 | 9 | **0** |
| Missed call | 6 | 0 | 0 |

- **Most useful:** wrong tool, where 68% of collected labels are right.
- **Harmful:** calls when none was needed. Every label collected from them teaches another wrong call.
- The remaining 4 of the 104 rows come from false alarms: the first call was right, and its replacement was wrong in all 4.

## Selection bias

Of the 236 wrong first attempts, 51 (22%) became a right label. Failures that the agent cannot fix, or that the checker cannot see, never enter the data. So the data says least about the requests where the agent is weakest.

## Does removing failed tools help?

It repairs some silent failures (11.9% against 3.8% for a plain retry), but it turns most false alarms into wrong calls: a right answer survived in only 27%. We advise removing a tool only after the error itself shows that it is unavailable.

## Compared with ordinary supervised data

Paper 1's supervised examples have reference labels and thousands of distinct tools. This set has neither. Accepted **first attempts** are far cleaner: when the 7B check and its own answer both agree, 96.8% are right (394 of 407). However, the agent already gets those requests right, so they mainly guard against forgetting.

## What must change before this data can be used

1. A checker that catches wrong argument values: two independent signals with a model from another family (the best lead so far), or state checks.
2. Explicit handling of "no tool" and "ask the user", which execution cannot check.
3. Many more tool lists, with the order shuffled.
4. A cap on rows per template.
5. A human check of a random sample before training.

The rows themselves are not committed. Rebuild them with `selfcorrect/dataset.py`.
