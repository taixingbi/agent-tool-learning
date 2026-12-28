# Paper 1 — Reproducibility and artifact package (D-105)

This document traces every result in manuscript v1.2
(`paper1-post-training/manuscript/v1.2_2026-12-28/main.pdf`) to the experiment, data, model and code that produced
it, and says what can be re-run without GPU access.

## 1. Experiment inventory

| Phase (internal id, decision) | Question | Sets | Status | Result file | Report |
|---|---|---|---|---|---|
| Baseline routers (Phase 1–2) | retrieval / lexical / frontier baselines | Paper-1 bench | complete | `results/P1E_comparison.json` | `reports/` P1E files |
| SFT / GRPO replication (R1, D-078) | SFT vs GRPO, 3 seeds, compute- and exposure-matched | Paper-1 confirm (sealed, once) | complete | `results/PT_replication_comparison.json` | `reports/PT_*` |
| Hard-negative and GRPO variants (N2–N7) | abstention vs discrimination | UTRB-v1 (dev) | complete; exploratory | `results/UTRB_comparison.json`, `results/PT_N7B_analysis.json` | `reports/PT_N*` |
| N9 | hard-negative losses | — | **paused** (not reopened) | `results/PT_N9_*` | `reports/PT_N9_*` |
| confirm2 (D-095) | 5 registered post-training contrasts | confirm2 (sealed, once) | complete | `results/PT_confirm2_analysis.json` | `reports/PT_confirm2_*` |
| S1 (D-097) | tool-description optimization | UTRB-v1 | complete; NO-GO | `results/S1_analysis.json` | `reports/S1_*` |
| S2 (D-099) | agent prompts, 1.5B | UTRB-v1 | complete; NO-GO | `results/S2_analysis.json` | `reports/S2_*` |
| S3 (D-100) | transfer to 7B | UTRB-v1 | complete; robust, not improved | `results/S3_analysis.json` | `reports/S3_*` |
| S4 (D-101) | 7B self-optimization | UTRB-v1 | complete; NO-GO | `results/S4_analysis.json` | `reports/S4_*` |
| E2 (D-103) | GEPA, one configuration | UTRB-v1 | complete; NO-GO | `results/E2_analysis.json` | `reports/E2_*` |
| E1 (D-104) | one-time confirmation, 10 arms | confirm3 (sealed, once; **spent**) | complete; input-side null confirmed | `results/E1_analysis.json` | `reports/E1_*` |
| F1 (D-105) | automated data-quality audit | UTRB-v1, confirm2, confirm3 | complete; CPU | `results/F1_data_quality_audit.json`, `results/F1_prediction_outcomes.json` | `reports/F1_automated_data_quality_audit.md` |
| F2 (D-105) | post hoc sensitivity | same, stored predictions | complete; CPU | `results/F2_sensitivity.json` (freeze `results/F2_freeze.json`) | `reports/F2_*` |
| Human label validation | — | — | **declined by the research owner**; not performed | — | — |

**All Paper 1 experiments are complete.** No experiment is pending, and none may be started without separate
approval.

## 2. Dataset manifests

| Set | File (git-ignored; rebuilt) | sha256 | Manifest / record |
|---|---|---|---|
| UTRB-v1 (568 req / 2,840 items) | `data/processed/pt/n2/eval.jsonl`, restricted to the manifest ids | `fcd48820…` | `paper1-post-training/benchmark/manifests/utrb_v1.json` (ids, exclusions, annotations) |
| confirm2 (610 / 3,050; 609 eligible) | `data/processed/pt/n8/confirm2.jsonl` | `19cc3364…` | `results/PT_confirm2_freeze.json` |
| confirm3 (440 / 2,200) | `data/processed/pt/s1/sealed/confirm3.jsonl` | `68c084d0…` | `paper1-post-training/skills/manifests/s1_items.json`; `results/S1B_freeze.json`; `results/E1_freeze.json` |
| SFT training (8,000) | `data/processed/pt/train_sft.jsonl` | `7ddc29f4…` | `data/manifests/derived/` |
| Embeddings (bge-m3) | `data/processed/pt/utrb/*.npz`, `data/processed/pt/s1/_request_embeddings.npz` | in manifests | `paper1-post-training/benchmark/manifests/*_embeddings.json`, `paper1-post-training/skills/manifests/s1_request_embeddings.json` |

