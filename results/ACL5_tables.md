# ACL5 tables (D-108; rendered from results/ACL5_analysis.json)

Status: BFCL and MetaTool are routing-only evaluations of official items; When2Call is an adapted evaluation. None is an official benchmark score. Primary subset ckpt_clean, test split.

## 1. Primary contrasts (Holm over ten)

| Id | H | Family | Contrast | Benchmark | Diff [95 % CI] | Holm p | Class | Tool-cluster CI | strict_unseen | history_clean | seed 43 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1g_bfcl | H1 | Granite | E2 − E0 forced | BFCL (forced_k2, 1112 items, 420 clusters) | +2.2 [+1.2, +3.3] | 0.0000 | supported, below the +3 pp minimum meaningful effect | +2.2 [+1.1, +3.5] | +2.0 [+1.0, +3.1] | — | +2.0 [+1.0, +3.0] |
| T1q_bfcl | H1 | Qwen | E2 − E0 forced | BFCL (forced_k2, 1112 items, 420 clusters) | +2.9 [+1.5, +4.4] | 0.0000 | supported, below the +3 pp minimum meaningful effect | +2.9 [+1.4, +4.6] | +3.0 [+1.6, +4.7] | — | +2.9 [+1.6, +4.3] |
| T1g_mt | H1 | Granite | E2 − E0 forced | MetaTool (mt_similar, 792 items, 792 clusters) | +7.3 [+5.2, +9.5] | 0.0000 | supported | +7.3 [+4.4, +10.3] | +7.5 [+5.3, +9.8] | +7.3 [+5.2, +9.6] | +0.5 [-1.6, +2.6] |
| T1q_mt | H1 | Qwen | E2 − E0 forced | MetaTool (mt_similar, 792 items, 792 clusters) | -2.0 [-4.5, +0.4] | 0.2180 | not supported (upper bound below +3 pp) | -2.0 [-5.4, +1.3] | -1.9 [-4.4, +0.4] | -2.0 [-4.4, +0.4] | -3.4 [-6.1, -0.8] |
| C1g_bfcl | H2 | Granite | E3 − E2 AUROC | BFCL (decision, 2672 items, 1307 clusters) | -3.4 [-4.8, -2.1] | 0.0000 | supported, below the +3 pp minimum meaningful effect | -3.4 [-5.4, -1.7] | -3.9 [-5.4, -2.5] | — | -2.9 [-4.4, -1.5] |
| C1q_bfcl | H2 | Qwen | E3 − E2 AUROC | BFCL (decision, 2672 items, 1307 clusters) | -3.0 [-4.6, -1.7] | 0.0000 | supported, below the +3 pp minimum meaningful effect | -3.0 [-5.3, -1.1] | -3.5 [-5.2, -2.0] | — | -2.6 [-4.0, -1.3] |
| C1g_w2c | H2 | Granite | E3 − E2 AUROC | When2Call (decision, 1861 items, 1035 clusters) | +0.5 [-0.7, +1.7] | 0.4354 | not supported (upper bound below +3 pp) | +0.5 [-2.8, +3.5] | +1.2 [-0.1, +2.5] | -25.0 [+nan, +nan] | +3.8 [+2.3, +5.3] |
| C1q_w2c | H2 | Qwen | E3 − E2 AUROC | When2Call (decision, 1861 items, 1035 clusters) | -2.1 [-3.2, -1.0] | 0.0000 | supported, below the +3 pp minimum meaningful effect | -2.1 [-5.5, +1.1] | -1.4 [-2.6, -0.1] | +8.3 [+nan, +nan] | +0.5 [-0.7, +1.6] |
| C1g_mt | H2 | Granite | E3 − E2 AUROC | MetaTool (decision, 1584 items, 792 clusters) | +1.9 [+1.4, +2.5] | 0.0000 | supported, below the +3 pp minimum meaningful effect | +1.9 [+1.2, +2.7] | +1.9 [+1.3, +2.5] | +1.9 [+1.3, +2.5] | +1.4 [+0.9, +1.9] |
| C1q_mt | H2 | Qwen | E3 − E2 AUROC | MetaTool (decision, 1584 items, 792 clusters) | +1.5 [+0.8, +2.1] | 0.0000 | supported, below the +3 pp minimum meaningful effect | +1.5 [+0.8, +2.2] | +1.4 [+0.8, +2.1] | +1.5 [+0.9, +2.1] | +2.0 [+1.4, +2.7] |

## 2. Hypotheses and decision

| | Granite | Qwen | Overall |
|---|---|---|---|
| H1 | partially supported | inconclusive | **partially supported** |
| H2 | inconclusive | inconclusive | **inconclusive** |
| H3 | | | **not supported** |
| H4 (benchmarks where E3 − E1b joint ≥ +3, CI > 0) | 1 of 3 | 1 of 3 | **partially supported** |
| H5 (material regressions) | | | **supported** (0: ) |

Robust on clean subsets: {"T1g_mt": true}

**Registered Tier 3 decision: CONDITIONAL GO**

## 3. NO_CALL prevalence (% of decision items; tool + no_call items)

| Benchmark | official | ckpt_clean | history_clean | strict_unseen_tool | dev |
|---|---|---|---|---|---|
| BFCL | 36.5 (2686) | 36.4 (2672) | 0.0 (0) | 33.2 (2327) | 36.4 (247) |
| When2Call | 44.4 (2710) | 44.4 (2704) | 25.0 (302) | 42.7 (2454) | 44.9 (684) |
| MetaTool | 27.3 (2910) | 27.3 (2902) | 27.3 (2887) | 25.0 (2794) | 22.7 (880) |

Prevalence counts all non-RFI items of the split; for MetaTool, scenario items (all CALL) are included here. The decision items alone (similar + reliability) are 50 % NO_CALL.

## 4. Levels per arm (ckpt_clean, test; decision items unless stated)

### BFCL

