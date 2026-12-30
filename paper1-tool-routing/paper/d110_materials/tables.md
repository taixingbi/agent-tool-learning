# D-110 manuscript-ready tables

Generated from `results/D110_analysis.json` (the registered analysis) and `results/D110_phasec.json` (exploratory). Do not edit by hand.

NO_CALL items in both sets are gold-removed candidate lists. All accuracies are percentages; differences are percentage points with a 95 % cluster-bootstrap CI (10,000 resamples).

## Table 1. Registered primary contrasts (Holm over 24)

| Dataset | Family | Contrast | Δ [95 % CI] | Holm p | Class |
|---|---|---|---|---|---|
| apibank | Qwen2.5-1.5B | H1: SFT+τ − base+τ, joint@0.5 | +11.8 [+9.8, +14.0] | <0.001 | supported |
| apibank | Qwen2.5-1.5B | H2: HN − SFT, missed calls | +32.8 [+28.7, +37.2] | <0.001 | supported |
| apibank | Qwen2.5-1.5B | H3: SFT − HN at 10 % NO_CALL | +25.8 [+22.2, +29.6] | <0.001 | supported |
| apibank | Qwen2.5-1.5B | H3: HN − SFT at 90 % NO_CALL | +10.1 [+7.5, +12.7] | <0.001 | supported |
| apibank | Granite 3.1 2B | H1: SFT+τ − base+τ, joint@0.5 | +12.5 [+10.2, +14.9] | <0.001 | supported |
| apibank | Granite 3.1 2B | H2: HN − SFT, missed calls | +8.9 [+5.2, +12.8] | <0.001 | supported |
| apibank | Granite 3.1 2B | H3: SFT − HN at 10 % NO_CALL | +9.8 [+6.6, +13.1] | <0.001 | supported |
| apibank | Granite 3.1 2B | H3: HN − SFT at 90 % NO_CALL | -4.0 [-5.7, -2.4] | <0.001 | not supported (significant, opposite direction) |
| apibank | OLMo 2 7B | H1: SFT+τ − base+τ, joint@0.5 | +11.8 [+9.8, +13.8] | <0.001 | supported |
| apibank | OLMo 2 7B | H2: HN − SFT, missed calls | +23.8 [+19.6, +28.2] | <0.001 | supported |
| apibank | OLMo 2 7B | H3: SFT − HN at 10 % NO_CALL | +19.3 [+15.4, +23.3] | <0.001 | supported |
| apibank | OLMo 2 7B | H3: HN − SFT at 90 % NO_CALL | +4.8 [+2.5, +7.1] | <0.001 | supported |
| acl7 | Qwen2.5-1.5B | H1: SFT+τ − base+τ, joint@0.5 | +8.9 [+6.7, +11.1] | <0.001 | supported |
| acl7 | Qwen2.5-1.5B | H2: HN − SFT, missed calls | +25.2 [+21.9, +28.6] | <0.001 | supported |
| acl7 | Qwen2.5-1.5B | H3: SFT − HN at 10 % NO_CALL | +21.4 [+18.2, +24.6] | <0.001 | supported |
| acl7 | Qwen2.5-1.5B | H3: HN − SFT at 90 % NO_CALL | +5.7 [+3.5, +7.9] | <0.001 | supported |
| acl7 | Granite 3.1 2B | H1: SFT+τ − base+τ, joint@0.5 | +10.0 [+8.1, +12.0] | <0.001 | supported |
| acl7 | Granite 3.1 2B | H2: HN − SFT, missed calls | +20.2 [+17.0, +23.4] | <0.001 | supported |
| acl7 | Granite 3.1 2B | H3: SFT − HN at 10 % NO_CALL | +18.1 [+15.0, +21.2] | <0.001 | supported |
| acl7 | Granite 3.1 2B | H3: HN − SFT at 90 % NO_CALL | +3.7 [+1.2, +6.1] | 0.004 | supported |
| acl7 | OLMo 2 7B | H1: SFT+τ − base+τ, joint@0.5 | +13.8 [+11.9, +15.7] | <0.001 | supported |
| acl7 | OLMo 2 7B | H2: HN − SFT, missed calls | +22.7 [+19.4, +26.1] | <0.001 | supported |
| acl7 | OLMo 2 7B | H3: SFT − HN at 10 % NO_CALL | +19.9 [+17.0, +23.0] | <0.001 | supported |
| acl7 | OLMo 2 7B | H3: HN − SFT at 90 % NO_CALL | +1.8 [-0.7, +4.3] | 0.168 | inconclusive |

