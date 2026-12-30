# D-111 tables (generated; do not edit by hand)

Source: `results/D111_analysis.json` and `results/D111_reward_diagnostics.json`.
- **Scope:** Qwen2.5-1.5B-Instruct, one GRPO seed (42) unless noted.
- **Confirmatory set:** the fresh sealed ACL-8 holdout, primary population, 95 % cluster-bootstrap CIs (10,000 resamples).
- **Descriptive only:** ACL-7 and API-Bank are spent (API-Bank was evaluated twice in D-110, amendment A3); ACL-1 dev is development data.

## Table 1. ACL-8 holdout: per-arm levels (190 requests, 1520 items, 50 % NO_CALL)

| Arm | Joint | CALL acc. | NO_CALL acc. | Missed call | False call | Forced choice | Call AUROC | Call rate | Invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| G0 base | 66.8 [64.1, 69.5] | 80.4 | 53.2 | 5.1 | 45.3 | 84.3 | 82.3 | 69.5 | 1.3 |
| G0 + cal. τ | 71.1 [68.4, 73.8] | 70.4 | 71.7 | 17.9 | 28.3 | 84.3 | 82.3 | 55.2 | 0.0 |
| G0 + GEPA prompt | 69.9 [67.3, 72.6] | 77.9 | 62.0 | 8.4 | 37.0 | 84.5 | 82.4 | 63.3 | 1.5 |
| G1 standard SFT | 79.5 [77.2, 81.8] | 89.6 | 69.5 | 3.3 | 30.4 | 91.2 | 93.2 | 63.4 | 0.3 |
| G1 + cal. τ | 83.6 [80.9, 86.1] | 83.0 | 84.1 | 12.6 | 15.9 | 91.2 | 93.2 | 51.6 | 0.0 |
| G2 hard-negative SFT | 70.9 [68.0, 73.6] | 63.0 | 78.7 | 30.3 | 21.3 | 91.6 | 85.6 | 45.3 | 0.2 |
| G2 + cal. τ | 70.1 [67.2, 73.0] | 61.3 | 78.8 | 31.7 | 21.2 | 91.6 | 85.6 | 44.7 | 0.0 |
| G3 base + GRPO | 72.5 [69.9, 75.1] | 81.3 | 63.7 | 7.5 | 35.7 | 87.5 | 84.4 | 63.6 | 0.9 |
| G4 SFT + GRPO | 81.0 [78.5, 83.4] | 89.2 | 72.8 | 4.1 | 27.1 | 91.7 | 93.4 | 61.4 | 0.2 |
| G5 HN-SFT + GRPO (R1) | 73.0 [70.2, 75.8] | 76.2 | 69.9 | 16.8 | 29.9 | 92.2 | 85.5 | 56.4 | 0.3 |
| G5-R0 HN-SFT + GRPO (R0) | 72.8 [69.9, 75.5] | 73.3 | 72.2 | 20.0 | 27.6 | 92.2 | 85.6 | 53.7 | 0.2 |
| G5 seed 43 | 72.8 [70.1, 75.5] | 76.7 | 68.9 | 16.1 | 30.8 | 92.2 | 85.7 | 57.2 | 0.3 |

AUROC is ×100. Missed call is a share of CALL items; false call is a share of NO_CALL items. τ is fitted on the ACL-8 cal split.

## Table 2. Registered primary contrasts (Holm family of 18; ACL-8)

