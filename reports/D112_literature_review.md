# D-112 literature review for Paper 1

**Date:** 2026-12-30.

**Outcome:** the components of our story are individually known. We found no paper that attributes these interventions to discrimination or propensity on matched items, or that ties missed calls to how training lists are built. `D112_novelty_assessment.md` draws the consequences.

## Coverage, and what was not covered

- **Read in the PDF text for the points below:** Tools Inside-Out, Dong et al., Kovalenko and Redchych, TRUST, SABEval. For the first three the text was searched for every compared feature.
- **Read in part or through a summary:** the remaining papers. Statements about them are limited to what their abstracts or checked passages say.
- **Gap:** search engines were the only discovery route. OpenReview submissions, non-arXiv papers and very recent preprints may be missing. **We cannot claim that novelty has been verified exhaustively.**
- **Metadata:** all 15 new bibliography entries were checked against arXiv records. The venue names of Zhao et al., Gong et al., Xie et al. and Hathidara et al. come from the authors' arXiv comments, not from proceedings pages.

## Closest papers

| Paper | Studied | CALL / NO_CALL separated? | Threshold vs discrimination? | Interventions | Prevalence or list effects? | What remains different here |
|---|---|---|---|---|---|---|
| **[Tools Inside-Out](https://arxiv.org/abs/2612.35696)** (Liang, 21 Dec 2026) | Post-training for BFCL | Yes. Llama-3.2-3B: overall 69.6 → 75.0, live calls 68.1 → 64.4, refusal 54.1 → 73.7 | No | SFT, DPO, GRPO, replay, hard-negative *refusals* | Hard against ordinary refusal tools at training time; no evaluation by list type or prevalence | We test whether the shift is propensity, on matched items and three families. Our negatives sit in CALL lists, theirs in refusals |
| **[Sensitivity or Criterion?](https://arxiv.org/abs/2610.15415)** (Dong et al., 11 Oct 2026) | When-to-act decisions under signal detection | Yes | **Yes** (d′, criterion, criterion-free AUC) | Steering, criterion distillation, supervised sensitivity learning | No | It conjectures that reward training such as GRPO shifts when a model acts and leaves the test to future work. We run that test for one model, plus hard negatives, prompts and list construction |
| **[Small agents should know what their tools do](https://arxiv.org/abs/2610.35981)** (Kovalenko and Redchych, 26 Oct 2026) | Small-model tool agents | Yes. Near-miss declines: irrelevance 75.0 → 89.6 against their clean SFT (+0.8 against the base, not significant) | Discusses "readiness to call"; no AUROC or matched rate | SFT variants, unlikelihood, NPO, DPO | A near-miss cue in training | No RL, no propensity control |
| **[TRUST](https://arxiv.org/abs/2606.06976)** (Zhou et al., Jun 2026) | RL for tool decisions on When2Call | By response type | No | GRPO baseline and an uncertainty-aligned reward | No | Its GRPO baseline raises normalized accuracy 69.4 → 72.5 while false direct answers rise 17.1 → 24.8: a precedent for claim 14 |
| **[Hammer](https://arxiv.org/abs/2410.04587)** (Lin et al., ICLR 2025) | On-device function calling | Yes | No | Share of irrelevance data | Training share only | An early report of the same trade-off |
| **[SABEval](https://arxiv.org/abs/2604.11322)** (Liu et al., ACL 2026) | Why models call irrelevant tools | NO_CALL side | No | Attention rebalancing | **Yes**: random pairing hides false calls | It concerns false calls and evaluation. We show missed calls and a training-side cue |
| **[Calibration is the Bottleneck](https://arxiv.org/abs/2609.00949)** (Zhao et al., Findings of EMNLP 2026) | Action classes in multi-turn calling | Yes | Calibration by class | Diagnostic | No | Same warning about aggregates, no attribution of training choices |
| **[Selection Is Retrieval, Abstention Is Not](https://arxiv.org/abs/2609.18672)** (Lee, Sep 2026) | Retriever-based routing | Yes, with AUC | Partly | BM25 against encoders | Size of the candidate set | No LLM post-training |

## By topic

| Topic | State of the field | Use in the paper |
|---|---|---|
| Tool routing and function-calling evaluation | BFCL, MetaTool and When2Call already separate relevance from irrelevance | baseline practice, not our contribution |
| Tool-use abstention | large 2026 literature on probes and steering | §2, first paragraph |
| Signal detection for LLMs | [Cacioli](https://arxiv.org/abs/2603.14893), AgentAbstain, Gupta and Tanwisuth, Dong et al. | §1 and §2 say plainly that the decomposition is not ours |
| Selective classification, calibration, prevalence | Chow; Geifman and El-Yaniv; Saerens; Lipton; Garg; Brabec | standard tools |
| Hard negatives | retrieval: false negatives. Tools: [DiaFORGE](https://arxiv.org/abs/2507.03336) reports benefits from near-duplicates | our cue is a different mechanism |
| Hidden subgroup regressions | [hidden stratification](https://arxiv.org/abs/1909.12475), [regression bugs](https://arxiv.org/abs/2105.03048) | credited in §2 |
| Prompt optimization | GEPA, JTPRO, Trace-Free+, PA-Tool | one optimizer tested |
| SFT, RL, GRPO for tools | ToolRL, Tool-N1; [collapse into abstention](https://arxiv.org/abs/2608.00301); [tool-abuse penalties](https://arxiv.org/abs/2606.02132) | §2 and §5.4 |
