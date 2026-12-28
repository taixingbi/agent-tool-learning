// Paper 1 -- E2 evidence supplement to manuscript v1.0 (D-103). v1.0 is not modified.
// Compile:  python -c "import typst; typst.compile('supplement.typ', output='supplement.pdf')"
// Every number traces to results/E2_analysis.json, E2_optimization_log.json, E2_post_log.json,
// E2_gepan_matched_call_rate.json (descriptive) or reports/E2_GEPA_*.md.

#set document(title: "Supplement E2: An Established Prompt Optimizer (GEPA) as a Baseline for Agent Tool Routing")
#set page(paper: "us-letter", margin: (x: 1in, y: 1in), numbering: "1")
#set text(font: "Libertinus Serif", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 0.95em)
#set heading(numbering: "S1.1")
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.8em, text(size: 12.5pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.6em, text(size: 11pt, weight: "bold", it))
#show figure.caption: it => align(left, text(size: 9pt, it))
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: image): set figure(placement: auto)
#set table(stroke: none, inset: (x: 4pt, y: 2.6pt))
#show table: set text(size: 8.6pt)
#show link: set text(fill: rgb("#1f4e9c"))
#set figure(numbering: n => "S" + str(n))

#import "lib.typ": *

#align(center)[
  #text(size: 15pt, weight: "bold")[Supplement E2: An Established Prompt Optimizer (GEPA)\ as a Baseline for Agent Tool Routing]
  #v(0.5em)
  #text(size: 10.5pt)[Anonymous authors]
  #v(0.2em)
  #text(size: 9pt, style: "italic")[Evidence supplement to manuscript v1.0 (2026-12-27). Screening evidence on a development-era benchmark; not independent confirmation. Not peer reviewed.]
]
#v(0.6em)

= Summary

Manuscript v1.0 reported a screening null for 26 input-side variants, but it had no established prompt optimizer. This supplement adds one. GEPA @agrawal2026gepa, a reflective prompt optimizer, was run with its official implementation (`gepa` 0.1.4).
- *Setup:* GEPA optimized only the agent-owned routing instructions of Qwen2.5-7B-Instruct. The same model served as the reflection model.
- *Budget:* 5,004 metric calls, within the range the GEPA paper used.
- *What GEPA found:* its best candidate beat the original prompt (P0) by +1.3 pp on GEPA's own 300-item selection set.
- *Held-out validation:* every candidate was _below_ P0 on 974 held-out validation items (−1.0 to −2.1 pp).
- *The registered arm:* the registered validation-only deployability rule therefore selected the seed prompt, which is identical to P0.
- *Screening on UTRB-v1:*
  - GEPA versus calibrated P0: −0.25 pp [−0.60, +0.11];
  - GEPA versus a clean generic control: +0.28 pp [−0.42, +0.95];
  - GEPA's own unfiltered best candidate versus P0: −0.42 pp [−1.51, +0.67], with lower call-score separation and more invalid outputs.

The registered outcome is *NO-GO for this configuration*. It is not a claim that GEPA, or prompt optimization in general, cannot help with tool routing (@sec:limits).

= Setup

#figure(
  table(
    columns: (1.25fr, 3fr),
    align: (left, left),
    thline,
    table.header([*Item*], [*Value*]),
    hline,
    [Implementation], [official `gepa` 0.1.4 (MIT), core `gepa.optimize` with a custom adapter; isolated, pinned environment; prompt rendering byte-identical to the evaluation environment],
    [Target and reflection model], [Qwen2.5-7B-Instruct (shared vLLM service; greedy routing decisions; reflection at temperature 0.6, top-p 0.95, top-k 20)],
    [Optimized text], [the agent-owned routing instructions only. Tool names, descriptions, candidate sets and order, the output protocol and decoding are frozen. The protocol sentence is appended exactly once],
    [Metric and feedback], [1 if the routing decision (tool or NO_CALL) is correct, else 0. Feedback shows the request, the relevant offered tools and a one-sentence verdict],
    [Search], [Pareto candidate selection, minibatch 3, strict-improvement acceptance, no merge, seed 0 (GEPA defaults)],
    [Meta-prompt], [GEPA's default, except that its "include niche and domain specific factual information" paragraph was replaced by a generality constraint (see text)],
    [Data], [feedback: O2m (2,026 items); GEPA selection set D_pareto: 300 items of V2g; deployability check: V2g-H (974 items, request-disjoint); screening: UTRB-v1 (2,840 items, 568 requests). The sealed confirm3 set was not read],
    [Budget], [5,000 metric calls (+ 402 in two smoke tests); registered extension to 9,500 not triggered; \$0 external cost],
    thline,
  ),
  caption: [E2 configuration, preregistered before the run. #status[All settings frozen and hashed before optimization.]],
) <tab:setup>

*Leakage controls.*
- *Default meta-prompt:* in a smoke test with GEPA's default meta-prompt, the 7B pasted training requests and tool names into 23 of 24 proposed prompts. Such request-specific memorization would inflate benchmark scores.
- *Replacement:* the registered meta-prompt replaces that one paragraph, and an adapter-level content check rejects candidates with tool names, copied 5-grams, digits or short quoted values. With these, 171 of 200 proposals were usable.
- *Residual defect:* the replacement paragraph's mention of "a fixed final sentence … appended automatically" led every accepted candidate to tell the router to append a sentence to its answer. We report this defect and its measured cost: invalid outputs +0.4 to +1.2 pp.

= Optimization and selection

GEPA made 200 reflection calls and accepted 11 candidates into its pool, in three lineages.
- *Ties dominate:* 76 % of usable proposals tied their parent on the three-item minibatch and were rejected.
- *Best candidate:* found at metric call 3,345. No better candidate appeared afterwards, so the registered extension did not fire.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto, auto, auto),
    align: (left, right, right, right, right, right, right, left),
    thline,
    table.header([*Candidate*], [*Tokens*], [*D_pareto Δ*], [*V2g-H Δ joint*], [*NO_CALL*], [*Correct tool*], [*Invalid*], [*Deployable*]),
    hline,
    [8 (GEPA-native)], [241], [+1.33], [−1.03], [−6.59], [+0.98], [+0.72], [no],
    [3], [193], [+0.33], [−2.05], [−4.26], [−1.26], [+0.72], [no],
    [6], [305], [+0.33], [−1.64], [−4.26], [−0.70], [+0.41], [no],
    [10], [190], [+0.33], [−1.64], [−0.39], [−2.10], [+1.23], [no],
    [0 (seed = P0)], [81], [0], [0], [0], [0], [0], [yes],
    thline,
  ),
  caption: [Validation-only deployability check, in GEPA's ranking order. Differences are versus P0 in percentage points. A candidate is deployable if NO_CALL accuracy, correct-tool accuracy and forced choice drop by ≤ 2 pp, missed calls rise by ≤ 2 pp, and invalid outputs rise by ≤ 1 pp. #status[Development data; GEPA never saw V2g-H.]],
) <tab:deploy>