| Contrast | Metric | Δ [95 % CI] | Holm p | Class |
|---|---|---:|---:|---|
| G5-G2 | missed-call rate (↓) | -13.4 [-15.9, -11.1] | 0.0000 | supported |
| G5-G2 | false-call rate (tolerance +5) | +8.6 [+6.6, +10.7] | 0.0000 | regression |
| G5-G2 | forced choice | +0.7 [+0.0, +1.4] | 0.7980 | not supported (upper bound below the minimum meaningful effect) |
| G5-G2 | call AUROC | -0.1 [-0.5, +0.4] | 1.0000 | not supported (upper bound below the minimum meaningful effect) |
| G5-G2 | matched-call-rate joint | +0.7 [-0.5, +1.8] | 1.0000 | not supported (upper bound below the minimum meaningful effect) |
| G5-G2 | joint vs start + cal. τ | +3.0 [+1.2, +4.7] | 0.0096 | significant, below the minimum meaningful effect |
| G4-G1 | missed-call rate (↓) | +0.8 [-0.1, +1.8] | 0.7980 | not supported (upper bound below the minimum meaningful effect) |
| G4-G1 | false-call rate (tolerance +5) | -3.3 [-4.9, -1.8] | 0.0000 | within tolerance |
| G4-G1 | forced choice | +0.5 [-0.1, +1.3] | 1.0000 | not supported (upper bound below the minimum meaningful effect) |
| G4-G1 | call AUROC | +0.2 [-0.2, +0.6] | 1.0000 | not supported (upper bound below the minimum meaningful effect) |
| G4-G1 | matched-call-rate joint | +0.3 [-0.5, +1.1] | 1.0000 | not supported (upper bound below the minimum meaningful effect) |
| G4-G1 | joint vs start + cal. τ | -2.6 [-4.2, -0.9] | 0.0220 | not supported (significant, opposite direction) |
| G3-G0 | missed-call rate (↓) | +2.4 [+0.8, +3.9] | 0.0220 | not supported (significant, opposite direction) |
| G3-G0 | false-call rate (tolerance +5) | -9.6 [-12.1, -7.2] | 0.0000 | within tolerance |
| G3-G0 | forced choice | +3.2 [+1.7, +4.7] | 0.0000 | supported |
| G3-G0 | call AUROC | +2.1 [+1.3, +2.8] | 0.0000 | significant, below the minimum meaningful effect |
| G3-G0 | matched-call-rate joint | +2.2 [+0.8, +3.6] | 0.0176 | significant, below the minimum meaningful effect |
| G3-G0 | joint vs start + cal. τ | +1.4 [-0.2, +3.1] | 0.7600 | inconclusive |

Findings: H1 = {'G5': 'not supported', 'G4': 'not supported', 'G3': 'supported', 'overall': 'partially supported'}; H2 = {'class': 'recovery with a false-call cost', 'miss': 'supported', 'false_call': 'regression', 'threshold_like': True}; H5 = {'G5': 'not supported (upper bound below the minimum meaningful effect)', 'G4': 'not supported (upper bound below the minimum meaningful effect)', 'G3': 'significant, below the minimum meaningful effect'}.
Registered decision rule: **GO** (discrimination / matched-rate effects for ['G3']; G5 pattern bounded).

## Table 3. Hidden-regression check (ACL-8; descriptive)

