# Paper 1 ACL extension — ACL-0: literature and novelty audit

**Decision:** D-106 (ACL extension phase). **Date:** 2026-12-28. **Status:** done (CPU only; web sources).

**Inputs:**
- manuscript v1.2: `paper1-post-training/manuscript/v1.2_2026-12-28/`;
- the claim record: [F3](F3_claim_robustness_analysis.md), [F4 matrix](F4_final_evidence_matrix.md), [final decision](PAPER1_FINAL_RESEARCH_DECISION.md);
- the earlier novelty reviews: [PT_N7C](PT_N7C_literature_novelty_review.md), [PT_N9A](PT_N9A_literature_novelty_review.md), [S0](S0_research_decision.md).

**Annex:** [ACL0_literature_tables.md](ACL0_literature_tables.md). It holds about 100 annotated, ID-checked primary sources in seven areas, the ACL / ARR requirements with quotations, and the model-candidate table.

**Limits of this audit:**
- **Abstracts only.** Papers were read at abstract level, and a few only through search snippets (marked in the annex).
- **Before citing:** every paper used in a manuscript must be read in full.
- **Novelty:** no claim of novelty below rests only on "this exact combination has not been published".

---

## 1. Venue facts (official sources, verified 2026-12-28)

| Item | Fact | Source |
|---|---|---|
| ACL 2027 | Kyoto, Japan; main conference 20–22 Aug 2027 | 2027.aclweb.org |
| ARR submission for ACL 2027 | **4 Jan 2027** (AoE), 7 days from the audit date | 2027.aclweb.org/calls/main, aclrollingreview.org/dates |
| Commitment to ACL 2027 | 15 Mar 2027; notification 7 May; camera-ready 21 May | same |
| Later ARR cycles | none posted yet (the cycles feeding EMNLP 2027 are not announced) | aclrollingreview.org/dates |
| Long paper | 8 pages of content (9 at camera-ready); unlimited references and appendices; appendices double-column; reviewers need not read appendices | ARR CFP, ACLPUB |
| Limitations | a section titled "Limitations" is required, does not count toward the limit, and may not add new results; missing it means desk rejection | ARR CFP, ACLPUB |
| Anonymity | double-blind; "there is no anonymity period"; supplementary material fully anonymised | ARR CFP / authors page |
| Template | official ACL LaTeX style, unmodified. **Typst is not accepted** as an official template. | ARR CFP, acl-style-files |
| Responsible NLP checklist | mandatory. It requires total compute including non-final runs, no tuning on held-out data, error bars, per-split sizes and disclosure of AI-assistant use. | aclrollingreview.org/responsibleNLPresearch |
| Findings | papers not taken for the main conference are considered automatically | ACL 2027 CFP |

**Consequences for Paper 1:**
1. **The manuscript must be ported to the official ACL LaTeX template.** The current manuscript is Typst (v1.2), and this workstation has no LaTeX toolchain (D-105 blocker). This is a hard requirement for any ACL submission.
2. **The 8-page limit forces a rewrite, not a trim.** The v1.2 main text runs to 33 pages, and anything reviewers must see has to be in the main paper.
3. **The January 2027 cycle is one week away.** The cross-family and unseen-family experiments registered in ACL-1 cannot run before it unless the GPU node is repaired at once (ACL-2). This is a scheduling decision for the owner (see [ACL4_research_decision.md](ACL4_research_decision.md)); no venue is selected here.

## 2. The closest prior work

| Line of work | Closest papers (annex §A) | What they already establish | What they do not do |
|---|---|---|---|
| Whether to call vs which tool | MetaTool (awareness vs selection), BFCL relevance / irrelevance, When2Call, RelyToolBench, ToolBeHonest | measuring the two sides separately is **standard** | no intervention comparison on both axes |
| Sensitivity vs criterion (signal detection) | LLMs as signal detectors (2603.14893); AgentAbstain (2607.10059, d′ and c per model; snippet only) | the SDT framing is already applied to LLM abstention in 2026 | no which-tool component, no training-vs-prompting comparison |
| Prompts move the call rate, not the choice | When2Tool (2605.09252: "Prompt-only suppresses necessary calls alongside unnecessary ones"); Tunable Tool-Call Rates (2608.25198); Over-Calling Bias (2605.18882) | the call / no-call axis is a separate knob that prompting moves indiscriminately | which-tool discrimination is not measured; the alternatives studied are probes and steering, not SFT |
| Description edits change selection share | Faghih et al. (EMNLP 2025), BiasBusters (ICLR 2026), ToolTweak, attractive-metadata attacks | descriptions shift *which* tool is chosen among near-equivalents | framed as bias or attack; no accuracy-vs-discrimination split |
| Input-side methods that do improve selection | PA-Tool (ACL 2026: up to +17 % from schema renaming), Trace-Free+ (learned description rewriting), JTPRO (ACL Findings 2026: joint instruction + description optimization, beats GEPA by 5–20 % relative), "From Docs to Descriptions" | **contrary evidence**: input-side changes can raise selection accuracy | settings differ (renaming, learned rewriters, multi-step tasks); none scores forced-choice discrimination separately from propensity |
| Fine-tuning vs prompt optimization | Spiegelhalter et al. 2026 (2612.05231: LoRA overtakes; GEPA "not competitive" on 17 narrow tasks, Qwen3 0.6–4B); BetterTogether (EMNLP 2024); TinyAgent | PEFT ≥ prompt optimization on narrow tasks; a small fine-tuned model can match a large prompted one on a fixed domain | not tool routing; no per-axis attribution |
| RL vs SFT for tool use | ToolRL (+15 % over SFT), Nemotron-Research-Tool-N1, SFT Memorizes / RL Generalizes | RL often beats SFT in their settings | **contrary to our GRPO ≯ SFT**, which must be scoped |
| Hard negatives | DPR, ANCE, Hammer (function masking + irrelevance data), retriever-side 2026 work | hard negatives help retrievers | almost no generative-router ablation of hard vs random negatives reported per axis |
| Unseen tools / families | ToolLLM I1–I3, GenTool, ToolCompass, Seal-Tools | unseen-tool evaluation is standard | leakage-controlled **family** hold-out with per-axis scoring is rare |

