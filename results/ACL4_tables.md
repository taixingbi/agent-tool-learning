## Primary contrasts (registered, Holm over P1–P6)

| ID | Contrast | Diff (pp) [95 % CI, request bootstrap] | Family-cluster CI | p | p (Holm) | Requests | Class |
|---|---|---|---|---|---|---|---|
| P1 | granite M3 − M0, joint, all | +5.2 [+3.3, +7.2] | [+2.5, +7.4] (185 clusters) | 0.0 | 0.0 | 576 | supported |
| P2 | granite M3 − M0, forced, tool | +6.5 [+4.5, +8.4] | [+4.2, +8.7] (35 clusters) | 0.0 | 0.0 | 426 | supported |
| P3 | granite M3 − M1, joint, all | +6.2 [+3.7, +8.6] | [+1.7, +9.4] (185 clusters) | 0.0 | 0.0 | 576 | supported |
| P4 | granite M3 − M0, forced, unseen_family | +3.5 [-0.0, +7.1] | [+0.8, +6.0] (10 clusters) | 0.063 | 0.063 | 126 | inconclusive |
| P5 | qwen M3 − M0, forced, unseen_family | +10.8 [+7.3, +14.4] | [+7.9, +13.5] (10 clusters) | 0.0 | 0.0 | 126 | supported |
| P6 | granite M4 − M3, forced, tool | +2.9 [+1.5, +4.4] | [+1.4, +4.3] (35 clusters) | 0.0 | 0.0 | 426 | supported, below the +3 pp minimum meaningful effect |

## Levels by arm (all 2,880 items unless stated; %)

| Arm | joint | call_decision_acc | balanced_acc | correct_tool | forced | call_precision | tool_call_precision | call_recall | false_call_rate | missed_call_rate | invalid_rate | call_propensity | call_auroc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| granite:M0 | 57.3 | 71.0 | 53.9 | 72.2 | 76.2 | 75.7 | 60.9 | 89.7 | 81.9 | 6.5 | 3.6 | 87.6 | 0.564 |
| granite:M1 | 56.4 | 69.7 | 55.5 | 67.1 | 76.2 | 76.5 | 60.4 | 85.1 | 74.1 | 14.9 | 0.0 | 82.2 | 0.564 |
| granite:M2 | 54.8 | 66.6 | 55.1 | 64.7 | 74.1 | 76.5 | 62.6 | 79.2 | 68.9 | 16.8 | 4.2 | 76.5 | 0.544 |
| granite:M3 | 62.5 | 71.7 | 52.8 | 80.2 | 82.7 | 75.2 | 65.3 | 92.3 | 86.7 | 7.1 | 0.7 | 90.8 | 0.543 |
| granite:M4 | 71.0 | 80.0 | 66.5 | 82.8 | 85.6 | 81.3 | 71.2 | 94.6 | 61.6 | 4.5 | 0.9 | 86.0 | 0.810 |
| qwen:M0 | 51.0 | 71.5 | 51.5 | 66.6 | 68.9 | 74.6 | 53.4 | 93.2 | 90.1 | 3.8 | 3.1 | 92.4 | 0.510 |
| qwen:M1 | 41.5 | 54.7 | 50.5 | 41.4 | 68.9 | 74.3 | 51.9 | 59.2 | 58.1 | 40.8 | 0.0 | 58.9 | 0.510 |
| qwen:M3 | 62.1 | 73.1 | 53.3 | 80.0 | 82.1 | 75.3 | 63.8 | 94.5 | 87.9 | 5.0 | 0.6 | 92.8 | 0.554 |
| qwen:M4 | 70.6 | 80.3 | 69.7 | 78.8 | 83.4 | 83.3 | 71.5 | 91.9 | 52.4 | 7.7 | 0.4 | 81.6 | 0.827 |

## By track (%)

| Arm | Track | Requests | joint | correct_tool | forced | missed_call | false_call | call_propensity | AUROC |
|---|---|---|---|---|---|---|---|---|---|
| granite:M0 | seen_tool | 150 | 76.1 | 76.1 | 80.7 | 7.7 | – | 88.4 | – |
| granite:M0 | unseen_tool | 150 | 73.3 | 73.3 | 76.3 | 4.8 | – | 91.3 | – |
| granite:M0 | unseen_family | 126 | 66.2 | 66.2 | 71.0 | 7.0 | – | 89.2 | – |
| granite:M0 | nocall | 150 | 15.1 | – | – | – | 81.9 | 81.9 | – |
| granite:M1 | seen_tool | 150 | 70.8 | 70.8 | 80.7 | 15.5 | – | 84.5 | – |
| granite:M1 | unseen_tool | 150 | 69.5 | 69.5 | 76.3 | 11.9 | – | 88.1 | – |
| granite:M1 | unseen_family | 126 | 59.8 | 59.8 | 71.0 | 17.9 | – | 82.1 | – |
| granite:M1 | nocall | 150 | 25.9 | – | – | – | 74.1 | 74.1 | – |
| granite:M2 | seen_tool | 150 | 67.5 | 67.5 | 77.1 | 17.7 | – | 78.3 | – |
| granite:M2 | unseen_tool | 150 | 66.4 | 66.4 | 74.8 | 14.1 | – | 81.6 | – |
| granite:M2 | unseen_family | 126 | 59.5 | 59.5 | 69.7 | 18.7 | – | 77.3 | – |
| granite:M2 | nocall | 150 | 26.7 | – | – | – | 68.9 | 68.9 | – |
| granite:M3 | seen_tool | 150 | 87.5 | 87.5 | 89.1 | 4.5 | – | 94.8 | – |
| granite:M3 | unseen_tool | 150 | 81.3 | 81.3 | 83.3 | 6.0 | – | 93.6 | – |
| granite:M3 | unseen_family | 126 | 70.3 | 70.3 | 74.4 | 11.6 | – | 87.8 | – |
| granite:M3 | nocall | 150 | 12.1 | – | – | – | 86.7 | 86.7 | – |
| granite:M4 | seen_tool | 150 | 91.2 | 91.2 | 92.1 | 2.4 | – | 97.1 | – |
| granite:M4 | unseen_tool | 150 | 82.5 | 82.5 | 85.7 | 5.1 | – | 94.0 | – |
| granite:M4 | unseen_family | 126 | 73.2 | 73.2 | 77.8 | 6.3 | – | 92.4 | – |
| granite:M4 | nocall | 150 | 37.6 | – | – | – | 61.6 | 61.6 | – |
| qwen:M0 | seen_tool | 150 | 69.2 | 69.2 | 73.1 | 6.1 | – | 89.6 | – |
| qwen:M0 | unseen_tool | 150 | 68.9 | 68.9 | 69.3 | 1.9 | – | 95.6 | – |
| qwen:M0 | unseen_family | 126 | 60.8 | 60.8 | 63.3 | 3.3 | – | 94.4 | – |
| qwen:M0 | nocall | 150 | 6.5 | – | – | – | 90.1 | 90.1 | – |
| qwen:M1 | seen_tool | 150 | 41.1 | 41.1 | 73.1 | 45.6 | – | 54.4 | – |
| qwen:M1 | unseen_tool | 150 | 44.8 | 44.8 | 69.3 | 37.9 | – | 62.1 | – |
| qwen:M1 | unseen_family | 126 | 37.6 | 37.6 | 63.3 | 38.6 | – | 61.4 | – |
| qwen:M1 | nocall | 150 | 41.9 | – | – | – | 58.1 | 58.1 | – |
| qwen:M3 | seen_tool | 150 | 84.1 | 84.1 | 85.9 | 4.7 | – | 95.1 | – |
| qwen:M3 | unseen_tool | 150 | 82.7 | 82.7 | 84.9 | 4.4 | – | 94.9 | – |
| qwen:M3 | unseen_family | 126 | 71.9 | 71.9 | 74.1 | 6.0 | – | 93.3 | – |
| qwen:M3 | nocall | 150 | 11.3 | – | – | – | 87.9 | 87.9 | – |
| qwen:M4 | seen_tool | 150 | 87.6 | 87.6 | 88.9 | 3.5 | – | 96.1 | – |
| qwen:M4 | unseen_tool | 150 | 78.9 | 78.9 | 85.3 | 9.1 | – | 90.3 | – |
| qwen:M4 | unseen_family | 126 | 68.2 | 68.2 | 74.6 | 11.1 | – | 88.7 | – |
| qwen:M4 | nocall | 150 | 47.2 | – | – | – | 52.4 | 52.4 | – |

## Selected secondary contrasts (95 % CI, request bootstrap; no multiplicity control)

