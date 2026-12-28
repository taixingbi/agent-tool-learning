#import "../lib.typ": *
= Tool-Description and Agent-Prompt Optimization <sec:input>

@tab:registered lists the registered primary and critical contrasts of the four input-side studies. @fig:levers places them next to the post-training and capability contrasts, and @fig:variants shows every variant.

#figure(
  table(
    columns: (auto, 1.9fr, auto, 1.1fr, auto, auto),
    align: (left, left, left, left, right, left),
    thline,
    table.header([*Study*], [*Registered contrast*], [*Router*], [*Δ joint, pp [95 % CI]*], [*Holm p*], [*Outcome*]),
    hline,
    [S1], [error-driven descriptions − original (primary)], [1.5B base], [+0.00 [−0.81, +0.81]], [—], [NO-GO],
    [], [error-driven − generic descriptions], [1.5B base], [+0.25 [−0.49, +0.99]], [—], [],
    [], [error-driven − original], [1.5B SFT], [−0.32 [−0.85, +0.25]], [—], [],
    hline,
    [S2], [gated modular skill (= P1) − P0 (primary)], [1.5B base], [−2.68 [−4.33, −1.02]], [0.005], [NO-GO],
    [], [error-driven rewrite − P0], [1.5B base], [−1.83 [−3.27, −0.39]], [0.048], [],
    [], [gated modular skill − P0], [1.5B SFT], [−1.41 [−2.15, −0.70]], [< 0.001], [],
    hline,
    [S3], [gated modular skill − P0 (primary)], [7B], [+0.21 [−0.81, +1.16]], [1.00], [B: robust, not improved],
    [], [interaction: (P4 − P0) on 7B − on 1.5B base], [7B vs 1.5B], [+2.89 [+1.06, +4.68]], [0.018], [],
    hline,
    [S4], [gated iterative self-optimized (= P0) − P0 (primary)], [7B], [+0.04 [0.00, +0.11]], [1.00], [NO-GO],
    [], [gated iterative − calibrated P0 (critical)], [7B], [−0.21 [−0.56, +0.14]], [1.00], [],
    [], [gated iterative − generic rewrite (critical)], [7B], [+0.39 [−0.53, +1.27]], [1.00], [],
    [], [self-optimized concise skill − P0], [7B], [+0.53 [−0.32, +1.37]], [1.00], [],
    [], [transferred 1.5B rewrite − P0 (vs gated iterative: −0.88)], [7B], [+0.92 [−0.07, +1.97]], [0.64#super[a]], [],
    thline,
  ),
  caption: [Registered input-side contrasts on UTRB-v1 (2,840 items, 568 request clusters). Minimum meaningful effect +3 pp in every study. Holm p values are given for the registered families of S2 (7 contrasts), S3 (9) and S4 (8); #super[a]Holm p of the registered contrast gated iterative − transferred rewrite. S1 used CI-based registered criteria without a Holm family; its secondary results are descriptive. #status[Registered screening.]],
) <tab:registered>


== Tool descriptions (S1)

*Primary result.* Rewriting 169 frequently implicated tool descriptions from error evidence changed the base model's joint accuracy by +0.00 pp [−0.81, +0.81]. The registered minimum effect lies well outside that interval, so the result is a powered null rather than an inconclusive one.

*Secondary results.*
- *Error feedback added nothing:* error-driven − generic rewriting was +0.25 [−0.49, +0.99].
- *The same library did not transfer to SFT* (−0.32).
- *It recovered none of SFT's gain:* the recovered fraction was 0.00 [−0.06, +0.06].
- *Held-out validation was worse:* on development validation items the error-driven library _lowered_ accuracy (−1.49 [−2.76, −0.24]).

*Mechanism: redistribution.* Rewritten tools attracted more calls. Items whose gold tool was rewritten gained (+11 pp), and items where a rewritten tool was only a distractor lost (−2 pp). Fixed and broken items were in exact balance (61 / 61).

== Agent-side prompts on the 1.5B checkpoints (S2)

*Every agent-side prompt lowered joint accuracy on both 1.5B checkpoints.* This includes the length-matched generic rewrite, which carried no task information (@fig:variants).
- *Base model:* the primary contrast was −2.68 pp [−4.33, −1.02]. Every variant's CI excluded zero (−1.58 to −2.68).
- *SFT checkpoint:* −0.92 to −1.51.

*What the prompts changed.* They raised base-model NO_CALL accuracy (+9.8 pp for P4) but cut forced-choice accuracy (−6.0 pp). The added system text degraded tool selection.

*The gated module editor accepted none of its six candidates.* The best candidate gained +0.39 pp on V2g, below the +0.5 pp gate. One edit raised NO_CALL by +3.6 pp, but at the cost of −1.0 pp correct tool and +1.8 pp missed calls. The final skill therefore equals P1, and the P4 / P1 pair is a same-prompt repeat that measures serving noise (−0.14 pp [−0.49, +0.25]).

#figure(
  image("../figures/fig3_input_side_variants.svg", width: 100%),
  caption: [All input-side variants by checkpoint (UTRB-v1, 2,840 items; Δ joint accuracy vs the same checkpoint's original descriptions or P0 prompt; 95 % CIs). The 26 variants share items, baselines and generators: they are not 26 independent experiments.],
) <fig:variants>

== Model-specific optimization on the 7B (S4) <sec:s4>

*Error profile.* On the feedback set the 7B's errors were dominated by over-calling: 515 of 720 errors (72 %) were unnecessary calls. NO_CALL accuracy was 37.5 %, while correct tool was 83.0 % and forced choice 87.5 %.

*Behaviour of the 7B as its own optimizer.* Shown this profile, its one-shot rewrites mostly added rules about tool precision. One of them (Q1) even instructed "Only choose NO_CALL if no tool fits the request at all".

*The gated iterative editor (Q3) accepted none of nine single-rule candidates* (@tab:s4loop). The rules aimed at over-calling did help on NO_CALL, but every one moved the call threshold:
- NO_CALL accuracy rose by 4.7–7.7 pp;
- missed calls rose by 2.4–3.6 pp and correct-tool accuracy fell by 1.4–1.9 pp;
- forced choice barely moved (−0.1 to −0.75 pp).

No rule improved both sides of the trade-off. Under the registered rule Q3 is therefore P0, and the primary contrast measures run-to-run repeatability: 1 item fixed, 0 broken.

#figure(
  table(
    columns: (auto, 2.2fr, auto, auto, auto, auto, auto),
    align: (left, left, right, right, right, right, right),
    thline,
    table.header([*Target*], [*Candidate rule (verbatim)*], [*Δ joint*], [*Δ NO_CALL*], [*Δ correct*], [*Δ missed*], [*Gate*]),
    hline,
    [over-calling], ["Only select a tool if it clearly matches the user request."], [+0.31], [+5.62], [−1.60], [+2.46], [fail],
    [over-calling], ["Ensure all listed tools match the request topic and scope."], [+0.24], [+4.73], [−1.39], [+2.35], [fail],
    [over-calling], ["Ensure all selected tools directly match the user request."], [+0.63], [+7.69], [−1.92], [+3.63], [fail],
    [missed calls], ["Consider all tools that could partially match the request before choosing NO_CALL."], [−0.55], [+0.30], [−0.85], [+0.21], [fail],
    [missed calls], ["Consider all provided tools even if a specific answer seems obvious."], [0.00], [−1.18], [+0.43], [−0.64], [fail],
    [missed calls], ["Consider tools that could partially match the request if no exact match is found."], [−0.39], [−0.59], [−0.32], [+0.11], [fail],
    [wrong tool], ["Ensure the chosen tool matches the user's intent and request details."], [+0.16], [+2.96], [−0.85], [+1.28], [fail],
    [wrong tool], ["Ensure the selected tool matches the user's intent and request details."], [+0.24], [+3.25], [−0.85], [+1.39], [fail],
    [wrong tool], ["Ensure the chosen tool matches the user's intent and request type."], [+0.08], [+1.78], [−0.53], [+0.53], [fail],
    thline,
  ),
  caption: [The nine Q3 candidates generated by the 7B, evaluated on the gate set V2g (1,274 items; paired differences vs P0 in pp). Gate: Δ joint ≥ +0.5 and no protected metric worse by more than 1 pp (0.5 pp for invalid outputs). A null edit passes the joint part of the gate about 24 % of the time (paired SE ≈ 0.7 pp), so the gate's protection rests on the protected metrics. #status[Registered procedure; development data.]],
) <tab:s4loop>

*One-shot arms on UTRB-v1.* All registered one-shot arms were within ±1 pp of P0 with CIs including zero (@tab:registered):
- Q1 +0.18;
- Q2 +0.53;
- the transferred 1.5B rewrite +0.92;
- the generic rewrite −0.35.

*A flaw in the generic-rewrite control.* Its text contains the protocol sentence twice: the optimizer's reply already ended with it, and the registered builder appended it again. The registered content checks did not test for repetition, and the prompt was frozen as generated. Contrasts against this control include the duplication.

== An established reflective optimizer: GEPA (E2) <sec:gepa>

S1–S4 used optimizers we built. E2 added an established one: GEPA @agrawal2026gepa, run with its official implementation (`gepa` 0.1.4) and preregistered before the run.

*Setup:*
- *What was optimized:* only the 7B's agent-owned routing instructions. Tool names, descriptions, candidate sets, the output protocol and decoding were frozen.
- *Reflection model:* the 7B itself.
- *Metric:* the per-item routing decision, scored 1 if correct.
- *Data:* feedback from O2m. GEPA's own selection set was 300 items of V2g. A request-disjoint 974-item part of V2g (V2g-H), which GEPA never saw, was used only for a registered deployability check.
- *Budget:* 5,004 metric calls, within the range of the GEPA paper; \$0 external cost.

*Leakage controls.*
- *Default meta-prompt:* with GEPA's default meta-prompt, the 7B pasted training requests and tool names into 23 of 24 proposed prompts.
- *Registered replacement:* one paragraph of the meta-prompt was replaced by a generality constraint, and a content check rejected candidates with tool names, copied 5-grams, digits or short quoted values. With these, 171 of 200 proposals were usable.

*Selection versus held-out data (@fig:gepa).*
- *Selection set:* GEPA's best candidate beat P0 by +1.3 pp (+4 items), the maximum over 11 candidates.
- *Held-out data:* every candidate GEPA ranked above the seed was −1.0 to −2.1 pp below P0 on V2g-H, and three of the four broke the NO_CALL tolerance.
- *The registered arm:* the deployability rule therefore selected the seed, and *the registered GEPA arm is P0*.
- *Screening on UTRB-v1:* GEPA − calibrated P0 = −0.25 [−0.60, +0.11]; GEPA − a clean length-matched generic control = +0.28 [−0.42, +0.95]; Holm p = 1.00 for all six registered contrasts.
- *GEPA-native:* GEPA's own unfiltered choice (candidate 8, descriptive) was −0.42 [−1.51, +0.67] against P0, with lower call-score AUROC (−0.014 [−0.027, −0.002]) and +1.0 pp invalid outputs.
- *Registered outcome:* NO-GO, for this configuration only.

#figure(
  image("../figures/fig10_gepa_selection_vs_heldout.svg", width: 100%),
  caption: [Joint accuracy of GEPA candidates relative to P0 on GEPA's own selection set (300 items), on held-out validation items (974) and, for GEPA's native choice, on UTRB-v1 (2,840 items; request-clustered 95 % CI). Gains on the selection set reverse on held-out data. #status[Registered screening (E2).]],
) <fig:gepa>

*A template defect.* The registered replacement paragraph mentioned "a fixed final sentence … appended automatically". Every accepted candidate then told the router to append a sentence to its answer, which cost +0.4 to +1.2 pp in invalid outputs.
- *Consequences:* the E2 result bounds this configuration, not GEPA. A corrected template, a stronger reflection model and more seeds are untested (@sec:limitations).
- *The lesson:* reflective optimizers for routing prompts need explicit leakage controls and a validation set separate from the optimizer's own selection set.

== Independent confirmation of the input-side results (E1)

The preselected input-side arms were evaluated once on the sealed confirm3 set (@sec:e1, @tab:confirm3):
- 7B: the self-optimized prompt Q2, the transferred prompt P3T, the clean control QC2 and the frozen threshold P0-Cal;
- 1.5B base: the S1 description library L3 and the S2 prompt P3.

*All six contrasts are confirmed nulls.*
- *Range:* they lie between −0.50 and +0.50 pp, and every 95 % upper bound is at most +1.41 pp, below the preregistered +3 pp minimum meaningful effect. None is inconclusive.
- *Versus UTRB-v1:* every contrast moved towards zero. The S2 prompt's significant harm on UTRB-v1 (−1.83) became −0.14, but its mechanism replicated: NO_CALL +7.4, correct tool −7.6, forced choice −3.9.
- *GEPA:* the deployed GEPA arm is P0, so its confirm3 contrast is zero by construction. GEPA-native, reported descriptively, was −0.64 [−1.64, +0.32].
