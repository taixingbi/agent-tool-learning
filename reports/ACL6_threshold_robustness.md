# ACL Tier 3 (ACL-6): threshold robustness

**Decision:** D-109. **Population:** the semantic-clean holdout (primary). **Source:** `results/ACL6_analysis.json` → `taus` and `threshold_robustness`.

**Score:** S1 = log p(call) − log p(NO_CALL), from first-token log-probabilities. The router calls if S1 ≥ τ, keeping its own tool choice; a call forced by the threshold uses the forced-choice tool.

## 1. Thresholds

| Arm | Qwen τ | Granite τ |
|---|---|---|
| frozen D-107 τ (R1, fitted on ACL-1 dev at 50 % NO_CALL) | 7.387 | 2.074 |
| cal-fitted, base (R2) | 1.705 | 0.306 |
| cal-fitted, standard SFT (R6) | 1.380 | 1.294 |
| cal-fitted, hard-negative SFT (R7) | 0.375 | −0.115 |
| cal-fitted, GEPA prompt (R3c) | 1.500 | 0.379 |

**Calibration partition:** 45 % NO_CALL (100 of 220 requests).

## 2. Joint accuracy (%) by NO_CALL prevalence under each threshold rule

Native, D-107 and cal thresholds are deployable. The **prevalence-adjusted** τ_p and the **oracle** τ*(p) are **descriptive only**:
- **τ_p** = τ_cal − log((1 − p)/p) + log((1 − π_cal)/π_cal), a Saerens-type log-prior shift that assumes a calibrated S1;
- **τ*(p)** is fitted on holdout labels, an upper bound.

| Arm | p | Qwen native | D-107 τ | cal τ | τ_p (descr.) | oracle (descr.) | Granite native | D-107 τ | cal τ | τ_p | oracle |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R0 base | 0.1 | 76.0 | **51.0** | 74.3 | 76.5 | 76.9 | 77.1 | 71.8 | 77.2 | 80.4 | 82.0 |
| | 0.5 | 60.2 | 59.0 | 62.6 | 62.5 | 62.9 | 66.6 | 67.0 | 66.9 | 67.1 | 67.5 |
| | 0.9 | 44.4 | **67.0** | 50.9 | 57.6 | 90.0 | 56.0 | 62.1 | 56.7 | 62.8 | 89.9 |
| R4 standard SFT | 0.1 | 86.0 | **24.0** | 84.1 | 86.3 | 86.5 | 87.6 | 83.9 | 86.3 | 87.8 | 88.3 |
| | 0.5 | 71.2 | 55.2 | 71.6 | 71.5 | 71.6 | 72.3 | 73.3 | 73.3 | 73.7 | 74.0 |
| | 0.9 | 56.3 | **86.4** | 59.0 | 67.7 | 89.8 | 57.1 | 62.8 | 60.2 | 70.1 | 89.8 |
| R5 hard-negative SFT | 0.1 | 64.7 | **12.2** | 63.2 | **75.2** | 86.2 | 71.7 | 58.6 | 72.4 | **83.4** | 88.2 |
| | 0.5 | 67.1 | 51.1 | 67.0 | 66.9 | 70.5 | 69.4 | 67.2 | 69.4 | 69.2 | 72.3 |
| | 0.9 | 69.5 | **90.1** | 70.8 | 83.1 | 90.1 | 67.1 | 75.7 | 66.3 | 76.9 | 89.7 |
| R3 GEPA | 0.1 | 74.3 | 48.5 | 72.0 | 75.2 | 76.4 | 77.1 | 71.8 | 77.1 | 80.3 | 81.9 |
| | 0.9 | 50.7 | 70.1 | 55.6 | 60.7 | 90.0 | 56.0 | 62.0 | 57.0 | 63.1 | 89.9 |

The full grid is in `results/ACL6_tables.md`.

**At extreme prevalences the oracle is close to trivial.** At p = 0.9 it is about 90 % for every arm, because it can always answer NO_CALL. It bounds what thresholds alone can do; it is not a useful operating point.

## 3. Findings

1. **A fixed historical threshold transfers in both directions.**
   - **Qwen:** the frozen D-107 τ (fitted at 50 % NO_CALL on ACL-1 dev) is very conservative here. It costs −25 pp at p = 0.1 for the base (76.0 → 51.0) and −62 pp for standard SFT (86.0 → 24.0). It *gains* at p = 0.9 (44.4 → 67.0; 56.3 → 86.4).
   - **The registered pair R1 − R0** (Qwen: joint −5.0 at the natural prevalence, CALL **−31.0**) is one of the hidden regressions (`ACL6_hidden_regressions.md`). In Granite the same pair qualifies under the registered rule: joint −0.5, CALL −6.7.
   - This replicates the D-108 two-way transfer on new, sealed data.
2. **A threshold calibrated on development data at the deployment prevalence recovers the D-107 losses** and is the right deployable baseline.
   - **At p = 0.5** it adds +2.4 (Qwen base) and +0.3 (Granite base) to native decisions.
   - **It cannot create discrimination.** Base + cal τ stays 9 (Qwen) and 6 (Granite) points below standard SFT at p = 0.5, which is registered contrast H2 (supported).
3. **Prevalence-adjusted thresholds help where the criterion is far from the target prior.** This is descriptive, and it assumes the target prevalence is known.
   - **Hard-negative SFT at p = 0.1** gains +10.5 (Qwen) and +11.7 (Granite) over its native decisions, closing much of its gap to standard SFT. Qwen R5 with τ_p is 75.2 against R4's 86.0, so it does **not** close the gap entirely.
   - **At p = 0.9** τ_p also lifts the base and standard SFT by 7–13 points.
   - **When it falls short.** It is short of the oracle wherever S1 is miscalibrated. The Saerens adjustment needs calibrated posteriors, and these first-token scores are not calibrated.
4. **When threshold adjustment is enough and when it is not.**
   - **Enough:** under pure prevalence shift, a criterion that is wrong for the deployment prior is fixable by τ alone, given a calibration set at the deployment prevalence or a trusted prior estimate. That covers GEPA's prompt, the D-107 τ and most of hard-negative SFT's missed-call cost.
   - **Not enough:** at matched call rates, base and GEPA trail standard SFT by 9–10 points of joint accuracy, and on hard negative lists only hard-negative training lifts AUROC above chance. Those gaps need a discrimination gain from training.
