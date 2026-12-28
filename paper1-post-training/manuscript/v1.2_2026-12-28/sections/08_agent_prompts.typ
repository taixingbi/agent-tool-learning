#import "../lib.typ": *
= Agent-Side Prompt Optimization <sec:prompts>

== Agent prompts on the 1.5B checkpoints

*Every agent-side prompt lowered joint accuracy on both 1.5B checkpoints* on the development benchmark. This includes the length-matched generic rewrite, which carried no task information (@fig:variants).
- *Base model:* the primary contrast was −2.68 pp [−4.33, −1.02]. Every variant's CI excluded zero (−1.58 to −2.68).
- *SFT checkpoint:* −0.92 to −1.51.

*What the prompts changed.* They raised base-model NO_CALL accuracy (+9.8 pp for P4) but cut forced-choice accuracy (−6.0 pp). The added system text degraded tool selection.

*The gated module editor accepted none of its six candidates.*
- *Best candidate:* it gained +0.39 pp on the gate set, below the +0.5 pp threshold.
- *Trade-off:* one edit raised NO_CALL by +3.6 pp, but at the cost of −1.0 pp correct tool and +1.8 pp missed calls.
- *Result:* the final skill therefore equals P1, and the P4 / P1 pair is a same-prompt repeat that measures serving noise (−0.14 pp [−0.49, +0.25]).

#figure(
  image("../figures/fig3_input_side_variants.svg", width: 100%),
  caption: [All input-side variants by checkpoint (UTRB-v1, 2,840 items; Δ joint accuracy vs the same checkpoint's original descriptions or P0 prompt; 95 % CIs). The 26 variants share items, baselines and generators: they are not 26 independent experiments. #status[Registered screening.]],
) <fig:variants>

== Transfer to the 7B <sec:transfer>

*Capability changed robustness, not effectiveness.* Run unchanged on the 7B, the six prompts generated for the 1.5B did not improve routing: the primary contrast was +0.21 pp [−0.81, +1.16], and all arms ranged from −0.56 to +0.88. They were, however, significantly less harmful than on the 1.5B base model.
- *Interaction.* (P4 − P0) on the 7B minus (P4 − P0) on the 1.5B base was +2.89 pp [+1.06, +4.68] (Holm $p = 0.018$), and every arm's interaction was positive.
- *Mechanism.* On the 7B the prompts cost almost no tool discrimination (forced choice −0.62 pp, against −5.99 pp on the 1.5B base).
- *Remaining losses.* These fell on ambiguous (−3.4 pp) and high-density (−2.9 pp) items.

The 1.5B's harm is model-dependent; the prompts' lack of benefit is not.

*Capability versus post-training on identical items.*
- *7B over 1.5B base:* with the same prompt on UTRB-v1, the 7B outperformed the 1.5B base by +11.9 pp [+9.7, +14.3].
- *7B versus SFT:* no difference from the 1.5B SFT router was detected (7B − SFT −1.6 pp [−3.6, +0.5]); this is not an equivalence result. Across the stored runs of the two models the estimate lies between −1.48 and −1.65 pp, and every interval includes zero. On forced choice the 7B was slightly worse than SFT (−2.6 pp [−5.0, −0.2]).

With two checkpoints of one family, these comparisons do not identify a causal effect of model size.

== Model-specific optimization on the 7B <sec:s4>

*Error profile.* On the feedback set the 7B's errors were dominated by over-calling: 515 of 720 errors (72 %) were unnecessary calls. NO_CALL accuracy was 37.5 %, while correct tool was 83.0 % and forced choice 87.5 %.

*Behaviour of the 7B as its own optimizer.* Shown this profile, its one-shot rewrites mostly added rules about tool precision. One of them (Q1) even instructed "Only choose NO_CALL if no tool fits the request at all".

*The gated iterative editor (Q3) accepted none of nine single-rule candidates* (@app:gate). The rules aimed at over-calling did help on NO_CALL, but every one moved the call threshold:
- NO_CALL accuracy rose by 4.7–7.7 pp;
- missed calls rose by 2.4–3.6 pp and correct-tool accuracy fell by 1.4–1.9 pp;
- forced choice barely moved (−0.1 to −0.75 pp).

No rule improved both sides of the trade-off. Under the registered rule Q3 is therefore P0, and the primary contrast measures run-to-run repeatability: 1 item fixed, 0 broken.

*One-shot arms on UTRB-v1.* All registered one-shot arms were within ±1 pp of P0, with CIs including zero (@tab:registered):
- Q1 +0.18;
- Q2 +0.53;
- the transferred 1.5B rewrite +0.92;
- the generic rewrite −0.35.

*The 7B's own optimizer was no better than transfer.* The transferred 1.5B rewrite had the largest point estimate. It scored nominally higher than the 7B-specific gated arm (−0.88 [−1.90, +0.07], Holm 0.64).

*A flaw in the generic-rewrite control.* Its text contains the protocol sentence twice: the optimizer's reply already ended with it, and the registered builder appended it again. The registered content checks did not test for repetition, and the prompt was frozen as generated. Contrasts against this control include the duplication; the GEPA study added a clean control (QC2).

*Independent confirmation.* On confirm3, Q2, the transferred rewrite P3T, the clean control QC2 and the calibrated P0-Cal were all confirmed nulls against P0, as was the 1.5B error-driven prompt P3 (@sec:confirm3).
