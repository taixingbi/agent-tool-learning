# Paper 1 ACL extension — ACL-3: unseen tool generalization

**Decision:** D-106. **Date:** 2026-12-28.

**Status:**
- **Confirmatory test:** prepared and frozen; **not run**. It needs newly trained checkpoints on the family-disjoint ACL-1 split, and the GPU node is down (see ACL-2).
- **This report:** gives (1) the frozen design and (2) a **post hoc, exploratory** reanalysis of existing UTRB-v1 predictions under the strict leakage rules.

**Code:** `paper1-post-training/acl/acl3_posthoc.py` → `results/ACL3_posthoc_utrb.json`. It uses no new inference.

## 1. Definition (registered for the new split)

An unseen tool is:
- never a training gold;
- never a training or dev distractor;
- free of aliases in training: cosine < 0.88, no identical description, name-token Jaccard < 0.5 with every training tool;
- in a family that **is** trained.

The ACL-1 holdout has **150 unseen-tool requests over 109 distinct gold tools**. They are drawn from the same request population as the seen-tool track, which UTRB-v1 does not do.

## 2. Exploratory evidence from UTRB-v1 (Qwen2.5 only; inspected development-era set)

**Caveats:**
- **The tracks differ in difficulty.** UTRB-v1's unseen-tool requests come from a different request region, and the base model finds them easier (74.8 % forced choice against 62.5 % on seen tools). Gains across tracks are therefore not like-for-like.
- **Strict subsets** (§3 of the [leakage audit](ACL3_leakage_audit.md)):
  - 83 requests for the N3-trained arms;
  - 76 for the original SFT.

**Forced-choice accuracy (tool discrimination), 95 % request-clustered CIs:**

| Contrast | Seen tool (134 req.) | Unseen tool, all (145) | Unseen tool, **strict** | Family-cluster CI (strict) |
|---|---|---|---|---|
| Original SFT − base | +18.7 [+14.2, +23.3] | +13.9 [+10.5, +17.5] | **+12.6 [+8.4, +17.1]** (76) | [+7.0, +21.9] (18 families) |
| Control SFT − base (N3, random distractors) | +13.7 [+9.4, +18.2] | +9.9 [+6.6, +13.4] | **+10.8 [+6.8, +15.2]** (83) | [+5.7, +18.5] |
| Hard-negative SFT − base (N3) | +19.0 [+14.8, +23.3] | +12.4 [+8.8, +16.1] | **+11.8 [+7.5, +16.4]** (83) | [+6.5, +19.7] |
| Hard-negative − control SFT | +5.2 [+2.2, +8.4] | +2.5 [+0.8, +4.3] | +1.0 [−1.0, +2.9] | [−0.4, +2.6] |
| Qwen2.5-7B − base 1.5B | +16.9 [+12.4, +21.3] | +9.8 [+5.8, +13.8] | +6.3 [+1.2, +11.6] | [+0.4, +14.9] |
| Original SFT − 7B | +1.8 [−2.5, +6.3] | +4.1 [+0.7, +7.7] | **+8.2 [+4.2, +12.6]** | [+2.3, +15.5] |

**Joint correct-tool rate (a missed call counts as wrong), strict unseen-tool subset:**

| Arm | Gain over base |
|---|---|
| original SFT | +16.6 [+11.8, +21.3] |
| control SFT | +13.5 [+9.2, +18.1] |
| hard-negative SFT | +6.8 [+0.2, +13.0] |

**Hard-negative minus control SFT, joint:** **−6.8 [−11.6, −2.4]**. The hard-negative model misses 13.9 % of unseen-tool calls; the control misses 6.8 %.

**Transfer gap** (gain on the strict unseen track − gain on the seen track, forced choice):

| Arm | Gap | 95 % CI |
|---|---|---|
| original SFT | −6.0 pp | [−12.4, +0.5] |
| control SFT | −2.9 pp | [−8.9, +3.2] |
| hard-negative SFT | −7.2 pp | [−13.2, −1.2] |

