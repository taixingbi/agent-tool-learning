# D-113 focused literature review: candidate-list shortcuts

**Date:** 2026-12-30. "Full text" below means the arXiv HTML or PDF text was downloaded and searched; it does not mean read end to end.

## 1. Verdict

**Has label-independent candidate-list construction, or symmetric hard negatives, already been proposed or tested?**

- **As a data design: yes.** Do not claim to have invented it.
  - *Tool calling.* When2Call derives its call, ask-back and cannot-answer training items from the same source item and tool specification. TwIntent-Bench (23 Dec 2026) puts a near-miss "twin" in the call lists and in most cannot-answer lists.
  - *QA and RAG.* SQuAD 2.0, MuSiQue-Full and Trust-Align use topically close negatives so that relevance alone does not reveal answerability.
- **As a causal test of a list-to-label shortcut in tool calling: not found.** No paper we opened (a) measures how well the candidate list alone predicts CALL or NO_CALL in training data, (b) balances list construction across labels while holding the rest fixed, and (c) tests whether missed calls on random lists fall.
- **The mechanism has a close precedent in QA.** Abdumalikov et al. (2024) argue that training abstention on random contexts teaches "a simple heuristic": abstain when the context is unrelated. Abstention falls to 1.1% on related contexts, and adding hard unanswerable items repairs it. Our case is the mirror image: missed calls, not false answers.

**Safe wording:** "We are not aware of prior work that tests, by intervention, whether label-dependent candidate-list construction causes missed calls in tool routing." Avoid "first to balance hard negatives".

**Risk for the experiment.** Near-misses in NO_CALL items can themselves cause missed calls. In Tools Inside-Out, moving from ordinary to hard-negative refusals raised empty answers on 1,351 live call questions from about 3 to about 42. Balanced training could therefore remove the cue and still not reduce missed calls.

## 2. Closest work