| Contrast | Diff (pp) [95 % CI] | Family-cluster CI |
|---|---|---|
| granite M3-M0 joint all | +5.2 [+3.2, +7.1] | [+2.5, +7.5] |
| granite M3-M0 joint tool | +8.0 [+5.7, +10.4] | [+5.4, +10.4] |
| granite M3-M0 joint seen_tool | +11.3 [+7.6, +15.3] | [+7.4, +14.8] |
| granite M3-M0 joint unseen_tool | +8.0 [+4.3, +11.9] | [+4.3, +10.9] |
| granite M3-M0 joint unseen_family | +4.1 [-0.3, +8.6] | [+0.3, +7.5] |
| granite M3-M0 joint nocall | -2.9 [-6.0, +0.1] | [-6.0, +0.1] |
| granite M3-M0 correct_tool seen_tool | +11.3 [+7.6, +15.3] | [+7.3, +14.8] |
| granite M3-M0 correct_tool unseen_tool | +8.0 [+4.1, +11.9] | [+4.4, +10.8] |
| granite M3-M0 correct_tool unseen_family | +4.1 [-0.2, +8.6] | [+0.2, +7.4] |
| granite M3-M0 forced tool | +6.5 [+4.5, +8.5] | [+4.1, +8.7] |
| granite M3-M0 forced seen_tool | +8.4 [+5.2, +11.7] | [+4.8, +12.5] |
| granite M3-M0 forced unseen_tool | +7.1 [+3.3, +10.7] | [+3.1, +10.3] |
| granite M3-M0 forced unseen_family | +3.5 [+0.0, +7.1] | [+0.8, +6.0] |
| granite M4-M0 joint all | +13.7 [+11.4, +16.1] | [+11.2, +16.5] |
| granite M4-M0 joint tool | +10.6 [+8.3, +12.9] | [+7.7, +13.6] |
| granite M4-M0 joint seen_tool | +15.1 [+11.1, +19.3] | [+9.9, +20.5] |
| granite M4-M0 joint unseen_tool | +9.2 [+5.3, +13.2] | [+5.0, +12.6] |
| granite M4-M0 joint unseen_family | +7.0 [+3.2, +10.9] | [+3.8, +9.5] |
| granite M4-M0 joint nocall | +22.5 [+16.9, +28.4] | [+16.9, +28.1] |
| granite M4-M0 correct_tool seen_tool | +15.1 [+11.1, +19.3] | [+9.8, +20.4] |
| granite M4-M0 correct_tool unseen_tool | +9.2 [+5.2, +13.2] | [+5.0, +12.5] |
| granite M4-M0 correct_tool unseen_family | +7.0 [+3.2, +11.1] | [+3.7, +9.4] |
| granite M4-M0 forced tool | +9.4 [+7.4, +11.5] | [+6.7, +12.2] |
| granite M4-M0 forced seen_tool | +11.5 [+8.0, +15.2] | [+6.9, +16.9] |
| granite M4-M0 forced unseen_tool | +9.5 [+6.0, +13.1] | [+5.8, +12.3] |
| granite M4-M0 forced unseen_family | +6.8 [+3.3, +10.5] | [+3.6, +9.4] |
| granite M4-M3 joint all | +8.5 [+6.7, +10.6] | [+6.2, +11.8] |
| granite M4-M3 joint tool | +2.6 [+0.9, +4.3] | [+0.7, +4.4] |
| granite M4-M3 joint seen_tool | +3.7 [+1.5, +6.3] | [+0.8, +6.6] |
| granite M4-M3 joint unseen_tool | +1.2 [-1.6, +4.0] | [-1.2, +4.0] |
| granite M4-M3 joint unseen_family | +2.9 [-0.5, +6.3] | [-0.8, +6.4] |
| granite M4-M3 joint nocall | +25.5 [+20.5, +30.7] | [+20.5, +30.7] |
| granite M4-M3 correct_tool seen_tool | +3.7 [+1.5, +6.3] | [+0.8, +6.5] |
| granite M4-M3 correct_tool unseen_tool | +1.2 [-1.6, +4.0] | [-1.2, +4.0] |
| granite M4-M3 correct_tool unseen_family | +2.9 [-0.6, +6.2] | [-0.8, +6.3] |
| granite M4-M3 forced tool | +2.9 [+1.5, +4.5] | [+1.4, +4.3] |
| granite M4-M3 forced seen_tool | +3.1 [+0.9, +5.5] | [+0.8, +5.1] |
| granite M4-M3 forced unseen_tool | +2.4 [-0.1, +4.9] | [+0.6, +4.3] |
| granite M4-M3 forced unseen_family | +3.3 [+0.3, +6.5] | [+0.4, +6.2] |
| granite M1-M0 joint all | -1.0 [-2.3, +0.3] | [-2.8, +1.4] |
| granite M1-M0 joint tool | -5.1 [-6.4, -3.9] | [-7.0, -3.5] |
| granite M1-M0 joint seen_tool | -5.3 [-7.5, -3.3] | [-7.6, -3.4] |
| granite M1-M0 joint unseen_tool | -3.9 [-5.9, -2.1] | [-5.9, -2.2] |
| granite M1-M0 joint unseen_family | -6.3 [-9.1, -3.8] | [-10.9, -2.2] |
| granite M1-M0 joint nocall | +10.8 [+8.0, +13.9] | [+8.0, +13.9] |
| granite M1-M0 correct_tool seen_tool | -5.3 [-7.5, -3.3] | [-7.5, -3.4] |
| granite M1-M0 correct_tool unseen_tool | -3.9 [-5.9, -2.0] | [-5.9, -2.2] |
| granite M1-M0 correct_tool unseen_family | -6.3 [-9.1, -3.8] | [-10.8, -2.2] |
| granite M1-M0 forced tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| granite M1-M0 forced seen_tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| granite M1-M0 forced unseen_tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| granite M1-M0 forced unseen_family | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| granite M2-M0 joint all | -2.5 [-4.1, -0.8] | [-4.7, +0.4] |
| granite M2-M0 joint tool | -7.5 [-9.2, -5.8] | [-9.6, -5.4] |
| granite M2-M0 joint seen_tool | -8.7 [-11.2, -6.1] | [-11.7, -5.3] |
| granite M2-M0 joint unseen_tool | -6.9 [-10.1, -3.9] | [-10.1, -3.8] |
| granite M2-M0 joint unseen_family | -6.7 [-10.0, -3.6] | [-11.9, -2.0] |
| granite M2-M0 joint nocall | +11.6 [+8.4, +15.1] | [+8.4, +15.1] |
| granite M2-M0 correct_tool seen_tool | -8.7 [-11.3, -6.1] | [-11.7, -5.3] |
| granite M2-M0 correct_tool unseen_tool | -6.9 [-10.0, -4.0] | [-10.1, -3.8] |
| granite M2-M0 correct_tool unseen_family | -6.7 [-9.8, -3.5] | [-11.9, -1.9] |
| granite M2-M0 forced tool | -2.2 [-3.4, -0.9] | [-3.3, -1.0] |
| granite M2-M0 forced seen_tool | -3.6 [-5.7, -1.6] | [-5.2, -2.0] |
| granite M2-M0 forced unseen_tool | -1.5 [-3.9, +0.9] | [-3.8, +1.1] |
| granite M2-M0 forced unseen_family | -1.3 [-3.3, +0.8] | [-3.2, +0.8] |
| granite M3-M1 joint all | +6.2 [+3.7, +8.7] | [+1.7, +9.4] |
| granite M3-M1 joint tool | +13.2 [+10.5, +15.9] | [+9.8, +16.0] |
| granite M3-M1 joint seen_tool | +16.7 [+12.4, +21.2] | [+12.3, +20.4] |
| granite M3-M1 joint unseen_tool | +11.9 [+7.5, +16.4] | [+8.5, +14.5] |
| granite M3-M1 joint unseen_family | +10.5 [+4.9, +16.0] | [+3.4, +17.0] |
| granite M3-M1 joint nocall | -13.7 [-18.0, -9.5] | [-18.1, -9.5] |
| granite M3-M1 correct_tool seen_tool | +16.7 [+12.4, +21.3] | [+12.3, +20.4] |
| granite M3-M1 correct_tool unseen_tool | +11.9 [+7.6, +16.4] | [+8.5, +14.5] |
| granite M3-M1 correct_tool unseen_family | +10.5 [+5.1, +16.2] | [+3.3, +17.3] |
| granite M3-M1 forced tool | +6.5 [+4.4, +8.5] | [+4.1, +8.7] |
| granite M3-M1 forced seen_tool | +8.4 [+5.2, +11.7] | [+4.7, +12.5] |
| granite M3-M1 forced unseen_tool | +7.1 [+3.5, +10.7] | [+3.1, +10.3] |
| granite M3-M1 forced unseen_family | +3.5 [+0.0, +7.1] | [+0.8, +6.0] |
| granite M4-M1 joint all | +14.7 [+12.2, +17.2] | [+11.7, +17.5] |
| granite M4-M1 joint tool | +15.7 [+13.1, +18.4] | [+12.4, +18.8] |
| granite M4-M1 joint seen_tool | +20.4 [+15.9, +25.2] | [+14.7, +25.8] |
| granite M4-M1 joint unseen_tool | +13.1 [+8.7, +17.6] | [+8.8, +16.7] |
| granite M4-M1 joint unseen_family | +13.3 [+8.7, +18.2] | [+8.3, +17.7] |
| granite M4-M1 joint nocall | +11.7 [+5.6, +17.6] | [+5.9, +17.6] |
| granite M4-M1 correct_tool seen_tool | +20.4 [+15.9, +25.2] | [+14.7, +25.7] |
| granite M4-M1 correct_tool unseen_tool | +13.1 [+8.8, +17.6] | [+8.7, +16.7] |
| granite M4-M1 correct_tool unseen_family | +13.3 [+8.7, +18.1] | [+8.2, +17.6] |
| granite M4-M1 forced tool | +9.4 [+7.4, +11.6] | [+6.7, +12.2] |
| granite M4-M1 forced seen_tool | +11.5 [+7.9, +15.3] | [+7.0, +16.7] |
| granite M4-M1 forced unseen_tool | +9.5 [+6.0, +12.9] | [+5.8, +12.4] |
| granite M4-M1 forced unseen_family | +6.8 [+3.3, +10.5] | [+3.6, +9.5] |
| qwen M3-M0 joint all | +11.2 [+9.4, +12.9] | [+9.0, +12.9] |
| qwen M3-M0 joint tool | +13.4 [+11.3, +15.5] | [+11.2, +15.2] |
| qwen M3-M0 joint seen_tool | +14.9 [+11.3, +18.5] | [+11.8, +17.7] |
| qwen M3-M0 joint unseen_tool | +13.7 [+10.3, +17.5] | [+9.8, +17.2] |
| qwen M3-M0 joint unseen_family | +11.1 [+7.5, +14.9] | [+7.2, +14.7] |
| qwen M3-M0 joint nocall | +4.8 [+2.3, +7.6] | [+2.3, +7.6] |
| qwen M3-M0 correct_tool seen_tool | +14.9 [+11.5, +18.7] | [+11.7, +17.7] |
| qwen M3-M0 correct_tool unseen_tool | +13.7 [+10.3, +17.3] | [+9.8, +17.2] |
| qwen M3-M0 correct_tool unseen_family | +11.1 [+7.5, +14.9] | [+7.3, +14.7] |
| qwen M3-M0 forced tool | +13.2 [+11.2, +15.3] | [+11.4, +15.0] |
| qwen M3-M0 forced seen_tool | +12.8 [+9.3, +16.4] | [+10.4, +15.7] |
| qwen M3-M0 forced unseen_tool | +15.6 [+12.1, +19.2] | [+11.8, +18.9] |
| qwen M3-M0 forced unseen_family | +10.8 [+7.3, +14.4] | [+7.8, +13.6] |
| qwen M4-M0 joint all | +19.6 [+17.0, +22.2] | [+16.8, +23.4] |
| qwen M4-M0 joint tool | +12.2 [+9.5, +14.8] | [+9.3, +14.6] |
| qwen M4-M0 joint seen_tool | +18.4 [+14.8, +22.3] | [+15.6, +20.8] |
| qwen M4-M0 joint unseen_tool | +10.0 [+5.2, +14.7] | [+4.6, +14.2] |
| qwen M4-M0 joint unseen_family | +7.5 [+2.7, +12.2] | [+1.0, +12.4] |
| qwen M4-M0 joint nocall | +40.7 [+35.3, +46.1] | [+35.2, +46.1] |
| qwen M4-M0 correct_tool seen_tool | +18.4 [+14.8, +22.1] | [+15.6, +20.7] |
| qwen M4-M0 correct_tool unseen_tool | +10.0 [+5.2, +14.8] | [+4.6, +14.3] |
| qwen M4-M0 correct_tool unseen_family | +7.5 [+2.5, +12.4] | [+1.2, +12.4] |
| qwen M4-M0 forced tool | +14.6 [+12.4, +16.8] | [+12.7, +16.3] |
| qwen M4-M0 forced seen_tool | +15.9 [+12.3, +19.6] | [+13.1, +18.5] |
| qwen M4-M0 forced unseen_tool | +16.0 [+12.1, +20.0] | [+12.9, +18.6] |
| qwen M4-M0 forced unseen_family | +11.3 [+8.1, +14.8] | [+7.9, +13.9] |
| qwen M4-M3 joint all | +8.5 [+6.1, +10.8] | [+5.3, +13.2] |
| qwen M4-M3 joint tool | -1.2 [-3.1, +0.8] | [-3.2, +0.8] |
| qwen M4-M3 joint seen_tool | +3.5 [+1.2, +5.9] | [+1.7, +5.1] |
| qwen M4-M3 joint unseen_tool | -3.7 [-7.6, +0.1] | [-7.6, +0.1] |
| qwen M4-M3 joint unseen_family | -3.6 [-7.3, -0.3] | [-7.3, -0.8] |
| qwen M4-M3 joint nocall | +35.9 [+30.8, +41.1] | [+30.8, +40.9] |
| qwen M4-M3 correct_tool seen_tool | +3.5 [+1.2, +6.0] | [+1.8, +5.2] |
| qwen M4-M3 correct_tool unseen_tool | -3.7 [-7.6, +0.1] | [-7.5, +0.1] |
| qwen M4-M3 correct_tool unseen_family | -3.6 [-7.3, -0.2] | [-7.3, -0.8] |
| qwen M4-M3 forced tool | +1.4 [+0.1, +2.7] | [+0.3, +2.3] |
| qwen M4-M3 forced seen_tool | +3.1 [+0.7, +5.6] | [+0.4, +5.6] |
| qwen M4-M3 forced unseen_tool | +0.4 [-1.9, +2.7] | [-1.2, +2.3] |
| qwen M4-M3 forced unseen_family | +0.5 [-1.8, +2.7] | [-1.3, +2.2] |
| qwen M1-M0 joint all | -9.5 [-12.7, -6.2] | [-15.5, -1.4] |
| qwen M1-M0 joint tool | -25.3 [-28.1, -22.5] | [-30.6, -20.4] |
| qwen M1-M0 joint seen_tool | -28.1 [-33.2, -23.1] | [-36.4, -20.0] |
| qwen M1-M0 joint unseen_tool | -24.1 [-28.5, -20.0] | [-31.0, -18.9] |
| qwen M1-M0 joint unseen_family | -23.2 [-28.2, -18.2] | [-31.3, -15.1] |
| qwen M1-M0 joint nocall | +35.3 [+30.7, +40.1] | [+30.7, +40.1] |
| qwen M1-M0 correct_tool seen_tool | -28.1 [-33.3, -23.2] | [-36.4, -19.8] |
| qwen M1-M0 correct_tool unseen_tool | -24.1 [-28.5, -20.0] | [-31.0, -18.9] |
| qwen M1-M0 correct_tool unseen_family | -23.2 [-28.2, -18.2] | [-31.3, -15.2] |
| qwen M1-M0 forced tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| qwen M1-M0 forced seen_tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| qwen M1-M0 forced unseen_tool | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| qwen M1-M0 forced unseen_family | +0.0 [+0.0, +0.0] | [+0.0, +0.0] |
| qwen M3-M1 joint all | +20.6 [+17.0, +24.3] | [+11.5, +27.4] |
| qwen M3-M1 joint tool | +38.6 [+35.4, +41.9] | [+33.7, +44.0] |
| qwen M3-M1 joint seen_tool | +43.1 [+37.3, +49.2] | [+32.7, +52.8] |
| qwen M3-M1 joint unseen_tool | +37.9 [+32.9, +43.1] | [+34.0, +42.6] |
| qwen M3-M1 joint unseen_family | +34.3 [+28.6, +40.2] | [+28.2, +39.7] |
| qwen M3-M1 joint nocall | -30.5 [-35.6, -25.6] | [-35.6, -25.6] |
| qwen M3-M1 correct_tool seen_tool | +43.1 [+37.1, +48.9] | [+32.5, +52.8] |
| qwen M3-M1 correct_tool unseen_tool | +37.9 [+32.9, +43.2] | [+33.9, +42.7] |
| qwen M3-M1 correct_tool unseen_family | +34.3 [+28.7, +40.2] | [+28.4, +39.8] |
| qwen M3-M1 forced tool | +13.2 [+11.1, +15.3] | [+11.4, +15.0] |
| qwen M3-M1 forced seen_tool | +12.8 [+9.2, +16.4] | [+10.4, +15.7] |
| qwen M3-M1 forced unseen_tool | +15.6 [+12.1, +19.2] | [+11.8, +19.0] |
| qwen M3-M1 forced unseen_family | +10.8 [+7.3, +14.4] | [+7.9, +13.5] |
| qwen M4-M1 joint all | +29.1 [+25.8, +32.4] | [+23.1, +34.5] |
| qwen M4-M1 joint tool | +37.5 [+33.9, +40.9] | [+32.4, +43.4] |
| qwen M4-M1 joint seen_tool | +46.5 [+40.7, +52.3] | [+36.4, +56.3] |
| qwen M4-M1 joint unseen_tool | +34.1 [+28.0, +40.1] | [+29.1, +40.5] |
| qwen M4-M1 joint unseen_family | +30.6 [+24.9, +36.5] | [+24.8, +35.6] |
| qwen M4-M1 joint nocall | +5.3 [-1.5, +12.4] | [-1.6, +12.3] |
| qwen M4-M1 correct_tool seen_tool | +46.5 [+40.7, +52.4] | [+36.4, +56.2] |
| qwen M4-M1 correct_tool unseen_tool | +34.1 [+28.1, +40.3] | [+29.2, +40.5] |
| qwen M4-M1 correct_tool unseen_family | +30.6 [+24.9, +36.5] | [+24.7, +35.6] |
| qwen M4-M1 forced tool | +14.6 [+12.4, +16.7] | [+12.6, +16.3] |
| qwen M4-M1 forced seen_tool | +15.9 [+12.3, +19.7] | [+13.0, +18.5] |
| qwen M4-M1 forced unseen_tool | +16.0 [+12.3, +19.9] | [+12.9, +18.6] |
| qwen M4-M1 forced unseen_family | +11.3 [+7.9, +14.8] | [+8.0, +13.9] |