Findings per dataset (registered rule):

- **apibank.H1**: supported (Qwen2.5-1.5B: supported, Granite 3.1 2B: supported, OLMo 2 7B: supported)
- **apibank.H2**: supported (Qwen2.5-1.5B: supported, Granite 3.1 2B: supported, OLMo 2 7B: supported)
- **apibank.H3**: partially supported (Qwen2.5-1.5B: supported (reversal), Granite 3.1 2B: not supported (no reversal; one end opposite), OLMo 2 7B: supported (reversal))
- **acl7.H1**: supported (Qwen2.5-1.5B: supported, Granite 3.1 2B: supported, OLMo 2 7B: supported)
- **acl7.H2**: supported (Qwen2.5-1.5B: supported, Granite 3.1 2B: supported, OLMo 2 7B: supported)
- **acl7.H3**: partially supported (Qwen2.5-1.5B: supported (reversal), Granite 3.1 2B: supported (reversal), OLMo 2 7B: inconclusive)

## Table 2a. Levels: API-Bank (independent; 212 dialogues)

| Family | Arm | Joint@0.5 | CALL | NO_CALL | Missed | False call | Call rate | Forced | AUROC |
|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B | base | 57.5 | 76.8 | 38.2 | 9.1 | 56.4 | 73.3 | 81.2 | 79.5 |
| Qwen2.5-1.5B | base + cal τ | 66.7 | 71.3 | 62.2 | 19.3 | 37.8 | 59.3 | 81.2 | 79.5 |
| Qwen2.5-1.5B | base + GEPA prompt (D-109) | 59.7 | 75.1 | 44.4 | 13.0 | 51.5 | 69.0 | 81.1 | 79.0 |
| Qwen2.5-1.5B | standard SFT | 77.6 | 77.8 | 77.3 | 15.3 | 20.4 | 52.4 | 89.1 | 90.8 |
| Qwen2.5-1.5B | hard-negative SFT | 69.7 | 47.5 | 91.9 | 48.1 | 7.5 | 29.6 | 80.0 | 83.3 |
| Qwen2.5-1.5B | standard SFT + τ | 78.6 | 77.1 | 80.1 | 16.3 | 19.9 | 51.8 | 89.1 | 90.8 |
| Qwen2.5-1.5B | hard-negative SFT + τ | 69.9 | 48.4 | 91.5 | 47.0 | 8.5 | 30.8 | 80.0 | 83.3 |
| Qwen2.5-1.5B | standard SFT (seed 43) | 77.4 | 75.6 | 79.2 | 16.8 | 19.4 | 51.2 | 86.1 | 89.8 |
| Qwen2.5-1.5B | hard-negative SFT (seed 43) | 73.7 | 57.0 | 90.4 | 39.0 | 8.3 | 34.6 | 85.1 | 84.9 |
| Granite 3.1 2B | base | 67.9 | 46.1 | 89.7 | 47.7 | 10.3 | 31.2 | 84.7 | 83.0 |
| Granite 3.1 2B | base + cal τ | 68.2 | 47.5 | 89.0 | 46.0 | 11.0 | 32.5 | 84.7 | 83.0 |
| Granite 3.1 2B | standard SFT | 80.7 | 72.4 | 89.0 | 21.8 | 10.5 | 44.3 | 88.3 | 91.8 |
| Granite 3.1 2B | hard-negative SFT | 73.8 | 61.9 | 85.7 | 30.7 | 12.8 | 41.0 | 87.2 | 87.9 |
| Granite 3.1 2B | standard SFT + τ | 80.8 | 72.7 | 88.8 | 21.3 | 11.2 | 44.9 | 88.3 | 91.8 |
| Granite 3.1 2B | hard-negative SFT + τ | 74.3 | 62.8 | 85.8 | 29.9 | 14.2 | 42.1 | 87.2 | 87.9 |
| Granite 3.1 2B | standard SFT (seed 43) | 83.7 | 85.8 | 81.6 | 9.3 | 17.9 | 54.3 | 92.9 | 92.6 |
| Granite 3.1 2B | hard-negative SFT (seed 43) | 73.1 | 60.1 | 86.0 | 32.6 | 13.2 | 40.3 | 86.0 | 86.4 |
| OLMo 2 7B | base | 57.4 | 73.2 | 41.6 | 8.8 | 53.4 | 71.7 | 76.8 | 78.6 |
| OLMo 2 7B | base + cal τ | 66.9 | 58.5 | 75.3 | 32.5 | 24.7 | 46.1 | 76.8 | 78.6 |
| OLMo 2 7B | standard SFT | 78.7 | 74.6 | 82.8 | 17.8 | 16.3 | 48.9 | 85.1 | 90.2 |
| OLMo 2 7B | hard-negative SFT | 71.4 | 52.3 | 90.6 | 41.6 | 8.8 | 33.3 | 83.6 | 86.5 |
| OLMo 2 7B | standard SFT + τ | 78.8 | 75.6 | 82.0 | 16.4 | 18.0 | 50.8 | 85.1 | 90.2 |
| OLMo 2 7B | hard-negative SFT + τ | 71.7 | 53.5 | 90.0 | 40.2 | 10.0 | 34.9 | 83.6 | 86.5 |

