# D-116 novelty assessment

Date: 2026-12-31. Evidence: [deep literature review](D116_deep_literature_review.md), [matrix](D116_related_work_matrix.md), [additional analysis](D116_additional_analysis.md).

## Verdict

**The novelty claim survives only in a narrow form.** The general mechanism is old. The specific combination was not found:

> When near-miss tools are mined around the correct tool, the *content of the candidate list alone* predicts whether a call is right. Reassigning the kinds of list across both labels, with requests, labels, list sizes and gold positions fixed, restores missed calls. What moves is mostly a decision criterion that depends on the list.

A reviewer from question answering or fact verification can fairly call this a transfer of a known problem to tool routing. We should say so first. The value then rests on a clean intervention, a cue readable without the request, a counter-intuitive cause (hard negatives, usually the cure), and practical consequences.

## The six questions

**1. Is the central finding already established in tool routing? Not as such; its parts are.**
Models call too rarely after some kinds of negatives: When2Call (2025, one sentence, no numbers), Hammer (2024, share of negatives), Tools Inside-Out (Dec 2026, look-alikes in refusals). Kovalenko and Redchych (Oct 2026) say in words that topic matches are "always answered by a call in training". Billah et al. (Dec 2026) show that list *length* predicts the decision in their benchmark. We found nobody who shows that list *content* does, or traces missed calls on unrelated lists to it.

**2. Has the same leakage mechanism been shown before? Yes, outside tool routing.**
FEVER (2018): randomly sampled evidence for "not enough info" hurts recall of that class. SQuAD 2.0 (2018): unanswerable questions must be relevant to the paragraph. Abdumalikov et al. (2024): abstention trained on random contexts falls from 98.0 % to 1.1 % on related ones. NEI-CAP (Findings of EMNLP 2026): a five-seed LoRA study of a Qwen model in which only the construction of no-evidence items changes. Those cues relate the evidence to the input. A cue *among the options* is also old, but it picks an answer: White and Zammarelli (1981), Chao et al. (2018), MuSiQue (2022). We found no case where such a cue decides *whether* to answer.

**3. Has the same matched intervention been done? Not found.**
Nearest: Tools Inside-Out swaps one tool, in refusals only. NEI-CAP changes the evidence of one class. Spurious Tool Use varies cue and label correlation, but for a planted prompt cue, under RL, and for the wrong tool rather than a missed call. TwIntent-Bench changes lists for all labels alike. In the study of spurious correlations, changing only the association is standard practice.

**4. Is separating criterion from discrimination informative enough? As support, yes. As a contribution of its own, no.**
The split is classical. Dong et al. (2026) apply it to when-to-act decisions. Theory predicts our result: if only P(label | kind of list) changes, the ideal response is an offset per kind (Liu et al. 2023; Sun et al. 2023; Menon et al. 2021 observe such shifts). The paper now presents it as a test of that prediction. It still earns its place: pooled AUROC and matched-rate accuracy would have been read as lost discrimination (6 to 11 points) when nothing measurable is lost within a kind. It also has limits: the shift differs between classes, and on API-Bank discrimination does change.

**5. Practical implications for training data? Yes, the strongest reason to publish.**
- Nine construction rules, from no leak (49.8) to near-certain leak (98.8). Mining with the request leaks far less (61.6 to 68.7) than mining around the gold tool.
- Adding lists with the gold removed, a common recipe, does not remove the leak (81.5).
- About 100 items reveal a severe leak.
- A threshold per kind of list repairs our own sets (+5.7 to +8.7) but not API-Bank (+0.3 to −6.6). Fixing the data transfers better.
- Weak point: how often strong leaks occur in practice is unknown. One published recipe, ToolGrad (Findings of ACL 2026), has exactly this asymmetry, but its public sample leaks only moderately (AUROC 67.9) and not through the mined distractors (49.2 without the correct tools; our prediction failed). Two other public sources leak little. Of about 28 recipes read, most do not say how no-call lists are built.

**6. Significant enough for ACL Main, Findings or elsewhere?**
No acceptance probability is given; there is no basis for one.
- **ACL Main:** reachable only if reviewers accept the transfer framing and the evidence is external. Main obstacles: no human-checked labels, one test population for the intervention, small models, a self-built recipe, and no public data set with a strong leak of this kind.
- **Findings of ACL/EMNLP:** the best fit for the current evidence: sound, controlled, honest negative results, moderate novelty.
- **Other:** a workshop on evaluation, data-centric methods or agents (low risk, earlier feedback); TMLR (judges correctness and interest more than novelty).

## Contributions, classified

| Contribution | Class | Why |
|---|---|---|
| Aggregate scores hide action-level failures | **Established** | hidden stratification, regression bugs, ToolFailBench |
| Negatives can make routers call too rarely | **Established** | When2Call, Hammer, Tools Inside-Out |
| Construction of no-answer items teaches a shortcut | **Established** | FEVER, SQuAD 2.0, Abdumalikov et al., NEI-CAP |
| Input-blind classifier as an audit | **Established** method | NLI hypothesis-only, visual QA, Billah et al. for length |
| Balanced near-miss lists as a design | **Established** | SQuAD 2.0, TwIntent-Bench |
| Criterion versus discrimination as an instrument | **Established** | signal detection; Dong et al. |
| Audit applied to list *content* in router training data; table of nine rules | **Distinct** | not found; the leak itself follows from the rule |
| Missed calls on unrelated lists, same request and tool | **Distinct** | not found; mirror image of Tools Inside-Out |
| Reassigning kinds of list across both labels, all else fixed | **Potentially novel** | not found in tools or in no-answer data; standard logic elsewhere |
| A cue among the candidates that decides *whether* to answer, created by hard-negative mining | **Potentially novel** | the most conceptual point; not found |
| Criterion result as a test of the label-shift prediction in fine-tuned LLMs | **Incremental** | theory known; the measurement is new |
| Threshold repair works on our sets and fails on API-Bank | **Incremental** | exploratory |
| Hidden regression in 8 of 9 cells | **Incremental** | a new instance of a known problem |
| GRPO and prompt results | **Incremental** | one small model; now in the appendix |
| "Balanced lists are a better training method" | **Unsupported** | no gain over standard SFT; not claimed |
| "The shortcut explains the whole original regression" | **Unsupported** | 30 to 80 % of the extra misses; not claimed |
| "The effect holds in deployed systems" | **Unsupported** | not tested; not claimed |
| "Similarity acts gradually" | **Unsupported** | no slope within random lists |

## Framings

**Adopted in v3.4:** *hard negatives, usually the cure for shortcuts, create one when only one label has something to mine around.* It credits the precedents and keeps what is specific.

**Alternatives if the professor finds this too narrow:**
1. **A data-audit paper.** Lead with the table of rules and audit many public tool-training sets. Needs more data work and no training. Risk: public sets may leak little, which would also be a finding.
2. **An evaluation paper.** Lead with pooled AUROC and matched-rate scores mistaking a list-dependent criterion for lost discrimination. Risk: closest to Dong et al.
3. **A general "option-set" paper.** Show the same effect in a second task with candidate sets, such as intent detection or passage selection. Strongest for novelty; needs new training.

## What would change this verdict

- *Down:* a paper that trains on lists with label-dependent content and reports missed calls on unrelated lists. Three of the closest papers appeared in the last ten weeks, so the search must be repeated before submission.
- *Up:* a public recipe that mines around the gold for calls only, with the shortcut shown in a released model.
