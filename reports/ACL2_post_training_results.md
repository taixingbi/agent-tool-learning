# Paper 1 ACL extension — ACL-2: post-training runs and results

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Status:** executed on gpu-node-1 in one maintenance window. Window details: [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md) and §4 below.

## 1. Training configuration (frozen; unchanged from the preregistration)

| Setting | Value (both families) |
|---|---|
| Method | LoRA r 16, α 32, dropout 0.05, all attention and MLP projections (`q,k,v,o,gate,up,down`) |
| Optimizer | AdamW; lr 1e-4, cosine schedule, warmup 3 %, weight decay 0, grad-norm clip 1.0 |
| Batch | 2 per device × 8 accumulation = **16 effective**; the OOM fallback was not needed in any run |
| Steps | 250 = one epoch over 4,000 requests; **final step used**, no checkpoint selection |
| Max length | 3,328 tokens; gradient checkpointing; bf16 |
| Loss | completion-only (the tool name or `NO_CALL` plus end-of-turn token) |
| Configs | `paper1-post-training/configs/acl1_sft_granite.yaml`, `acl1_sft_qwen.yaml` (hashes in the freeze) |

**M3 and M4 are matched in:**
- requests, gold labels and request text: 4,000 requests (2,280 tool / 1,720 NO_CALL), verified identical on (pid, label, K, gold name, request text) before training;
- the K distribution: K = 5: 783, 10: 1,263, 20: 1,020, 50: 568, 100: 366;
- steps, batch, learning rate, LoRA settings and seed.

**They differ only in the distractor candidates:**
- M3 (`train_std`) uses random distractors;
- M4 (`train_hn`) uses semantic and lexical hard negatives.

**Token counts:** Granite 3.25 M per arm, Qwen 2.82 M per arm. They are nearly equal between M3 and M4, because K is matched and descriptions have similar lengths.

## 2. Runs (seed 42; seed-43 runs in §3)

| Run | Model | Arm | s / step | Train min | Peak reserved GB | Mean train loss | Dev val loss at steps 62 / 124 / 186 / 248 | Adapter sha256 (prefix) | Input content sha256 (prefix) |
|---|---|---|---|---|---|---|---|---|---|
| g_m3_s42 | Granite | M3 | 11.22 | 46.8 | 22.78 | 0.042 | 0.439 / 0.582 / 0.476 / 0.439 | `f5b4b9bc9f970657` | `720f77d075a873da` |
| g_m4_s42 | Granite | M4 | 11.19 | 46.6 | 23.07 | 0.101 | 0.243 / 0.146 / 0.140 / 0.177 | `3365e529e517009c` | `d9ff108cc307bebc` |
| q_m3_s42 | Qwen | M3 | 5.83 | 24.3 | 22.22 | 0.057 | 0.547 / 0.496 / 0.625 / 0.565 | `ed1d88564c29adfb` | `6a699d6e25f990c3` |
| q_m4_s42 | Qwen | M4 | 5.84 | 24.3 | 22.06 | 0.143 | 0.269 / 0.234 / 0.223 / 0.217 | `ae2067cb08fde5a1` | `c27a725203af7e55` |

**Validation loss** is on `val_dev`, which uses the dev requests with random distractors, so its scale is not comparable between M3 and M4. It is logged for monitoring only; there was no selection.

**Adapter checks:** every saved adapter reloads with identical tensors (max abs difference 0.0). The bf16 logit agreement after reload is 98.1–99.2 % argmax, the same range as the N3 runs (0.96–1.03 max logit difference). The full sha256 values are in `ckpt/acl/*/run_summary.json` on the node. The weights are not committed.

## 3. Seed 43

| Run | s / step | Train min | Peak reserved GB | Mean train loss | Adapter sha256 (prefix) |
|---|---|---|---|---|---|
| g_m3_s43 | 11.25 | 46.9 | 23.19 | 0.041 | `eb348ecdab9e4ce9` |
| g_m4_s43 | 11.21 | 46.7 | 23.15 | 0.108 | `0a5be166a034f668` |
| q_m3_s43 | 5.83 | 24.3 | 23.17 | 0.060 | `7acb16f64ff524b6` |
| q_m4_s43 | 5.85 | 24.4 | 23.14 | 0.151 | `8c770e65af7a5d76` |

**Configuration:** identical to seed 42 except `--seed 43`. All runs used 2 × 8 with no OOM.

**Seed 43 is a genuinely different run.** Its adapter hashes differ from seed 42's. On dev, 40 of 480 Granite M3 predictions differ, and p_call differs on 479 of 480 rows; the equal Granite M3 dev joint (68.13 %) is a coincidence.

Results: [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md) §6.

## 4. Compute and maintenance window

**Hardware and service:**
- **GPU:** RTX 3090 24 GB on gpu-node-1.
- **Window:** one maintenance window. The shared Qwen2.5-7B vLLM service was stopped at 2026-12-28 20:29:30 ET after a preflight confirmed it was idle (0 running, 0 waiting, no client connections).

**Hardware guard** (641 samples at 30 s):
- peak 77 °C (stop threshold 85 °C sustained, never reached);
- no NVRM Xid;
- disk free ≥ 334 GB throughout;
- no hardware stop.

**Service downtime:** **20,153 s = 5 h 36 min**, from SIGTERM at 20:29:23 ET to health 200 at 02:05:16 ET. The service was restored with the recorded original launch line and verified:
- argv identical to the original;
- `/v1/models` = Qwen/Qwen2.5-7B-Instruct with max_model_len 4096;
- test inferences "2+2" → 4 and "capital of France" → Paris;
- GPU memory 20,205 MiB, as before the window;
- health 200 again 60 s later.

The watchdog was disarmed, and no experimental process remained.

**GPU time:** about 5.6 GPU-hours of exclusive RTX 3090 use:
- 8 training runs, 284 min of optimizer time (seed 42: 142 min; seed 43: 142 min);
- model loading and validation evaluations: about 3 min per run;
- inference: about 48 min (Granite 21, Qwen 8, Granite seed 43 13, Qwen seed 43 6).

## 5. Results

See [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md) §2–5 and `results/ACL4_tables.md`.

**Summary:**
- **SFT and tool choice:** SFT raises forced-choice tool accuracy in both families. Over M0, the gains are Granite +6.5 pp and Qwen +13.2 pp, with Holm-significant primaries P1, P2, P3 and P5.
- **Hard negatives:** they add a little discrimination (Granite P6 +2.9, below the +3 pp minimum meaningful effect; Qwen +1.4). Their large effect is on the call decision:
  - NO_CALL accuracy: +25.5 pp (Granite) and +35.9 pp (Qwen) over M3;
  - call AUROC: 0.54 → 0.81 and 0.55 → 0.83.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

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