## Table 2b. Levels: ACL-7 (fresh internal; 207 requests)

| Family | Arm | Joint@0.5 | CALL | NO_CALL | Missed | False call | Call rate | Forced | AUROC |
|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B | base | 70.6 | 85.3 | 55.9 | 4.7 | 43.4 | 68.7 | 88.8 | 85.1 |
| Qwen2.5-1.5B | base + cal τ | 75.0 | 73.1 | 76.9 | 19.9 | 23.1 | 51.6 | 88.8 | 85.1 |
| Qwen2.5-1.5B | base + GEPA prompt (D-109) | 73.0 | 80.6 | 65.5 | 8.0 | 33.7 | 62.2 | 86.5 | 85.4 |
| Qwen2.5-1.5B | standard SFT | 82.1 | 91.8 | 72.3 | 2.5 | 27.2 | 62.2 | 92.8 | 95.0 |
| Qwen2.5-1.5B | hard-negative SFT | 74.2 | 67.0 | 81.4 | 27.8 | 18.4 | 45.3 | 93.4 | 87.6 |
| Qwen2.5-1.5B | standard SFT + τ | 83.9 | 89.1 | 78.6 | 6.2 | 21.4 | 57.6 | 92.8 | 95.0 |
| Qwen2.5-1.5B | hard-negative SFT + τ | 72.3 | 60.1 | 84.4 | 34.8 | 15.6 | 40.4 | 93.4 | 87.6 |
| Qwen2.5-1.5B | standard SFT (seed 43) | 82.8 | 90.8 | 74.9 | 3.6 | 25.1 | 60.6 | 92.4 | 94.9 |
| Qwen2.5-1.5B | hard-negative SFT (seed 43) | 75.5 | 71.6 | 79.3 | 23.9 | 20.7 | 48.2 | 94.6 | 87.8 |
| Granite 3.1 2B | base | 75.3 | 83.1 | 67.5 | 7.1 | 30.9 | 61.1 | 89.4 | 86.4 |
| Granite 3.1 2B | base + cal τ | 75.4 | 80.0 | 70.8 | 10.9 | 29.2 | 59.2 | 89.4 | 86.4 |
| Granite 3.1 2B | standard SFT | 82.5 | 91.7 | 73.4 | 2.8 | 26.4 | 61.8 | 93.4 | 94.5 |
| Granite 3.1 2B | hard-negative SFT | 75.4 | 70.9 | 79.8 | 22.9 | 19.3 | 48.0 | 92.9 | 88.4 |
| Granite 3.1 2B | standard SFT + τ | 85.4 | 87.2 | 83.6 | 8.8 | 16.4 | 53.8 | 93.4 | 94.5 |
| Granite 3.1 2B | hard-negative SFT + τ | 74.6 | 66.4 | 82.8 | 28.0 | 17.1 | 44.6 | 92.9 | 88.4 |
| Granite 3.1 2B | standard SFT (seed 43) | 80.9 | 92.0 | 69.8 | 1.4 | 29.8 | 64.1 | 92.6 | 94.5 |
| Granite 3.1 2B | hard-negative SFT (seed 43) | 75.7 | 71.4 | 80.1 | 22.1 | 19.6 | 48.7 | 92.6 | 88.0 |
| OLMo 2 7B | base | 67.3 | 82.6 | 51.9 | 5.4 | 44.8 | 68.8 | 86.8 | 83.9 |
| OLMo 2 7B | base + cal τ | 71.6 | 69.8 | 73.4 | 21.3 | 26.6 | 52.7 | 86.8 | 83.9 |
| OLMo 2 7B | standard SFT | 83.7 | 91.8 | 75.6 | 3.3 | 24.2 | 60.3 | 93.7 | 94.8 |
| OLMo 2 7B | hard-negative SFT | 74.6 | 69.2 | 80.1 | 26.0 | 19.6 | 46.7 | 94.0 | 87.1 |
| OLMo 2 7B | standard SFT + τ | 85.4 | 90.5 | 80.4 | 5.2 | 19.6 | 57.2 | 93.7 | 94.8 |
| OLMo 2 7B | hard-negative SFT + τ | 73.5 | 65.8 | 81.2 | 29.6 | 18.8 | 44.6 | 94.0 | 87.1 |

