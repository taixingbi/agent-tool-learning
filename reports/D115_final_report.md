# D-115 final report: Paper 1, review and submission readiness

## 1. Summary

**Decision: CONDITIONAL GO.** Manuscript v3.3 and the local archive are technically ready. The paper should not be submitted until the author has closed the gates in §9. The most important one is the human check of 100 labels.

- **The central result holds.** When only the pairing of near-miss lists and labels is changed, missed calls fall in four of four training runs (−6 to −16 points).
- **No scientific blocker was found.** Five statements in v3.2 were stronger than the evidence. v3.3 corrects them.
- **The paper is now about the shortcut.** Balanced lists are presented as a repair, not as a better method than standard SFT.
- **The archive reproduces** the intervention and every generated number and table: 94,632 values, 0 differences, in a clean environment.
- **Nothing was submitted or published.** No GPU node, vLLM service, training run, paid API, blinded key or AI review file was used.

## 2. Audit findings

Details: [scientific audit](D115_scientific_audit.md).

| Finding | Consequence in v3.3 |
|---|---|
| 24,384 raw generations rescored with separate code: 0 differ | main contrasts confirmed |
| The cue explains **30 to 34 % (Qwen) and 50 to 80 % (Granite)** of the original models' extra misses | stated in §5.3 |
| Two seeds differ by 2.6 (Qwen) and 5.0 points (Granite), more than request sampling explains | direction stable, size uncertain; stated |
| On I5 the effect is on the criterion; on API-Bank discrimination changes too | explanation limited to I5 |
| Two of twelve registered API-Bank tests become inconclusive when APIs are resampled | new table; named in the text |
| Balanced Qwen still has a hidden regression on API-Bank | stated |
| I5 has its own list cue on hard lists (AUROC 80.2) | disclosed; registered missed-call tests not affected |
| Two public training sources have a weak cue or none (57.0, 48.5) | the cue is tied to gold-mined lists, not to tool data in general |

## 3. Novelty

Details: [novelty review](D115_novelty_review.md). No paper was found that breaks only this association with requests, labels and counts fixed. This is not proof that none exists. The closest conflicts are Tools Inside-Out (2026-12-21) and When2Call (2025). One close paper appeared on 2026-12-30. The novelty sentence was narrowed and four papers were added.

## 4. Reviewer objections

Details: [simulated reviews](D115_reviewer_simulation.md). These are AI simulations, not human reviews. No BLOCKER. Thirteen MAJOR concerns: nine fixed, one fixed in part, and three that stay open because they need people or training:

1. False-call labels were never checked by a human.
2. No arm varies the strength of the association, so "learned the cue" and "never saw that combination" cannot be told apart.
3. The set without near-misses was trained for Qwen only.

## 5. Manuscript changes, v3.2 to v3.3

- **Title:** *The Candidate List Gives Away the Label: Shortcut Learning in Fine-Tuned Tool Routers*.
- **Abstract:** includes the cost on near-miss lists, the remaining gap to standard SFT, and the API-Bank contradiction (−1 to +16 points).
- **Results:** the intervention is the core section. Prompting, thresholds and GRPO are reported after it, with GRPO limited to one 1.5B model.
- **New tables:** missed calls by training set (main text); intervention on API-Bank; tests with APIs as the unit.
- **Related work and bibliography** corrected.
- **Format:** 24 pages; main text ends on page 8; Limitations on page 9. No undefined references or overfull boxes. Every page was inspected. No identifying text was found in the source, text or metadata.
- v2.0 to v3.2 are unchanged.

## 6. Remaining limitations

- Two model families in the intervention, two seeds each, 254 core requests shared by all seeds. This is replication of training, not external validation.
- Labels not checked by humans. An AI reader found a suitable tool in 35 % of hard lists whose gold tool had been removed.
- The repeat without doubtful labels was not run for Granite's second seed, because it would read the AI labels.
- The API-Bank gap to standard SFT is unexplained and changes with the seed.
- Test lists are two synthetic extremes. Lists from a deployed retriever were not studied.

## 7. Tests

| Check | Result |
|---|---|
| Full test suite | 352 passed, 6 skipped |
| of which new for D-115 | 13 passed |
| Clean-room run of the archive | 94,632 values, 0 differences |
| Figures regenerated | 5 of 5 byte-identical |
| Pre-push artifact check | 2,366 tracked files, 0 findings |

## 8. Archive

Details: [artifact audit](D115_artifact_audit.md). Local only, 9.4 MB. It covers both studies of the intervention. It does not recompute I1, I2, I4, GRPO or the external benchmarks, and the paper says so.

## 9. What needs the author

**Gates before submission**

| # | Decision or action | Why |
|---|---|---|
| 1 | **Check the 100 blinded items** in `data/processed/pt/d113/review/packet.md`. Do not open `key.json` or the `ai_*` files first | The only open question about data quality. If many labels are wrong, the false-call results must be rewritten |
| 2 | **Read and approve v3.3**, including the new title | No author has read it |
| 3 | **Decide about the public repository.** `taixingbi/agent-tool-learning` is public under your name and holds the manuscript, these reports, the simulated reviews and the AI labels (`results/D113_ai_labels.json`) | Reviewers could identify you, and a human checker could see the AI labels. The current rules allow public preprints, but the status must be declared. I did not change the visibility |
| 4 | **Approve and host the anonymous archive**, or upload it as a supplement | The paper mentions an archive; it must exist for reviewers |
| 5 | **Disclose the use of generative AI** in the Responsible NLP checklist and, later, the acknowledgements | Required by the review rules. AI was used for code, analysis and writing |
| 6 | OpenReview profiles with ORCID, a named service contributor, the author list | Required for submission |
| 7 | Repeat the literature search on the day of submission | A close paper appeared yesterday |

**Timing.** As read on 2026-12-31, the ARR cycle closing on **January 4, 2027** is the last one for ACL 2027 (commitment by March 15). That leaves four days for gate 1. If the labels cannot be checked properly by then, I recommend waiting for a later venue over submitting without the check.

**Optional, needs new training or data (not started):** an arm with a weaker association, a Granite arm without near-misses, more seeds, an independent test set.

## 10. Commits

| Commit | Content |
|---|---|
| `0f1f752` | starting point, v3.2 |
| `7d264cc` | scientific audit |
| `a123ff3` | gold-tool clustering, decomposition |
| `a00735d` | manuscript v3.3, archive builder, tests |
| next commit on `main` | reports and project documents |

**Recommendation: CONDITIONAL GO.** GO once gates 1 to 6 are closed. NO-GO if the human check shows that the CALL labels, on which the main result rests, are unreliable.
