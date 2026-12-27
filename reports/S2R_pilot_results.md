# S2 one-window pilot — results: agent-side routing prompts vs model post-training

**Decision:** D-099.
- **Approval:** "Approved, run the one-window S2 pilot with a $25 cap."
- **Registration:** [S2_pilot_run_registration.md](S2_pilot_run_registration.md), frozen before the window (`results/S2B_freeze.json`; P1 / P2 hashes in `S2B_freeze_addendum.json`).
- **Analysis:** registered, `s2_analyze.py` → `results/S2_analysis.json`.
- **Status:** **screening on UTRB-v1, a development-era benchmark, not a confirmation.** confirm3 stays sealed and unread. confirm2 was not used.

**What was optimized.** Only the agent-owned system prompt.
- The third-party tool catalogue was untouched. Every cell's user message is the byte-identical R_name catalogue: UTRB-v1 catalogue set hash `c2bc16cf…`, verified.
- The weights were untouched.
- S1 (tool-description optimization) is a separate, earlier result.

## 1. What ran

| Item | Value |
|---|---|
| Window | one, gpu-node-1. Downtime **2,473 s (41.2 min)**, under the 60-min limit; watchdog not triggered. The shared 7B was restored and verified twice: health 200, `Qwen/Qwen2.5-7B-Instruct` listed, test inference correct, GPU 20,205 MiB, no :8100 listener |
| Cells | **all 12 registered cells**: {P0, P1, P2, P3, P4, P4-flat} × {base, SFT}, UTRB-v1 2,840 identical items, joint + forced |
| P4 loop | 2 rounds × 3 module edits (M1, M3, M6 both rounds; targets from O2m error categories). **All 6 candidates failed the V2g gate.** The best was M3 in round 2: +0.39 pp joint, below the +0.5 pp bar. M6 in round 2 raised NO_CALL accuracy by +3.6 pp but cut correct-tool accuracy by −1.0 and raised missed calls by +1.8. The loop stopped after 2 consecutive rejections, so **the final P4 = v0 = P1, byte-identical** (sha256 `ff2227ae…`) |
| Bedrock (Kimi K3.1, generator only) | 30 calls, 0 failed, **$1.95** total including the $0.21 smoke test (K3 proxy prices, cap $25) |
| Training | none |

**Consequence of P4 = P1.** Under the registered rule, P4 and P1 are **one condition**. Their two cells are a same-prompt repeat within the window, which gives a direct noise floor: P4 − P1 = −0.14 pp [−0.49, +0.25]. P4-flat is the flat layout of P1's content.

**System prompt lengths** (Qwen tokens):

| Prompt | Tokens | Mean item prompt |
|---|---:|---:|
| P0 | 81 | 879 |
| P1 / P4 | 298 | 1,096 |
| P2 | 320 | 1,118 |
| P3 | 308 | 1,106 |
| P4-flat | 263 | 1,061 |

## 2. All cells (UTRB-v1, %; point estimates; CIs in `S2_analysis.json`)

| Cell | Joint | Forced choice | NO_CALL acc. | Correct tool | Unnecessary call | Missed call | Wrong tool | Invalid | P(call) AUROC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Base P0** | **50.35** | 65.89 | 14.01 | 63.04 | 73.47 | 5.61 | 28.22 | 5.56 | 0.591 |
| Base P1 | 47.82 | 59.90 | 24.35 | 56.01 | 69.52 | 8.36 | 31.59 | 4.58 | 0.603 |
| Base P2 | 48.06 | 62.09 | 14.01 | 59.95 | 79.46 | 5.23 | 30.50 | 4.89 | 0.600 |
| Base P3 | 48.52 | 62.76 | 23.95 | 57.10 | 69.66 | 11.50 | 27.55 | 4.51 | 0.580 |
| Base P4 (= P1) | 47.68 | 59.90 | 23.81 | 56.01 | 70.20 | 8.41 | 31.73 | 4.40 | 0.602 |
| Base P4-flat | 48.77 | 61.81 | 21.09 | 58.43 | 73.20 | 7.41 | 30.31 | 4.33 | 0.593 |
| **SFT P0** | **63.98** | 82.47 | 13.33 | 81.66 | 86.53 | 1.90 | 15.87 | 0.46 | 0.651 |
| SFT P1 | 62.46 | 80.57 | 12.11 | 80.05 | 87.76 | 1.52 | 18.15 | 0.25 | 0.631 |
| SFT P2 | 62.61 | 81.24 | 11.56 | 80.43 | 88.30 | 1.38 | 17.77 | 0.35 | 0.653 |
| SFT P3 | 63.06 | 81.24 | 12.65 | 80.67 | 87.07 | 1.47 | 17.48 | 0.35 | 0.645 |
| SFT P4 (= P1) | 62.57 | 80.86 | 11.97 | 80.24 | 87.89 | 1.52 | 17.96 | 0.25 | 0.631 |
| SFT P4-flat | 62.64 | 81.09 | 12.38 | 80.19 | 87.48 | 1.81 | 17.62 | 0.32 | 0.629 |

