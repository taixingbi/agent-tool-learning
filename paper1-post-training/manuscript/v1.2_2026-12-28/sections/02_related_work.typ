#import "../lib.typ": *
= Related Work <sec:related>

*Automatic prompt optimization.* Instruction search treats the prompt as a variable optimized against a metric:
- by proposal and selection (@zhou2023ape @yang2024opro);
- by textual "gradients" from errors (@pryzant2023protegi @yuksekgonul2025textgrad);
- by compiling pipelines (@khattab2024dspy @opsahlong2024mipro);
- by evolutionary search (@fernando2024promptbreeder @guo2024evoprompt).

*Reflective prompt evolution and gated self-improvement.* GEPA reflects on trajectories in natural language and keeps a Pareto set of prompts. It reports beating GRPO with far fewer rollouts @agrawal2026gepa. Related agent work refines behaviour from verbal feedback @shinn2023reflexion. SkillOpt accepts bounded skill edits only when they improve held-out performance @yang2026skillopt, the mechanism our gated loops follow.

Two strands of evidence temper these results:
- *Small optimizers.* Small models are weak prompt optimizers @zhang2024revisitingopro, which bears on our use of the 7B as its own optimizer.
- *Held-out reversals.* Concurrent work finds that validation gains of GEPA and SkillOpt can reverse on held-out data with locally served models @giummarra2026reflective.

We ran GEPA in one configuration, with its official implementation and a 7B reflection model (@sec:gepa). Its selection-set gain reversed on held-out data, consistent with that concurrent report. We did not run MIPRO, TextGrad or OPRO, and our input-side results bound only the optimizers we tested (@sec:limitations).

*Prompt optimization versus fine-tuning.* Fine-tuning and prompt optimization have been combined, with the combination beating either alone @soylu2024bettertogether.
- *Nearest comparison.* Concurrent work compares LoRA fine-tuning, GEPA and in-context learning for small Qwen3 models on narrow tasks, including function calling. It finds that fine-tuning overtakes prompting at modest label counts and that GEPA was not competitive @spiegelhalter2026finetuning.
- *What we add.* That study has no tool-description arm, no `NO_CALL`-specific analysis and no RL arm. We extend the comparison to three optimization levels on identical routing items, and add controls that attribute gains to call propensity or discrimination.

*Tool-description and agent-prompt optimization for tool use.*
- *Tool descriptions:* rewriting @qu2025draft @zhou2026singlerewrite and comparing six optimizers on option and tool descriptions under a shared budget @bodner2026decision. The latter is the closest prior to our description study and shows that optimizer choice moves results by several points.
- *Agent prompts:* system prompts and agent harnesses for tool agents @zhao2026prism, and transferable system prompts @zhang2026sprig.
- *Joint optimization:* agent prompts together with tool schemas @ghoshal2026jtpro.

A single error-driven description rewrite has been reported to capture most of the attainable gain in a production setting @zhou2026singlerewrite. Our description study is consistent with this in that iteration was not needed, but there the rewrite gained nothing.

*Prompt sensitivity and transfer.*
- *Sensitivity.* LLM outputs are sensitive to meaning-preserving prompt changes @sclar2024formatspread @voronov2024mindyourformat @mizrahi2024multiprompt @zhao2021calibrate. This is why we use generic-rewrite controls and report same-prompt repeats as a noise floor.
- *Transfer.* Prompts often must be adapted per model @chen2023mapo @wang2026promptbridge, and cross-model transfer of optimized prompts is mixed @lesort2026chess, although optimized system prompts can transfer @zhang2026sprig.

Our transfer and self-optimization results (@sec:transfer) are a replication and extension of this literature in the tool-routing setting. What we add is the propensity / discrimination breakdown.

*Tool learning and benchmarks.* Language models learn to call tools from self-supervision @schick2023toolformer, retrieval-aware fine-tuning @patil2024gorilla or large instruction corpora @qin2024toolllm. Benchmarks evaluate API calling and function calling at scale @li2023apibank @patil2025bfcl. Our items derive from public function-calling and irrelevance data @liu2024apigen @lin2025hammer @ross2025when2call @glaive2023functioncalling @patil2025bfcl.

*Tool retrieval and large catalogues.* Large registries are typically handled by first retrieving a shortlist @shi2025toolret @gan2025ragmcp or by RL-trained tool search @dai2026toolsearcher, and long candidate lists degrade function calling @kate2025longfunceval. Our baselines include BM25 @robertson2009bm25 and bge-m3 @chen2024bgem3. We do not evaluate retrieval cascades.

*When to call: abstention.* Several works already separate whether to use a tool from which tool to use, at least partly:
- MetaTool separates tool-usage awareness from tool selection @huang2024metatool;
- When2Call studies the when-to-call decision and finds preference training more effective than SFT @ross2025when2call;
- BFCL includes irrelevance detection @patil2025bfcl, and function masking with irrelevance data improves robustness @lin2025hammer.

Most relevant to RQ2, concurrent work shows that prompt-only abstention suppresses necessary calls along with unnecessary ones, while call necessity is linearly decodable from hidden states @sun2026when2tool. This agrees with our finding that prompts move the operating point rather than the decision. Abstention is studied more broadly @wen2025abstention, and LMs partly know what they know @kadavath2022know.

*SFT and RL for tool use.* GRPO @shao2024deepseekmath and its descendants @guo2025deepseekr1 @liu2025drgrpo have been applied to tool calling with verifiable rewards @qian2025toolrl @zhang2026tooln1. Our difficulty-aware variants reuse existing components: dynamic sampling @yu2025dapo, filtering of uninformative groups @xiong2025minimalist, and anchoring to labels @yan2025luffy.
- *Contrasts between SFT and RL.* RL has been reported to generalize where SFT memorizes @chu2025sftrl.
- *Concurrent overlapping work.* For function calling, concurrent work finds that SFT supplies most of the gain, with limited further gains from DPO or GRPO, and uses look-alike hard negatives to teach refusals @liang2026toolsinsideout. Our SFT-versus-GRPO results are consistent with this.
- *What we add.* Multi-seed, compute-matched and sealed-set evidence; a reward-saturation analysis; and the observation that hard-negative gains are propensity rather than forced-choice discrimination, and do not transfer across `NO_CALL` constructions.

*Hard negatives.* Hard negatives are standard in dense retrieval @karpukhin2020dpr @xiong2021ance. For tool routing they act on both discrimination and abstention, depending on whether negatives are distractor tools or plausible-but-wrong `NO_CALL` candidates.

*Calibration and selective prediction.* Reject options @chow1970reject, selective classification @geifman2017selective and calibration @guo2017calibration @zhao2021calibrate provide the tools we combine. We use thresholds on a call score, AUROC as a threshold-free separation measure, and risk comparisons at matched coverage, which is our matched call rate. We claim no novelty for these diagnostics. Our contribution is applying them jointly, with registration, to attribute the effect of optimization levers.
