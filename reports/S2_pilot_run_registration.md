# S2 one-window pilot — run registration (frozen before the window)

**Decision:** D-099. The user approved: "Approved, run the one-window S2 pilot with a $25 cap."

This document registers the **one-window fallback** of the [S2 pilot design](S2_pilot_design.md) §9. Where it differs from the full design, this document governs.
- **Freeze:** the sha256 of every script, data file, plan and criterion is in `results/S2B_freeze.json`, written before any S2 prompt or output existed.
- **Addendum:** `results/S2B_freeze_addendum.json` records the hashes of P1 and P2. They contain no error information and are generated after the freeze and before the window.

## 1. Matrix (12 cells on UTRB-v1, identical 2,840 items, joint + forced, one window)

| Arm | Agent-owned system prompt | Error feedback | Generated |
|---|---|---|---|
| **P0** | original R_name system prompt (81 tokens) | — | — |
| **P1** | structured routing skill, modules M1–M6, modular layout, written from the task definition only | none | before the window |
| **P2** | generic rewrite of P0 ("clearer and more detailed, same policy, no new criteria"), length-matched | none | before the window |
| **P3** | single error-driven whole-prompt rewrite from P0's base-model errors on O2m | one pass | in the window |
| **P4** | modular skill: starts from P1; 2 rounds of gated module edits (§3) | yes | in the window |
| **P4-flat** | P4's final module texts as one paragraph (organization control) | — | in the window |

**Each arm runs on:**
- the base model (`n7sft`);
- the SFT model (`sftconv`), using the same prompts. The prompts are optimized for base and transferred to SFT unchanged.

**Fixed across arms:**
- tool descriptions are identical original text;
- the R_name user message is byte-identical (`s2_prompt.render_s2`);
- single call; greedy decoding; 32 tokens.

**Length band:** every arm except P0 is 300 ± 30 Qwen2.5 tokens (checked); P4-flat is not band-checked.

**Not in this pilot** (design arms dropped for the one window, as registered in the design): PNC, the P2 band (P2b / P2c), P3i, P5 (GEPA), P4-perm, P3-sft, and the leave-one-module-out ablations.

## 2. Data

All data is listed in `data/manifests/derived/pt_s2.json`:

| Set | Contents | Role |
|---|---|---|
| **O2** | 1,948 requests: 1,122 tool + 826 hard-candidate dataset-irrelevance NO_CALL | optimization |
| **V2** | 806 requests: 468 tool + 338 NO_CALL | validation |
| **O2m** | 2,026 items: all O2 NO_CALL + the K = 20 / 100 items of 600 tool requests | error mining for P3 and P4 |
| **V2g** | 1,274 items: all V2 NO_CALL + the K = 20 / 100 items of every V2 tool request | gate and matched-call-rate fit |

**Disjointness:** O2 and V2 are disjoint from each other, from UTRB-v1 and from confirm3, by pid and text. 11 duplicate NO_CALL texts were dropped.

**Never shown to any optimizer:** UTRB-v1, confirm2 and confirm3. confirm3 stays sealed.

## 3. The P4 loop (`s2_loop.py`)

- **Start:** v0 = P1.
- **Each round (2 rounds):**
  1. Take the errors of the current version on O2m (base, joint).
  2. Map categories to modules: unnecessary call → M1, missed call → M6, wrong similar tool (bge-m3 cosine ≥ 0.70) → M4, wrong other tool → M3. The 3 largest categories choose 3 target modules (fill order M5, M2, …).
  3. Kimi rewrites only that module, giving one candidate per target, subject to the content checks.
  4. Evaluate each candidate on V2g (base, joint).
  5. **Accept** the best candidate iff:
     - V2g joint ≥ current + 0.5 pp;
     - NO_CALL and correct-tool accuracy each ≥ current − 1.0 pp;
     - invalid ≤ current + 0.5 pp.
  6. Version it.
- **Stop:** after 2 rounds, after 2 consecutive rejections, or 24 min after t0.
- **Deviation from the design:** the gate is **joint-only** (no forced choice), to fit one window.

## 4. Content checks (every generated prompt; at most 2 retries)

