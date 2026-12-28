#import "../lib.typ": *
= Introduction <sec:intro>

Tool-using language-model agents route before they act. Given a user request and a set of available tools, the agent must decide whether any tool should be called and, if so, which one. Parameter generation, execution and multi-step planning all depend on this decision. Tool-use benchmarks report that routing errors, both wrong tools and unnecessary calls, remain common even for strong models @qin2024toolllm @patil2025bfcl @huang2024metatool @ross2025when2call @sun2026when2tool.

An agent developer who does not own the tools has three levers to improve routing:
+ *Tool descriptions.* Rewrite or restructure the descriptions the model reads @qu2025draft @bodner2026decision.
+ *Agent instructions.* Optimize the agent-owned system prompt or a reusable "routing skill", by hand or with an automatic prompt optimizer @pryzant2023protegi @yang2024opro @khattab2024dspy @agrawal2026gepa.
+ *Model post-training.* Change the model's parameters with supervised fine-tuning or reinforcement learning @liu2024apigen @qin2024toolllm @qian2025toolrl @zhang2026tooln1.

The first two are cheap, reversible and need no training infrastructure, and recent reflective prompt optimizers report results competitive with RL @agrawal2026gepa. The third is costlier, but it can change what the model is able to distinguish. Practitioners need to know which lever to pull for which failure.

The closest work takes one of three forms:
- comparing prompt optimization and fine-tuning for small models on generic narrow tasks @spiegelhalter2026finetuning;
- comparing optimizers for tool descriptions @bodner2026decision;
- optimizing agent prompts and tool schemas jointly @ghoshal2026jtpro.

To our knowledge, no study compares all three levels on identical routing items, with controls that distinguish a real improvement from a shift in how often the model calls a tool.

This paper reports such a comparison for single-decision tool routing, the problem of outputting exactly one candidate tool name or `NO_CALL`. We use Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct as routers @qwen2024qwen25. Every arm is evaluated on the same 2,840 development-benchmark items. The main post-training contrasts and the preselected input-side arms were then each evaluated once on independent sealed sets. We organize the study around four research questions:

- *RQ1 (effectiveness).* How effective are tool-description optimization, agent-side prompt optimization and model post-training for single-decision tool routing?
- *RQ2 (mechanism).* Do observed improvements reflect better tool discrimination, or only changes in call propensity?
- *RQ3 (capability and transfer).* How do model capability and cross-model prompt transfer affect prompt-optimization outcomes?
- *RQ4 (trade-offs).* What are the accuracy, compute, latency and regression trade-offs of these approaches?

*Findings* (summarized in @fig:levers).
+ *Input-side optimization did not help (RQ1).*
  - *Screening:* across five preregistered screening studies, including an established reflective optimizer (GEPA) in one configuration, no tool-description or agent-prompt variant improved joint routing accuracy with a confidence interval excluding zero. Agent-prompt variants were consistently harmful on the 1.5B checkpoints in screening.
  - *Confirmation:* on an independent sealed set, evaluated once, every preselected input-side arm was a confirmed null. All six contrasts had a 95 % upper bound of at most +1.41 pp, below the preregistered +3 pp minimum meaningful effect. The 1.5B prompt's screening harm did not replicate on joint accuracy (−0.14 pp), although its damage to forced choice did.
+ *Prompts moved the call threshold, not discrimination (RQ2).* The NO_CALL gains that prompts did produce are reproduced by thresholding the unmodified model's own call score at the same call rate.
+ *Capability changed robustness, not effectiveness (RQ3).* The same prompts were harmless on the 7B, but neither transfer nor 7B-specific self-optimization made them useful.
+ *Post-training is the lever that changed discrimination (RQ1, RQ4).*
  - SFT gave large, replicated and independently confirmed gains, and it beat GRPO at matched compute. GRPO's binary reward saturates as the policy improves.
  - Hard-negative training raised accuracy on the development benchmark by teaching abstention on that benchmark's NO_CALL construction. Its advantage over SFT reversed on an independent confirmation set whose NO_CALL items were built differently.
  - *Against larger models:* a post-trained 1.5B router showed no detectable difference from the 7B or from a frontier model on joint accuracy in that confirmation. The frontier model selected tools far better and abstained less.
  - *On the newest set:* the post-trained 1.5B exceeded the prompted 7B by a small +2.7 pp [+1.0, +4.4], on tools seen in SFT training. Neither result is an equivalence or a general superiority claim.

#figure(
  image("../figures/fig1_lever_overview.svg", width: 100%),
  caption: [Each lever's effect on joint routing accuracy relative to its own baseline (UTRB-v1, 2,840 items, paired request-clustered 95 % CIs). Input-side primary contrasts sit near zero or below; model changes are an order of magnitude larger. The hard-negative contrast is development-specific (@sec:generalization).],
) <fig:levers>

*Contributions.* We do not propose a new optimization algorithm. Our contributions are empirical and methodological:
+ *A controlled comparison of three optimization levels.* Tool descriptions, agent instructions and model parameters are compared for routing on identical items, with registered decision rules, generic-rewrite controls and calibrated-threshold controls.
+ *An attribution protocol built from established diagnostics.* Forced choice, call-score AUROC, a development-fitted call threshold and matched-call-rate comparisons are each standard in selective prediction and tool-use evaluation @geifman2017selective @huang2024metatool. We combine them, with registration, to attribute each lever's effect to call propensity or to discrimination. We also show that a common top-k approximation of the call score is truncated on roughly 35–45 % of 7B items, and we report an exact full-vocabulary score.
+ *Replication and extension on prompt transfer and model-specific optimization.* Prompts are known to be model-specific @chen2023mapo @lesort2026chess and small models are known to be weak optimizers @zhang2024revisitingopro. In tool routing we find that the harm of agent prompts is checkpoint-dependent but their lack of benefit is not, and that a model used as its own prompt optimizer reproduces the threshold-shift pattern.
+ *Controlled evidence on SFT versus GRPO for tool selection.* This extends concurrent findings that SFT supplies most of the gain in function calling @liang2026toolsinsideout. We add multi-seed replication, compute matching, a reward-saturation analysis, and a hard-negative analysis that separates abstention from discrimination.
+ *Evidence that conclusions about abstention depend on how NO_CALL items are constructed and evaluated.* That no-call training data shape the call / abstain trade-off is known @ross2025when2call @lin2025hammer. To our knowledge, a reversal of method rankings between evaluation sets that differ in NO_CALL construction has not been reported: the clearest development-set gain in our study reversed sign on a differently constructed confirmation set.

*Scope.* We evaluate a single routing decision. We do not evaluate parameter generation, tool execution, multi-step planning or multi-agent orchestration, and nothing here should be read as a claim about them. Our input-side results concern static optimization of one decision with the optimizers we tested. They do not show that prompt optimization is ineffective in general. Likewise, our post-training results do not show that small post-trained models generally outperform larger or frontier models.
