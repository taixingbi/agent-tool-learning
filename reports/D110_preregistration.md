# D-110 preregistration: ACL generalization and robustness extension

**Date:** 2026-12-29 (ET).

**Freeze.** This document and every file in `results/D110_freeze.json` are frozen, committed and pushed **before any D-110 inference or training**:
- no row of a new set exists;
- no OLMo adapter exists.

**Builds on:** D-107 (Tier 1), D-108 (Tier 2), D-109 (Tier 3, ACL-6). Their frozen records are unchanged.

## 1. Audit: claims that remain insufficiently supported (from `reports/ACL_final_claim_matrix.md`)

| Gap | Current class | D-110 target |
|---|---|---|
| External generalization of the three findings beyond the xLAM-derived T1 / T3 data and the BFCL-family T2 data | A5 inconclusive; C1 / C2 shown on ACL-6 only | **Phase A:** API-Bank, an independent benchmark |
| More than two model families | C7 inconclusive (two 1.5–2B models) | **Phase B:** a third family at 7B |
| Larger scale | untested | Phase B (family and scale change together, so this is not an isolated scale effect) |
| Whether the hidden regression is LoRA-specific | untested | **Phase C:** full fine-tuning vs LoRA (conditional; exploratory) |

**Verified training implementation (D-107).**
- **Code and configs:** `src/training/sft_train.py` with `paper1-post-training/configs/acl1_sft_{qwen,granite}.yaml`.
- **Method:** LoRA r 16, alpha 32, dropout 0.05 on all seven linear projections.
- **Optimization:** lr 1e-4 cosine with warmup 0.03; batch 2 × 8 = 16 effective; 250 steps = one epoch over 4,000 examples.
- **Precision and length:** bf16; max length 3,328.
- **Loss:** completion-only.
- **Checkpoint:** the final one; no selection.

This matches the brief's reference configuration.

## 2. Data (all built before any D-110 inference)