| Arm | joint | forced_k2 | call_accuracy | nocall_accuracy | balanced_acc | call_auroc | call_propensity | false_call_rate | missed_call_rate | tool_call_precision | invalid_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| granite:E0 | 82.8 | 94.4 | 93.9 | 69.8 | 81.8 | 0.901 | 70.7 | 30.2 | 5.9 | 81.3 | 0.2 |
| granite:E1 | 81.4 | 94.4 | 86.4 | 78.2 | 82.3 | 0.901 | 62.9 | 21.8 | 13.6 | 84.1 | 0.0 |
| granite:E1b | 82.8 | 94.4 | 91.0 | 74.0 | 82.5 | 0.901 | 67.3 | 26.0 | 9.0 | 82.9 | 0.0 |
| granite:E2 | 85.3 | 96.6 | 94.9 | 73.0 | 84.0 | 0.919 | 70.2 | 27.0 | 4.7 | 84.0 | 0.5 |
| granite:E3 | 81.7 | 95.8 | 90.9 | 71.0 | 81.0 | 0.885 | 68.4 | 29.0 | 8.9 | 82.2 | 0.4 |
| granite:E4 | 85.4 | 96.4 | 97.4 | 68.8 | 83.1 | 0.913 | 73.3 | 31.2 | 2.4 | 82.6 | 0.3 |
| granite:E5 | 81.2 | 96.0 | 91.3 | 68.7 | 80.0 | 0.884 | 69.5 | 31.4 | 8.2 | 81.4 | 0.6 |
| qwen:E0 | 77.8 | 92.8 | 96.0 | 54.4 | 75.2 | 0.864 | 77.7 | 45.6 | 3.2 | 75.1 | 0.8 |
| qwen:E1 | 66.2 | 92.8 | 55.4 | 88.0 | 71.7 | 0.864 | 39.6 | 12.0 | 44.6 | 86.3 | 0.0 |
| qwen:E1b | 79.1 | 92.8 | 94.8 | 59.0 | 76.9 | 0.864 | 75.2 | 41.0 | 5.2 | 76.6 | 0.0 |
| qwen:E2 | 83.8 | 95.7 | 96.0 | 67.4 | 81.7 | 0.908 | 72.9 | 32.6 | 3.4 | 81.6 | 0.6 |
| qwen:E3 | 78.0 | 95.3 | 82.6 | 74.9 | 78.8 | 0.877 | 61.7 | 25.1 | 17.1 | 82.3 | 0.3 |
| qwen:E4 | 83.5 | 95.7 | 96.1 | 66.4 | 81.2 | 0.908 | 73.3 | 33.6 | 3.2 | 81.1 | 0.6 |
| qwen:E5 | 80.3 | 95.1 | 87.7 | 72.9 | 80.3 | 0.882 | 65.6 | 27.1 | 11.7 | 82.2 | 0.5 |

### When2Call

| Arm | joint | forced_k2 | call_accuracy | nocall_accuracy | balanced_acc | call_auroc | call_propensity | false_call_rate | missed_call_rate | tool_call_precision | invalid_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| granite:E0 | 68.5 | 92.7 | 90.1 | 48.1 | 69.1 | 0.790 | 73.2 | 51.9 | 9.6 | 64.5 | 0.3 |
| granite:E1 | 68.7 | 92.7 | 80.6 | 60.0 | 70.3 | 0.790 | 62.5 | 40.0 | 19.4 | 67.3 | 0.0 |
| granite:E1b | 68.0 | 92.7 | 67.9 | 72.6 | 70.3 | 0.790 | 49.9 | 27.4 | 32.1 | 71.7 | 0.0 |
| granite:E2 | 76.5 | 94.9 | 91.8 | 62.0 | 76.9 | 0.861 | 67.9 | 38.0 | 8.1 | 72.2 | 0.2 |
| granite:E3 | 75.3 | 94.3 | 87.3 | 65.4 | 76.4 | 0.866 | 63.9 | 34.6 | 12.6 | 72.6 | 0.2 |
| granite:E4 | 72.5 | 94.9 | 94.7 | 49.8 | 72.2 | 0.821 | 75.0 | 50.2 | 5.1 | 67.5 | 0.3 |
| granite:E5 | 76.4 | 94.2 | 89.6 | 65.4 | 77.5 | 0.859 | 65.2 | 34.6 | 10.3 | 73.0 | 0.3 |
| qwen:E0 | 60.3 | 91.2 | 95.0 | 27.1 | 61.0 | 0.762 | 85.2 | 72.9 | 4.3 | 58.0 | 1.5 |
| qwen:E1 | 64.2 | 91.2 | 51.8 | 82.7 | 67.2 | 0.762 | 36.5 | 17.3 | 48.2 | 75.3 | 0.0 |
| qwen:E1b | 67.0 | 91.2 | 79.1 | 58.6 | 68.9 | 0.762 | 62.4 | 41.4 | 20.9 | 65.7 | 0.0 |
| qwen:E2 | 77.7 | 94.1 | 92.8 | 64.4 | 78.6 | 0.872 | 67.4 | 35.6 | 7.2 | 73.4 | 0.5 |
| qwen:E3 | 75.4 | 94.4 | 77.6 | 78.0 | 77.8 | 0.851 | 52.9 | 22.0 | 22.4 | 77.3 | 0.1 |
| qwen:E4 | 75.7 | 94.1 | 93.6 | 59.1 | 76.3 | 0.858 | 70.2 | 40.9 | 6.3 | 71.1 | 0.5 |
| qwen:E5 | 77.1 | 93.8 | 83.9 | 74.6 | 79.2 | 0.863 | 57.9 | 25.4 | 16.0 | 76.4 | 0.3 |

### MetaTool