## Table 3. Matched call rate (deployable: τ set on calibration at its CALL share) and hidden regression versus base

| Dataset | Family | SFT − base (matched) | HN − SFT (matched) | HN − base: joint (natural) | HN − base: CALL accuracy |
|---|---|---|---|---|---|
| apibank | Qwen2.5-1.5B | +11.0 [+9.1, +13.1] | -9.0 [-10.9, -7.1] | +12.2 [+9.3, +15.0] | -29.3 [-33.9, -24.8] |
| apibank | Granite 3.1 2B | +12.0 [+10.0, +14.0] | -6.3 [-8.1, -4.5] | +5.9 [+3.5, +8.1] | +15.8 [+11.3, +20.1] |
| apibank | OLMo 2 7B | +12.9 [+10.9, +14.8] | -4.6 [-6.5, -2.6] | +14.0 [+10.6, +17.5] | -20.9 [-25.4, -16.6] |
| acl7 | Qwen2.5-1.5B | +11.0 [+8.9, +13.2] | -10.6 [-12.6, -8.6] | +3.6 [+1.3, +5.9] | -18.2 [-22.2, -14.3] |
| acl7 | Granite 3.1 2B | +9.1 [+7.1, +11.1] | -10.5 [-12.6, -8.5] | +0.1 [-2.1, +2.4] | -12.2 [-15.9, -8.5] |
| acl7 | OLMo 2 7B | +14.4 [+12.4, +16.2] | -11.9 [-13.8, -10.0] | +7.4 [+4.8, +10.0] | -13.4 [-17.4, -9.3] |

## Table 4. Mechanism: SFT − base and HN − SFT (forced-choice accuracy, AUROC, call rate)

| Dataset | Family | SFT − base forced | SFT − base AUROC | HN − SFT forced | HN − SFT AUROC | HN − SFT call rate |
|---|---|---|---|---|---|---|
| apibank | Qwen2.5-1.5B | +7.9 [+5.9, +10.0] | +11.4 [+9.9, +12.9] | -9.1 [-11.5, -6.9] | -7.6 [-8.7, -6.4] | -22.8 [-25.3, -20.3] |
| apibank | Granite 3.1 2B | +3.6 [+1.9, +5.5] | +8.9 [+7.4, +10.3] | -1.1 [-2.5, +0.2] | -3.9 [-4.8, -2.9] | -3.3 [-5.7, -1.1] |
| apibank | OLMo 2 7B | +8.3 [+5.5, +11.0] | +11.6 [+10.1, +13.0] | -1.5 [-3.2, +0.1] | -3.7 [-4.8, -2.6] | -15.7 [-17.9, -13.5] |
| acl7 | Qwen2.5-1.5B | +4.0 [+2.2, +6.0] | +9.9 [+8.5, +11.3] | +0.6 [-0.8, +2.1] | -7.4 [-8.5, -6.2] | -16.9 [-19.0, -14.9] |
| acl7 | Granite 3.1 2B | +4.0 [+2.1, +5.9] | +8.1 [+6.5, +9.7] | -0.5 [-2.2, +1.2] | -6.1 [-7.3, -5.0] | -13.8 [-15.9, -11.7] |
| acl7 | OLMo 2 7B | +6.9 [+4.7, +9.1] | +10.9 [+9.3, +12.6] | +0.2 [-1.1, +1.6] | -7.7 [-8.9, -6.5] | -13.6 [-15.9, -11.4] |

## Table 5. ACL-7 candidate-list difficulty: HN − SFT by construction

