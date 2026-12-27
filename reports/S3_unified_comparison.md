# S3 — Unified identical-item comparison: prompts, model capability and post-training

**Decision:** D-100.

**Source:** `results/S3_unified.json`, produced by `s3_unified.py`. The script is descriptive: it was written after the S3 freeze, during the run, and contains no tests.

**Items:** all rows are on the same 2,840 UTRB-v1 items (568 requests).

**Method:**
- 95 % CIs from a request-clustered bootstrap.
- "Δ vs base P0" is the paired difference from 1.5B base with the original prompt.

**Protocol:** every row except the S2 / S3 prompt arms uses the original R_name prompt (P0).

**Status:** screening only (UTRB-v1 is development-era).

## 1. Agent-side prompts × model (the S2 / S3 cells)

| Router | Prompt | Joint [95 % CI] | NO_CALL acc. | Correct tool | Forced choice | Invalid | Δ vs base P0 |
|---|---|---|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B base | P0 original | 50.35 [47.22, 53.42] | 14.01 | 63.04 | 65.89 | 5.56 | — |
| Qwen2.5-1.5B base | P4 optimized | 47.68 [44.75, 50.53] | 23.81 | 56.01 | 59.90 | 4.40 | −2.68 |
| Qwen2.5-1.5B SFT | P0 original | 63.98 [60.53, 67.25] | 13.33 | 81.66 | 82.47 | 0.46 | +13.63 |
| Qwen2.5-1.5B SFT | P4 optimized | 62.57 [59.05, 65.95] | 11.97 | 80.24 | 80.86 | 0.25 | +12.22 |
| Qwen2.5-7B | P0 original | 62.32 [59.22, 65.35] | 20.68 | 76.86 | 79.76 | 0.70 | +11.97 |
| Qwen2.5-7B | P4 optimized | 62.54 [59.40, 65.56] | 25.44 | 75.49 | 79.14 | 0.63 | +12.18 |
| Qwen2.5-7B | P3 (best 7B arm) | 63.20 [60.11, 66.13] | 26.12 | 76.15 | 79.57 | 0.77 | +12.85 |

The remaining arms are in [S3_cross_model_prompt_transfer.md](S3_cross_model_prompt_transfer.md) §2.

## 2. Existing post-training checkpoints and historical references (P0 prompt; no new runs)

| Router | Joint [95 % CI] | NO_CALL acc. | Correct tool | Forced choice | Δ vs base P0 |
|---|---|---:|---:|---:|---:|
| 1.5B SFT (original; 3 seeds: 63.84 / 63.73 / 64.72) | 63.84 [60.39, 67.15] | 13.06 | 81.57 | 82.38 | +13.49 |
| 1.5B GRPO (original; 3 seeds: 53.98 / 54.82 / 54.61) | 53.98 [50.74, 57.25] | 10.48 | 69.17 | 70.40 | +3.63 |
| 1.5B GRPO, extended | 55.67 | 10.88 | 71.31 | 72.64 | +5.32 |
| 1.5B SFT → GRPO | 64.12 | 14.29 | 81.52 | 82.57 | +13.77 |
| 1.5B SFT → GRPO, filtered | 64.01 | 13.74 | 81.57 | 82.57 | +13.66 |
| 1.5B hard-negative SFT | 71.58 [68.66, 74.37] | 73.47 | 70.93 | 81.66 | +21.23 |
| 1.5B GRPO from hard-negative SFT (uniform / dynamic / anchored) | 72.15 / 72.04 / 72.15 | 64.9 / 68.0 / 64.8 | 74.7 / 73.4 / 74.7 | 82.0 / 82.3 / 82.0 | +21.7 to +21.8 |
| 7B, P0, 2026-12-26 run (reproducibility reference) | 62.36 | 20.68 | 76.91 | 79.76 | +12.01 |
| Kimi K3.1 (historical, P0 prompt; joint only, no constrained decoding) | 69.37 [65.74, 72.92] | 7.76 | 90.88 | n/a | +19.01 |

**Checks on reused rows:**
- **SFT P0:** the S2 window's SFT P0 cell (63.98) and the original SFT collection (63.84) differ by 0.14 pp.
- **7B P0:** the new 7B P0 cell and the 2026-12-26 run differ by 0.04 pp.

**Kimi:** a historical run; no new Kimi evaluation was made. Its protocol is compatible for joint accuracy and its components: the same P0 system sha `54d6a648`, the same items and the same parser. It has no forced choice and no log-probs, so it has no AUROC or matched-call-rate analysis.

## 3. What the comparison shows

**1. Prompts are the smallest lever.**
- **Prompts:** across both 1.5B models and the 7B, the agent-side prompts move joint accuracy by −2.7 to +0.9 pp.
- **Capability:** moving from the 1.5B base to the 7B checkpoint adds +12.0 pp.
- **Post-training:** at 1.5B, standard SFT adds +13.6 pp and hard-negative SFT or GRPO from it adds +21–22 pp.

**2. Post-training at 1.5B matches or beats the 7B and the transferred prompts.**
- **SFT vs 7B:** 1.5B SFT with P0 is level with the 7B with any prompt: SFT P0 − 7B P0 = +1.65 [−0.39, +3.70].
- **Hard-negative SFT vs 7B:** the 1.5B hard-negative SFT router is about 8–9 pp above the best 7B prompt arm (63.20), and about 2 pp above the historical Kimi K3.1 joint.
- **Caveat:** that router's advantage comes largely from NO_CALL accuracy, the abstention trade-off recorded in D-084 to D-088. Its correct-tool accuracy, 70.9 %, is below the 7B's 76.9 %.

**3. The prompts do not reach the post-trained models' operating points.**
- **Where they move NO_CALL:** on 1.5B base the prompts raise NO_CALL accuracy (14 → 24 %), and on 7B they raise it slightly (21 → 26 %).
- **The cost:** both come with lower correct-tool accuracy.
- **Compared with hard-negative SFT:** that router reaches 73 % NO_CALL accuracy, so the prompts remain far from it.

**4. GRPO checkpoints have no prompt cells.**
- **What exists:** the existing GRPO checkpoints have predictions only with P0.
- **What would be needed:** S3 ran no GRPO × prompt cell, because that would need the 1.5B window server (downtime) and was outside the approved scope. The S2 SFT result, where every prompt cost 0.9–1.5 pp, is the closest evidence for post-trained routers.