#figure(
  image("figures/figS1_gepa_selection_vs_heldout.svg", width: 100%),
  caption: [Joint accuracy of GEPA candidates relative to P0 on GEPA's own selection set (300 items), on held-out validation items (974) and, for GEPA's native choice, on UTRB-v1 (2,840 items; request-clustered 95 % CI). Gains on the selection set reverse on held-out data.],
) <fig:reversal>

= Screening on UTRB-v1

#figure(
  table(
    columns: (2.2fr, auto, auto, 1.6fr),
    align: (left, right, right, left),
    thline,
    table.header([*Contrast (joint, pp)*], [*Δ [95 % CI]*], [*Holm p*], [*Note*]),
    hline,
    [C1 GEPA − P0 (primary)], [0.00 [0.00, 0.00]], [1.00], [identical prompt],
    [C2 GEPA − calibrated P0], [−0.25 [−0.60, +0.11]], [1.00], [critical],
    [C3 GEPA − S4 one-shot rewrite], [−0.18 [−1.20, +0.88]], [1.00], [],
    [C4 GEPA − S4 concise skill], [−0.53 [−1.37, +0.32]], [1.00], [],
    [C5 GEPA − clean generic control], [+0.28 [−0.42, +0.95]], [1.00], [critical],
    [C6 GEPA-Cal − calibrated P0], [0.00 [0.00, 0.00]], [1.00], [identical threshold],
    hline,
    [GEPA-native − P0], [−0.42 [−1.51, +0.67]], [—], [descriptive],
    [GEPA-native − P0 at matched call rate], [−0.95 [−1.97, +0.11]], [—], [descriptive],
    thline,
    table.cell(colspan: 4)[Levels: P0 = GEPA 62.29; calibrated P0 62.54; clean control 62.01; GEPA-native 61.87. GEPA-native: NO_CALL −1.63, missed calls −1.71, invalid +1.02, exact-score AUROC 0.658 vs 0.673 (Δ −0.014 [−0.027, −0.002]).],
    thline,
  ),
  caption: [Registered contrasts on UTRB-v1 (2,840 items, 568 requests; 735 NO_CALL, 2,105 tool items). Paired request-clustered bootstrap, 4,000 resamples; Holm over C1–C6. #status[Registered screening; development-era benchmark; not confirmation.]],
) <tab:screen>

*Propensity versus discrimination.*
- *Registered arm:* the registered GEPA arm equals P0, so it changes neither propensity nor discrimination.
- *GEPA-native:* GEPA's native choice shifts propensity towards calling (fewer missed calls, more unnecessary calls). Its forced choice is unchanged or lower, and its call-vs-no-call separation is lower.
- *At a matched call rate:* it is −0.95 pp against P0. This matches the input-side pattern of the main manuscript: prompt changes move the call threshold, and calibrating P0's own call score does as well.

*Cost.*
- *Optimization:* 37 minutes, 4,917 routing requests (6.4 M prompt tokens) and 200 reflection requests (0.19 M tokens) on the shared 7B, at no external cost.
- *GEPA-native at inference:* 160 more system-prompt tokens per request and 66 % more output tokens (the appended sentence). That is +39 % median latency at concurrency 1.

= Limitations <sec:limits>

- *One configuration.* One seed, a 7B non-thinking reflector (the GEPA paper's open-model runs used Qwen3-8B), and a meta-prompt with a wording defect. A corrected template and a stronger reflection model are untested.
- *Weak learning signal.* With binary per-item scores and a minibatch of three, ties dominate GEPA's acceptance step. The task gives the optimizer little signal per iteration.
- *Screening only.* UTRB-v1 was inspected throughout the project, so E2 is screening evidence. Independent confirmation on the sealed confirm3 set is proposed but has not been run.

= Changes to the main manuscript (v1.1)

+ The input-side evidence now includes an established reflective optimizer, tested in one configuration. The "no established optimizer" limitation is replaced by the configuration limits above.
+ Add Tables @tab:deploy and @tab:screen to the input-side section, and @fig:reversal to the propensity discussion.
+ State the methodological lesson: GEPA-optimized routing prompts need explicit leakage controls, and a validation set separate from GEPA's own selection set.
+ Claims that must not be made: that GEPA does not work for tool routing; that prompt optimization is ineffective in general; or that E2 is confirmation.

#bibliography("references.bib", title: "References", style: "ieee")
