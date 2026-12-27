#import "../lib.typ": *
= Call Propensity versus Tool Discrimination <sec:propensity>

The diagnostics of @sec:decomp separate what each lever changes. @fig:scatter plots NO_CALL accuracy (propensity, and the call score's operating point) against forced-choice accuracy (discrimination) for every router with forced-choice predictions.

#figure(
  image("../figures/fig4_nocall_vs_forced.svg", width: 100%),
  caption: [NO_CALL accuracy versus forced-choice tool accuracy. (a) UTRB-v1 (735 NO_CALL / 2,105 tool items): all 26 input-side variants and the post-trained checkpoints. (b) confirm2 (1,525 / 1,520 items): post-trained checkpoints and the 7B. Prompt variants move horizontally, or down and to the right, on the same checkpoint. SFT moves the base model up. Hard-negative training moves SFT right on UTRB-v1 but not on confirm2, where SFT already abstains on genuine irrelevance. Kimi is absent because forced choice was unavailable.],
) <fig:scatter>

*Prompts move the operating point.* Three studies tested whether the prompts' NO_CALL gains reflect better decisions. In each, thresholding the _unmodified_ model's call score at the prompt's development call rate reproduced the prompt's joint accuracy (@fig:propensity a):
- *1.5B base (S2):* the matched P0 was _better_ than the prompt (−2.68 pp [−4.30, −1.13]), because the prompt also damaged tool choice.
- *7B, transferred prompts (S3):* every arm − matched P0 was between −0.63 and +0.85, with all CIs including zero.
- *7B, 7B-specific prompts (S4):* between −0.56 and +0.88, with all CIs including zero.

The call-score AUROC confirms this. Across the six prompts on one checkpoint it ranged only from 0.58 to 0.60 (1.5B base), 0.63 to 0.65 (1.5B SFT) and 0.665 to 0.686 (7B, exact score). The largest prompt-induced improvement was +0.017 [+0.006, +0.027] (S3), with no operational gain.

#figure(
  image("../figures/fig5_propensity_vs_discrimination.svg", width: 100%),
  caption: [(a) Matched-call-rate contrasts on UTRB-v1 (2,840 items; 95 % CIs). Prompt arms are compared with their own checkpoint's P0 thresholded to the arm's development call rate (registered analyses in S2–S4). The two post-training rows come from a development-thresholded diagnostic: hard-negative SFT thresholded to SFT's call rate equals SFT, and SFT cannot reach HN-SFT by any threshold. (b) Call-score AUROC: the range over the six prompts on one checkpoint vs single post-trained checkpoints (top-20 first-token score unless marked exact).],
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

*Measurement note.* The 7B rarely abstains, so the `NO_CALL` token falls outside the top-20 first-token alternatives on 35–45 % of items. The top-20 call score is then truncated to its floor. S4's exact score removed the truncation. It changed the 7B's P0 AUROC little (0.6725 exact vs 0.6682 top-20) but was needed for the matched-threshold analysis. The earlier S2 and S3 AUROC values use the top-20 score.