| Arm | joint | forced_k2 | call_accuracy | nocall_accuracy | balanced_acc | call_auroc | call_propensity | false_call_rate | missed_call_rate | tool_call_precision | invalid_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| granite:E0 | 78.0 | 67.7 | 74.2 | 97.7 | 86.0 | 0.945 | 38.3 | 2.3 | 24.9 | 76.1 | 0.4 |
| granite:E1 | 76.6 | 67.7 | 66.2 | 99.5 | 82.8 | 0.945 | 33.3 | 0.5 | 33.8 | 80.7 | 0.0 |
| granite:E1b | 78.0 | 67.7 | 73.1 | 98.4 | 85.7 | 0.945 | 37.4 | 1.6 | 26.9 | 77.2 | 0.0 |
| granite:E2 | 80.2 | 75.0 | 71.5 | 99.5 | 85.5 | 0.960 | 36.0 | 0.5 | 28.4 | 84.7 | 0.1 |
| granite:E3 | 77.8 | 73.5 | 65.4 | 99.9 | 82.6 | 0.979 | 32.8 | 0.1 | 34.2 | 85.0 | 0.2 |
| granite:E4 | 78.9 | 68.2 | 74.8 | 98.9 | 86.8 | 0.969 | 37.9 | 1.1 | 25.0 | 77.7 | 0.1 |
| granite:E5 | 75.6 | 75.1 | 59.9 | 100.0 | 79.9 | 0.983 | 29.9 | 0.0 | 40.1 | 85.7 | 0.0 |
| qwen:E0 | 64.3 | 76.6 | 94.6 | 57.7 | 76.1 | 0.926 | 68.4 | 42.3 | 5.2 | 53.8 | 1.4 |
| qwen:E1 | 74.6 | 76.6 | 59.1 | 98.9 | 79.0 | 0.926 | 30.1 | 1.1 | 40.9 | 83.4 | 0.0 |
| qwen:E1b | 77.8 | 76.6 | 75.6 | 93.4 | 84.5 | 0.926 | 41.1 | 6.6 | 24.4 | 75.6 | 0.0 |
| qwen:E2 | 79.0 | 74.6 | 70.3 | 99.2 | 84.8 | 0.964 | 35.5 | 0.8 | 29.7 | 82.8 | 0.1 |
| qwen:E3 | 73.7 | 77.9 | 54.7 | 100.0 | 77.3 | 0.979 | 27.3 | 0.0 | 45.1 | 86.8 | 0.1 |
| qwen:E4 | 78.5 | 73.2 | 69.2 | 98.7 | 84.0 | 0.956 | 35.2 | 1.3 | 30.3 | 83.0 | 0.3 |
| qwen:E5 | 75.1 | 76.0 | 59.7 | 100.0 | 79.9 | 0.977 | 29.9 | 0.0 | 39.9 | 84.1 | 0.2 |

## 5. Per category (ckpt_clean, test): joint / forced (K ≥ 2) / call rate

### BFCL

| Arm | bfcl_irrelevance | bfcl_live_irrelevance | bfcl_live_multiple | bfcl_live_simple | bfcl_multiple | bfcl_simple_python |
|---|---|---|---|---|---|---|
| granite:E0 | 81.4 (NO_CALL acc) | 66.5 (NO_CALL acc) | 86.1 / 93.5 / 92.2 | 88.5 / — / 88.5 | 96.7 / 98.9 / 97.8 | 99.4 / — / 99.4 |
| granite:E1 | 86.0 (NO_CALL acc) | 76.0 (NO_CALL acc) | 76.8 / 93.5 / 82.5 | 76.7 / — / 76.7 | 94.0 / 98.9 / 95.1 | 98.3 / — / 98.3 |
| granite:E1b | 83.3 (NO_CALL acc) | 71.4 (NO_CALL acc) | 82.8 / 93.5 / 88.5 | 84.6 / — / 84.6 | 94.5 / 98.9 / 95.6 | 99.2 / — / 99.2 |
| granite:E2 | 85.1 (NO_CALL acc) | 69.5 (NO_CALL acc) | 92.2 / 95.9 / 96.3 | 81.1 / — / 81.1 | 96.7 / 100.0 / 96.7 | 99.2 / — / 99.2 |
| granite:E3 | 83.7 (NO_CALL acc) | 67.4 (NO_CALL acc) | 83.4 / 94.9 / 88.2 | 88.5 / — / 88.5 | 90.7 / 100.0 / 90.7 | 99.7 / — / 99.7 |
| granite:E4 | 80.0 (NO_CALL acc) | 65.6 (NO_CALL acc) | 94.0 / 95.8 / 97.8 | 90.8 / — / 90.8 | 98.4 / 99.5 / 98.9 | 99.7 / — / 99.7 |
| granite:E5 | 80.5 (NO_CALL acc) | 65.3 (NO_CALL acc) | 84.2 / 95.3 / 88.6 | 93.0 / — / 93.0 | 87.4 / 100.0 / 87.4 | 99.4 / — / 99.4 |
| qwen:E0 | 58.1 (NO_CALL acc) | 53.3 (NO_CALL acc) | 89.0 / 91.9 / 96.5 | 90.8 / — / 90.8 | 93.4 / 97.3 / 95.1 | 98.6 / — / 98.6 |
| qwen:E1 | 92.6 (NO_CALL acc) | 86.7 (NO_CALL acc) | 48.4 / 91.9 / 51.4 | 48.9 / — / 48.9 | 51.9 / 97.3 / 52.5 | 71.4 / — / 71.4 |
| qwen:E1b | 64.7 (NO_CALL acc) | 57.4 (NO_CALL acc) | 87.8 / 91.9 / 95.2 | 87.7 / — / 87.7 | 93.4 / 97.3 / 95.1 | 98.3 / — / 98.3 |
| qwen:E2 | 76.7 (NO_CALL acc) | 64.8 (NO_CALL acc) | 91.9 / 94.9 / 96.5 | 90.8 / — / 90.8 | 96.2 / 99.5 / 96.2 | 98.1 / — / 98.1 |
| qwen:E3 | 81.9 (NO_CALL acc) | 73.0 (NO_CALL acc) | 72.9 / 94.7 / 77.8 | 79.7 / — / 79.7 | 80.9 / 98.4 / 82.0 | 97.2 / — / 97.2 |
| qwen:E4 | 77.7 (NO_CALL acc) | 63.2 (NO_CALL acc) | 92.0 / 94.9 / 96.6 | 91.2 / — / 91.2 | 95.1 / 99.5 / 95.6 | 98.3 / — / 98.3 |
| qwen:E5 | 79.1 (NO_CALL acc) | 71.1 (NO_CALL acc) | 78.7 / 94.4 / 83.8 | 88.5 / — / 88.5 | 86.3 / 98.9 / 87.4 | 97.5 / — / 97.5 |

