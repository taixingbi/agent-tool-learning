# E1 — One-time independent confirmation on confirm3: preregistration

**Decision:** D-104.

**Approval:** the user approved E1 ("Execute E1 Confirm3 with an autonomous execution budget of up to 8 hours"). The approval includes:
- one-time opening of confirm3;
- the preselected 7B and 1.5B arms;
- one gpu-node-1 window of ≤ 60 min shared-7B downtime;
- analysis and the manuscript revision.

**Base document:** `reports/E1_confirm3_proposed_protocol.md`. This document governs where they differ; every difference is listed in §9.

**Freeze discipline:**
- This document and all code, prompts, the description library, the confirm3 hash, the window plan and the analysis are hashed in `results/E1_freeze.json`.
- They are committed and pushed **before any confirm3 model output exists**.
- `e1_eval.py` refuses to run unless the freeze commit is on `origin/main` and every frozen file is unchanged.
- **Nothing about confirm3 was read before the freeze** except its sha256: no labels, no outputs, no performance results.

## 1. Data: confirm3 (sealed until this run)

| Property | Value |
|---|---|
| File / sha256 | `data/processed/pt/s1/sealed/confirm3.jsonl` / `68c084d0a8545c1caaaab6719b9412a4c96c6e3ec3d4e9a48495f0edd2e41046` (verified on 2026-12-27, equal to the S1 manifest and `results/S1B_freeze.json`) |
| Unit | **440 independent requests** (220 tool, 220 genuine NO_CALL), each at K = 5, 10, 20, 50, 100 (2,200 items) |
| Candidate sets and order | as built and sealed in S1-A (frozen in the file; unchanged) |
| Independence | 0 request-level overlap with every checkpoint's training data, all Paper 1-era files and all optimization / validation sets (S1-A audit; S2-A audit for O2 / V2). **Not** globally untouched (archived Phase 2 SFT rows; Phase 1 BFCL evaluation; public data) — protocol §3 |
| Access | `PT_S1_CONFIRM3_APPROVED=1` only for the registered E1 commands |

## 2. Arms (frozen; exactly these)

All arms use the identical 2,200 items. Each item gets S4's three requests:
- **A:** greedy decision;
- **B:** forced choice among candidate names;
- **C:** exact log P("NO").

The rendering is that of S1–E2 (R_name; `s2_prompt.render_s2` for non-P0 system messages).

