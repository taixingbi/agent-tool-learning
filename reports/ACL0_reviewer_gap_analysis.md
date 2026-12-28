# Paper 1 ACL extension — ACL-0: reviewer gap analysis

**Decision:** D-106. **Date:** 2026-12-28.

For each likely reviewer objection this report gives:
- the current evidence;
- what would close the gap;
- which tier it belongs to;
- its status after this session.

"Closed" means closed by evidence, not by wording.

| # | Likely objection | Current evidence | What closes it | Tier | Status after this session |
|---|---|---|---|---|---|
| R1 | "One model family; results may be Qwen-specific." | Qwen2.5-1.5B (trained) and a prompted 7B only | the same base / threshold / SFT / hard-negative-SFT comparison on a non-Qwen family (Granite 3.1 2B; Phi-4-mini as backup), on the same items | 1 | **open.** The design is preregistered and the data frozen (ACL-1). Execution was blocked by a GPU fault (ACL-2). |
| R2 | "Unseen tools? Unseen tool families? Is the 'unseen' track leaky?" | confirm2: SFT gain similar on unseen and seen tools. UTRB-v1 per-track gains (exploratory). The strict audit finds UTRB-v1's family track leaky for about half its requests. | the new family-disjoint split: 10 held-out families with a cosine / name / description buffer, unseen tools with an alias buffer, a sealed holdout, newly trained checkpoints | 1 | **partly.** Split and leakage audit done and frozen. The post hoc UTRB-v1 reanalysis on strict subsets supports transfer of SFT's forced-choice gain. The confirmatory run awaits the GPU. |
| R3 | "Your prompt optimizers are weak; GEPA was misconfigured." | S1/S2/S4 optimizers, E2 GEPA (one configuration, a template defect disclosed, 7B reflector), and a calibrated-threshold control | corrected-template GEPA with a stronger reflector, JTPRO-style joint optimization and a model-specific optimizer per family, under a matched budget | 3 | **open** (planned in [ACL_research_roadmap.md](ACL_research_roadmap.md)) |
| R4 | "No public benchmark; a single data source." | All tool requests come from xlam-60k. NO_CALL comes from four public sources. | BFCL single-turn (simple / multiple / irrelevance / live), When2Call and MetaTool mapped to the K-or-NO_CALL format, with a contamination audit | 2 | **open** (feasibility assessed in the roadmap) |
| R5 | "Labels are rule-derived; no human validation." | the F1 automated audit; F2 noise sensitivity (claims B and C survive 20 % random noise) | human validation (declined by the owner), or an inter-annotator proxy using two strong LLM judges reported as automated, never as human | — | **accepted limitation.** It is disclosed and must stay in the Limitations section. |
| R6 | "The decomposition is not new (SDT, MetaTool, When2Tool)." | no SDT framing in v1.2 | reframe as an application of SDT. Report d′/c-style statistics: forced choice and AUROC for sensitivity, call rate and threshold for criterion. Cite the 2026 SDT and call-propensity papers. | writing | **open** (manuscript revision plan) |
| R7 | "PA-Tool / JTPRO / Trace-Free+ show input-side gains; why don't you?" | v1.2 discusses the description literature but not these 2025–26 papers | scope the claim to the tested methods; test whether their gains appear on forced choice; consider the descriptions' starting quality (xlam descriptions are clean) | 3 + writing | **open** |
| R8 | "ToolRL / Tool-N1: RL beats SFT." | GRPO ≯ SFT in our configurations, with a learning-signal analysis (N4) | scope to the 1.5B model and our reward; optional GRPO arm on the new family (M5) | 1 (optional) / 3 | **open**; M5 is preregistered as optional |
| R9 | "Single seeds." | the original SFT has three seeds (the spread on UTRB-v1 is 0.9 pp); the other arms have one | ≥ 2 seeds for the new-family SFT arms | 1 / 3 | **open**; the preregistration requires 2 seeds for M3/M4 when the window allows |
| R10 | "Fine-tuned 1.5B ≈ 7B is old news / fragile." | downgraded to "at least matched" (F3) | keep secondary. The new exploratory UTRB-v1 strict-unseen result (+8 pp forced) is post hoc and must not be promoted. | — | **handled by narrowing** |
| R11 | "Too long; not in ACL format." | Typst, 33 main-text pages | port to the ACL LaTeX template; 8 pages; move registration detail to appendices | writing | **open**; blocked here by the absent LaTeX toolchain |
| R12 | "Evaluation sets reused / tuned on." | UTRB-v1 inspected; confirm2 and confirm3 each evaluated once and now spent | a new sealed holdout built before any model output exists | 1 | **done for ACL-1** (`pt_acl1/eval.jsonl`, sealed, sha256 in the freeze record) |

**Most damaging if left open:** R1, R3, R6 and R7.
- **R1 and R3** are evidential gaps.
- **R6 and R7** are framing gaps that can be closed without new compute.