**Build.** The sets are rebuilt from the public sources by `paper1-post-training/benchmark/utrb_build.py`,
`paper1-post-training/data/pt_n8_build.py` and `paper1-post-training/skills/s1a_build.py` (run with
`PYTHONHASHSEED=0`). The rebuilt sets are checked against the sha256 values above.

## 3. Model, checkpoint and prompt manifests

| Artifact | Identity | Recorded in |
|---|---|---|
| Qwen2.5-1.5B-Instruct (base) | HF revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` | `results/E1_freeze.json` |
| Qwen2.5-7B-Instruct | HF revision `a09a35458c702b33eeacc393d103063234e8bc28` | `results/E1_freeze.json` |
| SFT LoRA adapter (`sftconv`) | sha256 `11ff784a…` | E1, confirm2, S1B, S2B, S3 freezes |
| HN-SFT merged base (`hn_merged`) | sha256 `65a013eb…` | E1, confirm2 freezes |
| GRPO-anchoring adapter (`anc025`) | sha256 `39b99875…` | E1, confirm2 freezes |
| P0 system prompt | `paper1-post-training/skills/prompts/P0.txt` (sha256 `54d6a648…`) | every freeze |
| P3, Q2, QC2, GEPA-native | `prompts/P3.txt` (`9042d64a…`), `prompts/s4/Q2.txt` (`23d81185…`), `prompts/e2/QC2.txt` (`b90835d4…`), `prompts/e2/GEPAN.txt` (`5f46aa5d…`) | `results/E1_freeze.json` |
| L3 description library | `paper1-post-training/skills/libraries/L3.json` (`4b02d448…`) | `results/E1_freeze.json` |
| Thresholds | P0-Cal τ₀ = 0.5639665 (exact score); SFT-Cal τ = 2.8680172 (top-20 score) | `paper1-post-training/skills/e1_common.py`; E1 freeze |

**Checkpoint weights** are not in the repository: they are on the training node. F1 found the recorded hashes
consistent across every record. E1 re-verified them on the node before its window.

## 4. Statistical analysis instructions

- **Unit.** The request. The five K-variants of a request are one cluster.
- **Bootstrap.** Paired request-clustered percentile bootstrap: 10,000 resamples on confirm2 and confirm3, 4,000 on
  UTRB-v1. Seeds are fixed in each script; E1 and F2 use 104001.
- **Multiplicity.** Holm within each registered family. Subgroup and sensitivity analyses are uncorrected.
- **confirm3 decision rules** (preregistration §6):
  - confirmed null: upper bound < +3 pp;
  - confirmed positive: Δ ≥ +3, CI > 0, Holm < 0.05, protected metrics within 2 pp, and a gain over the calibrated
    reference;
  - otherwise inconclusive.
- **Post-training contrasts.** Reported as "difference detected or not", never as equivalence. The only equivalence
  claim is the SFT→GRPO TOST (±1 pp).
- **Sensitivity (F2).** Subsets, noise models and decision consequences are in
  `reports/F2_sensitivity_preregistration.md`, frozen before the run.

## 5. Environment and dependencies

| Component | Version |
|---|---|
| Python (project `.venv`) | 3.11.15; NumPy 2.4.6 |
| CPU analysis dependencies | `requirements-cpu.txt` |
| GPU training / serving | `requirements-gpu.lock`: torch 2.10.0, transformers 4.57.6, peft 0.17.1, vllm 0.17.1 |
| Embeddings (bge-m3, CPU) | revision `5617a9f6…`, CLS pooling, L2-normalized (`benchmark/manifests/*_embeddings.json`) |
| Manuscript | `paper1-post-training/manuscript/v1.2_2026-12-28/requirements-manuscript.txt`: matplotlib 3.11.2, numpy 2.4.6, typst 0.15.2 |
| Hardware | training: one NVIDIA RTX 3090; inference: vLLM on a single-GPU node (shared 7B service) |

## 6. Reproduction commands

**CPU, no model access** (the stored predictions under `results/pt_runs/` are needed; they are git-ignored because
they contain third-party request text):

```
# E1 registered analysis, integrity audit, cross-set comparison
.venv/bin/python paper1-post-training/skills/e1_analyze.py
.venv/bin/python paper1-post-training/skills/e1_audit.py
.venv/bin/python paper1-post-training/skills/e1_generalization.py
# F1 / F2
PYTHONHASHSEED=0 HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/skills/f1_audit.py
PYTHONHASHSEED=0 .venv/bin/python paper1-post-training/skills/f1_outcomes.py
.venv/bin/python paper1-post-training/skills/f2_sensitivity.py
# manuscript (see its README)
python3 paper1-post-training/manuscript/v1.2_2026-12-28/scripts/audit_numbers.py
```

**GPU** (not re-run in D-105):
- training: `paper1-post-training/train/`;
- evaluation: `paper1-post-training/eval/` and `paper1-post-training/skills/e1_eval.py`, through the
  window scripts in `scripts/gpu/`.

**Spent and sealed sets are guarded.** confirm3 is spent; `e1_eval.py` refuses to run without its approval variable
and frozen state, and must not be run again.

## 7. Compute and cost summary

| Item | Amount |
|---|---|
| SFT, one seed | 0.35 GPU-h (one RTX 3090) |
| GRPO from base | 0.61 GPU-h (150 steps); 1.21 GPU-h (300 steps) |
| HN-SFT | about 0.4 GPU-h |
| S1 / S2 generation (frontier model) | \$17.63 / \$1.95, estimated at proxy list prices (`results/S1_bedrock_ledger.json`, `results/S2_bedrock_ledger.json`); **estimates, not billing** |
| Frontier evaluation runs (UTRB-v1, confirm2) | estimated from measured tokens under the approved caps; not billing |
| S4 and E2 | no external cost; about 112,000 inference requests (S4) and 5,004 metric calls (E2) on the shared 7B |
| E1 | 10 arms × 2,200 items × 3 requests; no external cost; 7B downtime 62 s + 26.7 min, in approved windows |
| D-105 (F1–F7) | CPU only; no GPU, no paid API; audit and sensitivity scripts take under 2 min |

## 8. Known limitations

The full list is in manuscript §14, `reports/PT_limitations.md` and `reports/F4_final_evidence_matrix.md`. The
principal ones:
- no human label validation (declined), with rule-derived labels;
- one model family and two sizes;
- confirm3 favours familiar tools (191 / 220);
- historical exposure of the public sources;
- GEPA run in one configuration, with a template defect;
- UTRB-v1 inspected repeatedly;
- confirm3 spent;
- estimated costs and non-normalized latencies;
- the sensitivity analyses are post hoc.

## 9. Artifact availability and licensing

| Artifact | Available | Notes |
|---|---|---|
| Code, manifests, registrations, freezes, aggregate results, reports, manuscript sources and PDF | yes, in the repository | — |
| Evaluation and training datasets | rebuilt from public sources | git-ignored; third-party text is not redistributed. Sources: xLAM-60k and xLAM irrelevance (CC BY 4.0), When2Call (CC BY 4.0), BFCL (Apache 2.0), Glaive v2 (Apache 2.0) |
| Per-item predictions | local only | contain third-party request text; hashed in `SEALED.json` files |
| Model weights (adapters, merged base) | not released | hashes recorded; base models under their published licences |
| Third-party rows redistributed in the repository | yes | listed in `THIRD_PARTY_NOTICES.md` |
| **Repository licence** | **not declared** | the repository has no LICENSE file for its own code and project-generated data. The research owner must choose one before an artifact release |
