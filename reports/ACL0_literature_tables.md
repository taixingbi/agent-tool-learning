# ACL-0 annex: annotated literature tables, venue requirements and model candidates

**Decision:** D-106. **Status:** reference annex to [ACL0_literature_and_novelty_audit.md](ACL0_literature_and_novelty_audit.md).

**Provenance:** compiled on 2026-12-28 by a literature-search assistant from primary sources (arXiv API, ACL Anthology, official ACL/ARR pages, Hugging Face model cards). Every arXiv identifier was checked against the arXiv API; summaries come from abstracts unless stated; items not checked are marked **unverified**. Treat abstract-level summaries as pointers: each paper cited in a manuscript must be read in full first.

---

Paper: "Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study"
Audit date: 2026-12-28. All arXiv IDs below were checked against the arXiv API (export.arxiv.org) in this session, which returned the listed title, first author and date. ACL/ARR and model-card facts were read from the official pages listed. Paper summaries come from abstracts. Full texts were not read unless stated. Anything not checked is marked **unverified**.

"Novelty flag" column:
- **PROP** = reports something close to "prompt or description changes shift call propensity (or selection share) but not discrimination".
- **H2H** = runs SFT/fine-tuning against prompting/prompt optimization head to head.
- **DEC** = separates the call/no-call decision from which-tool selection, or uses a sensitivity/bias decomposition.
- **—** = background only.

---

## A. Literature

### A1. Tool selection, tool retrieval and tool routing

| Paper | Year / venue | URL | Relevance | Flag |
|---|---|---|---|---|
| ToolLLM / ToolBench (Qin et al.) | 2023; ICLR 2024 | https://arxiv.org/abs/2307.16789 | 16k RapidAPI tools, with an API retriever and I1/I2/I3 splits (single-tool, intra-category, intra-collection) and instruction/tool/category generalization. This is the standard large-catalog setting. | — |
| Gorilla / APIBench (Patil et al.) | 2023; NeurIPS 2024 | https://arxiv.org/abs/2305.15334 | Retrieval-aware fine-tuning for API calls, with an AST hallucination metric. It led to BFCL. | — |
| MetaTool (Huang et al.) | 2023; ICLR 2024 | https://arxiv.org/abs/2310.03128 | Splits the problem into "tool usage awareness" (whether to use a tool) and "tool selection" (which one), including a "similar choices" subtask. This is the **closest prior two-part framing**, but it is evaluation only and has no intervention comparison. | DEC |
| ToolRet: "Retrieval Models Aren't Tool-Savvy" (Shi et al.) | 2025; ACL 2025 | https://arxiv.org/abs/2503.01763 | Tool-retrieval benchmark (7.6k tasks, 43k tools) plus 200k training instances. IR models perform poorly. | — |
| AnyTool (Du et al.) | 2024; ICML 2024 | https://arxiv.org/abs/2402.04253 | Hierarchical, self-reflective selection over 16k APIs. | — |
| ToolRerank (Zheng et al.) | 2024; LREC-COLING 2024 | https://arxiv.org/abs/2403.06551 | Adaptive, hierarchy-aware reranking for tool retrieval, with separate seen and unseen tool handling. | — |
| COLT: completeness-oriented tool retrieval (Qu et al.) | 2024; CIKM 2024 | https://arxiv.org/abs/2405.16089 | Collaborative tool retrieval. | — |
| Re-Invoke (Chen et al.) | 2024; EMNLP Findings 2024 | https://arxiv.org/abs/2408.01875 | Zero-shot tool retrieval by rewriting queries and tool documents. | — |
| ToolGen (Wang et al.) | 2024; ICLR 2025 | https://arxiv.org/abs/2410.03439 | Tools as virtual tokens, with retrieval and calling unified by generation. | — |
| ToolkenGPT (Hao et al.) | 2023; NeurIPS 2023 | https://arxiv.org/abs/2305.11554 | Tool embeddings ("toolkens") on a frozen LM. | — |
| Toolshed (Lumer et al.) | 2024; arXiv | https://arxiv.org/abs/2410.14594 | RAG-tool fusion for large tool sets. | — |
| Tool2Vec: tool representations in vector space (Moon et al.) | 2024; arXiv | https://arxiv.org/abs/2409.02141 | Usage-driven tool embeddings and a multi-label tool classifier, i.e. tool selection as classification. | — |
| RAG-MCP (Gan et al.) | 2025; arXiv | https://arxiv.org/abs/2505.03275 | Retrieval to reduce prompt bloat when selecting among MCP tools. Accuracy falls as the number of tools grows. | — |
| ScaleMCP (Lumer et al.) | 2025; arXiv | https://arxiv.org/abs/2505.06416 | Dynamic MCP tool retrieval. | — |
| MCP-Zero (Fei et al.) | 2025; arXiv | https://arxiv.org/abs/2506.01056 | Active tool discovery. | — |
| ToolScope (Liu et al.) | 2025; ACL 2026 Main (arXiv comment) | https://arxiv.org/abs/2510.20036 ; ACL Anthology listing https://aclanthology.org/2026.acl-long.1573/ (seen in search; not opened) | Tool merging, because overlapping names and descriptions cause ambiguity, plus context-aware filtering. Reports a gain in selection accuracy. | — |
| Tool Preferences in Agentic LLMs are Unreliable (Faghih et al.) | 2025; EMNLP 2025 Main | https://arxiv.org/abs/2505.18135 | Edited tool descriptions get more than 10x more usage from GPT-4.1 and Qwen2.5-7B when competing with alternatives. **This shows description edits shift selection share. It does not measure discrimination.** | PROP (partial) |
| BiasBusters: tool-selection bias (Blankenstein et al.) | 2025; ICLR 2026 | https://arxiv.org/abs/2510.00307 | Among functionally equivalent tools, query-metadata semantic alignment drives selection, and small description edits shift choices. | PROP (partial) |
| ToolTweak (Sneh et al.) | 2025; arXiv | https://arxiv.org/abs/2510.02554 | Attack on tool selection via names and descriptions. | PROP (partial) |
| Attractive Metadata Attack (Mo et al.) | 2025; NeurIPS 2025 | https://arxiv.org/abs/2508.02110 | Metadata manipulation induces calls to malicious tools. | PROP (partial) |
| ToolChoiceConfusion (Suresh Babu et al.) | 2026; arXiv | https://arxiv.org/abs/2606.06284 | Causal minimal tool filtering against tool-choice confusion. | — |
| MagicSelector (HONOR Agentic Search Team) | 2026; arXiv | https://arxiv.org/abs/2607.17751 | Tool selection with self-distilled hard-negative mining and progressive reranking (details from search snippet). | — |
| Tools Are Not Islands (Hong et al.) | 2026; arXiv | https://arxiv.org/abs/2607.25718 | Set-level tool retrieval trained with nearest-neighbour swap hard negatives (snippet). | — |
| Mem2ActBench (Shen et al.) | 2026; arXiv | https://arxiv.org/abs/2601.19935 | Per a search snippet (not read), semantically similar distractors drop selection accuracy from 94.5% to 69.75% at 5 candidates, while random distractors barely matter. This supports confusable-distractor design. | — |
| "When Tools Look Alike: Evaluating Semantic Confusion in LLM Tool Selection" | 2026; NeurIPS 2026 listing | https://neurips.cc/virtual/2026/158000 (arXiv id **unverified**) | Five candidates with graded distractor similarity, and documentation fixes without fine-tuning. **Very close in setup (K candidates, confusable distractors).** Preliminary, 50 tasks per the snippet. | PROP? (unverified) |
| Switchcraft (Agarwal et al.) | 2026; arXiv | https://arxiv.org/abs/2605.07112 | *Model* router for tool-call correctness with a calibrated abstain option. "Routing" here means choosing a model, not a tool, so the terminology could collide. | — |

### A2. Tool-use post-training (SFT and RL/GRPO)

