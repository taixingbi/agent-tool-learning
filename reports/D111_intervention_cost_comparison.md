# D-111 intervention cost comparison (Qwen2.5-1.5B-Instruct, routing)

**Scope:** what each intervention cost to produce, and what it changed on the fresh ACL-8 holdout (190 requests, 50 % NO_CALL; point estimates with 95 % cluster-bootstrap CIs where available).

**Hardware:** one RTX 3090 (24 GB) on gpu-node-1 for every training cost.

**Kinds of figure:**
- **Measured:** logged by the run itself (run summaries, step logs).
- **Recorded:** taken from an earlier decision record.
- **Estimate:** derived, and labelled as such.

**Comparability limits:**
- The interventions use different data: SFT 4,000 demonstrations; GRPO 800 prompts × 8 rollouts.
- They have different objectives, and one seed each (seed-43 G5 only).
- This is therefore **not** a compute-matched comparison, and it supports no general statement that GRPO is more or less expensive or effective.

## 1. Production cost

| Intervention | Training data | GPU time (training) | Tokens | Peak VRAM | Optimizer / evaluator calls | Source |
|---|---|---:|---|---:|---|---|
| Threshold calibration (X + cal. τ) | 640 labelled cal items (ACL-8 cal) | 0 (inference only) | 640 greedy calls + first-token log-probs | serving only | 640 model calls; 1 threshold fit (CPU) | measured (D-111) |
| Prompt optimization (corrected GEPA, D-109 Qwen s0) | 3,028 metric calls on ACL-6 opt split | 226 s wall (inference of target + 7B reflector) | 1.20 M target prompt / 12.9 k completion; 81.5 k / 8.1 k reflection | serving only (7B FP8 + 1.5B) | 3,028 metric calls, 74 reflections (34 empty) | recorded (`ACL6_prompt_optimization_history.md`) |
| Standard SFT (G1; D-107 `q_m3_s42`) | 4,000 demonstrations, 1 epoch | 1,457 s (24.3 min) | 2.82 M processed (prompt + completion) | 22.2 GB reserved (12.3 GB allocated) | 250 optimizer steps | measured (D-107 run summary) |
| Hard-negative SFT (G2; `q_m4_s42`) | 4,000 demonstrations | 1,460 s | 2.82 M | 22.1 GB | 250 steps | measured (D-107) |
| GRPO from base (G3) | 800 prompts × 8 rollouts | 2,664 s (44.4 min) | 29.5 k generated; 4.60 M processed | 9.46 GB | 100 steps; 6,400 rollouts | measured (D-111) |
| SFT + GRPO (G4) | G1 + 800 × 8 | 1,457 + 2,633 s (68.2 min) | 2.82 M + 4.60 M | 22.2 / 9.46 GB | 250 + 100 steps | measured |
| HN-SFT + GRPO (G5, R1) | G2 + 800 × 8 | 1,460 + 2,630 s (68.2 min) | 2.82 M + 4.60 M (25.7 k generated) | 22.1 / 9.46 GB | 250 + 100 steps | measured |
| HN-SFT + GRPO (G5-R0) | as G5 | 1,460 + 2,626 s | as G5 (25.4 k generated) | as G5 | as G5 | measured |
| D-111 overheads | — | merge 30 s; R1 pilot 803 s (1,920 rollouts) | — | 9.26 GB | — | measured |

- **GRPO costs** include rollout generation, reference log-probs, the backward pass and the optimizer.
- **Rollout generation dominates GRPO:** generated tokens are few (about 4 per rollout), but every step re-processes 64 long prompts (mean 718 tokens).
- **Evaluation inference** (about 31 min of serving in the window) is excluded from every row.

## 2. Inference overhead

- **Threshold:** one extra first-token log-prob comparison per request. It is recorded in the same call (pt_eval asks for log-probs), so there is no extra model call.
- **GEPA prompt:** a longer system prompt on every request. Its token count was not re-measured in D-111. It is recorded in D-109 as a prompt-length increase and is a per-request cost.
- **LoRA adapters:**
  - unmerged LoRA serving adds about 6–8 ms P50 per request on this node (83–85 ms vs 77 ms base; recorded, D-077);
  - merged checkpoints add nothing;
  - GRPO on a merged SFT start can be merged again, at no serving overhead.
- **Merge check:** merged and unmerged SFT agree on 99.3 % (standard) and 98.9 % (hard-negative) of ACL-8 predictions, with joint differences ≤ 0.2 pp.

## 3. What each intervention changed on ACL-8 (seed 42)