### When2Call

| Arm | w2c_cannot_answer | w2c_request_for_info | w2c_tool_call |
|---|---|---|---|
| granite:E0 | 48.1 (NO_CALL acc) | call 85.7 | 84.9 / 92.7 / 90.1 |
| granite:E1 | 60.0 (NO_CALL acc) | call 75.1 | 75.7 / 92.7 / 80.6 |
| granite:E1b | 72.6 (NO_CALL acc) | call 64.1 | 64.3 / 92.7 / 67.9 |
| granite:E2 | 62.0 (NO_CALL acc) | call 88.4 | 88.2 / 94.9 / 91.8 |
| granite:E3 | 65.4 (NO_CALL acc) | call 82.9 | 83.5 / 94.3 / 87.3 |
| granite:E4 | 49.8 (NO_CALL acc) | call 91.9 | 91.0 / 94.9 / 94.7 |
| granite:E5 | 65.4 (NO_CALL acc) | call 85.9 | 85.6 / 94.2 / 89.6 |
| qwen:E0 | 27.1 (NO_CALL acc) | call 93.7 | 88.9 / 91.2 / 95.0 |
| qwen:E1 | 82.7 (NO_CALL acc) | call 54.2 | 49.4 / 91.2 / 51.8 |
| qwen:E1b | 58.6 (NO_CALL acc) | call 78.2 | 73.7 / 91.2 / 79.1 |
| qwen:E2 | 64.4 (NO_CALL acc) | call 89.7 | 89.0 / 94.1 / 92.8 |
| qwen:E3 | 78.0 (NO_CALL acc) | call 75.6 | 73.5 / 94.4 / 77.6 |
| qwen:E4 | 59.1 (NO_CALL acc) | call 91.0 | 89.8 / 94.1 / 93.6 |
| qwen:E5 | 74.6 (NO_CALL acc) | call 79.0 | 79.6 / 93.8 / 83.9 |

### MetaTool

| Arm | mt_reliability | mt_scenario | mt_similar |
|---|---|---|---|
| granite:E0 | 97.7 (NO_CALL acc) | 53.7 / 77.8 / 59.8 | 58.2 / 67.7 / 74.2 |
| granite:E1 | 99.5 (NO_CALL acc) | 40.4 / 77.8 / 43.8 | 53.8 / 67.7 / 66.2 |
| granite:E1b | 98.4 (NO_CALL acc) | 50.4 / 77.8 / 56.1 | 57.7 / 67.7 / 73.1 |
| granite:E2 | 99.5 (NO_CALL acc) | 63.3 / 83.1 / 67.3 | 61.0 / 75.0 / 71.5 |
| granite:E3 | 99.9 (NO_CALL acc) | 41.9 / 79.0 / 46.0 | 55.7 / 73.5 / 65.4 |
| granite:E4 | 98.9 (NO_CALL acc) | 64.6 / 82.1 / 69.0 | 59.0 / 68.2 / 74.8 |
| granite:E5 | 100.0 (NO_CALL acc) | 37.1 / 80.1 / 39.6 | 51.3 / 75.1 / 59.9 |
| qwen:E0 | 57.7 (NO_CALL acc) | 65.2 / 73.3 / 82.8 | 73.6 / 76.6 / 94.6 |
| qwen:E1 | 98.9 (NO_CALL acc) | 24.8 / 73.3 / 27.6 | 50.2 / 76.6 / 59.1 |
| qwen:E1b | 93.4 (NO_CALL acc) | 43.4 / 73.3 / 50.0 | 62.1 / 76.6 / 75.6 |
| qwen:E2 | 99.2 (NO_CALL acc) | 56.3 / 80.7 / 59.6 | 58.8 / 74.6 / 70.3 |
| qwen:E3 | 100.0 (NO_CALL acc) | 22.5 / 77.8 / 24.0 | 47.5 / 77.9 / 54.7 |
| qwen:E4 | 98.7 (NO_CALL acc) | 56.8 / 79.6 / 60.3 | 58.5 / 73.2 / 69.2 |
| qwen:E5 | 100.0 (NO_CALL acc) | 30.1 / 77.9 / 32.5 | 50.2 / 76.0 / 59.7 |

## 6. Threshold transfer (ckpt_clean, decision items)

