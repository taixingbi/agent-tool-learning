# ACL Tier 3 (ACL-6): prevalence shift and conditional distribution shift

**Decision:** D-109. **Population:** the semantic-clean holdout, 426 requests (primary). **Sources:** `results/ACL6_analysis.json`, `results/ACL6_tables.md`.

**Four mechanisms, kept separate:**
1. **Pure prevalence shift:** reweighting of the fixed class pools (§1).
2. **Tool-distribution shift:** seen tool / unseen tool / unseen family (§2.1).
3. **Request-distribution shift:** the NO_CALL source (§2.2).
4. **Negative-construction shift:** random vs hard candidate lists (§2.3); candidate-set size (§2.4).

## 1. Prevalence shift (registered reweighting; not independent runs)

`Accuracy(p) = (1 − p) · CALL accuracy + p · NO_CALL accuracy`, with both class-conditional accuracies from the fixed holdout pools. Pure prevalence shift leaves the class-conditional distributions unchanged, so these curves are **straight lines**. They say nothing about robustness to other kinds of shift.

**Joint accuracy (%) by NO_CALL prevalence:**

| Arm | Qwen p = 0 | 0.1 | 0.25 | 0.5 | 0.75 | 0.9 | 1 | Granite p = 0 | 0.1 | 0.5 | 0.9 | 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R0 base | 80.0 | 76.0 | 70.1 | 60.2 | 50.3 | 44.4 | 40.4 | 79.7 | 77.1 | 66.6 | 56.0 | 53.4 |
| R1 frozen D-107 τ | 49.0 | 51.0 | 54.0 | 59.0 | 64.0 | 67.0 | 69.0 | 73.1 | 71.8 | 66.9 | 62.1 | 60.8 |
| R2 cal τ | 77.2 | 74.3 | 69.9 | 62.6 | 55.3 | 50.9 | 47.9 | 79.7 | 77.2 | 66.9 | 56.7 | 54.1 |
| R3 GEPA (selected) | 77.2 | 74.3 | 69.9 | 62.5 | 55.1 | 50.7 | 47.8 | 79.7 | 77.1 | 66.5 | 56.0 | 53.3 |
| R4 standard SFT | **89.7** | **86.0** | **80.4** | 71.2 | 61.9 | 56.3 | 52.6 | **91.4** | **87.6** | 72.4 | 57.1 | 53.3 |
| R5 hard-negative SFT | 64.1 | 64.7 | 65.6 | 67.1 | **68.6** | **69.5** | **70.1** | 72.3 | 71.7 | 69.4 | **67.1** | **66.5** |
| R6 R4 + cal τ | 87.3 | 84.1 | 79.4 | **71.6** | 63.7 | 59.0 | 55.8 | 89.6 | 86.3 | **73.3** | 60.2 | 57.0 |
| R7 R5 + cal τ | 62.2 | 63.2 | 64.6 | 67.0 | **69.4** | **70.8** | **71.8** | 73.1 | 72.4 | 69.4 | 66.3 | 65.6 |

**Undefined metrics.** AUROC is undefined at p = 0 and p = 1, where only one class is present. It is invariant to p in between (see `ACL6_tables.md` levels).

**Ranking reversals (registered H5 rule: the difference is significant at p = 0.1 and at p = 0.9, with opposite signs).** Qwen shows **27** significant reversals and Granite **22** (prevalence plus construction). The central ones:

| Pair | Qwen p = 0.1 | Qwen p = 0.9 | Granite p = 0.1 | Granite p = 0.9 |
|---|---|---|---|---|
| R5 − R4 (hard-negative − standard SFT) | **−21.3** [−24.1, −18.5] | **+13.2** [+10.9, +15.6] | **−15.9** [−18.4, −13.4] | **+9.9** [+7.7, +12.3] |
| R5 − R0 (hard-negative SFT − base) | −11.3 [−14.7, −8.1] | +25.1 [+22.0, +28.3] | −5.4 [−8.5, −2.1] | +11.0 [+8.7, +13.5] |
| R2 − R0 (calibrated − native base) | −1.7 [−2.8, −0.8] | +6.5 [+5.1, +8.0] | n.s. | n.s. |
| R3 − R0 (GEPA − P0, Qwen) | −1.8 [−3.1, −0.5] | +6.3 [+4.7, +8.1] | (P3 = P0) | |
| R6 − R4 (SFT + cal τ − SFT) | −1.9 [−2.9, −1.0] | +2.7 [+1.7, +3.7] | −1.3 [−1.9, −0.6] | +3.1 [+2.1, +4.2] |