**Compatibility and latency:**
- The P0 cells reproduce the earlier runs: base 50.35 here vs 50.35 stored and 50.49 in the S1 re-run; SFT 63.98 vs 63.84 and 63.87.
- Latency p50 (same window): base 1.04 s at P0 → 1.05–1.06 s; SFT 1.16 → 1.18–1.19 s.

## 3. Registered contrasts (joint, pp; paired request-clustered 95% CI; Holm over 7)

| Contrast | Δ joint | Holm p | Δ NO_CALL | Δ correct tool | Δ forced choice | Δ missed | Δ unnecessary | Fixed / broken |
|---|---|---:|---|---:|---|---:|---:|---|
| **C1 P4 − P0, base (primary)** | **−2.68 [−4.33, −1.02]** | 0.005 | **+9.80** [+6.57, +12.99] | −7.03 | **−5.99** [−7.63, −4.39] | +2.80 | −3.27 | 142 / 218 |
| C2 P1 − P0, base | −2.54 [−4.23, −0.88] | 0.005 | +10.34 | −7.03 | −5.99 | +2.76 | −3.95 | 142 / 214 |
| C3 P2 − P0, base (generic placebo) | **−2.29 [−3.45, −1.13]** | < 0.001 | +0.00 | −3.09 | −3.80 [−5.22, −2.47] | −0.38 | +5.99 | 92 / 157 |
| C4 P3 − P0, base (single error-driven) | −1.83 [−3.27, −0.39] | 0.048 | +9.93 | −5.94 | −3.14 | **+5.89** | −3.81 | 128 / 180 |
| C5 P4 − P2, base | −0.39 [−1.87, +1.09] | 0.62 | +9.80 | −3.94 | −2.19 | +3.18 | −9.25 | 143 / 154 |
| C6 P4 − P4-flat, base (organization) | **−1.09 [−2.01, −0.18]** | 0.048 | +2.72 | −2.42 | −1.90 | +1.00 | −2.99 | 62 / 93 |
| C7 P4 − P0, SFT (transfer) | **−1.41 [−2.15, −0.70]** | < 0.001 | −1.36 | −1.43 | −1.62 | −0.38 | +1.36 | 29 / 69 |

**Descriptive:**

| Contrast | Δ joint (pp) |
|---|---|
| P3 − P2 | +0.46 [−0.95, +1.80] |
| P4 − P3 | −0.85 [−2.11, +0.46] |
| P4 − P1 | −0.14 [−0.49, +0.25] (same prompt: noise floor) |
| P4-flat − P0, base | −1.58 |
| SFT P1 / P2 / P3 / P4-flat − SFT P0 | −1.51 / −1.37 / −0.92 / −1.34, each CI < 0 |
| SFT gain (SFT P0 − base P0) | **+13.63 [+11.58, +15.70]** |
| Base P4 − SFT P0 | −16.30 [−18.91, −13.52] |

**Recovered fraction of the SFT gain:**

| Arm | Fraction (95% CI) |
|---|---|
| P1 | −0.19 [−0.32, −0.07] |
| P2 | −0.17 [−0.26, −0.08] |
| P3 | −0.13 [−0.25, −0.03] |
| P4 | −0.20 [−0.33, −0.07] |
| P4-flat | −0.12 [−0.23, −0.01] |