## Matched call rate (descriptive; joint accuracy, all items)

| Arm @ rate | Target call rate | Joint | Reference arm joint |
|---|---|---|---|
| granite:M0@M3_rate | 90.8 | 57.8 | 62.5 |
| granite:M0@M4_rate | 86.0 | 57.1 | 71.0 |
| granite:M3@M0_rate | 87.6 | 62.0 | 57.3 |
| qwen:M0@M3_rate | 92.8 | 50.8 | 62.1 |
| qwen:M0@M4_rate | 81.6 | 47.7 | 70.6 |
| qwen:M3@M0_rate | 92.4 | 62.1 | 51.0 |

## Family-level forced-choice consistency (held-out families)

- **granite:M3-M0|forced:** 7 of 8 eligible families positive. f1: -1.3 (n=15), f5: +1.7 (n=12), f9: +9.3 (n=15), f14: +9.3 (n=15), f17: -5.7 (n=7), f20: +2.7 (n=15), f21: +2.7 (n=15), f23: +2.7 (n=15), f29: +5.3 (n=15), f33: +0.0 (n=2)
- **granite:M4-M0|forced:** 8 of 8 eligible families positive. f1: +6.7 (n=15), f5: +5.0 (n=12), f9: +9.3 (n=15), f14: +6.7 (n=15), f17: -8.6 (n=7), f20: +13.3 (n=15), f21: +2.7 (n=15), f23: +6.7 (n=15), f29: +12.0 (n=15), f33: +0.0 (n=2)
- **qwen:M3-M0|forced:** 8 of 8 eligible families positive. f1: +17.3 (n=15), f5: +5.0 (n=12), f9: +16.0 (n=15), f14: +6.7 (n=15), f17: +5.7 (n=7), f20: +12.0 (n=15), f21: +9.3 (n=15), f23: +8.0 (n=15), f29: +14.7 (n=15), f33: +0.0 (n=2)
- **qwen:M4-M0|forced:** 8 of 8 eligible families positive. f1: +16.0 (n=15), f5: +3.3 (n=12), f9: +17.3 (n=15), f14: +12.0 (n=15), f17: +0.0 (n=7), f20: +12.0 (n=15), f21: +8.0 (n=15), f23: +12.0 (n=15), f29: +14.7 (n=15), f33: +0.0 (n=2)