**Reading.**
- **Which method is best depends on the NO_CALL prevalence:**
  - Standard SFT is the best arm whenever tool-requiring requests dominate.
  - Hard-negative SFT becomes the better of the two SFT arms once NO_CALL requests are a clear majority (p ≥ 0.75 in both families).
  - From the straight-line class-conditional fits, the R4/R5 crossover is at **p ≈ 0.59** in both families (Qwen 0.594, Granite 0.591).
- **Thresholds and prompt edits reverse at small magnitude.** A calibrated threshold, and GEPA's prompt (which behaves like one), trade a little CALL accuracy for NO_CALL accuracy. They lose at low NO_CALL prevalence and win at high prevalence.
- **Expected cost is linear in p for each arm.** The rankings under cost vectors B (missed call × 3) and C (false call × 3) follow from the class-conditional rates (`ACL6_tables.md`).
  - **Cost vector B** (missed calls cost 3×): R5's expected cost exceeds R4's at every registered p ≤ 0.75, in both families. It falls below only at p = 0.9: Qwen 36.2 vs 43.8, Granite 37.1 vs 43.3.

## 2. Conditional distribution shift (secondary subsets; registered list)

### 2.1 Tool-distribution shift: seen vs unseen tools (CALL items; all NO_CALL items in each subset)

| Track | Qwen R0 CALL / forced | R4 CALL / forced | R5 CALL / forced | Granite R0 CALL / forced | R4 | R5 |
|---|---|---|---|---|---|---|
| seen tool (74 requests) | 79 / 84 | 89 / 91 | 67 / 93 | 79 / 88 | 92 / 93 | 77 / 95 |
| unseen tool (82) | 82 / 83 | 89 / 91 | 63 / 91 | 82 / 88 | 92 / 93 | 70 / 93 |
| unseen family (84) | 79 / 82 | 90 / 91 | 62 / 89 | 79 / 86 | 91 / 92 | 70 / 92 |

