# ACL Tier 3 (ACL-6): literature and novelty update

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Method:**
- primary sources were re-verified on 2026-12-29 (arXiv API or abstract pages, Crossref, PyPI/GitHub, the official ARR, ACL 2027 and EMNLP 2027 pages);
- this extends `ACL0_literature_and_novelty_audit.md` and `S2_agent_prompt_literature_review.md`;
- the full source table, with a verification status per item, is in the annex.

## 1. Verdict

1. **Separating the decision criterion from discrimination is not a contribution.**
   - It is signal detection theory (Green & Swets 1966).
   - In 2026 it was applied to LLM abstention and refusal:
     - Cacioli 2603.14893;
     - AgentAbstain 2607.10059, with per-model d′ and c;
     - Gupta 2611.11074: system prompts move the refusal criterion more than discriminability;
     - Gondil 2604.00228.
   - Separating "whether to call" from "which tool" is standard: MetaTool, BFCL relevance/irrelevance, When2Call, PRISMS 2608.00218.
   - The manuscript must present the decomposition as an application of SDT, with these citations.
2. **Prevalence reweighting and threshold re-adjustment are not contributions.**
   - Prior-shift correction is classic: Saerens et al. 2002; BBSE, Lipton et al. 2018; Garg et al. 2020.
   - Brabec et al. 2020 show that metric values and classifier rankings change with the imbalance rate.
   - A ranking reversal under prevalence shift is therefore *predicted*. Only its size and sign for specific tool-routing interventions are empirical.
   - A prior-adjusted threshold is included as a (descriptive) baseline.
3. **"Aggregate scores hide failures" is not new.**
   - ToolFailBench 2607.04686 states it outright.
   - SABEval 2604.11322 (ACL 2026) shows that the construction of NO_CALL items drives call errors.
4. **What remains differentiated is empirical, not conceptual.**
   - **(a) Controlled attribution on matched items:** a corrected, model-specific GEPA, standard SFT, hard-negative SFT and threshold calibration, scored on separate axes (forced-choice tool accuracy, call-score AUROC, call rate) on the same items and held-out data.
     - Prior SDT work compares models or prompts, not weight-side against input-side interventions.
     - Gupta 2611.11074 makes "prompt optimization mainly moves the criterion" an *expected* result. A null GEPA effect on discrimination would be confirmatory, not surprising.
   - **(b) The hard-negative missed-call regression in a generative router.**
     - No paper found reports this in a generative router.
     - The nearest precedents:
       - Hammer 2410.04587: a selection-vs-irrelevance trade-off with the share of irrelevance data;
       - When2Call: SFT made a 4B model over-conservative;
       - retrieval false-negative work (RocketQA, SimANS, Thakur 2505.16967), which suggests a mechanism: hard negatives that are near-positives teach the model to reject valid calls.
   - **(c) Distribution-dependent attribution:** whether the *sign* of an intervention's joint effect flips with prevalence and with how the negatives are constructed, while discrimination rankings stay put.
5. **Contrary evidence that must be addressed:**
   - input-side gains: PA-Tool 2510.07248 (ACL 2026), Trace-Free+ 2602.20426, JTPRO 2604.19821 (Findings of ACL 2026);
   - RL at or above SFT: ToolRL 2504.13958, Tool-N1 2505.00024.
   - Tier 3 keeps tool descriptions frozen, so description-rewriting methods (PA-Tool, JTPRO, Trace-Free+) are out of scope by design, not refuted.

**Net:** a credible controlled attribution study. For ACL Main, the novelty risk remains moderate to high. The claim has to rest on the measured weight-side vs input-side contrast and the hard-negative missed-call finding, not on the framing.

## 2. ACL / ARR facts relevant to planning (verified 2026-12-29)

- **Length:** long papers 8 pages, short 4, plus 1 page at camera-ready.
- **Uncounted sections:**
  - Limitations: required, uncounted, no new results; missing it means desk rejection;
  - Ethics: optional, uncounted;
  - appendices: uncounted, and reviewers need not read them.