| Contrast | Joint | CALL acc. | NO_CALL acc. | Forced | AUROC | Call rate | Hidden regression |
|---|---:|---:|---:|---:|---:|---:|---|
| G5-G2 | +2.2 [+0.6, +3.8] | +13.2 [+10.7, +15.7] | -8.8 [-10.9, -6.8] | +0.7 [+0.0, +1.4] | -0.1 [-0.5, +0.4] | +11.1 [+9.4, +12.8] | yes (nocall_acc) |
| G4-G1 | +1.4 [+0.5, +2.4] | -0.4 [-1.3, +0.5] | +3.3 [+1.8, +4.9] | +0.5 [-0.1, +1.3] | +0.2 [-0.2, +0.6] | -2.0 [-2.9, -1.1] | no |
| G3-G0 | +5.7 [+4.2, +7.2] | +0.9 [-1.3, +3.0] | +10.5 [+8.2, +13.2] | +3.2 [+1.7, +4.7] | +2.1 [+1.3, +2.8] | -6.0 [-7.6, -4.5] | no |
| G4-G0 | +14.2 [+12.1, +16.4] | +8.8 [+5.9, +11.8] | +19.6 [+16.1, +23.2] | +7.4 [+5.0, +9.7] | +11.1 [+9.4, +12.8] | -8.2 [-10.7, -5.7] | no |
| G5-G0 | +6.2 [+3.8, +8.6] | -4.2 [-8.3, +0.0] | +16.7 [+13.3, +20.3] | +7.9 [+5.7, +10.3] | +3.2 [+1.5, +4.9] | -13.2 [-16.0, -10.3] | no |
| G1-G0 | +12.8 [+10.7, +14.9] | +9.2 [+6.3, +12.2] | +16.3 [+12.9, +19.7] | +6.8 [+4.5, +9.2] | +10.9 [+9.1, +12.6] | -6.2 [-8.6, -3.8] | no |
| G2-G0 | +4.1 [+1.6, +6.6] | -17.4 [-21.8, -12.8] | +25.5 [+21.7, +29.3] | +7.2 [+4.9, +9.6] | +3.3 [+1.5, +5.0] | -24.2 [-27.4, -20.9] | yes (call_acc) |
| G5R0-G2 | +1.9 [+0.5, +3.4] | +10.3 [+8.0, +12.6] | -6.4 [-8.3, -4.7] | +0.7 [-0.3, +1.6] | +0.0 [-0.4, +0.4] | +8.4 [+6.8, +9.9] | yes (nocall_acc) |
| G5s43-G2 | +2.0 [+0.4, +3.6] | +13.7 [+11.2, +16.3] | -9.7 [-12.0, -7.6] | +0.7 [-0.3, +1.6] | +0.1 [-0.3, +0.5] | +11.9 [+10.2, +13.7] | yes (nocall_acc) |

Hidden regression means joint Δ ≥ 0 while CALL or NO_CALL accuracy falls by ≥ 5 pp with the CI upper bound below 0.

## Table 4. Prevalence: rankings and ends tests (ACL-8; simulated reweighting of the class pools)

| NO_CALL prevalence | Ranking (best first) |
|---|---|
| 10 % | G1 > G4 > G1+t > G3 > G0 > P2 > G5 > G0+t > G2 > G2+t |
| 20 % | G4 > G1 > G1+t > G3 > G0 > G5 > P2 > G0+t > G2 > G2+t |
| 30 % | G4 > G1 > G1+t > G3 > G5 > P2 > G0 > G0+t > G2 > G2+t |
| 40 % | G1+t > G4 > G1 > G3 > G5 > P2 > G0+t > G0 > G2 > G2+t |
| 50 % | G1+t > G4 > G1 > G5 > G3 > G0+t > G2 > G2+t > P2 > G0 |
| 60 % | G1+t > G4 > G1 > G2 > G5 > G2+t > G0+t > G3 > P2 > G0 |
| 70 % | G1+t > G4 > G1 > G2 > G2+t > G5 > G0+t > G3 > P2 > G0 |
| 80 % | G1+t > G4 > G2 > G2+t > G1 > G0+t > G5 > G3 > P2 > G0 |
| 90 % | G1+t > G2 > G2+t > G4 > G0+t > G1 > G5 > G3 > P2 > G0 |

| Contrast | Δ at 10 % | Δ at 90 % | Reversal | Crossover prevalence |
|---|---:|---:|---|---|
| G5-G4 | -12.0 [-14.8, -9.3] | -3.9 [-5.9, -1.9] | no | none |
| G5-G2 | +11.0 [+8.8, +13.2] | -6.6 [-8.6, -4.8] | yes | 0.59 |
| G4-G1 | -0.0 [-0.9, +0.8] | +2.9 [+1.6, +4.3] | no | 0.10 |
| G5-G1 | -12.0 [-15.0, -9.1] | -1.0 [-3.2, +1.2] | no | 0.97 |
| G3-G0 | +1.9 [-0.0, +3.8] | +9.6 [+7.4, +11.8] | no | none |

