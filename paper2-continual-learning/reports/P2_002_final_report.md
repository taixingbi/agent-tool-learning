# P2-002 final report: history-aware self-correction and reliable verification

2027-01-01, one 8-hour session on one Mac mini (32 GB). No training, no paid service, no GPU node, no human feedback. Paper 1 is unchanged.

## Summary

1. **Seeing its own failure makes the agent give up bad calls, not fix them.** A self-diagnosis raises recovery from 9.1% to 21.8%. On requests that need a tool, the gain is 1.2 points [−3.9, 7.3].
2. **An independent answer verifies; a yes/no check does not.** Accepting a correction only if Mistral 24B approves it *and* gives the same answer itself is right 28 of 29 times on new requests and 17 of 18 on P2-001's stored ones. Approval alone is right 60.7% and 40.9%.
3. **Self-correction is an inefficient source of training data.** From the same flagged requests, V3-Mistral yields 6.0 right labels per 100 requests; Mistral's own answers yield 20.5, at 80.7% precision. Learning from those is known distillation, not learning from one's own recovery.

## Decisions

| # | Topic | Decision | Reason |
|---|---|---|---|
| 1 | History-aware retry | **CONDITIONAL GO** | H3 − H2 = +12.8 [4.5, 21.2], but only for "no call needed". The plan made a gain in one failure type conditional. "Never call on a retry" would score 31.3%, above every arm |
| 2 | Selective tool exclusion | **NO-GO** | 18 of 58 even with a perfect diagnosis, the same as without removal |
| 3 | Tool selection recovery | **CONDITIONAL GO** | Showing the result or error helps: 31.0% against 6.9% (+24.1 [1.8, 46.2]). Only 29 failures |
| 4 | Parameter grounding recovery | **NO-GO** (prompts alone) | 7.5% to 11.2% in every arm; silent ones at most 8.5% |
| 5 | Stronger cross-family verification | **GO**, as an independent answer plus approval | 96.6% and 94.4% precision in two sets; 47 accepted corrections in all |
| 6 | Human intervention | **CONDITIONAL GO** | Page and protocol are ready and tested, but no person has used them. Simulated: 97.4% precision for 7.1 reviews per 100 requests |
| 7 | Persistent experience storage | **GO** for storing, **NO-GO** for reuse | The gate works: 28/29 auto-verified right, 17/78 unverified. Retrieval found the right tool first for only 3 of 66 requests |
| 8 | Future skill learning | **NO-GO now** | Too few verified repairs: 20 in the new data. Recovery does not fix parameters, the most common failure |
| 9 | Offline model training | **NO-GO now** | Not started. Too few verified self-corrections. Training on Mistral's answers is possible but is another research question |

## Main remaining bottleneck: recovery capability

| Candidate | Evidence |
|---|---|
| Failure detection | Was weak: 61% of failures caught, 22% of silent ones. Comparing with Mistral's own answer catches 94% and 88% (exploratory) |
| Diagnosis | A perfect failure type adds 4.9 points [0.2, 9.7], and nothing measurable when a tool is needed |
| **Recovery capability** | **Even with a perfect diagnosis, 78% of failures stay unrepaired, and 92% of parameter failures** |
| Verification reliability | Solved well enough to continue: 45 of 47 |
| Training data yield | Low (6.0 per 100), mainly because recovery is weak |
| Human review cost | Small in simulation; real time per case unknown |

## Comparison with P2-001

| | P2-001 | P2-002 |
|---|---|---|
| Requests | 471 in-house (plus benchmarks) | 468 new; 6 to 14 tools, 73 lists |
| First attempt right | 62.0% (all sources) | 48.1% |
| Retry settings | Plain retry sampled, history arms greedy | All sampled, same two seeds |
| Recovery with history and diagnosis | 14.7% (51/346), all sources, with tool removal | 21.8% (H3) |
| Same call repeated | 72.7% | 64.2% (H2), 46.1% (H3) |
| Precision, 7B says yes, in-house | 49.0% (51/104) | 47.8% (32/67) |
| Precision, V3-Mistral, same rule in both | 94.4% (17/18) | 96.6% (28/29) |

Rows 2 to 5 use different requests, sampling and prompts, so they are not a controlled comparison. The last two rows apply the same rule to both sets.

## Predictions made in advance

Right: 4 of 7. H2 still repeats, but less than in P2-001; silent parameter errors stay below 10%; the oracle diagnosis helps a little; Mistral's own answers give the most labels. **Mostly right:** V3 with a cross-family model reached 80% for V3-Mistral, but not for V3-mixed (79.4%). **Not established:** V2 is 10 points better than V1 (+13.0 [−5.0, 31.8], and worse on stored data). **Wrong:** H3 and H4 within 5 points of H2.

## Deviations from the plan

- **Granite, the second agent, was not run.** The GPU was shared with another project until 9:00, and Mistral took the rest of the time. All new results come from one agent.
- **The order of stages changed** during the run, before any Mistral result, so that Mistral checked only corrections of flagged requests.
- **Mistral's yes/no check of all first attempts was replaced** by its own answers to all requests, after the matching result was known. The detection analysis is therefore exploratory.
- **Not planned in advance:** give-up analysis, "match only", "two models agree", detection by own answer, and the disagreement policies with Mistral.
- **A P2-001 file was edited:** `selfcorrect/envs.py` now treats a call to a tool outside the request's list as unknown. P2-001's lists held every tool, so its results do not change; its tests pass.

## Limits

- One 1.5B agent and in-house, templated requests. Few templates per result, so intervals are wide.
- 47 accepted corrections support the main verification result. The two sets share many task templates, so they are not fully independent.
- "No call" counts as right whatever the agent says next.
- The reference accepts one first step; a sensible look-up first counts as wrong.
- Reviewer results use the hidden label as an **oracle**. They are not human feedback.

## Recommended next experiment

**P2-003: can the agent repair parameters when it gets specific evidence instead of a diagnosis?**

1. Use Mistral's own answer as detector and verifier, now as rules fixed in advance, on new requests. This repeats the exploratory detection result.
2. Compare three retries on parameter failures: H2; H2 plus "this value differs" without giving the value; and the full corrected call as an upper bound.
3. Add a second agent, and have two people judge 50 stored corrections with the page.

If a pointer to the wrong value does not raise parameter recovery by at least 10 points, stop the self-correction line for small agents. The remaining choice is then distillation from the larger model, which needs a new research question.

## Questions for the author

1. Is distillation from a larger model acceptable for Paper 2, or must the data come from the agent's own recovery?
2. Who can review 50 to 100 stored corrections?

## Files

| | |
|---|---|
| Plan | `P2_002_analysis_plan.md` |
| Reports | `P2_002_failure_analysis.md`, `P2_002_history_aware_results.md`, `P2_002_verification_results.md`, `P2_002_human_intervention_protocol.md`, `P2_002_experience_store_design.md` |
| Numbers | `results/P2_002_*.json` |
| Run | `sh paper2-continual-learning/p2_002/run_gpu.sh 2359`, then `analyze2.py`, `giveup.py`, `stored.py`, `robust.py`, `detect.py`, `workload.py` |

## Commits

| Commit | Content |
|---|---|
| `7435058` | Plan, failure analysis and requests, before any scored output |
| `f8dfab2`, `7ebb741`, `1c9b03b`, `ec66b09` | Store, review page, scripts, protocol |
| `4b87abf`, `4409ff7` | Order of stages; stored corrections |
| `6ec9d33` | Direction A results |
| `cc2280b` | Direction B results |
