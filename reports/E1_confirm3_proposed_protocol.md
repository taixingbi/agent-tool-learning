# E1 — Proposed independent confirmation on confirm3 (protocol draft; NOT executed)

**Decision context:** proposed under D-103 (after E2). **Status: proposal only; waits for explicit approval.**

**What was and was not done in preparing it:**
- confirm3 was **not evaluated**.
- Its labels, predictions and outcomes were **not inspected**.
- No method was selected with any confirm3 information.
- Everything below uses confirm3's sealed metadata and audits only: counts, hashes and the S1-A exposure audit.

## 1. Purpose

**What E1 tests:** whether the Paper 1 input-side conclusions hold on data that no method in the study was optimized, selected or screened on. The input-side levers are:
- tool-description optimization (S1);
- agent-side prompt optimization (S2);
- cross-model prompt transfer (S3);
- model-specific prompts (S4);
- an established optimizer (GEPA, E2);
- threshold calibration.

**The post-training reference arms:** these are re-measured on the same items, so the prompt-vs-post-training comparison is made on one set.

**Why it matters:** every input-side result so far is **screening** on UTRB-v1, which was inspected repeatedly. E1 would be the first **independent confirmation** for those levers.

## 2. The confirm3 set (sealed)

| Property | Value | Source |
|---|---|---|
| Requests | **440** independent: 220 tool (xLAM-60k, eval region) + 220 genuine NO_CALL (203 BFCL irrelevance + 17 environment no-tool) | S1-A audit |
| Items | 2,200 (each request at K = 5, 10, 20, 50, 100) | S1-A |
| sha256 | `68c084d0a8545c1c…` (manifest `data/manifests/derived/pt_s1.json`; `results/S1B_freeze.json`) | S1-A |
| NO_CALL construction | dataset irrelevance labels; **no** constructed gold-removed items (the confirm2 convention, not the UTRB-v1 request-matched convention) | S1-A §5 |
| Seal | `pt_eval.py` refuses `data/processed/pt/s1/sealed/` unless `PT_S1_CONFIRM3_APPROVED=1` (tested) | S1-A §6 |

## 3. Exposure audit

### 3.1 Current-checkpoint independence: holds

**Request level:** the S1-A re-audit found **0 hits on every check** (pid, exact text, template, trigram, TF-IDF, bge-m3 ≥ 0.90) against:
- the training data of the base and original SFT checkpoints;
- all 45 Paper 1-era files (107,477 rows). These include every PT, N2, N8 and N9 split, so they cover the training data of SFT seeds, hard-negative SFT, curriculum and GRPO variants, as well as confirm2 and UTRB-v1;
- S1's O / V sets.

**Optimization data:** O2 / V2 (S2) and their subsets O2m / V2g (S4, E2) have 0 pid or text overlap with confirm3 (`results/S2A_data_audit.json`; O2m / V2g hashes re-verified in the S4 and E2 freezes).

**Method selection:** no S1–S4 or E2 method was selected, gated or screened with confirm3. The only post-seal read is S1's library leakage count (`s1d_render.py`), which counts shared 5-grams between library texts and confirm3 requests. It evaluates nothing and reads no labels.

**Tool level (expected; not excluded):**
- The 220 tool requests have 190 distinct gold tools.
- 133 of these are also O golds, 48 are UTRB-v1 golds, and most are original-SFT training golds (S1-A §3).
- confirm3 therefore tests **new requests to known tools**, not unseen tools. All 220 are `seen_tool`.

### 3.2 Globally untouched data: does not hold

**Archived training:** 219 of the 220 tool requests are rows of the archived Phase 2 SFT pool (xLAM-60k). Archived Phase 2–4 checkpoints are therefore **not** eligible.

**Archived evaluation:** 203 of the 220 NO_CALL requests are BFCL v4 irrelevance prompts. Archived base-Qwen runs scored them in Phase 1, under a different protocol (native BFCL prompts). That is evaluation exposure, not training.

**Near-duplicates:** 47 tool and 13 NO_CALL requests have bge-m3 0.85–0.90 to a Paper 1 request (below the rejection bar).

**Pretraining:** xLAM-60k and BFCL are public. Pretraining exposure of Qwen2.5 (and of Kimi) cannot be audited.

**Conclusion:** confirm3 is independent of **every checkpoint and every method in the proposed matrix**. It is **not** globally untouched data. The manuscript must state both facts.