| Check | Rule |
|---|---|
| Length | 270–330 Qwen tokens |
| Tool names | no identifier-like registry tool name, and no tool name from a shown example |
| Copied text | no word 5-gram from an O2 / V2 / UTRB-v1 request or a registry description |
| Values | no digit; no double-quoted value except NO_CALL |
| Reasoning | no positive instruction to reason or explain in the answer |
| Format | the fixed format rule is appended last |

**Freeze re-issued once (before any prompt was saved).** The first P1 generation failed only because the digit check rejected the modular layout's own section numbers ("1. Is a tool needed?"). The fix exempts exactly that numbering; nothing else changed. `results/S2B_freeze.json` was re-written after the fix, and the first freeze is in git history (`1caa6d6`).

**Freeze re-issued a second time (still before any prompt was saved).** The second P1 / P2 run failed only on generator calibration: P1 drafts were 247–265 tokens (the requested 1,150–1,400 characters was too short for the band), and P2 drafts were rejected for "do not explain your decision" (a negation inherited from P0). The requested length is now 1,350–1,550 characters, and the reasoning check skips sentences containing a negator. No model output was used to make these changes.

**Calibration of the reasoning check.** Before the freeze, the N2-dev smoke test showed that "do not … explain" lists were wrongly rejected, so the check was narrowed to positive cues. The smoke output was discarded.

## 5. Registered analysis (`s2_analyze.py`)

**Holm family (7):**

| Id | Contrast |
|---|---|
| **C1 (primary)** | P4 − P0, base, joint |
| C2 | P1 − P0, base |
| C3 | P2 − P0, base |
| C4 | P3 − P0, base |
| C5 | P4 − P2, base |
| C6 | P4 − P4-flat, base |
| C7 | P4 − P0, SFT |

**Descriptive:**
- P3 − P2, P4 − P3, P4 − P1;
- P4 (base) − P0 (SFT);
- the SFT gain;
- the recovered fraction of the SFT gain per arm;
- every SFT arm vs SFT P0.

**Decision vs propensity:**
- **(a) AUROC** of S1 = log P(call) − log P(NO_CALL) on tool vs NO_CALL items, P4 − P0. Request-clustered bootstrap, 1,000 resamples.
- **(b) Matched call rate.** τ is fitted on P0's V2g rows (base) so that P0's call rate equals the final P4 version's V2g call rate. On UTRB-v1, P0 then calls iff S1 ≥ τ, using the forced-choice tool. The result is compared with P4.

**Also reported:**
- for every contrast: NO_CALL accuracy, correct-tool, forced-choice, missed-call, unnecessary-call and invalid rates; by K; fixed / broken counts; negative-flip rate;
- the P0 → P4 transition matrix;
- error attribution (P0 base errors fixed by P4, by SFT, by both, or by neither).

**Criteria:**

| # | Criterion |
|---|---|
| 1 | C1 ≥ +3 pp, with 95% CI > 0 |
| 2 | C5 CI > 0 |
| 3 | P4 beats matched-call-rate P0 (CI > 0) **or** the AUROC difference has CI > 0 |
| 4 | NO_CALL accuracy Δ ≥ +5 pp, missed-call Δ ≤ +3 pp, and correct-tool Δ lower CI > −2 pp |
| 5 | invalid Δ ≤ +1 pp |

**Decision mapping:**
- **GO:** all criteria hold.
- **NO-GO:** C1's upper bound < +3 **and** C5's CI does not exclude 0 from above.
- **CONDITIONAL GO:** C1's CI > 0 otherwise.
- **INCONCLUSIVE:** otherwise.

## 6. Window and budget

**Window:**
- **Plan:** `scripts/gpu/plans/s2_w1.plan`: one server (base + SFT LoRA), watchdog 57 min.
- **Jobs (`s2_w1_jobs.txt`), in order:**
  1. t0;
  2. P0 on O2m;
  3. start P3 generation;
  4. P0 on V2g (base + SFT);
  5. the P4 loop;
  6. the UTRB-v1 cells, in the order P0, P4, P2, P3, then P1 if under 46 min since t0, then P4-flat if under 51 min.
- **Estimate:** about 45 min of downtime.

**Bedrock:**
- Kimi K3.1 as the generator only; `research-user` profile.
- `results/S2_bedrock_ledger.json` stops at a **$25 total** for S2, including the smoke test ($0.21).
- K3 list prices are a proxy for K3.1.
