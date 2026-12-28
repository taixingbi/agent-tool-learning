#import "../lib.typ": *
= Evaluation of an Established Reflective Optimizer (GEPA) <sec:gepa>

The other input-side studies used optimizers we built. The GEPA study added an established one: GEPA @agrawal2026gepa, run with its official implementation and preregistered before the run. The configuration is in @app:config.

*Setup.*
- *What was optimized:* only the 7B's agent-owned routing instructions. Tool names, descriptions, candidate sets, the output protocol and decoding were frozen.
- *Reflection model:* the 7B itself.
- *Metric:* the per-item routing decision, scored 1 if correct.
- *Data:* feedback from the feedback set. GEPA's own selection set was 300 items of the gate set. A request-disjoint 974-item part of the gate set, which GEPA never saw, was used only for a registered deployability check.
- *Budget:* 5,004 metric calls, within the range of the GEPA paper; no external cost.

*Leakage controls.*
- *Default meta-prompt:* with GEPA's default meta-prompt, the 7B pasted training requests and tool names into 23 of 24 proposed prompts.
- *Registered replacement:* one paragraph of the meta-prompt was replaced by a generality constraint, and a content check rejected candidates containing tool names, copied 5-grams, digits or short quoted values. With these controls, 171 of 200 proposals were usable.

*Selection versus held-out data (@fig:gepa).*
- *Selection set:* GEPA's best candidate beat P0 by +1.3 pp (+4 items), the maximum over 11 candidates.
- *Held-out data:* every candidate GEPA ranked above the seed was −1.0 to −2.1 pp below P0 on the held-out items, and three of the four broke the NO_CALL tolerance.
- *The registered arm:* the deployability rule therefore selected the seed, so *the registered GEPA arm is P0*.
- *Screening on UTRB-v1:* GEPA − calibrated P0 = −0.25 [−0.60, +0.11]; GEPA − a clean length-matched generic control = +0.28 [−0.42, +0.95]; Holm p = 1.00 for all six registered contrasts.
- *GEPA-native:* GEPA's own unfiltered choice (descriptive) was −0.42 [−1.51, +0.67] against P0, with lower call-score AUROC (−0.014 [−0.027, −0.002]) and +1.0 pp invalid outputs.
- *Registered outcome:* NO-GO, for this configuration only.

#figure(
  image("../figures/fig10_gepa_selection_vs_heldout.svg", width: 100%),
  caption: [Joint accuracy of GEPA candidates relative to P0 on GEPA's own selection set (300 items), on held-out validation items (974) and, for GEPA's native choice, on UTRB-v1 (2,840 items; request-clustered 95 % CI). Gains on the selection set reverse on held-out data. #status[Registered screening.]],
) <fig:gepa>

*A template defect.* The registered replacement paragraph mentioned "a fixed final sentence … appended automatically". Every accepted candidate then told the router to append a sentence to its answer, which cost +0.4 to +1.2 pp in invalid outputs.
- *Consequences:* the result bounds this configuration, not GEPA. A corrected template, a stronger reflection model and more seeds are untested (@sec:limitations).
- *Lesson:* reflective optimizers for routing prompts need explicit leakage controls and a validation set separate from the optimizer's own selection set.

*Independent confirmation.* GEPA's registered arm is P0, so its confirm3 contrast is zero by construction. GEPA-native, reported descriptively, was −0.64 [−1.64, +0.32] against P0 on confirm3, and −0.95 [−1.91, −0.05] at a matched call rate.