## 3. Answers to the five ACL-0 questions

### 3.1 Is the empirical contribution sufficiently differentiated?

**Partly, and only as a controlled attribution study.**

**Defensible core.** A matched comparison of input-side interventions against weight-side ones on one routing task (one of K candidates or NO_CALL):
- **input side:** description rewriting, agent-prompt variants, a model-specific optimizer, GEPA and calibrated thresholds;
- **weight side:** SFT, hard-negative SFT and GRPO.

Each method is scored on two separate axes:
- forced-choice discrimination;
- call propensity, including call-score AUROC, matched call rates and an oracle-threshold bound.

**The headline asymmetry, as observed in the tested configurations:**
- **Input side:** the methods move the criterion only.
- **Weight side:** SFT moves sensitivity; on confirm3, a threshold recovers 2.6 of the 16.2 pp.

We found no paper with this exact design. That alone is **not** sufficient novelty, so the contribution must be argued as a measurement result: *which intervention class moves which axis*.

**Not differentiated, so not to be claimed as new:**
- the two-axis decomposition itself;
- "prompts change call rates";
- "a fine-tuned small model can match a large prompted one".

### 3.2 Is call propensity vs tool discrimination a meaningful distinction?

**Yes, with three qualifications.**

**Why it is meaningful.** In our own data it has predictive and explanatory value:
1. **The calibration control reproduces input-side gains.** A calibrated threshold on the unchanged model reproduces the input-side gains, so those gains were propensity.
2. **The label mix flips the sign.** Joint accuracy is a mixture, π · NO_CALL accuracy + (1 − π) · correct-tool accuracy, so a propensity effect changes sign with the NO_CALL share. A discrimination effect does not (F2/F3).
3. **Forced choice separates the axes empirically.** SFT gains +13.9 pp on confirm3; the input-side arms gain nothing.

**Qualifications:**
- **The concept is signal-detection theory.** It must be presented as such, citing SDT and the 2026 LLM-SDT papers.
- **Forced choice is a protocol, not a pure latent quantity.** Constrained decoding over names is itself a model intervention.
- **The decomposition is approximate.** Joint correct-tool accuracy also depends on call decisions conditional on the gold.

### 3.3 Claims supported now

From F3/F4; wording as in the v1.2 manuscript:
- **A:** no tested input-side arm reached +3 pp, and none improved discrimination. Strong for discrimination; qualified by label mix for joint accuracy.
- **B:** SFT gives about +16 pp (confirm2 and confirm3). Strong.
- **C:** SFT's gain is mainly discrimination. Strong.
- **E (observation):** frozen thresholds do not transfer across NO_CALL constructions. The causal account is a hypothesis.
- **F:** SFT ≥ GRPO in the tested configurations. Robust within the setting.
- **D:** SFT vs the prompted 7B is "at least matched" on familiar tools. Secondary and fragile.

### 3.4 Claims that need more experiments for ACL

1. **Cross-family generality of B and C** (Tier 1, ACL-2): one family (Qwen2.5) is the most obvious reviewer objection.
2. **Unseen-tool and unseen-family generalization of C.**
   - **What exists:** confirm2 shows similar SFT gains on unseen and seen tools, and UTRB-v1 has exploratory per-track evidence (ACL-3).
   - **Problem:** UTRB-v1's held-out-family track fails a strict leakage audit for about half its requests.
   - **What a confirmatory claim needs:** the new family-disjoint split (ACL-1) with newly trained checkpoints.
3. **Strong prompt-side baselines** (Tier 3):
   - JTPRO-style joint instruction and description optimization;
   - a corrected-template GEPA with a stronger reflection model;
   - a model-specific optimizer for any new family.
   - Without these, claim A can only bound the tested optimizers.
4. **External benchmarks** (Tier 2): BFCL single-turn (simple / multiple / irrelevance), When2Call and MetaTool map directly onto the formulation.
5. **GRPO vs SFT** (claim F) needs a reward / configuration audit against ToolRL and Tool-N1 before it is stated beyond "in our configuration".

### 3.5 Limitations most likely to concern ACL reviewers

Ranked; mitigations are in [ACL0_reviewer_gap_analysis.md](ACL0_reviewer_gap_analysis.md):
1. one model family;
2. rule-derived labels with no human validation (declined by the owner);
3. no strong or established prompt-optimization baseline beyond one GEPA configuration with a template defect;
4. a single data source for tool requests (xlam-60k) and no public benchmark;
5. unseen-family evidence that is leaky (UTRB-v1) or absent (confirm3 is seen-tool only);
6. novelty relative to SDT, When2Tool, Tunable Tool-Call Rates and the PA-Tool / JTPRO contrary results;
7. single training seeds for most arms (the original SFT has three);
8. the Typst manuscript and the 8-page limit.

## 4. Verdict

| Target | Assessment |
|---|---|
| ACL Main | **Not ready on current evidence.** Novelty risk is moderate to high without cross-family and leakage-controlled unseen-family results and at least one strong prompt-side baseline. |
| ACL Findings | **Plausible** after Tier 1: cross-family replication of B/C and the family-disjoint test. Even with the current evidence it is plausible *if* claims are framed as a controlled attribution study with SDT framing and the contrary literature addressed. |

Both rows describe the evidence, not a venue decision. No venue is selected, and no acceptance is predicted.