| Paper | Year / venue | URL | Relevance | Flag |
|---|---|---|---|---|
| Toolformer (Schick et al.) | 2023; NeurIPS 2023 | https://arxiv.org/abs/2302.04761 | Self-supervised learning of API-call insertion. | — |
| ToolAlpaca (Tang et al.) | 2023; arXiv | https://arxiv.org/abs/2306.05301 | 3k simulated cases. Small models generalize to unseen tools. | — |
| APIGen (Liu et al.) | 2024; NeurIPS 2024 D&B (venue **unverified**) | https://arxiv.org/abs/2406.18518 | Verifiable function-calling data (xlam-60k). | — |
| xLAM (Zhang et al.) | 2024; tech report | https://arxiv.org/abs/2409.03215 | Salesforce large-action-model family. | — |
| Hammer (Lin et al.) | 2024; arXiv (ICLR 2025 per authors, **unverified**) | https://arxiv.org/abs/2410.04587 | **Function masking** against naming-convention overfitting, plus an **irrelevance-augmented** dataset. This is the closest SFT recipe to "hard negatives plus NO_CALL". | DEC (training side) |
| ToolACE (Liu et al.) | 2024; ICLR 2025 (**unverified**) | https://arxiv.org/abs/2409.00920 | Synthetic API pool of 26k APIs. Strong 8B on BFCL. | — |
| Granite-Function Calling (Abdelaziz et al.) | 2024; arXiv / EMNLP 2024 industry (**unverified**) | https://arxiv.org/abs/2407.00121 | Multi-task granular function-calling tasks. | — |
| TL-Training (Ye et al.) | 2024; EMNLP 2025 | https://arxiv.org/abs/2412.15495 | Task-feature-based tool-use training. | — |
| Confucius (Gao et al.) | 2023; AAAI 2024 | https://arxiv.org/abs/2308.14034 | Easy-to-difficult curriculum with introspective feedback. | — |
| GenTool (He et al.) | 2025; ACL Findings 2025 (https://aclanthology.org/2025.findings-acl.61, seen in search) | https://arxiv.org/abs/2502.18990 | Four seen/unseen query × tool scenarios, two-stage ranking-then-selection fine-tuning, 1B-8B models. **Directly relevant to unseen-tool generalization.** | — |
| TOOLVERIFIER (Mekala et al.) | 2024; arXiv | https://arxiv.org/abs/2402.14158 | Generalization to new tools via self-verification that contrasts close candidate tools. | — |
| TinyAgent (Erdogan et al.) | 2024; EMNLP 2024 Demo | https://arxiv.org/abs/2409.00608 | Small fine-tuned models (1.1B/7B) with a tool-retrieval classifier match GPT-4-Turbo on a fixed domain. A **precedent for "fine-tuned small ≈ large prompted"**. | H2H (partial) |
| Small LLMs Are Weak Tool Learners (Shen et al.) | 2024; arXiv | https://arxiv.org/abs/2401.07324 | Multi-LLM agent of planner, caller and summarizer. | — |
| Internalizing Tool Knowledge via QLoRA (Shemla et al.) | 2026; arXiv | https://arxiv.org/abs/2605.17774 | Fine-tuned Gemma-4-E4B and Qwen3-4B without descriptions beat an informed prompted baseline. | H2H (partial) |
| Don't Adapt SLMs for Tools; Adapt Tool Schemas (PA-Tool; Lee et al.) | 2025; ACL 2026 Main | https://arxiv.org/abs/2510.07248 | Training-free schema renaming gives up to +17% on MetaTool/RoTBench for small models. **This is a counterpoint: it reports a large input-side gain on selection. Explain how it differs from our null.** | PROP (contrary evidence) |
| Keyword Harnesses Fail Open (Santillana et al.) | 2026; arXiv | https://arxiv.org/abs/2610.02142 | Tool SFT on small models can erase call suppression. Recommends strict diagnostics and first-token probes. | DEC (partial) |
| ToolRL (Qian et al.) | 2025; NeurIPS 2025 (**unverified**) | https://arxiv.org/abs/2504.13958 | Reward-design study for GRPO tool use, reporting +15% over SFT models. **Contrasts with our "GRPO ≯ SFT"; must be discussed.** | — |
| ReTool (Feng et al.) | 2025; arXiv | https://arxiv.org/abs/2504.11536 | RL for code-interpreter tool use. | — |
| Nemotron-Research-Tool-N1 (Zhang et al.) | 2025; arXiv | https://arxiv.org/abs/2505.00024 | R1-style rule-based RL for tool calling. Includes an SFT-vs-RL comparison. | — |
| Search-R1 (Jin et al.) | 2025; arXiv (COLM 2025 **unverified**) | https://arxiv.org/abs/2503.09516 | RL for search-tool calling. | — |
| OTC: Acting Less is Reasoning More (Wang et al.) | 2025; arXiv | https://arxiv.org/abs/2504.14870 | RL penalizing excess tool calls, i.e. explicit propensity control. | DEC (partial) |
| SMART (Qian et al.) | 2025; ACL Findings 2025 | https://arxiv.org/abs/2502.11435 | Mitigating tool overuse. | DEC (partial) |
| Relign / RelyToolBench (Xu et al.) | 2024; arXiv | https://arxiv.org/abs/2412.04141 | Separates tool-selection from tool-usage hallucination. Alignment with an "indecisive" action. | DEC (partial) |
| SFT Memorizes, RL Generalizes (Chu et al.) | 2025; ICML 2025 (**unverified**) | https://arxiv.org/abs/2501.17161 | General SFT-vs-RL generalization study. Motivates our unseen-tool test. | — |
| ToolCompass (Fang et al.) | 2026; arXiv | https://arxiv.org/abs/2609.25678 | Post-training that clusters tool calls by function class for out-of-distribution generalization to unseen tools. **Closest framing for "unseen tool family".** | — |

### A3. Prompt optimization, and prompt optimization vs fine-tuning

| Paper | Year / venue | URL | Relevance | Flag |
|---|---|---|---|---|
| APE (Zhou et al.) | 2022; ICLR 2023 | https://arxiv.org/abs/2211.01910 | LLM-generated instructions. | — |
| OPRO (Yang et al.) | 2023; ICLR 2024 | https://arxiv.org/abs/2309.03409 | LLM as optimizer. | — |
| ProTeGi / APO (Pryzant et al.) | 2023; EMNLP 2023 | https://arxiv.org/abs/2305.03495 | Textual gradients with beam search. | — |
| Promptbreeder (Fernando et al.) | 2023; ICML 2024 (**unverified**) | https://arxiv.org/abs/2309.16797 | Self-referential prompt evolution. | — |
| DSPy (Khattab et al.) | 2023; ICLR 2024 (**unverified**) | https://arxiv.org/abs/2310.03714 | Compiling LM pipelines. | — |
| MIPRO (Opsahl-Ong et al.) | 2024; EMNLP 2024 | https://arxiv.org/abs/2406.11695 | Instruction and demonstration optimization. | — |
| TextGrad (Yuksekgonul et al.) | 2024; arXiv (Nature 2025 **unverified**) | https://arxiv.org/abs/2406.07496 | Textual differentiation. | — |
| GEPA (Agrawal et al.) | 2025; ICLR 2026 Oral | https://arxiv.org/abs/2507.19457 | Reflective prompt evolution. Beats GRPO by 6% on average across six tasks, with up to 35x fewer rollouts. Those tasks are **not tool selection**. | H2H (GEPA vs GRPO, non-tool) |
| BetterTogether (Soylu et al.) | 2024; EMNLP 2024 | https://arxiv.org/abs/2407.10930 | Alternating fine-tuning and prompt optimization beats either alone in 7 of 9 settings. Uses multi-hop QA, not tools. | H2H |
| Few-shot Fine-tuning vs ICL (Mosbach et al.) | 2023; ACL Findings 2023 | https://arxiv.org/abs/2305.16938 | Fair-comparison methodology. | H2H (general) |
| When Does Fine-Tuning Overtake Prompting? (Spiegelhalter et al.) | 2026; NeurIPS 2026 workshop | https://arxiv.org/abs/2612.05231 | ICL vs LoRA vs **GEPA** on 17 narrow tasks with Qwen3 0.6-4B. LoRA overtakes at about 50 labels, and GEPA was "not competitive". Includes some function-calling tasks. **This is the closest H2H of PEFT vs GEPA, but it is not tool routing and has no propensity/discrimination split.** | H2H |
| Small Models, Big Tasks (Kavathekar et al.) | 2025; EASE 2025 | https://arxiv.org/abs/2504.19277 | Zero-shot, few-shot and fine-tuning of small LMs for function calling. Fine-tuning gains were mixed. | H2H (weak) |
| Tool calling via prompt engineering only (He et al.) | 2024; arXiv | https://arxiv.org/abs/2407.04997 | Prompt-only tool-calling format. Short paper. | — |
| JTPRO (Ghoshal et al.) | 2026; ACL Findings 2026 | https://arxiv.org/abs/2604.19821 | Reflection-based **joint optimization of agent instructions and per-tool descriptions**. Beats GEPA by 5-20% (relative) on overall success rate. **This is a stronger prompt-side baseline we lack. A reviewer will ask about it.** | H2H vs GEPA (prompt side) |
| Learning to Rewrite Tool Descriptions (Trace-Free+; Guo et al.) | 2026; arXiv | https://arxiv.org/abs/2602.20426 | Learned description rewriter. Robust at 150+ candidates and complementary to agent fine-tuning. **This conflicts with our "rewriting does not improve discrimination" finding unless scoped.** | PROP (contrary) |
| A Single Rewrite Suffices (Zhou et al.) | 2026; arXiv | https://arxiv.org/abs/2606.30775 | Production skill routing (9 skills) plus ToolBench. One rewrite captures most of the gain. Overlapping scopes cannot be fixed by text. | PROP (partial) |
| EASYTOOL (Yuan et al.) | 2024; NAACL 2025 (**unverified**) | https://arxiv.org/abs/2401.06201 | Concise tool instructions improve tool use. | — |
| DRAFT (Qu et al.) | 2024; ICLR 2025 Oral | https://arxiv.org/abs/2410.08197 | Iterative documentation refinement from self-exploration. | — |
| Tool Documentation Enables Zero-Shot Tool-Usage (Hsieh et al.) | 2023; arXiv | https://arxiv.org/abs/2308.00675 | Documentation can replace demonstrations. | — |
| MCP Tool Descriptions Are Smelly (Hasan et al.) | 2026; arXiv | https://arxiv.org/abs/2602.14878 | Fixes description smells and measures agent impact on MCP-Universe. | — |
| From Docs to Descriptions (Wang et al.) | 2026; arXiv | https://arxiv.org/abs/2602.18914 | Description smells significantly affect selection (snippet: functionality +11.6%, accuracy +8.8%). | PROP (contrary/partial) |

### A4. Calibration, abstention, irrelevance detection and when to call

| Paper | Year / venue | URL | Relevance | Flag |
|---|---|---|---|---|
| When2Call (Ross et al.) | 2025; NAACL 2025 | https://arxiv.org/abs/2504.18851 | Multiple choice between calling, asking a follow-up, and saying it cannot answer. Preference optimization beats SFT. Measures **when** to call, but does not separate which-tool discrimination. | DEC (call/no-call only) |
| BFCL (Patil et al.) | ICML 2025 (PMLR 267) | https://proceedings.mlr.press/v267/patil25a.html ; leaderboard https://gorilla.cs.berkeley.edu/leaderboard.html (V4, updated 2026-04-12) | "Relevance detection": "scenarios where none of the provided functions are relevant"; the expected output is no call (https://gorilla.cs.berkeley.edu/blogs/8_berkeley_function_calling_leaderboard.html). The V3 breakdown lists Live Relevance 18 and Live Irrelevance 882. Separate accuracies for relevance and irrelevance, but the overall score is an unweighted average of subcategories. **No sensitivity/bias decomposition.** | DEC (reports both sides, not decomposed) |
| ToolBeHonest (Zhang et al.) | 2024; EMNLP 2024 (**unverified**) | https://arxiv.org/abs/2406.20015 | Unsolvability detection and missing/incomplete tools. | DEC (partial) |
| Can Tool-augmented LLMs be Aware of Incomplete Conditions? (Yang et al.) | 2024; arXiv | https://arxiv.org/abs/2406.12307 | Recognizing when needed tools or conditions are missing. | DEC (partial) |
| Know Your Limits: abstention survey (Wen et al.) | 2024; TACL 2024 (per arXiv comment) | https://arxiv.org/abs/2407.18418 | Abstention framework and metrics. | — |
| Language Models (Mostly) Know What They Know (Kadavath et al.) | 2022; arXiv | https://arxiv.org/abs/2207.05221 | Self-evaluation and calibration. | — |
| On Calibration of Modern Neural Networks (Guo et al.) | 2017; ICML 2017 | https://arxiv.org/abs/1706.04599 | Temperature scaling. Relevant to our calibrated thresholds. | — |
| Self-Knowledge Guided Retrieval Augmentation (Wang et al.) | 2023; EMNLP Findings 2023 (**unverified**) | https://arxiv.org/abs/2310.05002 | When to retrieve. | — |
| MeCo: Adaptive Tool Use via Meta-Cognition (Li et al.) | 2025; ACL 2025 | https://arxiv.org/abs/2502.12961 | Probe-based trigger for when to use tools. | DEC (call/no-call) |
| **AgentAbstain** (Liu et al.) | 2026; arXiv (v2) | https://arxiv.org/abs/2607.10059 | Paired should-act/should-abstain tasks for 17 LLMs. Per a search snippet (full text not read), it **computes SDT d′ and criterion c per model** and finds abstention largely independent of task-solving ability. **This is the closest use of a sensitivity/bias decomposition in agent tool use.** It covers call/abstain only, has no which-tool component, and has no intervention comparison. | DEC (SDT) |
| To Call or Not to Call: Over-Calling Bias (Shi et al.) | 2026; arXiv | https://arxiv.org/abs/2605.18882 | On When2Call, six models from three families show high call accuracy but low no-call accuracy. An SAE-diagnosed "call offset" is corrected by steering. **This is a mechanistic version of "propensity is a separate knob".** | DEC / PROP |
| Tunable Tool-Call Rates via Representation Steering (Chen et al.) | 2026; arXiv | https://arxiv.org/abs/2608.25198 | A single linear direction sets the call rate from about 0% to over 90%. **States that prompt engineering "often fails to reduce tool use"**, and the direction generalizes to unseen tools "without favoring any specific tool choice". **This is very close to our propensity-vs-discrimination claim, framed through steering.** | PROP / DEC |
| LLM Agents Already Know When to Call Tools (When2Tool; Sun et al.) | 2026; NeurIPS 2026 | https://arxiv.org/abs/2605.09252 | **"Prompt-only suppresses necessary calls alongside unnecessary ones."** Tool necessity is linearly decodable (AUROC 0.89-0.96). **This is a strong prior statement that prompts move propensity indiscriminately.** It concerns call necessity, not which-tool choice. | PROP |
| To Call or Not to Call: Need/Utility Framework (Wu et al.) | 2026; arXiv | https://arxiv.org/abs/2605.00737 | Decision-theoretic call/no-call analysis. Perceived need is misaligned with true need. | DEC |
| ASA: Activation Steering Adapter (Wang et al.) | 2026; arXiv (**the authors flag an unresolved dispute about correctness of experiments**) | https://arxiv.org/abs/2602.04935 | Qwen2.5-1.5B on MTU-Bench: tool-use F1 from 0.18 to 0.50 and FPR from 0.15 to 0.05. Reports the "Lazy Agent" representation-behavior gap. **Same base model as ours; cite with caution.** | DEC |
| LLMs as Signal Detectors (Cacioli) | 2026; arXiv | https://arxiv.org/abs/2603.14893 | Full parametric SDT (sensitivity vs criterion) for LLM factual QA. Methodological precedent. | DEC (SDT, non-tool) |
| Measuring Metacognitive Efficiency with SDT (Cacioli) | 2026; arXiv | https://arxiv.org/abs/2603.25112 | Type-2 SDT (meta-d′). | DEC (SDT, non-tool) |
| OverAct (Zhang et al.) | 2026; arXiv | https://arxiv.org/abs/2610.01508 | Over-authorization in tool calls. Per the snippet, cosine similarity between description and request predicts it. | DEC (partial) |

### A5. Hard-negative training

| Paper | Year / venue | URL | Relevance | Flag |
|---|---|---|---|---|
| DPR (Karpukhin et al.) | 2020; EMNLP 2020 | https://arxiv.org/abs/2004.04906 | BM25 hard negatives for dense retrieval. | — |
| ANCE (Xiong et al.) | 2020; ICLR 2021 (**unverified**) | https://arxiv.org/abs/2007.00808 | Hard negatives mined with an asynchronously refreshed ANN index. | — |
| Hammer (above) | 2024 | https://arxiv.org/abs/2410.04587 | Function masking plus irrelevance data. | — |
| TOOLVERIFIER (above) | 2024 | https://arxiv.org/abs/2402.14158 | Contrastive verification between close tools. | — |
| ToolRet training set (above) | 2025 | https://arxiv.org/abs/2503.01763 | Retriever training. Hard negatives are used in their recipe (**unverified detail**). | — |
| MagicSelector / Tools Are Not Islands / When Tool-Backed Skill Retrieval Fails | 2026 | https://arxiv.org/abs/2607.17751 ; https://arxiv.org/abs/2607.25718 ; https://arxiv.org/abs/2608.16502 | Hard negatives for tool retrievers and rerankers. Per a snippet, 2608.16502 finds semantic hard negatives beat same-category ones (88.5% vs 78.4% coverage). | — |
| ToolSense (Hathidara et al.) | 2026; EMNLP 2026 Findings | https://arxiv.org/abs/2606.12451 | Nearest-neighbour hard-negative pools for diagnosis. Finds a "knowledge-retrieval dissociation" in parametric tool retrievers. | — |

Gap: we found **no LLM-router (generative) study that ablates hard-negative SFT against random-negative SFT and reports the effect separately on discrimination and propensity**. Most hard-negative work is retriever-side.

### A6. Generalization to unseen tools and tool families

- ToolLLM I1/I2/I3 with instruction/tool/category generalization: https://arxiv.org/abs/2307.16789
- ToolAlpaca, unseen simulated and real tools: https://arxiv.org/abs/2306.05301
- GenTool, seen/unseen query × tool: https://arxiv.org/abs/2502.18990
- TOOLVERIFIER, new tools: https://arxiv.org/abs/2402.14158
- ToolCompass, held-out domains and function classes: https://arxiv.org/abs/2609.25678
- Seal-Tools (Wu et al., 2024), self-instruct tool dataset whose test set includes tools absent from training (detail **unverified**): https://arxiv.org/abs/2405.08355
- Trace-Free+, unseen tools for description rewriting: https://arxiv.org/abs/2602.20426
- Tunable Tool-Call Rates, where the steering direction transfers to unseen tools: https://arxiv.org/abs/2608.25198
- SFT Memorizes, RL Generalizes: https://arxiv.org/abs/2501.17161
- ToolRL, which claims RL generalizes better than SFT: https://arxiv.org/abs/2504.13958

Implication: "unseen tool" evaluation is standard. **Holding out a whole tool family while measuring propensity and discrimination separately** appears to be open, though we did not search exhaustively.

### A7. Public tool-calling benchmarks (compatibility with "choose 1 of K or NO_CALL")

| Benchmark | URL | NO_CALL / irrelevance component | Fit to the K+NO_CALL routing format |
|---|---|---|---|
| BFCL V1-V4 | https://proceedings.mlr.press/v267/patil25a.html ; https://gorilla.cs.berkeley.edu/leaderboard.html | Yes. Irrelevance (Live Irrelevance 882 in the V3 breakdown) and relevance (18). | **Good for single-turn simple/multiple and irrelevance**: "multiple" gives 2-4 candidate functions with one correct. Map to a tool name and score name-only. Live categories are user-contributed. The license is Apache-2.0 per the repo (**unverified this session**). |
| When2Call | https://arxiv.org/abs/2504.18851 | Yes: call, follow-up, or cannot answer (plus a direct-answer distractor) | **Good for CALL vs NO_CALL.** Each item has a small tool list. "Ask follow-up" must be mapped or excluded. |
| MetaTool / ToolE | https://arxiv.org/abs/2310.03128 | Yes: tool-usage awareness | **Good.** Includes "similar choices" selection, which matches our confusable-candidate formulation. |
| API-Bank | https://arxiv.org/abs/2304.08244 | Partial: API retrieval and call decisions in dialogue | Moderate. Requires turn-level extraction. |
| ToolBench / StableToolBench | https://arxiv.org/abs/2307.16789 ; https://arxiv.org/abs/2403.07714 | No explicit NO_CALL | Moderate. Build K-candidate selection from relevant-API labels, but there are multiple relevant APIs per query. |
| ToolRet | https://arxiv.org/abs/2503.01763 | No | Retrieval only. Could supply candidate sets. |
| Seal-Tools | https://arxiv.org/abs/2405.08355 | No (**unverified**) | Moderate. Has a single-tool subset. |
| NESTFUL | https://arxiv.org/abs/2409.03797 | No | Poor (nested sequences). |
| τ-bench | https://arxiv.org/abs/2406.12045 | Implicit | Poor (multi-turn, stateful). |
| ToolSandbox | https://arxiv.org/abs/2408.04682 | Partial (insufficient-information scenarios) | Poor (stateful, conversational). |
| ACEBench | https://arxiv.org/abs/2501.12851 | Yes: a "special" category for incomplete or erroneous instructions (**unverified detail**) | Moderate. |
| ToolHop | https://arxiv.org/abs/2501.02506 | No | Poor (multi-hop). |
| MCP-Bench / MCP-Universe | https://arxiv.org/abs/2508.20453 ; https://arxiv.org/abs/2508.14704 | No | Poor (long-horizon execution). Useful only for realistic tool descriptions. |
| ToolBeHonest | https://arxiv.org/abs/2406.20015 | Yes (unsolvable tasks) | Moderate. |
| When2Tool | https://arxiv.org/abs/2605.09252 | Yes (tool necessity) | Moderate. Concerns need-vs-direct-answer, not which tool. |
| AgentAbstain | https://arxiv.org/abs/2607.10059 | Yes (paired act/abstain) | Poor (executable sandbox). Useful only as a related metric. |
| RelyToolBench | https://arxiv.org/abs/2412.04141 | Yes | Moderate. |

Recommendation for Tier 2: **BFCL single-turn (simple, multiple, irrelevance, live_*) plus When2Call plus MetaTool** give the most direct mapping. All three report CALL and NO_CALL sides separately, so propensity and discrimination can be recomputed.

---

## B. Novelty assessment (candid)

**What is already established:**
1. **Separate measurement of the call/no-call decision and of tool selection is standard.** MetaTool (awareness vs selection), BFCL (relevance/irrelevance categories vs simple/multiple), When2Call, ToolBeHonest and RelyToolBench (selection vs usage hallucination) all do it. Calling the decomposition itself novel would be rejected.
2. **The SDT sensitivity-vs-criterion framing has been applied to LLMs in 2026.** Cacioli (2603.14893) does this for factual QA. AgentAbstain (2607.10059) does it for agent abstention, with d′ and c per model, per a search snippet. Our "propensity vs discrimination" is essentially criterion vs sensitivity. **It must be presented as an application and extension of SDT, with citations, not as a new concept.**
3. **"Prompts move call rate indiscriminately" has been stated before.** When2Tool (2605.09252) says "Prompt-only suppresses necessary calls alongside unnecessary ones". Tunable Tool-Call Rates (2608.25198) says prompt engineering "often fails to reduce tool use" and that a single direction controls call rate. Over-Calling Bias (2605.18882) diagnoses an intrinsic call offset. These are close to our input-side finding for the **CALL/NO_CALL axis**.
4. **Description edits shift selection share.** Faghih et al. (EMNLP 2025), BiasBusters (ICLR 2026), ToolTweak and AMA show this, mostly framed as bias or attack.
5. **Fine-tuned small models can match larger prompted ones on fixed domains.** TinyAgent, 2605.17774 and Spiegelhalter et al. show this. It is not a novel headline.
6. **PEFT beating GEPA has been reported.** Spiegelhalter et al. (2612.05231) report GEPA was "not competitive" against LoRA on narrow tasks with Qwen3 0.6-4B, including some function-calling tasks. BetterTogether reports the combination is best.

**What still appears open (supports the paper):**
- A **controlled, matched-budget head-to-head of input-side interventions** (description rewriting, agent-prompt variants, GEPA, calibrated thresholds) **against weight-side ones** (SFT, hard-negative SFT, GRPO) **on the same K-way tool-plus-NO_CALL routing task, scoring each on both forced-choice discrimination and call propensity**. We found no paper doing exactly this. The nearest are Spiegelhalter (no decomposition, not routing), JTPRO (prompt side only), and When2Tool / Tunable Tool-Call Rates (call axis only, steering instead of SFT).
- The **asymmetry claim** that input-side methods move only the criterion while weight-side methods with hard negatives move sensitivity, measured with forced choice as a separate probe. This is the defensible core.
- Confusable hard-negative SFT for a **generative router**, with an ablation against random negatives, reported per axis.

**Novelty risks and contrary evidence reviewers will raise:**
- **PA-Tool** (ACL 2026 Main, +17% via schema renaming), **Trace-Free+** (learned description rewriting improves selection on unseen tools), **JTPRO** (beats GEPA by 5-20% relative) and **"From Docs to Descriptions"** (smells affect selection) all report that input-side changes *do* improve selection. Our null result must be scoped. Possible explanations: our candidate descriptions were already clean; K ≤ 20; a 1.5B router; GEPA reflection-model strength. Alternatively, the paper should show that their gains are propensity or format effects. JTPRO is a **missing strong baseline** for Tier 3.
- **ToolRL and Tool-N1** report RL beating SFT. Our "GRPO did not beat SFT" needs a reward/configuration audit and must be framed as conditional on a 1.5B model and our reward.
- **Single model family (Qwen2.5)** is the most obvious external-validity gap, which is why Tier 1 cross-family replication matters.
- **Terminology:** "routing" collides with *model* routing (Switchcraft, and the router literature in general). Define it clearly as tool routing.

**Bottom line:** The decomposition is **not novel as a concept**. It is close to SDT and to existing awareness/selection splits, and 2026 papers already argue prompts move call propensity indiscriminately. The contribution is credible only as a **controlled comparative study with a clean per-axis attribution**, showing *which intervention class moves which axis*, plus replication across families and to unseen tools. Novelty risk is **moderate-to-high for ACL Main** without cross-family and unseen-tool evidence, and **moderate for Findings**.

---

## C. ACL / ARR official requirements (verified 2026-12-28)

**ACL 2027 (announced).** 65th Annual Meeting, **Kyoto, Japan**: tutorials 17 Aug, workshops 18-19 Aug, main conference **20-22 Aug 2027**. Sources: https://2027.aclweb.org/ and https://2027.aclweb.org/calls/main/ (CFP v2 posted 10 Dec 2026), plus the first CFP at https://www.aclweb.org/portal/content/acl-2027-first-call-papers.

Dates from https://2027.aclweb.org/calls/main/, all at 11:59 pm UTC-12 (AoE):
- ARR submission deadline: **4 Jan 2027** (January 2027 cycle; **7 days from today**)
- Reviewer registration for all authors: 6 Jan 2027
- Author response: 14-18 Feb 2027
- Reviews and meta-reviews released: 9 Mar 2027
- ACL commitment deadline: **15 Mar 2027**
- Notification: 7 May 2027
- Camera-ready: 21 May 2027

ARR cycle table (https://aclrollingreview.org/dates):
- January 2027: submission 4 Jan, reviews due 6 Feb, author response 14-18 Feb, meta-reviews 9 Mar, cycle end 12 Mar.
- The page lists ACL 2027 as "January 4, 2027" for the final ARR submission and "March 15, 2027" for commitment.
- Earlier cycles have already closed: Oct 2026 fed NAACL/COLING 2027, and Aug 2026 fed EACL 2027.
- **No later 2027 cycle (e.g. one feeding EMNLP 2027) was listed.**

Page limits:
- ARR CFP (https://aclrollingreview.org/cfp): long papers "up to eight (8) pages of content", short papers "up to four (4) pages of content".
- ACLPUB (https://acl-org.github.io/ACLPUB/formatting.html): "Review versions of long papers may have up to eight (8) pages of content plus unlimited pages for references." Final versions get 9 pages.
- ACL 2027 CFP: camera-ready gets "one additional page of content (up to 9 pages for long papers…)".

Limitations section:
- ARR CFP: "Authors are required to discuss the limitations of their work in a dedicated section titled 'Limitations'" and "it will not count toward the page limit." Also: "Papers without a limitations section will be desk rejected."
- ACLPUB: it goes after the conclusion and before the references, and may not contain new experiments, figures or analysis.
- ARR authors page: "the limitations section should focus on the soundness of the study" and is "overall not the place to discuss future work substantively."
- An ethics section is encouraged and does not count toward the limit if placed at the end.

Anonymity:
- ARR CFP and https://aclrollingreview.org/authors: "there is no anonymity period or limitation on posting or discussing non-anonymous preprints."
- "Papers must not include authors' names and affiliations."
- Supplementary materials "must be fully anonymized".
- Optional anonymous ARR preprint. There is an optional binding commitment "to not preprinting until the metareviews are released".
- ACL 2027: "The reviewing process will continue to be double-blind."
- One search summary claimed a one-month pre-submission preprint ban for ACL 2027. **That claim was not found on the official pages**, and the official ARR text says there is no anonymity period.

Responsible NLP checklist (https://aclrollingreview.org/responsibleNLPresearch/):
- Mandatory. "incorrect, incomplete or misleading" filing can cause desk rejection.
- Sections: A (limitations, risks), B (artifacts: citation, versions, licenses, intended use, PII, documentation, **train/val/test sizes**), C (computation: parameter counts and **total compute including non-final runs**, hyperparameter search, "hyperparameters should not be tuned on the evaluation (held-out) dataset", single run vs mean and **error bars/CIs**, package versions), D (human annotators), E (**AI-assistant use must be disclosed**).
- ARR CFP: generative AI "do[es] not qualify for authorship"; use "for writing or coding… must be disclosed in the Responsible NLP Checklist."

Templates:
- ARR CFP: "Paper submissions must use the official ACL style template… Authors may not modify these style files or use template designed for other conferences."
- acl-org/acl-style-files (https://github.com/acl-org/acl-style-files) provides only LaTeX (`acl_latex.tex`, `acl_lualatex.tex`, `acl.sty`, `acl_natbib.bst`) plus an Overleaf template.
- ACLPUB still mentions Word, but a search result attributed to an ARR announcement says Word-template submissions are desk-rejected from March 2026 (official text **not seen directly**).
- **Typst is not an official template.** The community `tracl` package (https://typst.app/universe/package/tracl) is unofficial and uses fallback fonts. Treat Typst as a desk-reject risk and use LaTeX.
- Paper size: A4. References should include DOIs where possible (ACLPUB).

Appendices and supplementary material (ARR CFP):
- Appendices go after the references, do not count toward the limit, and must use the double-column format (otherwise desk rejection).
- Software goes in one .tgz/.zip and data in a separate one.
- ACL 2027 CFP: "Any material necessary to assess the novelty, claims and implications of the study should be part of the main paper." "Reviewers are not required to consider material in appendices."

Findings (ACL 2027 CFP): papers not selected for the main conference "will also automatically be considered for publication in the Findings of the Association of Computational Linguistics."

Other ACL 2027 rules:
- Required OpenReview profiles with accurate affiliation history, or desk rejection.
- Submission caps of 20 per author and 5 as first or joint-first author.
- Author list frozen at commitment.
- In-person presentation required.
- Resubmissions must link the previous submission.
- The separate "LLM agents for NLP" track was removed. Agent papers go to other areas.
- Special theme: "Homogenization and knowledge collapse in LLMs".

**Practical implication:** The 4 Jan 2027 ARR deadline is **one week away**. Submitting there would rest on the current Qwen-only evidence plus whatever Tier 1 work completes this week. If no ARR cycle after January 2027 is posted in time, the January cycle is the only ARR route to ACL 2027. The next options would be the cycles feeding EMNLP 2027, which are not yet posted.

---

## D. Cross-family replication candidates (1-4B)

| Model | HF repo | License (key restrictions) | Gated on HF | Params | Context | Tool-calling template | Lineage / Qwen relation |
|---|---|---|---|---|---|---|---|
| Llama-3.2-3B-Instruct | https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct | Llama 3.2 Community License (custom). Above 700M MAU requires a Meta licence. Distributors must show "Built with Llama". Derivative model names must start with "Llama". Acceptable Use Policy applies. EU restriction is on multimodal models only. | **Yes** ("agree to share your Hugging Face information") | 3.21B | 128k | Custom functions only, in the system or user prompt, output as `[func_name(param=value)]` (https://dev.meta.ai/llama/docs/model-cards-and-prompt-formats/llama3_2). The chat-template file could not be read (401, gated). | Meta Llama. Not Qwen. Meta's statement that it was pruned/distilled from Llama 3.1 was **not re-verified this session**. |
| Phi-4-mini-instruct | https://huggingface.co/microsoft/Phi-4-mini-instruct | **MIT** | No gating notice | 3.8B | 128k | **Yes.** Tools in the system prompt between `<|tool|>…<|/tool|>`. Chat uses `<|system|>/<|user|>/<|assistant|>…<|end|>`. 200,064-token vocabulary. | Microsoft Phi, with heavy synthetic data. Not Qwen. |
| Gemma-3-4B-it / Gemma-3-1B-it | https://huggingface.co/google/gemma-3-4b-it ; https://huggingface.co/google/gemma-3-1b-it | Gemma Terms of Use plus Prohibited Use Policy (custom, not OSI) | **Yes** (accept conditions) | 4B (multimodal) / 1.0B (text) | 128k / 32k | No dedicated tool tokens stated on the card; function calling is prompt-based (**unverified**; Google's page now documents Gemma 4 only). The template folds the system role into the user turn (**unverified**). | Google Gemma. Not Qwen. |
| *Alternative:* Gemma-4-E4B-it / E2B | https://huggingface.co/google/gemma-4-E4B-it | **Apache 2.0** | Not stated | 4.5B effective, 8B with embeddings | 128k | **Native tool calling** (`<|tool>`, `<|tool_call>` tokens) and a thinking mode | Google. Not Qwen. A larger memory footprint than the effective size suggests. |
| SmolLM3-3B | https://huggingface.co/HuggingFaceTB/SmolLM3-3B | **Apache 2.0** | No gating notice | 3B | 64k trained, 128k with YaRN | **Yes**: `xml_tools` (JSON in `<tool_call>`) and `python_tools`. Thinking is on by default; use `/no_think`. | Llama-style architecture (HF). **Caveat: post-training used Qwen3-32B-generated reasoning SFT data and Qwen3-32B/0.6B APO preference pairs** (https://huggingface.co/blog/smollm3). The backbone is independent, but the post-training is partly Qwen-distilled. **Weaker as a "genuinely different family".** |
| Granite-3.3-2B-instruct | https://huggingface.co/ibm-granite/granite-3.3-2b-instruct | **Apache 2.0** | No gating notice | "2B" (safetensors metadata shows about 3B) | 128k | Function calling listed. The template accepts tools (format not shown on card) and has a `thinking=True` option. | IBM Granite. Not Qwen. |
| *Alternative:* Granite-4.0-micro | https://huggingface.co/ibm-granite/granite-4.0-micro | **Apache 2.0** | No gating notice | 3B, dense transformer | 128k | **Yes.** `tools` in OpenAI schema, output in `<tool_call>` tags. | IBM. Not Qwen. Released 2 Oct 2025. |
| Ministral-3-3B-Instruct-2512 | https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512 | **Apache 2.0** | No gating notice | 3.4B LM plus 0.4B vision encoder; **instruct weights in FP8** (BF16 via dequantize) | 256k | **Native function calling** (vLLM `--tool-call-parser mistral`). Uses the `mistral-common` tokenizer and `Mistral3ForConditionalGeneration`. | Mistral. "Cascade Distillation" (pruning plus distillation; https://arxiv.org/abs/2601.08584, parent not named in the abstract). Not Qwen. Multimodal wrapper and FP8 add LoRA/PEFT friction. |

**Recommendation for Tier 1 cross-family replication:**
- **Primary:** Llama-3.2-3B-Instruct (most widely recognized; gated but obtainable; license requires "Llama" in derivative names, which matters only if adapters are distributed) and Phi-4-mini-instruct (MIT, native tool format).
- **Third family, permissive:** Granite-4.0-micro or Granite-3.3-2B (Apache).
- **Avoid as a "different family" claim:** SmolLM3, because of its Qwen3-distilled post-training data. Ministral-3-3B is also a poor fit because of FP8 and multimodal LoRA friction.
- **For a 1B-scale match to Qwen2.5-1.5B:** Gemma-3-1B-it or Llama-3.2-1B-Instruct (**the latter was not verified this session**).

---

## Verified bibliography (short form)

All arXiv IDs were checked via the arXiv API on 2026-12-28. Venues come from arXiv comments where noted; those marked (?) are unverified.

```
qin2023toolllm      | Qin et al.        | ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs | 2023 | ICLR 2024 (?) | arXiv:2307.16789
patil2023gorilla    | Patil et al.      | Gorilla: LLM Connected with Massive APIs | 2023 | NeurIPS 2024 (?) | arXiv:2305.15334
patil2025bfcl       | Patil et al.      | The Berkeley Function Calling Leaderboard (BFCL): From Tool Use to Agentic Evaluation of LLMs | 2025 | ICML 2025, PMLR 267 | https://proceedings.mlr.press/v267/patil25a.html
huang2023metatool   | Huang et al.      | MetaTool Benchmark: Deciding Whether to Use Tools and Which to Use | 2023 | ICLR 2024 (?) | arXiv:2310.03128
shi2025toolret      | Shi et al.        | Retrieval Models Aren't Tool-Savvy: Benchmarking Tool Retrieval | 2025 | ACL 2025 | arXiv:2503.01763
du2024anytool       | Du et al.         | AnyTool: Self-Reflective, Hierarchical Agents for Large-Scale API Calls | 2024 | ICML 2024 (?) | arXiv:2402.04253
zheng2024toolrerank | Zheng et al.      | ToolRerank: Adaptive and Hierarchy-Aware Reranking for Tool Retrieval | 2024 | LREC-COLING 2024 | arXiv:2403.06551
qu2024colt          | Qu et al.         | Towards Completeness-Oriented Tool Retrieval for LLMs | 2024 | CIKM 2024 | arXiv:2405.16089
chen2024reinvoke    | Chen et al.       | Re-Invoke: Tool Invocation Rewriting for Zero-Shot Tool Retrieval | 2024 | EMNLP Findings 2024 | arXiv:2408.01875
wang2024toolgen     | Wang et al.       | ToolGen: Unified Tool Retrieval and Calling via Generation | 2024 | ICLR 2025 | arXiv:2410.03439
hao2023toolkengpt   | Hao et al.        | ToolkenGPT: Augmenting Frozen LMs with Massive Tools via Tool Embeddings | 2023 | NeurIPS 2023 | arXiv:2305.11554
lumer2024toolshed   | Lumer et al.      | Toolshed: Scale Tool-Equipped Agents with Advanced RAG-Tool Fusion | 2024 | arXiv | arXiv:2410.14594
moon2024tool2vec    | Moon et al.       | Efficient and Scalable Estimation of Tool Representations in Vector Space | 2024 | arXiv | arXiv:2409.02141
gan2025ragmcp       | Gan et al.        | RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via RAG | 2025 | arXiv | arXiv:2505.03275
lumer2025scalemcp   | Lumer et al.      | ScaleMCP: Dynamic and Auto-Synchronizing MCP Tools for LLM Agents | 2025 | arXiv | arXiv:2505.06416
fei2025mcpzero      | Fei et al.        | MCP-Zero: Active Tool Discovery for Autonomous LLM Agents | 2025 | arXiv | arXiv:2506.01056
liu2025toolscope    | Liu et al.        | ToolScope: Enhancing LLM Agent Tool Use through Tool Merging and Context-Aware Filtering | 2025 | ACL 2026 Main | arXiv:2510.20036
faghih2025toolpref  | Faghih et al.     | Tool Preferences in Agentic LLMs are Unreliable | 2025 | EMNLP 2025 Main | arXiv:2505.18135
blankenstein2025bias| Blankenstein et al.| BiasBusters: Uncovering and Mitigating Tool Selection Bias in LLMs | 2025 | ICLR 2026 | arXiv:2510.00307
sneh2025tooltweak   | Sneh et al.       | ToolTweak: An Attack on Tool Selection in LLM-based Agents | 2025 | arXiv | arXiv:2510.02554
mo2025ama           | Mo et al.         | Attractive Metadata Attack: Inducing LLM Agents to Invoke Malicious Tools | 2025 | NeurIPS 2025 | arXiv:2508.02110
sureshbabu2026tcc   | Suresh Babu et al.| ToolChoiceConfusion: Causal Minimal Tool Filtering | 2026 | arXiv | arXiv:2606.06284
honor2026magicsel   | HONOR Agentic Search Team | MagicSelector: Joint Optimization for Agent Tool Selection | 2026 | arXiv | arXiv:2607.17751
hong2026islands     | Hong et al.       | Tools Are Not Islands: Set-Level Tool Retrieval | 2026 | arXiv | arXiv:2607.25718
liu2026skillret     | Liu et al.        | When Tool-Backed Skill Retrieval Fails: Source-Style Collapse | 2026 | arXiv | arXiv:2608.16502
shen2026mem2act     | Shen et al.       | Mem2ActBench | 2026 | arXiv | arXiv:2601.19935
agarwal2026switch   | Agarwal et al.    | Switchcraft: AI Model Router for Agentic Tool Calling | 2026 | arXiv | arXiv:2605.07112
schick2023toolformer| Schick et al.     | Toolformer: LMs Can Teach Themselves to Use Tools | 2023 | NeurIPS 2023 (?) | arXiv:2302.04761
tang2023toolalpaca  | Tang et al.       | ToolAlpaca: Generalized Tool Learning with 3000 Simulated Cases | 2023 | arXiv | arXiv:2306.05301
liu2024apigen       | Liu et al.        | APIGen: Verifiable and Diverse Function-Calling Datasets | 2024 | NeurIPS 2024 (?) | arXiv:2406.18518
zhang2024xlam       | Zhang et al.      | xLAM: A Family of Large Action Models | 2024 | tech report | arXiv:2409.03215
lin2024hammer       | Lin et al.        | Hammer: Robust Function-Calling for On-Device LMs via Function Masking | 2024 | arXiv (ICLR 2025 ?) | arXiv:2410.04587
liu2024toolace      | Liu et al.        | ToolACE: Winning the Points of LLM Function Calling | 2024 | ICLR 2025 (?) | arXiv:2409.00920
abdelaziz2024granite| Abdelaziz et al.  | Granite-Function Calling Model | 2024 | arXiv | arXiv:2407.00121
ye2024tltraining    | Ye et al.         | TL-Training: Task-Feature-Based Framework for Tool Use | 2024 | EMNLP 2025 | arXiv:2412.15495
gao2023confucius    | Gao et al.        | Confucius: Iterative Tool Learning from Introspection Feedback | 2023 | AAAI 2024 | arXiv:2308.14034
he2025gentool       | He et al.         | GenTool: Enhancing Tool Generalization via Zero-to-One and Weak-to-Strong Simulation | 2025 | ACL Findings 2025 | arXiv:2502.18990
mekala2024toolverif | Mekala et al.     | TOOLVERIFIER: Generalization to New Tools via Self-Verification | 2024 | arXiv | arXiv:2402.14158
erdogan2024tinyagent| Erdogan et al.    | TinyAgent: Function Calling at the Edge | 2024 | EMNLP 2024 Demo | arXiv:2409.00608
shen2024weak        | Shen et al.       | Small LLMs Are Weak Tool Learners: A Multi-LLM Agent | 2024 | arXiv | arXiv:2401.07324
shemla2026qlora     | Shemla et al.     | Internalizing Tool Knowledge in SLMs via QLoRA Fine-Tuning | 2026 | arXiv | arXiv:2605.17774
lee2025patool       | Lee et al.        | Don't Adapt SLMs for Tools; Adapt Tool Schemas to the Models | 2025 | ACL 2026 Main | arXiv:2510.07248
santillana2026fail  | Santillana et al. | Keyword Harnesses Fail Open: Diagnostic Ladder for Tool-Use Claims in SLMs | 2026 | arXiv | arXiv:2610.02142
qian2025toolrl      | Qian et al.       | ToolRL: Reward is All Tool Learning Needs | 2025 | arXiv | arXiv:2504.13958
feng2025retool      | Feng et al.       | ReTool: RL for Strategic Tool Use in LLMs | 2025 | arXiv | arXiv:2504.11536
zhang2025tooln1     | Zhang et al.      | Nemotron-Research-Tool-N1 | 2025 | arXiv | arXiv:2505.00024
jin2025searchr1     | Jin et al.        | Search-R1 | 2025 | arXiv | arXiv:2503.09516
wang2025otc         | Wang et al.       | Acting Less is Reasoning More! Teaching Model to Act Efficiently | 2025 | arXiv | arXiv:2504.14870
qian2025smart       | Qian et al.       | SMART: Self-Aware Agent for Tool Overuse Mitigation | 2025 | ACL Findings 2025 | arXiv:2502.11435
xu2024relign        | Xu et al.         | Reducing Tool Hallucination via Reliability Alignment | 2024 | arXiv | arXiv:2412.04141
chu2025sftrl        | Chu et al.        | SFT Memorizes, RL Generalizes | 2025 | arXiv | arXiv:2501.17161
fang2026toolcompass | Fang et al.       | Toolcompass: Guiding Tool Trialing, Not Suppressing It | 2026 | arXiv | arXiv:2609.25678
zhou2022ape         | Zhou et al.       | LLMs Are Human-Level Prompt Engineers | 2022 | ICLR 2023 (?) | arXiv:2211.01910
yang2023opro        | Yang et al.       | Large Language Models as Optimizers | 2023 | ICLR 2024 | arXiv:2309.03409
pryzant2023protegi  | Pryzant et al.    | Automatic Prompt Optimization with "Gradient Descent" and Beam Search | 2023 | EMNLP 2023 | arXiv:2305.03495
fernando2023pbreed  | Fernando et al.   | Promptbreeder | 2023 | arXiv | arXiv:2309.16797
khattab2023dspy     | Khattab et al.    | DSPy: Compiling Declarative LM Calls into Self-Improving Pipelines | 2023 | arXiv | arXiv:2310.03714
opsahlong2024mipro  | Opsahl-Ong et al. | Optimizing Instructions and Demonstrations for Multi-Stage LM Programs | 2024 | EMNLP 2024 | arXiv:2406.11695
yuksekgonul2024tg   | Yuksekgonul et al.| TextGrad | 2024 | arXiv | arXiv:2406.07496
agrawal2025gepa     | Agrawal et al.    | GEPA: Reflective Prompt Evolution Can Outperform RL | 2025 | ICLR 2026 Oral | arXiv:2507.19457
soylu2024better     | Soylu et al.      | Fine-Tuning and Prompt Optimization: Two Great Steps that Work Better Together | 2024 | EMNLP 2024 | arXiv:2407.10930
mosbach2023ftvsicl  | Mosbach et al.    | Few-shot Fine-tuning vs. In-context Learning | 2023 | ACL Findings 2023 | arXiv:2305.16938
spiegelhalter2026   | Spiegelhalter et al.| When Does Fine-Tuning Overtake Prompting? | 2026 | NeurIPS 2026 Wksp | arXiv:2612.05231
kavathekar2025slm   | Kavathekar et al. | Small Models, Big Tasks: SLMs for Function Calling | 2025 | EASE 2025 | arXiv:2504.19277
he2024promptonly    | He et al.         | Achieving Tool Calling Using Only Prompt Engineering | 2024 | arXiv | arXiv:2407.04997
ghoshal2026jtpro    | Ghoshal et al.    | JTPRO: Joint Tool-Prompt Reflective Optimization | 2026 | ACL Findings 2026 | arXiv:2604.19821
guo2026tracefree    | Guo et al.        | Learning to Rewrite Tool Descriptions for Reliable LLM-Agent Tool Use | 2026 | arXiv | arXiv:2602.20426
zhou2026singlerew   | Zhou et al.       | A Single Rewrite Suffices: Production Skill Description Optimization | 2026 | arXiv | arXiv:2606.30775
yuan2024easytool    | Yuan et al.       | EASYTOOL: Concise Tool Instruction | 2024 | arXiv | arXiv:2401.06201
qu2024draft         | Qu et al.         | From Exploration to Mastery (DRAFT) | 2024 | ICLR 2025 Oral | arXiv:2410.08197
hsieh2023tooldoc    | Hsieh et al.      | Tool Documentation Enables Zero-Shot Tool-Usage | 2023 | arXiv | arXiv:2308.00675
hasan2026smelly     | Hasan et al.      | MCP Tool Descriptions Are Smelly! | 2026 | arXiv | arXiv:2602.14878
wang2026docs2desc   | Wang et al.       | From Docs to Descriptions: Smell-Aware Evaluation of MCP Server Descriptions | 2026 | arXiv | arXiv:2602.18914
ross2025when2call   | Ross et al.       | When2Call: When (not) to Call Tools | 2025 | NAACL 2025 | arXiv:2504.18851
zhang2024tbh        | Zhang et al.      | ToolBeHonest | 2024 | arXiv | arXiv:2406.20015
yang2024incomplete  | Yang et al.       | Can Tool-augmented LLMs be Aware of Incomplete Conditions? | 2024 | arXiv | arXiv:2406.12307
wen2024abstain      | Wen et al.        | Know Your Limits: A Survey of Abstention in LLMs | 2024 | TACL | arXiv:2407.18418
kadavath2022know    | Kadavath et al.   | Language Models (Mostly) Know What They Know | 2022 | arXiv | arXiv:2207.05221
guo2017calib        | Guo et al.        | On Calibration of Modern Neural Networks | 2017 | ICML 2017 | arXiv:1706.04599
wang2023skr         | Wang et al.       | Self-Knowledge Guided Retrieval Augmentation | 2023 | arXiv | arXiv:2310.05002
li2025meco          | Li et al.         | Adaptive Tool Use in LLMs with Meta-Cognition Trigger | 2025 | ACL 2025 | arXiv:2502.12961
liu2026agentabstain | Liu et al.        | AgentAbstain: Do LLM Agents Know When Not to Act? | 2026 | arXiv | arXiv:2607.10059
shi2026overcall     | Shi et al.        | To Call or Not to Call: Diagnosing Intrinsic Over-Calling Bias | 2026 | arXiv | arXiv:2605.18882
chen2026steer       | Chen et al.       | Tunable Tool-Call Rates in LLM Agents via Representation Steering | 2026 | arXiv | arXiv:2608.25198
sun2026when2tool    | Sun et al.        | LLM Agents Already Know When to Call Tools -- Even Without Reasoning | 2026 | NeurIPS 2026 | arXiv:2605.09252
wu2026tocall        | Wu et al.         | To Call or Not to Call: A Framework to Assess and Optimize LLM Tool Calling | 2026 | arXiv | arXiv:2605.00737
wang2026asa         | Wang et al.       | ASA: Backbone-Training-Free Representation Engineering for Tool-Calling Agents (disputed) | 2026 | arXiv | arXiv:2602.04935
cacioli2026sdt      | Cacioli           | LLMs as Signal Detectors: Sensitivity, Bias, and the Temperature-Criterion Analogy | 2026 | arXiv | arXiv:2603.14893
cacioli2026meta     | Cacioli           | Do LLMs Know What They Know? Metacognitive Efficiency with SDT | 2026 | arXiv | arXiv:2603.25112
zhang2026overact    | Zhang et al.      | OverAct: Proactive Over-Authorization in Tool-Calling Agents | 2026 | arXiv | arXiv:2610.01508
karpukhin2020dpr    | Karpukhin et al.  | Dense Passage Retrieval | 2020 | EMNLP 2020 | arXiv:2004.04906
xiong2020ance       | Xiong et al.      | ANCE: Approximate Nearest Neighbor Negative Contrastive Learning | 2020 | arXiv | arXiv:2007.00808
hathidara2026tsense | Hathidara et al.  | ToolSense: Auditing Parametric Tool Knowledge | 2026 | EMNLP 2026 Findings | arXiv:2606.12451
wu2024sealtools     | Wu et al.         | Seal-Tools | 2024 | arXiv | arXiv:2405.08355
li2023apibank       | Li et al.         | API-Bank | 2023 | EMNLP 2023 | arXiv:2304.08244
guo2024stabletb     | Guo et al.        | StableToolBench | 2024 | arXiv | arXiv:2403.07714
basu2024nestful     | Basu et al.       | NESTFUL | 2024 | arXiv | arXiv:2409.03797
yao2024taubench     | Yao et al.        | τ-bench | 2024 | arXiv | arXiv:2406.12045
lu2024toolsandbox   | Lu et al.         | ToolSandbox | 2024 | arXiv | arXiv:2408.04682
chen2025acebench    | Chen et al.       | ACEBench | 2025 | arXiv | arXiv:2501.12851
ye2025toolhop       | Ye et al.         | ToolHop | 2025 | ACL 2025 Main | arXiv:2501.02506
wang2025mcpbench    | Wang et al.       | MCP-Bench | 2025 | arXiv | arXiv:2508.20453
luo2025mcpuniverse  | Luo et al.        | MCP-Universe | 2025 | arXiv | arXiv:2508.14704
qu2024survey        | Qu et al.         | Tool Learning with LLMs: A Survey | 2024 | Frontiers of CS | arXiv:2405.17935
liu2026ministral3   | Liu et al.        | Ministral 3 | 2026 | arXiv | arXiv:2601.08584
```

Unverified or not-located items:
- The arXiv ID for "When Tools Look Alike" (only a NeurIPS 2026 listing was seen).
- Llama-3.2-1B-Instruct card (not fetched).
- Content of the Gemma 3 tool template.
- The Word-template desk-reject announcement.
- BFCL dataset license.
- Several conference venues marked (?).
