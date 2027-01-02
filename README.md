# agent-tool-lab

**Agent Tool Calling Post-Training with Supervised Fine-Tuning and Group Relative Policy Optimization**

This research code studies how post-training (SFT, then execution-grounded GRPO) improves an LLM's ability to:

- choose the right tool, or none;
- produce valid, correct arguments;
- chain calls, interpret results and recover from failures;
- do all of this with as few unnecessary calls as possible.

The focus is training and evaluation, not a new agent framework.

- Base model: `Qwen/Qwen2.5-1.5B-Instruct`, with 7B as a scaling check.
- Compute: one RTX 3090 (`gpu-node-1`).

**Research program (D-112).** The repository was renamed from `grpo-tool-calling` to `agent-tool-learning` on 2026-12-30, and to `agent-tool-lab` on 2027-01-01 (canonical URL: <https://github.com/taixingbi/agent-tool-lab>). It covers two papers:

- **Paper 1 — Offline Tool Routing Optimization:** prompt optimization, threshold calibration, SFT, GRPO, hidden regression and distribution-dependent rankings. Experiments are complete (D-114). ACL draft v3.4 is ready for professor review (D-116); submission waits for a human label check and other author decisions. See `reports/D116_final_report.md`.
- **Paper 2 — Online Continual Learning for Tool Routing:** continual feedback learning, prompt and skill adaptation, continual post-training, catastrophic forgetting and regression evaluation. Not started.

**Roadmap revision (D-096, 2026-12-26): skill-first tool routing.** Skill optimization (tool descriptions and structured routing skills) is now studied before further model post-training. The completed SFT / GRPO / retrieval / frontier work below is preserved as evidence and baselines. Skill optimization is not assumed to be better.

- **Paper 1 (working): skill optimization vs model post-training for tool routing.**
  - S0 preparation is done (CPU only): a verified literature review, controlled design, transfer / interference / architecture plans and a dataset audit.
  - **Literature:** every proposed mechanism already exists; the remaining gaps are empirical.
  - **Recommendation:** CONDITIONAL GO for a minimum pilot ([S0_research_decision.md](reports/S0_research_decision.md)).
  - **S1 pilot done (D-097, 2026-12-27).** confirm3 was built and sealed first (440 independent requests; not evaluated). On UTRB-v1, a single error-driven rewrite of 169 tool descriptions changed the base model's joint accuracy by **+0.00 pp [−0.81, +0.81]**. It was no better than length-matched generic rewriting, did not transfer to SFT (−0.32), and recovered none of the SFT gain (+13.4 pp).
  - Rewrites redistribute the base router's choices toward the rewritten tools (direct items +11 pp, exposed items −2 pp).
  - **NO-GO for expanding tool-description optimization** ([S1_research_decision.md](reports/S1_research_decision.md)).
  - **S2 (D-098, preparation only): agent-side routing prompt and skill optimization.** Third-party tools and weights stay frozen; only the agent's system prompt / versioned routing skill is optimized. A verified literature review, gap analysis, pilot design, interference plan and Paper 2 direction are done. **S2 one-window pilot done (D-099):** every agent-side prompt lowered UTRB-v1 joint accuracy (primary P4 − P0 on base −2.68 pp [−4.33, −1.02]; SFT −0.9 to −1.5). The NO_CALL gain (+9.8 pp) was a propensity shift with a −6 pp loss of tool discrimination. **NO-GO** ([S2R_research_decision.md](reports/S2R_research_decision.md)).
  - **S3 (D-100): model capability and agent-side prompts.** The six frozen S2 prompts on the shared Qwen2.5-7B (inference only, no downtime, $0). On 7B the primary P4 − P0 = +0.21 pp [−0.81, +1.16] (no meaningful gain; +3 pp excluded); the 7B is significantly less harmed than 1.5B base (interaction +2.89 pp [+1.06, +4.68]); the NO_CALL gain equals a re-thresholded P0. **Outcome B** (robust, not improved) ([S3_research_decision.md](reports/S3_research_decision.md)).
  - **S4 (D-101): model-specific prompt optimization on the 7B** (the 7B as its own optimizer; O2m feedback, V2g gate, inference only, $0). The 7B's errors are 72 % unnecessary calls. The gated loop accepted none of 9 candidates (Q3 = P0); on UTRB-v1 no S4 prompt beats P0 (Q1 +0.18, Q2 +0.53, all n.s.), its calibrated threshold or a generic rewrite, and the NO_CALL gains equal a matched P0 threshold (exact-score AUROC Δ ≤ +0.013). **NO-GO**; static prompt optimization stops ([S4_research_decision.md](reports/S4_research_decision.md)).
  - **Manuscript v1.0 (D-102, CPU only): experiments complete; manuscript drafted; not yet submission-ready.** Full draft and PDF, *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study* (provisional), with verified bibliography, claim-to-evidence matrix, statistical audit, submission-readiness assessment and prioritized remaining-experiment proposal ([paper1-post-training/manuscript/v1.0_2026-12-27/](paper1-post-training/manuscript/v1.0_2026-12-27/README.md)).
  - **E2 (D-103): established prompt-optimizer baseline (GEPA) on the 7B; registered NO-GO for the tested configuration.**
    - **Setup:** official `gepa` 0.1.4; the shared 7B as target and reflection model; 5,004 metric calls; $0.
    - **Validation:** GEPA's best candidate (+1.3 pp on its own 300-item selection set) and every other candidate fell below P0 on 974 held-out validation items, so the registered GEPA arm is P0.
    - **UTRB-v1 screening:** GEPA − P0-Cal −0.25 [−0.60, +0.11]; GEPA − clean control +0.28 [−0.42, +0.95]; GEPA-native − P0 −0.42 [−1.51, +0.67] (a propensity shift, lower AUROC, +1 pp invalid).
    - **Qualifications:** one seed, a 7B reflector, and a meta-prompt wording defect (disclosed).
    - **Documents:** [E2_GEPA_research_decision.md](reports/E2_GEPA_research_decision.md); supplement [v1.1_E2_supplement_2026-12-27/](paper1-post-training/manuscript/v1.1_E2_supplement_2026-12-27/README.md).
  - **E1 (D-104): one-time independent confirmation on confirm3 (440 requests, 2,200 items; evaluated once, now spent).**
    - **Input side: INPUT-SIDE NULL CONFIRMED.** All six preselected input-side contrasts (7B Q2, P3T, QC2, P0-Cal; 1.5B L3 library, P3) lie within −0.50 to +0.50 pp, and every 95 % upper bound is ≤ +1.41 pp, below the +3 pp MME. At matched call rate, no 7B prompt gains more than +0.86 pp.
    - **Post-training:** SFT − 1.5B base +16.18 [+13.91, +18.45], through discrimination (forced choice +13.9). SFT − 7B P0 +2.73 [+1.05, +4.36] (Holm 0.015): small, on seen tools, label-dependent; not a general ranking.
    - **Execution:** two 1.5B windows were needed (the first aborted after 30 s on GPU OOM; the second was separately approved). Shared-7B downtime was 62 s + 26.7 min; the 7B was restored and verified. $0.
    - **Documents:** [E1_research_decision.md](reports/E1_research_decision.md); manuscript **v1.1** [paper1-post-training/manuscript/v1.1_2026-12-28/](paper1-post-training/manuscript/v1.1_2026-12-28/README.md).
  - **D-105: final audit and manuscript completion (CPU only). Paper 1 experiments complete; manuscript v1.2 complete.**
    - **Human annotation:** intentionally declined by the research owner. It is an accepted limitation, not a pending task; human validation is **not** done.
    - **Automated data-quality audit** ([F1](reports/F1_automated_data_quality_audit.md)): no structural defect on UTRB-v1, confirm2 or confirm3; no current-checkpoint overlap on confirm3; NO_CALL constructions differ measurably. Candidate sets are not nested across K (erratum E-01).
    - **Post hoc sensitivity, frozen first** ([F2](reports/F2_statistical_sensitivity_analysis.md)): the SFT gain (+15.4 to +16.8 across exclusions; > +9 pp under 20 % label noise) and its discrimination basis are robust. The input-side null holds at the evaluated mix and is qualified by label mix. **SFT − 7B is fragile** (+0.32 n.s. without familiar-gold requests; 3 targeted label errors break it) and is **downgraded** to "at least matched" ([F3](reports/F3_claim_robustness_analysis.md)).
    - **Documents:** [PAPER1_FINAL_RESEARCH_DECISION.md](reports/PAPER1_FINAL_RESEARCH_DECISION.md), [F4 evidence matrix](reports/F4_final_evidence_matrix.md), [errata](reports/F4_errata.md), [reproducibility](reports/PAPER1_REPRODUCIBILITY.md); **manuscript v1.2** [paper1-post-training/manuscript/v1.2_2026-12-28/](paper1-post-training/manuscript/v1.2_2026-12-28/README.md) (`main.pdf`; 120 / 120 numbers checked). Venue not selected; the LaTeX port is blocked (no toolchain). The repository declares no licence yet.
  - **D-106: ACL-oriented extension, Tier 1. Preregistered and frozen; not executed (GPU fault).**
    - **Literature / venue audit** ([ACL-0](reports/ACL0_literature_and_novelty_audit.md)): propensity vs discrimination is SDT criterion vs sensitivity (not a new concept). The contribution is the controlled per-axis attribution. ACL 2027 ARR deadline 4 Jan 2027.
    - **Family-disjoint benchmark** ([ACL-1 preregistration](reports/ACL1_preregistration.md)):
      - 10 held-out families with similarity buffers, unseen tools with alias buffers, a sealed 576-request holdout;
      - Granite 3.1 2B as the second model family;
      - frozen before any output; all leakage gates pass.
    - **Not run:** gpu-node-2's GPU is off the bus (Xid 79, node reboot required), so no training or inference took place ([ACL-2](reports/ACL2_cross_model_generalization.md)).
    - **Exploratory, existing Qwen predictions** ([ACL-3](reports/ACL3_unseen_tool_generalization.md)):
      - SFT's discrimination gain transfers to leakage-strict unseen tools and held-out families;
      - hard negatives raise abstention on unfamiliar tools;
      - UTRB-v1's family track is 46 % leaky under strict rules.
    - **Decision:** **CONDITIONAL GO** for Tier 1 execution ([ACL-4](reports/ACL4_research_decision.md)).
  - **D-107: ACL Tier 1 executed (gpu-node-1, one maintenance window; the owner corrected the D-106 node assignment).**
    - **Arms:** Granite 3.1 2B and Qwen2.5-1.5B, M0 / M1 / M3 / M4 (plus M2 for Granite), seeds 42 and 43. The sealed ACL-1 holdout (576 requests × 5 K) was evaluated once and is now **spent** ([ACL-2](reports/ACL2_cross_model_generalization.md)).
    - **Registered results** (seed 42):
      - **P1 / P2 / P3 supported:** Granite SFT forced choice +6.5 pp [+4.5, +8.4]; joint +5.2; beats the calibrated threshold by +6.2.
      - **P5 supported:** Qwen held-out families +10.8.
      - **P4 inconclusive:** Granite held-out families +3.5 [−0.0, +7.1]; +5.9 at seed 43.
      - **P6:** Granite hard negatives over standard SFT +2.9, below the +3 pp minimum meaningful effect.
    - **Unseen tools:** the gain transfers in both families (+7.1 / +15.6) ([ACL-3](reports/ACL3_unseen_tool_generalization.md)).
    - **Hard negatives** mainly improve call/no-call discrimination (AUROC 0.54 → 0.81). The D-106 exploratory "abstention on unfamiliar tools" does **not** reproduce across seeds ([ACL-4](reports/ACL4_unified_results.md)).
    - **Decision:** **CONDITIONAL GO** for Tier 2 ([decision](reports/ACL4_research_decision.md)). The shared 7B was restored and verified after 5 h 36 min of downtime.
  - **D-108: ACL Tier 2 (external benchmarks) executed; inference only, frozen D-107 adapters, one gpu-node-1 window of 20 min 48 s.**
    - **Benchmarks:** BFCL v4 single-turn and MetaTool Task 2 (routing-only on official items), When2Call test (adapted; RFI kept separate). These are not official scores. When2Call is derived from BFCL live, so the two form one source group ([audit](reports/ACL5_public_benchmark_audit.md), [contamination](reports/ACL5_external_contamination_audit.md)).
    - **Registered results** ([results](reports/ACL5_external_benchmark_results.md)):
      - **H1, standard-SFT tool discrimination: partially supported.** BFCL +2.2 / +2.9 is below +3 (ceiling). MetaTool is Granite +7.3 at seed 42 but +0.5 at seed 43, and Qwen −2.0.
      - **H2, hard negatives beyond standard SFT: inconclusive.** AUROC BFCL −3.4 / −3.0; MetaTool +1.9 / +1.5.
      - **H3 not supported; H4 partially supported; H5 supported** (joint accuracy).
    - **Main external findings:**
      - standard SFT raises joint accuracy on all benchmarks (+2.3 to +17.3) beyond a calibrated threshold;
      - hard negatives cost 4–28 pp of CALL accuracy versus standard SFT ([call decision](reports/ACL5_call_decision_analysis.md)).
    - **Decision:** **CONDITIONAL GO** for Tier 3 with narrowed claims ([decision](reports/ACL5_research_decision.md)). The Tier 2 test splits are spent.
  - **D-109: ACL Tier 3 executed: corrected model-specific GEPA, a new sealed holdout, distribution shift and hidden regressions; inference only, one gpu-node-1 window of 1 h 55 min 36 s (restored).**
    - **Data:** a fresh ACL-6 holdout of 492 requests (unseen tools and families; NO_CALL from dataset irrelevance). The registered primary excludes 66 semantic near-duplicates (426 requests) ([audit](reports/ACL6_dataset_and_contamination_audit.md), [preregistration](reports/ACL6_preregistration.md)).
    - **Corrected GEPA** (E2 extra-output defect fixed and verified; local 7B reflector; 2 seeds × 2 families): Granite produced no prompt beating P0; Qwen's selected prompt is a criterion shift equal to a calibrated threshold. **H1 not supported** ([results](reports/ACL6_corrected_GEPA_results.md)).
    - **Supported:**
      - **H2:** SFT beyond a calibrated threshold, +9.0 / +6.4.
      - **H3:** hard negatives raise missed calls by +26.9 / +19.0, and their AUROC gain exists only on near-miss lists (+27.0 / +24.1 interaction).
      - **H4:** joint accuracy hides missed-call regressions.
      - **H5:** rankings reverse between 10 % and 90 % NO_CALL.
      - **H6:** consistent across families and adapter seeds ([statistics](reports/ACL6_statistical_analysis.md)).
    - **Decision:** **GO for ACL manuscript preparation** with a restricted claim set ([decision](reports/ACL6_research_decision.md), [claim matrix](reports/ACL_final_claim_matrix.md)). The ACL-6 holdout is spent.
  - **D-110: generalization and robustness extension.** Four gpu-node-1 windows, 4 h 55 min of downtime (restored).
    - **What was added:**
      - an independent benchmark (API-Bank, routing-only);
      - a fresh internal holdout (ACL-7);
      - a third model family at 7B (OLMo 2, the D-107 LoRA recipe);
      - an exploratory full fine-tuning vs LoRA ablation.
    - **Results:**
      - **SFT beyond a calibrated threshold (H1)** and the **hard-negative missed-call cost (H2)** replicate in all three families on both new sets.
      - **The ranking reversal (H3)** is partially replicated and depends on how NO_CALL lists are constructed.
      - **The hard-negative pattern also appears under full fine-tuning** (exploratory).
    - **Integrity:** the first API-Bank evaluation was invalid (duplicate ids) and was re-run once; this is disclosed.
    - **Decision:** **GO for manuscript preparation with narrowed claims** ([decision](reports/D110_research_decision.md), [final report](reports/D110_final_report.md)).
  - **D-111: GRPO intervention and hidden-regression study.** One gpu-node-1 window, 4 h 27 min of downtime (restored).
    - **What was added:** routing GRPO (LoRA, Qwen2.5-1.5B) from base, standard SFT and hard-negative SFT, with a cost-sensitive reward (R1) selected by a dev-only gate; an R0 reward ablation; a seed-43 replication; a fresh sealed holdout (ACL-8, 190 primary requests).
    - **Results:**
      - **From the hard-negative start,** GRPO cuts missed calls by 13.4 pp but adds 8.6 pp of false calls (beyond tolerance), with no forced-choice, AUROC or matched-rate gain. It is a threshold shift and a new, mirror-image hidden regression, replicated by seed 43 and by R0.
      - **From standard SFT,** GRPO changes nothing beyond a small abstention shift, and a calibrated threshold does better.
      - **From base,** forced choice rises by +3.2 pp (single seed), about half of SFT's gain at about twice its GPU time.
    - **Decision:** **GO to finalize Paper 1; no further GRPO expansion within this reward family** ([decision](reports/D111_research_decision.md), [final report](reports/D111_final_report.md)).
  - **D-113: candidate-list shortcut intervention.** One gpu-node-1 window, 4 h 53 min of downtime (restored).
    - **Question:** hard negatives are mined around the gold tool, so near-miss lists occur only with CALL. Does this cause the missed calls?
    - **Results (preregistered, fresh holdout ACL-9):** the list alone predicts the label with AUROC 97.6 in the original data. Removing the association cuts missed calls by 8.8 points in Qwen and 15.7 in Granite, without more false calls; seed 43 agrees. The effect is on the call criterion, not on discrimination. Leaving near-misses out works as well as balancing them.
    - **Limits:** no gain over standard SFT at one matched call rate; Qwen's extra missed calls on API-Bank remain.
    - **Decision:** **GO: freeze v3.1 for external human review** ([decision](reports/D113_research_decision.md), [final report](reports/D113_final_report.md)).
  - **D-114: second Granite seed of the intervention: REPLICATED.** Missed calls −10.6 [−13.2, −8.1], false calls −5.8, tool choice unchanged. The effect is 5 points smaller than with seed 42. On API-Bank, balanced Granite now misses 15.8 points more calls than standard SFT (−0.8 with seed 42). 1 h 54 min of downtime (restored). See the [report](reports/D114_final_report.md).
  - **D-115: final review of Paper 1: CONDITIONAL GO.** Independent rescoring found no difference. v3.3 corrects five statements that were too strong and makes the candidate-list shortcut the central claim. The human label check is open. See the [report](reports/D115_final_report.md).
  - **D-116: literature review and manuscript v3.4 for professor review.** The novelty claim survives in a narrow form; submission waits for a human label check.
- **Paper 2 (working): continual skill learning in non-stationary agent environments.** Literature and datasets only; not started.

**Earlier status (2026-12-25): one preparatory stage and two papers (D-072).** See [REPOSITORY_INDEX.md](REPOSITORY_INDEX.md) and [MIGRATION_MAP.md](reports/MIGRATION_MAP.md). The table below is the D-072 structure; its "Paper 1" row is the completed post-training study (D-073 to D-095), which is now the post-training half of the skill-first comparison.

| Unit | Status | Where |
|---|---|---|
| **Paper 1 — Tool Routing Post-Training with SFT and GRPO** (formerly "Paper 2"): can post-training improve a small LLM's routing accuracy, NO_CALL decisions and generalization? Base vs SFT vs GRPO vs SFT + GRPO | **active**; first cycle done (D-076): on the sealed test, SFT 95.2% vs base 85.5% (+9.75 pp), GRPO from base 91.1% (+5.65), SFT → GRPO 95.1% (no gain over SFT), frozen 7B 93.6%. [PT_comparison.md](reports/PT_comparison.md). **Replication (D-079):** 3 seeds; on a fresh sealed confirm split SFT 97.3 ± 0.5 vs GRPO 94.4 ± 0.6 vs base 90.2; SFT beats GRPO at matched GPU time (+3.1 pp); SFT → GRPO is equivalent to SFT within ±1 pp. Second family and longer GRPO deferred (frontier-model baseline first). [PT_replication_summary.md](reports/PT_replication_summary.md). **PT-F (D-081):** SFT 1.5B beats the frozen 7B on identical items (+2.8 pp; scale +3.0 pp) at 5.6× lower latency and ≈ 500× lower cost than Kimi K3.1; **paired Kimi run (D-082): SFT 97.3 vs Kimi 97.1 on the primary composite (+0.2 [−0.7, +1.1], non-inferior), SFT better on NO_CALL, Kimi far better on hard distractors (90.7 vs 76.8)**. **Matched scale run (D-083):** Kimi 89.7 → 82.3 vs SFT 86.6 → 71.9 from K = 5 to 100 (SFT − Kimi −10.4 pp at K = 100). **Methodological phase (D-084 to D-088):** hard-negative SFT pilot. On the new N2 eval, 71.9% vs 61.1% for the matched control, but that is an abstention shift (tool items −3.7 pp). The registered GRPO pilot was completed (D-087 / D-088): uniform, dynamic-sampling and label-anchoring GRPO from S-HN raise correct-tool accuracy (+2.7 to +4.0 pp) but cost NO_CALL (−4.7 to −8.1 pp). That is a call-threshold shift, not better selection. The difficulty-aware variants add nothing over uniform GRPO, and gates G2 / G3 fail. **NO-GO** for the difficulty-aware GRPO line ([PT_N5_research_decision.md](reports/PT_N5_research_decision.md)). **N7 (D-089), a CPU-only decision-decoupling diagnostic:** GRPO gains are fully reproduced by a call threshold. Hard-negative SFT genuinely improves call detection (AUROC 0.87 vs 0.61) but not tool discrimination over original SFT. The Kimi gap is mostly discrimination. **N7-B / N8 (D-090 / D-091):** the matched-call-rate inference window ran (28 min downtime). Forced-choice tool discrimination is identical for original SFT, hard-negative SFT and GRPO (82%). Hard-negative SFT at original SFT's call rate equals original SFT. Combined detector + chooser routers add +0.4 pp, so the registered criterion fails: **NO-GO** for decision decoupling ([PT_N8_research_decision.md](reports/PT_N8_research_decision.md)). A fresh confirmation set (610 requests) is built and sealed. Manuscript evidence is consolidated ([PT_manuscript_evidence_update.md](reports/PT_manuscript_evidence_update.md)). **N9 (D-092), CPU-only preparation of a semantic tool-discrimination pilot:**
- **Built:** a controlled distractor-density dataset (matched, length-matched triples; sealed diag set).
- **Arms:** SFT, name-weighted SFT and SFT + contrastive / listwise arms, sharing one packed teacher-forced scorer.
- **Preregistered:** criteria frozen before training.
- **Literature:** the losses are not new, so N9 is framed as an empirical study.
- **Verdict:** **CONDITIONAL GO**; the pilot is prepared, not launched ([PT_N9_research_decision.md](reports/PT_N9_research_decision.md)). **Unified benchmark (D-093, CPU only):** N9 was paused, and every method is now compared on one fixed primary benchmark, **UTRB-v1** (568 requests × K = 5–100 = 2,840 items, clean against all training data; development-era), with confirm2 as the sealed final confirmation.
- **Recipes:** forced-choice discrimination is flat across SFT / hard-negative SFT / GRPO (82%). Joint gains are call-decision gains.
- **Density:** the density effect shrinks to −2.6 to −4.7 pp on unambiguous items.
- **N9:** not justified at this stage.
- **Missing inference** (7B, PT-era seeds and variants, Kimi): planned, awaiting approval.

See [paper1-post-training/benchmark/](paper1-post-training/benchmark/README.md) and [PT_unified_comparison.md](reports/PT_unified_comparison.md). **UTRB-v1 completed (D-094):** all 30 available methods and baselines on identical items, including Qwen 7B and Kimi K3.1 (est. $21.34 of a $25 cap) after one 20-minute window.
- **Recipes:** SFT supplies the discrimination gain; no later recipe moves it, and joint gains are call-threshold gains.
- **7B:** the post-trained 1.5B matches or beats it.
- **Kimi:** best tool selection (97.5% on unambiguous hard items), but it ignores UTRB's NO_CALL convention.
- **Final confirmation (D-095):** the frozen methods were evaluated once on the sealed confirm2 set.
  - **Confirmed:** SFT +16.4 pp over base.
  - **Refuted:** the calibrated hard-negative SFT advantage reversed (−5.0 pp; the UTRB NO_CALL convention did not transfer).
  - **GRPO:** +1.7 pp over its start (a call shift).
  - **Larger models:** SFT is statistically on par with Qwen 7B (+0.2) and Kimi K3.1 (−1.1) on joint routing, while Kimi keeps the best tool selection ([PT_final_confirmation_results.md](reports/PT_final_confirmation_results.md)). Manuscript v0.1 archived (D-084): [paper1-post-training/manuscript/](paper1-post-training/manuscript/) [PT_final_evidence_summary.md](reports/PT_final_evidence_summary.md) | [paper1-post-training/](paper1-post-training) |
| Baseline — Tool Routing Baseline (formerly "Paper 1"): benchmark, lexical / embedding / frozen-LLM routing, NO_CALL calibration, position, scalability, exploratory hybrids, cost | complete (preparatory, not a paper); **frontier-model baseline added (D-080):** Kimi K3.1 on Bedrock reaches 93.8% core on the P1-B confirm benchmark (frozen 7B 83.4%), but NO_CALL 85.2% (no better than the 7B) and 82.7% at K = 100, at 620 ms P50 and $4.48 per 1,000 decisions: routing is not solved | [baseline/](baseline), [summary](reports/BASELINE_final_summary.md), [frontier](reports/BASELINE_frontier_model.md), [decision](reports/BASELINE_research_decision.md) |
| Paper 2 — Online Continual Learning for Tool Routing (formerly "Paper 3") | planned, not started | [paper2-online-continual-learning/](paper2-online-continual-learning) |
| Paper 2, first stage — Learning from verified self-correction (P2-001 to P2-004) | detection works; evidence helps a 7B agent repair parameters, but a stronger model's own answer is better; offline training not started | [paper2-continual-learning/](paper2-continual-learning) |
| Historical Agent Execution Research (Phases 0–4H) | archived | [archive/historical-agent-execution/](archive/historical-agent-execution) |

**Archived:** Phases 0–4H below (agent execution: argument filling, multi-step execution, retry, termination calibration, controllers) are preserved as **Historical Agent Execution Research**, outside the current scope. Their code, reports and results are unchanged and reproducible. See [ROADMAP.md](ROADMAP.md) and [DECISIONS.md](DECISIONS.md).

**Baseline results** (formerly "Paper 1 initial results"; frozen benchmark: 4,100 confirm requests over seen / unseen tools, unseen request families and hard distractors, plus K = 5–100 scale sets; D-066 / D-068):
- **Frozen Qwen2.5-7B (zero-shot):** **83.4%** joint routing accuracy, best uncontaminated (+5.9 pp vs BM25).
- **BM25 (CPU, about 0.07 ms):** 77.5%.
- **Frozen Qwen2.5-1.5B:** 67.6% with a routing prompt and 76.4% in its native tool-calling format. It over-calls (NO_CALL accuracy 43%) and is strongly position-biased (37-pp swing).
- **Scale:** accuracy falls from K = 5 to 100 for every router; BM25 top-5 retrieval → 7B recovers 75%.

Details: [P1_progress_report.md](reports/P1_progress_report.md).

**Baseline, P1-E** (fresh sealed benchmark, 1,491 core confirm requests + cross-domain set; protocol frozen before unsealing; D-069 to D-071):
- **Calibration:** calibrating the frozen 1.5B's call decision (native format + NO_CALL instruction + dev-fitted P(call) threshold) raises NO_CALL accuracy by 33 pp and joint accuracy by 6.6 pp (83.4%). Correct-tool accuracy drops 3.2 pp, so gate G1 fails by 0.2 pp.
- **Native vs routing:** the native-format advantage is entirely the **identifier**. Writing tool names instead of opaque IDs adds +10.7 pp; schema and chat template add nothing.
- **Position:** the 42-pp last-position collapse is specific to opaque IDs. 5-permutation voting removes it (G2 passes); name-based / native interfaces avoid it.
- **Hybrid:** BM25 → 1.5B → 7B beats the 7B (89.6 vs 85.9%, +3.8 [+2.0, +5.4]) with 26% 7B use and about 55% lower illustrative cost, but loses 12 pp of NO_CALL accuracy (G3 fails). BM25 top-3 → 7B keeps 92–95% from K = 5 to 100.
- **Cross-domain (synthetic):** BM25 51.5% (17% on paraphrases); 7B 82.0%; the best 1.5B variants 76–78%.
- **Outcome:** the Baseline is complete (D-071, D-072). It is not a standalone paper; its findings and open label / model-family questions carry into Paper 1.

Details: [P1E_final_comparison.md](reports/P1E_final_comparison.md).

> Everything from here down to "Baseline" is the archived Historical Agent Execution Research (Phases 0–4H).

**Baseline result (P1):** Qwen2.5-1.5B-Instruct scores **70.3%** official BFCL v4 single-turn accuracy on the frozen holdout (n = 3,175; 95% CI [68.7, 71.9]). Its main weaknesses are unnecessary tool calls on no-tool prompts and wrong argument values. Details: [P1_baseline.md](reports/P1_baseline.md).

**SFT result (P2):** LoRA SFT on 5,000 rows (decontaminated xLAM + 5% When2Call no-tool data, chosen on dev by a pre-registered rule) reaches **75.4%** on the same holdout, against 70.0% for the base model in the same window (**+5.4 pp [+4.1, +6.6]**, McNemar p = 2.4e-16).
- **Where the gain is:** almost all of it in deciding *not* to call (no-tool accuracy +15.7 pp). Tool-required accuracy is flat (+0.5 pp) and argument-value accuracy did not improve.
- **xLAM alone:** without no-tool data, SFT drops dev accuracy by 13.7 pp.

Details: [P2_sft_evaluation.md](reports/P2_sft_evaluation.md).

**Environment result (P3):** a deterministic executable environment (15 synthetic tools, 31 task families, 1,074 tasks with family/template-grouped splits) passes all 12 quality gates. The oracle solves 100% of tasks and a random valid-tool policy 0.5%.
- **Base vs E2:** on the pooled holdouts (n = 402), base succeeds on **37.3%** and the frozen SFT model E2 on **32.1%** (−5.2 pp [−9.2, −1.5], McNemar p = 0.011; the template-cluster CI [−13.6, +2.8] includes 0). E2 declines more readily: fewer unnecessary calls, but spurious refusals on 163 of 966 tool tasks.
- **Shared weaknesses:** neither model chains dependent calls (search→get and retrieve→calculate: 0%) or retries after a transient failure (0 recoveries).
- **BFCL v4 multi-turn** (run with a safe executor that is equivalent to the official one): 3.5% vs 4.9%.
- **General capability:** E2 regresses on GSM8K (−7.0 pp, p = 0.016).

Details: [P3_execution_baseline.md](reports/P3_execution_baseline.md), [P3_failure_analysis.md](reports/P3_failure_analysis.md).

**GRPO pilot result (P4):** genuine multi-turn GRPO in the executable environment (per-rollout environments, assistant-token-only loss, reward R3 = success + partial progress − penalties, calibrated first), 40 steps per arm, checkpoints selected on dev, holdouts evaluated once in a single same-window comparison.
- **E2 + GRPO (arm D)** is the only arm whose gain transfers: pooled holdouts **32.3% → 38.8%** (+6.5 pp, template-cluster CI [+0.5, +12.9], McNemar p < 0.001), mostly on unseen tools. Incorrect refusals 33% → 19%. No material regression: GSM8K/IFEval/NQ ±1.5 pp, BFCL single-turn −2.3 pp (within the pre-registered −3), BFCL multi-turn +0.5 pp.
- **Base + GRPO (arm C):** +9.4 pp on dev, but only +1.0 pp on holdouts (n.s.).
- **GRPO alone never solved a dependent multi-step or transient-retry task:** 0 successes on C1/C2/G1/G6 in training and evaluation. Only execution SFT on 200 verified demonstrations (arms E, F) made C1/G1/G6 reachable (holdout_id 16–19 of 24). It also caused heavy over-calling and a material BFCL regression (single-turn −24 pp).
- **No arm met all five pre-registered pilot criteria.** Recommendation: **NO-GO** for scaling GRPO as configured (details in [P4D_training_results.md](reports/P4D_training_results.md)).

Details: [P4D_training_results.md](reports/P4D_training_results.md), [P4_failure_analysis.md](reports/P4_failure_analysis.md), [P4_regression_analysis.md](reports/P4_regression_analysis.md).

**Phase 4-E result:** balanced Execution SFT (environment-verified demonstrations from training tasks, 20% direct-answer/unsupported rows, plus a replay of 30% When2Call / 70% xLAM Phase 2 rows; chosen on dev by pre-registered gates), then GRPO with an extended reward (R4: penalties for invented optional filters and for copying intermediate ids).
- **On a fresh confirmatory set** (402 tasks, frozen before training, used once), task success rises from 30.8% (E2) to **57.0%** (+26.1 pp, template-cluster CI [+14.0, +38.4]). Multi-step completion goes 15 → 35%, failure recovery 0 → 65%, incorrect refusals 33 → 2%.
- **Against the original Execution SFT (E):** unnecessary calls on no-tool tasks drop from 88% to 38%.
- **GRPO on top adds nothing** on the confirmatory set (−0.75 pp [−3.0, +1.0]); its +5 pp dev gain did not replicate. From E2 it receives no signal on the multi-step and retry families (0 successes, stopped by rule).
- **Capability:** GSM8K, IFEval, NQ and BFCL single-turn (−2.3 pp) are within the pre-registered thresholds. **BFCL multi-turn regresses materially** (4.9 → 1.1%) because the model keeps calling tools, and with tools offered it calls one on every GSM8K prompt.
- **Recommendation:** **NO-GO** for further GRPO or scale-up. The balanced SFT data needs a targeted fix for over-calling outside the environment format first.

Details: [P4E_final_comparison.md](reports/P4E_final_comparison.md), [P4E_execution_sft.md](reports/P4E_execution_sft.md), [P4E_grpo_results.md](reports/P4E_grpo_results.md), [P4E_capability_drift.md](reports/P4E_capability_drift.md), [P4E_reward_calibration.md](reports/P4E_reward_calibration.md), [P4E_dataset_balance.md](reports/P4E_dataset_balance.md), [P4E_gpu_execution.md](reports/P4E_gpu_execution.md).

**Phase 4-F result:** a targeted corrective SFT from s20w. It used 786 execution-verified demonstrations of when to call, when not to call, and when to stop, in both the environment and BFCL-like prompt formats, plus a replay of s20w data. Four short LoRA runs (T1/T2/T3 and a second T3 seed) were compared under gates pre-registered in D-058. One checkpoint, T3s43, went to the confirmatory window as "best failing" (7/9 gates on dev).
- **Termination loops fixed:**
  - BFCL multi-turn force-quits fall from 76% to 18%, and accuracy rises from 1.25% to 4.5% (+3.25 pp [+0.75, +6.25]);
  - environment repeat-after-success falls from 53% to 3%.
- **GSM8K with tools offered fixed:** s20w calls a tool on 100% of problems (10% correct); T3s43 answers directly (60% vs E2 62.8%).
- **But execution skills regress on confirm:**
  - task success is −4.2 pp (env format, CI [−14.6, +5.7]) and −6.2 pp (plain format, p = 0.005) vs s20w;
  - unseen-tool success is 62% → 30%;
  - multi-step completion is 33% → 20%;
  - premature termination doubles (12% → 26%).
- **Other regressions:**
  - GSM8K without tools regresses materially (−8.5 pp, p = 0.024; seed-dependent);
  - BFCL ST is −5.0 pp vs E2;
  - unnecessary calls on no-tool tasks stay at 33%, from an untrained "missing argument" template.
- **Recommendation:** **NO-GO** for GRPO from any P4-F checkpoint. Seed variance in termination behaviour is large (two seeds differ by 22 pp in MT force-quits).

Details: [P4F_final_comparison.md](reports/P4F_final_comparison.md), [P4F_root_cause_analysis.md](reports/P4F_root_cause_analysis.md), [P4F_dataset_design.md](reports/P4F_dataset_design.md), [P4F_sft_results.md](reports/P4F_sft_results.md), [P4F_invocation_calibration.md](reports/P4F_invocation_calibration.md), [P4F_termination_calibration.md](reports/P4F_termination_calibration.md), [P4F_capability_drift.md](reports/P4F_capability_drift.md), [P4F_gpu_execution.md](reports/P4F_gpu_execution.md).

**Phase 4-G result:** an inference-time invocation controller for frozen s20w; no weights were changed. The controllers are a deterministic guard, a frozen-judge prompt controller (base Qwen2.5-1.5B), a hybrid, and an oracle diagnostic. They were evaluated on new P4-G dev and confirm sets with 12 newly written families and 4 new tools, which have zero exact, template or near-duplicate overlap with any earlier set. Gates were pre-registered in D-061.
- **Deterministic guard (C1):**
  - passes all 8 gates;
  - removes repeat loops: executed identical repeats 67.7 → 0 per 100 episodes; BFCL multi-turn force-quits 74% → 26%;
  - costs nothing (13% less latency);
  - does **not** reliably improve task success: +3.8 pp on confirm [−4.2, +14.6], but −3.6 pp on dev.
- **Frozen-judge controller (C2) and hybrid (C3):**
  - the judge can't infer semantic sufficiency: 57% stop/continue accuracy, 34% objection precision;
  - it trades over-calling for premature termination (+8.3 pp) and adds up to +240% latency;
  - C3: +6.3 pp on confirm but −3.7 pp on the P4-F set.
- **Oracle ceiling (C4):** perfect *decisions* add only about 10 pp, because most failures are wrong arguments or first actions.
- **Model ranking depends on the evaluation set:** on the independent P4-G sets, T3s43 beats s20w by 24.3 pp [+9.4, +39.9]; on the P4-F set it loses by 4.2.
- **Recommendation:** NO-GO for GRPO; consolidate for a paper.

Details: [P4G_final_comparison.md](reports/P4G_final_comparison.md), [P4G_root_cause_analysis.md](reports/P4G_root_cause_analysis.md), [P4G_dataset_independence_audit.md](reports/P4G_dataset_independence_audit.md), [P4G_information_sufficiency.md](reports/P4G_information_sufficiency.md), [P4G_controller_design.md](reports/P4G_controller_design.md), [P4G_offline_replay.md](reports/P4G_offline_replay.md), [P4G_live_evaluation.md](reports/P4G_live_evaluation.md).

**Phase 4-H result (archived; final training experiment of that line):** contrastive semantic-argument and clarification SFT from T3s43. Data came from a training-only synthetic domain; evaluation used an unseen dev domain and an unseen confirm domain (D-063).
- **In-family gain, three seeds:** confirm success **+32.2 pp** [+17.6, +47.1] and semantic-argument accuracy +32.9 pp.
- **Gates:** 11 of 12 pass; clarification (gate 2) fails as registered. Seed SD is 4–5 pp, above the registered 3 pp.
- **Little transfer to other task logic:** P4-F / P4-G confirm +3.5 pp, CIs include 0.
- **No material capability drift**; capability replay mattered (H1 without replay regresses).

Details: [P4H_final_comparison.md](reports/P4H_final_comparison.md).

**Methodology disclosure:** the base model's holdout results were observed (P1) before any Phase 2 decision. All Phase 2 choices used the dev split only, and the holdout was generated once, after selection.

## Quick start (CPU)

```bash
make setup              # uv venv (Python 3.11) with pinned requirements-cpu.txt
make dataset-download   # pinned revisions + sha256 manifests in data/manifests/ (~0.4 GB)
make dataset-audit      # -> results/P0_dataset_audit_stats.json
make test               # unit tests + data checks (data tests skip if data/raw is absent)
```

`Salesforce/xlam-function-calling-60k` is gated. Accept its terms on Hugging Face with the account whose token is in `~/.cache/huggingface/token` before running `dataset-download`.

## Phase 1 evaluation

```bash
make setup-bfcl         # official BFCL scorer (bfcl_eval @ gorilla 6ea5797) in .venv-bfcl
make splits-freeze      # one-time; frozen dev/holdout split (refuses to overwrite)
make prompts-render     # native + BFCL-official prompts with sha256 hashes
make scorer-validate    # custom vs official scorer on 43k synthetic cases
# GPU (gpu-node-1 only; opening a window stops the shared vLLM service and needs approval):
make gpu-deploy gpu-window-open baseline-smoke baseline-pilot baseline-full gpu-window-close
make baseline-fetch baseline-score   # -> results/P1_baseline_metrics.json, predictions, error CSV
```

## Phase 2 SFT

```bash
make dataset-prepare    # no-tool sources, cleaned/decontaminated pools, tokenized mixtures, confirm prompts
make test               # includes 17 token-level masking tests (needs the downloaded tokenizer)
make p2-deploy          # code, config, plans, mixtures -> gpu-node-1 (no GPU use)
# GPU windows (each stops the shared vLLM service, NEEDS APPROVAL; restored by trap + watchdog):
make sft-smoke sft-pilot sft-20k
make sft-eval           # dev ablation metrics + failure transitions
.venv/bin/python -I scripts/p2_final_compare.py   # pre-registered holdout + confirmatory comparison
```

## Phase 3 environment

```bash
make p3-tasks           # deterministic task datasets (pilot 80, full 1,074) + manifest
make environment-test   # environment unit tests + the 12 quality gates (oracle, negatives, determinism, isolation, ...)
make p3-prepare         # general-capability prompts, BFCL multi-turn export, executor-equivalence audit
make p3-deploy          # serving job + plans -> gpu-node-1 (no GPU use)
# GPU windows (each stops the shared vLLM service, NEEDS APPROVAL; restored by trap + watchdog):
make p3-window-pilot p3-window-full
make p3-eval            # metrics, transitions, BFCL multi-turn scoring, general-capability comparison
```

## Phase 4 GRPO

```bash
make p4-calibrate p4-data grpo-test   # reward calibration, pools + demonstrations, GRPO unit tests (CPU)
make p4-deploy                        # code, configs, pools, plans -> gpu-node-1 (no GPU use)
# GPU windows (each stops the shared vLLM service; restored by trap + watchdog, verified):
make p4-window-signal grpo-smoke grpo-pilot grpo-final
make grpo-eval                        # same-window paired comparisons -> results/P4_comparison.json
```

## Phase 4-E balanced Execution SFT + GRPO

```bash
python scripts/p4e_build_demos.py; python scripts/p4e_build_replay.py; python scripts/p4e_build_confirm.py   # data (CPU)
python scripts/p4e_reward_calibration.py                    # R4 calibration -> results/P4E_reward_metrics.json
# GPU windows (plans in scripts/gpu/plans/p4e_w*.plan; each stops the shared vLLM service, restored + verified):
bash scripts/p3_window_local.sh <name> <plan> <watchdog-min> <jobs>
python scripts/p4e_select_sft.py [--round 2]; python scripts/p4e_select_grpo.py    # dev selection
python scripts/p4e_make_final_plan.py ...; python scripts/p4e_final_compare.py ...  # final window -> results/P4E_comparison.json
```

## Phase 4-F invocation and termination calibration

```bash
python scripts/p4f_build_eval.py; python scripts/p4f_build_data.py      # frozen eval suites + corrective SFT data T1-T3 (CPU)
bash scripts/p3_window_local.sh w1 scripts/gpu/plans/p4f_w1.plan 200 scripts/gpu/plans/p4f_w1_jobs.txt   # SFT + dev evals
python scripts/p4f_select.py                                           # D-058 gates on dev -> results/p4f_runs/w1/selection.json
python scripts/p4f_make_final_plan.py m=ckpt ...                        # final-window plan
python scripts/p4f_final_compare.py --models ... --selected ... --pairs ref:new ...   # -> results/P4F_comparison.json
```

## Phase 4-G information-sufficiency controller (inference only)

```bash
python scripts/p4g_root_cause.py; python scripts/p4g_build_eval.py; python scripts/p4g_audit.py   # CPU analysis, new eval sets, audit
python scripts/p4g_offline_replay.py                                     # guard screening on recorded traces
bash scripts/p4g_window_local.sh w1 scripts/gpu/plans/p4g_w1.plan 150 scripts/gpu/plans/p4g_w1_jobs.txt   # policy + judge pair
python scripts/p4g_compare.py                                            # D-061 gates -> results/P4G_comparison.json
```

## Baseline — tool routing baseline (complete; code in `paper1-tool-routing/`)

```bash
python paper1-tool-routing/scripts/p1a_convert_audit.py   # P1-A: dataset audit + standard routing pool (CPU)
python paper1-tool-routing/scripts/p1b_build.py           # P1-B: frozen benchmark (train/dev/confirm, Paper 2 reservation)
python paper1-tool-routing/scripts/p1b_audit.py           # independence + shortcut audit
python paper1-tool-routing/scripts/p1c_baselines.py --emb data/processed/paper1/embeddings.npz   # CPU baselines
bash scripts/p4g_window_local.sh w1b scripts/gpu/plans/p1_w1b.plan 150 scripts/gpu/plans/p1_w1b_jobs.txt   # frozen LLM routers
python paper1-tool-routing/scripts/p1_compare.py          # -> results/P1_routing_comparison.json
# P1-E (D-069 / D-070): fresh sealed sets, calibration, interface factors, position, hybrid, cross-domain
python paper1-tool-routing/scripts/p1e_build.py           # fresh dev / confirm + label rules + audit packet
python paper1-tool-routing/scripts/p1e_xdomain.py         # authored cross-domain set
python paper1-tool-routing/scripts/p1e_items.py           # LLM suites (main, rot, ret_bm25, scale, latency, regress)
bash scripts/p4g_window_local.sh p1e_w1 scripts/gpu/plans/p1e_w1.plan 170 scripts/gpu/plans/p1e_w1_jobs.txt   # 1.5B window
python paper1-tool-routing/scripts/p1e_cpu.py --emb data/processed/paper1/embeddings.npz,data/processed/paper1/p1e_embeddings.npz
python paper1-tool-routing/scripts/p1e_analyze.py --split dev      # fit + select on dev only
python paper1-tool-routing/scripts/p1e_freeze.py                   # -> results/P1E_protocol_freeze.json (once)
python paper1-tool-routing/scripts/p1e_analyze.py --split confirm  # sealed outputs, verified against the freeze
python paper1-tool-routing/scripts/p1e_gates.py && python paper1-tool-routing/scripts/p1e_figures.py --split confirm
```

Reports:
- [research plan](reports/PAPER1_RESEARCH_PLAN.md)
- [dataset audit](reports/P1A_dataset_audit.md)
- [benchmark design](reports/P1B_benchmark_design.md)
- [independence audit](reports/P1B_independence_audit.md)
- [baselines](reports/P1C_baseline_results.md)
- [robustness](reports/P1D_routing_robustness.md)
- [production efficiency](reports/P1_production_efficiency.md)
- [progress report](reports/P1_progress_report.md)
- **P1-E:**
  - [evaluation independence](reports/P1E_evaluation_independence.md)
  - [label quality](reports/P1E_label_quality_audit.md)
  - [NO_CALL calibration](reports/P1E_nocall_calibration.md)
  - [native format](reports/P1E_native_format_analysis.md)
  - [position](reports/P1E_position_robustness.md)
  - [hybrid routing](reports/P1E_hybrid_routing.md)
  - [cross-domain](reports/P1E_cross_domain_generalization.md)
  - [accuracy / cost](reports/P1E_accuracy_cost_tradeoff.md)
  - [GPU execution](reports/P1E_gpu_execution.md)
  - [final comparison](reports/P1E_final_comparison.md)
  - [outline](reports/PAPER1_OUTLINE.md)
  - [limitations](reports/PAPER1_LIMITATIONS.md)

## Layout

| Path | Contents |
|---|---|
| `src/datasets/` | canonical schema and validator (`schema.py`), type normalization, source adapters (xLAM, Glaive, BFCL) |
| `src/training/` | assistant-only loss masking for the Qwen native template (`masking.py`); LoRA SFT trainer run on the GPU host (`sft_train.py`); multi-turn GRPO (`grpo/episode.py` token-level episodes, `grpo/loss.py`, `grpo_train.py`) |
| `src/evaluation/` | native Qwen tool-call parser (`parser.py`, lenient and BFCL-exact modes); scorer, metrics and error taxonomy (`scorer.py`); IFEval strict checks (`ifeval_lite.py`) |
| `src/environment/` | Phase 3 executable environment: `ToolEnv`, tool registry, synthetic world, task families, validators, rollout, replay |
| `src/rewards/` | raw reward components (`env_reward.py`) and the Phase 4 GRPO rewards R1–R3 and P4-E R4 (`grpo_reward.py`) |
| `src/inference/` | OpenAI-compatible completion client used by the Phase 3 drivers |
| `scripts/bfcl_mt/` | BFCL multi-turn: safe executor sidecar, entry export, official scoring with the safe executor |
| `scripts/` | downloads, audit, split freezing, prompt rendering, official-scorer bridge, scorer-validation suite, P1 evaluation |
| `scripts/gpu/` | vLLM generation and the GPU window procedure (open, watchdog, close, job runner, detached window orchestrator `p2_window.sh`, job plans) |
| `tests/` | schema, adapter, parser and scorer tests, plus real-data checks |
| `configs/` | `sft.yaml` (Phase 2, used); draft configs for later phases |
| `data/manifests/` | tracked provenance: repo, revision, license, sha256 per file; `derived/` holds the hashes of every training pool and tokenized mixture |
| `data/raw`, `data/processed`, `checkpoints/` | git-ignored |
| `reports/` | P0: [dataset audit](reports/P0_dataset_audit.md) (updated with xLAM), [infrastructure](reports/P0_infrastructure.md). P1: [baseline](reports/P1_baseline.md), [scorer validation](reports/P1_scorer_validation.md), [error analysis](reports/P1_error_analysis.md), [GPU execution](reports/P1_gpu_execution.md), [BFCL multi-turn investigation](reports/P1_bfcl_multiturn_investigation.md). P2: [dataset audit](reports/P2_dataset_audit.md), [loss masking](reports/P2_loss_masking.md), [SFT smoke](reports/P2_sft_smoke.md), [data ablation](reports/P2_data_ablation.md), [training](reports/P2_sft_training.md), [evaluation](reports/P2_sft_evaluation.md), [failure transitions](reports/P2_failure_transitions.md), [GPU execution](reports/P2_gpu_execution.md). P3: [environment design](reports/P3_environment_design.md), [task dataset audit](reports/P3_task_dataset_audit.md), [environment validation](reports/P3_environment_validation.md), [execution baseline](reports/P3_execution_baseline.md), [failure analysis](reports/P3_failure_analysis.md), [reward interface](reports/P3_reward_interface.md), [general-capability regression](reports/P3_general_capability_regression.md). P4: [reward calibration](reports/P4A_reward_calibration.md), [learning signal](reports/P4B_learning_signal.md), [GRPO implementation](reports/P4C_grpo_implementation.md), [training results](reports/P4D_training_results.md), [failure analysis](reports/P4_failure_analysis.md), [regression analysis](reports/P4_regression_analysis.md), [GPU execution](reports/P4_gpu_execution.md) |
| `paper1-tool-routing/` | Paper 1: `routing/` (router interface and metrics `core.py`, non-LLM baselines, LLM router and robustness variants, embedding cache), `scripts/` (P1-A to P1-D) |
| `results/` | tracked metrics (aggregates only; per-item outputs under `results/*_runs/` are git-ignored) |

## Canonical sample

```json
{
  "sample_id": "example-001",
  "source": "dataset_name",
  "task_type": "single_step",
  "messages": [{"role": "user", "content": "Find the current status of order 123"}],
  "tools": [{"name": "get_order_status", "description": "Retrieve order status",
             "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}},
                            "required": ["order_id"]}}],
  "expected_tool_calls": [{"name": "get_order_status", "arguments": {"order_id": "123"}}],
  "argument_options": null,
  "alternative_tool_calls": null,
  "order_sensitive": false,
  "metadata": {}
}
```

- `task_type` is one of `single_step | parallel | multi_step | no_tool | multi_turn`.
- `argument_options` lists every acceptable value per argument and whether the argument may be omitted.
- `alternative_tool_calls` lists other complete valid answers.

`validate_sample()` checks the structure first. It then checks that each call names a provided tool, that required arguments are present and no undeclared ones appear, and that the values validate against the tool's JSON Schema.

## Rules this project follows

- Only `gpu-node-1` is used, and existing services are stopped only with approval.
- No private data, paid APIs or real external tool actions.
- Benchmark answers are never used for training. Holdouts are frozen before training.
- Negative results are reported. Pushes happen only when authorized.
