#import "../lib.typ": *
= Tool-Description Optimization <sec:input>

@tab:registered lists the registered primary and critical screening contrasts of the four input-side studies that generated their own arms. The GEPA study is reported in @sec:gepa. @fig:levers places these contrasts next to the post-training and capability contrasts, and @fig:variants shows every variant.

#figure(
  table(
    columns: (auto, 1.9fr, auto, 1.1fr, auto, auto),
    align: (left, left, left, left, right, left),
    thline,
    table.header([*Study*], [*Registered contrast*], [*Router*], [*Δ joint, pp [95 % CI]*], [*Holm p*], [*Outcome*]),
    hline,
    [Descriptions], [error-driven descriptions − original (primary)], [1.5B base], [+0.00 [−0.81, +0.81]], [—], [NO-GO],
    [], [error-driven − generic descriptions], [1.5B base], [+0.25 [−0.49, +0.99]], [—], [],
    [], [error-driven − original], [1.5B SFT], [−0.32 [−0.85, +0.25]], [—], [],
    hline,
    [Agent prompts], [gated modular skill (= P1) − P0 (primary)], [1.5B base], [−2.68 [−4.33, −1.02]], [0.005], [NO-GO],
    [], [error-driven rewrite P3 − P0], [1.5B base], [−1.83 [−3.27, −0.39]], [0.048], [],
    [], [gated modular skill − P0], [1.5B SFT], [−1.41 [−2.15, −0.70]], [< 0.001], [],
    hline,
    [Transfer], [gated modular skill − P0 (primary)], [7B], [+0.21 [−0.81, +1.16]], [1.00], [robust, not improved],
    [], [interaction: (P4 − P0) on 7B − on 1.5B base], [7B vs 1.5B], [+2.89 [+1.06, +4.68]], [0.018], [],
    hline,
    [7B self-optimization], [gated iterative Q3 (= P0) − P0 (primary)], [7B], [+0.04 [0.00, +0.11]], [1.00], [NO-GO],
    [], [gated iterative − calibrated P0 (critical)], [7B], [−0.21 [−0.56, +0.14]], [1.00], [],
    [], [gated iterative − generic rewrite (critical)], [7B], [+0.39 [−0.53, +1.27]], [1.00], [],
    [], [self-optimized concise skill Q2 − P0], [7B], [+0.53 [−0.32, +1.37]], [1.00], [],
    [], [transferred rewrite P3T − P0 (vs gated iterative: −0.88)], [7B], [+0.92 [−0.07, +1.97]], [0.64#super[a]], [],
    thline,
  ),
  caption: [Registered input-side screening contrasts on UTRB-v1 (2,840 items, 568 request clusters). Minimum meaningful effect +3 pp in every study. Holm p values are for the registered families: agent prompts (7 contrasts), transfer (9) and 7B self-optimization (8). #super[a]Holm p of the registered contrast gated iterative − transferred rewrite. The description study used CI-based registered criteria without a Holm family; its secondary results are descriptive. #status[Registered screening.]],
) <tab:registered>

== Results

*Primary result.* Rewriting 169 frequently implicated tool descriptions from error evidence changed the base model's joint accuracy by +0.00 pp [−0.81, +0.81]. The registered minimum effect lies well outside that interval, so the result is a powered null rather than an inconclusive one.

*Secondary results.*
- *Error feedback added nothing:* error-driven − generic rewriting was +0.25 [−0.49, +0.99].
- *The same library did not transfer to SFT* (−0.32).
- *It recovered none of SFT's gain:* the recovered fraction was 0.00 [−0.06, +0.06].
- *Held-out validation was worse:* on development validation items the error-driven library _lowered_ accuracy (−1.49 [−2.76, −0.24]).

*Mechanism: redistribution.* Rewritten tools attracted more calls. Items whose gold tool was rewritten gained (+11 pp), and items where a rewritten tool was only a distractor lost (−2 pp). Fixed and broken items were in exact balance (61 / 61).

*Independent confirmation.* On confirm3 the error-driven descriptions changed the 1.5B base model's joint accuracy by −0.50 pp [−1.82, +0.77], a confirmed null (@sec:confirm3).
