# E1: development versus confirmation (UTRB-v1, confirm2, confirm3)

**Decision:** D-104. This analysis is descriptive.
**Source:** `results/E1_generalization.json`, built by `paper1-post-training/skills/e1_generalization.py`. Its counterparts come from S1–S4 and E2 on UTRB-v1, and from `PT_confirm2_analysis.json`.

**The three sets differ in construction, so compare contrasts, not levels:**

| Set | Role | Requests / items | NO_CALL construction | NO_CALL share (requests) |
|---|---|---|---|---|
| UTRB-v1 | development-era screening, used for S1–S4 and E2 | 568 / 2,840 | request-matched plausible tools | 26 % |
| confirm2 | independent confirmation (post-training), spent | 609 / 3,045 | genuine dataset irrelevance | 50 % |
| confirm3 | independent confirmation (input side + post-training), spent | 440 / 2,200 | genuine dataset irrelevance (+17 env-no-tool) | 50 % |

## 1. The 9 contrasts on each set

| Contrast (joint, pp) | UTRB-v1 Δ [95 % CI] | confirm2 Δ [95 % CI] | confirm3 Δ [95 % CI] | Same sign as UTRB-v1? |
|---|---|---|---|---|
| C1 7B Q2 − P0 | +0.53 [−0.32, +1.37] | — | +0.36 [−0.55, +1.27] | yes |
| C2 7B P3T − P0 | +0.92 [−0.07, +1.97] | — | +0.50 [−0.41, +1.36] | yes |
| C3 7B P0-Cal − P0 | +0.25 [−0.11, +0.60] | — | 0.00 [−0.36, +0.36] | — (zero) |
| C4 7B QC2 − P0 | −0.28 [−0.95, +0.42] | — | +0.32 [−0.50, +1.09] | no (both ≈ 0) |
| C5 1.5B L3 − base | 0.00 [−0.81, +0.81] | — | −0.50 [−1.82, +0.77] | — (zero) |
| C6 1.5B P3 − base | −1.83 [−3.27, −0.39] | — | −0.14 [−1.68, +1.41] | yes |
| C7 SFT − base | +13.38 [+11.30, +15.46] | +16.35 [+14.38, +18.42] | +16.18 [+13.91, +18.45] | yes |
| C8 SFT − base + L3 | +13.38 [+11.27, +15.46] | — | +16.68 [+14.36, +19.00] | yes |
| C9 SFT − 7B P0 | +1.65 [−0.39, +3.70] | +0.23 [−1.67, +2.07] | **+2.73 [+1.05, +4.36]** | yes |

**Sources of the UTRB-v1 counterparts:**
- C1 and C3 from S4;
- C2 from E2 (−D2);
- C4 from E2 D3;
- C5 from S1 C4;
- C6 from S2 C4;
- C7 from S1 D5;
- C8 from −S1 C6;
- C9 from S3 (`sft_gain_minus_q7_P0`).

The UTRB-v1 7B uses the same P0 prompt. confirm2 had no input-side arms.

## 2. What replicated

**1. The input-side null replicated, and confirm3 adds the precision that UTRB-v1 lacked for the 1.5B levers.**
- All six input-side contrasts lie within ±0.5 pp of zero on confirm3, with every upper bound ≤ +1.41 pp.
- On UTRB-v1 the same contrasts were within −1.83 to +0.92.
- The largest UTRB-v1 point estimate (P3T, +0.92) shrank to +0.50.
- The only significant UTRB-v1 input-side effect, the P3 harm on the 1.5B (−1.83), shrank to −0.14. Its mechanism replicated: forced choice −3.9 pp, with propensity and discrimination moving in opposite directions.
- **No input-side lever moved from "n.s. on UTRB" to "positive on confirm3".**

**2. The post-training gain replicated in size and direction on every set.**
- SFT − base is +13.4 (UTRB-v1), +16.4 (confirm2) and +16.2 (confirm3).
- The larger confirmation values are consistent with genuine-irrelevance NO_CALL items. SFT abstains on these at similar rates on confirm2 and confirm3, whereas UTRB-v1's plausible-tool NO_CALL items are hard for every model not trained on that construction.

**3. The propensity / discrimination pattern replicated** (`E1_call_propensity_analysis.md`):
- the prompts shift the call rate and leave forced choice unchanged;
- SFT moves forced choice and AUROC;
- GRPO after SFT moves only the call decision. On confirm2 this went towards calling; on confirm3 GRPO-anchoring over-abstains, missing 20 % of tool items.

## 3. What changed

**C9, SFT − 7B P0:**
- No difference was detected on UTRB-v1 (+1.65 [−0.39, +3.70]) or confirm2 (+0.23 [−1.67, +2.07]).
- On confirm3 it is +2.73 [+1.05, +4.36], Holm p = 0.015.

**Reading it conservatively:**
- **Direction:** all three point estimates are positive, and the confirm3 interval overlaps both earlier intervals.
- **Size:** the evidence is consistent with a small SFT advantage of about 0–4 pp that only the confirm3 test detected. It is not a reversal.
- **Mechanism:** on confirm3 the advantage comes from fewer missed calls (2.6 vs 6.6 %) and higher correct tool (+5.45). NO_CALL accuracy is identical.
- **A favorable construction:** every confirm3 tool request is `seen_tool`, and 191 of 220 have an SFT-training gold tool.
- **Operating point:** at both arms' frozen thresholds the difference is +0.59 [−1.23, +2.32] (D9).
- **What it does not show:** this is not evidence that the 1.5B SFT is generally better than the 7B. Earlier non-detection was not evidence of equivalence either.

**Frozen thresholds:**
- The SFT calibration that added +3.4 pp on confirm2 cost −2.1 pp on confirm3.
- P0-Cal, from UTRB-v1, added +0.25 there and 0.00 here.
- Threshold transfer is construction-dependent.

**The hard-negative arms are not on confirm3.** Their UTRB-v1 advantage had already reversed on confirm2. They were not re-evaluated, by design.

## 4. Independence of the confirmation

**Confirm3 is independent of:**
- every evaluated checkpoint's training data: 0 hits on six overlap checks;
- every prompt-optimization input: S1–S4 and E2 used UTRB-v1 and S1 opt/val only, with 0 hits;
- every frozen prompt: 0 confirm3 8-grams, ids or provenance ids (`results/E1_audit.json`).

**It is not globally untouched:**
- 219 of its 220 tool requests come from archived Phase-2 SFT rows, and 203 of its 220 NO_CALL requests from Phase-1 BFCL evaluation exposure;
- its tools are seen tools.

**It was evaluated after the development decisions were frozen**, exactly once, with a registered analysis.