## M1 thresholds

- granite:M1: tau (S1, fitted on M0 dev) = 2.074421847373471
- qwen:M1: tau (S1, fitted on M0 dev) = 7.387394649592379

# Exploratory / descriptive (acl4_secondary.py)

## Hard-negative trade-off and SFT effects by track (paired, request bootstrap; family-cluster CI)

| Contrast | Metric | Track | Diff (pp) [95 % CI] | Family-cluster CI |
|---|---|---|---|---|
| granite:M4-M3 | missed_call | seen_tool | -2.1 [-3.9, -0.5] | [-4.4, -0.5] |
| granite:M4-M3 | forced | seen_tool | +3.1 [+0.9, +5.5] | [+0.7, +5.2] |
| granite:M4-M3 | correct_tool | seen_tool | +3.7 [+1.3, +6.3] | [+0.8, +6.6] |
| granite:M4-M3 | called | seen_tool | +2.3 [+0.5, +4.3] | [+0.4, +4.5] |
| granite:M4-M3 | joint | seen_tool | +3.7 [+1.5, +6.3] | [+0.8, +6.6] |
| granite:M4-M3 | missed_call | unseen_tool | -0.9 [-3.3, +1.3] | [-4.1, +1.7] |
| granite:M4-M3 | forced | unseen_tool | +2.4 [-0.1, +4.9] | [+0.7, +4.3] |
| granite:M4-M3 | correct_tool | unseen_tool | +1.2 [-1.6, +4.0] | [-1.2, +4.0] |
| granite:M4-M3 | called | unseen_tool | +0.4 [-2.0, +2.8] | [-2.4, +4.1] |
| granite:M4-M3 | joint | unseen_tool | +1.2 [-1.6, +4.0] | [-1.3, +3.9] |
| granite:M4-M3 | missed_call | unseen_family | -5.2 [-9.1, -1.6] | [-9.3, -0.5] |
| granite:M4-M3 | forced | unseen_family | +3.3 [+0.5, +6.5] | [+0.4, +6.2] |
| granite:M4-M3 | correct_tool | unseen_family | +2.9 [-0.5, +6.3] | [-0.8, +6.3] |
| granite:M4-M3 | called | unseen_family | +4.6 [+0.9, +8.2] | [-0.3, +8.8] |
| granite:M4-M3 | joint | unseen_family | +2.9 [-0.5, +6.3] | [-0.9, +6.4] |
| granite:M4-M3 | called | nocall | -25.1 [-30.1, -20.0] | [-30.1, -20.1] |
| granite:M4-M3 | joint | nocall | +25.5 [+20.5, +30.5] | [+20.4, +30.5] |
| granite:M4s43-M3s43 | missed_call | seen_tool | -2.1 [-4.0, -0.5] | [-4.4, -0.2] |
| granite:M4s43-M3s43 | forced | seen_tool | +2.4 [+0.4, +4.5] | [+0.1, +4.7] |
| granite:M4s43-M3s43 | correct_tool | seen_tool | +2.7 [+0.3, +5.2] | [+0.2, +5.2] |
| granite:M4s43-M3s43 | called | seen_tool | +2.0 [+0.3, +3.9] | [+0.0, +4.1] |
| granite:M4s43-M3s43 | joint | seen_tool | +2.7 [+0.3, +5.2] | [+0.2, +5.2] |
| granite:M4s43-M3s43 | missed_call | unseen_tool | +1.1 [-1.3, +3.5] | [-2.0, +3.8] |
| granite:M4s43-M3s43 | forced | unseen_tool | +3.2 [+1.1, +5.3] | [+1.1, +5.7] |
| granite:M4s43-M3s43 | correct_tool | unseen_tool | +1.1 [-1.3, +3.3] | [-1.0, +3.4] |
| granite:M4s43-M3s43 | called | unseen_tool | -1.3 [-3.9, +1.1] | [-4.2, +1.9] |
| granite:M4s43-M3s43 | joint | unseen_tool | +1.1 [-1.3, +3.3] | [-1.0, +3.4] |
| granite:M4s43-M3s43 | missed_call | unseen_family | +0.6 [-2.1, +3.6] | [-3.5, +7.1] |
| granite:M4s43-M3s43 | forced | unseen_family | -0.9 [-4.1, +2.2] | [-4.0, +2.1] |
| granite:M4s43-M3s43 | correct_tool | unseen_family | -3.2 [-6.8, +0.2] | [-7.4, +0.9] |
| granite:M4s43-M3s43 | called | unseen_family | -1.3 [-4.3, +1.4] | [-7.5, +2.8] |
| granite:M4s43-M3s43 | joint | unseen_family | -3.2 [-6.7, +0.3] | [-7.3, +0.8] |
| granite:M4s43-M3s43 | called | nocall | -27.2 [-32.4, -22.1] | [-32.5, -22.3] |
| granite:M4s43-M3s43 | joint | nocall | +27.2 [+22.1, +32.4] | [+22.3, +32.4] |
| granite:M3-M0 | missed_call | seen_tool | -3.2 [-6.4, -0.1] | [-5.4, +0.1] |
| granite:M3-M0 | forced | seen_tool | +8.4 [+5.2, +11.7] | [+4.7, +12.4] |
| granite:M3-M0 | correct_tool | seen_tool | +11.3 [+7.6, +15.5] | [+7.4, +14.8] |
| granite:M3-M0 | called | seen_tool | +6.4 [+3.1, +10.0] | [+2.9, +8.9] |
| granite:M3-M0 | joint | seen_tool | +11.3 [+7.6, +15.3] | [+7.3, +14.9] |
| granite:M3-M0 | missed_call | unseen_tool | +1.2 [-1.7, +4.1] | [-1.4, +4.1] |
| granite:M3-M0 | forced | unseen_tool | +7.1 [+3.3, +10.8] | [+3.1, +10.3] |
| granite:M3-M0 | correct_tool | unseen_tool | +8.0 [+4.1, +11.9] | [+4.3, +10.8] |
| granite:M3-M0 | called | unseen_tool | +2.3 [-0.8, +5.3] | [-1.5, +6.1] |
| granite:M3-M0 | joint | unseen_tool | +8.0 [+4.1, +11.9] | [+4.4, +10.8] |
| granite:M3-M0 | missed_call | unseen_family | +4.6 [+0.5, +8.9] | [-0.2, +8.8] |
| granite:M3-M0 | forced | unseen_family | +3.5 [+0.0, +7.1] | [+0.9, +6.0] |
| granite:M3-M0 | correct_tool | unseen_family | +4.1 [-0.3, +8.7] | [+0.2, +7.4] |
| granite:M3-M0 | called | unseen_family | -1.4 [-5.6, +2.9] | [-5.5, +2.6] |
| granite:M3-M0 | joint | unseen_family | +4.1 [-0.3, +8.6] | [+0.2, +7.3] |
| granite:M3-M0 | called | nocall | +4.8 [+1.2, +8.4] | [+1.3, +8.4] |
| granite:M3-M0 | joint | nocall | -2.9 [-6.1, +0.1] | [-6.0, +0.0] |
| granite:M4-M0 | missed_call | seen_tool | -5.3 [-8.3, -2.7] | [-6.9, -3.2] |
| granite:M4-M0 | forced | seen_tool | +11.5 [+8.0, +15.2] | [+6.9, +16.8] |
| granite:M4-M0 | correct_tool | seen_tool | +15.1 [+11.1, +19.2] | [+9.9, +20.3] |
| granite:M4-M0 | called | seen_tool | +8.7 [+5.5, +12.0] | [+5.2, +11.8] |
| granite:M4-M0 | joint | seen_tool | +15.1 [+11.2, +19.3] | [+9.8, +20.4] |
| granite:M4-M0 | missed_call | unseen_tool | +0.3 [-3.1, +3.6] | [-4.1, +4.6] |
| granite:M4-M0 | forced | unseen_tool | +9.5 [+6.0, +12.9] | [+5.9, +12.3] |
| granite:M4-M0 | correct_tool | unseen_tool | +9.2 [+5.2, +13.1] | [+5.0, +12.5] |
| granite:M4-M0 | called | unseen_tool | +2.7 [-0.8, +6.1] | [-2.3, +7.2] |
| granite:M4-M0 | joint | unseen_tool | +9.2 [+5.3, +13.1] | [+5.0, +12.7] |
| granite:M4-M0 | missed_call | unseen_family | -0.6 [-4.0, +2.7] | [-3.6, +2.5] |
| granite:M4-M0 | forced | unseen_family | +6.8 [+3.3, +10.5] | [+3.5, +9.5] |
| granite:M4-M0 | correct_tool | unseen_family | +7.0 [+3.2, +10.9] | [+3.7, +9.5] |
| granite:M4-M0 | called | unseen_family | +3.2 [-0.3, +6.8] | [-0.5, +5.8] |
| granite:M4-M0 | joint | unseen_family | +7.0 [+3.2, +10.9] | [+3.8, +9.5] |
| granite:M4-M0 | called | nocall | -20.3 [-26.3, -14.1] | [-26.3, -14.3] |
| granite:M4-M0 | joint | nocall | +22.5 [+16.8, +28.3] | [+16.9, +28.4] |
| qwen:M4-M3 | missed_call | seen_tool | -1.2 [-3.2, +0.5] | [-3.4, +0.6] |
| qwen:M4-M3 | forced | seen_tool | +3.1 [+0.7, +5.6] | [+0.4, +5.6] |
| qwen:M4-M3 | correct_tool | seen_tool | +3.5 [+1.2, +5.9] | [+1.7, +5.2] |
| qwen:M4-M3 | called | seen_tool | +1.1 [-0.8, +3.2] | [-0.7, +2.9] |
| qwen:M4-M3 | joint | seen_tool | +3.5 [+1.2, +5.9] | [+1.6, +5.2] |
| qwen:M4-M3 | missed_call | unseen_tool | +4.7 [+1.5, +8.1] | [+1.5, +7.7] |
| qwen:M4-M3 | forced | unseen_tool | +0.4 [-1.7, +2.7] | [-1.2, +2.4] |
| qwen:M4-M3 | correct_tool | unseen_tool | -3.7 [-7.7, +0.0] | [-7.5, +0.2] |
| qwen:M4-M3 | called | unseen_tool | -4.7 [-8.3, -1.3] | [-7.6, -1.5] |
| qwen:M4-M3 | joint | unseen_tool | -3.7 [-7.6, +0.0] | [-7.5, +0.2] |
| qwen:M4-M3 | missed_call | unseen_family | +5.1 [+1.8, +8.7] | [+1.1, +9.3] |
| qwen:M4-M3 | forced | unseen_family | +0.5 [-1.9, +2.9] | [-1.3, +2.2] |
| qwen:M4-M3 | correct_tool | unseen_family | -3.6 [-7.3, -0.3] | [-7.3, -0.8] |
| qwen:M4-M3 | called | unseen_family | -4.6 [-8.2, -1.1] | [-9.3, +0.2] |
| qwen:M4-M3 | joint | unseen_family | -3.6 [-7.3, -0.3] | [-7.4, -0.8] |
| qwen:M4-M3 | called | nocall | -35.5 [-40.7, -30.4] | [-40.7, -30.5] |
| qwen:M4-M3 | joint | nocall | +35.9 [+30.9, +40.9] | [+30.8, +40.9] |
| qwen:M4s43-M3s43 | missed_call | seen_tool | -4.1 [-6.7, -1.6] | [-7.2, -1.3] |
| qwen:M4s43-M3s43 | forced | seen_tool | +2.5 [+0.5, +4.7] | [+0.8, +4.4] |
| qwen:M4s43-M3s43 | correct_tool | seen_tool | +3.1 [+0.8, +5.5] | [+1.1, +5.2] |
| qwen:M4s43-M3s43 | called | seen_tool | +3.9 [+1.3, +6.5] | [+1.3, +6.6] |
| qwen:M4s43-M3s43 | joint | seen_tool | +3.1 [+0.8, +5.5] | [+1.1, +5.2] |
| qwen:M4s43-M3s43 | missed_call | unseen_tool | -0.4 [-3.7, +2.9] | [-4.8, +4.0] |
| qwen:M4s43-M3s43 | forced | unseen_tool | +1.9 [+0.1, +3.7] | [+0.1, +3.6] |
| qwen:M4s43-M3s43 | correct_tool | unseen_tool | -1.2 [-4.3, +1.7] | [-4.5, +1.5] |
| qwen:M4s43-M3s43 | called | unseen_tool | +0.5 [-2.9, +3.9] | [-4.0, +4.7] |
| qwen:M4s43-M3s43 | joint | unseen_tool | -1.2 [-4.3, +1.7] | [-4.5, +1.6] |
| qwen:M4s43-M3s43 | missed_call | unseen_family | -1.4 [-4.6, +1.9] | [-4.5, +1.9] |
| qwen:M4s43-M3s43 | forced | unseen_family | +2.9 [+0.6, +5.4] | [+1.2, +4.5] |
| qwen:M4s43-M3s43 | correct_tool | unseen_family | +0.6 [-2.7, +3.8] | [-2.6, +2.9] |
| qwen:M4s43-M3s43 | called | unseen_family | +1.8 [-1.6, +4.9] | [-1.5, +4.5] |
| qwen:M4s43-M3s43 | joint | unseen_family | +0.6 [-2.9, +3.8] | [-2.5, +2.8] |
| qwen:M4s43-M3s43 | called | nocall | -21.9 [-26.4, -17.5] | [-26.4, -17.5] |
| qwen:M4s43-M3s43 | joint | nocall | +22.1 [+17.9, +26.7] | [+17.9, +26.5] |
| qwen:M3-M0 | missed_call | seen_tool | -1.5 [-4.7, +1.7] | [-6.4, +4.0] |
| qwen:M3-M0 | forced | seen_tool | +12.8 [+9.2, +16.4] | [+10.3, +15.6] |
| qwen:M3-M0 | correct_tool | seen_tool | +14.9 [+11.3, +18.4] | [+11.8, +17.8] |
| qwen:M3-M0 | called | seen_tool | +5.5 [+2.1, +8.8] | [-0.6, +10.6] |
| qwen:M3-M0 | joint | seen_tool | +14.9 [+11.3, +18.5] | [+11.8, +17.8] |
| qwen:M3-M0 | missed_call | unseen_tool | +2.5 [+0.5, +4.5] | [+0.0, +5.2] |
| qwen:M3-M0 | forced | unseen_tool | +15.6 [+12.3, +19.2] | [+11.8, +19.0] |
| qwen:M3-M0 | correct_tool | unseen_tool | +13.7 [+10.3, +17.3] | [+9.8, +17.3] |
| qwen:M3-M0 | called | unseen_tool | -0.7 [-2.8, +1.5] | [-3.8, +2.3] |
| qwen:M3-M0 | joint | unseen_tool | +13.7 [+10.3, +17.3] | [+9.8, +17.3] |
| qwen:M3-M0 | missed_call | unseen_family | +2.7 [+0.2, +5.4] | [+0.8, +4.7] |
| qwen:M3-M0 | forced | unseen_family | +10.8 [+7.1, +14.3] | [+7.8, +13.6] |
| qwen:M3-M0 | correct_tool | unseen_family | +11.1 [+7.5, +14.9] | [+7.3, +14.7] |
| qwen:M3-M0 | called | unseen_family | -1.1 [-4.1, +1.9] | [-3.1, +1.1] |
| qwen:M3-M0 | joint | unseen_family | +11.1 [+7.5, +14.9] | [+7.2, +14.7] |
| qwen:M3-M0 | called | nocall | -2.3 [-5.6, +0.8] | [-5.5, +0.9] |
| qwen:M3-M0 | joint | nocall | +4.8 [+2.3, +7.5] | [+2.3, +7.6] |
| qwen:M4-M0 | missed_call | seen_tool | -2.7 [-5.9, +0.5] | [-7.5, +1.6] |
| qwen:M4-M0 | forced | seen_tool | +15.9 [+12.3, +19.6] | [+13.1, +18.5] |
| qwen:M4-M0 | correct_tool | seen_tool | +18.4 [+14.8, +22.1] | [+15.7, +20.8] |
| qwen:M4-M0 | called | seen_tool | +6.5 [+3.2, +9.9] | [+1.4, +11.6] |
| qwen:M4-M0 | joint | seen_tool | +18.4 [+14.8, +22.1] | [+15.6, +20.8] |
| qwen:M4-M0 | missed_call | unseen_tool | +7.2 [+4.1, +10.5] | [+3.7, +11.4] |
| qwen:M4-M0 | forced | unseen_tool | +16.0 [+12.3, +20.0] | [+12.8, +18.6] |
| qwen:M4-M0 | correct_tool | unseen_tool | +10.0 [+5.3, +14.8] | [+4.7, +14.3] |
| qwen:M4-M0 | called | unseen_tool | -5.3 [-8.9, -2.1] | [-9.9, -1.5] |
| qwen:M4-M0 | joint | unseen_tool | +10.0 [+5.3, +14.8] | [+4.8, +14.3] |
| qwen:M4-M0 | missed_call | unseen_family | +7.8 [+3.6, +12.2] | [+3.1, +12.8] |
| qwen:M4-M0 | forced | unseen_family | +11.3 [+7.9, +14.8] | [+8.0, +13.9] |
| qwen:M4-M0 | correct_tool | unseen_family | +7.5 [+2.5, +12.2] | [+1.1, +12.4] |
| qwen:M4-M0 | called | unseen_family | -5.7 [-10.5, -1.4] | [-11.5, -0.1] |
| qwen:M4-M0 | joint | unseen_family | +7.5 [+2.7, +12.2] | [+1.0, +12.3] |
| qwen:M4-M0 | called | nocall | -37.7 [-43.6, -32.0] | [-43.5, -32.0] |
| qwen:M4-M0 | joint | nocall | +40.7 [+35.2, +46.4] | [+35.2, +46.3] |