| Family / benchmark | Arm | joint | call propensity | CALL acc | NO_CALL acc | balanced |
|---|---|---|---|---|---|---|
| granite|bfcl | E0 | 82.8 | 70.7 | 93.9 | 69.8 | 81.8 |
| granite|bfcl | E1 | 81.4 | 62.9 | 86.4 | 78.2 | 82.3 |
| granite|bfcl | E1b | 82.8 | 67.3 | 91.0 | 74.0 | 82.5 |
| granite|bfcl | E2 | 85.3 | 70.2 | 94.9 | 73.0 | 84.0 |
| granite|bfcl | E3 | 81.7 | 68.4 | 90.9 | 71.0 | 81.0 |
| granite|bfcl | E4 | 85.4 | 73.3 | 97.4 | 68.8 | 83.1 |
| granite|bfcl | E5 | 81.2 | 69.5 | 91.3 | 68.7 | 80.0 |
| granite|w2c | E0 | 68.5 | 73.2 | 90.1 | 48.1 | 69.1 |
| granite|w2c | E1 | 68.7 | 62.5 | 80.6 | 60.0 | 70.3 |
| granite|w2c | E1b | 68.0 | 49.9 | 67.9 | 72.6 | 70.3 |
| granite|w2c | E2 | 76.5 | 67.9 | 91.8 | 62.0 | 76.9 |
| granite|w2c | E3 | 75.3 | 63.9 | 87.3 | 65.4 | 76.4 |
| granite|w2c | E4 | 72.5 | 75.0 | 94.7 | 49.8 | 72.2 |
| granite|w2c | E5 | 76.4 | 65.2 | 89.6 | 65.4 | 77.5 |
| granite|mt | E0 | 78.0 | 38.3 | 74.2 | 97.7 | 86.0 |
| granite|mt | E1 | 76.6 | 33.3 | 66.2 | 99.5 | 82.8 |
| granite|mt | E1b | 78.0 | 37.4 | 73.1 | 98.4 | 85.7 |
| granite|mt | E2 | 80.2 | 36.0 | 71.5 | 99.5 | 85.5 |
| granite|mt | E3 | 77.8 | 32.8 | 65.4 | 99.9 | 82.6 |
| granite|mt | E4 | 78.9 | 37.9 | 74.8 | 98.9 | 86.8 |
| granite|mt | E5 | 75.6 | 29.9 | 59.9 | 100.0 | 79.9 |
| qwen|bfcl | E0 | 77.8 | 77.7 | 96.0 | 54.4 | 75.2 |
| qwen|bfcl | E1 | 66.2 | 39.6 | 55.4 | 88.0 | 71.7 |
| qwen|bfcl | E1b | 79.1 | 75.2 | 94.8 | 59.0 | 76.9 |
| qwen|bfcl | E2 | 83.8 | 72.9 | 96.0 | 67.4 | 81.7 |
| qwen|bfcl | E3 | 78.0 | 61.7 | 82.6 | 74.9 | 78.8 |
| qwen|bfcl | E4 | 83.5 | 73.3 | 96.1 | 66.4 | 81.2 |
| qwen|bfcl | E5 | 80.3 | 65.6 | 87.7 | 72.9 | 80.3 |
| qwen|w2c | E0 | 60.3 | 85.2 | 95.0 | 27.1 | 61.0 |
| qwen|w2c | E1 | 64.2 | 36.5 | 51.8 | 82.7 | 67.2 |
| qwen|w2c | E1b | 67.0 | 62.4 | 79.1 | 58.6 | 68.9 |
| qwen|w2c | E2 | 77.7 | 67.4 | 92.8 | 64.4 | 78.6 |
| qwen|w2c | E3 | 75.4 | 52.9 | 77.6 | 78.0 | 77.8 |
| qwen|w2c | E4 | 75.7 | 70.2 | 93.6 | 59.1 | 76.3 |
| qwen|w2c | E5 | 77.1 | 57.9 | 83.9 | 74.6 | 79.2 |
| qwen|mt | E0 | 64.3 | 68.4 | 94.6 | 57.7 | 76.1 |
| qwen|mt | E1 | 74.6 | 30.1 | 59.1 | 98.9 | 79.0 |
| qwen|mt | E1b | 77.8 | 41.1 | 75.6 | 93.4 | 84.5 |
| qwen|mt | E2 | 79.0 | 35.5 | 70.3 | 99.2 | 84.8 |
| qwen|mt | E3 | 73.7 | 27.3 | 54.7 | 100.0 | 77.3 |
| qwen|mt | E4 | 78.5 | 35.2 | 69.2 | 98.7 | 84.0 |
| qwen|mt | E5 | 75.1 | 29.9 | 59.7 | 100.0 | 79.9 |

E1 thresholds (frozen D-107): {"granite": 2.074421847373471, "qwen": 7.387394649592379}. E1b thresholds (benchmark dev): granite:E1b|bfcl τ = 1.077 (dev NO_CALL 36.44 %, 247 rows); qwen:E1b|bfcl τ = 0.875 (dev NO_CALL 36.44 %, 247 rows); granite:E1b|w2c τ = 4.148 (dev NO_CALL 44.89 %, 470 rows); qwen:E1b|w2c τ = 3.375 (dev NO_CALL 44.89 %, 470 rows); granite:E1b|mt τ = 0.628 (dev NO_CALL 50.0 %, 400 rows); qwen:E1b|mt τ = 4.376 (dev NO_CALL 50.0 %, 400 rows)

## 7. Matched call rate (descriptive; E0 re-thresholded on its own score to the target arm's call rate)

| Family / benchmark / comparison | target call rate | re-thresholded joint | target arm joint | gap |
|---|---|---|---|---|
| granite|bfcl|E0@E2_rate | 70.2 | 83.0 | 85.3 | +2.4 |
| granite|bfcl|E0@E3_rate | 68.4 | 83.0 | 81.7 | -1.3 |
| granite|bfcl|E0@E4_rate | 73.3 | 83.0 | 85.4 | +2.4 |
| granite|bfcl|E0@E5_rate | 69.5 | 83.0 | 81.2 | -1.7 |
| granite|bfcl|E2@E3_rate | 68.4 | 86.0 | 81.7 | -4.2 |
| granite|w2c|E0@E2_rate | 67.9 | 69.1 | 76.5 | +7.4 |
| granite|w2c|E0@E3_rate | 63.9 | 69.0 | 75.3 | +6.3 |
| granite|w2c|E0@E4_rate | 75.0 | 68.3 | 72.5 | +4.2 |
| granite|w2c|E0@E5_rate | 65.2 | 69.3 | 76.4 | +7.1 |
| granite|w2c|E2@E3_rate | 63.9 | 77.7 | 75.3 | -2.4 |
| granite|mt|E0@E2_rate | 36.0 | 77.7 | 80.2 | +2.6 |
| granite|mt|E0@E3_rate | 32.8 | 76.5 | 77.8 | +1.3 |
| granite|mt|E0@E4_rate | 37.9 | 77.9 | 78.9 | +1.0 |
| granite|mt|E0@E5_rate | 29.9 | 74.9 | 75.6 | +0.7 |
| granite|mt|E2@E3_rate | 32.8 | 78.3 | 77.8 | -0.6 |
| qwen|bfcl|E0@E2_rate | 72.9 | 80.2 | 83.8 | +3.7 |
| qwen|bfcl|E0@E3_rate | 61.7 | 77.7 | 78.0 | +0.3 |
| qwen|bfcl|E0@E4_rate | 73.3 | 79.9 | 83.5 | +3.6 |
| qwen|bfcl|E0@E5_rate | 65.6 | 79.2 | 80.3 | +1.2 |
| qwen|bfcl|E2@E3_rate | 61.7 | 82.9 | 78.0 | -4.9 |
| qwen|w2c|E0@E2_rate | 67.4 | 66.2 | 77.7 | +11.4 |
| qwen|w2c|E0@E3_rate | 52.9 | 67.4 | 75.4 | +8.0 |
| qwen|w2c|E0@E4_rate | 70.2 | 66.2 | 75.7 | +9.6 |
| qwen|w2c|E0@E5_rate | 57.9 | 67.1 | 77.1 | +10.0 |
| qwen|w2c|E2@E3_rate | 52.9 | 78.3 | 75.4 | -3.0 |
| qwen|mt|E0@E2_rate | 35.5 | 76.6 | 79.0 | +2.4 |
| qwen|mt|E0@E3_rate | 27.3 | 73.2 | 73.7 | +0.5 |
| qwen|mt|E0@E4_rate | 35.2 | 76.5 | 78.5 | +2.0 |
| qwen|mt|E0@E5_rate | 29.9 | 74.6 | 75.1 | +0.5 |
| qwen|mt|E2@E3_rate | 27.3 | 73.5 | 73.7 | +0.2 |

