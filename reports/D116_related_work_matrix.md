# D-116 related-work matrix

Date: 2026-12-31. Details, quotations and limitations: [deep literature review](D116_deep_literature_review.md) (section numbers in the last column).
**Depth:** F = main text read in full; P = partly; A = abstract only. **Conflict** = how much the paper limits our novelty claim.

## A. Tool calling: closest papers

| Paper | Question | Training intervention | List tied to label? | Control for the list | Missed calls | Main finding | What stays distinct in ours | Depth | Conflict | § |
|---|---|---|---|---|---|---|---|---|---|---|
| Tools Inside-Out, Liang (2612.35696) | Calls to look-alike tools | Continued SFT with 500 look-alike refusals; DPO and GRPO as comparisons | Yes, in refusals (inferred) | One unrelated tool swapped for a look-alike, refusals only | Yes | Refusal improves; empty answers on live calls rise from about 3 to 42 of 1,351 | Both labels; list-only audit; unrelated-list test; criterion analysis; opposite direction | F | **High-medium** | 4.1 |
| Small agents, Kovalenko & Redchych (2610.35981) | Choice by topic, not function | LoRA with near-miss declines | Topic match always called (stated) | None: requests, class share and lists change together | Partly | Irrelevance 75.0 to 89.6 | Mirror-image error; cue readable without the request; matched arms | F | **High-medium** | 4.7 |
| Billah et al. (2612.47968) | Tool calls in three registers | QLoRA versions | Length predicts the call (92.8 %) | List-length rule | Yes | Learned caution becomes missed calls | Content, not length; an intervention | F | **Medium-high** (audit) | 4.5 |
| Spurious Tool Use, Yang et al. (2609.16268) | RL agents call for the wrong reason | GRPO with planted cue, association 50 to 100 % | No lists | Cue strength varied | No | Strong associations induce wrong calls | Natural cue, SFT, missed calls | F | Medium | 4.2 |
| When2Call, Ross et al. (NAACL 2025) | When not to call | SFT and preference training | Same list, new question | – | In words | Random-pair negatives make the model "too conservative" | A cause, a test, numbers | F | Medium | 4.3 |
| Sensitivity or Criterion?, Dong et al. (2610.15415) | Two components of acting | Steering, distillation, SFT | No lists | Matched directions | As criterion | Labels move both components | Data-side cause; lists | F | Medium | 4.4 |
| TwIntent-Bench, Wi et al. (2612.39366) | Look-alike tools | SFT with and without look-alikes | Look-alikes under both labels | Replacement for all labels | Yes | Look-alikes in training help on unable items | Association varied | F | Low-medium | 4.8 |
| Hammer, Lin et al. (ICLR 2025) | Reliance on names | Masking; share of irrelevance data | Length in the released data | – | As accuracy | Calls fall as irrelevance data grow | List kind, not share | F | Medium-low | 4.9 |
| In-context registries, Liu & Ding (2612.15508) | Refusal after fine-tuning | SFT rounds, DPO | Cue in names | Second model pair | – | Each fix moves the model to a new surface cue | Cue among candidates | F | Medium-low | 5 |
| SABEval, Liu et al. (ACL 2026) | False calls by structure | None | – | Structural counterfactuals | – | False calls from 0.16 to 41.9 % | Missed calls; training cause | F | Low-medium | 5 |
| To Call or Not to Call, Shi et al. (NeurIPS 2026) | Over-calling | None | – | – | – | A positive offset toward calling | Data-side cause | F | Low-medium | 5 |
| Repair, Not Improvement, Lee (2608.13959) | Constrained decoding and abstention | None | Notes unmatched lists in MetaTool | Paired requests | – | Threshold shift versus repair of output | Training | F | Low-medium | 5 |
| The Answer Is Always First, Lee (2612.17348) | Gold position in MetaTool | None | Gold first in 995 of 995 | Ten positions | No | A query-blind policy scores 100; models do not use it | List content; whether to call; exploited after training | F | Low | 5.1 |
| BiasBusters, Blankenstein et al. (ICLR 2026) | Bias among equivalent APIs | Continued pre-training probe | – | Rotated order | No | Bias 0.25 to 0.38 | No option to decline there | F | Low | 5.2 |
| ToolGrad, Zhou et al. (Findings of ACL 2026) | Data generation | SFT | **Yes, by its stated recipe** | None | Not by list kind | Better tool use | Supplies a public instance of the asymmetry; our audit finds a moderate leak through correct tools only | P | None (evidence) | 6 |

