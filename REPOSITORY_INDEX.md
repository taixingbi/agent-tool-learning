# Repository index

Repository: `agent-tool-lab` (formerly `grpo-tool-calling`, renamed `agent-tool-learning` on 2026-12-30, D-112; renamed `agent-tool-lab` on 2027-01-01). Paper 1 is Offline Tool Routing Optimization; Paper 2 is Online Continual Learning for Tool Routing. Old-name paths that remain on purpose are listed in [reports/MIGRATION_MAP.md](reports/MIGRATION_MAP.md#repository-rename-d-112-2026-12-30).

| Research unit | Status | Index | Code | Reports | Results | Decisions |
|---|---|---|---|---|---|---|
| **Paper 1 (working, D-096 / D-097) — Skill optimization vs model post-training** | **S1 done (tool descriptions: NO-GO); S2 one-window pilot done (agent-side prompts: NO-GO); S3 done (7B transfer: outcome B); S4 done (7B-specific optimization: NO-GO); manuscript v1.0 drafted (D-102); E2 GEPA baseline done (NO-GO for the tested configuration, D-103); E1 confirm3 done (input-side null confirmed; confirm3 spent, D-104); manuscript v1.1; D-105 final audit, sensitivity and manuscript v1.2: experiments and manuscript COMPLETE (human annotation declined by the owner); D-106 ACL extension: Tier 1 preregistered and frozen, not run (GPU fault)** | [manuscript v1.2](paper1-post-training/manuscript/v1.2_2026-12-28/README.md), [manuscript v1.1](paper1-post-training/manuscript/v1.1_2026-12-28/README.md), [manuscript v1.0](paper1-post-training/manuscript/v1.0_2026-12-27/README.md), [E2 supplement](paper1-post-training/manuscript/v1.1_E2_supplement_2026-12-27/README.md) | `paper1-post-training/skills/` | `reports/S0_*.md`, `reports/S1*.md` | `results/S0_pool_audit.json`, `results/S1*.json`, `results/S2*.json`, `results/S3*.json`, `results/S4*.json`, `results/E2*.json` | D-096 to D-103 |
| **Paper 2 (working, D-096) — Continual skill learning** | literature only | [reports/S0_paper2_continual_skill_learning.md](reports/S0_paper2_continual_skill_learning.md) | — | `reports/S0_paper2_continual_skill_learning.md` | — | D-096 |
| Paper 1 post-training study (SFT, GRPO; the post-training half of the skill comparison) | complete (D-095) | [paper1-post-training/README.md](paper1-post-training/README.md) | `paper1-post-training/` (imports `paper1-tool-routing/routing/` read-only; reuses `src/training/sft_train.py`, `src/training/grpo/loss.py`) | `reports/PT_*.md` | `results/PT_*.json`; per-run outputs in `results/pt_runs/` (gitignored) | D-072 onward |
| Baseline — Tool Routing Baseline | complete | [baseline/README.md](baseline/README.md) | `paper1-tool-routing/` | `reports/P1*_*.md`, `reports/PAPER1_*.md`, [BASELINE_final_summary.md](reports/BASELINE_final_summary.md) | `results/P1_*.json`, `results/P1E_*.json` | D-065, D-066, D-068 to D-071 |
| Paper 2 — Online Continual Learning | planned | [paper2-online-continual-learning/README.md](paper2-online-continual-learning/README.md) | — | [PAPER2_roadmap.md](reports/PAPER2_roadmap.md) | — | — |
| Paper 2 — Learning from verified self-correction (P2-001 to P2-004) | detection works; evidence helps a 7B agent repair parameters, but a stronger model's own answer is better; offline training not started | [paper2-continual-learning/README.md](paper2-continual-learning/README.md) | — | [P2-003](paper2-continual-learning/reports/P2_003_final_report.md), [P2-002](paper2-continual-learning/reports/P2_002_final_report.md), [P2-001](paper2-continual-learning/reports/P2_001_final_report.md) | — | — |
| Historical Agent Execution Research (Phases 0–4H) | archived | [archive/historical-agent-execution/README.md](archive/historical-agent-execution/README.md) | `src/`, `scripts/p1_*`–`p4h_*`, `configs/` | `reports/P0_*` … `P4H_*` | `results/` (phase files) | D-001 to D-064, D-067 |

**Shared infrastructure:**

| Path | Contents |
|---|---|
| `scripts/gpu/` | window drivers, serving, embedding |
| `scripts/p4g_window_local.sh` | workstation side of a GPU window |
| `scripts/check_artifacts.py` | publication guard |
| `src/inference/` | vLLM client |
| `tests/` | all units |

**Data:**
- `data/raw/` (sources, gitignored)
- `data/processed/` (derived, gitignored)
- `data/manifests/` (committed hashes and counts)

**Naming history:** [reports/MIGRATION_MAP.md](reports/MIGRATION_MAP.md).

## External repository

`bedrock-runtime` (private; canonical name; `benchmark-bedrock` appears to be its former name): the Bedrock Converse runtime and benchmarks. `benchmarks/tool_routing/` runs a frozen Bedrock model on the Baseline P1-B benchmark, importing the prompt, scorer and frozen data from this repository (D-080).

## Paper 1 evaluation round PT-F (D-081)

| Item | Path |
|---|---|
| Reports | `reports/PT_F1_frontier_paired_comparison.md` (protocol + blocker), `PT_F2_candidate_scalability.md`, `PT_F3_automated_failure_analysis.md`, `PT_F4_accuracy_latency_cost.md`, `PT_final_evidence_summary.md`, `PT_manuscript_outline.md` |
| Results | `results/PT_F_comparison.json` (aggregates), `results/PT_F2_scale_audit.json` |
| Code | `paper1-post-training/data/pt_f2_scale_audit.py`, `pt_f_items.py`; `paper1-post-training/eval/pt_f_analyze.py` |
| Figures | `reports/figures/pt_f_scalability.svg`, `pt_f_accuracy_cost.svg` |
| Deferred audit | `paper1-post-training/annotation/pt_f_flags.json` (ids only) |
| Manuscript | `paper1-post-training/manuscript/archive/paper1_draft_v0.1_2026-12-25.md` (archived v0.1), `paper1-post-training/manuscript/paper1_research_update_v0.2_2026-12-26.md` (research update, not a draft) |

## Paper 1 methodological phase N1–N8 (D-084 to D-091)

| Item | Path |
|---|---|
| Reports | `reports/PT_N1_literature_review.md`, `PT_N1_failure_mechanisms.md`, `PT_N1_method_proposal.md`, `PT_N2_dataset_construction.md`, `PT_N2_contamination_audit.md`, `PT_N3_sft_pilot_results.md`, `PT_N4_grpo_pilot_results.md`, `PT_N4_learning_signal_analysis.md`, `PT_N5_controlled_comparison.md`, `PT_N5_research_decision.md`, `PT_N6_followup_plan.md`, `PT_N7A_decision_diagnostics.md`, `PT_N7B_matched_call_rate_protocol.md`, `PT_N7C_literature_novelty_review.md`, `PT_N7D_decoupled_learning_proposal.md` (superseded), `PT_N7_research_decision.md` (superseded), `PT_N7B_inference_results.md`, `PT_N7_matched_call_rate_analysis.md`, `PT_N7_decoupled_router_comparison.md`, `PT_N7_large_candidate_failure_analysis.md`, `PT_N8_confirmation_dataset_audit.md`, `PT_N8_research_gap_review.md`, `PT_N8_method_proposal.md`, `PT_N8_research_decision.md`, `PT_manuscript_evidence_update.md` |
| Code | `paper1-post-training/data/pt_n2_build.py`, `pt_n2_audit.py`; `train/pt_n2_make_inputs.py`; `eval/pt_n1_failure.py`, `pt_n_analyze.py`, `pt_n_figures.py`, `pt_n4g_analyze.py` (GRPO pilot, D-087), `pt_n4g_posthoc.py` (post-hoc threshold check, D-088); `train/grpo_routing.py` (`--gen-chunk`, `--preflight`, group-type logging); `scripts/gpu/pt_n4g_preflight.sh`; plans `scripts/gpu/plans/pt_n4.plan`, `pt_n4g.plan` (+ `_jobs.txt`); tests `tests/test_pt_n4g.py`; N7: `eval/pt_n7a_diagnostics.py`, `eval/pt_n7_figures.py`, `pt_eval.py --forced-only/--only-label/--nocall-seq` (prepared), plans `scripts/gpu/plans/pt_n7b.plan` (+ `_jobs.txt`, not launched), tests `tests/test_pt_n7.py`; N7-B / N8: `eval/pt_n7b_logprob_check.py`, `eval/pt_n7b_analyze.py` (`--select` freeze), `eval/pt_n7e_large_k.py`, `eval/pt_n7b_figures.py`, `data/pt_n8_build.py`, `data/pt_n8_audit.py`, `data/pt_n8_power.py`; `pt_eval.py` refuses `data/processed/pt/n8` without `PT_N8_CONFIRM_APPROVED=1` |
| Configs | `paper1-post-training/configs/pt_n3_sft.yaml`, `pt_n4_grpo_{uni,dyn,anchor}.yaml` |
| Results | `results/PT_N1_failure_mechanisms.json`, `PT_N2_audit.json`, `PT_N_freeze.json`, `PT_N_comparison.json`, `PT_N4G_freeze.json`, `PT_N4G_comparison.json`, `PT_N4G_posthoc_threshold.json` (post-hoc), `PT_N7A_diagnostics.json`, `PT_N7B_freeze.json`, `PT_N7B_analysis.json`, `PT_N7E_large_k.json`, `PT_N8_audit.json`, `PT_N8_power.json` |
| Figures | `reports/figures/pt_n_*.svg`, `pt_n4g_{tool_acc_vs_k,nocall_acc_vs_k,signal,reward,dev_vs_gpu_time}.svg`, `pt_n7_{call_rate_vs_accuracy,transitions,tool_vs_nocall,error_by_k,decoupled_architecture}.svg`, `pt_n7b_{matched_call_rate,call_pr,risk_coverage,forced_choice_vs_k,calibration_vs_posttraining,combined_router,large_k_failure}.svg` |
| Manifests | `data/manifests/derived/pt_n2.json`, `pt_n2_inputs.json`, `pt_n4g.json` (window n4g: start / adapter / pool / code hashes, selections), `pt_n7b.json` (window n7b: checkpoint hashes, requests, downtime), `pt_n8.json` (N2-confirm2 build; data gitignored and sealed) |

## Paper 1 Unified Tool Routing Benchmark (D-093)

| Item | Path |
|---|---|
| Canonical directory | `paper1-post-training/benchmark/`: README (policy, protocols, metrics, reproduction), `manifests/utrb_v1.json` (primary benchmark), `manifests/human_validation_packet.json` (deferred), `registry/models.json`, `registry/predictions.json`, `tables/*.md` |
| Code | `paper1-post-training/benchmark/utrb_{common,audit,build,registry,coverage,compare,quality,validate,tables}.py`; tests `tests/test_utrb.py` |
| Results | `results/UTRB_inventory.json`, `UTRB_contamination.json`, `UTRB_coverage.json`, `UTRB_comparison.json`, `UTRB_quality.json` |
| Reports | `reports/PT_unified_dataset_inventory.md`, `PT_unified_benchmark_design.md`, `PT_unified_contamination_audit.md`, `PT_unified_model_registry.md`, `PT_unified_prediction_coverage.md`, `PT_unified_comparison.md`, `PT_unified_inference_plan.md`, `PT_N9_reassessment.md` |
| GPU | `scripts/gpu/plans/utrb_w1.plan` (+ `_jobs.txt`; executed D-094) |
| D-095 final confirmation | freeze `results/PT_confirm2_freeze.json` (+ `_addendum.json`); analysis `results/PT_confirm2_analysis.json`; code `paper1-post-training/benchmark/confirm2_{freeze,analyze,figures}.py`; plan `scripts/gpu/plans/confirm2_w1.plan` (+ `_jobs.txt`); figure `reports/figures/confirm2_primary.svg`; report `reports/PT_final_confirmation_results.md`; manuscript `paper1_evidence_update_v0.4_2026-12-26.md`; manifest `data/manifests/derived/pt_n8_confirm2_file.json`; Kimi run `bedrock-runtime/results/tool_routing/20261226T155603Z-57d126` (sanitized aggregates) |
| D-094 completion | code `utrb_{cpu_baselines,embed_cpu,efficiency,failures,figures}.py`; results `results/UTRB_efficiency.json`, `UTRB_failures.json`; manifests `utrb_v1_supplementary.json`, `utrb_embeddings.json`; tables `utrb_v1_{primary,forced_choice,multiseed,efficiency}.md`; figures `reports/figures/utrb_*.svg`; reports `PT_unified_inference_results.md`, `PT_unified_frontier_comparison.md`, `PT_unified_efficiency_analysis.md`, `PT_unified_failure_analysis.md`, `PT_final_confirmation_plan.md`; manuscript `paper1-post-training/manuscript/paper1_evidence_update_v0.3_2026-12-26.md`; Kimi run in the bedrock-runtime repo (`results/tool_routing/20261226T142833Z-380984`, sanitized aggregates only) |

## Paper 1 N9: semantic tool discrimination (D-092, prepared; not run)

| Item | Path |
|---|---|
| Reports | `reports/PT_N9A_literature_novelty_review.md`, `PT_N9B_distractor_density_dataset.md`, `PT_N9C_training_methodology.md`, `PT_N9D_experimental_controls.md`, `PT_N9E_technical_feasibility.md`, `PT_N9F_evaluation_protocol.md`, `PT_N9G_preregistered_pilot_plan.md`, `PT_N9_research_decision.md` |
| Data code | `paper1-post-training/data/pt_n9_build.py` (seed 92001), `pt_n9_relations.py` (rule-based functional relations), `pt_n9_audit.py`; data in `data/processed/pt/n9/` (gitignored; `diag.jsonl` sealed until the freeze) |
| Training | `paper1-post-training/train/pt_n9_losses.py` (packed teacher-forced scoring, softmax CE), `pt_n9_train.py`, `pt_n9_make_inputs.py`; configs `paper1-post-training/configs/pt_n9_{e1,e1w,e2,e3}.yaml` |
| Evaluation | `paper1-post-training/eval/pt_n9_score.py`, `pt_n9_pack_check.py`, `pt_n9_power.py`, `pt_n9_analyze.py` (`--select` freeze, registered analysis); `pt_eval.py` (N9 splits; refuses `pt/n9/diag` without `PT_N9_DIAG_COLLECT=1`) |
| GPU (not launched) | `scripts/gpu/pt_n9_preflight.sh`; plans `scripts/gpu/plans/pt_n9_w1.plan`, `pt_n9_w2.plan`, `pt_n9_w3.plan` (+ `_jobs.txt`) |
| Results / manifests | `results/PT_N9_audit.json`, `PT_N9_power.json`, `PT_N9_confirm2_exclusions.json`; `data/manifests/derived/pt_n9.json`, `pt_n9_inputs.json` |
| Tests | `tests/test_pt_n9.py` (needs torch + transformers; the node pins transformers 4.57.6) |

## S0: skill-first roadmap preparation (D-096)

| Item | Path |
|---|---|
| Reports | `reports/S0_skill_optimization_literature_review.md`, `S0_related_work_comparison_matrix.md`, `S0_skill_definition_and_scope.md`, `S0_research_gap_analysis.md`, `S0_cross_model_transfer_design.md`, `S0_skill_interference_analysis_plan.md`, `S0_controlled_experiment_design.md`, `S0_production_routing_architecture.md`, `S0_dataset_and_contamination_plan.md`, `S0_paper2_continual_skill_learning.md`, `S0_research_decision.md` |
| Code | `paper1-post-training/skills/s0_pool_audit.py` (CPU; counts only) |
| Results | `results/S0_pool_audit.json` |
| Tests | `tests/test_s0.py` |

## S1: minimum skill-optimization pilot (D-097)

| Item | Path |
|---|---|
| Reports | `reports/S1A_confirm3_dataset_audit.md`, `S1B_preregistered_pilot.md`, `S1C_skill_optimization_results.md`, `S1D_unified_comparison.md`, `S1E_skill_interference_analysis.md`, `S1F_skill_vs_post_training.md`, `S1_cost_and_efficiency.md`, `S1_research_decision.md` |
| Code | `paper1-post-training/skills/`: `s1_common.py`, `s1a_build.py`, `s1a_embed.py`, `s1a_audit.py`, `s1b_power.py`, `s1b_freeze.py`, `s1c_select.py`, `s1c_kimi.py`, `s1d_render.py`, `s1_analyze.py` (registered), `s1_posthoc.py` (exploratory), `s1_tables.py`; `scripts/s1_window_jobs.sh` |
| Skill libraries | `paper1-post-training/skills/libraries/` (`selection.json`, `L1.json`, `L2.json`, `L3.json`, `generation_summary.json`) |
| Window | `scripts/gpu/plans/s1_w1.plan`, `s1_w1_jobs.txt` |
| Data (gitignored) | `data/processed/pt/s1/`: `sealed/confirm3.jsonl` (sealed), `s1_opt.jsonl`, `s1_val.jsonl`, `items/`, `kimi_history.jsonl`; manifest `data/manifests/derived/pt_s1.json` |
| Results | `results/S1A_confirm3_audit.json`, `S1B_power.json`, `S1B_freeze.json`, `S1_analysis.json`, `S1_posthoc.json`, `S1_bedrock_ledger.json`; per-item predictions in `results/pt_runs/s1/` (gitignored) |
| Tests | `tests/test_s1.py` |

## S2: agent-side routing prompt and skill optimization (D-098; preparation only)

| Item | Path |
|---|---|
| Reports | `reports/S2_agent_prompt_literature_review.md`, `S2_routing_skill_definition.md`, `S2_research_gap_analysis.md`, `S2_pilot_design.md`, `S2_instruction_interference_plan.md`, `S2_paper2_direction.md`, `S2_research_decision.md` |
| Code | `paper1-post-training/skills/s2_prompt.py` (system-message-only renderer, skill assembly, catalogue hashes; CPU) |
| Results | `results/S2_catalogue_hashes.json` |
| Tests | `tests/test_s2.py` |

## S2 one-window pilot (D-099)

| Item | Path |
|---|---|
| Reports | `reports/S2_pilot_run_registration.md`, `S2R_pilot_results.md`, `S2R_research_decision.md` |
| Code | `paper1-post-training/skills/`: `s2a_build.py`, `s2_gen.py`, `s2_kimi_call.py`, `s2_loop.py`, `s2_analyze.py`, `s2b_freeze.py`; `pt_eval.py --system-file`; `scripts/s2_window_jobs.sh`; plans `scripts/gpu/plans/s2_w1.plan`, `s2_w1_jobs.txt` |
| Prompts (agent-side, tracked) | `paper1-post-training/skills/prompts/` (P0–P4, P4flat, P1_skill / P4_skill, P4_versions, generation_log) |
| Data (gitignored) | `data/processed/pt/s2/` (O2, V2, O2m, V2g, kimi_history); manifest `data/manifests/derived/pt_s2.json` |
| Results | `results/S2A_data_audit.json`, `S2B_freeze.json`, `S2B_freeze_addendum.json`, `S2_analysis.json`, `S2_bedrock_ledger.json`; predictions in `results/pt_runs/s2/` (gitignored) |

## S3: model capability and agent-side prompt transfer (D-100)

| Item | Path |
|---|---|
| Reports | `reports/S3_model_capability_preregistration.md`, `S3_cross_model_prompt_transfer.md`, `S3_prompt_failure_mechanism_analysis.md`, `S3_unified_comparison.md`, `S3_efficiency_analysis.md`, `S3_research_decision.md` |
| Code | `paper1-post-training/skills/`: `s3_analyze.py` (registered), `s3_latency.py`, `s3_freeze.py`, `s3_unified.py` (descriptive, post-freeze); driver `scripts/s3_run.sh` (shared 7B via ssh tunnel; no downtime) |
| Results | `results/S3_freeze.json`, `S3_analysis.json` (incl. row-file sha256), `S3_unified.json`; predictions, run log, service monitor and latency probe in `results/pt_runs/s3/` (gitignored) |
| Tests | `tests/test_s3.py` |

## S4: model-specific agent prompt optimization on the 7B (D-101)

| Item | Path |
|---|---|
| Reports | `reports/S4_model_specific_preregistration.md`, `S4_7B_failure_analysis.md`, `S4_prompt_optimization_history.md`, `S4_validation_and_regression_results.md`, `S4_call_propensity_analysis.md`, `S4_efficiency_analysis.md`, `S4_unified_comparison.md`, `S4_research_decision.md` |
| Code | `paper1-post-training/skills/`: `s4_common.py` (requests A / B / C, exact score), `s4_opt.py` (S4-A failure analysis, S4-C Q1 / Q2 / Q3 / Q-Control), `s4_freeze.py` (design and prompt freezes), `s4_screen.py` (S4-D), `s4_analyze.py` (registered), `s4_unified.py` (descriptive, post-freeze); driver `scripts/s4_run.sh` (shared 7B via ssh tunnel; no downtime) |
| Prompts | `paper1-post-training/skills/prompts/s4/` (Q1, Q2, Q3 = P0, QC) |
| Results | `results/S4_freeze.json`, `S4_prompts_freeze.json`, `S4A_failure_analysis.json`, `S4_optimization_log.json`, `S4_analysis.json`, `S4_unified.json`; development and sealed predictions, run log, service monitor and latency probe in `results/pt_runs/s4/` (gitignored) |
| Tests | `tests/test_s4.py` |

## Paper 1 manuscript v1.0 (D-102; CPU only)

| Item | Path |
|---|---|
| Manuscript (Typst source, PDF) | `paper1-post-training/manuscript/v1.0_2026-12-27/main.typ`, `sections/`, `main.pdf` |
| Bibliography and citation audit | `references.bib` (77 verified entries), `citation_audit.md`, `citation_keys_by_topic.md` |
| Figures and data | `figures/fig1–fig9.{svg,pdf}`; `data/figure_data.json`, `data/s4_loop_exact.json`, `data/number_audit.json` |
| Audits and assessments | `claim_evidence_matrix.md`, `statistical_consistency_audit.md`, `submission_readiness.md`, `remaining_experiments_proposal.md` |
| Scripts | `scripts/make_figure_data.py` (project venv), `scripts/make_figures.py`, `scripts/audit_numbers.py`; toolchain `requirements-manuscript.txt` |

## E2: established prompt-optimizer baseline, GEPA (D-103)

| Item | Path |
|---|---|
| Reports | `reports/E2_GEPA_feasibility.md`, `E2_GEPA_preregistration.md`, `E2_GEPA_optimization_history.md`, `E2_GEPA_screening_results.md`, `E2_GEPA_call_propensity_analysis.md`, `E2_GEPA_efficiency.md`, `E2_GEPA_research_decision.md` |
| Code | `paper1-post-training/skills/`: `e2_common.py` (GEPA adapter, feedback, reflection LM, content checks, meta-prompt), `e2_gepa.py` (smoke / staged run), `e2_post.py` (deployability on V2g-H, GEPA-Cal rows, QC2), `e2_screen.py`, `e2_analyze.py` (registered), `e2_freeze.py`, `e2_history.py`; `scripts/e2_run.sh`; `tests/test_e2.py` |
| Environment | `.venv-gepa` (git-ignored), pinned by `paper1-post-training/skills/requirements-e2.txt` (`gepa==0.1.4`) |
| Prompts | `paper1-post-training/skills/prompts/e2/` (`GEPA.txt` = P0, `GEPAN.txt` GEPA-native, `QC2.txt` clean control) |
| Results | `results/E2_freeze.json` (pre-run), `E2_prompts_freeze.json`, `E2_optimization_log.json`, `E2_post_log.json`, `E2_screen_meta.json`, `E2_analysis.json`, `E2_gepan_matched_call_rate.json` (descriptive); rows and raw logs in `results/pt_runs/e2/` (git-ignored; sha256 recorded) |
| Manuscript supplement | `paper1-post-training/manuscript/v1.1_E2_supplement_2026-12-27/` (`supplement.typ`, `supplement.pdf`, figure S1) |

## E1: one-time independent confirmation on confirm3 (D-104)

| Item | Path |
|---|---|
| Reports | `reports/E1_confirm3_proposed_protocol.md`, `E1_confirm3_preregistration.md` (§10–§11 technical amendments), `E1_confirm3_execution.md`, `E1_confirm3_results.md`, `E1_call_propensity_analysis.md`, `E1_generalization_analysis.md`, `E1_research_decision.md` |
| Code | `paper1-post-training/skills/`: `e1_common.py` (arm registry, gate, one-pass runner), `e1_eval.py`, `e1_analyze.py` (registered), `e1_freeze.py`, `e1_freeze_amend.py`, `e1_generalization.py` (descriptive), `e1_audit.py`; `scripts/e1_run.sh`; plans `scripts/gpu/plans/e1_w{1,2}.plan`, `e1_w{1,2}_jobs.txt`; `tests/test_e1.py` |
| Results | `results/E1_freeze.json` (pre-run; amendments A1, A2), `E1_analysis.json`, `E1_generalization.json`, `E1_audit.json`; sealed rows, `SEALED.json`, run / window logs and the service monitor in `results/pt_runs/e1/` (git-ignored; sha256 recorded) |
| Data status | `data/processed/pt/s1/sealed/confirm3.jsonl` is **spent** (evaluated once, D-104); do not reuse for selection, tuning or confirmation |
| Manuscript | `paper1-post-training/manuscript/v1.1_2026-12-28/` (v1.1: E2 + E1 integrated; `main.pdf`; Fig. 10–11; claim matrix section F; number audit 89 checks) |

## D-105: final audit and manuscript completion (CPU only)

| Kind | Location |
|---|---|
| Automated data-quality audit (F1) | `reports/F1_automated_data_quality_audit.md`; `results/F1_data_quality_audit.json`, `results/F1_prediction_outcomes.json`; code `paper1-post-training/skills/f1_audit.py`, `f1_outcomes.py` |
| Sensitivity analysis (F2, post hoc) | plan `reports/F2_sensitivity_preregistration.md` (frozen: `results/F2_freeze.json`, amendment A1); results `results/F2_sensitivity.json`; report `reports/F2_statistical_sensitivity_analysis.md`; code `paper1-post-training/skills/f2_sensitivity.py` |
| Claims, evidence, consistency, errata (F3, F4) | `reports/F3_claim_robustness_analysis.md`, `F4_final_evidence_matrix.md`, `F4_statistical_consistency_audit.md`, `F4_errata.md` |
| Reproducibility and decision (F7) | `reports/PAPER1_REPRODUCIBILITY.md`, `reports/PAPER1_FINAL_RESEARCH_DECISION.md` |
| Manuscript | `paper1-post-training/manuscript/v1.2_2026-12-28/` (final pre-submission draft; `main.pdf`; Fig. 12 new; number audit 120 checks); v1.0, v1.1 and the E2 supplement unchanged |
| Tests | `tests/test_f2.py` |
| Data status | confirm3 spent; human validation not performed (declined) |

## D-106: ACL-oriented extension, Tier 1 (preregistered; GPU experiments not run)

| Kind | Location |
|---|---|
| Literature, novelty, venue (ACL-0) | `reports/ACL0_literature_and_novelty_audit.md`, `ACL0_reviewer_gap_analysis.md`, `ACL0_literature_tables.md` (annex), `ACL_research_roadmap.md` |
| Design, data, preregistration (ACL-1) | `reports/ACL1_experimental_design.md`, `ACL1_dataset_and_contamination_audit.md`, `ACL1_preregistration.md`; freeze `results/ACL1_freeze.json`; manifests `data/manifests/derived/pt_acl1.json`, `pt_acl1_inputs.json`; quality `results/ACL1_quality.json` |
| Code | `paper1-post-training/acl/`: `acl1_build.py` (split), `acl1_make_inputs.py`, `acl1_quality.py`, `acl1_freeze.py`, `acl2_analyze.py` (registered analysis), `acl3_leakage.py`, `acl3_posthoc.py`, `acl3_confirm2_posthoc.py`; configs `paper1-post-training/configs/acl1_sft_{qwen,granite}.yaml`; tests `tests/test_acl.py` |
| Cross-model (ACL-2) | `reports/ACL2_cross_model_generalization.md` (blocked; node finding; CPU dry run), `ACL2_post_training_results.md`, `ACL2_call_propensity_analysis.md`; `results/ACL2_granite_cpu_dryrun.json` |
| Unseen tools / families (ACL-3) | `reports/ACL3_leakage_audit.md`, `ACL3_unseen_tool_generalization.md`, `ACL3_unseen_family_generalization.md`; `results/ACL3_leakage_audit.json`, `ACL3_posthoc_utrb.json`, `ACL3_confirm2_posthoc.json` |
| Analysis and decision (ACL-4) | `reports/ACL4_unified_results.md`, `ACL4_statistical_analysis.md`, `ACL4_limitations.md`, `ACL4_research_decision.md`, `ACL_next_phase_plan.md`, `ACL_manuscript_revision_plan.md` |
| Data status (D-106; superseded by D-107) | `data/processed/pt/acl1/eval.jsonl` was sealed and unread at D-106. **D-107 evaluated it once; it is now spent** |

## D-107: ACL Tier 1 executed (gpu-node-1; one maintenance window)

| Kind | Location |
|---|---|
| Amendment (before execution) | `reports/ACL1_preregistration_amendments.md` (A1: node correction, hardware guard, dev integrity gate, seed-43 time guards, M5 dropped) |
| Window | `scripts/acl_run.sh` (driver and hardware guard), `scripts/gpu/acl_train.sh`, `scripts/gpu/acl_guard.sh`, `scripts/gpu/plans/acl_w1.plan`, `acl_w1_jobs.txt`; record `results/ACL2_window_acl_w1.json` |
| Code | `paper1-post-training/acl/acl2_check.py` (completeness gate), `acl4_secondary.py` (exploratory), `acl4_tables.py`; tests `tests/test_acl_d107.py` |
| Results | registered `results/ACL2_analysis.json` (arms `results/ACL2_arms.json`); seed 43 `results/ACL4_secondary_seed43_registered.json`; exploratory `results/ACL4_secondary.json`; tables `results/ACL4_tables.md`; sealed-row sha256 `results/ACL2_sealed_hashes.json` (per-item rows gitignored under `results/pt_runs/acl2/`) |
| Reports | the ACL-2 / ACL-3 / ACL-4 reports (D-107 text first, D-106 text preserved as an appendix), `reports/ACL_next_phase_plan.md`, `reports/ACL_manuscript_evidence_update_D107.md` |
| Checkpoints | `ckpt/acl/{g,q}_{m3,m4}_s{42,43}/adapter` on gpu-node-1 (not committed; sha256 in the post-training report) |
| Data status | ACL-1 eval **spent** (one evaluation, D-107); confirm2 / confirm3 spent; UTRB-v1 development-era |

## D-108: ACL Tier 2, external benchmarks (gpu-node-1; one inference window)

| Kind | Location |
|---|---|
| Audits (before inference) | `reports/ACL5_public_benchmark_audit.md`, `reports/ACL5_benchmark_compatibility.md`, `reports/ACL5_external_contamination_audit.md` |
| Preregistration and freeze | `reports/ACL5_preregistration.md`, `results/ACL5_freeze.json` (44 files); amendment A1 (post-run label direction) `reports/ACL5_preregistration_amendments.md` |
| Data and manifests | items `data/processed/pt/acl5/{bfcl,w2c,mt}{,_dev,_test}.jsonl` (gitignored; third-party text); `results/ACL5_manifest.json`; `data/manifests/metatool.json` (MetaTool @ 35e81bb, MIT; raw files under gitignored `data/raw/metatool/`); subsets `results/ACL5_contamination.json`; embeddings manifest `results/ACL5_embeddings_manifest.json` |
| Code | `paper1-post-training/acl/acl5_build.py`, `acl5_embed.py`, `acl5_contamination.py`, `acl5_analyze.py` (registered), `acl5_devgate.py`, `acl5_freeze.py`, `acl5_class_fix.py` (A1), `acl5_exploratory.py`, `acl5_tables.py`; tests `tests/test_acl5.py` |
| Window | `scripts/acl5_run.sh`, `scripts/gpu/acl5_hashcheck.sh`, `scripts/gpu/plans/acl5_w1.plan`, `acl5_w1_jobs.txt`; record `results/ACL5_window_acl5_w1.json` |
| Results | registered `results/ACL5_analysis.json` (arms `results/ACL5_arms.json`); corrected labels `results/ACL5_class_correction.json`; exploratory `results/ACL5_exploratory.json`; tables `results/ACL5_tables.md`; sealed-row sha256 `results/ACL5_sealed_hashes.json` (rows gitignored under `results/pt_runs/acl5/`) |
| Reports | `reports/ACL5_external_benchmark_results.md` (with reproduction commands), `ACL5_cross_model_comparison.md`, `ACL5_call_decision_analysis.md`, `ACL5_tool_discrimination_analysis.md`, `ACL5_threshold_transfer.md`, `ACL5_statistical_analysis.md`, `ACL5_limitations.md`, `ACL5_research_decision.md`, `ACL_manuscript_evidence_update_D108.md`, `ACL_next_phase_plan.md` (D-108 text first, D-107 preserved) |
| Data status | Tier 2 test splits (BFCL / When2Call / MetaTool, ACL5 mapping) **spent** (one evaluation, D-108); BFCL single-turn items are project-history exposed (D-016 split) |

**Reproduce D-108:**

```bash
python3 -I paper1-post-training/acl/acl5_build.py
HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/acl5_embed.py
.venv/bin/python -I paper1-post-training/acl/acl5_contamination.py
bash scripts/acl5_run.sh 200                     # gpu-node-1 window; owner authorization required
.venv/bin/python -I paper1-post-training/acl/acl5_analyze.py --arms results/ACL5_arms.json
.venv/bin/python -I paper1-post-training/acl/acl5_class_fix.py
.venv/bin/python -I paper1-post-training/acl/acl5_exploratory.py
.venv/bin/python -I paper1-post-training/acl/acl5_tables.py
```

## D-109: ACL Tier 3, corrected GEPA, new sealed holdout, distribution shift (gpu-node-1; one inference window)

| Kind | Location |
|---|---|
| Audits (before inference) | `reports/ACL6_prompt_optimizer_audit.md` (E2 defect), `reports/ACL6_novelty_update.md` (verified sources, ARR facts), `reports/ACL6_dataset_and_contamination_audit.md` |
| Preregistration and freezes | `reports/ACL6_preregistration.md`, `results/ACL6_freeze.json` (41 files); amendment A1 (serving memory) `reports/ACL6_preregistration_amendments.md`; prompt freeze `results/ACL6_prompt_freeze.json` (committed before the holdout) |
| Data and manifests | `data/processed/pt/acl6/{holdout,cal,sel,opt,pareto}.jsonl` (gitignored; third-party text); manifest `data/manifests/derived/pt_acl6.json`; exposure audit `results/ACL6_contamination.json` |
| Code | `paper1-post-training/acl/acl6_build.py`, `acl6_contamination.py`, `acl6_gepa.py` (corrected GEPA), `acl6_smoke_gate.py`, `acl6_select.py`, `acl6_gepa_summary.py`, `acl6_freeze.py`, `acl6_analyze.py` (registered), `acl6_tables.py`; tests `tests/test_acl6.py` |
| Prompts | `paper1-post-training/acl/prompts/acl6/` (frozen `{q,g}_{P1,P2,P3,PN0,PN1}.txt`, selection records, every GEPA candidate under `candidates/`) |
| Window | `scripts/acl6_run.sh`, `scripts/acl6/{gepa_pair,eval_stage,freeze_commit}.sh`, `scripts/gpu/serve_acl6.sh`, `scripts/gpu/plans/acl6_w1.plan`, `acl6_w1_jobs.txt`; record `results/ACL6_window_acl6_w1.json` |
| Results | registered `results/ACL6_analysis.json`; tables `results/ACL6_tables.md`; GEPA cost records `results/ACL6_gepa_runs.json`; sealed-row sha256 `results/ACL6_sealed_hashes.json` (rows gitignored under `results/pt_runs/acl6/`) |
| Reports | `reports/ACL6_corrected_GEPA_results.md`, `ACL6_prompt_optimization_history.md`, `ACL6_distribution_shift_analysis.md`, `ACL6_matched_call_rate_analysis.md`, `ACL6_threshold_robustness.md`, `ACL6_hidden_regressions.md`, `ACL6_unified_results.md`, `ACL6_statistical_analysis.md`, `ACL6_research_decision.md`, `ACL_manuscript_evidence_update_D109.md`, `ACL_final_claim_matrix.md`, `ACL_reviewer_gap_analysis.md`, `ACL_manuscript_revision_plan.md` (D-109 text first) |
| Data status | ACL-6 holdout **spent** (one evaluation, D-109); `cal` / `sel` are development data; `opt` / `pareto` are D-107 training inputs |

**Reproduce D-109:**

```bash
PYTHONHASHSEED=0 .venv/bin/python -I paper1-post-training/acl/acl6_build.py
HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/acl6_contamination.py
.venv/bin/python -I paper1-post-training/acl/acl6_freeze.py protocol
HF_HUB_OFFLINE=1 .venv-gepa/bin/python paper1-post-training/acl/acl6_gepa.py check
SENSITIVE_RE='<operator pattern>' bash scripts/acl6_run.sh 240     # gpu-node-1 window; owner authorization required
.venv/bin/python -I paper1-post-training/acl/acl6_analyze.py        # registered; run once
.venv/bin/python -I paper1-post-training/acl/acl6_tables.py
```

## Paper 1 ACL manuscript (versioned)

| Kind | Location |
|---|---|
| Version index and conventions | `paper1-tool-routing/paper/README.md` |
| First ACL draft (review mode) | `paper1-tool-routing/paper/v2.0_acl_2026-12-29/` (`main.tex`, `sections/`, `main.pdf`; numbers and tables generated from `results/ACL6_analysis.json` by `scripts/make_numbers.py`; figures by `scripts/make_figures.py`) |
| Earlier Typst manuscripts | `paper1-post-training/manuscript/v1.0`–`v1.2` (unchanged) |

## D-111: GRPO intervention and hidden-regression study (gpu-node-1; one window)

| Kind | Location |
|---|---|
| Audit, preregistration, freeze | `reports/D111_existing_grpo_audit.md`, `reports/D111_preregistration.md`, `results/D111_freeze.json` (25 files), dev gate `results/D111_gate.json` |
| Data | GRPO pool `data/processed/pt/acl1/grpo_pool_hn.jsonl` (+ Qwen rendering in `inputs/`); ACL-8 `data/processed/pt/acl8/{holdout,cal}.jsonl` (gitignored); manifest `data/manifests/derived/pt_acl8.json`; exposure audit `results/D111_contamination.json` |
| Code | `paper1-post-training/acl/d111_acl8_build.py`, `d111_contamination.py`, `d111_gate.py`, `d111_analyze.py` (registered), `d111_reward_diag.py`, `d111_freeze.py`; trainer option `reward_weights` in `paper1-post-training/train/grpo_routing.py`; configs `paper1-post-training/configs/d111_grpo_{r0,r1,r1b}.yaml`; tests `tests/test_d111.py` |
| Window | `scripts/d111_run.sh`, `scripts/d111/eval.sh`, `scripts/gpu/{d111_grpo,d111_merge}.sh`, `scripts/gpu/plans/d111_w1.plan` (+ jobs); record `results/D111_windows.json` |
| Results | `results/D111_analysis.json`, `results/D111_reward_diagnostics.json`, `results/D111_sealed_hashes.json` (rows and train logs gitignored under `results/pt_runs/d111{,_w1}/`) |
| Reports | `reports/D111_reward_analysis.md`, `D111_intervention_cost_comparison.md`, `D111_manuscript_evidence_update.md`, `D111_research_decision.md`, `D111_final_report.md` |
| Manuscript materials | `paper1-tool-routing/paper/d111_materials/` (tables, figures, generators) |
| Data status | ACL-8 holdout **spent** (evaluated once) |

**Reproduce D-111 (analysis from collected rows):**

```bash
.venv/bin/python -I paper1-post-training/acl/d111_analyze.py            # checks results/D111_freeze.json
.venv/bin/python -I paper1-post-training/acl/d111_reward_diag.py
.venv/bin/python -I paper1-tool-routing/paper/d111_materials/make_d111_tables.py
<python with matplotlib> paper1-tool-routing/paper/d111_materials/make_d111_figures.py
```

## D-110: generalization and robustness extension (gpu-node-1; four windows)

| Kind | Location |
|---|---|
| Preregistration, amendments, freezes | `reports/D110_preregistration.md`, `reports/D110_preregistration_amendments.md` (A1–A3), `results/D110_freeze.json`, `results/D110_phasec_freeze.json` |
| Data | API-Bank raw (gitignored) `data/raw/d110/apibank/`; items `data/processed/pt/d110/apibank_{test,cal}.jsonl`; ACL-7 `data/processed/pt/acl7/{holdout,cal}.jsonl`; OLMo inputs `data/processed/pt/d110/inputs/` (all gitignored); manifests `data/manifests/derived/pt_d110_apibank.json`, `pt_acl7.json`, `pt_d110_inputs.json`; exposure audit `results/D110_contamination.json` |
| Code | `paper1-post-training/acl/d110_apibank_build.py`, `d110_acl7_build.py`, `d110_make_inputs.py`, `d110_contamination.py`, `d110_analyze.py` (registered), `d110_phasec.py` (exploratory), `d110_freeze.py`, `d110_phasec_freeze.py`; `src/training/d110_fullft_train.py`; config `paper1-post-training/configs/d110_sft_olmo.yaml`; tests `tests/test_d110.py` |
| Windows | `scripts/d110_run{,_w2,_w3,_w4}.sh`, `scripts/d110/{eval,eval_full,eval_apibank}.sh`, `scripts/gpu/{serve_d110,d110_train,d110_fullft}.sh`, `scripts/gpu/plans/d110_w{1,2,3,4}.plan` (+ jobs); record `results/D110_windows.json` |
| Results | `results/D110_analysis.json`, `results/D110_phasec.json`, `results/D110_sealed_hashes.json` (rows gitignored under `results/pt_runs/d110/`; invalid first-run API-Bank rows quarantined in `sealed/invalid_A3/`) |
| Reports | `reports/D110_independent_benchmark_audit.md`, `D110_cross_model_generalization.md`, `D110_full_finetuning_vs_lora.md`, `D110_statistical_analysis.md`, `D110_manuscript_evidence_update.md`, `D110_research_decision.md`, `D110_final_report.md` |
| Manuscript materials | `paper1-tool-routing/paper/d110_materials/` (tables, figures, generators) |
| Data status | API-Bank test split and ACL-7 holdout **spent** (API-Bank evaluated twice: invalid first run + one valid run, A3) |

**Reproduce D-110:**

```bash
.venv/bin/python -I paper1-post-training/acl/d110_apibank_build.py
PYTHONHASHSEED=0 .venv/bin/python -I paper1-post-training/acl/d110_acl7_build.py
HF_HUB_OFFLINE=1 .venv/bin/python -I paper1-post-training/acl/d110_make_inputs.py
HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/d110_contamination.py
bash scripts/d110_run.sh 420        # gpu-node-1 windows; owner authorization required (then _w2, _w3, _w4)
.venv/bin/python -I paper1-post-training/acl/d110_analyze.py
.venv/bin/python -I paper1-post-training/acl/d110_phasec.py
.venv/bin/python -I paper1-tool-routing/paper/d110_materials/make_d110_tables.py
```

## D-112: ACL manuscript v3.0 (CPU only)

| Item | Path |
|---|---|
| Current ACL draft | `paper1-tool-routing/paper/v3.0_acl_2026-12-30/` (build steps in its `README.md`) |
| Post hoc analyses | `paper1-post-training/acl/d112_posthoc.py`, `d112_intervals.py`, `d112_flips.py` → `results/D112_posthoc.json`, `D112_intervals.json`, `D112_flips.json` |
| Reports | `reports/D112_final_report.md`, `D112_claim_evidence_matrix.md`, `D112_literature_review.md`, `D112_novelty_assessment.md`, `D112_mock_peer_review.md`, `D112_submission_readiness.md`, `D112_remaining_issues.md` |

## D-113: candidate-list shortcut intervention (gpu-node-1; one window)

| Kind | Location |
|---|---|
| Preregistration, amendment, freezes | `reports/D113_preregistration.md`, `D113_preregistration_amendments.md` (A1), `results/D113_freeze.json` (40 files), `results/D113_A1_freeze.sha256` |
| Data | `data/processed/pt/d113/train_{s3,s4,s5}.jsonl`, `data/processed/pt/acl9/holdout.jsonl` (gitignored); manifests `data/manifests/derived/pt_acl9.json`, `pt_d113_train.json`, `pt_d113_inputs.json` |
| Code | `paper1-post-training/acl/d113_*.py`; window `scripts/d113_run.sh`, `scripts/d113/eval.sh`, `scripts/gpu/d113_train.sh`, `scripts/gpu/plans/d113_w1.plan`; tests `tests/test_acl_d113.py` |
| Results | `results/D113_analysis.json` (registered), `D113_clean_analysis.json` (A1), `D113_shortcut_audit.json`, `D113_window.json`, `D113_output_hashes.sha256` |
| Reports | `reports/D113_*.md`; start with `D113_final_report.md` |
| ACL draft of this decision | `paper1-tool-routing/paper/v3.1_acl_2026-12-30/` |
| Local anonymized bundle | `scripts/d113/make_bundle.py` writes `data/processed/release/d113_bundle.tar` (gitignored, not published); `python reproduce.py` inside it recomputes the analysis |
| Label packet for human review | `data/processed/pt/d113/review/packet.md` (local; keep `key.json` closed) |
| Data status | ACL-9 holdout **spent** (evaluated once) |

```bash
.venv-bfcl/bin/python -I paper1-post-training/acl/d113_shortcut_audit.py   # about 1 min
.venv/bin/python -I paper1-post-training/acl/d113_analyze.py               # about 5 min; checks the freeze
.venv/bin/python -I paper1-post-training/acl/d113_clean.py                 # about 8 min
```

## D-114: second Granite seed of the D-113 intervention (gpu-node-1; one window)

| Kind | Location |
|---|---|
| Preregistration, amendment, freezes | `reports/D114_preregistration.md`, `D114_preregistration_amendments.md` (A1), `results/D114_freeze.json`, `D114_freeze_A1.json` |
| Code | `paper1-post-training/acl/d114_analyze.py` (about 2 min); window `scripts/d114_run.sh`, `scripts/d114/eval.sh`, `scripts/gpu/plans/d114_w1.plan`; tests `tests/test_acl_d114.py` |
| Results | `results/D114_analysis.json`, `D114_window.json`, `D114_output_hashes.sha256` |
| Report | `reports/D114_final_report.md` |
| ACL draft of that stage | `paper1-tool-routing/paper/v3.2_acl_2026-12-31/` |

## D-115: final review and submission readiness (CPU only; no new experiments)

| Kind | Location |
|---|---|
| Final report | `reports/D115_final_report.md` |
| Audit, novelty, simulated reviews, archive | `reports/D115_scientific_audit.md`, `D115_novelty_review.md`, `D115_reviewer_simulation.md`, `D115_artifact_audit.md` |
| Code | `paper1-post-training/acl/d115_audit.py`, `d115_tool_clusters.py`, `d115_public_audit.py`; `scripts/d115_build_paper.sh`; `scripts/d115/make_bundle.py`; tests `tests/test_acl_d115.py` |
| Results (post hoc) | `results/D115_audit.json`, `D115_tool_clusters.json`, `D115_public_audit.json` |
| ACL draft of that stage | `paper1-tool-routing/paper/v3.3_acl_2026-12-31/` |
| Anonymous archive (local, not published) | `data/processed/release/d115_bundle.tar.gz` |

## D-116: literature review and professor-ready manuscript (CPU only; no new experiments)

| Kind | Location |
|---|---|
| Final report, summary for the professor | `reports/D116_final_report.md`, `D116_professor_review_summary.md` |
| Literature and novelty | `reports/D116_deep_literature_review.md`, `D116_related_work_matrix.md`, `D116_novelty_assessment.md` |
| Exploratory analyses | plan `reports/D116_analysis_plan.md`; report `reports/D116_additional_analysis.md` |
| Human label check (not started) | `reports/D116_human_review_protocol.md` |
| Code | `paper1-post-training/acl/d116_features.py`, `d116_analysis.py`, `d116_kind.py`, `d116_rules.py`, `d116_toolgrad.py`; `scripts/d116_build_paper.sh`; `scripts/d116/make_bundle.py`; tests `tests/test_acl_d116.py` |
| Results (exploratory) | `results/D116_analysis.json`, `D116_kind.json`, `D116_rules.json`, `D116_toolgrad.json` |
| Current ACL draft | `paper1-tool-routing/paper/v3.4_acl_2026-12-31/` |
| Anonymous archive (local, not published) | `data/processed/release/d116_bundle.tar.gz` |
