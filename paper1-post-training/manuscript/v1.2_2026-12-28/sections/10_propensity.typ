#import "../lib.typ": *
= Call Propensity versus Tool Discrimination <sec:propensity>

The diagnostics of @sec:decomp separate what each lever changes. @fig:scatter plots NO_CALL accuracy (propensity, and the call score's operating point) against forced-choice accuracy (discrimination) for every router with forced-choice predictions.

#figure(
  image("../figures/fig4_nocall_vs_forced.svg", width: 100%),
  caption: [NO_CALL accuracy versus forced-choice tool accuracy. (a) UTRB-v1 (735 NO_CALL / 2,105 tool items): all 26 input-side variants and the post-trained checkpoints. (b) confirm2 (1,525 / 1,520 items): post-trained checkpoints and the 7B. Prompt variants move horizontally, or down and to the right, on the same checkpoint. SFT moves the base model up. Hard-negative training moves SFT right on UTRB-v1 but not on confirm2, where SFT already abstains on genuine irrelevance. The frontier model is absent because forced choice was unavailable.],
) <fig:scatter>

*Prompts move the operating point.* Three studies tested whether the prompts' NO_CALL gains reflect better decisions. In each, thresholding the _unmodified_ model's call score at the prompt's development call rate reproduced the prompt's joint accuracy (@fig:propensity a):
- *1.5B base (agent-prompt study):* the matched P0 was _better_ than the prompt (−2.68 pp [−4.30, −1.13]), because the prompt also damaged tool choice.
- *7B, transferred prompts:* every arm − matched P0 was between −0.63 and +0.85, with all CIs including zero.
- *7B, self-optimized prompts:* between −0.56 and +0.88, with all CIs including zero.

The call-score AUROC confirms this. Across the six prompts on one checkpoint it ranged only from 0.58 to 0.60 (1.5B base), 0.63 to 0.65 (1.5B SFT) and 0.665 to 0.686 (7B, exact score). The largest prompt-induced improvement was +0.017 [+0.006, +0.027] (transfer study), with no operational gain.

#figure(
  image("../figures/fig5_propensity_vs_discrimination.svg", width: 100%),
  caption: [(a) Matched-call-rate contrasts on UTRB-v1 (2,840 items; 95 % CIs). Prompt arms are compared with their own checkpoint's P0 thresholded to the arm's development call rate (registered analyses of the agent-prompt, transfer and self-optimization studies). The two post-training rows come from a development-thresholded diagnostic: hard-negative SFT thresholded to SFT's call rate equals SFT, and SFT cannot reach HN-SFT by any threshold. (b) Call-score AUROC: the range over the six prompts on one checkpoint vs single post-trained checkpoints (top-20 first-token score unless marked exact).],
) <fig:propensity>

*Calibration is a strong, cheap baseline, but not a remedy for the 7B.*
- On the 7B the joint-optimal development threshold sat next to greedy (call rate 90.5 % vs 90.3 %). The calibrated P0 gained only +0.25 pp [−0.11, +0.60].
- The 7B's over-calling is therefore not a miscalibrated threshold on a good score: the score itself separates call from no-call poorly (AUROC 0.67).
- On the 1.5B, by contrast, a calibrated threshold on hard-negative SFT reproduced the best GRPO variant within 0.3 pp (@sec:post).

*Post-training changes the score.*
- *Hard-negative SFT* raised call-score AUROC on UTRB-v1 from 0.65 to 0.87, a change no prompt approached. At matched call rate it equalled SFT, so its accuracy gain is a better call _score_ plus a different operating point, not better tool choice.
- *SFT over base* is the one change that moved discrimination: forced choice rose from 65.9 to 82.4 % on UTRB-v1 and from 79.5 to 89.1 % on confirm2.
- *No later recipe improved forced choice beyond SFT on either benchmark.* All SFT-derived arms were within ±0.7 pp.

*Corrected versus introduced errors.* @fig:errors counts the items each change fixes and breaks.
- *Input-side changes nearly balance:* for example 93 fixed / 88 broken (7B, Q1) and 61 / 61 (1.5B, error-driven descriptions). They re-shuffle which items are right.
- *Model changes are lopsided:* 472 / 89 (SFT vs base) and 501 / 162 (7B vs 1.5B base).
- *Hard-negative SFT* fixed 518 items but broke 298, mostly tool items that it now refuses.