- **Anonymity:** double-blind, with no anonymity period, so preprints are allowed.
- **Responsible NLP checklist (mandatory):**
  - total compute including non-final runs (C1);
  - no tuning on held-out data (C2);
  - error bars (C3);
  - split sizes (B6);
  - AI-assistant disclosure (E1).
- **Cycles:**
  - The January 2027 ARR cycle (submit **4 Jan 2027**, commit to ACL 2027 by 15 Mar) is the only announced route to ACL 2027, and it is six days away.
  - The EMNLP 2027 site lists an ARR deadline of **5 Apr 2027**, not yet on the ARR dates page.
  - NAACL 2027 (October 2026 cycle) is closed.
- **Template:** the manuscript is Typst and must be ported to the unmodified ACL LaTeX style.

## Annex: full source table and notes (as retrieved; verification status per item)

### ACL-6 literature, novelty and ARR check (retrieved 2026-12-29)

This note extends `reports/ACL0_literature_and_novelty_audit.md`, `reports/ACL0_literature_tables.md` and `reports/S2_agent_prompt_literature_review.md`. Facts those reports already verified were not re-derived. Their arXiv IDs were re-checked in batch against the arXiv export API on 2026-12-29.

**Status legend:**
- **VERIFIED**: a primary page was fetched in this session (arXiv API record or abstract, arXiv HTML full text, Crossref DOI record, official GitHub/PyPI, or the official conference/ARR page).
- **VERIFIED (prior)**: the finding was verified in ACL0/S2, and only the metadata was re-checked today.
- **VENUE: search-only**: the official proceedings URL appeared in search results but was not opened.
- **UNVERIFIED**: not checked.

Summaries are at abstract level unless marked "full text". Read every paper in full before citing it.

---

## 1. Sources

### 1.1 GEPA and the official `gepa` package

| Item | ID / venue | First author, year | Key fact for us | Status | URL |
|---|---|---|---|---|---|
| GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning | arXiv 2507.19457 (v2); comment says "Accepted to ICLR 2026 (Oral)" | Agrawal, 2025 | Reflective, Pareto-based prompt evolution. Beats GRPO on six non-tool tasks with far fewer rollouts. In PRISM (2609.05736) it was the weakest prompt-only optimizer on BFCL (+2.0 pp) (S2). | VERIFIED (arXiv API); ICLR Oral per arXiv comment only | https://arxiv.org/abs/2507.19457 |
| `gepa` PyPI package | latest **0.1.4**, uploaded 2026-07-15; GitHub release v0.1.4 published 2026-07-15; `main` head commit 787d1519 dated 2026-12-28 | gepa-ai | Version facts as listed. | VERIFIED (PyPI JSON, GitHub API) | https://pypi.org/project/gepa/ ; https://github.com/gepa-ai/gepa |
| Default reflection prompt (`InstructionProposalSignature.default_prompt_template`, `src/gepa/strategies/instruction_proposal.py` on `main`) | — | — | Shows the reflection LM the current instruction and "examples of different task inputs … along with the assistant's response … and some feedback". It then asks the LM to (a) "infer detailed task description", (b) "Identify all niche and domain specific factual information about the task and include it in the instruction", (c) include any "generalizable strategy", and (d) return the new instruction "within ``` blocks". Placeholders are `<curr_param>` and `<side_info>`. A custom template must contain both, or validation fails. **Implication:** by default the prompt pushes toward domain-fact accumulation. It does not target the call/no-call criterion or confusable-tool discrimination, so a tool-routing study should supply its own template or feedback and report it. | VERIFIED (raw source fetched) | https://github.com/gepa-ai/gepa/blob/main/src/gepa/strategies/instruction_proposal.py |