## Table 5. G5 − G2 and G4 − G5 by list construction and track (ACL-8)

| Subset | Contrast | Missed call | False call | AUROC | Forced | Joint @10 % | Joint @90 % |
|---|---|---:|---:|---:|---:|---:|---:|
| rand | G5-G2 | -21.1 [-25.3, -16.8] | +0.5 [+0.0, +1.3] | +0.1 [-0.1, +0.3] | -0.3 [-0.8, +0.0] | +18.9 [+15.1, +22.7] | +1.6 [+0.8, +2.3] |
| rand | G4-G1 | +1.6 [+0.3, +3.2] | -1.1 [-2.1, -0.3] | +0.1 [-0.1, +0.2] | -0.3 [-0.8, +0.0] | -1.3 [-2.7, -0.1] | +0.8 [+0.0, +1.8] |
| rand | G3-G0 | +4.2 [+1.3, +7.4] | -10.5 [-13.7, -7.6] | +2.7 [+1.9, +3.5] | +1.3 [+0.0, +2.6] | -1.7 [-4.7, +1.1] | +9.9 [+7.1, +12.9] |
| rand | G5-G4 | +27.6 [+22.4, +32.9] | -0.5 [-1.6, +0.5] | -0.6 [-1.1, -0.1] | +0.0 [-1.1, +1.1] | -24.6 [-29.4, -19.9] | -2.3 [-3.3, -1.2] |
| hard | G5-G2 | -5.8 [-8.4, -3.4] | +16.6 [+12.6, +20.8] | -0.2 [-1.2, +0.9] | +1.6 [+0.3, +3.2] | +3.0 [+1.1, +5.1] | -14.9 [-18.8, -11.2] |
| hard | G4-G1 | +0.0 [-1.1, +1.1] | -5.5 [-8.2, -2.9] | +1.6 [+0.8, +2.4] | +1.3 [+0.0, +2.6] | +1.3 [+0.3, +2.4] | +5.1 [+2.7, +7.5] |
| hard | G3-G0 | +0.5 [-0.8, +2.1] | -8.7 [-12.4, -5.3] | +3.5 [+2.2, +4.7] | +5.0 [+2.4, +7.6] | +5.5 [+2.9, +8.0] | +9.3 [+6.3, +12.4] |
| hard | G5-G4 | -2.1 [-4.5, +0.3] | +6.1 [+1.6, +10.5] | +1.6 [-0.8, +4.2] | +1.1 [-1.6, +3.7] | +0.6 [-2.1, +3.2] | -5.6 [-9.7, -1.6] |
| track_seen_tool | G5-G2 | -15.6 [-20.1, -11.3] | +10.1 [+6.8, +13.8] | -0.3 [-1.0, +0.5] | +0.7 [-0.7, +2.2] | +12.0 [+8.2, +16.3] | -8.0 [-11.4, -4.9] |
| track_seen_tool | G4-G1 | +0.7 [+0.0, +1.9] | -2.2 [-4.7, +0.0] | +0.2 [-0.2, +0.7] | +0.7 [+0.0, +1.9] | +0.2 [-1.1, +1.6] | +2.0 [-0.1, +4.3] |
| track_seen_tool | G3-G0 | +1.8 [-1.1, +5.0] | -8.7 [-13.0, -4.7] | +2.2 [+0.7, +3.7] | +4.3 [+1.7, +7.4] | +3.0 [-0.8, +6.9] | +9.7 [+5.9, +13.8] |
| track_seen_tool | G5-G4 | +13.8 [+9.0, +18.9] | +3.6 [-0.7, +8.1] | -9.3 [-11.5, -7.1] | +0.7 [-1.5, +3.0] | -11.8 [-17.2, -6.9] | -4.5 [-8.4, -0.8] |
| track_unseen_family | G5-G2 | -10.1 [-14.0, -6.6] | +9.1 [+5.9, +12.5] | -0.1 [-1.0, +0.7] | +0.7 [+0.0, +1.9] | +8.2 [+4.9, +11.7] | -7.5 [-10.9, -4.3] |
| track_unseen_family | G4-G1 | +1.1 [-1.1, +3.5] | -4.0 [-6.8, -1.6] | +0.2 [-0.5, +0.9] | +0.4 [-1.2, +2.0] | -0.6 [-2.3, +1.1] | +3.5 [+1.3, +6.1] |
| track_unseen_family | G3-G0 | +3.6 [+0.8, +6.6] | -12.0 [-16.4, -7.8] | +2.4 [+1.2, +3.6] | +3.6 [+1.2, +6.2] | +1.5 [-1.7, +4.6] | +10.8 [+7.1, +14.7] |
| track_unseen_family | G5-G4 | +11.2 [+6.7, +16.0] | +2.2 [-1.6, +5.9] | -5.9 [-7.6, -4.4] | +0.7 [-1.2, +2.7] | -12.0 [-16.2, -8.0] | -3.6 [-7.1, -0.1] |
| track_unseen_tool | G5-G2 | -14.9 [-19.7, -10.2] | +5.8 [+2.5, +9.4] | +0.1 [-0.8, +1.0] | +0.5 [-1.1, +2.3] | +13.3 [+8.9, +17.7] | -3.7 [-7.0, -0.7] |
| track_unseen_tool | G4-G1 | +0.5 [+0.0, +1.6] | -3.8 [-6.9, -1.4] | +0.2 [-0.4, +0.9] | +0.5 [+0.0, +1.6] | +0.4 [-0.9, +1.7] | +3.5 [+1.2, +6.2] |
| track_unseen_tool | G3-G0 | +1.4 [+0.0, +3.2] | -7.7 [-12.2, -3.9] | +1.2 [+0.1, +2.4] | +1.0 [-1.3, +3.3] | +0.9 [-1.7, +3.3] | +7.8 [+4.4, +11.8] |
| track_unseen_tool | G5-G4 | +13.5 [+8.7, +18.6] | +2.4 [-0.5, +5.7] | -9.3 [-11.9, -6.6] | +0.0 [-3.1, +2.9] | -12.4 [-17.5, -7.5] | -3.5 [-6.7, -0.8] |
| k5 | G5-G2 | -11.6 [-14.7, -8.4] | +5.3 [+3.2, +7.6] | +0.2 [-0.3, +0.7] | +0.0 [-0.8, +0.8] | +9.4 [+6.7, +12.2] | -4.1 [-6.3, -2.1] |
| k5 | G4-G1 | +1.6 [+0.3, +3.2] | -2.4 [-4.2, -0.8] | +0.3 [-0.2, +0.8] | +0.3 [+0.0, +0.8] | -0.7 [-1.9, +0.4] | +2.0 [+0.6, +3.7] |
| k5 | G3-G0 | +2.1 [+0.0, +4.2] | -10.5 [-13.7, -7.6] | +2.1 [+1.2, +3.0] | +0.0 [-1.3, +1.3] | -0.4 [-2.6, +1.9] | +9.3 [+6.7, +12.2] |
| k5 | G5-G4 | +10.5 [+7.4, +13.9] | -0.8 [-3.9, +2.1] | -5.1 [-6.5, -3.7] | -0.5 [-2.1, +0.8] | -10.4 [-13.7, -7.2] | -0.9 [-3.6, +1.8] |
| k20 | G5-G2 | -15.3 [-18.7, -12.1] | +11.8 [+8.9, +15.0] | -0.4 [-1.1, +0.2] | +1.3 [+0.0, +2.9] | +12.6 [+9.4, +15.9] | -9.1 [-12.0, -6.5] |
| k20 | G4-G1 | +0.0 [-1.3, +1.3] | -4.2 [-6.3, -2.1] | +0.2 [-0.3, +0.6] | +0.8 [-0.5, +2.1] | +0.7 [-0.6, +1.9] | +3.8 [+2.0, +5.8] |
| k20 | G3-G0 | +2.6 [+0.8, +4.5] | -8.7 [-12.1, -5.5] | +1.9 [+0.9, +2.8] | +6.3 [+3.7, +8.9] | +4.1 [+1.5, +6.8] | +9.8 [+6.9, +13.0] |
| k20 | G5-G4 | +15.0 [+11.3, +18.7] | +6.3 [+3.4, +9.5] | -11.5 [-13.1, -10.0] | +1.6 [-0.8, +3.9] | -13.6 [-17.3, -9.9] | -6.9 [-9.7, -4.3] |