## Per-family missed-call and forced-choice rates (held-out families, %)

**granite:M4-M3:**

| Family | requests | missed_M4 | missed_M3 | forced_M4 | forced_M3 |
|---|---|---|---|---|---|
| f1 | 15 | 1.3 | 13.3 | 80.0 | 72.0 |
| f5 | 12 | 31.7 | 20.0 | 75.0 | 71.7 |
| f9 | 15 | 8.0 | 20.0 | 80.0 | 80.0 |
| f14 | 15 | 1.3 | 9.3 | 70.7 | 73.3 |
| f17 | 7 | 0.0 | 14.3 | 14.3 | 17.1 |
| f20 | 15 | 10.7 | 17.3 | 89.3 | 78.7 |
| f21 | 15 | 0.0 | 0.0 | 93.3 | 93.3 |
| f23 | 15 | 1.3 | 6.7 | 93.3 | 89.3 |
| f29 | 15 | 5.3 | 8.0 | 66.7 | 60.0 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**granite:M4s43-M3s43:**

| Family | requests | missed_M4s43 | missed_M3s43 | forced_M4s43 | forced_M3s43 |
|---|---|---|---|---|---|
| f1 | 15 | 0.0 | 4.0 | 84.0 | 78.7 |
| f5 | 12 | 36.7 | 10.0 | 75.0 | 73.3 |
| f9 | 15 | 8.0 | 14.7 | 78.7 | 81.3 |
| f14 | 15 | 10.7 | 9.3 | 68.0 | 73.3 |
| f17 | 7 | 2.9 | 8.6 | 17.1 | 11.4 |
| f20 | 15 | 13.3 | 14.7 | 80.0 | 89.3 |
| f21 | 15 | 0.0 | 0.0 | 94.7 | 93.3 |
| f23 | 15 | 4.0 | 2.7 | 90.7 | 88.0 |
| f29 | 15 | 5.3 | 9.3 | 60.0 | 64.0 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**granite:M3-M0:**

