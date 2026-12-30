# D-112 final report: ACL manuscript finalization (Paper 1)

**Date:** 2026-12-30. **Session:** 1:30 PM to 1:55 PM ET, about 26 minutes of the 4 hours allowed.

**Decision: CONDITIONAL GO.** Freeze v3.0 and send it out for external feedback now. Do not submit until the authors have approved the text and the anonymous supplementary archive exists. Realistic target: **Findings**.

## What was produced

| Item | Path |
|---|---|
| Manuscript source | `paper1-tool-routing/paper/v3.0_acl_2026-12-30/main.tex` and `sections/` |
| PDF (18 pages: main text 1–8, references 9–12, appendices 12–18) | `paper1-tool-routing/paper/v3.0_acl_2026-12-30/main.pdf` |
| Claims and evidence | `reports/D112_claim_evidence_matrix.md` |
| Literature and novelty | `reports/D112_literature_review.md`, `reports/D112_novelty_assessment.md` |
| Simulated reviews | `reports/D112_mock_peer_review.md` |
| Readiness and open issues | `reports/D112_submission_readiness.md`, `reports/D112_remaining_issues.md` |
| New CPU analyses, all post hoc | `d112_posthoc.py`, `d112_intervals.py`, `d112_flips.py` in `paper1-post-training/acl/`; outputs `results/D112_*.json` |

## Two findings that changed the paper

1. **The distractors decide.** With request and gold tool fixed, hard-negative models miss the call on a random list and make it on a hard list in 122–148 of 414 pairs; the reverse happens 1–2 times. This holds in all three families and at both seeds where a second seed exists.
2. **A labelling asymmetry in our own training data.** Embedding neighbours were mined only around gold tools, so lists of similar tools appear mainly with CALL labels. The list alone predicts the training label with AUROC 76, against 46 for standard data. v2.0's claim of a "genuine discrimination gain" on near-miss lists is therefore withdrawn, and its description of the lists is corrected.

## The twelve questions

1. **Strongest contribution.** A registered, three-family demonstration that hard-negative SFT raises missed calls (+9 to +33 points against standard SFT, in 9 of 9 cells) while joint accuracy matches or beats the base model.
2. **Genuinely novel.** The within-request list dependence, the training-list label cue as a candidate cause, and attribution of five interventions on matched items. The decomposition itself is not new.
3. **Replicates across families.** SFT's discrimination gain (8 of 8 registered contrasts); the missed-call cost (8 of 8); on internal sets, its concentration on random lists.
4. **Exploratory or inconclusive.** Exploratory: list dependence, the label cue, full fine-tuning. Inconclusive: the ranking reversal for OLMo on I3. Opposite: Granite on API-Bank. Single-model: everything about GRPO.
5. **GRPO interpretation bounded?** Yes. The text uses the approved wording, states one model, one reward family and 100 steps, and reports the contrasts that favour GRPO.
6. **Deviations disclosed?** Yes: the invalid first API-Bank run, the skipped OLMo reload check, and the unseen-tool shortfall.
7. **Contamination and construction addressed?** Disclosed and controlled as far as the data allow. Pretraining exposure is unknown, and no human has checked the labels.
8. **Main or Findings?** Findings. Main would need the symmetric-mining experiment at least.
9. **Top three objections.** (a) Novelty: the decomposition is known, and Tools Inside-Out reports the overall pattern. (b) The proposed cause is post hoc and correlational. (c) Labels are unaudited and NO_CALL items are mostly gold-removed.
10. **New experiments necessary?** Desirable for Findings, close to necessary for Main. The priority is retraining with near-miss clusters in both classes, then a human audit of hard NO_CALL items.
11. **Freeze for external feedback?** Yes.
12. **Complete enough to plan Paper 2?** Yes for planning only. Paper 2 was not started.

## Checks

| Check | Result |
|---|---|
| Test suite | 324 passed, 6 skipped |
| Freeze hashes for ACL-6, D-110 and D-111 | all match |
| Existing files changed since D-111 | only the eight documents of the repository migration, before this report's index updates |
| Anonymity and credential scans | clean |
| GPU nodes, paid APIs, training, inference | none used |

## Limits of this session

- The paper has not been read by its authors.
- Literature discovery used search engines only, so novelty is not exhaustively verified.
- The mock reviews are simulated.
- After the last fixes, the changed numbers were checked against their tables by the same system that wrote them, not by a second reader.
