# ACL Tier 3 (ACL-6): matched-call-rate analysis

**Decision:** D-109. **Population:** the semantic-clean holdout (primary). **Source:** `results/ACL6_analysis.json` → `matched_rate`.

**Three separate dimensions:**
- **tool-selection discrimination:** forced-choice accuracy on CALL items;
- **call-decision discrimination:** AUROC of S1 = log p(call) − log p(NO_CALL);
- **call propensity:** the call rate.

## 1. Deployable comparison (development-derived operating point)

**Operating point.** For each arm, τ is set on the **calibration partition** so that the arm's cal call rate equals cal's CALL share (0.545). Holdout labels are not used, so these are deployable operating points.

| Arm | Qwen τ | Joint | CALL | NO_CALL | Call rate | Granite τ | Joint | CALL | NO_CALL | Call rate |
|---|---|---|---|---|---|---|---|---|---|---|
| R0 base | 4.69 | 62.0 [59.5, 64.4] | 64.2 | 59.1 | 60.5 | 3.01 | 65.3 [62.8, 67.9] | 66.7 | 63.6 | 58.2 |
| R3 GEPA | 3.63 | 62.4 [59.8, 64.9] | 64.6 | 59.5 | 61.2 | 3.13 | 65.3 [62.8, 67.9] | 66.6 | 63.7 | 58.1 |
| P1 existing prompt | 2.75 | 62.2 [59.8, 64.6] | 64.3 | 59.5 | 61.2 | 2.50 | 66.2 [63.8, 68.6] | 68.7 | 63.0 | 59.7 |
| R4 standard SFT | 3.00 | **71.6** [69.3, 73.9] | 79.0 | 62.1 | 63.4 | 2.98 | **74.8** [72.7, 76.9] | 81.9 | 65.7 | 62.5 |
| R5 hard-negative SFT | −1.82 | 70.6 [68.3, 72.8] | 77.6 | 61.6 | 65.1 | −0.87 | 71.6 [69.3, 73.8] | 79.1 | 61.8 | 64.7 |

**Paired contrasts at matched rate (holdout, 95 % CI):**

| Contrast | Qwen joint | Qwen CALL | Granite joint | Granite CALL |
|---|---|---|---|---|
| R4 − R0 | **+9.6** [+7.1, +12.2] | +14.8 [+10.8, +18.8] | **+9.5** [+7.0, +12.0] | +15.2 [+11.3, +19.2] |
| R5 − R0 | +8.6 [+6.1, +11.2] | +13.4 [+9.4, +17.6] | +6.2 [+3.7, +8.8] | +12.4 [+8.3, +16.6] |
| R5 − R4 | **−1.0** [−2.7, +0.6] | −1.4 [−3.8, +1.0] | **−3.2** [−5.0, −1.4] | −2.8 [−5.4, −0.1] |
| R3 − R0 | **+0.4** [−0.9, +1.8] | +0.4 [−1.8, +2.6] | **+0.0** [−0.2, +0.2] | −0.1 [−0.4, +0.3] |

## 2. What controlling for call propensity shows

1. **Standard SFT's gain is not a propensity effect.** At matched call rates it stays at +9.5 pp joint and +15 pp CALL accuracy in both families. This is a genuine discrimination gain: forced choice +7.9 / +5.3 and AUROC +6.0 / +4.5 (levels).
2. **Most of hard-negative SFT's missed-call cost is propensity.**
   - **At native decisions:** R5 − R4 CALL accuracy is −25.6 (Qwen) and −19.1 (Granite).
   - **At matched call rates:** it is only −1.4 (n.s.) and −2.8 [−5.4, −0.1].
   - **What remains:** a small residual cost in Granite (−3.2 joint) and none detectable in Qwen. Hard-negative SFT moved the decision criterion strongly towards NO_CALL and kept its discrimination.
3. **GEPA's prompt has no effect at matched call rate:** +0.4 (Qwen) and 0.0 (Granite). Its native gain was entirely a criterion shift.

## 3. Retrospective matched-rate curves (holdout-score quantiles; **descriptive, non-deployable**)

**Joint / CALL accuracy (%) at a fixed holdout call rate:**

| Call rate | Qwen R0 | R3 | R4 | R5 | Granite R0 | R3 | R4 | R5 |
|---|---|---|---|---|---|---|---|---|
| 0.4 | 56.1 / 42.4 | 57.0 / 43.1 | 63.3 / 52.3 | 63.6 / 50.6 | 59.1 / 46.6 | 59.1 / 46.6 | 65.8 / 54.6 | 64.5 / 52.3 |
| 0.5 | 58.3 / 52.5 | 59.3 / 53.2 | 66.8 / 63.8 | 66.0 / 60.8 | 63.0 / 57.8 | 62.8 / 57.7 | 70.1 / 67.2 | 67.9 / 63.5 |
| 0.6 | 61.7 / 63.5 | 61.8 / 63.2 | 70.2 / 74.9 | 68.5 / 71.3 | 66.1 / 68.9 | 66.0 / 68.9 | 74.3 / 79.4 | 70.3 / 74.0 |
| 0.7 | 64.1 / 73.5 | 65.1 / 73.8 | 73.2 / 85.3 | 71.2 / 82.3 | 68.7 / 79.1 | 68.5 / 78.9 | 75.2 / 88.1 | 73.3 / 85.3 |

**Reading:**
- **Standard SFT leads at every call rate except one.** Its curve lies 6.5–9 pp above base and 0–4 pp above hard-negative SFT. The exception is Qwen at a 0.4 call rate, where hard-negative SFT is 0.3 pp ahead.
- **The optimized prompt and the base coincide.**

**The apparent contradiction with hard negatives' higher pooled AUROC** (R5 80.4 vs R4 78.2 in Qwen) is a composition effect:
- hard-negative SFT's discrimination gain is concentrated on the hard NO_CALL lists (`ACL6_distribution_shift_analysis.md` §2.3);
- a single pooled threshold cannot exploit it without giving up easy calls.

## 4. Implications

**To be reported separately for every intervention:**
- the operating point (call rate);
- discrimination: AUROC and forced choice;
- deployable matched-rate joint accuracy.

**Joint accuracy at one prevalence conflates all three.** In this holdout it would rank hard-negative SFT below standard SFT at 40 % NO_CALL. That ranking reverses at 75–90 % NO_CALL, and nearly disappears at a matched call rate.