## 4. Proposed arm matrix (frozen representatives; no redundant identical-prompt arms)

### Qwen2.5-7B, shared service

Inference only, no downtime. Each inference cell is 2,200 items × 3 requests.

| Arm | Represents | Frozen artifact | New inference |
|---|---|---|---|
| **7B-P0** | original routing prompt; S4 Q3 is byte-identical and is not run separately | `prompts/P0.txt` | yes |
| **7B-P0-Cal** | threshold calibration | τ₀ = 0.564 (S4 / E2: fit on P0's O2m ∪ V2g) | no (derived) |
| **7B-P3T** | S2 agent-side optimization transferred to the 7B (S3) | `prompts/P3.txt` | yes |
| **7B-Q2** | S4 model-specific prompt (the S4 representative: the concise skill had the largest S4 screening estimate. Selection is from UTRB-v1 development screening only) | `prompts/s4/Q2.txt` | yes |
| *(7B-GEPA)* | established reflective optimizer (E2). **The registered E2 GEPA arm is byte-identical to P0**: no GEPA candidate passed the validation-only deployability check. It is therefore represented by 7B-P0, and GEPA-Cal by 7B-P0-Cal (τ_G = τ₀). It is **not run separately** | `prompts/e2/GEPA.txt` = `prompts/P0.txt` | no |
| **7B-GEPAN** | GEPA's own best candidate (candidate 8; GEPA-native). **Descriptive only**: it failed the deployability check before screening | `prompts/e2/GEPAN.txt` | yes |
| **7B-QC2** | clean generic control (E2) | `prompts/e2/QC2.txt` | yes |

**Optional, not proposed by default:** S4 Q1 (+1 cell) and the S4 Q-Control. The latter is flawed (a duplicated protocol sentence), so it is superseded by QC2.

### Qwen2.5-1.5B

This needs a **separate approved gpu-node-1 window**: the 1.5B is served by stopping and restoring the shared 7B, as in S1 / S2 (about 40 min downtime).

| Arm | Represents | Frozen artifact |
|---|---|---|
| **1.5B-base-P0** | the base model | `qwen15_base` |
| **1.5B-base-L3** | S1 error-driven tool-description library (the only arm where descriptions change) | the S1 frozen library (`results/S1B_freeze.json`) |
| **1.5B-base-P3** | S2 agent-side error-driven prompt (developed on this model) | `prompts/P3.txt` |
| **1.5B-SFT** | supervised fine-tuning | `sft_orig` (seed 42) |
| **1.5B-SFT-Cal** | SFT + its frozen confirm2-era threshold | `cal_sft_orig` threshold (no new inference) |
| **1.5B-GRPO-anc** | best GRPO variant (frozen from UTRB-v1 for confirm2) | `grpo_anc` |

**Excluded:**
- Kimi: paid, so it needs a separate approval.
- Hard-negative SFT: already refuted on confirm2.
- GRPO-from-base: already confirmed worse.
- Archived checkpoints: exposed (§3.2).
- S2 P1 / P2 / P4: P4 = P1, and all lost to P0 in screening. P3 is the S2 representative.

## 5. Proposed registered contrasts

**Metric:** joint accuracy on the identical 2,200 items.

**Estimator:** paired request-clustered bootstrap (440 clusters, 10,000 resamples). One Holm family of 9.

| ID | Contrast | Question |
|---|---|---|
| E1-C1 | 7B-Q2 − 7B-P0 | S4 model-specific prompt |
| E1-C2 | 7B-P3T − 7B-P0 | S3 transfer of an S2 prompt |
| E1-C3 | 7B-P0-Cal − 7B-P0 | does calibration alone help (P0-Cal is also the registered GEPA-Cal) |
| E1-C4 | 7B-QC2 − 7B-P0 | clean generic control (placebo band) |
| E1-C5 | 1.5B-base-L3 − 1.5B-base-P0 | S1 description optimization |
| E1-C6 | 1.5B-base-P3 − 1.5B-base-P0 | S2 agent-side optimization (screening: −1.8 pp) |
| E1-C7 | 1.5B-SFT − 1.5B-base-P0 | post-training (replication of confirm2) |
| E1-C8 | 1.5B-SFT − best input-side 1.5B arm (L3 or P3, whichever has the higher UTRB-v1 screening estimate; fixed before evaluation: **L3**) | post-training vs input-side on one model |
| E1-C9 | 1.5B-SFT − 7B-P0 | small post-trained vs larger untrained (no-difference claim) |

**GEPA on confirm3:**
- The registered GEPA arm needs no contrast: it equals P0, so GEPA − P0 = 0 and GEPA-Cal − P0-Cal = 0 by construction.
- GEPA-native − 7B-P0 and GEPA-native − 7B-P0-Cal are reported **descriptively**, outside the Holm family. They test whether E2's validation reversal also holds on independent data.

**Also reported for every arm** (secondary; no new tests):
- NO_CALL accuracy, correct tool and forced choice;
- matched call rate (P0 re-thresholded to each prompt arm's V2g call rate);
- exact-score AUROC (7B);
- results by K.

**Input-side criteria (unchanged from S2–E2):** a lever counts as confirmed only if all of the following hold:
- ≥ +3 pp;
- CI > 0 after Holm;
- it beats the calibrated baseline;
- protected metrics are within 2 pp.

**Defined in advance:** a confirmed null is declared only if the CI's upper bound is < +3 pp.

## 6. Statistical power

These are estimates from stored paired results, not simulations.

**Scaling from UTRB-v1:** S4 prompt variants vs P0 had paired SE 0.44–0.53 pp with 568 requests (5 items per request). confirm3 has 440 requests (5 items per request). With similar per-request discordance, SE ≈ 0.50–0.60 pp.

**Composition effect:** confirm3 is 50 % NO_CALL by request (UTRB-v1: 26 %), so call-threshold effects are larger. Prompt arms that change call propensity will have **more** discordant items. Taking S2's 1.5B prompt arms as the high end, SE ≈ 0.8–0.9 pp.

**Minimum detectable effects at 80 % power, Holm's strictest step (α = 0.05 / 9, z = 2.77 + 0.84):**
- **prompt-vs-prompt contrasts:** MDE ≈ 1.8–2.2 pp, rising to about 3.1 pp in the high-discordance case;
- **model contrasts:** SE ≈ 1.0–1.2 pp (confirm2: ±2.0 pp CIs at 609 requests, scaled by √(609/440) ≈ 1.18), so MDE ≈ 3.6–4.3 pp. The expected SFT − base effect is about 16 pp.

**Ability to confirm a null:** with SE 0.5–0.9 pp, a true zero effect gives a 95 % CI upper bound of about +1.0 to +1.8 pp. A **confirmed null (< +3 pp) is achievable** for every input-side contrast.

**Not powered for:** small subgroup effects (per K), or equivalence between SFT and the 7B within ±2 pp (E1-C9's CI half-width ≈ 2.4 pp).

## 7. Procedure (if approved)

1. **Write `reports/E1_confirm3_preregistration.md` and `results/E1_freeze.json`, committed and pushed.** The freeze covers:
   - the arm list;
   - prompt and library hashes;
   - checkpoint hashes;
   - thresholds τ₀, τ_G, SFT-Cal;
   - the analysis code;
   - contrasts, criteria, and handling rules for missing or invalid rows.
2. **7B cells** on the shared service: 5 inference cells (P0, P3T, Q2, QC2, GEPAN), about 15–20 min each at 8 workers (about 1.5 h, no downtime).
3. **1.5B cells** in one approved window: 5 inference cells (SFT-Cal is derived).
4. **Evaluation:** one evaluation of confirm3, with `PT_S1_CONFIRM3_APPROVED=1` set for that run only.
   - Rows are sealed with their sha256 at collection.
   - There are **no re-runs**, **no arm changes** and **no threshold refits** after any row is seen.
5. **Analysis:** registered analysis; report, decision, manuscript update. confirm3 is then **spent**: it is never reused for development.

**Cost:** about 1.5 h of shared-7B inference, plus one 1.5B window (≈ 40 min of 7B downtime). $0 API. About 1 day including freeze and analysis.

## 8. Approvals required before anything runs

1. **confirm3 evaluation** (E1).
2. **One gpu-node-1 window** (shared-7B downtime about 40 min, restored and verified) for the 1.5B arms. Without it, E1 can run 7B-only: contrasts C1–C4 and the GEPA-native rows, with the 1.5B rows omitted.
3. **Optional:** Kimi K3.1 on confirm3 (paid; cap to be set) for a frontier reference.
