# The Candidate List Gives Away the Label: summary for Professor Ding

Date: 2026-12-31. Manuscript: [v3.4 PDF](../paper1-tool-routing/paper/v3.4_acl_2026-12-31/main.pdf) (8 pages of main text, plus limitations, references and appendix). Not submitted. **No label has been checked by a human.**

## Motivation

An LLM agent first decides whether to call one of the offered tools or none. A small model can be fine-tuned to make this decision. Its training lists often contain *hard negatives*: tools that resemble the correct one. They are found by searching around the correct tool. A request that no tool can serve has no correct tool, so nothing similar is added to its list. Then a list of similar tools always means "call", and the model can read the answer from the list.

## Research questions and short answers

| | Question | Answer |
|---|---|---|
| RQ1 | Does the list alone give away the label, and do models use it? | Yes, in our recipe (AUROC 97.6). They then miss 9 to 33 points more calls than after standard fine-tuning |
| RQ2 | If only the association is broken, do the calls come back? | Yes, 6 to 16 points fewer missed calls in four training runs |
| RQ3 | Do models tell requests apart less well, or only call less readily? | Mainly the second, on our test set. On API-Bank, both |
| RQ4 | How far does the repair carry? | It repairs. It does not beat standard fine-tuning, and part of a gap on API-Bank stays unexplained |

## Main findings

1. **The same request, the same correct tool, another list.** With unrelated tools the models decline; with similar tools they answer correctly. This happens in 122 to 148 of 414 pairs; the reverse in at most 2.
2. **Joint accuracy hides it.** In 8 of 9 comparisons with the base model, overall accuracy looks as good or better while accuracy on requests that need a tool falls by 7 to 29 points.
3. **A controlled test.** Requests, labels, list sizes and positions stay fixed; only the pairing of list kind and label changes. Missed calls: −8.8 and −6.2 points (Qwen, two seeds), −15.7 and −10.6 (Granite, two seeds). This was registered before training.
4. **It depends on how lists are built.** Nine construction rules range from no leak to near-certain leak. About 100 examples reveal a severe one.
5. **Fixing thresholds is not enough.** A separate threshold per kind of list repairs our own sets but not API-Bank.

## Novelty against recent literature

**The general idea is not new.** Fact verification (FEVER 2018; NEI-CAP, Findings of EMNLP 2026) and question answering (SQuAD 2.0; Abdumalikov et al. 2024) already show that the way no-answer examples are built can teach a shortcut. Theory of spurious correlations predicts our answer to RQ3.

**What we did not find elsewhere:** (a) list *content* alone predicting the call label in tool-routing training data; (b) reassigning kinds of list across both labels with all else fixed; (c) a cue among the options that decides *whether* to answer.

**The closest paper** is *Tools Inside-Out* (Liang, 21 December 2026). It puts look-alike tools into refusals only, and missed calls rise. Ours is the opposite pairing. Three of the closest papers are under ten weeks old, and our search could not follow citation links. See the [novelty assessment](D116_novelty_assessment.md).

## Strongest evidence

- The registered intervention: one direction in four runs, two model families.
- Pairs that differ only in the list.
- After balancing, the call score no longer depends on the kind of list (shift between −0.1 and +0.1; +2.1 to +4.5 with the shortcut).
- All 24,384 model outputs of the intervention were rescored independently without a difference.

## Weaknesses

1. **No human-checked labels.** An AI reader found a suitable tool in 35 % of the hardest "no tool" lists. The main result uses the other label, which is less exposed but also unchecked.
2. **One test population for the intervention.** The second seeds repeat the training, not the test.
3. **Our own recipe.** One published recipe (ToolGrad) has the same asymmetry, but its public sample leaks moderately and for another reason; our prediction failed there. How common strong leaks are is unknown.
4. **The association was total.** We did not test weaker ones.
5. **The shortcut explains only part of the original damage:** about a third for Qwen, half to four fifths for Granite.
6. **Small models** (1.5B to 7B), and seeds that disagree on API-Bank for Granite.

## Potential venues

| Venue | Fit | Needed first |
|---|---|---|
| **Findings of ACL or EMNLP** (via ARR) | best fit for the present evidence | human label check |
| ACL Main | only if external evidence is added | also: a second test population, or a public data set or model with a strong leak |
| Workshop (evaluation, agents, data quality) | early feedback | human label check, or a clear statement that it is pending |
| TMLR | judges soundness more than novelty | human label check |

The ARR cycle that closes on **4 January 2027** is the last one for ACL 2027. The human check cannot be finished by then. We recommend a later cycle.

## Questions for you

1. Is the narrow novelty enough, or should we add a second task with candidate sets (for example, intent detection)?
2. Should the title name the shortcut, as now, or the practical message about hard negatives?
3. Is one new test population worth the effort before submission? It needs no training, only new data and GPU time.
4. Should we test weaker associations (for example 90, 75 and 60 %)? This needs new training, and would show how much leakage is harmful.
5. Do you agree with the limits in the label-check protocol, before anyone starts?
6. Which venue and which cycle do you prefer?

## Proposed human label check (not started)

- **Who:** two independent annotators and one adjudicator, none of them from the project. They see requests and tools only.
- **What:** the 100 prepared items. Only 12 of them test the main result, so we propose **60 more items in which a tool fits**. Your approval is needed.
- **Task:** list every tool that could do what the request asks, or `none`.
- **Measures:** Cohen's κ; error rate for each label, by type, with intervals.
- **Limits, fixed in advance:** κ under 0.60: revise and use new items. More than 10 % errors among "a tool fits": stop and recompute the main result. More than 40 % among "no tool fits": drop the claim about false calls.
- **Caution:** the project's public repository contains AI-made labels. Annotators must receive the packet separately.

Full text and the page for annotators: [protocol](D116_human_review_protocol.md).

## Five-minute reading path

Abstract; Figure 1 (the idea); Table 5 and Figure 3 (the intervention); section 5.5 (the limits); Limitations.