**Holm** is applied within the reported post hoc family. The SFT − base forced-choice contrasts on the strict subsets have adjusted p < 0.001.

## 3b. The same check on confirm2 (spent; existing predictions; post hoc)

The manuscript's statement that SFT gains as much on unseen as on seen tools rests on confirm2. confirm2 was built under the N2 rules.

**Strict leakage audit** of its 159 unseen-tool requests (`acl3_confirm2_posthoc.py` → `results/ACL3_confirm2_posthoc.json`):

| Training set | Alias | Near | Identical description | Related endpoint | Strict-pass requests |
|---|---:|---:|---:|---:|---:|
| original SFT | 0 | 95 | 2 | 82 | **77** |
| N2 sets | 0 | 76 | 2 | 67 | **92** |

**SFT − base:**

| Arm | Metric | Seen tool (137 req.) | Unseen tool, all (159) | Unseen tool, **strict** |
|---|---|---|---|---|
| original SFT | forced choice | +9.3 [+6.6, +12.4] | +10.1 [+6.8, +13.2] | **+9.1 [+4.9, +13.3]** (77) |
| original SFT | joint correct-tool | +13.4 [+9.8, +17.2] | +12.6 [+9.2, +16.0] | **+11.4 [+7.0, +16.1]** |
| control SFT | forced choice | +7.6 [+4.7, +10.7] | +7.3 [+4.2, +10.6] | +8.5 [+5.0, +12.2] (92) |
| hard-negative SFT | forced choice | +8.2 [+5.4, +11.2] | +9.7 [+6.3, +13.1] | **+11.1 [+7.2, +15.4]** (92) |
| hard-negative SFT | joint correct-tool | −4.1 [−9.2, +0.7] | −10.4 [−15.9, −5.2] | **−8.3 [−15.7, −0.7]** |

**Reading:**
- **The manuscript's unseen-tool statement survives** the strict leakage rules on confirm2. The original SFT's discrimination gain on leakage-strict unseen tools (+9.1) equals its seen-tool gain (+9.3).
- **The hard-negative pattern replicates on a second set,** and more strongly: a forced-choice gain on unseen tools together with a **joint loss**, because the model abstains on unfamiliar tools.

## 3. Reading (exploratory)

1. **SFT's discrimination gain transfers to tools never seen in training** (UTRB-v1 and confirm2). The gain is +11 to +13 pp forced choice on the leakage-strict subset, against +14 to +19 pp on seen tools. The gap is negative for every arm but its CI includes 0 for two of three arms. The gain survives family clustering.
2. **Hard negatives sharpen discrimination on seen tools only.** The +5.2 pp effect does not survive on strict unseen tools (+1.0 [−1.0, +2.9]). On unseen tools, hard-negative SFT mainly **raises abstention**: missed calls double and joint correct-tool accuracy falls. This is a propensity effect conditioned on tool familiarity, i.e. hard-negative training makes the router less willing to call unfamiliar tools.
3. **The 1.5B-vs-7B comparison turns on unseen tools.** On the strict unseen subset the original 1.5B SFT beats the prompted 7B (+8.2 pp forced choice; +11.1 pp joint correct-tool). confirm3 had only 29 tool requests with gold tools unfamiliar to SFT (F2), and there the SFT − 7B advantage was not significant. The evidence is **mixed and post hoc**, so claim D stays downgraded ("at least matched"). It may not be promoted on this basis.

## 4. What the confirmatory run will add

**Registered for the ACL-1 holdout:**
- P2 / P4 / P5 and the secondary contrasts for unseen tools;
- both Granite and Qwen;
- newly trained M3 / M4 (standard / hard-negative SFT) with no tool leakage;
- seen and unseen tracks from the same request population, which removes the track-difficulty confound above.
