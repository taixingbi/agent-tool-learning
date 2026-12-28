# E1: confirm3 results (one-time independent confirmation)

**Decision:** D-104.
**Source:** `results/E1_analysis.json`, produced by the frozen `paper1-post-training/skills/e1_analyze.py`, unchanged.
**Data:** confirm3, sha256 `68c084d0…41046`:
- 440 requests: 220 tool requests and 220 genuine NO_CALL requests (203 dataset irrelevance, 17 environment-without-tool);
- each request at K = 5, 10, 20, 50 and 100 candidates, giving 2,200 items;
- every tool request is a `seen_tool` request.

**Statistics:**
- The unit is the request: a request-clustered paired bootstrap over 440 clusters, 10,000 resamples, seed 104001.
- Holm correction over the 9 registered contrasts at α = 0.05.
- The primary metric is joint routing accuracy. The minimum meaningful effect (MME) is +3 pp.

**Status:** confirm3 is now **spent** (see `E1_confirm3_execution.md`).

## 1. The 9 registered contrasts

| # | Contrast (joint accuracy, pp) | Δ | 95 % CI | Holm p | Registered verdict |
|---|---|---|---|---|---|
| C1 | 7B Q2 (S4 self-optimizer) − 7B P0 | +0.36 | [−0.55, +1.27] | 1.00 | **CONFIRMED NULL** |
| C2 | 7B P3T (S2 transfer prompt) − 7B P0 | +0.50 | [−0.41, +1.36] | 1.00 | **CONFIRMED NULL** |
| C3 | 7B P0-Cal (frozen threshold) − 7B P0 | 0.00 | [−0.36, +0.36] | 1.00 | **CONFIRMED NULL** |
| C4 | 7B QC2 (clean control) − 7B P0 | +0.32 | [−0.50, +1.09] | 1.00 | **CONFIRMED NULL** |
| C5 | 1.5B base + S1 L3 library − 1.5B base | −0.50 | [−1.82, +0.77] | 1.00 | **CONFIRMED NULL** |
| C6 | 1.5B base + S2 P3 − 1.5B base | −0.14 | [−1.68, +1.41] | 1.00 | **CONFIRMED NULL** |
| C7 | SFT − 1.5B base | **+16.18** | [+13.91, +18.45] | < 0.001 | **DIFFERENCE DETECTED** |
| C8 | SFT − 1.5B base + L3 | **+16.68** | [+14.36, +19.00] | < 0.001 | **DIFFERENCE DETECTED** |
| C9 | SFT (1.5B) − 7B P0 | **+2.73** | [+1.05, +4.36] | 0.015 | **DIFFERENCE DETECTED** |

**Registered summary:** **INPUT-SIDE NULL CONFIRMED.** Every input-side contrast (C1, C2, C4, C5 and C6, plus the calibration contrast C3) has a 95 % upper bound below +3 pp, so each excludes the minimum meaningful benefit.
- C1, C2 and C4 also showed no gain over the calibrated reference: Q2, P3T and QC2 against P0-Cal are +0.36, +0.50 and +0.32, all n.s.
- No contrast was INCONCLUSIVE. The largest input-side upper bound is +1.41 pp (C6).
- C6 also failed the protected-metric tolerance (correct tool −7.6 pp); its null verdict is unaffected.

**How to read C9:**
- On confirm3, SFT's joint accuracy is detectably higher than prompted 7B P0, which survives Holm correction.
- The point estimate (+2.73) is below the +3 pp MME, and the interval [+1.05, +4.36] contains it. So the size of the advantage is uncertain: it may be smaller than what the protocol defines as meaningful.
- A non-significant difference would not have meant equivalence. Equally, this detected difference does not establish a general superiority of a fine-tuned 1.5B over a 7B (see §5 and `E1_generalization_analysis.md`).

## 2. Levels per arm (confirm3; 2,200 items; percentages)

