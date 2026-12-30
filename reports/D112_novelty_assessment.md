# D-112 novelty assessment (Paper 1)

**Date:** 2026-12-30. **Basis:** `D112_literature_review.md`, including its coverage gap.

**Verdict:** moderate novelty. The paper is a controlled measurement study with one new observation, not a new method or a new framework. That fits Findings well and makes Main harder.

## Not novel, and not claimed

| Idea | Already in |
|---|---|
| Separating sensitivity from criterion for LLM decisions to act | Dong et al.; Cacioli; AgentAbstain |
| Aggregates hide action-class failures | ToolFailBench; Zhao et al.; hidden stratification |
| Hard-negative training can raise overall accuracy while live calls fall | Tools Inside-Out, in its tables and discussion |
| More refusal data trades against function calling | Hammer; Kovalenko and Redchych |
| GRPO can raise accuracy while one error type rises | TRUST's baseline |
| Rankings depend on prevalence | Brabec et al. and earlier work |

## What we can defend as new

| Contribution | Strength | Main risk |
|---|---|---|
| **Attribution on matched items** of five common interventions to selection, call discrimination or propensity, with registered contrasts | solid | "careful but unsurprising" |
| **Replication** of the missed-call regression in three families and several sets, with matched-rate and forced-choice controls | solid | Tools Inside-Out reports the pattern first |
| **List dependence:** with request and gold fixed, hard-negative models miss the call on the random list and make it on the hard list in 122–148 of 414 pairs, with 1–2 the other way | **most novel, very large effect** | found post hoc |
| **The training-list label cue** as a candidate cause, with a cheap check | novel as far as we found | correlational; MetaTool does not fit |
| **GRPO's mirror-image trade**, tested with propensity controls | useful; answers a question Dong et al. leave open | one model, sparse reward signal |

## Consequences for the paper

1. The abstract and introduction disclaim the decomposition and lead with attribution, replication and list dependence.
2. Tools Inside-Out and Kovalenko and Redchych are named as closest to the main finding, with what each already shows.
3. Tools Inside-Out appeared nine days ago. Reviewers may treat it as concurrent, but the paper does not rely on that.
4. The one experiment that would raise novelty most is a causal test: retrain with negatives mined identically for both classes. If missed calls fall, the mechanism becomes the headline.
