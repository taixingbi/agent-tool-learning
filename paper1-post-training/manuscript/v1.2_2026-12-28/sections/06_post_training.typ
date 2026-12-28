#import "../lib.typ": *
= SFT and GRPO Results <sec:post>

== SFT and GRPO on the Paper-1 split (independent confirmation)

@tab:replication reports the registered multi-seed replication on the fresh, sealed Paper-1 confirm split (primary composite of 1,388 items; the 300 hard-distractor items are reported separately).
- *SFT and GRPO both improved on the base model in every seed.*
- *SFT outperformed GRPO in every seed pair.*
- *The SFT advantage survived compute matching.* With GRPO given 17 % more GPU time, SFT still led by +3.1 pp.
- *At equal prompt exposure the difference was small and unresolved* (+0.7 pp [−0.3, +1.7]). SFT used 9.5× less GPU time in that comparison.
- *GRPO after SFT changed accuracy by less than 1 pp* (equivalence test, 90 % CI [−0.79, −0.14]).

#figure(
  table(
    columns: (1.6fr, auto, auto, 1.3fr),
    align: (left, right, right, left),
    thline,
    table.header([*Registered contrast (joint accuracy, pp)*], [*Δ*], [*95 % CI*], [*Verdict*]),
    hline,
    [SFT − base], [+7.08], [[+5.69, +8.57]], [pass, every seed],
    [GRPO (from base, 150 steps) − base], [+4.23], [[+3.15, +5.36]], [pass, every seed],
    [SFT − GRPO], [+2.86], [[+1.95, +3.79]], [pass, every seed pair],
    [SFT − GRPO at matched GPU time (0.35 vs 0.41 GPU-h)], [+3.12], [[+2.16, +4.13]], [pass],
    [SFT − GRPO on the same 1,200 prompts], [+0.72], [[−0.29, +1.73]], [inconclusive],
    [(SFT→GRPO) − SFT], [−0.43], [90 %: [−0.79, −0.14]], [equivalent within ±1 pp],
    hline,
    table.cell(colspan: 4)[Levels (seed mean ± SD): base 90.2; SFT 97.3 ± 0.5; GRPO 94.4 ± 0.5; GRPO 300 steps 95.5 (1 seed); SFT→GRPO 97.3 (1 seed); frozen 7B 94.5.],
    thline,
  ),
  caption: [Post-training of Qwen2.5-1.5B on the sealed Paper-1 confirm split (primary composite, 1,388 items). Holm over the first five contrasts; the last is a two one-sided tests (TOST) equivalence test with margin ±1 pp. #status[Independent confirmation.]],
) <tab:replication>

*Training efficiency.* One GRPO step cost 5.8× one SFT step: each rollout is generated, then scored by the reference and policy models. GRPO's development accuracy was still rising slowly at 300 steps (1.21 GPU-h), but remained below SFT after 125 steps (0.09 GPU-h) (@fig:compute).

#figure(
  image("../figures/fig2_sft_vs_grpo_compute.svg", width: 62%),
  caption: [SFT versus GRPO (from base) on development data as a function of training compute: Paper-1 dev primary composite (620 items), Qwen2.5-1.5B, LoRA, one consumer GPU. Development data were used for selection. The independent result is the matched-compute contrast in @tab:replication.],
) <fig:compute>

*Why GRPO adds little after SFT: reward saturation.* With a binary reward, only rollout groups that contain both correct and incorrect samples carry a non-zero advantage. We sampled 8 completions at $T = 1$ for every one of the 3,000 GRPO pool prompts and every development item.
- *Base start.* The share of informative ("mixed") groups was 39.5 %, or 3.2 informative groups per step.
- *During GRPO from base.* The share fell to 7.6 % by step 300.
- *SFT start.* It was 10.8 % at the SFT checkpoint, where 87.5 % of prompts were already answered correctly in all eight samples.
- *Policy movement.* During GRPO from SFT, 88 % of groups had zero variance, and the KL divergence stayed 10–20× below that of GRPO from base: the policy barely moved.

This is a mechanism for the null SFT→GRPO result in our setting. We do not claim it holds for other reward designs.

== The unified development benchmark (UTRB-v1)

