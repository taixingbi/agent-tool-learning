#import "../lib.typ": *
= Independent Confirmation <sec:confirmation>

== Registered confirmation on confirm2

confirm2 was evaluated once, after a freeze of 30 methods, their thresholds, the analysis code and five contrasts (@tab:confirm2).
- *Confirmed:* SFT's improvement over the base model (+16.4 pp).
- *Refuted:* the hard-negative advantage that UTRB-v1 had suggested. It was significant in the _opposite_ direction.
- *Small gain:* the best GRPO variant gained a small, significant +1.7 pp over its hard-negative SFT start. Its forced choice was unchanged (88.6 vs 88.1), so the gain is a call-decision shift towards calling (missed calls 28.2 → 20.5 %).
- *No difference detected:* SFT against the 7B and against the frontier model (Kimi K3.1).

#figure(
  table(
    columns: (2.1fr, auto, auto, 1.1fr),
    align: (left, right, right, left),
    thline,
    table.header([*Registered contrast (joint, pp)*], [*Δ [95 % CI]*], [*Holm*], [*UTRB-v1 counterpart*]),
    hline,
    [SFT − 1.5B base], [+16.35 [+14.38, +18.42]], [rejected], [+13.5],
    [calibrated HN-SFT − calibrated SFT], [−4.99 [−6.96, −3.02]], [rejected], [+7.7 (reversed)],
    [best GRPO variant − its HN-SFT start], [+1.71 [+0.82, +2.63]], [rejected], [+1.0],
    [SFT − 7B], [+0.23 [−1.67, +2.07]], [not rejected], [+1.5],
    [SFT − frontier model (Kimi K3.1)], [−1.12 [−3.12, +0.79]], [not rejected], [−5.5],
    hline,
    table.cell(colspan: 4)[Levels: base 65.5; SFT 81.9 (3 seeds 82.6 ± 0.6; forced 89.2 ± 0.1); calibrated SFT 85.3; HN-SFT 80.3; GRPO from base 72.2 ± 2.1 (3 seeds); 7B 81.7; frontier model 83.0 (correct tool 95.6 vs SFT 88.0; NO_CALL 70.5 vs 75.9).],
    thline,
  ),
  caption: [Registered contrasts on confirm2 (3,045 items, 609 requests; 1,525 NO_CALL, 1,520 tool items). Request-clustered bootstrap with 10,000 resamples; Holm over five at $alpha = 0.05$. A sensitivity analysis with all 610 requests changes no conclusion. #status[Independent confirmation; single run per model.]],
) <tab:confirm2>

== Registered confirmation on confirm3 <sec:confirm3>

confirm3 was evaluated once, after a freeze of ten arms, two thresholds, the analysis code and nine contrasts (@tab:confirm3). The decision rules are in @sec:stats.
- *Arms:* the six preselected input-side arms, SFT, the 1.5B base, the prompted 7B and GRPO-anchoring (descriptive).
- *Completeness:* every arm completed one pass of 2,200 items with no missing, skipped or duplicate rows.
- *Decision rules, preregistered:*
  - *confirmed null:* the 95 % upper bound is below the +3 pp minimum meaningful effect (MME);
  - *confirmed positive:* Δ ≥ +3 pp with CI > 0, Holm < 0.05, protected metrics within 2 pp, and a gain over the calibrated reference;
  - otherwise *inconclusive*.