| Family | requests | missed_M3 | missed_M0 | forced_M3 | forced_M0 |
|---|---|---|---|---|---|
| f1 | 15 | 13.3 | 0.0 | 72.0 | 73.3 |
| f5 | 12 | 20.0 | 21.7 | 71.7 | 70.0 |
| f9 | 15 | 20.0 | 9.3 | 80.0 | 70.7 |
| f14 | 15 | 9.3 | 4.0 | 73.3 | 64.0 |
| f17 | 7 | 14.3 | 0.0 | 17.1 | 22.9 |
| f20 | 15 | 17.3 | 12.0 | 78.7 | 76.0 |
| f21 | 15 | 0.0 | 9.3 | 93.3 | 90.7 |
| f23 | 15 | 6.7 | 4.0 | 89.3 | 86.7 |
| f29 | 15 | 8.0 | 2.7 | 60.0 | 54.7 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**granite:M4-M0:**

| Family | requests | missed_M4 | missed_M0 | forced_M4 | forced_M0 |
|---|---|---|---|---|---|
| f1 | 15 | 1.3 | 0.0 | 80.0 | 73.3 |
| f5 | 12 | 31.7 | 21.7 | 75.0 | 70.0 |
| f9 | 15 | 8.0 | 9.3 | 80.0 | 70.7 |
| f14 | 15 | 1.3 | 4.0 | 70.7 | 64.0 |
| f17 | 7 | 0.0 | 0.0 | 14.3 | 22.9 |
| f20 | 15 | 10.7 | 12.0 | 89.3 | 76.0 |
| f21 | 15 | 0.0 | 9.3 | 93.3 | 90.7 |
| f23 | 15 | 1.3 | 4.0 | 93.3 | 86.7 |
| f29 | 15 | 5.3 | 2.7 | 66.7 | 54.7 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**qwen:M4-M3:**

| Family | requests | missed_M4 | missed_M3 | forced_M4 | forced_M3 |
|---|---|---|---|---|---|
| f1 | 15 | 2.7 | 8.0 | 81.3 | 82.7 |
| f5 | 12 | 40.0 | 20.0 | 71.7 | 73.3 |
| f9 | 15 | 9.3 | 4.0 | 80.0 | 78.7 |
| f14 | 15 | 8.0 | 2.7 | 70.7 | 65.3 |
| f17 | 7 | 0.0 | 0.0 | 0.0 | 5.7 |
| f20 | 15 | 18.7 | 14.7 | 80.0 | 80.0 |
| f21 | 15 | 0.0 | 0.0 | 92.0 | 93.3 |
| f23 | 15 | 10.7 | 1.3 | 90.7 | 86.7 |
| f29 | 15 | 12.0 | 4.0 | 61.3 | 61.3 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**qwen:M4s43-M3s43:**

| Family | requests | missed_M4s43 | missed_M3s43 | forced_M4s43 | forced_M3s43 |
|---|---|---|---|---|---|
| f1 | 15 | 2.7 | 9.3 | 86.7 | 85.3 |
| f5 | 12 | 36.7 | 26.7 | 75.0 | 66.7 |
| f9 | 15 | 2.7 | 12.0 | 78.7 | 76.0 |
| f14 | 15 | 2.7 | 4.0 | 64.0 | 65.3 |
| f17 | 7 | 0.0 | 2.9 | 2.9 | 2.9 |
| f20 | 15 | 14.7 | 16.0 | 85.3 | 80.0 |
| f21 | 15 | 0.0 | 1.3 | 94.7 | 92.0 |
| f23 | 15 | 4.0 | 2.7 | 92.0 | 89.3 |
| f29 | 15 | 9.3 | 9.3 | 62.7 | 58.7 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**qwen:M3-M0:**

| Family | requests | missed_M3 | missed_M0 | forced_M3 | forced_M0 |
|---|---|---|---|---|---|
| f1 | 15 | 8.0 | 4.0 | 82.7 | 65.3 |
| f5 | 12 | 20.0 | 13.3 | 73.3 | 68.3 |
| f9 | 15 | 4.0 | 1.3 | 78.7 | 62.7 |
| f14 | 15 | 2.7 | 0.0 | 65.3 | 58.7 |
| f17 | 7 | 0.0 | 0.0 | 5.7 | 0.0 |
| f20 | 15 | 14.7 | 6.7 | 80.0 | 68.0 |
| f21 | 15 | 0.0 | 1.3 | 93.3 | 84.0 |
| f23 | 15 | 1.3 | 1.3 | 86.7 | 78.7 |
| f29 | 15 | 4.0 | 2.7 | 61.3 | 46.7 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

**qwen:M4-M0:**

| Family | requests | missed_M4 | missed_M0 | forced_M4 | forced_M0 |
|---|---|---|---|---|---|
| f1 | 15 | 2.7 | 4.0 | 81.3 | 65.3 |
| f5 | 12 | 40.0 | 13.3 | 71.7 | 68.3 |
| f9 | 15 | 9.3 | 1.3 | 80.0 | 62.7 |
| f14 | 15 | 8.0 | 0.0 | 70.7 | 58.7 |
| f17 | 7 | 0.0 | 0.0 | 0.0 | 0.0 |
| f20 | 15 | 18.7 | 6.7 | 80.0 | 68.0 |
| f21 | 15 | 0.0 | 1.3 | 92.0 | 84.0 |
| f23 | 15 | 10.7 | 1.3 | 90.7 | 78.7 |
| f29 | 15 | 12.0 | 2.7 | 61.3 | 46.7 |
| f33 | 2 | 0.0 | 0.0 | 100.0 | 100.0 |

## Dev-calibrated threshold transfer (each arm's own dev-fitted S1 threshold applied to eval)

