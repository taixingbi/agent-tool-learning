# S2 — Literature review: agent-side routing prompts and routing skills (verified, 2026-12-27)

**Decision:** D-098.

**Scope.** This review extends [S0's review](S0_skill_optimization_literature_review.md), which already verified OPRO, DSPy, MIPROv2, ProTeGi, TextGrad, GEPA and NPO, plus the closest tool-description optimizers. Here the focus is the **agent-owned** side.

## How this was verified

**Sweeps.** Three independent sweeps ran on 2026-12-26 / 27, each on primary pages only:
- arXiv abs / HTML pages and the arXiv export API;
- ACL Anthology, PMLR and proceedings pages;
- official vendor documentation.

**Status labels:**
- **V:** full text, HTML tables or official docs checked against the claim.
- **V-abs:** abstract and metadata only.
- **U:** not verified. U items are listed at the end and not counted.

**Count:** about 95 distinct verified entries; overlaps between sweeps are merged.

**Venues and numbers.** Venues are as stated on the primary page. Numbers are quoted only where they were seen on it.

**Caveat.** Many 2026 entries are unreviewed preprints. arXiv ids marked † have dates that do not fit the id month (§10). This could be an arXiv quirk. Re-check before citing.

## 1. Automatic instruction optimization — the established optimizers (S0, new facts only)

| Work | id | New fact relevant to S2 | Status |
|---|---|---|---|
| GEPA | 2507.19457 | listed as ICLR 2026 Oral. In PRISM (below), GEPA was the **weakest** prompt-only optimizer on BFCL (+2.0 pp) and negative on τ²-Retail (−4.7) | V |
| OPRO, revisited | 2405.10276 (ACL Findings 2024) | OPRO has "limited effectiveness in small-scale LLMs" as the *optimizer*. Recommends direct, clear instructions | V-abs |
| APE / EvoPrompt / Promptbreeder / PromptAgent / SAMMO / PromptWizard | 2211.01910 / 2309.08532 (ICLR 2024) / 2309.16797 / 2310.16427 / 2404.02319 / 2405.18369 | propose-and-score, evolutionary, MCTS-on-errors, structure-aware and critique-synthesize instruction search: **error-driven rewriting is long established** | V-abs |
| ETGPO | 2602.00997 | error-taxonomy-guided rewriting at about 1/3 of GEPA's tokens | V-abs |
| ReAPO | 2611.36061 (NeurIPS 2026) | single-run results on small benchmarks are misleading. Supports multi-seed / CI reporting | V-abs |
| State-space PO | 2511.18619 | dev 0.40 → 0.80 vs test 0.20 → 0.50: **validation overfitting** | V-abs |
| GEPA vs SkillOpt replication | 2610.26020 | SkillOpt's validation gain **reversed** on held-out data | V-abs |

## 2. Agent-side / system-prompt optimization for tool use (closest to S2)

| Work | id / venue | What is optimized; models | Key result | Status |
|---|---|---|---|---|
| **Beyond Prompts (PRISM)** | 2609.05736, EMNLP 2026 | **system prompt only** vs prompt + tool-boundary middleware; BFCL multi-round, τ²; gpt-5.4-mini, Qwen3-32B, GPT-OSS-20B | prompt-only mean lift on BFCL: hill-climbing 7.4, MIPROv2 5.8, GEPA 2.0 pp; τ²-Retail GEPA −4.7; worst case −13.5. Gated acceptance. **No SFT / RL, no small models** | V |
| **Reinforced Agent** | 2604.27233 | a reviewer-agent prompt optimized with GEPA; GPT-4o agent, GPT-5-mini reviewer | BFCL non-live **irrelevance 87.6 → 90.4**, relevance 91.0 → 92.5. No fine-tuning comparison; no model < 4B | V |
| MAS-PromptBench | 2606.23664 | system prompts of multi-agent systems (MAS-GEPA / MIPRO); BFCL, ToolHop, API-Bank | BFCL −4.0 to +24.0; tool-calling average +4.3; tool calling gains more than reasoning | V |
| AvaTaR | 2406.11200, NeurIPS 2024 | agent prompt for tool use, optimized contrastively from positive / negative examples | +14% Hit@1 retrieval, +13% QA (relative); large models, multi-step | V-abs |
| Talk Less, Call Right | 2509.00482, EMNLP 2025 workshop | function-calling role prompt: APO vs **hand-written rules** | rules 0.571 vs zero-shot 0.519; **hand rules beat APO** on reducing unnecessary calls | V-abs |
| EffGen | 2602.00887, ICML 2026 | tool-calling prompt compression / optimization, 1.5B–32B | prompt optimization **+11.2% at 1.5B** vs +2.4% at 32B: small models are more prompt-sensitive | V-abs |
| SPRIG | 2410.14826, ICLR 2026 | system prompt built from components (genetic edits), 47 task types | one system prompt ≈ task-specific prompts; transfers across families / sizes / languages | V-abs |
| MetaSPO | 2505.09666, NeurIPS 2025 | system prompt meta-learned across user prompts | reusable system prompt on 14 unseen datasets | V-abs |
| PROMST | 2402.08702, EMNLP 2024 | prompts of multi-step agent tasks with human-feedback rules | +10.6–29.3% over the best baselines; multi-step | V-abs |
| Agent / program optimizers: Trace / OptoPrime, AgentOptimizer (roll-back, early stop), ADAS, AgentSquare, AFlow, MASS (ICLR 2026) | 2406.16218 / 2402.11359 / 2408.08435 / 2410.06153 / 2410.10762 / 2502.02533 | whole-agent, workflow or module search | broader search spaces. **AgentOptimizer already uses roll-back and accept / reject** | V-abs |

## 3. Error-driven decision rules and versioned skills

| Work | id / venue | Mechanism | Key result | Status |
|---|---|---|---|---|
| **ERGO** † | 2607.20497, EACL 2027 | diagnose → prescribe → rewrite **decision rules** from error batches for **confusable label pairs**: essentially our P3 / P3i for classification | CLINC150 94.4%; converges in 3–5 iterations; Gemma-3-27B only +1.18 (n.s.); Sonnet → Haiku transfer 82.9 vs 82.4 for Haiku's own. No small models, no fine-tuning comparison | V |
| **SkillOpt** | 2605.23904 | a **single versioned skill document**: bounded add / delete / replace edits, **accepted only if held-out validation strictly improves**, rejected-edit buffer, "textual learning rate" | best or tied in 52 / 52 cells; transfers across scales. This is our P4 mechanism almost exactly | V-abs |
| ACE | 2510.04618, ICLR 2026 | incremental "playbook" curation against "context collapse" | +10.6% agents, +8.6% finance | V-abs |
| SRT (Self-Regression-Test) | 2611.36802 | per-skill versioned regression contracts; commit / repair / **rollback** | retained accuracy +8.3–11.4; contracts do not compose across multi-skill refactors | V-abs |
| EvoSkillQA | 2612.13341 | failure-proposed edits committed only after a replay gate (target, unseen-family, historical, adjacent) | historical regression 10.58% → 5.10%; production data | V-abs |
| SkillPlumber | 2611.25429 | per-instruction coverage labels (followed / not followed / not covered) | separates wrong instructions from ignored ones | V-abs |

## 4. Modular skills as artifacts, and whether organization matters

| Work | id / URL | Finding | Status |
|---|---|---|---|
| Anthropic Agent Skills (engineering blog, 16 Oct 2025; open standard 18 Dec 2025) and the agentskills.io specification | official pages | a skill is a folder with SKILL.md (`name`, `description`, progressive disclosure). Versioning is only a `metadata` convention; there is no evaluation methodology | V |
| OpenAI / ChatGPT skills docs | learn.chatgpt.com/docs/build-skills | the same SKILL.md format. The harness's choice of what enters context changes between versions: a confound for skill experiments | V |
| SkillsBench | 2602.12670 | with / without-skill pairs: +16.2 pp (v1), 33.9 → 50.5% (v4); 16 / 84 tasks negative; self-generated skills gave no benefit; ≤ 3 modules beat exhaustive bundles (confounded with content amount) | V-abs |
| Skill Blocks | 2608.14943 | same content, four loading styles: large token savings, **no detected quality difference** | V-abs |
| Progressive-disclosure wiki ablation | 2607.04576 (preregistered) | organization changed cost and access, not detected quality | V-abs |
| EvoSkill-GUI | 2609.17653 | single-file vs multi-file skill +2.85 pp (one benchmark, unnamed model, confounded) | V (Table 3) |
| FormatSpread (Sclar et al.) | 2310.11324, ICLR 2024 | **up to 76 points** from meaning-preserving format changes; persists with scale and instruction tuning; weakly correlated across models | V-abs |
| He et al. (prompt format) | 2411.10541 | plain / Markdown / JSON / YAML: up to 40% variation on GPT-3.5, less on GPT-4 | V-abs |
| Order-of-addition design | 2607.05537 | factorial test of the order of prompt elements | V-abs |
| POSIX; ProSA; multi-prompt evaluation; Calibrate Before Use | 2410.02185 (Findings EMNLP 2024); 2410.12405 (Findings EMNLP 2024); 2401.00595 (TACL); 2102.09690 (ICML 2021) | sensitivity indices; smaller models less robust; single-prompt evaluation is brittle; content-free calibration separates a bias shift (up to +30% absolute) | V-abs |

**Conclusion of this section:**
- Presentation effects are large and model-specific.
- **Modular organization *per se* (identical content) has no reliable accuracy evidence.**
- The pilot therefore needs same-content controls: flat and reordered.

## 5. Tool-use abstention / NO_CALL

| Work | id / venue | Finding | Status |
|---|---|---|---|
| **When2Call** | 2504.18851, NAACL 2025 | Qwen2.5-1.5B: F1 29.9, tool hallucination 23%, **BFCL irrelevance 71.9%** under a prompt that already says "Only use a tool if it directly answers…". Preference training (RPO) beats SFT: 8B hallucination 7.0 → 1.2%. SFT made a 4B model over-conservative | V |
| **When2Tool / Probe&Prefill** | 2605.09252, NeurIPS 2026 | **five system-prompt modes on Qwen3-1.7B–32B and Llama.** "Necessary" cut calls by only 0.06 per task. "Sparse" (ΔAcc −8.4) and "No Tool" (−28.7) suppress necessary calls too. Necessity is linearly decodable from hidden states (AUROC 0.89–0.96); probing cuts 38% of calls for −1.7% accuracy. **The strongest evidence that prompt-only abstention instructions shift propensity rather than discrimination** | V |
| MetaTool | 2310.03128 | few-shot prompting moves tool-awareness F1 a lot on 7–13B models (e.g. 11.5 → 54.3), unevenly; accuracy flat or lower | V |
| Hammer | 2410.04587 | 1.5B: BFCL irrelevance 72.18; an **inverse relationship** between irrelevance detection and call accuracy as the irrelevance-data share varies (training side) | V |
| PRISMS sparse neurons † | 2608.00218 | Qwen3-1.7B–14B: over-calling / missing detectable from the prompt (AUROC 0.90–1.00); "**thinking reduces over-calling but increases missing**" | V |
| To Call or Not to Call (offset) / (framework) / knowing-doing gap | 2605.18882 / 2605.00737 / 2605.14038 (NeurIPS 2026) | over-calling is an intrinsic offset; self-reported need is unreliable; behaviour ≠ recognized need in 27–54% of cases | V-abs |
| SMART; Relign; efficient tool calling; ToolBeHonest; AwN / NoisyToolBench | 2502.11435 (ACL Findings 2025); 2412.04141; 2503.06708; 2406.20015; 2409.00557 (EMNLP 2025) | overuse and hallucination fixed mainly by training; solvability judgement is the main failure; prompt-based clarification helps a neighbouring decision | V-abs |
| AbstentionBench; Know Your Limits; Don't Hallucinate, Abstain | 2506.09038; 2407.18418 (TACL); 2402.00367 (ACL 2024) | a crafted system prompt "can boost abstention" but does not fix uncertainty reasoning (large models); prompting / self-reflection abstention is weak | V-abs |
| BFCL | PMLR v267 patil25a, ICML 2025 | defines irrelevance (abstention) evaluation | V-abs |
| Over-refusal analogues: XSTest, OR-Bench, DRO | 2308.01263 (NAACL 2024); 2405.20947 (ICML 2025); 2401.18018 (ICML 2024) | restrictive system prompts raise refusals on **both** unsafe and safe inputs (Mistral-7B safe-prompt refusal 1.6 → 18.8%; OR-Bench ρ = 0.89); safety prompts shift all representations toward refusal. **Propensity, not discrimination** | V (XSTest, OR-Bench) |

**In-repo evidence (P1-E, 2026-12-25).**
- On base 1.5B, an explicit NO_CALL instruction raised greedy NO_CALL accuracy by 9.2 pp.
- It also raised P(call) AUROC from 0.858 to 0.893 (native format), a small discrimination gain.
- Thresholds did most of the work.

**An unexplained gap.** When2Call's 1.5B irrelevance call rate (about 28%) is far below our 73–87% on UTRB-v1. The datasets and formats differ, so the pilot includes P0 + a hand rule (PNC).

## 6. Instruction interference and reasoning instructions

| Work | id / venue | Finding | Status |
|---|---|---|---|
| ManyIFEval ("When Instructions Multiply") | 2509.21051, Findings EMNLP 2025 | performance degrades consistently as simultaneous instructions are added (≤ 10) | V-abs |
| IFScale | 2507.11538 | gpt-4.1-nano 94.0% at 10 instructions → 16.2% at 500; primacy bias; mostly omissions | V |
| Control Illusion | 2502.15851, AAAI-26 | the system / user split does not reliably set priority; built-in biases win | V-abs |
| Lost in the Middle; Same Task, More Tokens | 2307.03172 (TACL); 2402.14848 (ACL 2024) | position and length alone degrade use of instructions or context | V-abs |
| To CoT or not to CoT; Mind Your Step; When Thinking Fails | 2409.12183 (ICLR 2025); 2410.21333; 2505.11423 | CoT helps mainly math / logic; can hurt up to 36.3 pp; lowers instruction following | V-abs |
| Instruction Hierarchy; SysBench | 2404.13208; 2408.10943 | priority achieved by training; system-message following is imperfect | V-abs |

## 7. Non-parametric policy improvement

| Work | id / venue | Finding | Status |
|---|---|---|---|
| Training-Free GRPO | 2510.08191 | group-relative semantic advantage distilled into an in-context experience library, framed as an SFT + GRPO alternative. AIME25 67.9 → 73.3 on a 671B model, about $18, 100 samples. **No small models** | V |
| In-context bandit RL (Monea et al.) | 2410.05362, COLM 2025 | LLMs learn in context from (input, prediction, reward) triples in a **single-step contextual bandit**, our task type, 500M–70B. Unstable; limited reasoning about errors | V-abs |
| Dynamic Cheatsheet; ReasoningBank; Agent KB; Memento; ExpeL; Agent-Pro | 2504.07952 (EACL 2026 per the ACL Anthology); 2509.25140 (ICLR 2026); 2507.06229; 2508.16153; 2308.10144 (AAAI 2024); 2402.17574 (ACL 2024) | memory / experience / insight libraries improve large agents; failure-derived items help | V-abs |

## 8. Prompt / skill optimization vs and with post-training

| Work | id / venue | Finding | Status |
|---|---|---|---|
| **Spiegelhalter et al.** (S0) | 2612.05231, NeurIPS 2026 workshop | Qwen3 0.6–4B: LoRA overtakes ICL at about 50 labels; **GEPA "not competitive"** | V-abs |
| BetterTogether | 2407.10930, EMNLP 2024 | alternating prompts + weights beats weights-only by up to 60% and prompts-only by up to 6% (7–8B) | V-abs |
| mmGRPO | 2508.04660, ACM CAIS 2026 | GRPO + APO: +11% vs post-trained LM, +5% vs prompts alone, incl. classification | V-abs |
| INSPO | 2512.01945 | instructions co-evolved inside the RL loop | V-abs |
| FLARE | 2608.02919 | instructions + examples: tool calling 87.0% vs 81.0% for GEPA (GPT-5) | V-abs |
| Small-model function calling: Small Models, Big Tasks; TinyLLM; QLoRA tool internalization | 2504.19277 (EASE 2025); 2511.22138; 2605.17774 | fine-tuning is best for small models; format adherence is poor under prompting | V-abs |
| RL tool selection: Transferable tool selection; ToolSearcher | 2610.31483; 2609.30906 (NeurIPS 2026) | RL for discriminating similar tools | V-abs |

## 9. Cross-model transfer and model upgrades

| Work | id / venue | Finding | Status |
|---|---|---|---|
| **Chess APO benchmark** | 2610.00416 | of 49 cross-model pairs, 31 positive, 16 negative, 2 unchanged. The prompt with the largest native gain hurt 5 / 7 other models | V (HTML) |
| MAPO †; PromptBridge; TRAS / Automatic Prompt Migration | 2407.04118; 2512.01420; 2507.09839 | prompts are model-specific ("Model Drifting"); migration with a regularizer from correct predictions | V-abs |
| Optimize Cheap, Deploy Strong; NPO; GReaTer (ICLR 2025) | 2608.10694; 2608.27266; 2412.09722 | upward and within-family transfer often works | V-abs |
| ChatGPT drift; Regression Bugs (ACL 2021); MUSCLE; Is My Prompt Getting Worse?; RETAIN | 2307.09009; 2105.03048; 2407.09435; 2311.11123; 2409.03928 | behaviour drifts across versions; the **negative-flip rate** is the regression metric; slice-level prompt regression suites | V-abs |
| PUMA | 2601.12034, AAAI 2026 | soft-prompt migration across upgrades (tangential) | V-abs |
| **Base → SFT of the same model** | — | **no direct study found.** Indirect: format sensitivity survives instruction tuning (Sclar) | — |

## 10. Mismatches and unverified items

**Mismatches (†):**
- **ERGO 2607.20497:** v1 dated 15 Jun 2026; it also says "five models" but its table lists four.
- **2608.00030 and 2608.00218:** July v1 dates under an August id.
- **MAPO 2407.04118:** posted July 2024, but its comment gives Findings of EMNLP 2023.
- **2507.09839:** its actual title is "Stabilizing Black-Box Prompt Optimization with Textual Regularization and Signal Aggregation" (APM is a sub-contribution).
- **When2Tool:** 6% vs 4.2% across versions.
- **SkillsBench:** v1 and v4 differ.
- **2610.26020:** names a "Qwen3.8-27B".
- **Agent KB:** numbers differ between v1 and v5.
- **MASkills 2609.02094:** search snippets claimed rollback, but the abstract does not mention it.

**U (not counted):**
- "Curse of Instructions" as a title: probably an earlier name of ManyIFEval.
- Small-model CoT harm in Wei et al.
- xLAM / APIGen irrelevance data.
- Venues seen only in search: AbstentionBench, MetaTool, SkillsBench, Agent KB, CAIN 2024.
- The appendix prompt baselines of 2608.00218.
- Search-only numbers for PromptBridge and ReasoningBank.
- Several 2026 skill surveys.

## 11. What already exists (summary)

| Proposed S2 mechanism | Already exists in |
|---|---|
| Optimizing the agent's system prompt with tools frozen | PRISM, Reinforced Agent, MAS-PromptBench, AvaTaR, SPRIG, MetaSPO |
| Error-driven rewriting of decision rules | ProTeGi, PromptAgent, PromptWizard, ERGO, ETGPO, GEPA |
| Iterative accept / reject with a validation gate; rollback | SkillOpt, AgentOptimizer, PRISM, SRT, EvoSkillQA |
| Versioned modular skills | Agent Skills spec, ACE, SkillOpt, SAMMO, AgentSquare |
| Prompt-only abstention instructions | When2Tool (and its negative result), PNC-style rules, AbstentionBench, MetaTool |
| Prompt optimization vs / with post-training | GEPA vs GRPO, Training-Free GRPO, BetterTogether, mmGRPO, Spiegelhalter |
| Cross-model transfer of optimized prompts | SPRIG, SkillOpt, Optimize Cheap, ERGO; negative: MAPO, PromptBridge, Chess APO |

**Changing the optimization target to the agent side does not by itself establish novelty.** The remaining gaps are empirical; see [S2_research_gap_analysis.md](S2_research_gap_analysis.md).