| Arm | Joint [95 % CI] | NO_CALL acc. | Correct tool | Unnecessary | Missed | Wrong tool | Invalid | Forced choice | Exact AUROC |
|---|---|---|---|---|---|---|---|---|---|
| 7B P0 | 90.18 [88.14, 92.18] | 94.82 | 85.55 | 5.18 | 6.64 | 7.55 | 0.14 | 89.45 | 0.982 |
| 7B P0-Cal | 90.18 [88.14, 92.23] | 95.09 | 85.27 | 4.91 | 7.09 | 7.64 | 0.00 | 89.45 | — |
| 7B P3T | 90.68 [88.64, 92.64] | 97.00 | 84.36 | 2.91 | 8.64 | 6.27 | 0.41 | 89.73 | 0.986 |
| 7B Q2 | 90.55 [88.55, 92.45] | 95.91 | 85.18 | 4.00 | 7.00 | 7.45 | 0.23 | 89.55 | 0.982 |
| 7B QC2 | 90.50 [88.41, 92.50] | 94.73 | 86.27 | 4.82 | 6.36 | 7.18 | 0.32 | 89.64 | 0.981 |
| 7B GEPA-native (descr.) | 89.55 [87.50, 91.50] | 92.45 | 86.64 | 7.27 | 4.91 | 7.55 | 0.59 | 89.36 | 0.981 |
| 1.5B base P0 | 76.73 [74.09, 79.36] | 78.09 | 75.36 | 20.27 | 5.64 | 16.73 | 1.95 | 77.82 | 0.936 |
| 1.5B base + L3 | 76.23 [73.41, 78.91] | 78.00 | 74.45 | 20.00 | 6.45 | 16.55 | 2.27 | 77.73 | 0.935 |
| 1.5B base + P3 | 76.59 [73.77, 79.27] | 85.45 | 67.73 | 12.82 | 11.91 | 17.36 | 2.36 | 73.91 | 0.930 |
| SFT | **92.91** [91.09, 94.59] | 94.82 | **91.00** | 4.27 | 2.55 | 6.27 | 0.55 | **91.73** | **0.988** |
| SFT-Cal | 90.77 [88.45, 92.91] | 98.55 | 83.00 | 1.45 | 13.27 | 3.73 | 0.00 | 91.73 | — |
| GRPO-anchoring | 87.36 [84.73, 89.91] | 99.09 | 75.64 | 0.45 | 20.00 | 4.27 | 0.27 | 90.36 | 0.985 |

**Definitions:**
- NO_CALL accuracy, correct tool, unnecessary, missed and wrong tool each have 1,100 items in their denominator; invalid has 2,200.
- Unnecessary is computed over NO_CALL items; missed and wrong tool over tool items. Invalid counts unparseable or out-of-catalogue answers.
- Forced choice is request B: the tool chosen when the model must name one, scored on tool items.
- Exact AUROC uses the exact call score S\* = log(1 − P(NO)) − log P(NO) to separate tool from NO_CALL items.
- The GEPA arm as deployed equals P0 (E2), so GEPA − P0 = 0 by construction. GEPA-native is E2's unfiltered candidate 8, reported descriptively.

## 3. NO_CALL and forced-choice findings

**7B prompt levers:**
- **Forced choice** moves by at most +0.27 pp, with every CI including 0.
- **NO_CALL accuracy** rises for Q2 (+1.09 [+0.18, +2.15]) and P3T (+2.18 [+1.15, +3.33]).
- **The cost:** for P3T, missed calls rise by +2.00 [+0.74, +3.36] and correct tool falls by −1.18 [−2.57, +0.17].
- **The pattern:** both prompts lower the call rate (Q2 −0.82, P3T −2.36 pp). This is the propensity shift seen on UTRB-v1, not a discrimination gain (`E1_call_propensity_analysis.md`).