### 1.2 Tool-selection prompt and description optimization

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| JTPRO: Joint Tool-Prompt Reflective Optimization | 2604.19821; journal_ref "Findings of ACL 2026" | Ghoshal, 2026 | Rollout-driven reflection co-optimizes global instructions and per-tool schema/argument descriptions. Metrics are TSA, slot-filling accuracy and overall success rate (OSR), and it "consistently outperforms strong baselines" (ACL0: beats GEPA by 5–20 % relative). This is the strongest prompt-side baseline relevant to us. | VERIFIED | https://arxiv.org/abs/2604.19821 |
| Talk Less, Call Right | 2509.00482; EMNLP 2025 Wordplay Workshop (Spotlight) | Ruangtanusak, 2025 | Role-play agent (CPDC 2025). Hand-written rule-based role prompting (0.571) beat APO and the zero-shot baseline (0.519) on reducing unnecessary or nonexistent calls. Workshop paper with a narrow scope. | VERIFIED | https://arxiv.org/abs/2509.00482 |
| When2Tool: LLM Agents Already Know When to Call Tools | 2605.09252 (v4); "Accepted to NeurIPS 2026" | Sun, 2026 | Prompt-only modes suppress necessary calls along with unnecessary ones. Necessity is linearly decodable (AUROC 0.89–0.96). | VERIFIED (prior); metadata re-checked | https://arxiv.org/abs/2605.09252 |
| Trace-Free+: Learning to Rewrite Tool Descriptions | 2602.20426; preprint | Guo, 2026 | Curriculum-trained description rewriter that generalizes to unseen tools and stays robust as candidate counts grow. Contrary input-side evidence. | VERIFIED | https://arxiv.org/abs/2602.20426 |
| PA-Tool: Don't Adapt SLMs for Tools; Adapt Tool Schemas | 2510.07248; "Accepted at ACL 2026 (Main)" | Lee, 2025 | Training-free schema renaming gives up to +17 % on MetaTool/RoTBench for small models (ACL0). Contrary input-side evidence. | VERIFIED | https://arxiv.org/abs/2510.07248 |
| A Single Rewrite Suffices | 2606.30775 | Zhou, 2026 | One description rewrite captures most of the gain; overlapping scopes cannot be fixed by text. | VERIFIED (prior) | https://arxiv.org/abs/2606.30775 |
| DRAFT | 2410.08197; ICLR 2025 Oral | Qu, 2024 | Iterative documentation refinement from self-exploration. | VERIFIED (metadata) | https://arxiv.org/abs/2410.08197 |

### 1.3 RL and tool-learning baselines

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| ToolRL: Reward is All Tool Learning Needs | 2504.13958; NeurIPS 2025 main track | Qian, 2025 | Reward-design study for GRPO tool use: +17 % over base models and +15 % over SFT models. | VERIFIED (abstract); VENUE: search-only (NeurIPS proceedings page) | https://arxiv.org/abs/2504.13958 ; https://papers.neurips.cc/paper_files/paper/2025/hash/97c5b2707228e7e3fb67e4ecc2e0e607-Abstract-Conference.html |
| Nemotron-Research-Tool-N1 | 2505.00024; ICLR 2026 | Zhang (Shaokun), 2025 | Binary format-plus-correctness rule reward. Tool-N1-7B/14B beat GPT-4o on BFCL and API-Bank. SFT-then-RL "does not necessarily outperform pure RL". | VERIFIED (abstract); VENUE: search-only (ICLR proceedings page) | https://arxiv.org/abs/2505.00024 ; https://proceedings.iclr.cc/paper_files/paper/2026/hash/93b3d975f9a2448964a906199db98a9d-Abstract-Conference.html |
| Hammer | 2410.04587; ICLR 2025 (in proceedings per search) | Lin, 2024 | Inverse relation between function-selection accuracy and irrelevance detection as the share of irrelevance data varies. **This is the closest training-side precedent for our hard-negative trade-off.** | VERIFIED (prior); venue search-only | https://arxiv.org/abs/2410.04587 |