## Table 6. Secondary contrasts (ACL-8)

| Contrast | Metric | Δ [95 % CI] |
|---|---|---:|
| G5-G5R0 | miss | -3.2 [-4.5, -2.0] |
| G5-G5R0 | false_call | +2.2 [+1.2, +3.4] |
| G5-G5R0 | joint | +0.3 [-0.6, +1.1] |
| G5-G5R0 | forced | +0.0 [-0.4, +0.4] |
| G5-G5R0 | auroc | -0.1 [-0.2, -0.0] |
| G5-G5R0 | call_rate | +2.7 [+1.9, +3.6] |
| G5R0-G2 | miss | -10.3 [-12.5, -8.0] |
| G5R0-G2 | false_call | +6.3 [+4.6, +8.2] |
| G5R0-G2 | joint | +1.9 [+0.5, +3.4] |
| G5R0-G2 | forced | +0.7 [-0.3, +1.6] |
| G5R0-G2 | auroc | +0.0 [-0.4, +0.4] |
| G5R0-G2 | call_rate | +8.4 [+6.8, +9.9] |
| G5s43-G2 | miss | -14.2 [-16.7, -11.7] |
| G5s43-G2 | false_call | +9.5 [+7.5, +11.6] |
| G5s43-G2 | joint | +2.0 [+0.4, +3.6] |
| G5s43-G2 | forced | +0.7 [-0.3, +1.6] |
| G5s43-G2 | auroc | +0.1 [-0.3, +0.5] |
| G4-G5 | joint | +8.0 [+6.2, +9.8] |
| G4-G5 | miss | -12.8 [-15.7, -10.0] |
| G4-G5 | false_call | -2.8 [-5.0, -0.5] |
| G4-G5 | forced | -0.5 [-1.8, +0.8] |
| G4-G5 | auroc | +7.9 [+6.7, +9.2] |
| G3-G1 | joint | -7.0 [-8.9, -5.1] |
| G3-G1 | forced | -3.7 [-5.8, -1.7] |
| G3-G1 | auroc | -8.8 [-10.4, -7.3] |
| G3-G1 | call_acc | -8.3 [-11.1, -5.7] |
| G3-G1 | nocall_acc | -5.8 [-8.9, -2.5] |
| G3-G2 | joint | +1.6 [-0.5, +3.9] |
| G3-G2 | forced | -4.1 [-6.2, -2.0] |
| G3-G2 | auroc | -1.2 [-2.7, +0.3] |
| G3-G2 | call_acc | +18.3 [+14.3, +22.4] |
| G3-G2 | nocall_acc | -15.0 [-18.2, -11.7] |
| P2-G0 | joint | +3.2 [+1.7, +4.7] |
| P2-G0 | forced | +0.1 [-1.4, +1.8] |
| P2-G0 | auroc | +0.1 [-0.8, +1.1] |
| P2-G0 | call_acc | -2.5 [-4.6, -0.4] |
| P2-G0 | nocall_acc | +8.8 [+6.6, +11.2] |
| G5+t-G2+t | joint | +1.3 [+0.2, +2.4] |
| G4+t-G1+t | joint | +0.7 [-0.1, +1.4] |
| G3+t-G0+t | joint | +2.8 [+1.4, +4.2] |
| G5s43_mr-G2_mr | joint | +1.2 [+0.2, +2.3] |
| A1-G1 | joint | -0.2 [-0.5, +0.1] |
| A1-G1 | forced | +0.1 [+0.0, +0.4] |
| A1-G1 | auroc | +0.0 [-0.0, +0.1] |
| A2-G2 | joint | -0.2 [-0.7, +0.3] |
| A2-G2 | forced | +0.3 [+0.0, +0.7] |
| A2-G2 | auroc | -0.2 [-0.3, -0.2] |
| G5-G2@oracle_rate | joint | +0.9 [+0.1, +1.7] |
| G5-G2@oracle_rate | call_acc | +1.6 [+0.4, +2.9] |
| G5-G2@oracle_rate | nocall_acc | +0.3 [-0.7, +1.2] |
| G4-G1@oracle_rate | joint | +0.5 [-0.3, +1.2] |
| G4-G1@oracle_rate | call_acc | +0.7 [-0.1, +1.6] |
| G4-G1@oracle_rate | nocall_acc | +0.3 [-0.9, +1.4] |
| G3-G0@oracle_rate | joint | +2.6 [+1.2, +3.9] |
| G3-G0@oracle_rate | call_acc | +4.6 [+2.5, +6.7] |
| G3-G0@oracle_rate | nocall_acc | +0.5 [-1.6, +2.6] |
| agreement_A1_G1 | prediction agreement | 99.3 % |
| agreement_A2_G2 | prediction agreement | 98.9 % |

