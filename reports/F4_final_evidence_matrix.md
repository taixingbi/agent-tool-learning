# F4 — Final claim-to-evidence matrix for Paper 1 (D-105)

This matrix supersedes `paper1-post-training/manuscript/v1.1_2026-12-28/claim_evidence_matrix.md` for manuscript
v1.2. The earlier matrices are kept unchanged.

**Evidence classes.**

| Class | Meaning |
|---|---|
| **CONF** | registered contrast on a sealed set evaluated once (Paper-1 confirm, confirm2, confirm3) |
| **SCREEN** | registered contrast on UTRB-v1, inspected during development |
| **EXPL** | post hoc or exploratory; every F2 sensitivity analysis is EXPL |
| **DESC** | single run, cross-set comparison or estimate |

**Final strength.**

| Strength | Meaning |
|---|---|
| strong | survives every feasible sensitivity analysis and random label noise up to 20 % |
| moderate | holds at the registered mix or set, but depends on a stated condition |
| weak | registered, but fragile under F2 |
| hypothesis | consistent with the evidence, not tested |

**Common to every claim.**
- Labels are rule-derived. There is no human label validation: the research owner declined annotation.
- One model family: Qwen2.5, 1.5B and 7B.
- Single-decision routing only.

**Checkpoints (all on Qwen2.5).**

| Name | Checkpoint |
|---|---|
| base 1.5B | Qwen2.5-1.5B-Instruct @ 989aa79 |
| SFT | LoRA adapter, sha256 `11ff784a…` |
| GRPO-anchoring | `hn_merged` (`65a013eb…`) + adapter (`39b99875…`) |
| 7B | Qwen2.5-7B-Instruct @ a09a354 |

---

## A. Input-side optimization does not reach the +3 pp minimum meaningful effect

| Field | Content |
|---|---|
| Statement (v1.2) | On confirm3 (50 % NO_CALL), none of six preselected description or prompt arms reached +3 pp joint accuracy, and none improved forced-choice discrimination. Their joint effects were call-propensity shifts, so they depend on the NO_CALL share. Bounds the optimizers tested. |
| Supporting experiments | E1 confirm3 C1–C6 (CONF); S1–S4, E2 on UTRB-v1 (SCREEN); matched-call-rate controls (CONF on confirm3, SCREEN on UTRB-v1) |
| Dataset, n | confirm3: 440 requests / 2,200 items (220 tool, 220 NO_CALL); UTRB-v1: 568 / 2,840 |
| Checkpoints | 7B (P0, Q2, P3T, QC2, P0-Cal); base 1.5B (P0, L3, P3) |
| Status | registered (E1 freeze `9fa4bd5`; S1–S4, E2 freezes) |
| Effect, CI (registered) | C1 +0.36 [−0.55, +1.27]; C2 +0.50 [−0.41, +1.36]; C3 0.00 [−0.36, +0.36]; C4 +0.32 [−0.50, +1.09]; C5 −0.50 [−1.82, +0.77]; C6 −0.14 [−1.68, +1.41]. Forced choice: 7B arms within +0.27; 1.5B P3 −3.91 [−5.70, −2.23]. Matched call rate: ≤ +0.86 [0.00, +1.68] |
| Sensitivity (EXPL) | Upper bound < +3 in every flag-based exclusion (S1a, S1b, S2b, S6, S7). Exception: C6 +5.46 [+3.54, +7.44] in the familiar-gold exclusion (88 % NO_CALL items; NO_CALL +7.4, correct tool −9.0). Random noise: holds ≥ 99.8 % of symmetric draws to ε = 0.20; one-sided ε = 0.20: C6 holds in 26 %. Adversarial: 9–16 targeted requests (2–4 %) lift an upper bound to +3 |
| Known limitations | six arms confirmed, others screening only; GEPA one configuration with a template defect, one seed, a 7B reflection model, selected prompt = P0; UTRB-v1 inspected repeatedly; per-K precision low |
| Final strength | **strong** (no discrimination gain; no +3 pp at the evaluated mix); **moderate** (joint across label mixes) |

## B. SFT improves the 1.5B router substantially