### 1.4 Abstention and when to call

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| Know Your Limits: A Survey of Abstention in LLMs | 2407.18418; **TACL vol. 13 (2025), pp. 529–556**, DOI 10.1162/tacl_a_00754 (the arXiv comment says "TACL 2024") | Wen, 2024/2025 | Abstention framework (query, model, human values) and metrics. **Cite as TACL 2025.** | VERIFIED (arXiv); VENUE: search-only (Anthology 2025.tacl-1.26) | https://aclanthology.org/2025.tacl-1.26 |
| AbstentionBench | 2506.09038 | Kirichenko, 2025 | 20 datasets and 20 LLMs. Reasoning fine-tuning degrades abstention by 24 % on average. A crafted system prompt "can boost abstention" but does not fix uncertainty reasoning. Venue not checked. | VERIFIED (abstract) | https://arxiv.org/abs/2506.09038 |
| When2Call | 2504.18851; NAACL 2025 | Ross, 2025 | Call / follow-up / cannot-answer. Preference optimization (RPO) beats SFT, and SFT made a 4B model over-conservative (S2, full text). | VERIFIED (prior) | https://arxiv.org/abs/2504.18851 |
| BFCL | ICML 2025, PMLR 267 | Patil, 2025 | Separate relevance and irrelevance categories; the overall score is an unweighted mean. | VERIFIED (prior) | https://proceedings.mlr.press/v267/patil25a.html |
| MetaTool | 2310.03128 (v6) | Huang, 2023 | Splits tool-usage awareness (whether) from tool selection (which), including a "similar choices" subtask. ICLR 2024 venue still not confirmed on a primary page. | VERIFIED (metadata); venue UNVERIFIED | https://arxiv.org/abs/2310.03128 |
| AgentAbstain | 2607.10059 (v2) | Liu (Xun), 2026 | **Full text, App. G.5:** SDT with should-abstain as signal gives per-model d′ = z(H) − z(FA) and c with bootstrap CIs. d′ ranges 0.99–2.06; d′ and c "move independently" (e.g. GPT-5.5 and Opus 4.7: d′ 1.78/1.73 at c 0.47/0.01). App. G.7 tests "restraint prompting" (system-prompt clauses). Covers call/abstain only, with no which-tool axis and no SFT. | VERIFIED (HTML full text) | https://arxiv.org/html/2607.10059v2 |
| Do LLMs Know Tool Irrelevance? (SABEval) | 2604.11322; "Accepted to ACL 2026 (Main)" | Liu (Yilong), 2026 | "Structural alignment bias": models invoke irrelevant tools whenever query attributes fit the tool's parameters. Errors reach 41.9–90.4 % under alignment. Shows the composition of NO_CALL items drives the call/no-call error, consistent with our distribution-dependence finding. | VERIFIED (abstract) | https://arxiv.org/abs/2604.11322 |
| To Call or Not to Call: Over-Calling Bias | 2605.18882 | Shi (Wei), 2026 | Intrinsic call offset on When2Call, corrected by steering. | VERIFIED (prior) | https://arxiv.org/abs/2605.18882 |
| Tunable Tool-Call Rates via Steering | 2608.25198 | Chen (Yuqi), 2026 | One direction sets the call rate from about 0 to over 90 % without favouring a specific tool. | VERIFIED (prior) | https://arxiv.org/abs/2608.25198 |
| PRISMS: A Few Neurons Reveal When LLMs Misuse Tools | 2608.00218 | Ke, 2026 | Explicit over-calling / missing / validity failure split across Qwen3, Llama and Gemma. Over-calling and missing are detectable pre-generation (ROC-AUC 0.90–1.00). | VERIFIED (abstract) | https://arxiv.org/abs/2608.00218 |
| How Do Agentic LLMs Decide to Call Tools? | 2610.09624; NeurIPS 2026 poster | Gong, 2026 | The call decision is a first-token decision mediated by a single causal vector. | VERIFIED (abstract) | https://arxiv.org/abs/2610.09624 |
| ToolFailBench | 2607.04686; workshop | Soni, 2026 | "Aggregate benchmark scores often hide where tool use fails". Tool-Skip / Unnecessary-Tool-Use labels; models with similar aggregates fail differently. **This directly pre-empts a naive "hidden regressions" novelty claim.** | VERIFIED (abstract) | https://arxiv.org/abs/2607.04686 |
| From Text to Voice | 2605.15104; TMLR | Laskar, 2026 | Mutually exclusive decision / tool-selection / argument-value / argument-schema error categories on Confetti and When2Call (category detail from search snippet). | VERIFIED (abstract); category detail UNVERIFIED | https://arxiv.org/abs/2605.15104 |
| To Call or Not to Call: framework | 2605.00737 | Wu (Qinyuan), 2026 | Counterfactual forced-tool / no-tool comparison of call benefit. | VERIFIED (metadata) | https://arxiv.org/abs/2605.00737 |
| SMART; Relign; ToolBeHonest; MeCo | 2502.11435 (ACL Findings 2025); 2412.04141; 2406.20015; 2502.12961 (ACL 2025) | Qian; Xu; Zhang; Li | Overuse, tool-hallucination and when-to-use triggers. | VERIFIED (metadata) | arXiv abs pages |

