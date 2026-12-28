#import "../lib.typ": *
= Introduction <sec:intro>

Tool-using language-model agents route before they act. Given a user request and a set of available tools, the agent must decide whether any tool should be called and, if so, which one. Parameter generation, execution and multi-step planning all depend on this decision. Tool-use benchmarks report that routing errors, both wrong tools and unnecessary calls, remain common even for strong models @qin2024toolllm @patil2025bfcl @huang2024metatool @ross2025when2call @sun2026when2tool.

An agent developer who does not own the tools has three levers to improve routing:
+ *Tool descriptions.* Rewrite or restructure the descriptions the model reads @qu2025draft @bodner2026decision.
+ *Agent instructions.* Optimize the agent-owned system prompt or a reusable "routing skill", by hand or with an automatic prompt optimizer @pryzant2023protegi @yang2024opro @khattab2024dspy @agrawal2026gepa.
+ *Model post-training.* Change the model's parameters with supervised fine-tuning (SFT) or reinforcement learning @liu2024apigen @qin2024toolllm @qian2025toolrl @zhang2026tooln1.

The first two are cheap, reversible and need no training infrastructure, and recent reflective prompt optimizers report results competitive with reinforcement learning @agrawal2026gepa. The third is costlier, but it can change what the model is able to distinguish. Practitioners need to know which lever to pull for which failure.

The closest work takes one of three forms:
- comparing prompt optimization and fine-tuning for small models on generic narrow tasks @spiegelhalter2026finetuning;
- comparing optimizers for tool descriptions @bodner2026decision;
- optimizing agent prompts and tool schemas jointly @ghoshal2026jtpro.

To our knowledge, no study compares all three levers on identical routing items, with controls that separate a real improvement from a change in how often the model calls a tool.

This paper reports such a comparison for _single-decision tool routing_: the router outputs exactly one candidate tool name or `NO_CALL`. We use Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct as routers @qwen2024qwen25. Every arm is evaluated on the same 2,840 development-benchmark items. The main post-training contrasts and the preselected input-side arms were then evaluated once each on independent sealed sets. We organize the study around four research questions:

- *RQ1 (effectiveness).* How effective are tool-description optimization, agent-prompt optimization and model post-training for single-decision tool routing?
- *RQ2 (mechanism).* Do the observed effects reflect better tool discrimination, or only changes in call propensity?
- *RQ3 (capability and transfer).* How do model capability and cross-model prompt transfer affect prompt-optimization outcomes?
- *RQ4 (robustness and trade-offs).* How robust are the conclusions to label uncertainty and evaluation-set construction, and what are the compute and cost trade-offs?

== Main findings

These findings are summarized in @fig:levers.
+ *The evaluated input-side methods did not achieve a meaningful gain (RQ1).*
  - *Screening:* across five preregistered screening studies on a development benchmark, no tool-description or agent-prompt variant improved joint routing accuracy with a confidence interval excluding zero. This includes an established reflective optimizer (GEPA) in one configuration.
  - *Confirmation:* on an independent sealed set, evaluated once, none of the six preselected input-side arms reached the preregistered +3 pp minimum meaningful effect. Every 95 % upper bound was at most +1.41 pp.
+ *Input-side methods moved the call threshold, not discrimination (RQ2).*
  - *No discrimination gain:* none improved forced-choice tool selection.
  - *Threshold-equivalent:* the `NO_CALL` gains they produced are reproduced by thresholding the unmodified model's own call score at the same call rate.
  - *Mix-dependent:* their effect on joint accuracy therefore depends on how many `NO_CALL` items the evaluation contains.
+ *Post-training changed discrimination (RQ1, RQ2).*
  - *SFT:* it improved the 1.5B router by +16.4 and +16.2 pp on two independent sealed sets, mostly through forced-choice discrimination. On the set with unseen tools, the gain was similar for unseen and seen tools.
  - *SFT versus GRPO:* SFT beat GRPO at matched training compute in every seed pair. GRPO after SFT moved only the call decision, consistent with saturation of the binary reward.
+ *The central conclusions are robust; one secondary result is not (RQ4).*
  - *Robust:* in post hoc sensitivity analyses on stored predictions, the SFT gain and the input-side nulls survive ambiguity and exposure exclusions and hypothetical label noise of up to 20 %.
  - *Fragile:* a small registered advantage of the fine-tuned 1.5B over the prompted 7B (+2.7 pp) is confined to tool requests whose gold tool occurs in SFT's training data, and a handful of label errors could reverse it. We report it as "at least matched", not as superiority.

== Secondary observations

These observations are reported below, but they are not headline claims:
- *Capability changed robustness, not effectiveness (RQ3).* Agent prompts harmed the 1.5B on the development benchmark but not the 7B, and neither transfer nor the 7B's self-optimization made them useful.
- *Abstention gains were construction-specific.*
  - *Reversal:* a hard-negative training gain on the development benchmark (+7.7 pp) reversed on an independent set (−5.0 pp).
  - *Non-transfer:* frozen call thresholds helped, did nothing or hurt depending on how `NO_CALL` items were constructed.

#figure(
  image("../figures/fig1_lever_overview.svg", width: 100%),
  caption: [Each lever's effect on joint routing accuracy relative to its own baseline on the development benchmark UTRB-v1 (2,840 items, paired request-clustered 95 % confidence intervals). The input-side contrasts sit near zero or below, and the model changes are an order of magnitude larger. The hard-negative contrast is specific to the development benchmark (@sec:confirmation). #status[Registered screening and descriptive results; development data.]],
) <fig:levers>

== Contributions

We do not propose a new optimization algorithm. Our contributions are empirical and methodological:
+ *A controlled comparison of three optimization levels.* Tool descriptions, agent instructions and model parameters are compared for routing on identical items, with registered decision rules, generic-rewrite controls and calibrated-threshold controls.
+ *An attribution protocol built from established diagnostics.* Forced choice, call-score AUROC, a development-fitted call threshold and matched-call-rate comparisons are each standard in selective prediction and tool-use evaluation @geifman2017selective @huang2024metatool. We combine them, with registration, to attribute each lever's effect to call propensity or to discrimination. We also report an exact full-vocabulary call score, because a common top-$k$ approximation is truncated on 35–45 % of 7B items.
+ *Independent, preregistered confirmation with a sensitivity analysis.* Each sealed set was evaluated once. The robustness analyses were frozen before they were run, and they test the conclusions against ambiguity, exposure and label noise without human relabelling.
+ *Controlled evidence on SFT versus GRPO for tool selection.* This extends concurrent findings that SFT supplies most of the gain in function calling @liang2026toolsinsideout, with multi-seed replication, compute matching and a reward-saturation analysis.
+ *Evidence that conclusions about abstention depend on how `NO_CALL` items are constructed.* That `NO_CALL` training data shape the call / abstain trade-off is known @ross2025when2call @lin2025hammer. We show that a method ranking and a threshold's effect can reverse between evaluation sets that differ in `NO_CALL` construction.

== Scope

We evaluate a single routing decision. We do not evaluate parameter generation, tool execution, multi-step planning or multi-agent orchestration, and nothing here should be read as a claim about them.
- *Input side:* the results concern static optimization of one decision with the optimizers and configurations we tested. They do not show that prompt optimization is ineffective in general.
- *Post-training:* the results do not show that small post-trained models generally outperform larger or frontier models, nor that GRPO is generally inferior to SFT.
- *Labels:* all labels are rule-derived and have not been validated by humans (@sec:limitations).
