# ACL Tier 3 (ACL-6): hidden regressions

**Decision:** D-109. **Population:** the semantic-clean holdout (primary).

**Sources:** `results/ACL6_analysis.json` → `hidden_regressions`, `prevalence`, `subsets`.

**Registered H4 rule.** A pair counts as a *hidden missed-call regression* when both of these hold:
- joint accuracy at the natural holdout prevalence (43.7 % NO_CALL) is ≥ −1 pp;
- CALL accuracy is ≤ −5 pp, with 95 % CI upper bound < 0.

**H4 = supported.** Both families have at least one such pair.

## 1. Registered pairs (y − x; pp, 95 % CI)

**Qwen:**

| Pair | Joint (natural) | Joint @0.5 | CALL accuracy | NO_CALL accuracy | AUROC | Hidden |
|---|---|---|---|---|---|---|
| R5 − R0 (hard-negative SFT vs base) | **+4.0** | +6.9 | **−15.9** [−19.6, −12.2] | +29.7 | +8.1 | **yes** |
| R5 − R4 (hard-negative vs standard SFT) | −6.8 | −4.1 | −25.6 [−28.8, −22.5] | +17.5 | +2.2 | no (joint visibly drops) |
| R7 − R6 (both + cal τ) | −7.2 | −4.6 | −25.1 [−28.0, −22.2] | +16.0 | +2.2 | no |
| R3 − R0 (GEPA vs P0) | +1.6 | +2.3 | −2.8 [−4.2, −1.3] | +7.3 | +1.1 | no (below 5 pp) |
| R2 − R0 (cal τ vs native) | +1.7 | +2.4 | −2.8 [−3.9, −1.7] | +7.5 | 0 | no (below 5 pp) |
| R1 − R0 (frozen D-107 τ) | −5.0 | −1.2 | −31.0 [−34.5, −27.4] | +28.6 | 0 | no (joint visibly drops) |
| R4 − R0 (standard SFT vs base) | +10.8 | +11.0 | +9.7 | +12.2 | +6.0 | no (no regression) |

**Granite:**

| Pair | Joint (natural) | Joint @0.5 | CALL accuracy | NO_CALL accuracy | AUROC | Hidden |
|---|---|---|---|---|---|---|
| R5 − R0 | **+1.5** | +2.8 | **−7.4** [−10.9, −3.8] | +13.1 | +4.9 | **yes** |
| R1 − R0 | **−0.5** | +0.4 | **−6.7** [−8.3, −5.1] | +7.4 | 0 | **yes** |
| R5 − R4 | −5.0 | −3.0 | −19.1 [−21.9, −16.4] | +13.2 | +0.4 | no |
| R7 − R6 | −5.5 | −3.9 | −16.5 [−19.2, −13.8] | +8.6 | +0.4 | no |
| R3 − R0 | 0.0 | 0.0 | 0.0 | −0.1 | 0.0 | no (R3 = P0) |
| R2 − R0 | +0.3 | +0.4 | 0.0 | +0.7 | 0 | no |
| R4 − R0 | +6.5 | +5.8 | +11.7 | −0.1 | +4.5 | no |

## 2. The five hidden-regression types the brief asks about

1. **Joint accuracy improves while CALL accuracy deteriorates.** This happens in both families.
   - **Qwen hard-negative SFT vs base:** +4.0 joint, but −15.9 CALL; the missed-call rate rises from 4.0 % to 29.0 %.
   - **Granite hard-negative SFT vs base:** +1.5 joint, −7.4 CALL (missed calls 9.0 % → 22.1 %).
   - **Granite with the D-107 threshold:** −0.5 joint, −6.7 CALL.
   - All of these would look neutral or positive on a joint-accuracy leaderboard.
2. **NO_CALL accuracy improves through excessive abstention.** The large NO_CALL gains of hard-negative SFT (+17.5 / +13.2 over standard SFT) come with call rates of 52.9 % / 58.2 %, against 75.5 % / 74.7 %.
   - **At matched call rate** the NO_CALL advantage disappears: R5 − R4 NO_CALL is −0.5 (Qwen) and −3.9 (Granite) (`ACL6_matched_call_rate_analysis.md`).
   - **What that leaves:** most of the abstention gain is criterion, not discrimination. The exception is the hard NO_CALL lists, where hard negatives do add discrimination.
3. **AUROC improves without improving the selected operating point.** Hard-negative SFT has the highest pooled AUROC in both families (80.4 / 80.5 vs 78.2 / 80.2), yet at its native, cal-fitted and matched-rate operating points its joint accuracy is **below** standard SFT's at p ≤ 0.5.
   - **Why:** the AUROC gain sits in the hard-negative subset (+24 / +27 points of interaction). A single threshold over both constructions cannot exploit it.
   - **GEPA (Qwen)** shows the same pattern in small: AUROC +1.1 [+0.0, +2.1] with no change at matched call rate (+0.4).
4. **Tool selection improves without overall routing improving.**
   - **The case:** hard-negative SFT's forced-choice accuracy equals or exceeds standard SFT's (Qwen 91.0 vs 91.0; Granite 93.3 vs 92.7), while its joint accuracy is lower (66.7 vs 73.5; 69.8 vs 74.8).
   - **The cause:** the "which tool" capability is intact, and the "whether to call" criterion moved.
   - **Same in Tier 2:** hard-negative SFT's forced choice was preserved there too (D-108).
5. **Method rankings reverse under different prevalences or error costs.**
   - **Prevalence:** 27 (Qwen) and 22 (Granite) pairs reverse significantly between p = 0.1 and 0.9, or between random and hard lists. The central one is R5 − R4: −21.3 → +13.2 (Qwen) and −15.9 → +9.9 (Granite).
   - **Cost:** under cost vector B (a missed call costs 3×), standard SFT has the lower expected cost at every registered p ≤ 0.75. Hard-negative SFT becomes cheaper only at p = 0.9.

## 3. Consequence for reporting

A single joint-accuracy number at one prevalence would have reported:
- hard-negative SFT as a +4 pp (Qwen) or +1.5 pp (Granite) improvement over base;
- the D-107 threshold as roughly neutral in Granite.

Both hide a 7–31 pp loss of tool-requiring requests.

**Every intervention in the paper is reported with:**
- CALL-only accuracy and the missed-call rate;
- NO_CALL accuracy and the false-call rate;
- the call rate;
- forced-choice accuracy and AUROC;
- joint accuracy across a prevalence grid.

**Concealment is not a new idea.** That aggregate scores conceal tool-use failures is stated in ToolFailBench (2607.04686), so it is not claimed as new. What is new here is the specific, replicated case: **hard-negative SFT in a generative router conceals a large missed-call regression behind flat or better joint accuracy.** It holds in two families, at two seeds (seed 43: R5b − R4b missed-call rate +19.3 / +21.0), on fresh sealed data, and on three external benchmarks in D-108.