#figure(
  image("../figures/fig6_corrected_vs_introduced.svg", width: 100%),
  caption: [Items newly correct (corrected errors) and newly wrong (introduced errors) for each change relative to its reference (UTRB-v1, 2,840 items, joint-routing outcome).],
) <fig:errors>

*Measurement note.* The 7B rarely abstains, so the `NO_CALL` token falls outside the top-20 first-token alternatives on 35–45 % of items. The top-20 call score is then truncated to its floor. The exact score removed the truncation. It changed the 7B's P0 AUROC little (0.6725 exact vs 0.6682 top-20) but was needed for the matched-threshold analysis. The agent-prompt and transfer studies' AUROC values use the top-20 score.

== The split on independent data (confirm3) <sec:propensity3>

The same three instruments were registered for confirm3 (@tab:propensity3):
- forced choice;
- exact call-score AUROC;
- a matched-call-rate control. Here P0 is thresholded to each arm's *development* call rate, with the threshold fitted on P0's development rows, so nothing is fitted on confirm3.

#figure(
  table(
    columns: (1.6fr, auto, auto, auto, auto),
    align: (left, right, right, right, right),
    thline,
    table.header([*Arm vs reference (confirm3)*], [*Δ call rate*], [*Δ forced choice*], [*Δ AUROC*], [*Δ joint at matched call rate*]),
    hline,
    [7B Q2 − P0], [−0.82], [+0.09 [−0.82, +1.03]], [+0.000], [+0.41 [−0.45, +1.27]],
    [7B P3T − P0], [−2.36], [+0.27 [−0.60, +1.19]], [+0.003], [+0.86 [0.00, +1.68]],
    [7B QC2 − P0], [0.00], [+0.18 [−0.62, +1.01]], [−0.001], [+0.32 [−0.50, +1.09]],
    [7B GEPA-native − P0 (descr.)], [+1.59], [−0.09 [−1.29, +1.12]], [−0.001], [−0.95 [−1.91, −0.05]],
    [1.5B P3 − base], [−7.23], [−3.91 [−5.70, −2.23]], [−0.006], [—],
    [SFT − 1.5B base], [−5.41], [+13.91 [+10.83, +16.94]], [+0.051], [—],
    [GRPO-anchoring − SFT (descr.)], [−10.59], [−1.36 [−3.18, +0.45]], [−0.003], [—],
    [SFT − 7B P0], [+1.64], [+2.27 [−0.27, +4.78]], [+0.006], [—],
    thline,
  ),
  caption: [Propensity versus discrimination on confirm3 (2,200 items; 1,100 tool items for forced choice). Δ in pp, except AUROC (exact call score). Matched call rate: P0 thresholded to the arm's development call rate; the 1.5B base has no frozen development threshold. #status[Independent confirmation; GEPA-native and GRPO-anchoring descriptive.]],
) <tab:propensity3>

*What the confirm3 results show:*
- *Prompts move propensity only.* No 7B prompt changed forced choice detectably. The NO_CALL gains of Q2 (+1.1) and P3T (+2.2) came with fewer calls, and at a matched call rate no prompt gained more than +0.86 pp.
- *P3T's residual* (+0.86 [0.00, +1.68]) matches its UTRB-v1 value (+0.88 [−0.11, +1.90]) and a small AUROC gain (+0.003). It is real but far below a meaningful effect.
- *GEPA-native* was below P0 at its matched call rate on both UTRB-v1 and confirm3 (−0.95 each).
- *The 1.5B P3 prompt* was the only lever that moved forced choice, and it moved it *down*.
- *SFT* moved forced choice and AUROC by large amounts.
- *GRPO-anchoring* kept SFT-level discrimination (forced choice 90.4 vs 91.7) but abstained on 99.1 % of NO_CALL items and missed 20.0 % of tool items. This repeats the confirm2 finding that GRPO after SFT moves the call decision.

*Frozen thresholds do not transfer reliably* (analysed in @sec:robustness).
- *P0-Cal:* the 7B threshold fitted on development data equals greedy P0 on confirm3 (0.00 [−0.36, +0.36]).
- *SFT-Cal:* the SFT threshold fitted on confirm2, which added +3.4 pp there, cost −2.1 pp [−3.7, −0.6] on confirm3 (missed calls +10.7).