| Intervention (vs its own start) | Joint Δ | CALL acc. Δ | NO_CALL acc. Δ | Forced Δ | AUROC Δ (×100) | Kind of change |
|---|---|---|---|---|---|---|
| G0 + cal. τ − G0 | +4.3 | −10.0 | +18.5 | 0 (by construction) | 0 | threshold only |
| G0 + GEPA − G0 | +3.2 [+1.7, +4.7] | −2.5 [−4.6, −0.4] | +8.8 [+6.6, +11.2] | +0.1 [−1.4, +1.8] | +0.1 [−0.8, +1.1] | threshold-like |
| G1 SFT − G0 | +12.8 [+10.7, +14.9] | +9.2 [+6.3, +12.2] | +16.3 [+12.9, +19.7] | +6.9 | +10.9 | discrimination + calibration |
| G1 + cal. τ − G1 | +4.1 | −6.6 | +14.6 | 0 | 0 | threshold only |
| G2 HN-SFT − G0 | +4.1 [+1.6, +6.6] | **−17.4** [−21.8, −12.8] | +25.5 [+21.7, +29.3] | +7.3 | +3.3 | hidden regression (D-110 H2) |
| G3 base + GRPO − G0 | +5.7 [+4.2, +7.2] | +0.9 [−1.3, +3.0] | +10.5 [+8.2, +13.2] | **+3.2 [+1.7, +4.7]** | +2.1 [+1.3, +2.8] | small discrimination gain + abstention shift |
| G4 SFT + GRPO − G1 | +1.4 [+0.5, +2.4] | −0.4 [−1.3, +0.5] | +3.3 [+1.8, +4.9] | +0.5 [−0.1, +1.3] | +0.2 [−0.2, +0.6] | small abstention shift |
| G5 HN + GRPO − G2 | +2.2 [+0.6, +3.8] | **+13.2** [+10.7, +15.7] | **−8.8** [−10.9, −6.8] | +0.7 [+0.0, +1.4] | −0.1 [−0.5, +0.4] | call-threshold shift (a new hidden regression) |

- **Effective cost of the GRPO arms:**
  - **G3:** 44 GPU-minutes for +5.7 joint, of which only the forced-choice part (+3.2) is discrimination. That discrimination gain is smaller than standard SFT's (+6.9 forced, +10.9 AUROC), which took 24 GPU-minutes and 2.8 M tokens.
  - **G4 and G5:** 44 extra GPU-minutes each, with no discrimination change. G5's joint gain survives against neither its matched-call-rate comparison (+0.7 [−0.5, +1.8]) nor the oracle-rate threshold (+0.9 [+0.1, +1.7]).
- **The cheapest intervention with the largest effect** is standard SFT followed by a development-calibrated threshold (G1 + τ: 83.6 joint).
  - GRPO on top of it (G4) does not beat it: G4 − (G1 + τ) = −2.6 [−4.2, −0.9].
  - Calibrated, they tie: (G4 + τ) − (G1 + τ) = +0.7 [−0.1, +1.4].
- **The calibrated threshold does not rescue hard-negative SFT** (G2 + τ − G2: −0.8). The cal-to-holdout shift moves the fitted threshold the wrong way.
  - So against G2, GRPO is ahead of "development-calibrated threshold adjustment": G5 − (G2 + τ) = +3.0 [+1.2, +4.7], significant but below the 3 pp MME after Holm.
  - However, the oracle-rate comparison shows a threshold at G5's call rate would almost match it.

## 4. Performance per cost (descriptive; not compute-matched)

| Intervention | GPU-min (training) | Joint Δ vs start | Discrimination change (forced / AUROC) |
|---|---:|---:|---|
| Calibration | 0 | +4.3 (G0), +4.1 (G1), −0.8 (G2) | none |
| GEPA prompt | about 4 (wall, inference) | +3.2 | none |
| Standard SFT | 24.3 | +12.8 | +6.9 / +10.9 |
| GRPO from base | 44.4 | +5.7 | +3.2 / +2.1 |
| GRPO after SFT | +43.9 | +1.4 | none |
| GRPO after HN-SFT | +43.8 | +2.2 (with NO_CALL −8.8) | none |

- **Joint Δ per GPU-minute (estimate):** SFT about 0.53 pp/min, GRPO from base about 0.13 pp/min, GRPO after SFT about 0.03 pp/min. These ratios are descriptive. They depend on the step budget (S = 100, set by the throughput rule) and the pool.

## 5. An offline baseline for Paper 2 (online continual learning)

The following measured reference points can anchor a future online-learning study, which is not started:
- **Offline best:** G1 + τ, 83.6 joint on ACL-8; G4 + τ is 84.2, a tie.
- **Cost of one offline update cycle:**
  - SFT: 24 GPU-minutes and 4,000 labels;
  - GRPO: 44 GPU-minutes and 800 prompts with automatic correctness rewards, no demonstrations.
- **Failure modes an online learner must avoid:**
  1. A reward-driven threshold drift that trades missed calls for false calls while joint accuracy rises (the G5 hidden regression).
  2. Saturation of the GRPO signal from strong starts: 60–85 % zero-variance groups.
- **Cheapest correction:** a development threshold (zero training) is cheap but brittle under calibration-to-deployment prevalence shift (G2 + τ < G2).