| Paper | What it already shows | What it does not |
|---|---|---|
| [TwIntent-Bench](https://arxiv.org/abs/2612.39366) (Wi et al., 23 Dec 2026) | "Tool-call lists include the correct tool and its twin; most unable-to-answer lists keep the twin but omit the correct tool." Compares SFT with twins against a control SFT with the twin's server replaced by unrelated servers. Intent accuracy 97.7 vs 94.4; BFCL live 82.6 vs 83.9; irrelevance 85.9 vs 86.1 | No list-only predictability, no label-dependent training arm, no shortcut claim. We did not find the per-label twin share of the *training* split |
| [When2Call](https://arxiv.org/abs/2504.18851) (Ross et al., NAACL 2025) | One source item yields three questions: unchanged (call), missing parameter (ask), and a related question the tool cannot answer. SFT on it still made the 4B model "a little too conservative" (BFCL Live AST down 6.2%) | The question changes, not the list. Some items have no tools, so lists are not fully label-independent. No shortcut analysis and no unbalanced comparison |
| [Tools Inside-Out](https://arxiv.org/abs/2612.35696) (Liang, 21 Dec 2026) | A controlled swap *inside NO_CALL lists*: three shared unrelated tools plus either an unrelated tool or a look-alike. Hard refusals raise refusal accuracy (58.8 to 73.7) and lower live calls (66.4 to 64.4) | Call lists are not varied, so construction is not balanced. No list-only test |
| [Small agents...](https://arxiv.org/abs/2610.35981) (Kovalenko and Redchych, 26 Oct 2026) | **Nearest statement of the mechanism.** Every public trajectory in the clean mix contains a call, so a request matching a tool's topic but not its function is "always answered by a call in training". Positives "transfer along their cue rather than their label". Near-miss declines raise irrelevance detection 75.0 to 89.6 | The cue is request-to-tool topic match and the harm is false calls. No list-composition measure, no balanced arm, no missed calls on random lists |
| [Spurious Tool Use](https://arxiv.org/abs/2609.16268) (Yang et al., 14 Sep 2026) | Injected prompt cues correlated with a tool create shortcut policies under RL. Counterfactual evaluation: spurious calls up by as much as 39%. Mitigated by a tool-necessity reward | Synthetic prompt cues and RL. Not candidate lists, SFT, hard negatives or missed calls |
| [A List a Model May Read...](https://arxiv.org/abs/2612.15508) (Liu and Ding, 2026) | Minimal pairs remove one cue, then the model "re-anchors on the next": "shortcut learning, in staged form" | Whether a named tool exists in one 41-tool registry; no candidate lists per request. A warning that balancing one cue may expose another |
| [SABEval](https://arxiv.org/abs/2604.11322) (Liu et al., ACL 2026) | Random pairing overstates tool rejection: at most 0.16% false calls, against up to 41.86% when query attributes fit the tool's parameters | Evaluation and mechanism; no training-list intervention |
| [MetaTool](https://arxiv.org/abs/2310.03128) (Huang et al., 2023) | Subtask 1 surrounds the gold tool with its nearest neighbours. Subtask 3 removes the gold tool *and* its most similar tools | Does not discuss that mixing the two makes list type predict the label. This is our inference from its construction. [Lee 2026](https://arxiv.org/abs/2608.13959) reports that paired items share the query but have disjoint candidates |
| [Hammer](https://arxiv.org/abs/2410.04587) (Lin et al., ICLR 2025) | Builds NO_CALL items by deleting the correct function from the list; the share of such items trades against calling | Varies the share only, not list similarity |
| [DiaFORGE](https://arxiv.org/abs/2507.03336) (Hathidara et al., Findings of ACL 2026) | Ablates near-duplicate distractors: accuracy falls without them | Distractors surround a gold tool; no matched NO_CALL construction |

### Unanswerable QA and RAG

| Paper | What it already shows | What it does not |
|---|---|---|
| [SQuAD 2.0](https://arxiv.org/abs/1806.03822) (2018) | Unanswerable questions must be relevant and have a plausible answer; "Otherwise, simple heuristics (e.g., based on word overlap)" would separate the classes | No tools; a design rule, not an intervention on training lists |
| [Tran et al.](https://arxiv.org/abs/2302.00094) (EACL 2023) | Models trained on SQuAD 2.0 still learn artifacts, exposed by a negation attack | Not about context composition |
| [MuSiQue](https://arxiv.org/abs/2108.00573) (TACL 2022) and [DiRe](https://arxiv.org/abs/2005.00789) (EMNLP 2020) | Pairs with the same question and a near-identical context, one lacking needed support. The closest design analogue to balanced lists | Multi-hop QA |
| [Abdumalikov et al.](https://arxiv.org/abs/2403.01461) (2024) | Random-context abstention training teaches a relevance heuristic; hard SQuAD 2.0 items fix it | Fixes false answers; does not examine over-abstention from hard negatives |
| [Trust-Align](https://arxiv.org/abs/2409.11242) (Song et al., ICLR 2025) | For unanswerable items, "we select documents similar to those entailing gold claims but still irrelevant to q" | No ablation of balanced against unbalanced construction found |
| [Zhou et al.](https://arxiv.org/abs/2509.01476) (AAAI 2026) | Models over-refuse when all retrieved documents are irrelevant: a behavioural analogue of missed calls on random lists | Not traced to training-list construction |

## 3. Verification of the nine D-112 references

Titles, authors and dates were checked on arXiv. **No bib author or arXiv ID is wrong.** Dates are first versions.

| ID | First version | Metadata | Claim check |
|---|---|---|---|
| 2612.35696 | 2026-12-21 | match | Numbers match. **Qualify:** live calls fell on Llama-3.2-3B (68.1 to 64.4) and Qwen2.5-7B (77.8 to 73.1), but not on Qwen2.5-3B (70.9 both) |
| 2610.15415 | 2026-10-11 | match | Matches, including the GRPO conjecture "left to future work" (Appendix D) |
| 2610.35981 | 2026-10-26 | match | Numbers match. **Fix:** the review puts "readiness to call" in quotation marks, but the phrase is not in the paper; it says "how readily the model calls". **Qualify:** near-miss declines *raised* live and non-live accuracy, so not every added decline trades against calling. **Add:** the "always answered by a call" passage, which D-112 missed |
| 2606.06976 | 2026-06-05 | match | Matches: 69.36 to 72.46 and 17.11 to 24.76 |
| 2410.04587 | 2024-10-06 | **title differs by version** | The bib uses the ICLR proceedings title ("Robust Function-Calling for On-Device Language Model..."). arXiv has "Hammer: ... Language Models ...". Keep the bib. The proceedings abstract page lists 11 authors with one "Jun Wang"; arXiv and our bib list 12 with two |
| 2604.11322 | 2026-04-13 | **incomplete** | The bib ends in "and others"; the sixth and last author is Yanan Cao. Add pages 31934–31958 and DOI 10.18653/v1/2026.acl-long.1473. Claim matches |
| 2609.00949 | 2026-09-01 | match | Matches. Now at v3 (19 Dec 2026). Venue from the arXiv comment only |
| 2609.18672 | 2026-09-16 | match | Matches |
| 2507.03336 | 2025-07-04 | match | Matches. Venue from the arXiv comment only |

**Manuscript v3.0, section 2:** the sentence on Tools Inside-Out ("live-call accuracy falls") is true for two of its three models. Section 5 already says that it puts near-misses in refusals and that symmetric mining is untested *for our recipe*, which remains accurate.

## 4. Established concepts we must not claim

- Shortcut learning as a concept ([Geirhos et al.](https://arxiv.org/abs/2004.07780)).
- Partial-input baselines: [hypothesis-only](https://arxiv.org/abs/1805.01042), [annotation artifacts](https://arxiv.org/abs/1803.02324), [question- or passage-only](https://arxiv.org/abs/1808.04926), [choices-only](https://arxiv.org/abs/2402.12483). The last suggests LLMs use "the group dynamics of choices". A list-only classifier applies this idea to tool lists.
- Counterfactually augmented data ([Kaushik et al.](https://arxiv.org/abs/1909.12434)) and contrast sets ([Gardner et al.](https://arxiv.org/abs/2004.02709)).
- Construction artifacts in hard negatives: [CausalNeg](https://arxiv.org/abs/2606.01304) describes "source-dependent shortcuts" in retrieval, where negatives are recognised by origin.
- Tool-selection bias from metadata and position: [BiasBusters](https://arxiv.org/abs/2510.00307), [Li et al.](https://arxiv.org/abs/2610.14334).
- Near-miss refusals, and the trade-off between refusing and calling.
- Separating sensitivity from criterion (Dong et al. and earlier work).

## 5. What could still be new

1. **A list-only audit** of CALL/NO_CALL training data, the tool-calling form of a hypothesis-only baseline.
2. **A controlled intervention** that changes only the dependence between list construction and label, with a gold-mined arm as control.
3. **Missed calls on random lists** as the harm. Prior shortcut work on tools targets false or unnecessary calls.
4. **Separating propensity from discrimination** under that intervention, at matched call rate.

A null result is also informative, because Tools Inside-Out predicts a cost from hard refusals. An arm with random lists for both labels would separate "cue removed" from "harder negatives added".

## 6. Bib entries for new papers

Only fields seen on arXiv or ACL Anthology pages are filled. Venues marked "arXiv comment" were not checked in proceedings. MetaTool and When2Call are already in the bib.

```bibtex
@misc{wi2026twintent,
  author = {Wi, Jungmyung and Byun, Jihyuk and Kim, Geewook},
  title = {{Benchmarking Tool-Grounded Intent Classification of Multimodal Agents with Everyday Requests and Twin Tools}},
  year = {2026}, eprint = {2612.39366}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2612.39366}
}
@misc{yang2026spurious,
  author = {Yang, Yiwei and Zhang, Haoxiang and Wen, Bingbing and Lu, Yao and Wu, Yuchen and Zhang, Lei and McAuley, Julian and Lu, Pan and Howe, Bill},
  title = {{Spurious Tool Use: When RL Agents Learn the Wrong Reason to Act}},
  year = {2026}, eprint = {2609.16268}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2609.16268}
}
@misc{liu2026list,
  author = {Liu, Ganggang and Ding, Fei},
  title = {{A List a Model May Read Is Not a Lookup: In-Context Tool Registries Fix Over-Refusal but Not Fabrication}},
  year = {2026}, eprint = {2612.15508}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2612.15508}
}
@misc{lee2026repair,
  author = {Lee, Janghoon},
  title = {{Repair, Not Improvement: Decomposing Constrained Decoding in Tool-Call Abstention}},
  year = {2026}, eprint = {2608.13959}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2608.13959}
}
@misc{abdumalikov2024answerability,
  author = {Abdumalikov, Rustam and Minervini, Pasquale and Kementchedjhieva, Yova},
  title = {{Answerability in Retrieval-Augmented Open-Domain Question Answering}},
  year = {2024}, eprint = {2403.01461}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2403.01461}
}
@inproceedings{rajpurkar2018squad2,
  author = {Rajpurkar, Pranav and Jia, Robin and Liang, Percy},
  title = {{Know What You Don't Know: Unanswerable Questions for SQuAD}},
  booktitle = {Proceedings of ACL 2018 (Short Papers)}, pages = {784--789},
  year = {2018}, eprint = {1806.03822}, archivePrefix = {arXiv}, url = {https://aclanthology.org/P18-2124/}
}
@article{trivedi2022musique, % venue: arXiv comment
  author = {Trivedi, Harsh and Balasubramanian, Niranjan and Khot, Tushar and Sabharwal, Ashish},
  title = {{MuSiQue: Multihop Questions via Single-hop Question Composition}},
  journal = {Transactions of the Association for Computational Linguistics},
  year = {2022}, eprint = {2108.00573}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2108.00573}
}
@inproceedings{trivedi2020dire,
  author = {Trivedi, Harsh and Balasubramanian, Niranjan and Khot, Tushar and Sabharwal, Ashish},
  title = {{Is Multihop QA in DiRe Condition? Measuring and Reducing Disconnected Reasoning}},
  booktitle = {Proceedings of EMNLP 2020}, pages = {8846--8863},
  year = {2020}, eprint = {2005.00789}, archivePrefix = {arXiv}, url = {https://aclanthology.org/2020.emnlp-main.712/}
}
@inproceedings{song2025trustalign, % venue: arXiv comment
  author = {Song, Maojia and Sim, Shang Hong and Bhardwaj, Rishabh and Chieu, Hai Leong and Majumder, Navonil and Poria, Soujanya},
  title = {{Measuring and Enhancing Trustworthiness of LLMs in RAG through Grounded Attributions and Learning to Refuse}},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year = {2025}, eprint = {2409.11242}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2409.11242}
}
@inproceedings{poliak2018hypothesis,
  author = {Poliak, Adam and Naradowsky, Jason and Haldar, Aparajita and Rudinger, Rachel and Van Durme, Benjamin},
  title = {{Hypothesis Only Baselines in Natural Language Inference}},
  booktitle = {Proceedings of *SEM 2018}, pages = {180--191},
  year = {2018}, eprint = {1805.01042}, archivePrefix = {arXiv}, url = {https://aclanthology.org/S18-2023/}
}
@inproceedings{gururangan2018artifacts,
  author = {Gururangan, Suchin and Swayamdipta, Swabha and Levy, Omer and Schwartz, Roy and Bowman, Samuel R. and Smith, Noah A.},
  title = {{Annotation Artifacts in Natural Language Inference Data}},
  booktitle = {Proceedings of NAACL 2018 (Short Papers)}, pages = {107--112},
  year = {2018}, eprint = {1803.02324}, archivePrefix = {arXiv}, url = {https://aclanthology.org/N18-2017/}
}
@inproceedings{balepur2024artifacts,
  author = {Balepur, Nishant and Ravichander, Abhilasha and Rudinger, Rachel},
  title = {{Artifacts or Abduction: How Do LLMs Answer Multiple-Choice Questions Without the Question?}},
  booktitle = {Proceedings of ACL 2024 (Long Papers)}, pages = {10308--10330},
  year = {2024}, eprint = {2402.12483}, archivePrefix = {arXiv}, url = {https://aclanthology.org/2024.acl-long.555/}
}
@inproceedings{kaushik2020cad, % venue: arXiv comment
  author = {Kaushik, Divyansh and Hovy, Eduard and Lipton, Zachary C.},
  title = {{Learning the Difference that Makes a Difference with Counterfactually-Augmented Data}},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year = {2020}, eprint = {1909.12434}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/1909.12434}
}
@article{geirhos2020shortcut, % venue: arXiv comment
  author = {Geirhos, Robert and Jacobsen, J{\"o}rn-Henrik and Michaelis, Claudio and Zemel, Richard and Brendel, Wieland and Bethge, Matthias and Wichmann, Felix A.},
  title = {{Shortcut Learning in Deep Neural Networks}},
  journal = {Nature Machine Intelligence},
  year = {2020}, eprint = {2004.07780}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2004.07780}
}
@inproceedings{zhang2026causalneg, % venue: arXiv comment (KDD 2026); check the name order of "Jiaheng, Wang"
  author = {Zhang, Zhicheng and Tang, Jiwei and Dong, Kuicai and Li, Xiaopeng and Zhu, Jieming and Li, Jingyu and Zhu, Qianhui and Lu, Fengyuan and Jiaheng, Wang and Wang, Gang and Zheng, Hai-Tao and Du, Zhaocheng},
  title = {{When Hard Negatives Hurt: Bridging the Generative-Discriminative Gap in Hard Negative Synthesis for Retrieval}},
  booktitle = {KDD 2026},
  year = {2026}, eprint = {2606.01304}, archivePrefix = {arXiv}, url = {https://arxiv.org/abs/2606.01304}
}
```

## 7. Coverage gap

- About 20 web searches and three arXiv API queries. No citation-graph search, and no systematic search of ACL Anthology or OpenReview (its API refused automated access).
- Full texts were searched by keyword, so a relevant ablation in an appendix could be missed. Model cards and dataset documentation were not searched systematically; symmetric construction may be used there without a paper.
- For the papers in section 4, only the abstract was checked, except CausalNeg.
- 2612.15508 has a December ID but a listed v1 date of 22 Aug 2026. Cite the year only.
- **Abstract page only (paraphrased by the fetch tool), not cited above:** [Small Models Learn to Call, and Stop Declining](https://neurips.cc/virtual/2026/171213) (NeurIPS 2026 workshop). RL without decline examples lowered irrelevance detection by 26 and 32 points.
- **Snippet only, do not cite:** PORTS (2607.05441), DeclineCraft (2610.28340), ToolMenuBench (2606.15508).
- "Not found" is therefore not proof of absence. The two nearest papers appeared within the last ten days, so repeat the search before submission.