| Field | Content |
|---|---|
| Statement (v1.2) | SFT improved joint accuracy by +16.4 pp (confirm2) and +16.2 pp (confirm3), similarly on unseen and seen tools (confirm2), and the gain survives every feasible exclusion and hypothetical label noise. |
| Supporting experiments | confirm2 C1 (CONF, D-095); confirm3 C7, C8 (CONF, E1); Paper-1 confirm Q1 (CONF, 3 seeds); UTRB-v1 (SCREEN) |
| Dataset, n | confirm2 609 / 3,045; confirm3 440 / 2,200; Paper-1 confirm 1,388 items |
| Checkpoints | SFT vs base 1.5B (also vs base + L3) |
| Status | registered |
| Effect, CI | confirm3 +16.18 [+13.91, +18.45]; C8 +16.68 [+14.36, +19.00]; confirm2 +16.35 [+14.38, +18.42]; Paper-1 +7.08 [+5.69, +8.57]; UTRB-v1 +13.5 (+13.4 in a second run) |
| Sensitivity (EXPL) | confirm3 feasible subsets +15.40 to +16.78 (all lower bounds ≥ +13.11; familiar-gold exclusion +16.31); confirm2 subsets +14.97 to +17.51 (unseen tools +17.03). ε = 0.20 random noise: mean +9.7, lower bound > +3 in 100 % of draws. Adversarial: 31 requests (7 %) to reach lower bound +3 |
| Known limitations | one base family; LoRA; one recipe; the size of the gain depends on the base model's over-calling on each set |
| Final strength | **strong** |

## C. SFT's gain is mostly improved discrimination, not only propensity

| Field | Content |
|---|---|
| Statement (v1.2) | Forced choice rose by +13.9 pp (confirm3) and +9.6 pp (confirm2). No threshold on the base model's own call score, even one chosen on the test set, closes more than 2.6 of the 16.2 pp. SFT also abstains more (NO_CALL +16.7 on confirm3). |
| Supporting experiments | confirm3 forced choice and AUROC (CONF, registered instruments); confirm2 forced choice (CONF); oracle re-thresholding (EXPL, F2 §4) |
| Dataset, n | confirm3 1,100 tool items / 220 requests; confirm2 1,520 tool items |
| Checkpoints | SFT, base 1.5B |
| Status | registered instruments; the oracle bound is post hoc |
| Effect, CI | forced choice +13.91 [+10.83, +16.94]; ΔAUROC (exact) +0.051; SFT − oracle-thresholded base +13.55 [+11.36, +15.64] |
| Sensitivity (EXPL) | forced choice +12.5 to +13.9 over feasible subsets (familiar-gold exclusion +11.72 [+5.88, +18.46]); holds in 88 % of draws at ε = 0.20; grows with K (+6.8 at K = 5 to +22.7 at K = 100) |
| Known limitations | forced choice is measured by constrained decoding over candidate names; the 7B frontier comparison has no forced choice |
| Final strength | **strong** |

## D. SFT versus the prompted 7B (secondary)

| Field | Content |
|---|---|
| Statement (v1.2) | On confirm3 the fine-tuned 1.5B at least matched the prompted 7B. The registered +2.7 pp was confined to tool items with mostly SFT-training gold tools, was not detected without them, was fragile to a few label errors, and was not detected on confirm2 or UTRB-v1. |
| Supporting experiments | confirm3 C9 (CONF); confirm2 C4 (CONF); UTRB-v1 (SCREEN); F2 subsets, noise and decomposition (EXPL) |
| Dataset, n | confirm3 440 / 2,200 (196 disagreement items in 114 requests; 108 with a nonzero net) |
| Checkpoints | SFT vs 7B P0 |
| Status | registered (C9, Holm over 9); sensitivity post hoc |
| Effect, CI | confirm3 +2.73 [+1.05, +4.36] (Holm 0.015); confirm2 +0.23 [−1.67, +2.07]; UTRB-v1 +1.65 [−0.39, +3.70] (registered counterpart; +1.48 to +1.65 across stored runs); forced choice +2.27 [−0.27, +4.78]; both at frozen thresholds +0.59 [−1.23, +2.32] |
| Sensitivity (EXPL) | familiar-gold exclusion **+0.32 [−1.60, +2.13]**; adversarial m = 3 requests (0.68 %) to lose significance, 9 to reach 0; ε = 0.10: 81 % (symmetric) / 54 % (one-sided) of draws hold; heuristic-flag exclusion +1.55 [+0.05, +3.00] |
| Known limitations | 87 % of confirm3 tool requests have an SFT-training gold (familiar-tool advantage); rule-derived labels decide it; one 7B prompt |
| Final strength | **weak** (secondary; must not be a headline) |

## E. Frozen thresholds do not transfer across NO_CALL constructions