## Table 7. Descriptive replication on spent and development sets (levels)

| Set | Arm | Joint | CALL acc. | NO_CALL acc. | Missed | False call | Forced | AUROC |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ACL-7 (spent) | G0 base | 70.8 | 85.0 | 56.6 | 5.0 | 42.6 | 88.6 | 85.1 |
| ACL-7 (spent) | G1 standard SFT | 81.8 | 91.8 | 71.9 | 2.5 | 27.7 | 92.8 | 94.9 |
| ACL-7 (spent) | G2 hard-negative SFT | 74.6 | 68.2 | 80.9 | 26.7 | 18.7 | 93.5 | 87.9 |
| ACL-7 (spent) | G3 base + GRPO | 76.4 | 85.3 | 67.5 | 5.4 | 32.2 | 89.7 | 87.5 |
| ACL-7 (spent) | G4 SFT + GRPO | 82.8 | 91.3 | 74.4 | 3.3 | 25.2 | 93.1 | 95.1 |
| ACL-7 (spent) | G5 HN-SFT + GRPO (R1) | 77.3 | 80.3 | 74.3 | 14.4 | 25.5 | 94.1 | 87.8 |
| ACL-7 (spent) | G5-R0 HN-SFT + GRPO (R0) | 77.1 | 77.7 | 76.6 | 17.3 | 23.1 | 94.2 | 88.0 |
| ACL-7 (spent) | G5 seed 43 | 77.4 | 81.2 | 73.7 | 13.3 | 25.8 | 93.8 | 87.9 |
| API-Bank (spent; evaluated twice in D-110) | G0 base | 57.1 | 77.1 | 37.2 | 9.0 | 57.3 | 81.5 | 79.5 |
| API-Bank (spent; evaluated twice in D-110) | G1 standard SFT | 77.1 | 77.4 | 76.8 | 15.5 | 20.9 | 88.7 | 90.7 |
| API-Bank (spent; evaluated twice in D-110) | G2 hard-negative SFT | 69.9 | 47.9 | 91.9 | 47.7 | 7.6 | 80.0 | 83.4 |
| API-Bank (spent; evaluated twice in D-110) | G3 base + GRPO | 67.0 | 73.2 | 60.8 | 16.0 | 36.7 | 81.0 | 81.8 |
| API-Bank (spent; evaluated twice in D-110) | G4 SFT + GRPO | 80.1 | 76.8 | 83.3 | 17.2 | 14.7 | 89.0 | 91.5 |
| API-Bank (spent; evaluated twice in D-110) | G5 HN-SFT + GRPO (R1) | 71.6 | 61.2 | 82.0 | 30.8 | 16.0 | 81.1 | 84.5 |
| API-Bank (spent; evaluated twice in D-110) | G5-R0 HN-SFT + GRPO (R0) | 72.0 | 58.1 | 85.8 | 35.0 | 12.9 | 81.2 | 84.4 |
| API-Bank (spent; evaluated twice in D-110) | G5 seed 43 | 71.9 | 61.9 | 82.0 | 29.9 | 16.2 | 80.8 | 84.3 |
| ACL-1 dev | G0 base | 49.8 | 68.3 | 31.2 | 4.6 | 65.8 | 70.8 | 70.0 |
| ACL-1 dev | G1 standard SFT | 63.5 | 79.6 | 47.5 | 6.2 | 52.5 | 82.9 | 75.0 |
| ACL-1 dev | G2 hard-negative SFT | 77.3 | 82.5 | 72.1 | 10.8 | 27.5 | 90.4 | 88.6 |
| ACL-1 dev | G3 base + GRPO | 56.2 | 73.8 | 38.8 | 4.2 | 60.0 | 76.7 | 74.3 |
| ACL-1 dev | G4 SFT + GRPO | 65.0 | 80.0 | 50.0 | 6.7 | 50.0 | 83.3 | 76.7 |
| ACL-1 dev | G5 HN-SFT + GRPO (R1) | 75.8 | 86.7 | 65.0 | 5.4 | 35.0 | 90.4 | 89.0 |
| ACL-1 dev | G5-R0 HN-SFT + GRPO (R0) | 76.7 | 86.7 | 66.7 | 5.4 | 33.3 | 90.4 | 89.0 |
| ACL-1 dev | G5 seed 43 | 75.2 | 86.2 | 64.2 | 5.4 | 35.8 | 90.0 | 88.5 |

