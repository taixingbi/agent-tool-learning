# Paper 1 — Tool Routing Post-Training with SFT and GRPO (active)

**Formerly "Paper 2"** (D-072).

**Question:** can specialized post-training improve a small LLM's routing accuracy, NO_CALL decisions and generalization?

**Model:** Qwen2.5-1.5B-Instruct @ 989aa79, with frozen Qwen2.5-7B-Instruct as a reference.

**Task:** strictly single-decision routing. Request + candidate tools (names, descriptions, Tool IDs) → exactly `NO_CALL` or one candidate Tool ID. No arguments, execution, multi-step agents or answers.

| Arm | Start | Training |
|---|---|---|
| A | base | none |
| B | base | LoRA SFT |
| C | base | GRPO |
| D | selected SFT checkpoint | GRPO |

## Layout

| Path | Contents |
|---|---|
| `data/` | dataset build (`pt_build.py`) and audit (`pt_audit.py`) → `data/processed/pt/` (gitignored), freeze record `data/manifests/derived/pt_bench.json` |
| `train/` | SFT data preparation (`pt_make_sft.py`) and the single-turn routing GRPO trainer (`grpo_routing.py`); SFT itself uses `src/training/sft_train.py` |
| `eval/` | vLLM evaluation with sealed test outputs (`pt_eval.py`), checkpoint selection (`pt_select.py`), analysis (`pt_analyze.py`) |
| `configs/` | frozen SFT / GRPO configurations |

**Reports:**
- [PT_research_plan.md](../reports/PT_research_plan.md)
- [PT_dataset_audit.md](../reports/PT_dataset_audit.md)
- [PT_evaluation_protocol.md](../reports/PT_evaluation_protocol.md)
- [PT_sft_results.md](../reports/PT_sft_results.md)
- [PT_grpo_results.md](../reports/PT_grpo_results.md)
- [PT_comparison.md](../reports/PT_comparison.md)
- [PT_progress_report.md](../reports/PT_progress_report.md)

## Methodological phase (experiment index, D-084 to D-089)