### 1.5 Signal detection theory and calibration vs discrimination

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| Signal Detection Theory and Psychophysics | Wiley, New York, 1966, 467 pp. | Green & Swets, 1966 | The classic sensitivity / criterion separation. | VERIFIED (bibliographic, via Crossref records of contemporaneous reviews, e.g. Science 156:632, 1967, DOI 10.1126/science.156.3775.632) | https://doi.org/10.1126/science.156.3775.632 |
| LLMs as Signal Detectors | 2603.14893 (pre-registered) | Cacioli, 2026 | Full parametric SDT for LLM factual QA. ECE-type metrics conflate sensitivity and bias. Temperature moves **both** AUC and criterion. | VERIFIED (abstract) | https://arxiv.org/abs/2603.14893 |
| Metacognitive efficiency with SDT | 2603.25112 (v3) | Cacioli, 2026 | Type-2 SDT (meta-d′) for LLMs. | VERIFIED (metadata) | https://arxiv.org/abs/2603.25112 |
| **System Prompts Affect Response Bias More Than Discriminability in LLM Safety** | 2611.11074 (8 Nov 2026) | Gupta, 2026 | 13 models, 8 prompt families × 3 clarity levels, items held fixed. "System prompts primarily shift the willingness to refuse, with smaller and less consistent effects on discriminability." **This is the closest precedent for "prompts move the criterion, not sensitivity"** (refusal, not tool routing). | VERIFIED (abstract) | https://arxiv.org/abs/2611.11074 |
| Do LMs Know When They'll Refuse? | 2604.00228 | Gondil, 2026 | SDT (d′ 2.4–3.5) for refusal introspection. | VERIFIED (abstract) | https://arxiv.org/abs/2604.00228 |
| Calibrate Before Use | 2102.09690 (ICML 2021) | Zhao, 2021 | Content-free calibration of label bias in ICL. | VERIFIED (prior) | https://arxiv.org/abs/2102.09690 |
| Guo et al. 2017, calibration | 1706.04599 (ICML 2017) | Guo, 2017 | Temperature scaling. | VERIFIED (prior) | https://arxiv.org/abs/1706.04599 |