@tab:utrb summarizes the main post-trained checkpoints on UTRB-v1. Four results stand out:
+ *SFT gave a large gain over the base model:* +13.5 pp joint and +16.5 pp forced choice. The 3-seed SFT forced-choice accuracy was 82.5 ± 0.3.
+ *GRPO from base stayed far below SFT* (forced 70.8 ± 0.6 over 3 seeds). SFT→GRPO and filtered GRPO were within ±0.3 pp of SFT.
+ *Hard-negative SFT and the GRPO variants started from it raised joint accuracy by +7.3 to +8.3 pp over SFT.* Their NO_CALL accuracy was 65–74 %, against 13 % for SFT, while their forced choice was _not_ better than SFT's (−0.1 to −0.7 pp).
+ *Calibration alone reproduced much of the gain.* A development-fitted threshold on HN-SFT reached 71.9 %, within 0.3 pp of the best GRPO variant (72.2 %).

#figure(
  table(
    columns: (1.7fr, auto, auto, auto, auto, auto, 1.3fr),
    align: (left, right, right, right, right, right, left),
    thline,
    table.header([*Router (P0 prompt)*], [*Joint*], [*NO_CALL*], [*Correct tool*], [*Forced*], [*AUROC*], [*Δ joint vs SFT*]),
    hline,
    [1.5B base], [50.4], [14.0], [63.0], [65.9], [0.591], [−13.5 [−15.6, −11.4]],
    [1.5B SFT (seed 42; 3-seed forced 82.5 ± 0.3)], [63.8], [13.1], [81.6], [82.4], [0.652], [reference],
    [1.5B GRPO from base (150 steps)], [54.0], [10.5], [69.2], [70.4], [0.626], [−9.9 [−11.5, −8.2]],
    [1.5B SFT→GRPO], [64.1], [14.3], [81.5], [82.6], [0.655], [+0.3 [−0.1, +0.7]],
    [1.5B matched-control SFT], [60.4], [19.6], [74.6], [78.2], [0.603], [−3.5 [−4.9, −1.9]],
    [1.5B curriculum hard-negative SFT], [56.3], [3.7], [74.7], [76.9], [0.445], [−7.5 [−9.2, −5.8]],
    [1.5B hard-negative SFT (HN-SFT)], [71.6], [73.5], [70.9], [81.7], [0.866], [+7.8 [+4.4, +11.1]],
    [1.5B HN-SFT, calibrated], [71.9], [71.2], [72.2], [81.7], [—], [+8.1 [+4.7, +11.4]],
    [1.5B GRPO-uniform from HN-SFT], [72.2], [64.9], [74.7], [82.0], [0.859], [+8.3 [+5.3, +11.3]],
    [1.5B SFT, calibrated], [64.2], [28.4], [76.7], [82.4], [—], [+0.3 [−1.2, +1.9]],
    hline,
    [7B (no post-training)], [62.4], [20.7], [76.9], [79.8], [0.668], [−1.5 [−3.6, +0.6]],
    [Kimi K3.1 (frontier, API)], [69.4], [7.8], [90.9], [n/a], [n/a], [+5.5 [+3.4, +7.7]],
    [bge-m3 retrieval], [53.8], [5.2], [70.7], [72.5], [—], [−10.1 [−13.1, −7.0]],
    [BM25], [47.9], [0.0], [64.6], [—], [—], [−15.9 [−19.1, −12.8]],
    thline,
  ),
  caption: [Selected routers on UTRB-v1 (2,840 items; NO_CALL 735, tool 2,105; %). AUROC is that of the top-20 first-token call score. The full table of 30 methods is in the supplementary data. #status[Exploratory / descriptive: development-era benchmark, single seed unless stated.]],
) <tab:utrb>

The matched-call-rate diagnostic explains the hard-negative gain (@sec:propensity):
- Thresholding HN-SFT to SFT's call rate leaves no difference from SFT (+0.4 pp [−1.0, +1.8]).
- No threshold on SFT reaches HN-SFT's joint accuracy at HN-SFT's call rate (−9.8 pp [−12.2, −7.4]).

So hard-negative training improved the _call score_ (AUROC 0.65 → 0.87) on this benchmark, but not tool discrimination. The independent confirmation (@sec:confirmation) shows that this call-score improvement was specific to UTRB-v1's NO_CALL construction.