| Step | Decision | Report(s) | Status |
|---|---|---|---|
| N1 literature, failure mechanisms, registered gates | D-084 | [PT_N1_literature_review](../reports/PT_N1_literature_review.md), [PT_N1_failure_mechanisms](../reports/PT_N1_failure_mechanisms.md), [PT_N1_method_proposal](../reports/PT_N1_method_proposal.md) | done |
| N2 hard-negative data, splits, audit | D-085 | [PT_N2_dataset_construction](../reports/PT_N2_dataset_construction.md), [PT_N2_contamination_audit](../reports/PT_N2_contamination_audit.md) | done (audit passes) |
| N3 SFT pilots (hard-negative, control, curriculum) | D-086 | [PT_N3_sft_pilot_results](../reports/PT_N3_sft_pilot_results.md) | done |
| N4 GRPO pilots (uniform, dynamic sampling, anchoring) | D-087 / D-088 | [PT_N4_grpo_pilot_results](../reports/PT_N4_grpo_pilot_results.md), [PT_N4_learning_signal_analysis](../reports/PT_N4_learning_signal_analysis.md) | done; **NO-GO** |
| N5 / N6 comparison, decision, follow-up | D-086 / D-088 | [PT_N5_controlled_comparison](../reports/PT_N5_controlled_comparison.md), [PT_N5_research_decision](../reports/PT_N5_research_decision.md), [PT_N6_followup_plan](../reports/PT_N6_followup_plan.md) | done |
| N7 decision-decoupling diagnostics (CPU) | D-089 | [PT_N7A](../reports/PT_N7A_decision_diagnostics.md), [PT_N7B protocol](../reports/PT_N7B_matched_call_rate_protocol.md), [PT_N7C](../reports/PT_N7C_literature_novelty_review.md), [PT_N7D](../reports/PT_N7D_decoupled_learning_proposal.md) (superseded), [PT_N7 decision](../reports/PT_N7_research_decision.md) (superseded) | done |
| N7-B inference window, matched call rates, combined routers, large-K analysis | D-090 / D-091 | [inference](../reports/PT_N7B_inference_results.md), [matched call rate](../reports/PT_N7_matched_call_rate_analysis.md), [combined routers](../reports/PT_N7_decoupled_router_comparison.md), [large K](../reports/PT_N7_large_candidate_failure_analysis.md) | done; **NO-GO** for decoupling |
| N8 confirmation set, gap review, proposals, decision, manuscript evidence | D-090 / D-091 | [confirm2 audit](../reports/PT_N8_confirmation_dataset_audit.md), [gap review](../reports/PT_N8_research_gap_review.md), [proposals](../reports/PT_N8_method_proposal.md), [decision](../reports/PT_N8_research_decision.md), [evidence](../reports/PT_manuscript_evidence_update.md) | confirm2 sealed, unevaluated; discrimination pilot awaiting approval |
| N9 semantic tool discrimination: literature, controlled-density data, E1 / E1w / E2 / E3 methodology, controls, feasibility, evaluation, preregistered pilot, decision | D-092 | [N9-A](../reports/PT_N9A_literature_novelty_review.md), [N9-B](../reports/PT_N9B_distractor_density_dataset.md), [N9-C](../reports/PT_N9C_training_methodology.md), [N9-D](../reports/PT_N9D_experimental_controls.md), [N9-E](../reports/PT_N9E_technical_feasibility.md), [N9-F](../reports/PT_N9F_evaluation_protocol.md), [N9-G](../reports/PT_N9G_preregistered_pilot_plan.md), [decision](../reports/PT_N9_research_decision.md) | prepared (CPU); **paused** (D-093) |
| Unified Tool Routing Benchmark: policy, inventory, UTRB-v1, contamination, registry, coverage, comparison, inference plan, N9 reassessment | D-093 | [benchmark dir](benchmark/README.md), [inventory](../reports/PT_unified_dataset_inventory.md), [design](../reports/PT_unified_benchmark_design.md), [contamination](../reports/PT_unified_contamination_audit.md), [registry](../reports/PT_unified_model_registry.md), [coverage](../reports/PT_unified_prediction_coverage.md), [comparison](../reports/PT_unified_comparison.md), [inference plan](../reports/PT_unified_inference_plan.md), [N9 reassessment](../reports/PT_N9_reassessment.md) | done (CPU) |
| UTRB-v1 completion: missing inference (window, 7B, Kimi, CPU baselines), unified joint + forced tables, frontier, efficiency, failure analysis, N9 reassessment, confirm2 plan | D-094 | [comparison](../reports/PT_unified_comparison.md), [inference](../reports/PT_unified_inference_results.md), [frontier](../reports/PT_unified_frontier_comparison.md), [efficiency](../reports/PT_unified_efficiency_analysis.md), [failures](../reports/PT_unified_failure_analysis.md), [confirm2 plan](../reports/PT_final_confirmation_plan.md), [evidence v0.3](manuscript/paper1_evidence_update_v0.3_2026-12-26.md) | done |
| Final confirmation on confirm2 (frozen methods, one evaluation) | D-095 | [results](../reports/PT_final_confirmation_results.md), [plan](../reports/PT_final_confirmation_plan.md), [evidence v0.4](manuscript/paper1_evidence_update_v0.4_2026-12-26.md) | done |

## Skill-first preparation (experiment index, D-096)