### 1.6 Prior (label) shift, thresholds and prevalence-dependent metrics

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| Adjusting the Outputs of a Classifier to New a Priori Probabilities: A Simple Procedure | Neural Computation 14(1):21–41, 2002; DOI 10.1162/089976602753284446 | Saerens, 2002 | EM re-estimation of new class priors and Bayes re-weighting of posteriors. The principled answer to "fixed thresholds do not transfer under prevalence shift". | VERIFIED (Crossref) | https://doi.org/10.1162/089976602753284446 |
| Detecting and Correcting for Label Shift with Black Box Predictors (BBSE) | 1802.03916; ICML 2018 | Lipton, 2018 | Under p(y) shift with fixed p(x|y), estimates the test priors from the confusion matrix even with uncalibrated predictors, and corrects the classifier. | VERIFIED | https://arxiv.org/abs/1802.03916 |
| A Unified View of Label Shift Estimation | 2003.07554; NeurIPS 2020 | Garg, 2020 | Unifies BBSE and MLLS. MLLS consistency requires calibration, and its error decomposes into miscalibration plus estimation error. | VERIFIED | https://arxiv.org/abs/2003.07554 |
| Thresholding Classifiers to Maximize F1 | 1402.1892 | Lipton, 2014 | The optimal threshold depends on the metric and the base rate (F1-optimal threshold = F1/2 for calibrated scores). | VERIFIED (metadata) | https://arxiv.org/abs/1402.1892 |
| On Model Evaluation under Non-constant Class Imbalance | 2001.05571; ICCS 2020 | Brabec, 2020 | Metric values **and classifier rankings** change with the imbalance rate; evaluation should be reported across prevalences. **Direct precedent for our prevalence-shift reversals.** | VERIFIED (abstract) | https://arxiv.org/abs/2001.05571 |
| Saito & Rehmsmeier 2015 (PR vs ROC under imbalance, PLOS ONE) | — | — | Not checked this session. | UNVERIFIED | — |

### 1.7 Hard negatives

| Item | ID / venue | First author, year | Key finding | Status | URL |
|---|---|---|---|---|---|
| DPR | 2004.04906; EMNLP 2020 | Karpukhin, 2020 | BM25 hard negatives for dense retrieval. | VERIFIED | https://arxiv.org/abs/2004.04906 |
| Contrastive Learning with Hard Negative Samples | 2010.04592; ICLR 2021 | Robinson, 2020 | Controllable-hardness negative sampling; improves downstream performance. | VERIFIED | https://arxiv.org/abs/2010.04592 |
| ANCE | 2007.00808 (ICLR 2021 per bib; not seen on a primary page) | Xiong, 2020 | ANN-mined hard negatives. | VERIFIED (metadata); venue UNVERIFIED | https://arxiv.org/abs/2007.00808 |
| RocketQA | 2010.08191; NAACL 2021 | Qu (Yingqi), 2020 | "Denoised hard negatives", needed because of unlabeled positives (false negatives) among mined hard negatives. | VERIFIED | https://arxiv.org/abs/2010.08191 |
| SimANS | 2210.11773; EMNLP 2022 | Zhou (Kun), 2022 | Samples "ambiguous" rather than hardest negatives, since the hardest are often false negatives. | VERIFIED (metadata) | https://arxiv.org/abs/2210.11773 |
| Hard Negatives, Hard Lessons | 2505.16967; EMNLP 2025 Findings | Thakur, 2025 | False hard negatives in BGE training data. Relabeling them as positives improves E5/Qwen2.5 retrievers. | VERIFIED | https://arxiv.org/abs/2505.16967 |
| ToolRet; COLT; Re-Invoke | 2503.01763 (ACL 2025); 2405.16089 (CIKM 2024); 2408.01875 (EMNLP Findings 2024) | Shi; Qu (Changle); Chen (Yanfei) | Tool retrieval benchmark and training; whether ToolRet's recipe uses hard negatives was not checked. | VERIFIED (metadata) | arXiv abs pages |
| Hard-negative SFT increasing missed calls in a **generative tool router** | — | — | **No paper found.** The nearest are Hammer (selection vs irrelevance trade-off), When2Call (SFT over-conservative at 4B) and retrieval false-negative work (RocketQA, SimANS, Thakur). | search negative (2 searches, not exhaustive) | — |

---

## 2. Novelty assessment

**Separating the decision criterion from discrimination is not novel.**
- It is signal detection theory (Green & Swets 1966).
- It has been applied to LLMs repeatedly in 2026:
  - Cacioli 2603.14893 (factual QA);
  - AgentAbstain 2607.10059 (per-model d′ and c for agent act/abstain, full text verified);
  - Gupta 2611.11074 (system prompts shift the refusal criterion more than discriminability);
  - Gondil 2604.00228 (refusal introspection).