**1.5B base prompt levers:**
- The P3 prompt raises NO_CALL accuracy by +7.36 [+5.42, +9.34], but lowers correct tool by −7.64 [−9.55, −5.71] and **forced choice by −3.91 [−5.70, −2.23]**. The joint effect nets to −0.14.
- It is the only lever that measurably *harms* discrimination.
- Its joint effect ranges from +3.64 pp at K = 10 to −5.68 pp at K = 100.
- The L3 description library changes no metric detectably (|Δ| ≤ 0.91 pp on every metric).

**Post-training:**
- **SFT − base:** both components improve:
  - NO_CALL +16.73 [+13.51, +20.00];
  - correct tool +15.64 [+12.35, +18.89];
  - forced choice +13.91 [+10.83, +16.94];
  - AUROC +0.051 [+0.039, +0.065].
- **The gain grows with K:** +11.1 pp at K = 5 and +21.4 at K = 50.
- **SFT − 7B P0:**
  - NO_CALL is identical (Δ 0.00 [−2.06, +1.94]);
  - the gain sits in correct tool (+5.45 [+2.86, +8.06]) and fewer missed calls (−4.09);
  - forced choice is +2.27 [−0.27, +4.78], not significant.
  - So the joint difference is mainly SFT calling on tool items where the 7B wrongly abstains, plus a non-significant forced-choice lead.

**GRPO-anchoring (descriptive):**
- Against SFT it is −5.55 [−7.77, −3.41]. It abstains much more: NO_CALL 99.1 %, missed calls 20.0 %.
- Its forced choice (90.4) and AUROC (0.985) are close to SFT's (91.7, 0.988); the forced-choice difference is −1.36 [−3.18, +0.45].
- This repeats the confirm2 pattern: after SFT, GRPO moves the call decision, not discrimination, and here it moves it in the over-abstaining direction.

## 4. Calibration

**P0-Cal (frozen τ₀ = 0.564 on S\*) equals P0** to within 0.00 [−0.36, +0.36]. It flips 8 items each way; on confirm3 the 7B's greedy call decision is already at the frozen threshold's operating point.

**SFT-Cal (frozen confirm2 τ = 2.868 on the top-20 score), descriptive D6:**
- It *lowers* SFT by −2.14 [−3.73, −0.59]: NO_CALL +3.73, but missed calls +10.73.
- The threshold that helped on confirm2 (+3.4 pp) over-abstains on confirm3. A frozen threshold does not transfer across NO_CALL constructions and base rates (confirm3 is 50 % NO_CALL by item).
- D9, SFT-Cal − 7B P0-Cal = +0.59 [−1.23, +2.32]: with both arms at their frozen thresholds, no difference is detected.

## 5. Limits specific to these results

1. **Seen tools.** Every confirm3 tool request is `seen_tool`, and 191 of 220 tool requests have a gold tool that occurs among the SFT training golds (`results/S1A_confirm3_audit.json`). The requests themselves have zero overlap with the current checkpoints' training data on six checks.
   - This favors the post-trained arms in C7–C9.
   - C9 in particular is a comparison on tools SFT has been trained to route to, not on unseen tools.
2. **Rule-derived labels.** Labels are rule-derived, with no human annotation; 62 items are flagged ambiguous.
   - On the ambiguous subgroup, SFT scores 83.9 % and 7B P0 56.5 %. The subgroup is too small for inference and is reported descriptively.
3. **Different NO_CALL construction.** confirm3's NO_CALL items are genuine dataset-irrelevance rows (as in confirm2), not UTRB-v1's request-matched plausible tools. Absolute levels are therefore not comparable with UTRB-v1, and only contrasts are compared (`E1_generalization_analysis.md`).
4. **Not globally untouched.** confirm3 is independent of the evaluated checkpoints and of every prompt-optimization input, but its source pools were used in Paper 1's earlier phases:
   - archived Phase-2 SFT rows: 219 of 220 tool requests;
   - Phase-1 BFCL evaluation exposure: 203 of 220 NO_CALL requests.
5. **One run per arm.** There is a single deterministic greedy pass per arm and no seed variation. The 7B arms ran on a shared server with prefix caching, and the 1.5B arms ran in a dedicated window.
