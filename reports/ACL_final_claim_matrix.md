# Paper 1 ACL extension: final claim matrix (Tiers 1–3)

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Classes:** Strongly supported · Supported within a restricted scope · Exploratory · Inconclusive · Contradicted · Removed.

**Tier keys:**
- **T1:** D-107, ACL-1 holdout;
- **T2:** D-108, external; routing-only or adapted;
- **T3:** D-109, ACL-6 holdout, semantic-clean primary.

**Confirmatory** means a registered primary contrast.

## A. Post-training

| # | Claim | Evidence | Class |
|---|---|---|---|
| A1 | Standard SFT improves forced-choice tool discrimination in both families | T1 P1–P3 supported (+6.5 to +13.2); T3 levels +7.9 / +5.3 | **Strongly supported** (in distribution and on new sealed data) |
| A2 | Standard SFT's routing gain exceeds what threshold calibration reproduces | T1 P3; T2 5 / 6 cells beat E1b; **T3 H2 supported (+9.0 / +6.4)**; matched rate +9.6 / +9.5 | **Strongly supported** |
| A3 | Standard SFT's gain transfers to unseen tools | T1 supported in both; T3 secondary +7.5 / +4.9 forced | **Supported within a restricted scope** (tools excluded from this study's training; same request source) |
| A4 | Standard SFT's gain transfers to unseen tool families | T1 Qwen supported, Granite inconclusive; T3 secondary Granite +12 CALL / +6 forced | **Supported within a restricted scope** for Qwen; **Inconclusive** (registered) for Granite, with positive secondary evidence |
| A5 | Standard SFT's discrimination gain transfers to independent public benchmarks | T2: BFCL +2–3 (ceiling), MetaTool seed-dependent | **Inconclusive** (small or seed-dependent); do not claim |
| A6 | Standard SFT raises joint routing accuracy on external benchmarks | T2 +2.3 to +17.3 on all six cells | **Supported within a restricted scope** (routing-only or adapted; not official scores) |
| A7 | Hard-negative SFT improves call-decision discrimination in general | T1 +0.25 to +0.27 AUROC; T2 −3.4 to +1.9; T3 pooled +2.2 / +0.4 | **Contradicted** as a general claim |
| A8 | Hard-negative SFT improves call-decision discrimination on near-miss negative lists | **T3 H3 interaction supported (+27.0 / +24.1)**; T1 in distribution | **Supported within a restricted scope** (hard lists = dataset-offered near-miss tools; labels not human-audited) |
| A9 | Hard-negative SFT increases missed calls on tool-requiring requests | T2 −4 to −28 CALL; **T3 H3 supported (+26.9 / +19.0)**; both seeds | **Strongly supported** |
| A10 | The hard-negative missed-call cost is mostly a criterion shift | T3 matched rate R5 − R4 −1.0 (n.s.) / −3.2; forced unchanged | **Supported within a restricted scope** (secondary analysis; deployable cal-derived operating point) |
| A11 | Hard negatives cause abstention concentrated on unfamiliar tools | D-106 exploratory; T1 not reproducible; T3 cost present on all tracks (slightly larger on unseen) | **Removed** (replaced by A9 / A10) |
| A12 | SFT beats GRPO / GRPO adds to SFT | earlier PT phases; not tested in Tiers 1–3 | **Removed** from the ACL framing (pre-ACL results, appendix only) |

## B. Input-side optimization and thresholds

| # | Claim | Evidence | Class |
|---|---|---|---|
| B1 | Input-side methods (S1–S4, E2) move the call criterion, not discrimination | UTRB / confirm3 (7B); E2 GEPA | **Supported within a restricted scope** (the tested methods and configurations) |
| B2 | A corrected, model-specific GEPA does not improve discrimination of the 1.5B / 2B routers | **T3 H1 not supported**; upper bounds < +3; matched rate +0.4 / 0.0 | **Supported within a restricted scope** (official GEPA 0.1.4, local 7B reflector with about 40 % empty reflections, 3,000 calls per run, 2 seeds) |
| B3 | Prompt optimization is ineffective for tool routing | — | **Removed** (overgeneralization) |
| B4 | GEPA's selected gain equals a calibrated threshold | T3 Qwen R3 64.4 vs R2 64.4; criterion shift | **Supported within a restricted scope** (one selected prompt) |
| B5 | Optimizer results are robust across optimization seeds | only 1 of 4 runs changed the prompt | **Inconclusive** (not assessable) |
| B6 | GEPA's own Pareto gains are selection noise and propensity | E2; T3: +3–5 Pareto points, none carried over to `sel` | **Supported within a restricted scope** |
| B7 | Fixed historical thresholds transfer badly under prevalence shift | T1 dev / eval mismatch; T2 Qwen −11.6 / +10.2; T3 Qwen CALL −31.0 | **Strongly supported** (expected from prior-shift theory; empirical size only) |
| B8 | A development-calibrated threshold is a necessary baseline but cannot create discrimination | T3 R2 ≈ R0 on AUROC; H2 | **Strongly supported** |
| B9 | Prevalence-adjusted (Saerens-type) thresholds recover much of the criterion cost | T3 descriptive: R5 at p = 0.1, +10.5 / +11.7 | **Exploratory** (assumes a known prior; uncalibrated scores) |

## C. Evaluation methodology

| # | Claim | Evidence | Class |
|---|---|---|---|
| C1 | Joint accuracy conceals material missed-call regressions | **T3 H4 supported** (R5 − R0 +4.0 / +1.5 joint, −15.9 / −7.4 CALL; Granite R1 − R0) | **Strongly supported** (the concept is known, ToolFailBench; the specific case is new) |
| C2 | Method rankings reverse under prevalence and negative-construction shift | **T3 H5 supported** (27 / 22 reversals) | **Strongly supported** (expected in kind, Brabec 2020; tool-routing size and sign are new) |
| C3 | Tool novelty changes which method wins | T3: no seen-vs-family reversal | **Contradicted** (tool novelty shifts levels only) |
| C4 | Separating criterion and discrimination is a novel framework | — | **Removed** (SDT; prior LLM applications) |
| C5 | Leakage-controlled benchmark protocol (family / alias buffers, lexical + semantic near-duplicate rules) | ACL-1, ACL-6 audits | **Supported within a restricted scope** (checkpoint-training independence; project-history partial; foundation model unknown) |
| C6 | Any external dataset is uncontaminated | — | **Removed** |
| C7 | Results generalize beyond 1.5B / 2B models or to other families | two families | **Inconclusive** (not tested) |
| C8 | The evaluation-noise floor of the scoring setup is about 0.1 points | T3 Granite P0-equivalent arms | **Exploratory** (added after the holdout opened) |