- "Prompts move the call rate indiscriminately" is already stated in three places:
  - When2Tool (2605.09252) and Tunable Tool-Call Rates (2608.25198);
  - AgentAbstain G.7 (restraint prompting);
  - Gupta 2611.11074, the closest general statement, for refusal.
- Separating "whether to call" from "which tool" is standard:
  - MetaTool (awareness vs selection) and BFCL (relevance/irrelevance vs simple/multiple);
  - When2Call;
  - PRISMS (over-calling / missing / validity);
  - "From Text to Voice" (decision vs tool-selection errors).
- The paper must present its decomposition as an application of SDT and cite these. Claiming the concept as a contribution would be rejected.

**What remains plausibly differentiated** (no exact precedent found; this is weaker than novelty):
1. **Controlled attribution across intervention classes on matched items.**
   - The design: prompt optimization (GEPA/JTPRO-style), standard SFT, hard-negative SFT and threshold calibration, compared on the same K-way + NO_CALL items, with forced-choice discrimination, call-score AUROC and the criterion/call rate reported separately.
   - Prior SDT work compares models (AgentAbstain) or prompts (Gupta), not weight-side against input-side interventions. Prior head-to-heads (Spiegelhalter 2612.05231, BetterTogether, JTPRO vs GEPA) do not decompose the effects.
   - This is the defensible core. It is an empirical measurement contribution, not a conceptual one.
   - Gupta 2611.11074 makes "prompt optimization moves the criterion" an expected result, so a null GEPA result is confirmatory rather than surprising. The new part must be the weight-side contrast: SFT moves sensitivity, and hard-negative SFT moves the criterion toward NO_CALL externally.
2. **Distribution-dependent attribution (prevalence and tool shift).**
   - The statistics are old. Metric values and rankings depend on prevalence (Brabec 2001.05571), and fixed thresholds must be re-adjusted under prior shift (Saerens 2002; BBSE, Lipton 2018; Garg 2020). Our finding that "fixed thresholds transfer badly under prevalence shift" is **predicted** by this literature and must be framed that way.
   - What is less covered: showing that the **sign** of an intervention's joint-accuracy effect flips with prevalence and NO_CALL construction while the AUROC/discrimination ranking does not, for tool routing.
   - SABEval (2604.11322) already shows that the NO_CALL construction (structural alignment) drives call errors. Cite it. The paper should also test a Saerens/BBSE-style prior-adjusted threshold as a baseline, because a reviewer will ask why a principled prior-shift correction was not used.
3. **Hidden missed-call regressions concealed by joint accuracy.**
   - That aggregate scores hide failure modes is stated outright by ToolFailBench (2607.04686) and implicit in BFCL's unweighted average.
   - The specific finding is narrower and closer to new: **hard-negative SFT increases missed calls on external tool-required requests while joint accuracy is flat or up.** It has partial precedents:
     - Hammer (selection vs irrelevance trade-off with the irrelevance-data share);
     - When2Call (SFT made a 4B model over-conservative);
     - retrieval false-negative work (RocketQA, SimANS, Thakur 2505.16967), which gives a plausible mechanism: hard negatives that are near-positives teach rejection of valid calls.
   - No generative-router study reporting this was found. Present it as an empirical caution with those citations, not as a discovery that aggregates mislead.

**Contrary evidence to address:**
- PA-Tool (ACL 2026), Trace-Free+ and JTPRO (Findings ACL 2026) all report input-side gains on tool selection.
- ToolRL (NeurIPS 2025) and Tool-N1 (ICLR 2026) report RL ≥ SFT.

**Net:** credible as a careful controlled attribution study for Findings or Main. Novelty risk stays moderate-to-high for Main, and the conceptual framing carries no novelty.

---

## 3. ARR / ACL 2027 requirements (retrieved 2026-12-29)