#figure(
  table(
    columns: (2.2fr, auto, auto, 1.25fr),
    align: (left, right, right, left),
    thline,
    table.header([*Registered contrast (joint, pp)*], [*Δ [95 % CI]*], [*Holm p*], [*Verdict*]),
    hline,
    [7B self-optimized skill Q2 − P0], [+0.36 [−0.55, +1.27]], [1.00], [confirmed null],
    [7B transferred rewrite P3T − P0], [+0.50 [−0.41, +1.36]], [1.00], [confirmed null],
    [7B frozen threshold P0-Cal − P0], [0.00 [−0.36, +0.36]], [1.00], [confirmed null],
    [7B clean control QC2 − P0], [+0.32 [−0.50, +1.09]], [1.00], [confirmed null],
    [1.5B base + error-driven descriptions L3 − base], [−0.50 [−1.82, +0.77]], [1.00], [confirmed null],
    [1.5B base + error-driven prompt P3 − base], [−0.14 [−1.68, +1.41]], [1.00], [confirmed null],
    [SFT − 1.5B base], [+16.18 [+13.91, +18.45]], [< 0.001], [difference detected],
    [SFT − 1.5B base + L3], [+16.68 [+14.36, +19.00]], [< 0.001], [difference detected],
    [SFT (1.5B) − 7B P0 (secondary)], [+2.73 [+1.05, +4.36]], [0.015], [difference detected#super[b]],
    hline,
    table.cell(colspan: 4)[Levels (joint / NO_CALL / correct tool / forced choice): 7B P0 90.2 / 94.8 / 85.5 / 89.5; 1.5B base 76.7 / 78.1 / 75.4 / 77.8; SFT 92.9 / 94.8 / 91.0 / 91.7; GRPO-anchoring 87.4 / 99.1 / 75.6 / 90.4; 7B GEPA-native 89.5 / 92.5 / 86.6 / 89.4. Descriptive: GEPA-native − P0 −0.64 [−1.64, +0.32]; GRPO-anchoring − SFT −5.55 [−7.77, −3.41]; frozen SFT threshold − SFT −2.14 [−3.73, −0.59]; both frozen thresholds, SFT − 7B, +0.59 [−1.23, +2.32].],
    thline,
  ),
  caption: [Registered contrasts on confirm3 (2,200 items, 440 requests; 1,100 NO_CALL, 1,100 seen-tool items). Request-clustered paired bootstrap with 10,000 resamples (seed 104001); Holm over nine at $alpha = 0.05$; MME +3 pp. The last three contrasts are reported as difference detected or not detected, never as equivalence. #super[b]Not robust to the post hoc exclusion of familiar-gold tool requests (@sec:robustness). #status[Independent confirmation; one pass per arm; evaluated once.]],
) <tab:confirm3>

*Input side.* All six input-side contrasts are confirmed nulls, and none is inconclusive. @fig:e1 compares every contrast with its development and confirm2 counterparts.

*Post-training.* SFT's gain over the base model (+16.2) matches confirm2 (+16.4), and adding the error-driven description library to the base model does not narrow it (+16.7). Forced choice rose by +13.91 [+10.83, +16.94].

*SFT − 7B (secondary; label-dependent).* This is the one registered result that differs from the earlier sets. No difference was detected on UTRB-v1 (+1.65 [−0.39, +3.70]) or on confirm2 (+0.23 [−1.67, +2.07]). On confirm3 the registered contrast is +2.73 [+1.05, +4.36].
- *Mechanism:* the difference comes from tool items. The 7B misses more calls (6.6 vs 2.5 %), and SFT picks the correct tool more often (+5.5 pp). NO_CALL accuracy is identical (94.8 %), and the forced-choice difference is not detected (+2.27 [−0.27, +4.78]).
- *Size:* the point estimate is below the MME. With both models at their frozen thresholds the difference is +0.59 [−1.23, +2.32].
- *Familiar tools:* confirm3's tool requests are all seen-tool, and 87 % have a gold tool that occurs in SFT's training data. The 7B was not trained on these tools.
- *Robustness:* @sec:robustness shows that the difference is not detected once those requests are excluded, and that errors in a few labels could reverse it.

We therefore read this result only as "on confirm3 the fine-tuned 1.5B router at least matched the prompted 7B". It is not evidence that the smaller model is better, and it is not a headline finding.

#figure(
  image("../figures/fig11_e1_confirmation.svg", width: 100%),
  caption: [The nine registered confirm3 contrasts on the development benchmark (UTRB-v1), confirm2 (post-training contrasts only) and confirm3 (request-clustered 95 % CIs). The dashed line marks the +3 pp minimum meaningful effect. Absolute levels differ between sets because NO_CALL is constructed differently; contrasts are comparable.],
) <fig:e1>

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

Five findings agree across the development benchmark, the independent confirmation sets and the lexically easy Paper-1 split:
+ *The evaluated static input-side methods did not improve routing.* Every input-side contrast on confirm3 had a 95 % upper bound ≤ +1.41 pp. On UTRB-v1 no variant improved with a CI excluding zero.
+ *SFT supplies discrimination.* SFT − base is large on all four sets: +7.1 pp on Paper-1 confirm, +13.5 on UTRB-v1 (+13.4 in a second stored run), +16.4 on confirm2 and +16.2 on confirm3, where forced choice rose by +13.9.
+ *No later recipe improves forced choice beyond SFT.* On confirm2 every SFT-derived arm was within ±0.5 pp of SFT's 89.1 %. GRPO from base was −6.8 pp [−8.7, −4.9].
+ *GRPO after SFT moves only the call decision.* On confirm2 it added ≤ 1.7 pp, with no forced-choice change. On confirm3, GRPO-anchoring kept SFT-level forced choice but over-abstained (−5.5 pp joint).
+ *The frontier model leads on tool selection but over-calls.*
  - Hard-distractor track of the Paper-1 split: Kimi 90.7 % vs SFT 76.8 %.
  - Correct tool on confirm2: 95.6 % vs 88.0 %.
  - Its NO_CALL accuracy was lower than SFT's on both sets (95.0 vs 98.3 on the Paper-1 split; 70.5 vs 75.9 on confirm2).

The SFT − 7B comparison is not on this list: it was not detected on two sets and is fragile on the third. The input-side screening studies covered more variants than confirm3 did; only the six preselected arms have independent confirmation (@sec:limitations).
