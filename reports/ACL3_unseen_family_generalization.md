# Paper 1 ACL extension — ACL-3: unseen-family generalization

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Status:** confirmatory data now exists. P4 (Granite) and P5 (Qwen) are registered primaries. The D-106 post hoc UTRB-v1 analysis is kept verbatim in the appendix.

**Track:** 126 requests and 103 distinct gold tools from 10 held-out tool families. The families are N2 bge-m3 clusters: 4 N2 held-out clusters plus 6 drawn with seed 106001. The track has 630 items.
- **Leakage controls:** every tool in these families, plus a buffer of near neighbours (cosine ≥ 0.80, name-token Jaccard ≥ 0.5 or identical description), was excluded from all training and dev inputs.
- **Similarity:** the maximum cosine of any family gold to any training tool is 0.795.
- **Requests per family:** f1 15, f5 12, f9 15, f14 15, f17 7, f20 15, f21 15, f23 15, f29 15, f33 2.

## 1. Primary results (registered; Holm over P1–P6)

| ID | Contrast | Diff (pp) [95 % CI, request bootstrap] | Family-cluster CI (10 clusters, descriptive) | Holm p | Class |
|---|---|---|---|---|---|
| P4 | Granite M3 − M0, forced choice | +3.5 [−0.0, +7.1] | [+0.8, +6.0] | 0.063 | **inconclusive** |
| P5 | Qwen M3 − M0, forced choice | **+10.8** [+7.3, +14.4] | [+7.9, +13.5] | < 0.001 | **supported** |

**P4.** P4 is not "not supported": its CI upper bound (+7.1) exceeds +3 pp. It is also not "supported": the request-bootstrap lower bound is −0.0, the two-sided p is 0.063, and the power analysis put the MDE for 126 requests at about 6.6 pp.

**The non-significance is not evidence that there is no transfer.**

## 2. Secondary results on the family track (seed 42)

| Contrast (forced choice) | Granite | Qwen |
|---|---|---|
| M3 − M0 | +3.5 [−0.0, +7.1] | +10.8 [+7.3, +14.4] |
| M4 − M0 | **+6.8** [+3.3, +10.5] | +11.3 [+8.1, +14.8] |
| M4 − M3 | +3.3 [+0.3, +6.5] | +0.5 [−1.8, +2.7] |
| provider-disjoint subset (120 requests), M3 − M0 | +4.0 [+0.2, +7.8] | +11.3 [+7.8, +15.0] |
| flag-free subset (97 requests), M3 − M0 | +4.7 [+0.4, +9.1] | +11.3 [+7.4, +15.5] |

**Family-level sign consistency** (registered secondary; 8 families with ≥ 10 requests; consistent if ≥ 6 of 8):

| Contrast | Positive families | Consistent? |
|---|---|---|
| Granite M3 − M0 | **7 / 8** | yes |
| Qwen M3 − M0 | **8 / 8** | yes |
| Granite M4 − M0 | 8 / 8 | yes |
| Qwen M4 − M0 | 8 / 8 | yes |

The Granite M3 − M0 negative family is f1 (−1.3). f17 (7 requests, below the eligibility bar) is −5.7. In every arm f17 is very hard: forced choice is 0–23 %.

**Seed 43** (reproducibility; not the registered result):
- P4 Granite +5.9 [+2.4, +9.7], which would be supported;
- P5 Qwen +9.8 [+6.5, +13.3];
- family signs 8 / 8 (Granite) and 7 / 8 (Qwen).

## 3. Reading

- **H3 (unseen-family generalization) is partially supported.**
  - Qwen: confirmed (P5), with the effect about 80 % of its seen-tool size.
  - Granite: the registered primary (P4, standard SFT, seed 42) is inconclusive. It is positive at both seeds (+3.5, +5.9) and would pass at seed 43. The point estimate is positive, 7 of 8 families are positive, and the family-cluster CI excludes 0, but the registered request-level CI touches 0. Hard-negative SFT on Granite does transfer, at +6.8 [+3.3, +10.5], but that is a secondary contrast.
- **The gain shrinks from seen tools to held-out families in both families** (transfer gap):

  | Contrast | Granite | Qwen |
  |---|---|---|
  | M3 − M0 | −4.9 | −2.0 |
  | M4 − M0 | −4.7 | −4.6 |

  The held-out families are also harder for the base models, by 10 pp (forced choice: Granite M0 80.7 seen vs 71.0 family; Qwen 73.1 vs 63.3).
- **The family-track gain depends on K** (exploratory, about 126 requests per K). Granite M3 − M0 forced choice is −2.4 at K = 5 and +10.3 at K = 100; Qwen's is +5.6 at K = 5 and +18.2 at K = 100. Most of the transfer appears with large candidate sets, where the base model degrades most.
- **Missed calls on held-out families** (the D-106 exploratory concern, H4) are reported in [ACL2_call_propensity_analysis.md](ACL2_call_propensity_analysis.md) and [ACL4_unified_results.md](ACL4_unified_results.md) §4. The 28 % missed-call rate seen post hoc on UTRB-v1 does not replicate. The largest rate on ACL-1 is 11.6 % (Granite M3; Qwen M4 11.1 %). The M4 − M3 sign flips between seeds in both families.

## 4. Limits

- **Statistical power.** There are 10 families, 2 of them small (f17 with 7 requests, f33 with 2), so the family-cluster bootstrap is descriptive. The request-level MDE is about 6.6 pp, so P4 was underpowered for the effect observed.
- **How "family" is defined.** Families are embedding clusters of one tool registry (xlam-60k). A held-out family is a semantic region of that registry, not a different API ecosystem. Cross-benchmark transfer is Tier 2.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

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
