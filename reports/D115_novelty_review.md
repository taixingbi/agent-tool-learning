# D-115 novelty review (literature as of 2026-12-31)

**Verdict: the core intervention still looks new, but the room around it has become smaller.** I found no paper that holds requests, labels and list counts fixed and breaks only the association between list type and label. That is what a search can show. It does not prove that no such paper exists.

**How to read this.** *Read* says how much of a paper was seen: **F** = the relevant passages of the full text, **A** = the abstract. *Conflict* is the risk that a reviewer sees our claim as already made. Dates are first versions.

## 1. Closest work

| Paper | Read | Question and method | Overlap | What ours adds | Conflict |
|---|---|---|---|---|---|
| **Tools Inside-Out**, Liang, [2612.35696](https://arxiv.org/abs/2612.35696), 2026-12-21 | F | Continues SFT with 500 near-miss refusals; swaps unrelated for look-alike tools in refusals | Shows that list construction in refusals can lower live calls (one arm: 66.4 to 64.4) | List alone predicts the label; only the association is changed; criterion and discrimination are separated | **Medium-high** for "list construction causes missed calls"; low for the association test |
| **When2Call**, Ross et al., NAACL 2025, [2504.18851](https://arxiv.org/abs/2504.18851), 2025-04-26 | F | Benchmark and training for when to call | Reports that randomly paired negatives make a model "too conservative". Earliest report of the harm found | The cause, tested by intervention | **Medium** |
| **Billah et al.**, [2612.47968](https://arxiv.org/abs/2612.47968), 2026-12-30 | F | Tool calling in Bangla, English and Banglish | List *length* alone predicts the call decision (92.8 %). Asks whether the adapters learned it | Cue in the training lists, at equal length, with an intervention | **Medium** for the list-only audit |
| **Zhang et al.**, [2610.26461](https://arxiv.org/abs/2610.26461), 2026-10-19 | F | Keeps or removes negative passages when fitting answerability readouts in QA | Same logic: vary the negatives, then separate threshold from ranking | Fine-tuned routers, label-dependent lists. **Their effect is on ranking, ours on I5 is on the criterion** | **Medium** (framing) |
| **Kovalenko and Redchych**, [2610.35981](https://arxiv.org/abs/2610.35981), 2026-10-26 | F | Small tool-calling agents | Notes that some lists were "always answered by a call in training" | The opposite harm (missed calls), and a controlled test | **Medium** (mechanism) |
| **Dong et al.**, [2610.15415](https://arxiv.org/abs/2610.15415), 2026-10-11 | F | Sensitivity against criterion in the decision to act | Same measurement idea | Applied to training data; the paper says it does not claim the method | **Medium** (method) |
| **TwIntent-Bench**, Wi et al., [2612.39366](https://arxiv.org/abs/2612.39366), 2026-12-23 | F | Benchmark with twin tools | Near-miss tools in both kinds of list | Training data, not evaluation | Low-medium |
| **Spurious Tool Use**, Yang et al., [2609.16268](https://arxiv.org/abs/2609.16268), 2026-09-14 | F | RL agents learn prompt cues | Shortcut in tool use | Cue in the candidate list under SFT | Low-medium |
| **Abdumalikov et al.**, [2403.01461](https://arxiv.org/abs/2403.01461) | A | Unanswerable passages in QA training | Closest QA mechanism | Tool routing; association isolated | Low-medium |
| **Tang et al.**, NeurIPS 2026 SLM-Agents workshop, 2026-12-13 | A | RL without decline examples loses abstention | Error trade under RL | Different start, different harm | Low |
| **Kochergin and Konovalov**, [2610.40966](https://arxiv.org/abs/2610.40966), 2026-10-29 | A | 28 to 72 % of contexts without the gold document still answer the question | Same label problem as our gold-removed lists | Supports our caveat | None |

Low conflict, not all cited: OSCAL (2611.40870), tool-call drift in distillation (2607.07050), over-refusal triggers (2603.11388), ToolMATH (2602.21265), The Reasoning Trap (ACL 2026), PORTS (2607.05441), DeclineCraft (2610.28340), ToolMenuBench (2606.15508).

## 2. What the paper may and may not claim

**May claim**
- Breaking only this association lowers missed calls, in two families with two seeds each.
- On I5 the effect is on a list-dependent criterion.
- The same request flips between two lists: the signature of the cue.
- One GRPO test of a conjecture by Dong et al., in one model.

**May not claim**
- "First" for balanced negatives, list-only audits, gold-removed evaluation, sensitivity against criterion, or "negatives cause under-calling".
- That hard negatives cause missed calls in general. In the full-data arm of Tools Inside-Out they do not.
- That negatives affect only the criterion. Zhang et al. and our own API-Bank result say otherwise.

**Sentence used in v3.3:** "We are not aware of prior work that holds requests, labels and list counts fixed and tests whether the association between list type and label causes missed calls on lists of unrelated tools."

## 3. Changes made in v3.3

- The novelty sentence is narrower.
- Four papers added: Billah et al., Zhang et al., Kochergin and Konovalov, Tang et al.
- Corrected descriptions of Tools Inside-Out (continued SFT, not RL), When2Call, Cacioli, Song et al. and Chen et al.
- Venues, pages or author lists corrected in seven entries.

## 4. Coverage and gaps

- **Searched:** 23 web searches; 32 arXiv queries; titles of about 9,500 papers in four 2026 ACL and EMNLP volumes; citations of seven papers.
- **Checked twice:** titles, authors and dates of 2612.47968, 2610.26461 and 2610.40966 against the arXiv API.
- **Not seen:** ICLR 2027 submissions and other OpenReview-only papers (access blocked), NeurIPS 2026 proceedings, EACL and AACL volumes, non-English work.
- **A title sweep misses ablations** inside papers with unrelated titles.
- **The field moves weekly.** One of the closest papers appeared one day before this review. Repeat the search on the day of submission.