| Family | Construction | joint@0.1 | joint@0.9 | missed calls | AUROC |
|---|---|---|---|---|---|
| Qwen2.5-1.5B | rand | -42.3 [-47.5, -37.2] | -2.3 [-3.7, -0.8] | +47.3 [+41.5, +53.1] | -0.6 [-1.1, -0.2] |
| Qwen2.5-1.5B | hard | -0.4 [-3.4, +2.5] | +13.7 [+9.6, +17.9] | +3.1 [+0.5, +5.8] | +2.0 [+0.2, +3.9] |
| Granite 3.1 2B | rand | -35.7 [-40.7, -30.7] | -2.0 [-3.4, -0.4] | +39.6 [+34.1, +45.2] | -0.3 [-1.0, +0.2] |
| Granite 3.1 2B | hard | -0.5 [-3.6, +2.8] | +9.4 [+4.7, +14.1] | +0.7 [-1.4, +2.9] | +4.5 [+2.3, +6.8] |
| OLMo 2 7B | rand | -40.2 [-45.4, -35.1] | -2.3 [-3.7, -0.7] | +44.9 [+39.4, +50.7] | -0.5 [-0.9, -0.1] |
| OLMo 2 7B | hard | +0.4 [-2.7, +3.5] | +5.8 [+1.2, +10.5] | +0.5 [-2.4, +3.6] | +1.1 [-1.2, +3.4] |

## Table 6. API-Bank native lists (the dataset's own 1–4 APIs; CALL only; closest to the official setting)

| Family | Arm | Correct-tool accuracy | Forced | Missed calls |
|---|---|---|---|---|
| Qwen2.5-1.5B | R0 | 81.2 | 85.7 | 6.8 |
| Qwen2.5-1.5B | SFT | 88.0 | 92.7 | 5.5 |
| Qwen2.5-1.5B | HN | 65.9 | 80.0 | 21.8 |
| Qwen2.5-1.5B | SFTb | 86.7 | 90.2 | 4.3 |
| Qwen2.5-1.5B | HNb | 74.2 | 84.5 | 16.0 |
| Qwen2.5-1.5B | R2 | 77.4 | 83.2 | 9.5 |
| Granite 3.1 2B | R0 | 58.9 | 82.0 | 29.8 |
| Granite 3.1 2B | SFT | 73.2 | 84.7 | 12.8 |
| Granite 3.1 2B | HN | 70.7 | 83.5 | 14.8 |
| Granite 3.1 2B | SFTb | 81.2 | 87.5 | 7.3 |
| Granite 3.1 2B | HNb | 73.7 | 83.5 | 11.3 |
| OLMo 2 7B | R0 | 76.9 | 79.0 | 2.0 |
| OLMo 2 7B | SFT | 74.7 | 80.7 | 7.0 |
| OLMo 2 7B | HN | 64.2 | 80.7 | 20.8 |

## Table 7. Phase C (exploratory): full fine-tuning vs LoRA, Qwen2.5-1.5B, seed 42

| Dataset | Method | Arm | Joint@0.5 | CALL | NO_CALL | Missed | Forced | AUROC |
|---|---|---|---|---|---|---|---|---|
| apibank | lora | SFT | 77.6 | 77.8 | 77.3 | 15.3 | 89.1 | 90.8 |
| apibank | lora | HN | 69.7 | 47.5 | 91.9 | 48.1 | 80.0 | 83.3 |
| apibank | full | SFT | 79.3 | 70.8 | 87.8 | 25.2 | 92.6 | 91.8 |
| apibank | full | HN | 69.8 | 45.4 | 94.2 | 52.8 | 84.2 | 84.3 |
| apibank | lora | HN − SFT | matched-rate joint -9.0 [-10.9, -7.1]; joint gap at 10 % / 90 % NO_CALL: -25.8 / +10.1 | | | | | |
| apibank | full | HN − SFT | matched-rate joint -7.3 [-9.3, -5.3]; joint gap at 10 % / 90 % NO_CALL: -22.3 / +3.2 | | | | | |
| acl7 | lora | SFT | 82.1 | 91.8 | 72.3 | 2.5 | 92.8 | 95.0 |
| acl7 | lora | HN | 74.2 | 67.0 | 81.4 | 27.8 | 93.4 | 87.6 |
| acl7 | full | SFT | 81.3 | 91.1 | 71.5 | 1.8 | 92.4 | 93.3 |
| acl7 | full | HN | 75.1 | 68.5 | 81.6 | 26.4 | 93.6 | 88.0 |
| acl7 | lora | HN − SFT | matched-rate joint -10.6 [-12.6, -8.6]; joint gap at 10 % / 90 % NO_CALL: -21.4 / +5.7 | | | | | |
| acl7 | full | HN − SFT | matched-rate joint -8.9 [-11.0, -6.9]; joint gap at 10 % / 90 % NO_CALL: -19.3 / +6.9 | | | | | |

Training (full FT): m3: 1,543,714,304 trainable / 1,543,714,304, 19.4 min, peak 18.501 GB allocated; m4: 1,543,714,304 trainable / 1,543,714,304, 19.4 min, peak 18.643 GB allocated. LoRA (D-107): 18,464,768 trainable, 24.3 min, peak 12.3 GB.
