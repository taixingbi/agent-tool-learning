# Paper 1 ACL extension — ACL-2: post-training results

**Decision:** D-106. **Date:** 2026-12-28.

**Status:** **no new post-training run was executed in this phase.** The only authorized GPU node is down (see [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md)).

**Contents:**
1. the existing Qwen post-training evidence that the registered replication tests;
2. the reproducibility evidence available now;
3. what the execution session must produce.

**No new number in this report is confirmatory.**

## 1. Existing Qwen2.5-1.5B evidence (registered results from earlier phases)

| Result | Set | Value | Class |
|---|---|---|---|
| SFT − base, joint | confirm3 | +16.18 [+13.91, +18.45] | confirmed (E1) |
| SFT − base, joint | confirm2 | +16.35 [+14.38, +18.42] | confirmed (D-095) |
| SFT − base, forced choice | confirm3 | +13.91 [+10.83, +16.94] | confirmed |
| Hard-negative SFT − control SFT (same requests and labels, N3) | N2 eval | +10.8 joint (one seed) | pilot (D-086) |
| SFT → GRPO − SFT | UTRB-v1 | +0.3 [−0.1, +0.7] joint | screening |
| Label-anchoring GRPO − its start (merged hard-negative SFT) | UTRB-v1 | +1.0 joint (72.2 vs 71.2) | screening |

## 2. Reproducibility evidence available now

| Arm | Seeds | Spread | Source |
|---|---|---|---|
| Original SFT (`train_sft`, 500 steps) | 42 / 43 / 44 | UTRB-v1 joint 63.8 / 63.7 / 64.7; forced 82.4 / 82.2 / 82.8 | PT-R2 multi-seed (D-078) |
| Original GRPO from base | 42 / 43 / 44 | UTRB-v1 joint 54.0 / 54.8 / 54.6 | PT-R2 |
| Hard-negative / control SFT (N3) | 42 only | — | N3 |
| Any non-Qwen model | — | **none** | — |

- **Original SFT:** the 1.5B Qwen SFT result is seed-stable (spread under 1 pp).
- **Hard-negative SFT:** its seed stability is **unknown**.
- **The registered plan** runs seed 43 for M3 and M4 of both families when the window allows.

## 3. Exploratory evidence on generalization of post-training (ACL-3; Qwen; post hoc)

Forced-choice gain over base on **leakage-strict** subsets:

| Arm | Seen tools | Unseen tools | Held-out families |
|---|---|---|---|
| original SFT | +18.7 (UTRB-v1) / +9.3 (confirm2) | +12.6 / +9.1 | — (trained on them) |
| control SFT | +13.7 | +10.8 | +14.1 |
| hard-negative SFT | +19.0 | +11.8 | +16.3 |

**Hard negatives improve discrimination but raise abstention on unfamiliar tools.** As a result, hard-negative SFT's **joint** gain on unfamiliar tools is the smallest of the SFT arms: +5.6 on families, and negative on confirm2's unseen tools. See [ACL2_call_propensity_analysis.md](ACL2_call_propensity_analysis.md).

## 4. What the execution session must produce (registered)

| Output | Arms |
|---|---|
| Granite M0, M3, M4 (+ M2, M5 optional) on the sealed ACL-1 eval; dev rows for M1 | primary |
| Qwen M0, M3, M4 retrained on ACL-1 | primary (P5) and replication |
| Seed 43 of M3 / M4 | reproducibility |
| Training logs: s/step, peak memory, maximum temperature, utilisation | Responsible NLP checklist (compute) |

**Analysis:** `acl2_analyze.py` runs once, unchanged, on the complete arm set (frozen in `results/ACL1_freeze.json`).
