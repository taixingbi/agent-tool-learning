#import "../lib.typ": *
= Generalization and Confirmation Results <sec:generalization>

== Registered confirmation on confirm2

confirm2 was evaluated once, after a freeze of 30 methods, their thresholds, the analysis code and five contrasts (@tab:confirm2).
- *Confirmed:* SFT's improvement over the base model (+16.4 pp).
- *Refuted:* the hard-negative advantage that UTRB-v1 had suggested. It was significant in the _opposite_ direction.
- *Small gain:* the best GRPO variant gained a small, significant +1.7 pp over its hard-negative SFT start. Its forced choice was unchanged (88.6 vs 88.1), so the gain is a call-decision shift towards calling (missed calls 28.2 → 20.5 %).
- *No difference detected:* SFT against the 7B and against the frontier model.

#figure(
  table(
    columns: (2.1fr, auto, auto, 1.1fr),
    align: (left, right, right, left),
    thline,
    table.header([*Registered contrast (joint, pp)*], [*Δ [95 % CI]*], [*Holm*], [*UTRB-v1 counterpart*]),
    hline,
    [C1 SFT − 1.5B base], [+16.35 [+14.38, +18.42]], [rejected], [+13.5],
    [C2 calibrated HN-SFT − calibrated SFT], [−4.99 [−6.96, −3.02]], [rejected], [+7.7 (reversed)],
    [C3 best GRPO variant − its HN-SFT start], [+1.71 [+0.82, +2.63]], [rejected], [+1.0],
    [C4 SFT − 7B], [+0.23 [−1.67, +2.07]], [not rejected], [+1.5],
    [C5 SFT − Kimi K3.1], [−1.12 [−3.12, +0.79]], [not rejected], [−5.5],
    hline,
    table.cell(colspan: 4)[Levels: base 65.5; SFT 81.9 (3 seeds 82.6 ± 0.6; forced 89.2 ± 0.1); calibrated SFT 85.3; HN-SFT 80.3; GRPO from base 72.2 ± 2.1 (3 seeds); 7B 81.7; Kimi 83.0 (correct tool 95.6 vs SFT 88.0; NO_CALL 70.5 vs 75.9).],
    thline,
  ),
  caption: [Registered contrasts on confirm2 (3,045 items, 609 requests; 1,525 NO_CALL, 1,520 tool items). Request-clustered bootstrap with 10,000 resamples; Holm over five at $alpha = 0.05$. A sensitivity analysis with all 610 requests changes no conclusion. #status[Independent confirmation; single run per model.]],
) <tab:confirm2>

== Why the hard-negative result reversed

The two benchmarks construct NO_CALL differently (@sec:data).
- *UTRB-v1* offers request-matched "plausible" tools on NO_CALL items. On these items, the tools models call are as similar to the request as the correct tools are on tool items: bge-m3 cosine about 0.60–0.63 versus 0.61–0.64.
- *Who learned to abstain there.* Only models trained on the same construction did: hard-negative SFT and its GRPO descendants.
- *confirm2* uses genuine irrelevance rows. There, plain SFT already abstains on 75.9 % of NO_CALL items, against 13 % on UTRB-v1.
- *Over-abstention.* The hard-negative models abstain _too_ often on confirm2: correct tool 66.6 %, missed calls 28.2 %.

@fig:generalization shows the resulting re-ranking. The hard-negative and GRPO-variant arms led UTRB-v1 by 7–8 pp. On confirm2:
- the hard-negative SFT arms fell below SFT (80.2–80.4 % vs 81.9 %), the 7B and the frontier model;
- the GRPO variants started from them were only level with SFT and the 7B (81.1–81.9 %);
- all of them trailed the calibrated SFT (85.3 %).

Their UTRB-v1 gain was agreement with one abstention convention, not a transferable improvement in deciding when to call.

#figure(
  image("../figures/fig9_utrb_vs_confirm2.svg", width: 100%),
  caption: [Joint and NO_CALL accuracy of every method evaluated on both UTRB-v1 (2,840 items, development-era) and confirm2 (3,045 items, sealed). Methods are sorted by UTRB-v1 joint accuracy. Because NO_CALL is constructed differently, absolute levels are not comparable across the two sets; rankings within a set are.],
) <fig:generalization>

== What generalizes

Four findings agree across the development benchmark, the independent confirmation sets and the lexically easy Paper-1 split:
+ *SFT supplies discrimination.* SFT − base is large on all three sets: +7.1 pp on Paper-1 confirm, +13.5 on UTRB-v1, +16.4 on confirm2.
+ *No later recipe improves forced choice beyond SFT.* On confirm2 every SFT-derived arm was within ±0.5 pp of SFT's 89.1 %. GRPO from base was −6.8 pp [−8.7, −4.9].
+ *GRPO after SFT moves only the call decision.* It adds ≤ 1.7 pp, with no forced-choice change.
+ *The frontier model leads on tool selection but over-calls.*
  - Hard-distractor track of the Paper-1 split: Kimi 90.7 % vs SFT 76.8 %.
  - Correct tool on confirm2: 95.6 % vs 88.0 %.
  - Its NO_CALL accuracy was lower than SFT's on both sets (95.0 vs 98.3 on the Paper-1 split; 70.5 vs 75.9 on confirm2).

The input-side studies were never evaluated on a sealed set. confirm3 remains sealed, so none of their conclusions has independent confirmation (@sec:limitations).