| Set | Use | Units | Items | Construction |
|---|---|---|---|---|
| **API-Bank test** (sealed) | Phase A independent benchmark; Phase B | 399 API-call points, 212 dialogues (clusters), 49 APIs | 1,995 | `d110_apibank_build.py`. Request = dialogue context up to the API call; gold = the dataset's API name; candidates = the dataset's API name + description, unchanged. **native** (the item's own 1–4 APIs, CALL only) and **k5 / k10** CALL + gold-removed NO_CALL (distractors: the D-107 name / description Jaccard rules; GetUserToken never a distractor) |
| API-Bank cal | threshold calibration | 200 dialogues of API-Bank's own *training* split (disjoint APIs: none of the 49 test APIs) | 800 | the same k5 / k10 construction |
| **ACL-7 holdout** (sealed) | Phase B fresh internal holdout | 240 requests (80 seen / 80 unseen tool / 80 unseen family) | 1,920 | `d110_acl7_build.py` (the ACL-6 builder with every ACL-6 file now treated as prior). Each request × K {5, 20} × {rand, hard}, as CALL **and** as a gold-removed NO_CALL twin with the same distractor rules |
| ACL-7 cal | threshold calibration | 61 requests (50 seen, 11 unseen tool; quota 80, short by 19) | 488 | the same |

**Sources and licences:**
- **API-Bank:** Li et al., EMNLP 2023, MIT licence; the Hugging Face Hub copy `liminghao1630/API-Bank`. The raw files are gitignored, and their hashes are in `data/manifests/derived/pt_d110_apibank.json`.
- **ACL-7:** the same public pool as T1 / T3.

**Benchmark selection (`reports/D110_independent_benchmark_audit.md`):**
- **API-Bank chosen:** independent provenance (hand-written APIs and dialogues; not RapidAPI, not BFCL), reliable API identities and an MIT licence.
- **Rejected:**
  - **ToolBench:** its RapidAPI tools are the source of xLAM / APIGen, our training source.
  - **Gorilla APIBench:** a request's gold is one of many functionally equivalent models, so the gold is ambiguous.
  - **When2Call / BFCL:** already used, and one source family.

**API-Bank's limitations as a routing benchmark:**
- It has no native NO_CALL. NO_CALL items are gold-removed, and conclusions about NO_CALL behaviour are restricted to that construction.
- Its native K is 1–4.
- Its scores are routing-only, not the official API-Bank metric (which scores full API requests).

**Exposure audit (`results/D110_contamination.json`; before inference):**
- **API-Bank:**
  - 0 exact or normalized overlaps with any earlier project request;
  - bge-m3 maximum cosine 0.758 to the D-107 training requests and 0.852 to earlier evaluation requests, so **0 flagged**;
  - 0 of 49 gold APIs in the D-107 training candidates; 6 of 49 names occur in some earlier candidate list.
- **ACL-7:**
  - **33 of 240 requests flagged** (cosine ≥ 0.90 to D-107 training or to an earlier evaluation request, including ACL-6), so the **primary population is 207 requests**;
  - 118 of 240 requests were inputs of discontinued pre-ACL checkpoints only (never evaluated), so their normalized text exists in earlier training files;
  - seen-tool golds are D-107 training golds by design.
- **Pre-training exposure of all base models (including OLMo 2) is unknown.** OLMo 2's open training data could in principle be searched; that was not done here.

**Spent sets, never used for new confirmatory claims:**
- UTRB-v1, confirm2, confirm3;
- ACL-1, the Tier 2 test splits, ACL-6.

## 3. Models and arms

| Family | Base (pinned) | Adapters |
|---|---|---|
| Qwen2.5-1.5B-Instruct (`989aa79`) | t4_q | frozen D-107 `q_m3` / `q_m4` (seed 42) and `q_m3s43` / `q_m4s43` (seed 43); hashes checked in-window |
| Granite 3.1 2B Instruct (`bbc2aed`) | t4_g | frozen D-107 `g_m3` / `g_m4`, `g_m3s43` / `g_m4s43` |
| **OLMo 2 7B Instruct** (`allenai/OLMo-2-1124-7B-Instruct` @ `470b1fb`; Apache-2.0) | t4_o | **new** `o_m3` (standard SFT) / `o_m4` (hard-negative SFT), seed 42 |

**Why OLMo 2.** Llama 3.1 8B Instruct is gated (manual approval), and no token is available, so per the brief no time is spent on access. OLMo 2 7B Instruct (Allen AI) is the closest openly available, genuinely distinct family (not Qwen, not Granite). vLLM 0.17 supports it with LoRA serving.

**OLMo training** (`scripts/gpu/d110_train.sh`, `configs/d110_sft_olmo.yaml`):
- **The D-107 recipe unchanged:** same frozen data (`train_std` / `train_hn`, tokenized with OLMo's chat template by `d110_make_inputs.py`; mean 704, max 2,624 tokens); BF16 LoRA; same hyperparameters; final checkpoint.
- **Memory fallback (registered):** 1 × 16 (the same effective batch) on CUDA OOM.
- **Smoke test:** a bounded 6-step run (not an arm) measures memory and throughput first. If BF16 LoRA is infeasible even at 1 × 16, OLMo training is recorded as **blocked**. QLoRA would need a new package (bitsandbytes) and a changed precision, which is a protocol deviation to be documented, not done silently.
- **Seeds:** one seed (42). A second seed is optional and only if time remains.

**Arms per family:**
- R0 base (P0);
- R1 base + calibration threshold (`fit_tau` on the set's own calibration split);
- **R2 base + the D-109 selected GEPA prompt (Qwen only)**, the existing optimized prompt, not re-optimized;
- SFT and HN, each with and without the calibration threshold;
- seed-43 replicates (Qwen, Granite).

No transferred prompt is called an optimized prompt; no prompt arm exists for Granite (its selected prompt is P0) or for OLMo.

## 4. Hypotheses and primary contrasts (Holm over all 24)

For each dataset d ∈ {API-Bank, ACL-7} and family f ∈ {Qwen, Granite, OLMo}, on the **primary population** (API-Bank k5 / k10 items, all 212 dialogues; ACL-7, 207 unflagged requests):

| ID | Finding | Contrast | Metric | Registered direction and threshold |
|---|---|---|---|---|
| d.f.H1_bal | H1 intervention and attribution | SFT + cal τ − base + cal τ | joint accuracy at 50 % NO_CALL | + / 3 pp |
| d.f.H2_miss | H2 hidden regression | HN − SFT | missed-call rate on CALL items | + / 5 pp |
| d.f.H3_p01 | H3 ranking reversal | SFT − HN | joint accuracy at 10 % NO_CALL | + (significance) |
| d.f.H3_p09 | H3 ranking reversal | HN − SFT | joint accuracy at 90 % NO_CALL | + (significance) |

**Classes:** the D-109 function (`acl6_analyze.classify`; a significant effect in the opposite direction is never "supported"). The H3 ends are directional significance tests (Holm p < 0.05 in the registered direction). **A reversal is supported only if both ends are supported.**

**Finding classification per dataset:**

| Class | Rule |
|---|---|
| **supported** | supported in every evaluated family |
| **partially supported** | supported in some families |
| **contradicted** | a significant opposite-direction result and no support |
| **inconclusive** | otherwise |

A non-significant result is never read as equivalence.

**Secondary (95 % CIs, no multiplicity control):**
- forced-choice and AUROC (SFT − base; HN − SFT);
- class-conditional accuracy, false-call rate and call rate;
- **matched call rate** (deployable τ from calibration at its CALL share), which tests whether the H2 regression remains after controlling for propensity;
- subsets: ACL-7 rand vs hard (candidate-list difficulty for H3), tracks and K; API-Bank k5 vs k10 and the **native CALL-only** lists;
- seed-43 replicates;
- the Qwen GEPA prompt vs base and vs base + τ.

**Prevalence grid:** 10–90 % in steps of 10, reweighting the fixed class-conditional estimates. These are simulated prevalence shifts, not observed workloads.

**Statistics:**
- **Bootstrap:** 10,000 resamples of **whole clusters**, seed 110201. A cluster is one request with its CALL and gold-removed NO_CALL items, or one API-Bank dialogue.
- **Intervals:** paired; 95 % percentile CIs.
- **Seeds:** reported separately.

**Interpretation rules:**
- **API-Bank** answers cross-dataset generalization (Phase A gate A4).
- **ACL-7** answers cross-model generalization on fresh internal data.
- **OLMo** changes family **and** scale together, so differences are not attributed to scale alone.
- **Three families do not establish universality.**

## 5. Phase C: full fine-tuning vs LoRA (P1, conditional, exploratory)

- **Model:** Qwen2.5-1.5B-Instruct, the same frozen `train_std` / `train_hn` data and the same 250 steps × 16.
- **What changes:**
  - all parameters trainable (verified count);
  - fp32 master weights with bf16 autocast;
  - Adafactor (factored second moments, to fit 24 GB) with gradient checkpointing;
  - lr 1e-5 fixed a priori (a conventional full-fine-tuning rate, 10× below the LoRA rate). There is no learning-rate search, because time does not allow a development sweep.
- **When it runs:** only in a second window if, after window 1, at least 2 h of budget remain and a memory smoke test passes.
- **Comparison:** against the existing LoRA arms on the same sets.
- **Status:** labelled **exploratory** (one seed, no learning-rate tuning). No confirmatory claim.

## 6. Infrastructure (window `d110_w1`; `scripts/d110_run.sh`, plan `scripts/gpu/plans/d110_w1.plan`)

**Node:** gpu-node-1 only; gpu-node-2 is never contacted.

**Before stopping the shared 7B:**
- idle check (running and waiting requests, client connections);
- the recorded original launch command (`scripts/gpu/vllm_original_launch.sh`);
- EXIT-trap restoration plus a detached watchdog.

**Order:**
1. adapter hash check (8 D-107 adapters);
2. OLMo smoke test (6 steps);
3. Qwen evaluation (calibration, then sealed test);
4. Granite evaluation;
5. OLMo standard SFT;
6. OLMo hard-negative SFT;
7. OLMo evaluation.

**Monitoring:**
- **Hardware guard:** > 85 °C for 2 min, a new Xid, < 50 GB disk or an nvidia-smi failure stops our jobs, and the trap restores the service.
- **Downtime:** estimated 4.5–6 h. **No compute other than this:** no paid or cloud resources, no Bedrock.

**After the window:**
- HTTP 200; model id; 4096 context;
- test inferences;
- GPU memory back to 20,205 MiB;
- no leftover processes.

## 7. Decision rules and stopping

**Phase A gate (A4).** Each of H1–H3 on API-Bank is classified per §4 and reported separately.

**Overall:** the research decision follows from the per-dataset, per-family classes. **Experimental completion is not equated with publication readiness.**

**Stopping:**
- **OLMo:** if its training fails or its throughput makes the second arm impossible within budget, the incomplete arm is reported as blocked. There are no partial confirmatory claims.
- **Holdouts:** each sealed set is evaluated once.
- **Amendments:** recorded in `reports/D110_preregistration_amendments.md` before the affected evaluation.
