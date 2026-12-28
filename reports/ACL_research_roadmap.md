# Paper 1 ACL extension — research roadmap

**Decision:** D-106. **Date:** 2026-12-28.

**Question:** when does model post-training improve genuine tool discrimination rather than merely changing tool-call propensity, and how does it compare with prompt optimization?

**Scope rules:**
- Paper 1 stays on tool routing, prompt optimization and model post-training.
- No Paper 2 / Paper 3 work; N9 stays paused.
- confirm2 and confirm3 are spent.
- UTRB-v1 is a development-era set.
- New confirmatory claims need the ACL-1 sealed holdout (or a later one).

## Tier 1 — generalization and reproducibility (this phase)

| Item | Design | Data | Compute | Status |
|---|---|---|---|---|
| T1.1 cross-family replication | M0 base, M1 dev-calibrated threshold, M2 frozen transferred prompt (P3, not re-optimized), M3 standard SFT (random distractors), M4 hard-negative SFT, M5 GRPO (optional). Model: Granite 3.1 2B Instruct. | ACL-1 `train_std` / `train_hn` (4,000 requests), `dev`, sealed `eval` | about 3–4 GPU-h (2 SFT arms × 2 seeds + inference) | preregistered, data frozen; **not run** (GPU fault) |
| T1.2 Qwen family-disjoint retraining | M0, M1, M3, M4 for Qwen2.5-1.5B on the same ACL-1 data | same | about 2 GPU-h | preregistered; not run |
| T1.3 unseen tools / families | tracks seen / unseen tool / unseen family / NO_CALL on the sealed ACL-1 eval; strict leakage audit | ACL-1 | included above | split + audit done; evaluation not run |
| T1.4 replication of the propensity / discrimination split | forced choice, AUROC, matched call rate and the oracle threshold, per family and per track | ACL-1 eval | included | analysis code prepared (ACL-3 post hoc on UTRB-v1) |
| T1.5 SFT / hard-negative reproducibility | 2 seeds per SFT arm; report the seed spread | ACL-1 | included | preregistered |

## Tier 2 — external validity (planning only)

| Item | Feasibility | Main risks | Estimate |
|---|---|---|---|
| T2.1 BFCL single-turn | **High.** "simple", "multiple" (2–4 functions, one correct), "irrelevance" and "live_*" map to one-of-K or NO_CALL; score the function name only. Apache-2.0 per the repository (licence to be re-verified). | parallel / multi-call items must be excluded. Live categories are user-contributed (label noise). BFCL is very likely in pretraining data. | CPU mapping + about 1 GPU-h inference per family |
| T2.2 When2Call | **High** for CALL vs NO_CALL. "Ask follow-up" has no counterpart and must be excluded or mapped to NO_CALL as a registered rule. | our training already uses `when2call_train` NO_CALL rows, so the When2Call *test* split is the only usable one, and request-level overlap must be audited | CPU + under 1 GPU-h |
| T2.3 MetaTool (ToolE) | **Medium–high**: tool-usage awareness + "similar choices" selection | licence check; tool descriptions are short | CPU + under 1 GPU-h |
| T2.4 contamination audit | request-level (pid / text / skeleton / trigram / TF-IDF) and tool-level (name / alias / description / name-token / provider) against every training input, using `acl3_leakage.py` | foundation-model pretraining exposure stays unknown | CPU |
| T2.5 format compatibility | multi-function and argument-dependent items are out of scope and must be filtered by a registered rule | — | CPU |

## Tier 3 — stronger comparisons and robustness (planning only)

| Item | Design sketch | Estimate |
|---|---|---|
| T3.1 corrected GEPA | fix the template defect; 2 seeds; a stronger reflector (a frontier API model needs separate approval and budget); matched rollout budget | API cost (approval needed) + GPU inference |
| T3.2 joint instruction + description optimization (JTPRO-style) | reflection-based, on dev only, scored on both axes | as T3.1 |
| T3.3 model-specific optimizer for the new family | rerun the S4 optimizer with the new model as its own optimizer | 1–2 GPU-h |
| T3.4 NO_CALL prevalence shift | resample the ACL-1 eval at π ∈ {0.1, 0.25, 0.5, 0.75, 0.9}; report joint accuracy as a function of π for each arm (analysis only, after T1) | CPU |
| T3.5 ablations | candidate count K, distractor density, description length, LoRA rank, data size (1k / 2k / 4k) | 3–6 GPU-h |
| T3.6 seeds and sensitivity | ≥ 3 seeds for the headline SFT arms; F2-style noise and exclusion sensitivity on ACL-1 | 2–3 GPU-h |
| T3.7 label quality | automated audit (F1 method) of the ACL-1 holdout; human review only if the owner reverses the D-105 decision | CPU |

## Order of work

1. **Repair or replace the GPU node**, then run T1.1–T1.5 under the ACL-1 preregistration (one session).
2. **Writing work that needs no compute:** the SDT reframing, scoping against PA-Tool / JTPRO / ToolRL, and the ACL LaTeX port.
3. **Tier 2 (T2.1–T2.4)**, if T1 replicates. It checks external validity before more method comparisons.
4. **Tier 3 (T3.1–T3.3)**, the strong prompt baselines, before any "prompt optimization does not help" sentence is generalized.
