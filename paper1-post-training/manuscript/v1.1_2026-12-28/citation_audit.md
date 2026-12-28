# Citation audit — Paper 1 manuscript v1.0 (2026-12-27)

**Scope:** the bibliography in [`references.bib`](references.bib) for *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study*.

**Result:** **77 verified entries** are in `references.bib`. Another 12 were verified but left out as optional (§d.2). 9 candidate references or claims from the internal reports were removed or not used because they could not be verified (§d.1). No identifier was invented.

## (a) Method

1. **Candidates.** Candidate references came from the internal reports: S0 / S2 literature reviews and gap analyses, PT_N1, N7-C, N8, N9-A, the manuscript outline, the v0.1 draft, and the dataset audits. They were then completed against the must-cover topic list. **No entry in those reports was trusted as written.**
2. **Primary-source check.** Every entry was checked on 2026-12-27 against at least one primary page:
   - **arXiv works:** each `arxiv.org/abs/<id>` page was fetched and parsed. Title, the full author list, first-version date, the Comments line, journal-ref and DOI come from its `citation_*` metadata. The arXiv export API was rate-limited (HTTP 429), so abstract pages were used instead.
   - **Venues:** checked on a proceedings page wherever possible:
     - ACL Anthology `.bib` files (title, authors, pages, DOI);
     - PMLR pages (ICML: title, authors, pages);
     - the OpenReview API v2 search (venue string, e.g. "ICLR 2026 Oral"; forum ID used as the URL);
     - NeurIPS proceedings pages;
     - Crossref DOI records (journals, SOSP, Nature).
   - **Software and datasets:** Hugging Face dataset and model pages, the GitHub `CITATION.cff`, and the vendor's own page. The Kimi K3 report title was read from the PDF's title page.
   - **Unreachable sources:** DBLP blocked automated access (bot challenge) and Semantic Scholar returned HTTP 429, so neither was used.
3. **Venue rule.** Where a preprint was later published, the venue is cited and the arXiv ID is kept in `eprint`. Where the only venue evidence is the arXiv Comments line (e.g. "Accepted to EMNLP 2026"), the entry stays an arXiv `@misc`, marked "accepted (arXiv comment)", unless OpenReview or a proceedings page confirmed the venue.
4. **Titles.** Where the published title differs from the arXiv title, the **published** title is used and the difference is noted (DSPy, TextGrad, Hammer, DeepSeek-R1).
5. **Authors.** The full list is given when there are at most 12 authors. Otherwise the first 10 are listed, followed by `and others`, and the first author is recorded exactly.
6. **What was not checked.** Claims about each paper rest on its **abstract**. Bodies were not re-read in this pass, except where an earlier internal report states a full-text check; such claims are marked "abstract-level" in the novelty section. Reported numbers are the authors' own, quoted only where the abstract shows them.
7. **BibTeX check.** `references.bib` was checked with a strict brace-balanced parser: 77 entries, unique keys, and `author`, `title` and `year` present in every entry. It uses only the standard fields `author`, `title`, `booktitle`, `journal`, `volume`, `number`, `pages`, `publisher`, `series`, `institution`, `type`, `howpublished`, `year`, `doi`, `eprint`, `archivePrefix` and `url`. Title-variant notes are kept in this audit, not in the `.bib`. It is UTF-8 (accented author names only) and contains no LaTeX macros except escaped `\&`, `\_` and `\%`. No Typst or BibTeX binary is installed on this machine, so **a Typst compile was not run here.**

**Status labels in the table:**
- **peer-reviewed:** a venue confirmed on a proceedings or publisher page, or on OpenReview.
- **preprint:** no venue found.
- **preprint (accepted):** a venue claimed only in the arXiv comment.
- **technical report**, **software** or **dataset:** as named.

## (b) Verified entries

Columns: key · exact title · first author · year · venue [status] · identifier · verified via · topic · used for which claim.