| Field | Content |
|---|---|
| Statement (v1.2) | A frozen SFT threshold added +3.4 pp on confirm2 and cost −2.1 pp on confirm3. This is accounted for by documented NO_CALL score distributions (10.8 % vs 1.5 % of NO_CALL items above τ; similar tool-item cost). Attribution to NO_CALL construction is a hypothesis. |
| Supporting experiments | confirm2 calibrated SFT (CONF; descriptive contrast); confirm3 D6 (CONF, descriptive); F1 construction metrics and F2 §5 (EXPL / DESC) |
| Dataset, n | confirm2 609 / 3,045; confirm3 440 / 2,200 |
| Checkpoints | SFT with τ = 2.868 (top-20 score) |
| Status | thresholds frozen before evaluation; explanation post hoc |
| Effect, CI | confirm2 +3.45 [+1.74, +5.15] (F2 bootstrap); confirm3 −2.14 [−3.73, −0.59]; also 7B P0-Cal = P0 on confirm3 (0.00) |
| Sensitivity (EXPL) | n/a (descriptive decomposition: NO_CALL +13.3 / tool −6.5 on confirm2; +3.7 / −8.0 on confirm3) |
| Known limitations | sets differ in source, language and tool familiarity as well as construction; no manipulation |
| Final strength | **strong** as an observation; **hypothesis** as a causal explanation |

## F. SFT versus GRPO

| Field | Content |
|---|---|
| Statement (v1.2) | In this setting (1.5B, LoRA, binary reward), SFT beat GRPO from base at matched GPU time in every seed pair. No GRPO variant improved forced choice beyond SFT, and GRPO after SFT changed only the call decision, consistent with reward saturation. Not a general claim about GRPO. |
| Supporting experiments | Paper-1 confirm Q1–Q6 (CONF, 3 seeds); confirm2 multi-seed and C3 (CONF); confirm3 D7 (CONF, descriptive); reward-saturation sampling (DIAG on development data) |
| Dataset, n | Paper-1 confirm 1,388 items; confirm2 609 / 3,045; confirm3 440 / 2,200 |
| Checkpoints | SFT seeds 42/43/44; GRPO from base seeds 42/43/44; SFT→GRPO; HN-SFT → GRPO-anchoring |
| Status | registered (Paper-1 confirm, confirm2); confirm3 GRPO arm descriptive |
| Effect, CI | SFT − GRPO +2.86 [+1.95, +3.79]; matched GPU time +3.12 [+2.16, +4.13]; equal prompts +0.72 [−0.29, +1.73] (inconclusive); (SFT→GRPO) − SFT −0.43 (equivalent within ±1 pp, 90 % CI [−0.79, −0.14]); confirm2 SFT 82.55 ± 0.63 vs GRPO 72.19 ± 2.10; GRPO-anchoring − HN-SFT +1.71 [+0.82, +2.63]; confirm3 GRPO-anchoring − SFT −5.55 [−7.77, −3.41] |
| Sensitivity (EXPL) | GRPO-anchoring − SFT follows the label mix (confirm2: +3.2 to +6.8 on NO_CALL-heavy subsets, −4.4 to −5.8 on tool-heavy ones); forced choice within ±1.4 |
| Known limitations | one reward design, one model size, LoRA, ≤ 300 steps; other variants one seed |
| Final strength | **strong** within the setting; mechanism specific to the reward design |

## G. Secondary observations (not headline claims)

| Observation | Evidence | Class | Strength |
|---|---|---|---|
| A hard-negative gain on UTRB-v1 (+7.7) reversed on confirm2 (−5.0 calibrated) | confirm2 C2 | CONF | strong (observation) |
| Prompts are harmless on the 7B, harmful on the 1.5B (interaction +2.89 [+1.06, +4.68]) | S3 | SCREEN | moderate; the 1.5B harm did not replicate on confirm3 joint (−0.14), its forced-choice damage did (−3.9) |
| The frontier model (Kimi K3.1) selects tools better (confirm2 correct tool 95.6 vs 88.0) but abstains less | confirm2 C5 | CONF (one non-deterministic run) | moderate; cost estimated, not billed |
| Candidate count degrades all local routers | UTRB-v1, confirm2 by K | DESC | strong (observation) |
| Cost and latency: post-trained 1.5B about $0.02 per 1,000 decisions vs about $7.50 for the frontier model | efficiency estimates | DESC | order of magnitude only; non-normalised hardware |

## H. What the paper must not claim

- That prompt optimization, or GEPA, is ineffective in general.
- That a small post-trained model is better than, or equivalent to, the 7B or the frontier model.
- That GRPO is generally inferior to SFT.
- That NO_CALL construction causes the threshold reversal.
- That labels are validated, or that the automated audit substitutes for human review.
- That results extend to parameter generation, execution, multi-step planning or multi-agent orchestration.