Every arm moves *away* from SFT.

## 4. Better decisions, or only call propensity? (registered tests)

| Test (base) | Result | Reading |
|---|---|---|
| Threshold-free P(call) AUROC, P4 − P0 | +0.011 [−0.005, +0.027] | no detectable improvement in separating call from no-call items |
| Matched call rate. τ fitted on P0's V2g rows to P4's V2g call rate (0.80); P0 then calls iff S1 ≥ τ, with the forced-choice tool | P0-matched joint 50.35%; **P4 − P0-matched = −2.68 [−4.30, −1.13]** | a plain threshold on P0 is **better** than the instructions at the same call rate |
| Forced choice (no call decision) | −5.99 pp for P4; −3.80 for the generic P2 | the instructions **degrade tool discrimination** |
| SFT, AUROC P4 − P0 | −0.021 [−0.037, −0.005] | for SFT the instructions slightly worsen the call score |

**Interpretation:**
- The instructions' NO_CALL gain (+9.8 pp) is a **propensity shift**: fewer calls overall.
- They also **damage the choice among tools**: correct tool −7.0, forced choice −6.0.
- Even the content-free generic rewrite P2, which keeps P0's policy, costs −3.8 pp of forced choice. That points to a **cost of the longer system prompt itself** for a 1.5B router (about +220 tokens ahead of the catalogue), not only of the rules.
- This matches When2Tool's finding that prompt-only necessity instructions shift propensity. It also matches the long-instruction warnings for small models (MePO, IFScale).

## 5. Interference (registered transitions; library-level)

**P0 → P4 transitions (base):**

| From \ To | Correct tool | Wrong tool | Missed call | Invalid | Correct NO_CALL | Unnecessary call |
|---|---:|---:|---:|---:|---:|---:|
| correct tool (1,327) | 1,126 | **120** | **61** | 20 | — | — |
| wrong tool (594) | 33 | 515 | 23 | 23 | — | — |
| missed call (118) | 9 | 17 | 90 | 2 | — | — |
| unnecessary call (540) | — | — | — | 10 | **72** | 458 |
| correct NO_CALL (103) | — | — | — | 3 | 86 | 14 |
| invalid (158) | 11 | 16 | 3 | 67 | 17 | 44 |

**Reading the matrix:**
- **The registered trade-off appeared.** The rules turned 72 unnecessary calls into correct NO_CALL decisions.
- On tool items they broke 201 correct decisions: 120 to the wrong tool, 61 to a missed call, 20 to invalid output.
- **Negative-flip rate:** 15.2% of P0-correct items (base); 3.8% (SFT).
- **The P4 loop's own gate saw the same trade-off on V2g.** Every edit that raised NO_CALL accuracy raised missed calls or cut correct-tool accuracy (M6, round 2: NO_CALL +3.6, correct tool −1.0, missed +1.8).
- **Organization (causal at identical content).** The modular, numbered layout of P1's content is 1.09 pp worse than the same text as one paragraph, with NO_CALL +2.7 but forced choice −1.9. Presentation matters, in the unfavourable direction for modular layout.
- **Module ablations:** leave-one-module-out was not run (one-window fallback), so per-module causal effects are not identified.

## 6. Agent-side prompts vs post-training (questions of the brief)

| Question | Answer (screening, UTRB-v1, 1.5B) |
|---|---|
| Can agent-side optimization recover part of the SFT gain? | **No.** Recovered fraction −0.12 to −0.20 for every arm; all arms lower base accuracy |
| Can routing skills add to SFT? | **No.** Every arm lowers SFT by 0.9–1.5 pp, consistent with SFT being trained on P0's system prompt |
| Which errors are addressable by instructions? | Unnecessary calls, partly: 72 of 540 fixed by P4, against SFT's 31 |
| Which errors resist instructions? | wrong-tool discrimination (4 of 594 fixed by the prompt alone, 286 by SFT alone); missed calls (0 by the prompt alone, 73 by SFT alone); 455 of 540 unnecessary calls are fixed by neither |
| Do base-optimized instructions transfer to SFT? | **No** (C7 −1.41). There was no feedback-optimized P4 to transfer; P3 transfers at −0.92 |
| Do they survive a model upgrade? | not tested (no 7B cells in the one-window pilot) |
| Single rewrite vs iterative | the gated loop found **no** acceptable edit in 2 rounds. The single rewrite P3 is −0.85 pp from P4 (n.s.) and also below P0 |