## Table 8. GRPO training: reward diagnostics and measured cost (seed 42 unless noted)

| Run | Reward | Steps | Rollouts | Generated tokens | Processed tokens | Train wall (min) | Peak VRAM (GB) | Zero-var. groups, first / last 10 steps | Counterfactual zero-var. R0 / R1, last 10 | KL/token, last 10 | Invalid, first / last 10 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|
| pilot_r1 | R1 | 30 / 30 | 1,920 | 7,539 | 1,393,267 | 13.4 | 9.26 | 0.68 / 0.62 | 0.62 / 0.62 | 0.0011 | 0.028 / 0.019 |
| g5_s42 | R1 | 100 / 100 | 6,400 | 25,658 | 4,595,266 | 43.8 | 9.46 | 0.68 / 0.76 | 0.78 / 0.76 | 0.0293 | 0.027 / 0.016 |
| g4_s42 | R1 | 100 / 100 | 6,400 | 26,340 | 4,595,948 | 43.9 | 9.46 | 0.60 / 0.64 | 0.70 / 0.64 | 0.0187 | 0.041 / 0.037 |
| g3_s42 | R1 | 100 / 100 | 6,400 | 29,532 | 4,599,140 | 44.4 | 9.46 | 0.49 / 0.68 | 0.75 / 0.68 | 0.0278 | 0.097 / 0.030 |
| g5r0_s42 | R0 | 100 / 100 | 6,400 | 25,378 | 4,594,986 | 43.8 | 9.46 | 0.69 / 0.72 | 0.72 / 0.71 | 0.0389 | 0.030 / 0.014 |
| g5_s43 | R1 | 100 / 100 | 6,400 | 25,093 | 4,683,669 | 44.6 | 9.32 | 0.74 / 0.85 | 0.85 / 0.85 | 0.0069 | 0.016 / 0.011 |
