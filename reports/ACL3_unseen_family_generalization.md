# Paper 1 ACL extension — ACL-3: unseen tool-family generalization

**Decision:** D-106. **Date:** 2026-12-28.

**Status:**
- **Family-disjoint split and sealed holdout:** built, audited and frozen.
- **Controlled checkpoints:** **not trained**, because the GPU node is down.
- **Existing evidence:** reanalysed post hoc (exploratory).

## 1. Why the existing checkpoints cannot support a valid unseen-family claim

| Checkpoint | Held-out families in its training data? | Valid for unseen-family evaluation? |
|---|---|---|
| Original SFT (`sftconv`; the manuscript's SFT) | **yes**: PT `train_sft` contains the N2 held-out-family golds | **no** |
| N3 control / hard-negative SFT | no, by name | partly: 66 of 142 UTRB-v1 family requests fail the strict similarity rules |
| GRPO arms | from PT data or N2 | as their SFT start |
| Qwen2.5-7B / base 1.5B | no training here | the "family" label is meaningless without training; they serve as references only |

**Consequence:** a valid test needs **new checkpoints trained on a family-disjoint split with a similarity buffer**. ACL-1 provides that split, and the preregistration trains Qwen (M3, M4) and Granite (M3, M4) on it.

## 2. The ACL-1 family-disjoint design

- **Held-out families:** 10 of 40 bge-m3 families.
  - The 4 N2 families are kept for continuity.
  - 6 more are drawn at random (seed 106001, before any output).
  - Together they hold 1,784 tools (name-extended).
- **Buffer:** 1,275 tools near a held-out tool (cosine ≥ 0.80, name-token Jaccard ≥ 0.5, or identical description). They never appear in training, dev or as eval golds.
- **Holdout:** 126 family requests over 103 gold tools.

| Family | 1 | 5 | 9 | 14 | 17 | 20 | 21 | 23 | 29 | 33 |
|---|---|---|---|---|---|---|---|---|---|---|
| Requests | 15 | 12 | 15 | 15 | 7 | 15 | 15 | 15 | 15 | 2 |

  The family-level statistic is registered on the 8 families with ≥ 10 requests.
- **Leakage:** the maximum cosine of any family gold to any training tool is 0.795, and there are no name, description or endpoint hits. 6 golds share a provider-mention heuristic; they form a secondary subset.

**Sample sizes:**

| Level | n |
|---|---|
| requests (inference unit) | 126 |
| distinct gold tools | 103 |
| families | 10 (8 eligible for the family-level statistic) |

A family-cluster bootstrap with 10 clusters is descriptive. **Generalization to "tool families" in a population sense rests on 8–10 families from one data source.**

## 3. Exploratory evidence from UTRB-v1 (N3 arms, strict subset of 75 requests in 4 N2 families)

**Forced choice:**

| Contrast | All family requests (142) | **Strict** (75) |
|---|---|---|
| Hard-negative SFT − base | +16.2 [+12.0, +20.6] | **+16.3 [+10.4, +22.4]** |
| Control SFT − base | +13.2 [+9.2, +17.5] | **+14.1 [+8.5, +19.7]** |
| Hard-negative − control SFT | +3.0 [−0.1, +6.2] | +2.1 [−1.6, +6.4] |
| Qwen2.5-7B − base 1.5B | +15.2 [+10.0, +20.4] | +13.6 [+6.7, +20.8] |
| Hard-negative SFT − 7B | +1.0 [−3.8, +5.5] | +2.7 [−3.5, +9.3] |

**Per family** (strict; hard-negative SFT − base, forced choice):

| Family | Gain | Requests |
|---|---|---|
| 9 | +21.3 | 15 |
| 20 | +8.6 | 21 |
| 23 | +22.5 | 8 |
| 29 | +17.4 | 31 |

All 4 are positive. Control SFT is also positive in all 4: +13.3, +8.6, +25.0 and +15.5.

**Joint correct-tool rate, strict:**

| Contrast | Gain |
|---|---|
| control SFT − base | +12.8 [+7.2, +18.4] |
| hard-negative SFT − base | **+5.6 [−2.7, +13.9]** |
| hard-negative − control SFT | −7.2 [−14.1, −0.8] |

On family items the hard-negative model misses **28.2 %** of calls. Its rate is 13.7 % on seen tools, and the base model's is 4.9 %.

**Transfer gap, strict family minus seen, forced choice:**

| Arm | Gap | 95 % CI |
|---|---|---|
| control SFT | +0.4 | [−6.8, +7.5] |
| hard-negative SFT | −2.7 | [−10.0, +4.7] |

## 4. Reading (exploratory; Qwen only; inspected set)

1. **Discrimination transfers to held-out families at full size.** SFT's forced-choice gain on held-out families is as large as on seen tools (+14 to +16 pp), in all 4 N2 families, on the leakage-strict subset.
2. **The joint benefit does not transfer for hard negatives.** Hard-negative SFT converts its discrimination gain into a joint gain on unfamiliar families much less than control SFT does, because it abstains far more on unfamiliar tools. The same pattern holds for unseen tools. This is the clearest new instance of the paper's distinction: **one intervention can improve discrimination and worsen propensity at the same time, and the net joint effect depends on tool familiarity.**
3. **Two-axis effects of hard negatives must be registered.** The ACL-1 preregistration's P6 (hard − standard, forced) and the secondary joint and missed-call contrasts test points 1 and 2 on the clean split for both families.