| Arm | tau | Dev call rate (greedy → at tau) | Track | Joint untuned → at tau | Missed-call untuned → at tau | False-call untuned → at tau |
|---|---|---|---|---|---|---|
| granite:M0 | 2.07 | 69.2 → 64.4 | all | 57.3 → 56.4 | 6.5 → 14.9 | 81.9 → 74.1 |
| granite:M0 | 2.07 | 69.2 → 64.4 | seen_tool | 76.1 → 70.8 | 7.7 → 15.5 | – → – |
| granite:M0 | 2.07 | 69.2 → 64.4 | unseen_tool | 73.3 → 69.5 | 4.8 → 11.9 | – → – |
| granite:M0 | 2.07 | 69.2 → 64.4 | unseen_family | 66.2 → 59.8 | 7.0 → 17.9 | – → – |
| granite:M0 | 2.07 | 69.2 → 64.4 | nocall | 15.1 → 25.9 | – → – | 81.9 → 74.1 |
| granite:M3 | 1.63 | 71.9 → 66.7 | all | 62.5 → 61.1 | 7.1 → 15.4 | 86.7 → 80.3 |
| granite:M3 | 1.63 | 71.9 → 66.7 | seen_tool | 87.5 → 84.1 | 4.5 → 10.0 | – → – |
| granite:M3 | 1.63 | 71.9 → 66.7 | unseen_tool | 81.3 → 75.5 | 6.0 → 15.2 | – → – |
| granite:M3 | 1.63 | 71.9 → 66.7 | unseen_family | 70.3 → 65.9 | 11.6 → 22.1 | – → – |
| granite:M3 | 1.63 | 71.9 → 66.7 | nocall | 12.1 → 19.7 | – → – | 86.7 → 80.3 |
| granite:M4 | 0.17 | 61.9 → 61.5 | all | 71.0 → 71.8 | 4.5 → 4.2 | 61.6 → 60.4 |
| granite:M4 | 0.17 | 61.9 → 61.5 | seen_tool | 91.2 → 91.6 | 2.4 → 1.9 | – → – |
| granite:M4 | 0.17 | 61.9 → 61.5 | unseen_tool | 82.5 → 82.8 | 5.1 → 4.8 | – → – |
| granite:M4 | 0.17 | 61.9 → 61.5 | unseen_family | 73.2 → 73.7 | 6.3 → 6.3 | – → – |
| granite:M4 | 0.17 | 61.9 → 61.5 | nocall | 37.6 → 39.6 | – → – | 61.6 → 60.4 |
| qwen:M0 | 7.39 | 77.7 → 44.4 | all | 51.0 → 41.5 | 3.8 → 40.8 | 90.1 → 58.1 |
| qwen:M0 | 7.39 | 77.7 → 44.4 | seen_tool | 69.2 → 41.1 | 6.1 → 45.6 | – → – |
| qwen:M0 | 7.39 | 77.7 → 44.4 | unseen_tool | 68.9 → 44.8 | 1.9 → 37.9 | – → – |
| qwen:M0 | 7.39 | 77.7 → 44.4 | unseen_family | 60.8 → 37.6 | 3.3 → 38.6 | – → – |
| qwen:M0 | 7.39 | 77.7 → 44.4 | nocall | 6.5 → 41.9 | – → – | 90.1 → 58.1 |
| qwen:M3 | 3.00 | 72.3 → 55.2 | all | 62.1 → 58.4 | 5.0 → 24.1 | 87.9 → 69.6 |
| qwen:M3 | 3.00 | 72.3 → 55.2 | seen_tool | 84.1 → 76.5 | 4.7 → 17.7 | – → – |
| qwen:M3 | 3.00 | 72.3 → 55.2 | unseen_tool | 82.7 → 68.0 | 4.4 → 26.1 | – → – |
| qwen:M3 | 3.00 | 72.3 → 55.2 | unseen_family | 71.9 → 58.7 | 6.0 → 29.4 | – → – |
| qwen:M3 | 3.00 | 72.3 → 55.2 | nocall | 11.3 → 30.4 | – → – | 87.9 → 69.6 |
| qwen:M4 | 1.54 | 56.7 → 47.1 | all | 70.6 → 69.4 | 7.7 → 19.2 | 52.4 → 32.5 |
| qwen:M4 | 1.54 | 56.7 → 47.1 | seen_tool | 87.6 → 80.5 | 3.5 → 11.6 | – → – |
| qwen:M4 | 1.54 | 56.7 → 47.1 | unseen_tool | 78.9 → 66.8 | 9.1 → 25.2 | – → – |
| qwen:M4 | 1.54 | 56.7 → 47.1 | unseen_family | 68.2 → 61.8 | 11.1 → 21.1 | – → – |
| qwen:M4 | 1.54 | 56.7 → 47.1 | nocall | 47.2 → 67.5 | – → – | 52.4 → 32.5 |
| granite:M3s43 | 1.18 | 71.5 → 66.9 | all | 63.1 → 62.6 | 5.6 → 9.4 | 88.5 → 85.1 |
| granite:M3s43 | 1.18 | 71.5 → 66.9 | seen_tool | 87.5 → 86.3 | 4.7 → 6.7 | – → – |
| granite:M3s43 | 1.18 | 71.5 → 66.9 | unseen_tool | 81.9 → 79.3 | 4.5 → 9.2 | – → – |
| granite:M3s43 | 1.18 | 71.5 → 66.9 | unseen_family | 74.0 → 71.4 | 7.9 → 13.0 | – → – |
| granite:M3s43 | 1.18 | 71.5 → 66.9 | nocall | 10.9 → 14.9 | – → – | 88.5 → 85.1 |
| granite:M4s43 | 1.05 | 59.8 → 55.4 | all | 70.5 → 71.4 | 5.4 → 9.7 | 61.3 → 49.6 |
| granite:M4s43 | 1.05 | 59.8 → 55.4 | seen_tool | 90.1 → 88.4 | 2.5 → 4.8 | – → – |
| granite:M4s43 | 1.05 | 59.8 → 55.4 | unseen_tool | 82.9 → 78.7 | 5.6 → 11.5 | – → – |
| granite:M4s43 | 1.05 | 59.8 → 55.4 | unseen_family | 70.8 → 67.5 | 8.6 → 13.5 | – → – |
| granite:M4s43 | 1.05 | 59.8 → 55.4 | nocall | 38.1 → 50.4 | – → – | 61.3 → 49.6 |
| qwen:M3s43 | 3.25 | 72.5 → 48.3 | all | 61.7 → 53.7 | 7.5 → 37.0 | 86.5 → 57.9 |
| qwen:M3s43 | 3.25 | 72.5 → 48.3 | seen_tool | 83.5 → 66.3 | 6.8 → 29.9 | – → – |
| qwen:M3s43 | 3.25 | 72.5 → 48.3 | unseen_tool | 81.2 → 55.7 | 6.7 → 39.9 | – → – |
| qwen:M3s43 | 3.25 | 72.5 → 48.3 | unseen_family | 70.6 → 50.2 | 9.2 → 42.2 | – → – |
| qwen:M3s43 | 3.25 | 72.5 → 48.3 | nocall | 12.9 → 42.1 | – → – | 86.5 → 57.9 |
| qwen:M4s43 | 2.27 | 60.0 → 46.7 | all | 68.1 → 68.3 | 5.5 → 21.9 | 64.7 → 33.5 |
| qwen:M4s43 | 2.27 | 60.0 → 46.7 | seen_tool | 86.5 → 79.1 | 2.7 → 13.6 | – → – |
| qwen:M4s43 | 2.27 | 60.0 → 46.7 | unseen_tool | 80.0 → 64.1 | 6.3 → 29.7 | – → – |
| qwen:M4s43 | 2.27 | 60.0 → 46.7 | unseen_family | 71.3 → 62.4 | 7.8 → 22.4 | – → – |
| qwen:M4s43 | 2.27 | 60.0 → 46.7 | nocall | 35.1 → 66.5 | – → – | 64.7 → 33.5 |

## Matched call rate by track (descriptive)

| Arm @ rate | Track | Target call rate | Joint | Reference arm joint |
|---|---|---|---|---|
| granite:M0@M4_rate | all | 86.0 | 57.1 | 71.0 |
| granite:M0@M4_rate | seen_tool | 97.1 | 79.3 | 91.2 |
| granite:M0@M4_rate | unseen_tool | 94.0 | 73.3 | 82.5 |
| granite:M0@M4_rate | unseen_family | 92.4 | 66.5 | 73.2 |
| granite:M0@M4_rate | nocall | 61.6 | 38.4 | 37.6 |
| granite:M3@M4_rate | all | 86.0 | 62.0 | 71.0 |
| granite:M3@M4_rate | seen_tool | 97.1 | 88.4 | 91.2 |
| granite:M3@M4_rate | unseen_tool | 94.0 | 81.1 | 82.5 |
| granite:M3@M4_rate | unseen_family | 92.4 | 71.4 | 73.2 |
| granite:M3@M4_rate | nocall | 61.6 | 38.4 | 37.6 |
| granite:M0@M3_rate | all | 90.8 | 57.8 | 62.5 |
| granite:M0@M3_rate | seen_tool | 94.8 | 77.9 | 87.5 |
| granite:M0@M3_rate | unseen_tool | 93.6 | 73.2 | 81.3 |
| granite:M0@M3_rate | unseen_family | 87.8 | 63.8 | 70.3 |
| granite:M0@M3_rate | nocall | 86.7 | 13.3 | 12.1 |
| qwen:M0@M4_rate | all | 81.6 | 47.7 | 70.6 |
| qwen:M0@M4_rate | seen_tool | 96.1 | 70.9 | 87.6 |
| qwen:M0@M4_rate | unseen_tool | 90.3 | 64.3 | 78.9 |
| qwen:M0@M4_rate | unseen_family | 88.7 | 56.0 | 68.2 |
| qwen:M0@M4_rate | nocall | 52.4 | 47.6 | 47.2 |
| qwen:M3@M4_rate | all | 81.6 | 60.6 | 70.6 |
| qwen:M3@M4_rate | seen_tool | 96.1 | 84.5 | 87.6 |
| qwen:M3@M4_rate | unseen_tool | 90.3 | 80.1 | 78.9 |
| qwen:M3@M4_rate | unseen_family | 88.7 | 69.2 | 68.2 |
| qwen:M3@M4_rate | nocall | 52.4 | 47.6 | 47.2 |
| qwen:M0@M3_rate | all | 92.8 | 50.8 | 62.1 |
| qwen:M0@M3_rate | seen_tool | 95.1 | 70.1 | 84.1 |
| qwen:M0@M3_rate | unseen_tool | 94.9 | 66.8 | 82.7 |
| qwen:M0@M3_rate | unseen_family | 93.3 | 59.2 | 71.9 |
| qwen:M0@M3_rate | nocall | 87.9 | 12.1 | 11.3 |

## By candidate count K (forced choice on tool items / joint on all items, %)