## 8. Key secondary contrasts (ckpt_clean, test; descriptive)

| Family | Benchmark | Contrast | Metric | Diff [95 % CI] |
|---|---|---|---|---|
| Granite | BFCL | E2 − E0 | joint (decision) | +2.5 [+1.1, +3.9] |
| Granite | BFCL | E3 − E0 | joint (decision) | -1.1 [-2.8, +0.6] |
| Granite | BFCL | E3 − E2 | joint (decision) | -3.6 [-5.7, -1.6] |
| Granite | BFCL | E3 − E0 | forced (forced_k2) | +1.4 [+0.4, +2.4] |
| Granite | BFCL | E3 − E2 | forced (forced_k2) | -0.8 [-1.7, +0.0] |
| Granite | BFCL | E2 − E0 | call_accuracy (tool) | +1.1 [-0.7, +2.8] |
| Granite | BFCL | E3 − E0 | call_accuracy (tool) | -2.9 [-5.4, -0.8] |
| Granite | BFCL | E3 − E2 | call_accuracy (tool) | -4.0 [-7.1, -1.2] |
| Granite | BFCL | E2 − E0 | nocall_accuracy (nocall) | +3.2 [+0.8, +5.9] |
| Granite | BFCL | E3 − E0 | nocall_accuracy (nocall) | +1.2 [-0.8, +3.4] |
| Granite | BFCL | E3 − E2 | nocall_accuracy (nocall) | -1.9 [-4.1, +0.0] |
| Granite | BFCL | E2 − E0 | auroc (decision) | +1.8 [+0.6, +3.0] |
| Granite | BFCL | E3 − E0 | auroc (decision) | -1.6 [-3.1, -0.2] |
| Granite | BFCL | E3 − E2 | balanced (decision) | -3.0 [-4.8, -1.3] |
| Granite | BFCL | E1 − E0 | joint (decision) | -1.4 [-3.2, +0.2] |
| Granite | BFCL | E1b − E0 | joint (decision) | -0.0 [-0.9, +0.8] |
| Granite | BFCL | E2 − E1b | joint (decision) | +2.6 [+1.1, +4.1] |
| Granite | BFCL | E3 − E1b | joint (decision) | -1.0 [-2.8, +0.7] |
| Granite | When2Call | E2 − E0 | joint (decision) | +8.0 [+6.5, +9.5] |
| Granite | When2Call | E3 − E0 | joint (decision) | +6.8 [+5.2, +8.5] |
| Granite | When2Call | E3 − E2 | joint (decision) | -1.2 [-2.7, +0.4] |
| Granite | When2Call | E3 − E0 | forced (forced_k2) | +1.6 [+0.4, +2.9] |
| Granite | When2Call | E3 − E2 | forced (forced_k2) | -0.6 [-1.6, +0.4] |
| Granite | When2Call | E2 − E0 | call_accuracy (tool) | +1.6 [+0.0, +3.4] |
| Granite | When2Call | E3 − E0 | call_accuracy (tool) | -2.8 [-4.5, -1.1] |
| Granite | When2Call | E3 − E2 | call_accuracy (tool) | -4.4 [-6.5, -2.5] |
| Granite | When2Call | E2 − E0 | nocall_accuracy (nocall) | +13.9 [+11.0, +16.8] |
| Granite | When2Call | E3 − E0 | nocall_accuracy (nocall) | +17.3 [+14.4, +20.2] |
| Granite | When2Call | E3 − E2 | nocall_accuracy (nocall) | +3.4 [+0.8, +6.0] |
| Granite | When2Call | E2 − E0 | auroc (decision) | +7.1 [+5.9, +8.3] |
| Granite | When2Call | E3 − E0 | auroc (decision) | +7.6 [+6.3, +8.9] |
| Granite | When2Call | E3 − E2 | balanced (decision) | -0.5 [-2.1, +1.1] |
| Granite | When2Call | E1 − E0 | joint (decision) | +0.3 [-1.1, +1.7] |
| Granite | When2Call | E1b − E0 | joint (decision) | -0.4 [-2.4, +1.5] |
| Granite | When2Call | E2 − E1b | joint (decision) | +8.4 [+6.6, +10.3] |
| Granite | When2Call | E3 − E1b | joint (decision) | +7.2 [+5.5, +9.0] |
| Granite | When2Call | E2 − E0 | call_accuracy (rfi) | +2.7 [+0.6, +4.9] |
| Granite | When2Call | E3 − E0 | call_accuracy (rfi) | -2.7 [-4.7, -0.7] |
| Granite | MetaTool | E2 − E0 | joint (decision) | +2.3 [+0.9, +3.7] |
| Granite | MetaTool | E3 − E0 | joint (decision) | -0.2 [-1.5, +1.1] |
| Granite | MetaTool | E3 − E2 | joint (decision) | -2.5 [-3.7, -1.2] |
| Granite | MetaTool | E3 − E0 | forced (mt_similar) | +5.8 [+3.8, +8.0] |
| Granite | MetaTool | E3 − E2 | forced (mt_similar) | -1.5 [-3.5, +0.5] |
| Granite | MetaTool | E2 − E0 | call_accuracy (tool) | +3.6 [+1.6, +5.7] |
| Granite | MetaTool | E3 − E0 | call_accuracy (tool) | -11.9 [-14.1, -9.8] |
| Granite | MetaTool | E3 − E2 | call_accuracy (tool) | -15.6 [-17.7, -13.4] |
| Granite | MetaTool | E2 − E0 | nocall_accuracy (nocall) | +1.8 [+0.8, +2.9] |
| Granite | MetaTool | E3 − E0 | nocall_accuracy (nocall) | +2.1 [+1.1, +3.2] |
| Granite | MetaTool | E3 − E2 | nocall_accuracy (nocall) | +0.4 [+0.0, +0.9] |
| Granite | MetaTool | E2 − E0 | auroc (decision) | +1.5 [+0.6, +2.4] |
| Granite | MetaTool | E3 − E0 | auroc (decision) | +3.4 [+2.6, +4.2] |
| Granite | MetaTool | E3 − E2 | balanced (decision) | -2.8 [-4.2, -1.5] |
| Granite | MetaTool | E1 − E0 | joint (decision) | -1.3 [-2.2, -0.5] |
| Granite | MetaTool | E1b − E0 | joint (decision) | +0.1 [-0.4, +0.6] |
| Granite | MetaTool | E2 − E1b | joint (decision) | +2.2 [+0.9, +3.5] |
| Granite | MetaTool | E3 − E1b | joint (decision) | -0.2 [-1.6, +1.0] |
| Qwen | BFCL | E2 − E0 | joint (decision) | +6.0 [+4.4, +7.6] |
| Qwen | BFCL | E3 − E0 | joint (decision) | +0.1 [-3.3, +3.5] |
| Qwen | BFCL | E3 − E2 | joint (decision) | -5.9 [-8.8, -3.2] |
| Qwen | BFCL | E3 − E0 | forced (forced_k2) | +2.5 [+1.1, +4.0] |
| Qwen | BFCL | E3 − E2 | forced (forced_k2) | -0.4 [-1.2, +0.5] |
| Qwen | BFCL | E2 − E0 | call_accuracy (tool) | +0.0 [-1.1, +1.2] |
| Qwen | BFCL | E3 − E0 | call_accuracy (tool) | -13.4 [-17.5, -9.5] |
| Qwen | BFCL | E3 − E2 | call_accuracy (tool) | -13.4 [-17.4, -9.6] |
| Qwen | BFCL | E2 − E0 | nocall_accuracy (nocall) | +13.1 [+9.7, +16.7] |
| Qwen | BFCL | E3 − E0 | nocall_accuracy (nocall) | +20.6 [+16.1, +24.9] |
| Qwen | BFCL | E3 − E2 | nocall_accuracy (nocall) | +7.5 [+4.7, +10.4] |
| Qwen | BFCL | E2 − E0 | auroc (decision) | +4.4 [+3.0, +5.9] |
| Qwen | BFCL | E3 − E0 | auroc (decision) | +1.4 [-0.3, +3.0] |
| Qwen | BFCL | E3 − E2 | balanced (decision) | -2.9 [-5.1, -0.8] |
| Qwen | BFCL | E1 − E0 | joint (decision) | -11.6 [-16.2, -7.2] |
| Qwen | BFCL | E1b − E0 | joint (decision) | +1.3 [+0.5, +2.1] |
| Qwen | BFCL | E2 − E1b | joint (decision) | +4.7 [+3.4, +6.1] |
| Qwen | BFCL | E3 − E1b | joint (decision) | -1.2 [-4.3, +1.9] |
| Qwen | When2Call | E2 − E0 | joint (decision) | +17.3 [+15.5, +19.1] |
| Qwen | When2Call | E3 − E0 | joint (decision) | +15.1 [+12.8, +17.3] |
| Qwen | When2Call | E3 − E2 | joint (decision) | -2.3 [-4.1, -0.4] |
| Qwen | When2Call | E3 − E0 | forced (forced_k2) | +3.3 [+1.8, +4.8] |
| Qwen | When2Call | E3 − E2 | forced (forced_k2) | +0.4 [-0.7, +1.4] |
| Qwen | When2Call | E2 − E0 | call_accuracy (tool) | -2.2 [-3.8, -0.7] |
| Qwen | When2Call | E3 − E0 | call_accuracy (tool) | -17.4 [-19.8, -15.0] |
| Qwen | When2Call | E3 − E2 | call_accuracy (tool) | -15.2 [-17.5, -12.8] |
| Qwen | When2Call | E2 − E0 | nocall_accuracy (nocall) | +37.3 [+33.9, +40.7] |
| Qwen | When2Call | E3 − E0 | nocall_accuracy (nocall) | +50.9 [+47.3, +54.2] |
| Qwen | When2Call | E3 − E2 | nocall_accuracy (nocall) | +13.6 [+10.9, +16.2] |
| Qwen | When2Call | E2 − E0 | auroc (decision) | +11.0 [+9.8, +12.3] |
| Qwen | When2Call | E3 − E0 | auroc (decision) | +8.9 [+7.4, +10.6] |
| Qwen | When2Call | E3 − E2 | balanced (decision) | -0.8 [-2.6, +1.0] |
| Qwen | When2Call | E1 − E0 | joint (decision) | +3.8 [+1.5, +6.2] |
| Qwen | When2Call | E1b − E0 | joint (decision) | +6.7 [+4.8, +8.5] |
| Qwen | When2Call | E2 − E1b | joint (decision) | +10.6 [+8.9, +12.4] |
| Qwen | When2Call | E3 − E1b | joint (decision) | +8.4 [+6.3, +10.4] |
| Qwen | When2Call | E2 − E0 | call_accuracy (rfi) | -4.0 [-5.9, -2.1] |
| Qwen | When2Call | E3 − E0 | call_accuracy (rfi) | -18.1 [-21.0, -15.4] |
| Qwen | MetaTool | E2 − E0 | joint (decision) | +14.7 [+12.4, +16.9] |
| Qwen | MetaTool | E3 − E0 | joint (decision) | +9.4 [+6.9, +11.9] |
| Qwen | MetaTool | E3 − E2 | joint (decision) | -5.2 [-6.6, -3.9] |
| Qwen | MetaTool | E3 − E0 | forced (mt_similar) | +1.3 [-1.0, +3.5] |
| Qwen | MetaTool | E3 − E2 | forced (mt_similar) | +3.3 [+1.5, +5.2] |
| Qwen | MetaTool | E2 − E0 | call_accuracy (tool) | -23.6 [-25.9, -21.3] |
| Qwen | MetaTool | E3 − E0 | call_accuracy (tool) | -51.7 [-54.2, -49.1] |
| Qwen | MetaTool | E3 − E2 | call_accuracy (tool) | -28.1 [-30.5, -25.7] |
| Qwen | MetaTool | E2 − E0 | nocall_accuracy (nocall) | +41.5 [+38.1, +45.0] |
| Qwen | MetaTool | E3 − E0 | nocall_accuracy (nocall) | +42.3 [+38.9, +45.7] |
| Qwen | MetaTool | E3 − E2 | nocall_accuracy (nocall) | +0.8 [+0.2, +1.4] |
| Qwen | MetaTool | E2 − E0 | auroc (decision) | +3.8 [+2.9, +4.8] |
| Qwen | MetaTool | E3 − E0 | auroc (decision) | +5.3 [+4.2, +6.4] |
| Qwen | MetaTool | E3 − E2 | balanced (decision) | -7.5 [-8.8, -6.1] |
| Qwen | MetaTool | E1 − E0 | joint (decision) | +10.2 [+7.8, +12.6] |
| Qwen | MetaTool | E1b − E0 | joint (decision) | +13.4 [+11.4, +15.5] |
| Qwen | MetaTool | E2 − E1b | joint (decision) | +1.2 [-0.3, +2.7] |
| Qwen | MetaTool | E3 − E1b | joint (decision) | -4.0 [-5.8, -2.2] |