| Step | Decision | Report(s) | Status |
|---|---|---|---|
| S0 literature, skill definition, gaps, designs, dataset audit, Paper 2 foundations | D-096 | [S0_research_decision](../reports/S0_research_decision.md) (index of all eleven S0 reports) | done (CPU only) |
| S0 pool audit (unused-request inventory for a future confirm3) | D-096 | [S0_dataset_and_contamination_plan](../reports/S0_dataset_and_contamination_plan.md); `skills/s0_pool_audit.py`; `results/S0_pool_audit.json` | done |
| S1-A confirm3 (built, audited, **sealed**; 440 requests) | D-097 | [S1A_confirm3_dataset_audit](../reports/S1A_confirm3_dataset_audit.md) | done; **not evaluated** (separate approval) |
| S1-B preregistration and freeze (E0–E7, criteria, power) | D-097 | [S1B_preregistered_pilot](../reports/S1B_preregistered_pilot.md) | done |
| S1-C skill optimization (200 selected tools; L3 169 / L1 194 / L2 197 modified) | D-097 | [S1C_skill_optimization_results](../reports/S1C_skill_optimization_results.md) | done |
| S1-D–F unified comparison, interference, skills vs post-training | D-097 | [S1D](../reports/S1D_unified_comparison.md), [S1E](../reports/S1E_skill_interference_analysis.md), [S1F](../reports/S1F_skill_vs_post_training.md) | done (screening) |
| S1 cost and decision | D-097 | [S1_cost_and_efficiency](../reports/S1_cost_and_efficiency.md), [S1_research_decision](../reports/S1_research_decision.md) | **NO-GO** for expanding skill optimization |
| S2 agent-side routing prompt / skill: literature, definition, gaps, pilot design, interference plan, Paper 2 direction | D-098 | [S2_research_decision](../reports/S2_research_decision.md) (index of all seven S2 reports) | done (CPU only); **pilot awaiting approval** |
| S2 one-window pilot: agent-side prompts P0–P4 / P4-flat × base / SFT on UTRB-v1 | D-099 | [S2R_pilot_results](../reports/S2R_pilot_results.md), [S2R_research_decision](../reports/S2R_research_decision.md) | done; **NO-GO** |
| S3 model capability: the six frozen S2 prompts on the shared Qwen2.5-7B (inference only) vs the S2 1.5B cells | D-100 | [S3_cross_model_prompt_transfer](../reports/S3_cross_model_prompt_transfer.md), [S3_research_decision](../reports/S3_research_decision.md) | done; **outcome B** (no gain; less harm than 1.5B) |
| S4 model-specific prompt optimization on the shared 7B (7B as optimizer; Q1, Q2, gated Q3, Q-Control, P0-Cal, P3-Transfer) | D-101 | [S4_prompt_optimization_history](../reports/S4_prompt_optimization_history.md), [S4_validation_and_regression_results](../reports/S4_validation_and_regression_results.md), [S4_research_decision](../reports/S4_research_decision.md) | done; **NO-GO** (no accepted edit; NO_CALL gains = propensity) |
| E2 established optimizer (GEPA 0.1.4, 7B reflector, one configuration) | D-103 | [E2_GEPA_research_decision](../reports/E2_GEPA_research_decision.md) | done; **NO-GO** for the tested configuration (registered arm = P0; template defect disclosed) |
| E1 one-time confirmation on confirm3 (10 arms, 2,200 items) | D-104 | [E1_research_decision](../reports/E1_research_decision.md) | done; input-side null confirmed; confirm3 **spent** |
| Final audit and completion: automated data-quality audit, frozen post hoc sensitivity, claim robustness, evidence matrix, errata, manuscript v1.2, reproducibility | D-105 | [F1](../reports/F1_automated_data_quality_audit.md), [F2](../reports/F2_statistical_sensitivity_analysis.md), [F3](../reports/F3_claim_robustness_analysis.md), [F4](../reports/F4_final_evidence_matrix.md), [decision](../reports/PAPER1_FINAL_RESEARCH_DECISION.md) | done (CPU); **Paper 1 experiments and manuscript complete**; human annotation declined by the owner (not performed) |
| ACL extension, Tier 1: literature / venue audit, family-disjoint split + sealed holdout, Granite cross-family preregistration, leakage audit, post hoc strict-subset reanalysis, decision | D-106 | [ACL-0](../reports/ACL0_literature_and_novelty_audit.md), [ACL-1 prereg](../reports/ACL1_preregistration.md), [ACL-2](../reports/ACL2_cross_model_generalization.md), [ACL-3](../reports/ACL3_unseen_tool_generalization.md), [ACL-4 decision](../reports/ACL4_research_decision.md) | preregistered and frozen; **GPU experiments not run** (gpu-node-2 fault); CONDITIONAL GO |
| ACL Tier 1 execution: Granite + Qwen M0–M4, seeds 42 / 43, one gpu-node-1 window; registered analysis of the sealed holdout (now spent); hard-negative and threshold analyses | D-107 | [ACL-2](../reports/ACL2_cross_model_generalization.md), [ACL-3 tools](../reports/ACL3_unseen_tool_generalization.md), [ACL-3 families](../reports/ACL3_unseen_family_generalization.md), [ACL-4 results](../reports/ACL4_unified_results.md), [decision](../reports/ACL4_research_decision.md) | done; P1 P2 P3 P5 supported, P4 inconclusive, P6 below +3 pp; CONDITIONAL GO for Tier 2 |
| ACL Tier 2: external benchmarks (BFCL v4 single-turn, When2Call test, MetaTool Task 2), frozen D-107 adapters E0–E5 both families, contamination audit, one gpu-node-1 inference window; registered analysis (test splits now spent) | D-108 | [results](../reports/ACL5_external_benchmark_results.md), [call decision](../reports/ACL5_call_decision_analysis.md), [tool discrimination](../reports/ACL5_tool_discrimination_analysis.md), [threshold transfer](../reports/ACL5_threshold_transfer.md), [statistics](../reports/ACL5_statistical_analysis.md), [decision](../reports/ACL5_research_decision.md) | done; H1 partially supported, H2 inconclusive, H3 not supported, H4 partially supported, H5 supported; CONDITIONAL GO for Tier 3 |
| ACL Tier 3: corrected model-specific GEPA (2 seeds × 2 families), new sealed ACL-6 holdout (semantic-clean primary), prevalence / conditional shift, matched call rate, thresholds, hidden regressions; one gpu-node-1 inference window | D-109 | [GEPA results](../reports/ACL6_corrected_GEPA_results.md), [optimization history](../reports/ACL6_prompt_optimization_history.md), [distribution shift](../reports/ACL6_distribution_shift_analysis.md), [matched rate](../reports/ACL6_matched_call_rate_analysis.md), [thresholds](../reports/ACL6_threshold_robustness.md), [hidden regressions](../reports/ACL6_hidden_regressions.md), [statistics](../reports/ACL6_statistical_analysis.md), [unified](../reports/ACL6_unified_results.md), [decision](../reports/ACL6_research_decision.md) | done; H1 not supported, H2–H6 supported; GO for ACL manuscript preparation (restricted claims); holdout spent |
| D-110: independent benchmark (API-Bank, routing-only), fresh holdout (ACL-7), third family at 7B (OLMo 2 LoRA, D-107 recipe), exploratory full-FT vs LoRA; four gpu-node-1 windows | D-110 | [audit](../reports/D110_independent_benchmark_audit.md), [cross-model](../reports/D110_cross_model_generalization.md), [full FT](../reports/D110_full_finetuning_vs_lora.md), [statistics](../reports/D110_statistical_analysis.md), [decision](../reports/D110_research_decision.md), [final report](../reports/D110_final_report.md) | done; H1 and H2 supported on both sets in all families; H3 partially supported; GO for manuscript preparation (narrowed claims) |
| D-111: routing GRPO (LoRA, Qwen2.5-1.5B) from base / standard SFT / hard-negative SFT; cost-sensitive reward via dev gate; R0 ablation; seed-43 replication; fresh holdout ACL-8; one gpu-node-1 window | D-111 | [audit](../reports/D111_existing_grpo_audit.md), [preregistration](../reports/D111_preregistration.md), [reward](../reports/D111_reward_analysis.md), [cost](../reports/D111_intervention_cost_comparison.md), [evidence update](../reports/D111_manuscript_evidence_update.md), [decision](../reports/D111_research_decision.md), [final report](../reports/D111_final_report.md) | done; GRPO from SFT starts is a call-threshold shift (no discrimination gain); from HN-SFT it trades missed for false calls (a mirror-image hidden regression); from base +3.2 pp forced choice; GO to finalize Paper 1 |