| key | title | first author | year | venue [status] | identifier | verified via | topic | used for |
|---|---|---|---|---|---|---|---|---|
| `zhou2023ape` | Large Language Models Are Human-Level Prompt Engineers | Zhou, Yongchao | 2023 | ICLR 2023 [peer-reviewed] | arXiv:2211.01910 | arXiv abs; OpenReview YVozFftExy (venue: ICLR 2023) ([link](https://openreview.net/forum?id=YVozFftExy)) | APO | Related work: propose-and-score instruction search |
| `yang2024opro` | Large Language Models as Optimizers | Yang, Chengrun | 2024 | ICLR 2024 (poster) [peer-reviewed] | arXiv:2309.03409 | arXiv abs; OpenReview Bb4VGOWELI ([link](https://openreview.net/forum?id=Bb4VGOWELI)) | APO | Related work: LLM-as-optimizer; best instruction differs by scorer model (RQ3) |
| `zhang2024revisitingopro` | Revisiting OPRO: The Limitations of Small-Scale LLMs as Optimizers | Zhang, Tuo | 2024 | Findings of ACL 2024 [peer-reviewed] | arXiv:2405.10276, doi:10.18653/v1/2024.findings-acl.100 | arXiv abs; ACL Anthology 2024.findings-acl.100 ([link](https://aclanthology.org/2024.findings-acl.100/)) | APO | RQ3/S4: small models are weak prompt optimizers (7B as its own optimizer) |
| `pryzant2023protegi` | Automatic Prompt Optimization with "Gradient Descent" and Beam Search | Pryzant, Reid | 2023 | EMNLP 2023 [peer-reviewed] | arXiv:2305.03495, doi:10.18653/v1/2023.emnlp-main.494 | arXiv abs; ACL Anthology 2023.emnlp-main.494 ([link](https://aclanthology.org/2023.emnlp-main.494/)) | APO | Methods/related work: ancestor of error-driven critique-edit-select rewriting (S1/S2 error-driven arms) |
| `khattab2024dspy` | DSPy: Compiling Declarative Language Model Calls into State-of-the-Art Pipelines | Khattab, Omar | 2024 | ICLR 2024 (spotlight) [peer-reviewed] | arXiv:2310.03714 | arXiv abs; OpenReview sY5N0zY5Od ([link](https://openreview.net/forum?id=sY5N0zY5Od)) | APO | Related work: programmatic prompt optimization framework |
| `opsahlong2024mipro` | Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs | Opsahl-Ong, Krista | 2024 | EMNLP 2024 [peer-reviewed] | arXiv:2406.11695, doi:10.18653/v1/2024.emnlp-main.525 | arXiv abs; ACL Anthology 2024.emnlp-main.525 ([link](https://aclanthology.org/2024.emnlp-main.525/)) | APO | Related work: MIPRO/MIPROv2; established optimizer baseline we did not run (limitation) |
| `yuksekgonul2025textgrad` | Optimizing Generative AI by Backpropagating Language Model Feedback | Yuksekgonul, Mert | 2025 | Nature 639 (2025) [peer-reviewed] | arXiv:2406.07496, doi:10.1038/s41586-025-08661-4 | arXiv abs; Crossref DOI 10.1038/s41586-025-08661-4 ([link](https://doi.org/10.1038/s41586-025-08661-4)) | APO | Related work: textual-gradient optimization (TextGrad) |
| `fernando2024promptbreeder` | Promptbreeder: Self-Referential Self-Improvement via Prompt Evolution | Fernando, Chrisantha | 2024 | ICML 2024 (PMLR 235) [peer-reviewed] | arXiv:2309.16797 | arXiv abs; PMLR v235 fernando24a ([link](https://proceedings.mlr.press/v235/fernando24a.html)) | APO | Related work: evolutionary prompt optimization |
| `guo2024evoprompt` | EvoPrompt: Connecting LLMs with Evolutionary Algorithms Yields Powerful Prompt Optimizers | Guo, Qingyan | 2024 | ICLR 2024 (arXiv comment) [peer-reviewed] | arXiv:2309.08532 | arXiv abs (comment: ICLR 2024) ([link](https://arxiv.org/abs/2309.08532)) | APO | Related work: evolutionary prompt optimization |
| `agrawal2026gepa` | GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning | Agrawal, Lakshya A | 2026 | ICLR 2026 (oral) [peer-reviewed] | arXiv:2507.19457 | arXiv abs (comment: Accepted to ICLR 2026 Oral); OpenReview RQm2KQTM5r ([link](https://openreview.net/forum?id=RQm2KQTM5r)) | APO-reflective | Methods: our gated iterative single-rule loop is in the style of GEPA; Intro: prompt optimization claimed to rival RL |
| `soylu2024bettertogether` | Fine-Tuning and Prompt Optimization: Two Great Steps that Work Better Together | Soylu, Dilara | 2024 | EMNLP 2024 [peer-reviewed] | arXiv:2407.10930, doi:10.18653/v1/2024.emnlp-main.597 | arXiv abs; ACL Anthology 2024.emnlp-main.597 ([link](https://aclanthology.org/2024.emnlp-main.597/)) | PO-vs-FT | RQ1/RQ4: prompt optimization and fine-tuning combined; budgets not matched |
| `spiegelhalter2026finetuning` | When Does Fine-Tuning Overtake Prompting? An Accuracy and Cost Analysis of Small Language Models on Narrow Tasks | Spiegelhalter, Urs | 2026 | arXiv preprint; NeurIPS 2026 Workshop on On-Device Intelligence (arXiv comment; OpenReview "ODI 2026 Poster") [preprint (workshop)] | arXiv:2612.05231 | arXiv abs; OpenReview XFSEKRwBKO ([link](https://arxiv.org/abs/2612.05231)) | PO-vs-FT | Contribution 1 novelty: closest prior comparison of LoRA vs GEPA on small Qwen3 models (FT wins; GEPA not competitive) |
| `qu2025draft` | From Exploration to Mastery: Enabling LLMs to Master Tools via Self-Driven Interactions | Qu, Changle | 2025 | ICLR 2025 (oral) [peer-reviewed] | arXiv:2410.08197 | arXiv abs; OpenReview QKBu1BOAwd ([link](https://openreview.net/forum?id=QKBu1BOAwd)) | tool-desc | Related work / RQ3: iterative tool-documentation refinement (DRAFT) with cross-model transfer |
| `guo2026tracefree` | Learning to Rewrite Tool Descriptions for Reliable LLM-Agent Tool Use | Guo, Ruocheng | 2026 | arXiv preprint [preprint] | arXiv:2602.20426 | arXiv abs ([link](https://arxiv.org/abs/2602.20426)) | tool-desc | Related work: trained tool-description rewriter (Trace-Free+) |
| `lu2026docschisel` | DOCSCHISEL: Adaptive Tool Documentation Optimization Framework for LLM Agents | Lu, You | 2026 | arXiv preprint [preprint] | arXiv:2608.10037 | arXiv abs ([link](https://arxiv.org/abs/2608.10037)) | tool-desc | RQ3: documentation edits are backbone-dependent |
| `ghoshal2026jtpro` | JTPRO: A Joint Tool-Prompt Reflective Optimization Framework for Language Agents | Ghoshal, Sandip | 2026 | Findings of ACL 2026 (arXiv journal-ref + DOI) [peer-reviewed] | arXiv:2604.19821, doi:10.18653/v1/2026.findings-acl.2017 | arXiv abs (journal-ref and DOI) ([link](https://arxiv.org/abs/2604.19821)) | tool-desc | Contribution 1: joint optimization of agent prompt and tool schemas already exists |
| `zhou2026singlerewrite` | A Single Rewrite Suffices: Empirical Lessons from Production Skill Description Optimization | Zhou, Yangqiaoyu | 2026 | arXiv preprint [preprint] | arXiv:2606.30775 | arXiv abs ([link](https://arxiv.org/abs/2606.30775)) | tool-desc | S1 discussion: one error-driven description rewrite captures most of the gain; pair editing < 0.5% |
| `bodner2026decision` | Prompt Optimization for Decision Models | Bodner, Benjamin Jacob | 2026 | arXiv preprint [preprint] | arXiv:2612.23206 | arXiv abs ([link](https://arxiv.org/abs/2612.23206)) | tool-desc | Contribution 1 novelty: six optimizers on option/tool descriptions under a shared budget (closest prior to S1) |
| `zhao2026prism` | Beyond Prompts: Measuring and Optimizing LLM Tool-Agent Harnesses | Zhao, Cen Mia | 2026 | arXiv preprint; accepted to EMNLP 2026 (arXiv comment) [preprint (accepted)] | arXiv:2609.05736 | arXiv abs ([link](https://arxiv.org/abs/2609.05736)) | agent-prompt | Contribution 1/S2: system-prompt and harness optimization for tool agents; reports brittle selected updates |
| `zhang2026sprig` | SPRIG: Improving Large Language Model Performance by System Prompt Optimization | Zhang, Lechen | 2026 | ICLR 2026 (poster) [peer-reviewed] | arXiv:2410.14826 | arXiv abs; OpenReview VdVV24KSWK ([link](https://openreview.net/forum?id=VdVV24KSWK)) | agent-prompt | RQ3: optimized system prompts transfer across families and sizes |
| `yang2026skillopt` | SkillOpt: Executive Strategy for Self-Evolving Agent Skills | Yang, Yifan | 2026 | arXiv preprint [preprint] | arXiv:2605.23904 | arXiv abs ([link](https://arxiv.org/abs/2605.23904)) | agent-prompt | S2 methods: bounded skill edits accepted only on strict held-out improvement (our gated loop mechanism) |
| `cui2026ergo` | From Errors to Rules: Iterative Prompt Optimization for Text Classification | Cui, Yueying | 2026 | arXiv preprint; accepted to EACL 2027 (arXiv comment) [preprint (accepted)] | arXiv:2607.20497 | arXiv abs ([link](https://arxiv.org/abs/2607.20497)) | agent-prompt | S2 methods: error-driven decision rules for confused label pairs |
| `shinn2023reflexion` | Reflexion: Language Agents with Verbal Reinforcement Learning | Shinn, Noah | 2023 | NeurIPS 2023 (poster) [peer-reviewed] | arXiv:2303.11366 | arXiv abs; OpenReview vAElhFcKW6 ([link](https://openreview.net/forum?id=vAElhFcKW6)) | agent-self-improvement | Related work: verbal self-reflection for agents |
| `anthropic2025agentskills` | Equipping Agents for the Real World with Agent Skills | Anthropic | 2025 | Anthropic engineering post, 16 Oct 2025 [technical blog / software spec] | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills ([link](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)) | agent-self-improvement | Intro/Methods: routing skill as an agent-owned SKILL.md-style artifact |
| `giummarra2026reflective` | Understanding When Reflective Prompt and Skill Optimization Helps on Locally Served Reasoning Models: A Two-Model Study of GEPA and SkillOpt | Giummarra, Andrea | 2026 | arXiv preprint [preprint] | arXiv:2610.26020 | arXiv abs ([link](https://arxiv.org/abs/2610.26020)) | APO-reflective | S2/S4 discussion: validation gains of GEPA/SkillOpt can reverse on held-out data |
| `sclar2024formatspread` | Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting | Sclar, Melanie | 2024 | ICLR 2024 (poster) [peer-reviewed] | arXiv:2310.11324 | arXiv abs; OpenReview RIu5lyNXjT ([link](https://openreview.net/forum?id=RIu5lyNXjT)) | sensitivity | RQ3: format sensitivity is large and weakly correlated across models |
| `voronov2024mindyourformat` | Mind Your Format: Towards Consistent Evaluation of In-Context Learning Improvements | Voronov, Anton | 2024 | Findings of ACL 2024 [peer-reviewed] | arXiv:2401.06766, doi:10.18653/v1/2024.findings-acl.375 | arXiv abs; ACL Anthology 2024.findings-acl.375 ([link](https://aclanthology.org/2024.findings-acl.375/)) | sensitivity | RQ3: best templates do not transfer across models |
| `mizrahi2024multiprompt` | State of What Art? A Call for Multi-Prompt LLM Evaluation | Mizrahi, Moran | 2024 | TACL 12 (2024) [peer-reviewed] | arXiv:2401.00595, doi:10.1162/tacl_a_00681 | arXiv abs; ACL Anthology 2024.tacl-1.52 ([link](https://aclanthology.org/2024.tacl-1.52/)) | sensitivity | Methods: single-prompt evaluation is brittle (motivates placebo/generic-rewrite controls) |
| `zhao2021calibrate` | Calibrate Before Use: Improving Few-shot Performance of Language Models | Zhao, Tony Z. | 2021 | ICML 2021 (PMLR 139) [peer-reviewed] | arXiv:2102.09690 | arXiv abs; PMLR v139 zhao21c ([link](https://proceedings.mlr.press/v139/zhao21c.html)) | sensitivity | RQ2: prompt effects as label-bias shifts correctable by calibration |
| `chen2023mapo` | MAPO: Boosting Large Language Model Performance with Model-Adaptive Prompt Optimization | Chen, Yuyan | 2023 | Findings of EMNLP 2023 [peer-reviewed] | arXiv:2407.04118, doi:10.18653/v1/2023.findings-emnlp.215 | arXiv abs; ACL Anthology 2023.findings-emnlp.215 ([link](https://aclanthology.org/2023.findings-emnlp.215/)) | transfer | RQ3/S4: model-adaptive prompt optimization |
| `wang2026promptbridge` | PromptBridge: Cross-Model Prompt Transfer for Large Language Models | Wang, Yaxuan | 2026 | COLM 2026 (OpenReview) [peer-reviewed] | arXiv:2512.01420 | arXiv abs; OpenReview klFWV2uoNr (venue COLM 2026) ([link](https://openreview.net/forum?id=klFWV2uoNr)) | transfer | RQ3: cross-model prompt drift |
| `lesort2026chess` | Benchmarking Prompt Optimization of Large Language Models With Chess | Lesort, Timothée | 2026 | arXiv preprint [preprint] | arXiv:2610.00416 | arXiv abs ([link](https://arxiv.org/abs/2610.00416)) | transfer | RQ3: APO across eight target models; cross-model transfer is mixed |
| `schick2023toolformer` | Toolformer: Language Models Can Teach Themselves to Use Tools | Schick, Timo | 2023 | NeurIPS 2023 (oral) [peer-reviewed] | arXiv:2302.04761 | arXiv abs; OpenReview Yacmpz84TH ([link](https://openreview.net/forum?id=Yacmpz84TH)) | tool-learning | Intro: tool-use LLMs |
| `patil2024gorilla` | Gorilla: Large Language Model Connected with Massive APIs | Patil, Shishir G. | 2024 | NeurIPS 2024 (poster) [peer-reviewed] | arXiv:2305.15334 | arXiv abs; OpenReview tBRNC6YemY ([link](https://openreview.net/forum?id=tBRNC6YemY)) | tool-learning | Intro: API selection with retrieval |
| `qin2024toolllm` | ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs | Qin, Yujia | 2024 | ICLR 2024 (spotlight) [peer-reviewed] | arXiv:2307.16789 | arXiv abs; OpenReview dHng2O0Jjr ([link](https://openreview.net/forum?id=dHng2O0Jjr)) | tool-learning | Intro/related work: ToolBench and retrieve-then-select over 16k APIs |
| `li2023apibank` | API-Bank: A Comprehensive Benchmark for Tool-Augmented LLMs | Li, Minghao | 2023 | EMNLP 2023 [peer-reviewed] | arXiv:2304.08244, doi:10.18653/v1/2023.emnlp-main.187 | arXiv abs; ACL Anthology 2023.emnlp-main.187 ([link](https://aclanthology.org/2023.emnlp-main.187/)) | tool-learning | Related work: tool-use benchmark |
| `patil2025bfcl` | The Berkeley Function Calling Leaderboard (BFCL): From Tool Use to Agentic Evaluation of Large Language Models | Patil, Shishir G. | 2025 | ICML 2025 (PMLR 267) [peer-reviewed] | https://proceedings.mlr.press/v267/patil25a.html | PMLR v267 patil25a; OpenReview 2GmDdhBdDk ([link](https://proceedings.mlr.press/v267/patil25a.html)) | tool-learning/data | Data: BFCL v4 items (family track, irrelevance) used in our benchmarks |
| `liu2024apigen` | APIGen: Automated PIpeline for Generating Verifiable and Diverse Function-Calling Datasets | Liu, Zuxin | 2024 | NeurIPS 2024 Datasets and Benchmarks (poster) [peer-reviewed] | arXiv:2406.18518 | arXiv abs; OpenReview Jfg3vw2bjx ([link](https://openreview.net/forum?id=Jfg3vw2bjx)) | data | Data: xLAM function-calling-60k (Salesforce/xlam-function-calling-60k) is a source of our items |
| `lin2025hammer` | Robust Function-Calling for On-Device Language Model via Function Masking | Lin, Qiqiang | 2025 | ICLR 2025 (spotlight) [peer-reviewed] | arXiv:2410.04587 | arXiv abs; OpenReview yVQcr4qjD6; HF dataset card MadeAgents/xlam-irrelevance-7.5k cites this paper ([link](https://openreview.net/forum?id=yVQcr4qjD6)) | abstention/data | Data: xLAM-irrelevance-7.5k source; related work: irrelevance-call trade-off |
| `huang2024metatool` | MetaTool Benchmark for Large Language Models: Deciding Whether to Use Tools and Which to Use | Huang, Yue | 2024 | ICLR 2024 (poster) [peer-reviewed] | arXiv:2310.03128 | arXiv abs; OpenReview R0c2qtalgG ([link](https://openreview.net/forum?id=R0c2qtalgG)) | abstention | Contribution 2 novelty: already separates tool-usage awareness from tool selection |
| `ross2025when2call` | When2Call: When (not) to Call Tools | Ross, Hayley | 2025 | NAACL 2025 [peer-reviewed] | arXiv:2504.18851, doi:10.18653/v1/2025.naacl-long.174 | arXiv abs; ACL Anthology 2025.naacl-long.174 ([link](https://aclanthology.org/2025.naacl-long.174/)) | abstention/data | Data source (When2Call); contributions 2/5: no-call SFT data makes models over-conservative |
| `glaive2023functioncalling` | Glaive Function Calling v2 (glaiveai/glaive-function-calling-v2) | Glaive AI | 2023 | Hugging Face dataset (Apache-2.0) [dataset] | https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2 | https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2 ([link](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2)) | data | Data: Glaive v2 rows used in training items |
| `sun2026when2tool` | LLM Agents Already Know When to Call Tools -- Even Without Reasoning | Sun, Chung-En | 2026 | NeurIPS 2026 (poster) [peer-reviewed] | arXiv:2605.09252 | arXiv abs; OpenReview xCTlbKHWcR ([link](https://openreview.net/forum?id=xCTlbKHWcR)) | abstention | Contribution 2 novelty: prompt-only abstention suppresses necessary calls too (propensity); necessity linearly decodable (AUROC) |
| `liang2026toolsinsideout` | Tools Inside-Out: Improving Post-Training of Large Language Models for Function Calling | Liang, Kaisheng | 2026 | arXiv preprint (21 Dec 2026) [preprint] | arXiv:2612.35696 | arXiv abs ([link](https://arxiv.org/abs/2612.35696)) | SFT-RL/hard-neg | Contribution 4 novelty: SFT gives most gain, little from DPO/GRPO; hard-negative look-alike refusals (concurrent) |
| `shi2025toolret` | Retrieval Models Aren't Tool-Savvy: Benchmarking Tool Retrieval for Large Language Models | Shi, Zhengliang | 2025 | Findings of ACL 2025 [peer-reviewed] | arXiv:2503.01763, doi:10.18653/v1/2025.findings-acl.1258 | arXiv abs; ACL Anthology 2025.findings-acl.1258 ([link](https://aclanthology.org/2025.findings-acl.1258/)) | retrieval | Related work: tool retrieval is hard for IR models; retrieval baselines |
| `gan2025ragmcp` | RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation | Gan, Tiantian | 2025 | arXiv preprint [preprint] | arXiv:2505.03275 | arXiv abs ([link](https://arxiv.org/abs/2505.03275)) | catalogue | Related work: selection degrades with many tools in prompt |
| `kate2025longfunceval` | LongFuncEval: Measuring the effectiveness of long context models for function calling | Kate, Kiran | 2025 | arXiv preprint [preprint] | arXiv:2505.10570 | arXiv abs ([link](https://arxiv.org/abs/2505.10570)) | catalogue | Related work: long-catalogue function calling degradation (K up to 100) |
| `dai2026toolsearcher` | ToolSearcher: Optimizing Tool Selection at Scale via Reinforcement Learning | Dai, Zhenlong | 2026 | NeurIPS 2026 (poster) [peer-reviewed] | arXiv:2609.30906 | arXiv abs; OpenReview EFnOrwjviv ([link](https://openreview.net/forum?id=EFnOrwjviv)) | RL-tool | Contribution 4: RL for similar-tool discrimination at scale |
| `schulman2017ppo` | Proximal Policy Optimization Algorithms | Schulman, John | 2017 | arXiv preprint [preprint] | arXiv:1707.06347 | arXiv abs ([link](https://arxiv.org/abs/1707.06347)) | RL | Methods: PPO clipped objective underlying GRPO |
| `shao2024deepseekmath` | DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models | Shao, Zhihong | 2024 | arXiv preprint [preprint] | arXiv:2402.03300 | arXiv abs ([link](https://arxiv.org/abs/2402.03300)) | RL | Methods: GRPO |
| `guo2025deepseekr1` | DeepSeek-R1 Incentivizes Reasoning in LLMs through Reinforcement Learning | Guo, Daya | 2025 | Nature 645 (2025) [peer-reviewed] | arXiv:2501.12948, doi:10.1038/s41586-025-09422-z | arXiv abs (journal-ref and DOI); Crossref DOI 10.1038/s41586-025-09422-z ([link](https://doi.org/10.1038/s41586-025-09422-z)) | RL | Intro: RL with verifiable rewards via GRPO |
| `yu2025dapo` | DAPO: An Open-Source LLM Reinforcement Learning System at Scale | Yu, Qiying | 2025 | NeurIPS 2025 (poster) [peer-reviewed] | arXiv:2503.14476 | arXiv abs; OpenReview 2a36EMSSTp ([link](https://openreview.net/forum?id=2a36EMSSTp)) | RL | Methods: dynamic sampling of zero-variance groups (our difficulty-aware GRPO variant) |
| `liu2025drgrpo` | Understanding R1-Zero-Like Training: A Critical Perspective | Liu, Zichen | 2025 | COLM 2025 [peer-reviewed] | arXiv:2503.20783 | arXiv abs; OpenReview 5PAF7PAY2Y (venue COLM 2025) ([link](https://openreview.net/forum?id=5PAF7PAY2Y)) | RL | Methods: unnormalised GRPO advantage (Dr. GRPO) |
| `xiong2025minimalist` | A Minimalist Approach to LLM Reasoning: from Rejection Sampling to Reinforce | Xiong, Wei | 2025 | arXiv preprint [preprint] | arXiv:2504.11343 | arXiv abs; OpenReview (no accepted venue found) ([link](https://arxiv.org/abs/2504.11343)) | RL | Contribution 4: filtering all-correct/all-wrong prompts (reward saturation) |
| `yan2025luffy` | Learning to Reason under Off-Policy Guidance | Yan, Jianhao | 2025 | NeurIPS 2025 (poster) [peer-reviewed] | arXiv:2504.14945 | arXiv abs; OpenReview vO8LLoNWWk ([link](https://openreview.net/forum?id=vO8LLoNWWk)) | RL | Methods: off-policy guidance; our label-anchored GRPO is a known idea in a new setting |
| `qian2025toolrl` | ToolRL: Reward is All Tool Learning Needs | Qian, Cheng | 2025 | NeurIPS 2025 (poster) [peer-reviewed] | arXiv:2504.13958 | arXiv abs; OpenReview eOLdGbXT6t ([link](https://openreview.net/forum?id=eOLdGbXT6t)) | RL-tool | Contribution 4: reward design for RL tool use |
| `zhang2026tooln1` | Nemotron-Research-Tool-N1: Exploring Tool-Using Language Models with Reinforced Reasoning | Zhang, Shaokun | 2026 | ICLR 2026 (poster) [peer-reviewed] | arXiv:2505.00024 | arXiv abs; OpenReview yiE16lWzDj ([link](https://openreview.net/forum?id=yiE16lWzDj)) | RL-tool | Contribution 4: GRPO for tool calling; SFT-then-RL not necessarily better |
| `chu2025sftrl` | SFT Memorizes, RL Generalizes: A Comparative Study of Foundation Model Post-training | Chu, Tianzhe | 2025 | ICML 2025 (PMLR 267) [peer-reviewed] | arXiv:2501.17161 | arXiv abs; PMLR v267 chu25c ([link](https://proceedings.mlr.press/v267/chu25c.html)) | SFT-RL | Contribution 4: SFT vs RL generalisation debate |
| `vonwerra2020trl` | TRL: Transformers Reinforcement Learning | von Werra, Leandro | 2020 | software (CITATION.cff) [software] | https://github.com/huggingface/trl | https://github.com/huggingface/trl/blob/main/CITATION.cff ([link](https://github.com/huggingface/trl)) | infra | Methods: SFT/GRPO trainer (cite the version used) |
| `karpukhin2020dpr` | Dense Passage Retrieval for Open-Domain Question Answering | Karpukhin, Vladimir | 2020 | EMNLP 2020 [peer-reviewed] | arXiv:2004.04906, doi:10.18653/v1/2020.emnlp-main.550 | arXiv abs; ACL Anthology 2020.emnlp-main.550 ([link](https://aclanthology.org/2020.emnlp-main.550/)) | hard-neg | Related work: hard negatives (BM25 negatives) for discrimination |
| `xiong2021ance` | Approximate Nearest Neighbor Negative Contrastive Learning for Dense Text Retrieval | Xiong, Lee | 2021 | ICLR 2021 [peer-reviewed] | arXiv:2007.00808 | arXiv abs; iclr.cc/virtual/2021/poster/2673 (search result); Microsoft Research page linking OpenReview zeFrfgyZln ([link](https://openreview.net/forum?id=zeFrfgyZln)) | hard-neg | Related work: globally mined hard negatives |
| `chow1970reject` | On Optimum Recognition Error and Reject Tradeoff | Chow, C. K. | 1970 | IEEE Trans. Inf. Theory 16(1) (1970) [peer-reviewed] | doi:10.1109/TIT.1970.1054406 | Crossref DOI 10.1109/TIT.1970.1054406 ([link](https://doi.org/10.1109/TIT.1970.1054406)) | calibration | Contribution 2: NO_CALL threshold as a reject option |
| `guo2017calibration` | On Calibration of Modern Neural Networks | Guo, Chuan | 2017 | ICML 2017 (PMLR 70) [peer-reviewed] | arXiv:1706.04599 | arXiv abs; PMLR v70 guo17a ([link](https://proceedings.mlr.press/v70/guo17a.html)) | calibration | Methods: post-hoc calibration |
| `geifman2017selective` | Selective Classification for Deep Neural Networks | Geifman, Yonatan | 2017 | NeurIPS 2017 [peer-reviewed] | arXiv:1705.08500 | arXiv abs; papers.nips.cc 2017 hash 4a8423d5 ([link](https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html)) | calibration | Contribution 2: selective classification by confidence thresholding |
| `kadavath2022know` | Language Models (Mostly) Know What They Know | Kadavath, Saurav | 2022 | arXiv preprint [preprint] | arXiv:2207.05221 | arXiv abs ([link](https://arxiv.org/abs/2207.05221)) | calibration | Related work: LLM self-knowledge and calibration |
| `wen2025abstention` | Know Your Limits: A Survey of Abstention in Large Language Models | Wen, Bingbing | 2025 | TACL 13 (2025) [peer-reviewed] | arXiv:2407.18418, doi:10.1162/tacl_a_00754 | arXiv abs; ACL Anthology 2025.tacl-1.26 ([link](https://aclanthology.org/2025.tacl-1.26/)) | abstention | Related work: LLM abstention survey |
| `hu2022lora` | LoRA: Low-Rank Adaptation of Large Language Models | Hu, Edward J. | 2022 | ICLR 2022 [peer-reviewed] | arXiv:2106.09685 | arXiv abs; iclr.cc/virtual/2022/poster/6319 (search result); microsoft/LoRA citation (OpenReview nZeVKeeFYf9) ([link](https://openreview.net/forum?id=nZeVKeeFYf9)) | infra | Methods: LoRA adapters |
| `kwon2023vllm` | Efficient Memory Management for Large Language Model Serving with PagedAttention | Kwon, Woosuk | 2023 | SOSP 2023 [peer-reviewed] | arXiv:2309.06180, doi:10.1145/3600006.3613165 | arXiv abs; Crossref DOI 10.1145/3600006.3613165 ([link](https://doi.org/10.1145/3600006.3613165)) | infra | Methods: vLLM serving (PagedAttention, prefix caching) |
| `qwen2024qwen25` | Qwen2.5 Technical Report | Qwen Team | 2024 | arXiv preprint (technical report) [technical report] | arXiv:2412.15115 | arXiv abs; HF model card Qwen/Qwen2.5-1.5B-Instruct ([link](https://arxiv.org/abs/2412.15115)) | model | Methods: Qwen2.5-1.5B/7B-Instruct |
| `kimiteam2026k3` | Kimi K3: Open Frontier Intelligence | Kimi Team | 2026 | technical report (GitHub PDF; no arXiv ID found) [technical report] | https://github.com/MoonshotAI/Kimi-K3 | https://github.com/MoonshotAI/Kimi-K3 (k3_tech_report.pdf, title page read) ([link](https://github.com/MoonshotAI/Kimi-K3)) | model | Methods: frontier descriptive baseline (Kimi K3.1 via Amazon Bedrock); K3 family report - no separate K3.1 report found |
| `chen2024bgem3` | M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation | Chen, Jianlyu | 2024 | Findings of ACL 2024 [peer-reviewed] | arXiv:2402.03216, doi:10.18653/v1/2024.findings-acl.137 | arXiv abs; ACL Anthology 2024.findings-acl.137 ([link](https://aclanthology.org/2024.findings-acl.137/)) | retrieval | Methods: bge-m3 dense retrieval baseline |
| `robertson2009bm25` | The Probabilistic Relevance Framework: BM25 and Beyond | Robertson, Stephen | 2009 | Foundations and Trends in IR (2009) [peer-reviewed] | doi:10.1561/1500000019 | Crossref DOI 10.1561/1500000019 ([link](https://doi.org/10.1561/1500000019)) | retrieval | Methods: BM25 baseline |
| `efron1979bootstrap` | Bootstrap Methods: Another Look at the Jackknife | Efron, Bradley | 1979 | Annals of Statistics 7(1) (1979) [peer-reviewed] | doi:10.1214/aos/1176344552 | Crossref DOI 10.1214/aos/1176344552 ([link](https://doi.org/10.1214/aos/1176344552)) | statistics | Statistics: bootstrap CIs |
| `field2007clustered` | Bootstrapping Clustered Data | Field, Christopher A. | 2007 | JRSS-B 69(3) (2007) [peer-reviewed] | doi:10.1111/j.1467-9868.2007.00593.x | Crossref DOI 10.1111/j.1467-9868.2007.00593.x ([link](https://doi.org/10.1111/j.1467-9868.2007.00593.x)) | statistics | Statistics: request-clustered bootstrap |
| `holm1979simple` | A Simple Sequentially Rejective Multiple Test Procedure | Holm, Sture | 1979 | Scand. J. Stat. 6(2) (1979) [peer-reviewed] | https://www.jstor.org/stable/4615733 | JSTOR stable 4615733 (page reachable; metadata from search snippets and BibBase) ([link](https://www.jstor.org/stable/4615733)) | statistics | Statistics: Holm correction |
| `dror2018hitchhiker` | The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing | Dror, Rotem | 2018 | ACL 2018 [peer-reviewed] | doi:10.18653/v1/P18-1128 | ACL Anthology P18-1128 ([link](https://aclanthology.org/P18-1128/)) | statistics | Statistics: significance testing practice in NLP |
| `miller2024errorbars` | Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations | Miller, Evan | 2024 | arXiv preprint [preprint] | arXiv:2411.00640 | arXiv abs ([link](https://arxiv.org/abs/2411.00640)) | statistics | Statistics: clustered standard errors / paired analysis for LLM evals |
| `wang2024promptagent` *(held back)* | PromptAgent: Strategic Planning with Language Models Enables Expert-level Prompt Optimization | Wang, Xinyuan | 2024 | ICLR 2024 (poster) [peer-reviewed] | arXiv:2310.16427 | arXiv abs; OpenReview 22pyNMuIoa ([link](https://openreview.net/forum?id=22pyNMuIoa)) | APO | Related work: error-reflection prompt search |
| `hsieh2023tooldoc` *(held back)* | Tool Documentation Enables Zero-Shot Tool-Usage with Large Language Models | Hsieh, Cheng-Yu | 2023 | arXiv preprint [preprint] | arXiv:2308.00675 | arXiv abs ([link](https://arxiv.org/abs/2308.00675)) | tool-desc | Related work: documentation quality drives zero-shot tool use |
| `yuan2025easytool` *(held back)* | EASYTOOL: Enhancing LLM-based Agents with Concise Tool Instruction | Yuan, Siyu | 2025 | NAACL 2025 [peer-reviewed] | arXiv:2401.06201, doi:10.18653/v1/2025.naacl-long.44 | arXiv abs; ACL Anthology 2025.naacl-long.44 ([link](https://aclanthology.org/2025.naacl-long.44/)) | tool-desc | Related work: LLM-condensed tool descriptions (generic rewrite analogue) |
| `wu2024avatar` *(held back)* | AvaTaR: Optimizing LLM Agents for Tool Usage via Contrastive Reasoning | Wu, Shirley | 2024 | NeurIPS 2024 [peer-reviewed] | arXiv:2406.11200 | arXiv abs; OpenReview N4quRxE19p ([link](https://openreview.net/forum?id=N4quRxE19p)) | agent-prompt | Related work: contrastive agent-prompt optimization for tool use |
| `choi2025metaspo` *(held back)* | System Prompt Optimization with Meta-Learning | Choi, Yumin | 2025 | NeurIPS 2025 (poster) [peer-reviewed] | arXiv:2505.09666 | arXiv abs; OpenReview IYVknFxsJb ([link](https://openreview.net/forum?id=IYVknFxsJb)) | agent-prompt | RQ3: meta-learned system prompts; cross-model transfer |
| `zhang2026ace` *(held back)* | Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models | Zhang, Qizheng | 2026 | ICLR 2026 (arXiv comment) [peer-reviewed] | arXiv:2510.04618 | arXiv abs (comment: ICLR 2026) ([link](https://arxiv.org/abs/2510.04618)) | agent-self-improvement | Related work: evolving agent contexts/playbooks |
| `li2026skillsbench` *(held back)* | SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks | Li, Xiangyi | 2026 | arXiv preprint [preprint] | arXiv:2602.12670 | arXiv abs ([link](https://arxiv.org/abs/2602.12670)) | agent-self-improvement | Related work: curated vs self-generated agent skills |
| `liu2025toolace` *(held back)* | ToolACE: Winning the Points of LLM Function Calling | Liu, Weiwen | 2025 | ICLR 2025 (poster) [peer-reviewed] | arXiv:2409.00920 | arXiv abs; OpenReview 8EB8k6DdCU ([link](https://openreview.net/forum?id=8EB8k6DdCU)) | tool-learning | Related work: synthetic function-calling data incl. irrelevance; SFT for tool calling |
| `liu2026toolscope` *(held back)* | ToolScope: Enhancing LLM Agent Tool Use through Tool Merging and Context-Aware Filtering | Liu, Marianne Menglin | 2026 | arXiv preprint; ACL 2026 main (arXiv comment) [preprint (accepted)] | arXiv:2510.20036 | arXiv abs ([link](https://arxiv.org/abs/2510.20036)) | catalogue | Related work: redundant/overlapping tools reduce selection |
| `honor2026magicselector` *(held back)* | MagicSelector: Joint Optimization for Agent Tool Selection via Counterfactual Decomposition and Progressive Reranking | HONOR Agentic Search Team | 2026 | arXiv preprint [preprint] | arXiv:2607.17751 | arXiv abs ([link](https://arxiv.org/abs/2607.17751)) | hard-neg | Contribution 4: hard-negative mining for discriminating highly similar tools (reranker side) |
| `qu2021rocketqa` *(held back)* | RocketQA: An Optimized Training Approach to Dense Passage Retrieval for Open-Domain Question Answering | Qu, Yingqi | 2021 | NAACL 2021 [peer-reviewed] | arXiv:2010.08191, doi:10.18653/v1/2021.naacl-main.466 | arXiv abs; ACL Anthology 2021.naacl-main.466 ([link](https://aclanthology.org/2021.naacl-main.466/)) | hard-neg | Limitations: false negatives among mined near-duplicates (denoising) |
| `hanley1982auc` *(held back)* | The Meaning and Use of the Area under a Receiver Operating Characteristic (ROC) Curve | Hanley, James A. | 1982 | Radiology 143(1) (1982) [peer-reviewed] | doi:10.1148/radiology.143.1.7063747 | Crossref DOI 10.1148/radiology.143.1.7063747 ([link](https://doi.org/10.1148/radiology.143.1.7063747)) | statistics | Methods: AUROC of the call score |

## (c) Discrepancies in the internal literature reports

Each row compares an internal report with the primary source. The correction is what `references.bib` uses.

| # | Report(s) | What the report says | Primary source shows | Correction |
|---|---|---|---|---|
| 1 | PT_N1 §1 | Dr. GRPO (2503.20783) is "ICML 2025" | OpenReview: **COLM 2025**. At ICML 2025 it appears only as an AI4Math workshop poster | `liu2025drgrpo` → COLM 2025 |
| 2 | S0 §2 | TextGrad, *Nature* 639 (2025), cited under its arXiv title | Crossref: the *Nature* title is **"Optimizing generative AI by backpropagating language model feedback"**, 639(8055):609–616 | published title used; arXiv ID kept |
| 3 | S0 §1 | DSPy, ICLR 2024, cited under its arXiv title | OpenReview ICLR 2024 spotlight title: **"…into State-of-the-Art Pipelines"**. arXiv: "…into Self-Improving Pipelines" | ICLR title used; noted |
| 4 | N7-C §5, S2 §5 | Hammer (2410.04587) cited as an arXiv preprint | OpenReview: **ICLR 2025 Spotlight**, titled **"Robust Function-Calling for On-Device Language Model via Function Masking"** (no "Hammer:") | `lin2025hammer` → ICLR 2025 |
| 5 | N7-C §6; S0 §15 | ToolRet is "ACL 2025" | ACL Anthology: **Findings of ACL 2025**, 2025.findings-acl.1258 (N8 already had this right) | Findings of ACL 2025 |
| 6 | S2 §5 (and the arXiv comment) | Know Your Limits: "TACL" / "TACL 2024" | Anthology 2025.tacl-1.26: **TACL vol. 13 (2025)**, pp. 529–556 | 2025 |
| 7 | S0 §9, S2 §9 | PromptBridge (2512.01420) cited as an arXiv preprint | OpenReview: **COLM 2026** | `wang2026promptbridge` → COLM 2026 |
| 8 | PT_N1 §1 | DAPO, LUFFY, ToolRL: no venue, or "NeurIPS 2025" from search pages | OpenReview: **all three are NeurIPS 2025 posters** | venues added |
| 9 | — (bibliography convention) | DeepSeek-R1 cited as DeepSeek-AI, arXiv 2501.12948 | Crossref: *Nature* 645(8081):633–638 (2025), titled **"DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning"**; first author **Daya Guo** (194 authors) | `guo2025deepseekr1`; *Nature* title |
| 10 | S2 §1; S0 §1 | GEPA "listed as ICLR 2026 Oral" | confirmed (arXiv comment and OpenReview RQm2KQTM5r) | — |
| 11 | S2 §5 / N7-C §5 | "When2Tool / Probe&Prefill" (S2) vs Sun et al., "LLM Agents Already Know When to Call Tools" (N7-C) | the **paper title** is "LLM Agents Already Know When to Call Tools -- Even Without Reasoning", NeurIPS 2026. When2Tool is the benchmark it introduces | cite by paper title (`sun2026when2tool`) |
| 12 | PT_N9A table ("negative priors") | 2610.35981: "Unlikelihood / NPO / DPO + NLL on Qwen3-4B with LoRA … never beat a step-matched SFT control (−2.6 to −20.8 pp)" | the arXiv page is **"Small agents should know what their tools do"** (EffectWorld). Its abstract reports **large gains** from LoRA adapters trained on effect-verified data; nothing in it supports the negative-prior claim | **claim not used**; entry not cited (§d.1). Re-read the body before any use |
| 13 | S0 / S2 venue notes | Kimi K3.1 is the frontier baseline | **no Kimi K3.1 technical report exists.** The family report is "Kimi K3: Open Frontier Intelligence" (Kimi Team, Moonshot AI, 2026), a GitHub PDF with no arXiv ID. The Kimi blog only links a "K3.1 Pro" page | cite `kimiteam2026k3` as the family report; give the Bedrock model ID (`moonshotai.kimi-k3.1`) in the text, not as a reference |
| 14 | — (common citation) | BM25: Robertson & Zaragoza, *FnTIR* 3(4):333–389 | the Crossref record for DOI 10.1561/1500000019 gives **vol. 4, issue 1–2, pp. 1–174** | volume and pages left out; cite the DOI only. Check the now-publishers page before printing |
| 15 | S2 §4 | "Calibrate Before Use" (Zhao et al.) | arXiv lists **Tony Z. Zhao**; PMLR lists **Zihao Zhao**, the same person | arXiv form kept; PMLR 139:12697–12706 |
| 16 | PT_N8 §2 | ToolScope DOI 10.18653/v1/2026.acl-long.1573 | **not confirmed in this pass.** arXiv says only "ACL Main Conference 2026" | held back (§d.2); if used, cite as accepted (arXiv comment) until the Anthology page is checked |
| 17 | S2 §10 | ERGO 2607.20497 has a June date under a July ID | confirmed: the arXiv page shows v1 15 Jun 2026; the comment says "Accepted to EACL 2027" | cited as a preprint (accepted) |
| 18 | PT_N1 §1–2 | PODS "ICML 2026", Knapsack RL "ICML 2026", AdaRFT "NeurIPS 2025 workshop / TMLR", Online Difficulty Filtering "EACL 2026" | **venues not verified in this pass** | not included (§d.1). Verify before citing |
| 19 | S0 §6 | Voyager: venue not confirmed | OpenReview: **"Accepted by TMLR"** | not cited in v1.0; venue now known |
| 20 | N7-C §5; S2 §5 | When2Call: "no-call SFT data makes models over-conservative; RPO mitigates" | the abstract confirms only that preference optimization "shows considerably more improvement than traditional fine-tuning". The over-conservativeness claim is body-level (N7-C) and was **not re-checked** | phrase it as "preference training outperforms SFT"; quote the body only after re-reading |
| 21 | N7-C §5 | MetaTool is "ICLR 2024 ‡" (secondary) | OpenReview R0c2qtalgG: **ICLR 2024 poster**. A different "MetaTool … Meta-task Augmentation" paper exists; do not confuse them | confirmed |
| 22 | S0 §4 | Hsieh et al. (2308.00675): no venue | still no venue found | held back (§d.2) |
| 23 | S0 §14 / S2 §8 | Spiegelhalter et al.: "NeurIPS 2026 workshop" | arXiv comment: **NeurIPS 2026 Workshop on On-Device Intelligence**. OpenReview lists it as an ODI 2026, SLM-Agents and LIGHT poster | `@misc` with the workshop named |
| 24 | S0 / S2 | Promptbreeder: ICML 2024 | PMLR 235:13481–13544 confirmed. PMLR spells the second author "Dylan Sunil Banarse" | arXiv form kept |

**No title in the internal reports pointed to a nonexistent arXiv ID.** All 2026 IDs that were checked resolve to real pages:
- 2612.23206, 2612.05231, 2612.35696
- 2609.05736, 2605.23904, 2607.20497, 2606.30775
- 2604.19821, 2602.20426, 2608.10037
- 2610.00416, 2610.26020, 2605.09252, 2605.14038
- 2609.30906, 2607.17751, 2611.00544, 2610.14334
- 2605.18882, 2605.00737, 2608.27266, 2608.10694
- 2602.14878, 2602.21265, 2610.35981

The problems found are venue, title and content mismatches, not fabricated papers.

## (d) Entries removed or not used

### d.1 Removed or unverifiable (not in `references.bib`)

| Candidate | Source report | Why removed |
|---|---|---|
| Content claim for 2610.35981 (objectives lose to matched SFT) | PT_N9A | the abstract does not support the claim (discrepancy 12) |
| SIMBA (DSPy optimizer) | S0 §1 | documentation only; no citable paper |
| "Curse of Instructions" (as a title) | S2 §10 | unverified title (the report itself marks it U) |
| PODS, Knapsack RL, AdaRFT, Online Difficulty Filtering, E³-RL | PT_N1 | venues unverified in this pass; not needed, since DAPO and LUFFY cover dynamic sampling and anchoring |
| 2606.16364 "Looking Is Not Picking" | PT_N9A | withdrawn on arXiv (per that report) |
| A Kimi **K3.1**-specific report | — | none exists (discrepancy 13) |
| Amazon Bedrock model documentation for Kimi K3.1 | — | not verified; give the model ID in a footnote instead |
| "Hierarchical prompt translation across foundation models" (ICLR 2026 workshop) | S0 §9 | no identifier given in the report; not located |
| ToolScope DOI | PT_N8 | DOI not confirmed (the paper itself is verified and held back) |

### d.2 Verified but held back as optional (12; not in `references.bib`)

These were checked in the same way and can be added without re-checking. Their rows in table (b) are marked *held back*:
- wang2024promptagent, yuan2025easytool, wu2024avatar, choi2025metaspo
- li2026skillsbench, liu2025toolace, liu2026toolscope, qu2021rocketqa
- hanley1982auc, zhang2026ace, hsieh2023tooldoc
- honor2026magicselector

Three more were verified in this pass but are not in the table, and are optional:
- Cheng et al. 2026 (2605.14038, NeurIPS 2026 poster): knowing-doing gap in tool necessity.
- SelectiveNet (PMLR 97:2151–2159).
- Voyager (TMLR).

## (e) Novelty assessment of the five candidate contributions

**Caveat.** This assessment is abstract-level, except where an internal report states a full-text check. Several of the closest works are **December 2026 preprints posted after most of our experiments** (Bodner 2612.23206, Spiegelhalter 2612.05231, Tools Inside-Out 2612.35696). They must be discussed as concurrent work. The search is not exhaustive, so "not found" is not "absent".

### C1. A controlled comparison of optimization at the tool-description, agent-instruction and model-parameter levels on identical items

- **Closest prior work:**
  - `spiegelhalter2026finetuning`: LoRA vs GEPA vs ICL on Qwen3 0.6–4B, 17 narrow tasks; fine-tuning overtakes ICL at about 50 labels; "GEPA … is not competitive".
  - `bodner2026decision`: six optimizers on option and tool descriptions under a shared budget; MetaTool up to +15.6.
  - `soylu2024bettertogether`: PO + fine-tuning beats each alone.
  - `agrawal2026gepa`: GEPA vs GRPO; GEPA wins on average.
  - `ghoshal2026jtpro`: joint agent prompt + tool schemas.
  - `zhao2026prism`: system prompt and harness for tool agents.
  - `zhou2026singlerewrite`: description optimization for skill routing.
  - Also `qu2025draft`, `guo2026tracefree`.
- **What is known:**
  - Each lever has been optimized separately, and tool-side and agent-side levers have been optimized jointly (JTPRO).
  - Prompt optimization (PO) vs fine-tuning has been compared for small Qwen models on generic narrow tasks, including function calling (Spiegelhalter, with GEPA).
  - The two compared papers point in opposite directions: GEPA claims PO beats GRPO; Spiegelhalter finds LoRA dominates at small scale.
- **What remains distinctive:**
  - All three levels are compared on **the same single-decision routing items with NO_CALL**, with SFT, GRPO and hard-negative variants, multi-seed post-training, a calibrated-threshold control and a generic-rewrite control.
  - No verified paper puts tool-description rewriting, agent-prompt optimization and SFT / GRPO side by side on identical routing items.
  - Spiegelhalter is the nearest. It has no tool-description arm, no NO_CALL-specific analysis and no GRPO. Its budgets are not matched either (per S0, abstract-level here).
- **Recommended phrasing:** **"we provide controlled evidence"**. "To our knowledge, no prior study compares all three levels on identical routing items" is acceptable **only** with Spiegelhalter, Bodner and JTPRO cited as the nearest work. Do **not** say "first comparison of prompt optimization and fine-tuning".
- **Also:** our optimizer is not an established PO baseline (MIPROv2 or GEPA as released). State this as a limitation, because Bodner shows optimizer choice moves results by about 5 points.

### C2. A diagnostic framework separating call propensity from tool discrimination

Its parts are forced choice, call-score AUROC, matched call rate and a calibrated-threshold baseline.

- **Closest prior work:**
  - `huang2024metatool`: separate tool-usage-awareness and tool-selection tasks.
  - `ross2025when2call`: the when-to-call decision.
  - `patil2025bfcl`: relevance / irrelevance categories.
  - `sun2026when2tool`: prompt-only abstention "suppresses necessary calls alongside unnecessary ones"; necessity linearly decodable with AUROC 0.89–0.96.
  - `zhao2021calibrate`: prompt effects as a calibratable bias.
  - `chow1970reject`, `geifman2017selective`, `guo2017calibration`: reject option, selective classification, calibration.
- **What is known:**
  - The two-decision decomposition is standard in evaluation.
  - Thresholding a confidence score is textbook selective classification.
  - Abstention prompts acting as propensity shifts has been shown directly (Sun et al.).
- **What remains distinctive:** the *combination*, applied as an attribution tool for optimization gains:
  - re-thresholded base-model controls at **matched call rate**;
  - AUROC of log P(call) / P(NO_CALL);
  - forced choice to isolate discrimination.

  These are used to test whether prompt-optimization **and** post-training gains survive the controls. No verified paper attributes prompt-optimization or post-training gains in tool routing this way.
- **Recommended phrasing:** **"we provide controlled evidence"** / "we adopt and combine established selective-classification diagnostics". Do **not** call the framework novel.

### C3. Evidence on prompt transfer across model sizes, robustness to instructions, and model-specific (self-)prompt optimization

- **Closest prior work:**
  - `sclar2024formatspread`, `voronov2024mindyourformat`: format effects are large and transfer poorly.
  - `chen2023mapo`: prompts must be adapted per model.
  - `wang2026promptbridge`: model drifting.
  - `lesort2026chess`: mixed cross-model transfer over eight targets.
  - `zhang2026sprig`: system prompts transfer across sizes and families.
  - `lu2026docschisel`: effective documentation fields depend on the backbone.
  - `qu2025draft`: tool-documentation transfer.
  - `zhang2024revisitingopro`: small LLMs are weak optimizers.
  - `yang2024opro`: best instructions differ by scorer.
  - `giummarra2026reflective`: validation gains reverse on held-out data.
- **What is known:** cross-model transfer is mixed and model-dependent, and small models are poor self-optimizers.
- **What remains distinctive:**
  - Transfer is tested within **one family (Qwen2.5 1.5B → 7B)** on a routing task with NO_CALL.
  - It is decomposed into propensity vs discrimination.
  - The **7B used as its own optimizer** (S4) is tested against the same controls.
  - This is a narrow, confirmatory addition to a mixed literature.
- **Recommended phrasing:** **"not novel — frame as replication / extension"**, with "we provide controlled evidence for routing" for the propensity decomposition of transfer effects.

### C4. SFT vs GRPO for tool selection, including reward saturation and hard-negative training

- **Closest prior work:**
  - `liang2026toolsinsideout` (21 Dec 2026, concurrent): SFT "substantially improves accuracy, with limited further gains from DPO or GRPO", plus hard-negative look-alike → no-call refusals.
  - `zhang2026tooln1`: binary-reward GRPO for tool calls.
  - `qian2025toolrl`: reward design.
  - `chu2025sftrl`: the SFT vs RL generalization debate.
  - `yu2025dapo`, `xiong2025minimalist`: zero-variance groups and dynamic sampling.
  - `yan2025luffy`: off-policy anchoring.
  - `dai2026toolsearcher`: RL for discriminating similar tools.
  - `karpukhin2020dpr`, `xiong2021ance`: hard negatives in retrieval.
- **What is known:**
  - SFT ≥ RL for direct function calling has just been reported (Tools Inside-Out).
  - Hard-negative refusal data is published.
  - Reward saturation is the motivation behind DAPO-style dynamic sampling.
  - Label anchoring is LUFFY-like.
- **What remains distinctive:**
  - Multi-seed, **matched-compute** SFT vs GRPO vs SFT→GRPO for a 1.5B single-decision router.
  - An explicit reward-saturation diagnosis.
  - The demonstration that hard-negative SFT / GRPO gains are **call-propensity shifts, not forced-choice discrimination gains**, under calibration controls. Tools Inside-Out has no matched-call-rate or forced-choice analysis (per N8, body-level).
- **Recommended phrasing:** **"we provide controlled evidence"**, framed as consistent with and extending concurrent work. **Do not** claim "first to show SFT beats RL for tool calling", and **do not** claim the difficulty-aware GRPO variants as new methods: they are DAPO / LUFFY components.

### C5. Conclusions depend on NO_CALL construction and evaluation distribution

- **Closest prior work:**
  - `ross2025when2call`: training-data share and the type of no-call data matter.
  - `lin2025hammer`: an irrelevance-data trade-off (per N7-C / S2, body-level).
  - `liang2026toolsinsideout`: look-alike negatives.
  - `mizrahi2024multiprompt`: evaluation-design sensitivity in general.
  - `kate2025longfunceval`, `gan2025ragmcp`: catalogue size changes conclusions.
  - `sun2026when2tool`.
- **What is known:** that NO_CALL data composition affects the call / abstain trade-off is established on the training side.
- **What remains distinctive:**
  - Showing that **the ranking of optimization methods** changes with how NO_CALL items are built (dataset-native irrelevance vs checked gold-removal vs near-duplicate negatives) and with the evaluation set (UTRB-v1 vs Confirm2).
  - This was not found as such. It is closer to an evaluation-methodology caution than a new phenomenon.
- **Recommended phrasing:** **"to our knowledge"**, hedged ("we observe that method rankings depend on …"), and tied to our specific benchmarks. Do not generalize beyond them without Confirm3.

### Recent (2025–2026) works that substantially overlap and must be discussed

| Work | Overlaps with |
|---|---|
| `spiegelhalter2026finetuning` | C1 |
| `bodner2026decision` | C1, S1 arm |
| `liang2026toolsinsideout` | C4, C5 |
| `sun2026when2tool` | C2 |
| `ghoshal2026jtpro` | C1 |
| `zhao2026prism` | C1, S2 |
| `zhou2026singlerewrite` | S1 |
| `yang2026skillopt` | S2 gated loop |
| `giummarra2026reflective` | S2 / S4 validation reversal |
| `lesort2026chess` | C3 |
| `dai2026toolsearcher` | C4 |