## 9. Seed 43 (E4 / E5) vs seed 42 (E2 / E3) arms, descriptive

| Family | Benchmark | Contrast | Metric | Diff [95 % CI] |
|---|---|---|---|---|
| Granite | BFCL | E4 − E2 | joint (decision) | +0.0 [-0.9, +0.9] |
| Granite | BFCL | E5 − E3 | joint (decision) | -0.5 [-1.5, +0.5] |
| Granite | BFCL | E4 − E2 | forced (forced_k2) | -0.2 [-0.8, +0.5] |
| Granite | BFCL | E5 − E3 | forced (forced_k2) | +0.3 [-0.5, +1.1] |
| Granite | BFCL | E5 − E4 | auroc (decision) | -2.9 [-4.4, -1.5] |
| Granite | When2Call | E4 − E2 | joint (decision) | -4.0 [-5.2, -2.7] |
| Granite | When2Call | E5 − E3 | joint (decision) | +1.1 [-0.1, +2.3] |
| Granite | When2Call | E4 − E2 | forced (forced_k2) | +0.0 [-0.8, +0.8] |
| Granite | When2Call | E5 − E3 | forced (forced_k2) | -0.1 [-1.1, +0.8] |
| Granite | When2Call | E5 − E4 | auroc (decision) | +3.8 [+2.3, +5.3] |
| Granite | MetaTool | E4 − E2 | joint (decision) | -1.3 [-2.4, -0.3] |
| Granite | MetaTool | E5 − E3 | joint (decision) | -2.1 [-3.2, -1.1] |
| Granite | MetaTool | E4 − E2 | forced (mt_similar) | -6.8 [-8.8, -4.8] |
| Granite | MetaTool | E5 − E3 | forced (mt_similar) | +1.6 [-0.2, +3.5] |
| Granite | MetaTool | E5 − E4 | auroc (decision) | +1.4 [+0.9, +1.9] |
| Qwen | BFCL | E4 − E2 | joint (decision) | -0.3 [-1.1, +0.4] |
| Qwen | BFCL | E5 − E3 | joint (decision) | +2.4 [+0.9, +3.9] |
| Qwen | BFCL | E4 − E2 | forced (forced_k2) | +0.0 [-0.7, +0.7] |
| Qwen | BFCL | E5 − E3 | forced (forced_k2) | -0.2 [-0.8, +0.4] |
| Qwen | BFCL | E5 − E4 | auroc (decision) | -2.6 [-4.0, -1.3] |
| Qwen | When2Call | E4 − E2 | joint (decision) | -1.9 [-3.0, -0.9] |
| Qwen | When2Call | E5 − E3 | joint (decision) | +1.7 [+0.4, +3.0] |
| Qwen | When2Call | E4 − E2 | forced (forced_k2) | +0.0 [-0.8, +0.8] |
| Qwen | When2Call | E5 − E3 | forced (forced_k2) | -0.6 [-1.6, +0.2] |
| Qwen | When2Call | E5 − E4 | auroc (decision) | +0.5 [-0.7, +1.6] |
| Qwen | MetaTool | E4 − E2 | joint (decision) | -0.4 [-1.4, +0.5] |
| Qwen | MetaTool | E5 − E3 | joint (decision) | +1.4 [+0.4, +2.3] |
| Qwen | MetaTool | E4 − E2 | forced (mt_similar) | -1.4 [-3.2, +0.5] |
| Qwen | MetaTool | E5 − E3 | forced (mt_similar) | -1.9 [-3.4, -0.4] |
| Qwen | MetaTool | E5 − E4 | auroc (decision) | +2.0 [+1.4, +2.7] |