## B. Outside tool calling: mechanism and theory

| Paper | Field | What it already shows | Matched intervention? | Cue readable without the input? | Decides answer or abstain? | Depth | Conflict | § |
|---|---|---|---|---|---|---|---|---|
| NEI-CAP, Qiu et al. (Findings of EMNLP 2026) | Fact verification | Construction of no-evidence items decides what a fine-tuned model learns; F1 on hard items 0.793 to 0.054 | Evidence of one class changes | In part (format) | Yes | F | **High** | 8.1 |
| FEVER, Thorne et al. (NAACL 2018) | Fact verification | Random evidence hurts recall of "not enough info" | Two sampling rules | No | Yes | P | **High** (idea) | 8.2 |
| Abdumalikov et al. (2403.01461) | QA | Random contexts teach relevance, not answerability | No: data are added | No | Yes | F | **High** (idea) | 4.10, 8.3 |
| SQuAD 2.0, Rajpurkar et al. (ACL 2018) | QA | Same paragraph for both classes, to block heuristics | Design rule | – | Yes | F | Medium-high | 8.4 |
| Chao et al. (NAACL 2018) | Visual QA | Answer options reveal the key; rebuilt decoys remove it | Decoys change | **Yes** | No | F | Medium-high | 8.5 |
| MuSiQue, Trivedi et al. (TACL 2022) | Multi-hop QA | Distractors from another pool reveal the gold paragraphs | Design rule | **Yes** | No | P | Medium-high | 8.6 |
| White & Zammarelli (1981) | Psychometrics | The answer set alone can reveal the key | – | **Yes** | No | A | Medium | 8.17 |
| DUD-E bias, Chen et al. (2019) | Drug discovery | Ligand-only model reaches AUC 0.98 through decoy selection | Decoys swapped | **Yes** | No | F | Medium | 8.7 |
| Zhang et al. (2610.26461) | QA readouts | With positives fixed, negatives change ranking too | Yes, for probes | – | Yes | F | Medium | 4.6 |
| Zhou et al. (2509.01476) | RAG refusal | Context mix in refusal tuning changes over-refusal | Labels change too | – | Yes | F | Medium | 8.9 |
| Logit correction, Liu et al. (ICLR 2023); TTLSA, Sun et al. (NeurIPS 2023) | Spurious correlation | If only P(label, attribute) changes, the remedy is an offset per attribute | Theory | – | – | P | **High** (interpretation) | 8.12 |
| Menon et al. (ICLR 2021) | Spurious correlation | Bias appears as structured shifts, fixable by thresholds per group | – | – | – | A + slides | **High** (interpretation) | 8.11 |
| Schwartz & Stanovsky (Findings of NAACL 2022) | Artefacts | Balancing one feature leaves others | Argument | – | – | F | Low-medium | 8.15 |
| When Hard Negatives Hurt, Zhang et al. (2606.01304) | Retrieval | Generated negatives are recognised by origin | – | Yes | No | P | Low-medium | 8.18 |

## C. The gap, feature by feature

| Feature | Tools Inside-Out | Small agents | Billah et al. | Spurious Tool Use | NEI-CAP | Abdumalikov | **Ours** |
|---|---|---|---|---|---|---|---|
| Input-blind predictor on training data | – | – | length | – | one subset | – | **content** |
| Cue arises from ordinary construction | yes | yes | yes | planted | yes | yes | **yes** |
| Requests and labels fixed across arms | yes | – | – | yes | yes | – | **yes** |
| Same kinds and numbers of context in both arms | – | – | – | – | – | – | **yes** |
| Both labels reassigned | – | – | – | – | – | – | **yes** |
| Error studied | missed calls | false calls | both | wrong tool | missed insufficiency | false answers | **missed calls** |
| Criterion and discrimination separated | – | – | – | – | in words | – | **yes** |
| More than one training seed | yes | – | – | – | yes | – | **two** |
| Human-checked labels | – | – | – | – | **yes** | – | not yet |

"–" means not found in the text we read. NEI-CAP is ahead of us on human adjudication and seeds.