**Error attribution** (base P0's 1,410 errors; fixed by the prompt P4, by SFT, by both, or by neither):

| Error type | Errors | Prompt only | SFT only | Both | Neither |
|---|---:|---:|---:|---:|---:|
| unnecessary call | 540 | 54 | 13 | 18 | 455 |
| wrong tool | 594 | 4 | 286 | 29 | 275 |
| invalid output | 158 | 18 | 38 | 10 | 92 |
| missed call | 118 | 0 | 73 | 9 | 36 |
| **Total** | **1,410** | **76** | **410** | **66** | **858** |

The prompt's 142 fixes are outweighed by 218 newly broken items.

## 7. Cost and efficiency

| Route | One-time cost | Per-request cost | UTRB-v1 joint |
|---|---|---|---|
| Original SFT (D-076) | 8,000 rows; 0.348 GPU-h | none | **+13.6 pp** |
| Agent-side prompts P1–P4 | $1.95 of Kimi (30 calls) + one window (≈ 15 min of the 41 were optimization) | **+182 to +239 prompt tokens per request (+21 to +27%)**; latency +1–2% at p50 | −1.8 to −2.7 pp (base); −0.9 to −1.5 pp (SFT) |

**Maintenance.**
- A versioned skill would have been cheap to maintain: P0 → P1 in one call; each module edit about $0.08.
- But the loop found no edit worth committing, and the deployed result is harmful at this model size.
- The safe production choice for this router is therefore **P0 plus post-training**.

## 8. Registered criteria and decision

| Criterion | Result |
|---|---|
| 1. C1 ≥ +3 pp, CI > 0 | **no** (−2.68) |
| 2. P4 beats P2 | **no** (−0.39, n.s.) |
| 3. Better decisions (matched call rate or AUROC) | **no** (−2.68 vs matched P0; AUROC n.s.) |
| 4. NO_CALL ≥ +5, missed ≤ +3, correct tool ≥ −2 | **no** (NO_CALL +9.8, missed +2.8, but correct tool −7.0) |
| 5. Invalid ≤ +1 | yes (−1.16) |

**Registered decision: NO-GO.** C1's upper bound (−1.02) is below +3, and P4 − P2 does not exclude 0. The result is adequately powered: C1's CI half-width is 1.7 pp, and the CI lies entirely below 0. See [S2R_research_decision.md](S2R_research_decision.md).

## 9. Limitations

**Scope of the pilot:**
- **Arms and models:** one-window scope only. No GEPA, iterative whole-prompt P3i, hand rule (PNC), placebo band, module ablations, 7B or Kimi targets.
- **No optimized P4 exists to test.** The loop accepted nothing, so P4 is P1. The finding is about **these instructions at this size**, not a proof that no agent-side text can help.
- **The gate was joint-only** (registered deviation); a forced-choice gate would only have rejected more.

**Validity of the comparisons:**
- **Prompt length is confounded with presentation in P2.** The P2 effect shows that "more system text" hurts, but which property of it (length, position before the catalogue, wording) is not separated. A length-matched shorter catalogue or position test would be needed.
- **SFT was trained only with P0.** Its losses reflect a distribution shift as much as instruction content.
- **P2 placebo wording:** P2 contains one mild generic sentence ("Do not choose an unsuitable tool merely because it appears in the list"), beyond a pure restatement.

**Evaluation status:**
- **Screening only:** UTRB-v1 is development-era. confirm3 (sealed) would be needed to confirm. Confirmation is not recommended, because the result is negative.
- **Automated content checks only;** no human validation.
- **Freeze history:** the freeze was re-issued twice before any prompt existed, to fix two checker / calibration bugs (section numbers counted as digits; negated "do not explain" phrases; length guidance). Both re-issues are documented and committed.