| Arm | Model (served name) | System prompt | Tool descriptions | Role |
|---|---|---|---|---|
| **7B_P0** | Qwen2.5-7B-Instruct (shared service) | P0 | original | baseline. S4 Q3 and the deployed E2 GEPA arm are byte-identical and are **not** separate arms |
| **7B_P0Cal** | derived from 7B_P0 | — | — | call iff S\* ≥ **τ₀ = 0.5639665** (S4 / E2; fit on P0's O2m ∪ V2g), then forced choice, else NO_CALL. Also equals the registered GEPA-Cal |
| **7B_P3T** | 7B | S2 P3 (`prompts/P3.txt`) | original | S3 transfer |
| **7B_Q2** | 7B | S4 Q2 | original | S4 model-specific |
| **7B_QC2** | 7B | E2 QC2 | original | clean generic control |
| **7B_GEPAN** | 7B | E2 GEPA-native (candidate 8) | original | **descriptive only** (failed E2's deployability check) |
| **B_P0** | Qwen2.5-1.5B base (`n7sft`) | P0 | original | 1.5B baseline |
| **B_L3** | 1.5B base | P0 | **S1 L3 library** (`libraries/L3.json`, applied by `s1_common.apply_library`) | S1 description optimization |
| **B_P3** | 1.5B base | S2 P3 | original | S2 agent-side optimization |
| **SFT** | original SFT LoRA (`sftconv`, sha256 `11ff784a…`) | P0 | original | post-training |
| **SFTCal** | derived from SFT | — | — | call iff top-20 score log p_call − log p_NO_CALL ≥ **τ = 2.8680172** (confirm2 freeze `cal_sft_orig`), then SFT's forced choice, else NO_CALL |
| **GRPO_anc** | GRPO-anchoring adapter `anc025` (sha256 `39b99875…`) on the merged hard-negative SFT (`65a013eb…`) | P0 | original | frozen best GRPO variant |

**Checkpoint verification:** the hashes were re-computed read-only on gpu-node-1 on 2026-12-27 at 22:08 ET, and they equal the confirm2 freeze.

**Excluded:** Kimi; any other model or arm. No arm may be added after any confirm3 row exists.

## 3. Execution (one pass per arm)

**7B arms:**
- **Order and conditions:** 7B_P0, P3T, Q2, QC2, GEPAN on the shared service, with ≤ 8 requests in flight, a 15-s monitor of health, KV cache and GPU, and no reload or flush.
- **Throttling:** concurrency is reduced if other clients are affected.

**1.5B arms:**
- **Window:** one window (`scripts/gpu/plans/e1_w1.plan`; `p3_window_local.sh`; watchdog 55 min). The node-side EXIT trap and the watchdog restore the original 7B service.
- **Order:** server 1 (base + SFT LoRA): B_P0, B_L3, B_P3, SFT. Server 2 (hn_merged + anc025): GRPO_anc.
- **Expected downtime:** about 25–35 min.

**Handling rules (registered):**
- **One complete pass per arm.** Items whose request returned an error get **one** in-pass technical retry.
- **Resume after a technical interruption:** an interrupted arm may be resumed **only for its missing ids** (`--resume`, logged in `SEALED.json`), without looking at any performance.
- **Remaining missing rows:** a row still missing counts as an **error** in the joint metric and is reported. An arm with > 1 % missing makes its contrasts INCONCLUSIVE.
- **Invalid outputs** (not exactly one candidate name or NO_CALL) count as errors.
- **Missing exact scores** are excluded from AUROC, and treated as "no call" by P0-Cal, as in S4.
- **Sealing:** rows are sealed with sha256 at collection. No accuracy is printed during execution.
- **Window failure:** if the window cannot complete safely, the 7B is restored and the incomplete arms are reported. There is no second window.

## 4. Registered contrasts (Holm over 9; joint accuracy, pp)

**Estimator:** paired request-clustered bootstrap over the 440 requests, **10,000 resamples, seed 104001**.

| ID | Contrast | Question | Kind |
|---|---|---|---|
| C1 | 7B_Q2 − 7B_P0 | S4 model-specific prompt | input-side |
| C2 | 7B_P3T − 7B_P0 | S3 transfer of an S2 prompt | input-side |
| C3 | 7B_P0Cal − 7B_P0 | does calibration alone help | input-side (calibration) |
| C4 | 7B_QC2 − 7B_P0 | clean generic control (placebo) | input-side |
| C5 | B_L3 − B_P0 | S1 description optimization | input-side |
| C6 | B_P3 − B_P0 | S2 agent-side optimization | input-side |
| C7 | SFT − B_P0 | post-training (replication of confirm2) | post-training |
| C8 | SFT − B_L3 | post-training vs the best input-side 1.5B arm (L3, fixed before evaluation by the UTRB-v1 screening estimates) | post-training |
| C9 | SFT − 7B_P0 | small post-trained vs larger untrained | cross-model |

**Descriptive** (no test; not in Holm):
- D1 GEPAN − P0; D2 GEPAN − P0Cal;
- D3–D5 Q2 / P3T / QC2 − P0Cal;
- D6 SFTCal − SFT;
- D7 GRPO_anc − SFT; D8 GRPO_anc − B_P0;
- D9 SFTCal − 7B_P0Cal;
- D10 SFT − B_P3.

**Reported for every arm and contrast:**
- joint, NO_CALL and correct-tool accuracy;
- forced choice;
- unnecessary, missed, wrong-tool and invalid rates;
- call rate;
- results by K;
- fixed and broken counts;
- exact-score AUROC with a bootstrap CI of its difference from the same model's P0 (2,000 resamples);
- **matched call rate** for the 7B prompt arms: P0 thresholded on S\* to the arm's *development* call rate (V2g rows of S4 / E2; GEPAN: its V2g-H rows), with the threshold from P0's V2g rows. confirm3 is never used for a threshold.

There are no 1.5B matched-call-rate comparisons: no 1.5B development rows with the exact score exist.

## 5. Decision rules (registered; `e1_analyze.py`)

**Input-side contrasts (C1–C6).** Minimum meaningful effect +3 pp.

**CONFIRMED POSITIVE** — all of:
- Δ ≥ +3 pp, CI > 0, Holm p < 0.05;
- protected metrics within 2 pp (NO_CALL accuracy, correct tool, forced choice not lower by more than 2 pp; missed calls not higher by more than 2 pp);
- **for the 7B prompt levers C1, C2, C4:** arm − 7B_P0Cal CI > 0.

**CONFIRMED NULL** — the 95 % CI's upper bound < +3 pp. The CI excludes a meaningful benefit.

**INCONCLUSIVE** — otherwise, or > 1 % missing rows.

**Post-training and cross-model contrasts (C7–C9):**
- **DIFFERENCE DETECTED** — CI excludes 0 and Holm p < 0.05.
- **Otherwise:** "no difference detected (not an equivalence result)".

**Summary:**
- **INPUT-SIDE NULL CONFIRMED** — all of C1–C6 are CONFIRMED NULL.
- **POSITIVE** — any input-side lever is CONFIRMED POSITIVE.
- **PARTIAL** — otherwise, with the inconclusive levers named.

**Claims that are never made from E1:**
- equivalence of SFT and the 7B (no margin was registered);
- universal ineffectiveness of prompt optimization;
- universal failure of GRPO.

## 6. Power (from stored paired results; estimates)

**Prompt-vs-prompt contrasts:**
- **SE:** about 0.50–0.60 pp, rising to about 0.8–0.9 pp if call propensity changes much. confirm3 is 50 % NO_CALL by request.
- **MDE:** at 80 % power and α = 0.05 / 9 it is about 1.8–2.2 pp, rising to about 3.1 pp in the high-discordance case.
- **Null confirmation:** a true zero effect gives a CI upper bound of about +1.0 to +1.8 pp, so a confirmed null is achievable.

**Model contrasts:** SE about 1.0–1.2 pp.

**Not powered for:** subgroup claims (per K, NO_CALL source).

## 7. After the run

- **Analysis code:** the registered analysis code is the frozen `e1_analyze.py`, run unchanged. Any further analysis is labelled descriptive.
- **Confirm3 is spent:** it is never again called an independent test set for any method developed after E1.
- **Required follow-ups:** the manuscript is revised from the observed results, and outdated claims are removed.

## 8. Safety

- gpu-node-2 is not accessed.
- The shared 7B is never reloaded or flushed outside the one window, and the window is ≤ 60 min.
- After the window, these are verified:
  - health 200;
  - model id `Qwen/Qwen2.5-7B-Instruct`;
  - a test completion;
  - GPU memory and KV cache back to normal.
- $0 external spend.

## 9. Differences from the proposed protocol

1. **Arm names** are made explicit (`7B_*`, `B_*`, `SFT`, `GRPO_anc`), with identical content.
2. **Calibration criterion for 1.5B levers:**
   - The proposal's "beats the calibrated baseline" criterion applies to the 7B prompt levers (C1, C2, C4) only.
   - The 1.5B base model has no frozen development threshold, and fitting one now would be a new method.
   - For C5 and C6 the positive criterion is therefore Δ ≥ +3 pp, CI > 0, Holm < 0.05 and protected metrics.
3. **Technical handling:** the in-pass technical retry and the 1 % missing-row rule are made explicit.
4. **GEPA-native matched call rate:** it uses its V2g-H rows, the only full development rows it has, as in E2.

## 10. Freeze amendment (technical; before any confirm3 output)

**What happened:** the first 7B run (2026-12-27, 22:14 ET, after freeze `9fa4bd5`) stopped inside prompt rendering, **before any request was sent**:
- eight worker threads triggered the tokenizer's lazy import concurrently, and the import is not thread-safe;
- **no row was written** (the sealed directory was empty);
- no model output or label was seen.

**The fix:** `e1_common.run_arm` now renders all prompts in the main thread before the thread pool, as S4's `K.evaluate` does.

**What is unchanged:** the arms, prompts, thresholds, contrasts, analysis and decision rules. The freeze was re-issued with the new file hash.

## 11. Window amendment (technical; after the 7B arms, before any 1.5B output and before any analysis)

**State when it was written** (2026-12-27, about 23:45 ET):
- The five 7B arms are complete and sealed: 2,200 rows each, 0 skipped, 0 missing exact scores.
- **No confirm3 result has been computed or inspected**: no accuracy, no contrast, no row-level output.
- `e1_analyze.py` has not been run.

**What happened in window `e1_w1`** (23:35:55–23:36:58 ET):
- The 1.5B vLLM engine (`serve_lora.sh`, `--gpu-memory-utilization 0.85`) loaded and began serving `B_P0`.
- After about 25 s it died with `torch.OutOfMemoryError`: the full-vocabulary log-softmax of request C (`prompt_logprobs`) on a 2,048-token prefill chunk needed 1.13 GiB, and only 875 MiB was free.
- The `B_P0` client stopped on the reset connection. `run_arm` writes only at the end of a pass, so **no 1.5B row was persisted**, and none was seen.
- The plan aborted, the window trap restored the shared 7B, and the restore was verified: downtime 62 s; `/v1/models` serves `Qwen/Qwen2.5-7B-Instruct`; the test inference answered 4; GPU 20,205 MiB.

**The fix:**
- `serve_lora.sh` takes an optional `GPU_UTIL` (default 0.85, unchanged for every earlier plan).
- The new plan `e1_w2.plan` serves the same models and adapters with `GPU_UTIL=0.65`.
- The jobs file `e1_w2_jobs.txt` is identical to `e1_w1_jobs.txt`.
- The memory setting changes only the KV-cache pool size, not the model, prompts, decoding parameters or scoring.

**Status under §4:**
- This is a technical interruption. Every 1.5B request is "missing", so the one complete pass per 1.5B arm runs in full.
- It is recorded in the execution report and in the freeze amendment (`results/E1_freeze.json`, key `amendments`).

**What is unchanged:** the arms, prompts, checkpoints, thresholds, contrasts, analysis code and decision rules. The sealed 7B files are hashed into the amendment and are not rerun.

**Approval:** a second downtime window needs the user's approval (brief §5). It is run only after that approval.
