#import "../lib.typ": *
= Model Capability and Prompt Transfer <sec:capability>

*Capability changed robustness, not effectiveness.* Run unchanged on the 7B, the six prompts optimized (in practice, generated) for the 1.5B did not improve routing: the primary contrast was +0.21 pp [−0.81, +1.16], and all arms ranged from −0.56 to +0.88. They were, however, significantly less harmful than on the 1.5B base model.
- *Interaction.* (P4 − P0) on the 7B minus (P4 − P0) on the 1.5B base was +2.89 pp [+1.06, +4.68] (Holm $p = 0.018$), and every arm's interaction was positive.
- *Mechanism.* On the 7B the prompts cost almost no tool discrimination (forced choice −0.62 pp, against −5.99 pp on the 1.5B base).
- *Remaining losses.* These fell on ambiguous (−3.4 pp) and high-density (−2.9 pp) items.

*The 1.5B's harm is model-dependent; the prompts' lack of benefit is not.*

*Model-specific optimization did not change this.*
- *Error profile.* The 7B's dominant error was over-calling (@sec:s4).
- *Self-optimization.* Used as its own optimizer, it produced either rewrites that did not target that error or single rules that shifted the threshold.
- *No arm beat* P0, the calibrated P0 or the generic rewrite.
- *Transfer versus self-optimization.* The transferred 1.5B rewrite had the largest point estimate (+0.92 [−0.07, +1.97]). It scored nominally higher than the 7B-specific gated arm (−0.88 [−1.90, +0.07], Holm 0.64), so the 7B's own optimizer was no better than transfer.

*Capability versus post-training.* On identical UTRB-v1 items with the same prompt:
- *The 7B outperformed the 1.5B base* by +11.9 pp [+9.7, +14.3].
- *No difference from the 1.5B SFT router was detected on UTRB-v1* (−1.6 pp [−3.6, +0.5]); this is not an equivalence result. On forced choice it was slightly worse than SFT (−2.6 pp [−5.0, −0.2]).
- *On confirm2,* SFT − 7B was +0.2 pp [−1.7, +2.1]: no difference detected. This is not an equivalence test.
- *On confirm3,* SFT − 7B was +2.7 pp [+1.0, +4.4]: a small difference was detected, on seen tools (@sec:e1).

With two checkpoints of one family, these comparisons do not identify a causal effect of model size.