- **Standard SFT's gain does not shrink on unseen tools or unseen families.** It is +8 to +13 CALL and +5 to +9 forced in every track. This replicates the D-107 unseen-tool result on new requests. It also gives the unseen-family evidence for Granite (CALL 79 → 91, forced 86 → 92) that D-107 left inconclusive. The test is secondary, and there are 84 family requests.
- **The hard-negative missed-call cost appears in every track.** It is slightly larger on unseen tools and unseen families.
- **Tool shift alone does not reverse any registered pair** (H5's seen-vs-unseen-family check found none). Tool novelty moves levels by only a few points.

### 2.2 Request-distribution shift: NO_CALL source

| NO_CALL source | Qwen R0 / R4 / R5 NO_CALL acc | Granite R0 / R4 / R5 |
|---|---|---|
| When2Call train (89 requests) | 40 / 50 / 67 | 51 / 52 / 62 |
| xLAM irrelevance (97) | 41 / 55 / 73 | 56 / 54 / 70 |

The ordering is the same for both sources. Request source is a minor factor compared with candidate construction (§2.3).

### 2.3 Negative-construction shift: random vs hard candidate lists

| Construction | Arm | Qwen CALL | NO_CALL | AUROC | Forced | Granite CALL | NO_CALL | AUROC | Forced |
|---|---|---|---|---|---|---|---|---|---|
| **rand** | R0 | 90 | 75 | 94 | 94 | 86 | 93 | 97 | 98 |
| | R4 | **98** | 96 | 99 | 99 | **98** | 96 | 100 | 99 |
| | R5 | **49** | 100 | 99 | 98 | **59** | 100 | 99 | 99 |
| **hard** | R0 | 70 | **6** | **53** | 72 | 73 | **13** | **55** | 77 |
| | R4 | 82 | **9** | **52** | 83 | 84 | **10** | **53** | 86 |
| | R5 | 80 | **41** | **79** | 84 | 85 | **33** | **76** | 88 |

**This is where the hard-negative effect lives.**
1. **Hard NO_CALL lists defeat every model not trained on hard negatives.** These lists are led by the tools the *source dataset* offered with the request: topical near-misses certified irrelevant by the dataset.
   - Base and standard SFT answer NO_CALL on only **6–13 %** of these items.
   - Their call scores are at **chance** (AUROC 52–55).
   - Standard SFT does not help at all here (AUROC −1 to −2).
2. **Hard-negative SFT is the only intervention that discriminates hard negatives.** AUROC rises to 76–79 (+24 to +27 points; the registered **H3 interaction**: Qwen +27.0 [+23.5, +30.5], Granite +24.1 [+20.9, +27.4]). NO_CALL accuracy rises to 33–41 %.
3. **On random lists, hard-negative SFT gives away the easy calls.** CALL accuracy is **49 %** (Qwen) and **59 %** (Granite), against 98 % for standard SFT; the model abstains from calls that random distractors make obvious. On hard CALL lists its CALL accuracy is close to standard SFT's (80 vs 82; 85 vs 84).
4. **The D-108 hard-negative abstention cost therefore persists on new data,** in both families and both seeds. Its size depends on the candidate distribution, not on tool novelty.
5. **The hard condition changes two things at once** (§3).

**Label validity caveat.**
- **What the labels rest on.** The hard NO_CALL items keep the source dataset's own label: the offered tools cannot serve the request. No human audit was done.
- **The concern.** Some hard NO_CALL items may be genuinely ambiguous. That would lower every arm's NO_CALL accuracy on that subset.
- **Why the comparison survives.** The between-arm contrasts are paired on identical items, so label noise affects arms equally *only* if it is independent of the intervention, which hard-negative training may not be.

### 2.4 Candidate-set size

| K | Qwen R0 / R4 / R5 joint@0.5 proxies: CALL, NO_CALL | Granite R0 / R4 / R5: CALL, NO_CALL |
|---|---|---|
| 5 | 86, 48 / 93, 56 / 74, 74 | 88, 62 / 95, 56 / 81, 72 |
| 20 | 81, 38 / 90, 51 / 61, 68 | 78, 51 / 91, 51 / 66, 67 |
| 50 | 72, 35 / 86, 51 / 58, 68 | 73, 48 / 89, 52 / 70, 61 |

**Reading:**
- **Larger K lowers base CALL and NO_CALL accuracy.** It has more distractors and more chances of a near-miss.
- **Standard SFT's advantage grows with K:** CALL +7 at K = 5 against +14 to +16 at K = 50.
- **Hard-negative SFT's CALL-accuracy cost vs standard SFT is smallest at K = 5:** Qwen −19 / −29 / −28 at K = 5 / 20 / 50; Granite −14 / −25 / −19.

## 3. Mechanisms not to conflate

- **Prevalence (§1)** changes only the mix. Every reversal there follows from fixed class-conditional rates, so threshold adjustment can, in principle, follow it (`ACL6_threshold_robustness.md`).
- **The tool distribution (§2.1)** shifts levels modestly. It does not change which intervention wins.
- **Negative construction (§2.3)** changes the class-conditional distributions themselves. It is the only shift under which an intervention's *discrimination* ranking changes: hard-negative SFT is far better than standard SFT on hard lists and equal on random lists.
- **The hard condition is confounded.**
  - It changes both the NO_CALL lists (dataset-offered tools) and the CALL lists (40 % semantic + 20 % lexical neighbours). Its CALL and NO_CALL effects are therefore not separately identified by construction.
  - The H3 interaction is a statement about **the hard construction as a whole**.