| Arm | Track | K5 forced / joint | K10 forced / joint | K20 forced / joint | K50 forced / joint | K100 forced / joint |
|---|---|---|---|---|---|---|
| granite:M0 | all | 87.1 / 68.4 | 81.2 / 62.0 | 73.9 / 54.5 | 71.1 / 52.4 | 67.8 / 49.3 |
| granite:M0 | seen_tool | 90.7 / 88.0 | 85.3 / 82.0 | 78.0 / 74.0 | 76.0 / 72.0 | 73.3 / 64.7 |
| granite:M0 | unseen_tool | 87.3 / 86.7 | 82.0 / 79.3 | 73.3 / 70.7 | 70.7 / 68.7 | 68.0 / 61.3 |
| granite:M0 | unseen_family | 82.5 / 78.6 | 75.4 / 72.2 | 69.8 / 64.3 | 65.9 / 61.1 | 61.1 / 54.8 |
| granite:M0 | nocall | – / 22.0 | – / 16.0 | – / 10.7 | – / 9.3 | – / 17.3 |
| granite:M3 | all | 87.1 / 67.2 | 85.2 / 64.2 | 83.1 / 61.5 | 78.9 / 59.9 | 79.3 / 59.7 |
| granite:M3 | seen_tool | 92.7 / 91.3 | 90.7 / 88.7 | 90.0 / 89.3 | 88.0 / 86.0 | 84.0 / 82.0 |
| granite:M3 | unseen_tool | 87.3 / 86.7 | 86.7 / 86.0 | 82.7 / 81.3 | 78.7 / 75.3 | 81.3 / 77.3 |
| granite:M3 | unseen_family | 80.2 / 78.6 | 77.0 / 75.4 | 75.4 / 69.8 | 68.2 / 65.9 | 71.4 / 61.9 |
| granite:M3 | nocall | – / 14.0 | – / 8.7 | – / 6.7 | – / 13.3 | – / 18.0 |
| granite:M4 | all | 89.2 / 78.1 | 88.0 / 73.8 | 85.7 / 70.7 | 82.9 / 67.4 | 82.4 / 65.3 |
| granite:M4 | seen_tool | 94.0 / 92.7 | 94.0 / 92.7 | 92.0 / 92.0 | 91.3 / 90.7 | 89.3 / 88.0 |
| granite:M4 | unseen_tool | 90.0 / 88.7 | 89.3 / 85.3 | 86.0 / 81.3 | 81.3 / 78.0 | 82.0 / 79.3 |
| granite:M4 | unseen_family | 82.5 / 78.6 | 79.4 / 76.2 | 77.8 / 72.2 | 74.6 / 71.4 | 74.6 / 67.5 |
| granite:M4 | nocall | – / 52.7 | – / 41.3 | – / 37.3 | – / 30.0 | – / 26.7 |
| qwen:M0 | all | 82.6 / 61.3 | 74.7 / 56.6 | 72.1 / 53.3 | 62.2 / 45.8 | 52.8 / 37.9 |
| qwen:M0 | seen_tool | 87.3 / 82.7 | 76.0 / 72.7 | 78.0 / 75.3 | 64.0 / 61.3 | 60.0 / 54.0 |
| qwen:M0 | unseen_tool | 81.3 / 79.3 | 77.3 / 77.3 | 74.0 / 74.0 | 65.3 / 66.0 | 48.7 / 48.0 |
| qwen:M0 | unseen_family | 78.6 / 73.0 | 69.8 / 68.2 | 62.7 / 61.9 | 56.4 / 54.8 | 49.2 / 46.0 |
| qwen:M0 | nocall | – / 12.0 | – / 10.0 | – / 3.3 | – / 2.7 | – / 4.7 |
| qwen:M3 | all | 88.5 / 67.9 | 85.0 / 64.6 | 82.2 / 62.3 | 78.2 / 58.3 | 76.5 / 57.5 |
| qwen:M3 | seen_tool | 91.3 / 90.7 | 87.3 / 86.0 | 85.3 / 83.3 | 83.3 / 81.3 | 82.0 / 79.3 |
| qwen:M3 | unseen_tool | 89.3 / 88.0 | 89.3 / 88.0 | 86.0 / 84.7 | 81.3 / 78.0 | 78.7 / 74.7 |
| qwen:M3 | unseen_family | 84.1 / 81.0 | 77.0 / 76.2 | 73.8 / 73.0 | 68.2 / 65.9 | 67.5 / 63.5 |
| qwen:M3 | nocall | – / 14.0 | – / 10.0 | – / 10.0 | – / 9.3 | – / 13.3 |
| qwen:M4 | all | 90.6 / 81.6 | 84.5 / 71.2 | 81.7 / 69.4 | 80.8 / 65.8 | 79.6 / 64.9 |
| qwen:M4 | seen_tool | 95.3 / 94.7 | 88.7 / 88.0 | 86.0 / 83.3 | 87.3 / 86.0 | 87.3 / 86.0 |
| qwen:M4 | unseen_tool | 92.0 / 89.3 | 88.0 / 82.0 | 84.7 / 80.0 | 81.3 / 72.0 | 80.7 / 71.3 |
| qwen:M4 | unseen_family | 83.3 / 78.6 | 75.4 / 69.0 | 73.0 / 68.2 | 72.2 / 64.3 | 69.0 / 61.1 |
| qwen:M4 | nocall | – / 63.3 | – / 45.3 | – / 46.0 | – / 40.7 | – / 40.7 |
| granite:M2 | all | 84.5 / 65.8 | 80.5 / 61.1 | 74.2 / 54.9 | 69.7 / 50.4 | 61.5 / 42.0 |
| granite:M2 | seen_tool | 86.7 / 81.3 | 83.3 / 75.3 | 78.7 / 70.0 | 70.7 / 61.3 | 66.0 / 49.3 |
| granite:M2 | unseen_tool | 86.0 / 80.7 | 81.3 / 74.7 | 73.3 / 63.3 | 71.3 / 64.0 | 62.0 / 49.3 |
| granite:M2 | unseen_family | 80.2 / 71.4 | 76.2 / 67.5 | 69.8 / 61.9 | 66.7 / 57.9 | 55.6 / 38.9 |
| granite:M2 | nocall | – / 30.7 | – / 28.0 | – / 25.3 | – / 19.3 | – / 30.0 |
| granite:M3s43 | all | 89.0 / 67.7 | 85.9 / 65.3 | 82.4 / 62.3 | 80.3 / 60.2 | 79.1 / 60.1 |
| granite:M3s43 | seen_tool | 92.0 / 90.7 | 90.0 / 89.3 | 86.7 / 86.7 | 90.0 / 88.0 | 85.3 / 82.7 |
| granite:M3s43 | unseen_tool | 89.3 / 88.7 | 88.7 / 88.7 | 80.0 / 81.3 | 79.3 / 75.3 | 79.3 / 75.3 |
| granite:M3s43 | unseen_family | 84.9 / 84.1 | 77.8 / 77.0 | 80.2 / 76.2 | 69.8 / 67.5 | 71.4 / 65.1 |
| granite:M3s43 | nocall | – / 10.0 | – / 8.0 | – / 7.3 | – / 11.3 | – / 18.0 |
| granite:M4s43 | all | 88.7 / 78.3 | 86.8 / 72.4 | 85.2 / 69.1 | 83.1 / 67.0 | 81.2 / 65.6 |
| granite:M4s43 | seen_tool | 94.0 / 93.3 | 92.7 / 91.3 | 90.7 / 89.3 | 90.7 / 88.7 | 88.0 / 88.0 |
| granite:M4s43 | unseen_tool | 91.3 / 90.0 | 89.3 / 85.3 | 84.7 / 80.7 | 84.7 / 81.3 | 82.7 / 77.3 |
| granite:M4s43 | unseen_family | 79.4 / 77.0 | 77.0 / 73.8 | 79.4 / 72.2 | 72.2 / 65.9 | 71.4 / 65.1 |
| granite:M4s43 | nocall | – / 52.7 | – / 39.3 | – / 34.7 | – / 32.0 | – / 32.0 |
| qwen:M3s43 | all | 89.7 / 68.2 | 81.5 / 62.7 | 81.7 / 62.0 | 77.0 / 58.2 | 76.5 / 57.5 |
| qwen:M3s43 | seen_tool | 92.0 / 90.0 | 83.3 / 82.7 | 86.0 / 84.7 | 84.0 / 82.7 | 82.0 / 77.3 |
| qwen:M3s43 | unseen_tool | 90.7 / 89.3 | 85.3 / 84.7 | 85.3 / 84.7 | 78.0 / 73.3 | 80.0 / 74.0 |
| qwen:M3s43 | unseen_family | 85.7 / 83.3 | 74.6 / 74.6 | 72.2 / 69.8 | 67.5 / 65.1 | 65.9 / 60.3 |
| qwen:M3s43 | nocall | – / 12.7 | – / 10.7 | – / 10.0 | – / 12.7 | – / 18.7 |
| qwen:M4s43 | all | 90.6 / 78.8 | 85.0 / 70.0 | 82.6 / 67.2 | 83.6 / 64.6 | 76.5 / 59.9 |
| qwen:M4s43 | seen_tool | 93.3 / 92.0 | 88.0 / 87.3 | 86.7 / 84.7 | 88.0 / 88.0 | 84.0 / 80.7 |
| qwen:M4s43 | unseen_tool | 92.0 / 88.0 | 88.0 / 82.7 | 86.0 / 82.0 | 83.3 / 75.3 | 79.3 / 72.0 |
| qwen:M4s43 | unseen_family | 85.7 / 81.8 | 77.8 / 73.8 | 73.8 / 69.8 | 78.6 / 70.6 | 64.3 / 60.3 |
| qwen:M4s43 | nocall | – / 54.0 | – / 36.7 | – / 32.7 | – / 25.3 | – / 26.7 |

## Seed 43 (reproducibility): the registered analysis rerun with seed-43 adapters

| ID | Diff (pp) [95 % CI] | p (Holm) | Class |
|---|---|---|---|
| P1 | +5.8 [+3.9, +7.7] | 0.0 | supported |
| P2 | +7.1 [+5.1, +9.0] | 0.0 | supported |
| P3 | +6.8 [+4.3, +9.2] | 0.0 | supported |
| P4 | +5.9 [+2.4, +9.7] | 0.0028 | supported |
| P5 | +9.8 [+6.5, +13.3] | 0.0 | supported |
| P6 | +1.7 [+0.3, +3.1] | 0.0218 | supported, below the +3 pp minimum meaningful effect |

| Seed 43 − seed 42 | Diff (pp) [95 % CI] |
|---|---|
| granite:M3s43-s42|joint|all | +0.6 [-0.4, +1.6] |
| granite:M3s43-s42|forced|tool | +0.6 [-0.6, +1.9] |
| granite:M3s43-s42|missed_call|tool | -1.6 [-2.6, -0.5] |
| granite:M3s43-s42|forced|unseen_family | +2.4 [+0.0, +4.9] |
| granite:M4s43-s42|joint|all | -0.6 [-1.8, +0.7] |
| granite:M4s43-s42|forced|tool | -0.6 [-1.8, +0.5] |
| granite:M4s43-s42|missed_call|tool | +0.9 [+0.1, +1.7] |
| granite:M4s43-s42|forced|unseen_family | -1.9 [-4.3, +0.5] |
| qwen:M3s43-s42|joint|all | -0.4 [-1.4, +0.5] |
| qwen:M3s43-s42|forced|tool | -0.8 [-1.8, +0.2] |
| qwen:M3s43-s42|missed_call|tool | +2.5 [+1.5, +3.5] |
| qwen:M3s43-s42|forced|unseen_family | -0.9 [-2.9, +0.9] |
| qwen:M4s43-s42|joint|all | -2.5 [-3.9, -1.2] |
| qwen:M4s43-s42|forced|tool | +0.2 [-0.8, +1.3] |
| qwen:M4s43-s42|missed_call|tool | -2.2 [-3.4, -1.2] |
| qwen:M4s43-s42|forced|unseen_family | +1.4 [-0.8, +3.8] |