| Item | Fact | Status | Source |
|---|---|---|---|
| Long / short papers | Long: "up to eight (8) pages of content"; short: "up to four (4) pages"; "a short paper is not a shortened long paper". Camera-ready gets +1 page (9 / 5). | VERIFIED | https://aclrollingreview.org/cfp ; https://2027.aclweb.org/calls/main/ |
| References | Unlimited pages. | VERIFIED | ARR CFP |
| Limitations | Required, in a section titled "Limitations" at the end, before the references. It does not count toward the limit and "should not introduce new methods, analysis, or results". Missing it means desk rejection. | VERIFIED | ARR CFP |
| Ethics | Optional but encouraged, titled "Ethical considerations". Not counted if placed at the end. | VERIFIED | ARR CFP |
| Appendices | After the references, not counted, double-column. Reviewers "are not required to consider" them, and putting key material there "could be viewed as an attempt to circumvent" the limit. | VERIFIED | ARR CFP |
| Anonymity | No author names or affiliations; double-blind. | VERIFIED | ARR CFP; ACL 2027 CFP |
| Preprints | "There is no anonymity period" (since 15 Feb 2024). An optional binding no-preprint commitment runs until meta-reviews are released and is incentivised by anonymous-paper awards. | VERIFIED | ARR CFP |
| Responsible NLP checklist | Mandatory, sections A–E. **C1** requires the total compute budget including all experiments, not just final runs. **C2:** "hyperparameters should not be tuned on the evaluation (held-out) dataset". **C3** requires error bars and single-run vs mean. **B6** requires train/val/test sizes. **E1** requires AI-assistant disclosure. Incorrect or incomplete checklists can be desk-rejected. | VERIFIED | https://aclrollingreview.org/responsibleNLPresearch/ |
| Generative AI | Not an author. Use must be disclosed in the checklist, with details in the Acknowledgements. Prompt injections aimed at machine readers may be desk-rejected. | VERIFIED | ARR CFP |
| Template | Official ACL style, unmodified; non-conforming papers are rejected without review. The current manuscript is Typst, so it must be ported to the ACL LaTeX style (see ACL0). | VERIFIED | ARR CFP |
| Next ARR cycle | **January 2027:** submit 4 Jan 2027 (AoE); reviews 6 Feb; author response 14–18 Feb; meta-reviews 9 Mar; commitment to **ACL 2027** by 15 Mar 2027. | VERIFIED | https://aclrollingreview.org/dates |
| ACL 2027 | Kyoto, Japan, 17–22 Aug 2027 (main conference 20–22 Aug). Notification 7 May; camera-ready 21 May. Findings considered automatically. Other rules: OpenReview profiles with affiliation history; caps of 20 submissions per author and 5 as first author; no dual submission; in-person presentation. | VERIFIED | https://2027.aclweb.org/ ; https://2027.aclweb.org/calls/main/ |
| Cycles after January 2027 | **Not on the ARR dates page.** However, the EMNLP 2027 site (launched 19 Dec 2026) lists an **ARR submission deadline of 5 Apr 2027**. EMNLP 2027 is at Barceló Maya Riviera, 2–7 Nov 2027; its commitment and other dates are TBA. | VERIFIED (EMNLP site); not yet on the ARR page | https://2027.emnlp.org/ |
| NAACL 2027 | San Francisco, 1–5 Jun 2027, fed by the October 2026 cycle (commitment 23 Dec 2026, **closed**). | VERIFIED | https://2027.naacl.org/ ; ARR dates |
| ACL 2027 preprint ban | A one-month pre-submission ban claimed in earlier search snippets is **not** on the official pages (ACL0 finding; today's CFP fetch also shows none). | VERIFIED absent | ARR CFP; ACL 2027 CFP |

**As of 2026-12-29, the January 2027 cycle (4 Jan, six days away) is the only announced ARR route to ACL 2027.** The next announced ARR deadline is 5 Apr 2027, for EMNLP 2027.
