# S4-E — Unified comparison across S1–S4 and post-training (D-101)

**Status:** descriptive, written after the S4 freeze; UTRB-v1 screening (development-era).

**Source:** `results/S4_unified.json`, from `paper1-post-training/skills/s4_unified.py`.

**Method:**
- All rows are on the same 2,840 UTRB-v1 items, with request-clustered CIs and paired differences.
- Nothing new was evaluated: the S1–S3 and checkpoint rows are the existing predictions, hashed in the JSON.
- The Kimi K3.1 row is copied from S3 (P0 prompt; no paired CI against S4).

## 1. Summary table (joint %, selected rows; the full list is in the JSON)

| Lever | Row | Model | joint [95 % CI] | NO_CALL | forced | call rate | Δ vs 7B P0 (S4) [CI] | Δ vs 1.5B base P0 |
|---|---|---|---|---:|---:|---:|---|---:|
| **post-training** | GRPO-uni (best) | 1.5B | **72.15** [69.33, 74.82] | 64.90 | 82.00 | 72.99 | **+9.86 [6.87, 12.82]** | +21.80 |
| post-training | SFT-hard-negatives | 1.5B | 71.58 | 73.47 | 81.66 | 66.83 | +9.30 [5.99, 12.61] | +21.23 |
| frontier (historical) | Kimi K3.1, P0 | — | 69.37 | 7.76 | — | — | n/a | n/a |
| post-training | SFT (original) | 1.5B | 63.98 | 13.33 | 82.47 | 94.68 | +1.69 [−0.35, 3.73] | +13.63 |
| S1 tool descriptions | SFT, L1 | 1.5B | 64.01 | 13.20 | 82.33 | — | +1.73 | +13.66 |
| **S4 prompts (7B)** | P3-Transfer | 7B | 63.20 | 26.12 | 79.57 | 88.10 | +0.92 [−0.07, 1.97] | +12.85 |
| S4 | Q2 | 7B | 62.82 | 23.40 | 79.67 | 89.08 | +0.53 [−0.32, 1.37] | +12.46 |
| S4 | P0-Cal | 7B | 62.54 | 22.04 | 79.71 | 90.46 | +0.25 [−0.11, 0.60] | +12.18 |
| S4 | Q1 | 7B | 62.46 | 25.58 | 78.95 | 87.68 | +0.18 | +12.11 |
| S4 | **Q3 (= P0)** | 7B | 62.32 | 20.68 | 79.76 | 90.32 | +0.04 [0.00, 0.11] | +11.97 |
| S4 | **P0** | 7B | **62.29** [59.15, 65.32] | 20.68 | 79.71 | 90.32 | — | +11.94 [9.72, 14.26] |
| S4 | Q-Control | 7B | 61.94 | 21.36 | 79.24 | 89.65 | −0.35 | +11.59 |
| S3 prompts (7B) | best S3 (P3) / worst (P2) | 7B | 63.20 / 61.76 | — | — | — | +0.92 / −0.53 | — |
| S2 prompts (1.5B) | base P3 / P4 | 1.5B | 48.52 / 47.68 | — | — | — | — | −1.83 / −2.68 |
| S1 tool descriptions | base, L0–L3 | 1.5B | 50.25–50.56 | — | — | — | — | −0.10 to +0.21 |
| baseline | base P0 | 1.5B | 50.35 | 14.01 | 65.89 | — | −11.94 | — |

Call rate is the share of all items with a tool call.

## 2. Effect size by lever (on the same items)

| Lever | Range of effect vs its own baseline (joint) |
|---|---|
| S1: tool-description rewriting (1.5B base and SFT, L1–L3 vs L0) | −0.32 to +0.14 pp; no CI excludes 0 |
| S2: agent-side prompts (1.5B base / SFT, P1–P4flat vs P0) | base −2.68 to −1.58 pp; SFT −1.51 to −0.92 pp; **all 10 CIs below 0** (harmful) |
| S3: transfer of the S2 prompts to the 7B | −0.56 to +0.88 pp; no CI excludes 0 |
| **S4: 7B-specific prompt optimization** (Q1, Q2, Q3, QC) | **−0.35 to +0.53 pp**; Q3 found no accepted edit |
| S4: threshold calibration (P0-Cal) | +0.25 pp |
| Model scale (1.5B → 7B, P0) | **+11.9 pp** |
| Post-training of the 1.5B (best SFT/GRPO vs base) | **+21.8 pp** |

## 3. Readings

1. **Prompt-side levers are exhausted at both scales.**
   - Across S1–S4, 26 prompt or description variants were screened on the same items (6 in S1, 10 in S2, 5 in S3, 5 in S4).
   - **None improved joint with a CI excluding 0.** The best point estimate is +0.88 pp (P3 on the 7B, in both S3 and S4).
   - All 10 S2 variants were significantly harmful on the 1.5B.
2. **The 7B's gap to the post-trained 1.5B is abstention.**
   - On forced choice (tool selection with no option to abstain) the 7B (79.7 %) is within about 2–3 pp of the post-trained 1.5B models (81.7–82.9 %).
   - On NO_CALL the gap is large: 7B 20.7 % vs 64.9–73.5 % for hard-negative SFT and the GRPO variants.
   - The ~10 pp joint gap is almost entirely the NO_CALL gap, and S4 shows a prompt cannot close it on this model (`S4_call_propensity_analysis.md`).
3. **Post-training on hard negatives, not scale or prompting, is what changes abstention.**
   - The original SFT checkpoint (NO_CALL 13 %) is no better than the base at abstaining.
   - Only the hard-negative SFT and GRPO rows reach 65–73 %.
4. **Kimi K3.1** (historical, P0 prompt) has a high joint with very low NO_CALL (7.8 %). It is a strong selector that over-calls, like the 7B. It is a reference only: no paired CI, no forced choice.

## 4. Caveats

- UTRB-v1 has been inspected across many development phases. These are screening numbers, not confirmatory estimates; confirm3 remains sealed.
- Post-training rows all use the P0 prompt and the 1.5B model. A 7B post-training row does not exist, and producing one would need training, which is outside S4's scope.
