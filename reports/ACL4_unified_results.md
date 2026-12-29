# Paper 1 ACL extension — ACL-4: unified results

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Scope:** the first and only evaluation of the sealed ACL-1 holdout (576 requests × 5 K = 2,880 items). **The holdout is now spent for independent confirmation.** The D-106 unified results (preparation status and exploratory post hoc evidence) are kept verbatim in the appendix.

**Sources:**
- registered: `results/ACL2_analysis.json`;
- exploratory: `results/ACL4_secondary.json`;
- all tables: `results/ACL4_tables.md`;
- sealed-row sha256 at collection: `results/ACL2_sealed_hashes.json`.

## 1. Hypotheses from the D-107 brief

| Brief hypothesis | Evidence | Classification |
|---|---|---|
| **H1** Cross-family replication: SFT improves tool discrimination in Qwen and Granite | P2 Granite M3 − M0 forced +6.5 [+4.5, +8.4], Holm < 0.001; Qwen M3 − M0 forced +13.2 [+11.2, +15.3] (secondary); seed 43: +7.1 and +12.4 | **supported** (two families, two seeds) |
| **H2** Unseen-tool generalization | forced M3 − M0 on unseen tools: Granite +7.1 [+3.3, +10.7], Qwen +15.6 [+12.1, +19.2]; transfer gap −1.3 / +2.8; holds on provider-disjoint and flag-free subsets | **supported** (secondary contrasts, both families) |
| **H3** Unseen-family generalization | P5 Qwen +10.8 [+7.3, +14.4] supported; P4 Granite +3.5 [−0.0, +7.1] inconclusive (registered), +5.9 [+2.4, +9.7] at seed 43 (reproducibility); family signs positive in 7 / 8 and 8 / 8 | **partially supported**: confirmed for Qwen; positive but registered-inconclusive for Granite |
| **H4** Hard negatives improve discrimination but increase missed calls on unfamiliar tools | discrimination: P6 Granite +2.9 [+1.5, +4.4] (significant, below +3 pp; seed 43 +1.7), Qwen +1.4 [+0.1, +2.7] (seed 43 +2.4); missed calls on held-out families, M4 − M3: Qwen +5.1 (seed 42) / −1.4 (seed 43), Granite −5.2 / +0.6. The D-106 28 % rate does not replicate (max 11.1 %) | **partially supported**: a small discrimination gain reproduces; **the missed-call cost does not** (not reproducible across seeds or families) |
| **H5** Input-side baselines do not explain the SFT gains | P3 Granite M3 − M1 +6.2 [+3.7, +8.6] supported; M0 at the SFT arm's call rate stays 4.7–22.9 pp below it; transferred prompt M2 −2.5 joint | **supported**, with caveats (M1 is weakened by the dev/eval prevalence shift; M2 is transferred, not optimized) |

**Registered preregistration outcome (§6): CONDITIONAL GO.** P2 is supported; P4 is not *supported* (it is inconclusive).

## 2. Main table (seed 42, all items, %)

| Arm | Joint | Balanced | Forced | Correct-tool | NO_CALL acc. | Missed-call | Propensity | AUROC | Invalid |
|---|---|---|---|---|---|---|---|---|---|
| Granite M0 | 57.3 | 53.9 | 76.2 | 72.2 | 18.1 | 6.5 | 87.6 | 0.564 | 3.6 |
| Granite M1 | 56.4 | 55.5 | 76.2 | 67.1 | 25.9 | 14.9 | 82.2 | 0.564 | 0.0 |
| Granite M2 | 54.8 | 55.1 | 74.1 | 64.7 | 31.1 | 16.8 | 76.5 | 0.544 | 4.2 |
| Granite M3 | 62.5 | 52.8 | 82.7 | 80.2 | 13.3 | 7.1 | 90.8 | 0.543 | 0.7 |
| Granite M4 | 71.0 | 66.5 | 85.6 | 82.8 | 38.4 | 4.5 | 86.0 | 0.810 | 0.9 |
| Qwen M0 | 51.0 | 51.5 | 68.9 | 66.6 | 9.9 | 3.8 | 92.4 | 0.510 | 3.1 |
| Qwen M1 | 41.5 | 50.5 | 68.9 | 41.4 | 41.9 | 40.8 | 58.9 | 0.510 | 0.0 |
| Qwen M3 | 62.1 | 53.3 | 82.1 | 80.0 | 12.1 | 5.0 | 92.8 | 0.554 | 0.6 |
| Qwen M4 | 70.6 | 69.7 | 83.4 | 78.8 | 47.6 | 7.7 | 81.6 | 0.827 | 0.4 |

**How derived quantities are computed:**
- **NO_CALL accuracy** = 100 − false-call rate.
- **Invalid outputs** count as wrong. M1's invalid rate is 0 because its calls take the forced choice.
- **Precision and recall** are in the levels table of `ACL4_tables.md`.

## 3. Seen vs unseen tools vs unseen families (forced choice, %)

| Arm | Seen (150 req.) | Unseen tools (150) | Unseen families (126) |
|---|---|---|---|
| Granite M0 | 80.7 | 76.3 | 71.0 |
| Granite M3 | 89.1 | 83.3 | 74.4 |
| Granite M4 | 92.1 | 85.7 | 77.8 |
| Qwen M0 | 73.1 | 69.3 | 63.3 |
| Qwen M3 | 85.9 | 84.9 | 74.1 |
| Qwen M4 | 88.9 | 85.3 | 74.6 |

## 4. Hard-negative trade-off (Phase E; exploratory except P6)

M4 − M3, request bootstrap; the family-cluster CIs are in `ACL4_tables.md`:

| | Granite | Qwen |
|---|---|---|
| Forced, tool items (P6 for Granite) | +2.9 [+1.5, +4.4] | +1.4 [+0.1, +2.7] |
| Forced, unseen tools | +2.4 [−0.1, +4.9] | +0.4 [−1.9, +2.7] |
| Forced, unseen families | +3.3 [+0.3, +6.5] | +0.5 [−1.8, +2.7] |
| Missed-call, seen tools | −2.1 [−3.9, −0.5] | −1.2 [−3.2, +0.5] |
| Missed-call, unseen tools | −0.9 [−3.3, +1.3] | **+4.7** [+1.5, +8.1] |
| Missed-call, unseen families | **−5.2** [−9.1, −1.6] | **+5.1** [+1.8, +8.7] |
| Joint, unseen tools | +1.2 [−1.6, +4.0] | −3.7 [−7.6, +0.1] |
| Joint, unseen families | +2.9 [−0.5, +6.3] | **−3.6** [−7.3, −0.3] |
| Joint, NO_CALL items | **+25.5** [+20.5, +30.7] | **+35.9** [+30.8, +41.1] |
| Call AUROC | 0.543 → 0.810 | 0.554 → 0.827 |

**Missed-call rates on held-out families:**
- Granite: M0 7.0, M3 11.6, M4 6.3;
- Qwen: M0 3.3, M3 6.0, M4 11.1.

**Per-family M4 rates:** in Qwen, M4 misses more calls than M3 in 6 of 10 families; the largest rate is f5 at 40.0 % (12 requests). In Granite, M4 misses fewer calls than M3 in 7 of 10 families, but f5 is again the worst (31.7 %).

**Reading:**
- The exploratory D-106 concern (hard negatives make the router abstain on unfamiliar tools) appears at seed 42 for Qwen only, at about 5 pp. That is far smaller than the 28 % level observed post hoc on UTRB-v1.
- **It does not appear for Granite,** and **it does not reproduce at seed 43** (§5). It is not a reproducible effect of hard negatives in this study.
- In both families the net effect of hard negatives is strongly positive (joint +8.5 overall), because they repair NO_CALL handling.
- **Dev thresholds do not transfer.** Applying each arm's dev-fitted call threshold raises missed calls on held-out families in every arm except Granite M4, whose threshold is close to its greedy decision. The dev/eval NO_CALL prevalence shift (50 % vs 26 %) drives this.

## 5. Seed 43 (reproducibility)

**What this is:** the registered analysis code rerun with the seed-43 adapters in place of seed 42; M0 and M1 are unchanged (`results/ACL4_secondary_seed43_registered.json`). This is a **reproducibility check, not the registered result**: the registered primary analysis is seed 42, and its classes stand as reported.

| ID | Seed 42 (registered) | Seed 43 (reproducibility) |
|---|---|---|
| P1 Granite M3 − M0 joint | +5.2 [+3.3, +7.2] supported | +5.8 [+3.9, +7.7] supported |
| P2 Granite M3 − M0 forced | +6.5 [+4.5, +8.4] supported | +7.1 [+5.1, +9.0] supported |
| P3 Granite M3 − M1 joint | +6.2 [+3.7, +8.6] supported | +6.8 [+4.3, +9.2] supported |
| P4 Granite M3 − M0 forced, families | +3.5 [−0.0, +7.1] **inconclusive** | +5.9 [+2.4, +9.7] supported |
| P5 Qwen M3 − M0 forced, families | +10.8 [+7.3, +14.4] supported | +9.8 [+6.5, +13.3] supported |
| P6 Granite M4 − M3 forced | +2.9 [+1.5, +4.4] below +3 pp | +1.7 [+0.3, +3.2] below +3 pp |

**Seed-to-seed paired differences** (seed 43 − seed 42, same arm):
- **Tool discrimination is stable:** forced choice changes by −0.8 to +0.6 pp.
- **Family transfer:** Granite M3 changes by +2.4 [+0.0, +4.9] on held-out families.
- **Missed-call rates move by 1–2.5 pp:**
  - Granite M3 −1.6, M4 +0.9;
  - Qwen M3 +2.5, M4 −2.3.

**Reading:**
- The SFT discrimination gains (P1, P2, P3, P5) reproduce across seeds.
- P4 is positive in both seeds and passes at seed 43. Its seed-42 class remains *inconclusive*. Together, the two seeds indicate a real but small Granite family-transfer effect: +3.5 / +5.9, against Qwen's +10.8 / +9.8.
- **The hard-negative missed-call trade-off does not reproduce.** At seed 43, M4 − M3 missed calls on held-out families are −1.4 [−4.6, +1.9] for Qwen (seed 42: +5.1) and +0.6 [−2.1, +3.7] for Granite (seed 42: −5.2). The seed-42 Qwen cost is within seed variation.
- Hard negatives' NO_CALL gain reproduces: +27.2 and +22.1 pp NO_CALL accuracy at seed 43, with AUROC 0.81 and 0.80.

## 6. Candidate-set size

Exploratory; full table in `ACL4_tables.md`. Every SFT gain grows with K. Forced choice, all tool items:

| | K = 5 | K = 100 |
|---|---|---|
| Granite M0 → M3 | 87.1 → 87.1 | 67.8 → 79.3 |
| Qwen M0 → M3 | 82.6 → 88.5 | 52.8 → 76.5 |

At K = 5 the base models are already near the SFT level. The value of post-training is concentrated in large candidate sets.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — ACL-4: unified results

**Decision:** D-106. **Date:** 2026-12-28.

**Evidence classes:**

| Class | Meaning |
|---|---|
| **C** | confirmed: a registered contrast on a sealed set evaluated once (earlier phases) |
| **E** | exploratory: post hoc in this phase, on inspected or spent sets |
| **NR** | registered, not run |

**No result in this phase is confirmatory.** The confirmatory Tier 1 experiments are preregistered and frozen but were not executed: the GPU node is down (see [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md)).

## 1. Unified table: forced-choice gain over the family's base model (pp, 95 % request-clustered CI)

| Family | Arm | Seen tools | Unseen tools (strict) | Unseen families (strict) | Class / set |
|---|---|---|---|---|---|
| Qwen2.5-1.5B | original SFT | +13.9 [+10.8, +16.9] (confirm3, all tool items) | +9.1 [+4.9, +13.3] (confirm2, 77 req.) / +12.6 [+8.4, +17.1] (UTRB-v1, 76) | — (trained on them) | C (confirm3); E |
| Qwen2.5-1.5B | control SFT (random negatives) | +13.7 [+9.4, +18.2] | +10.8 [+6.8, +15.2] (UTRB-v1, 83) / +8.5 [+5.0, +12.2] (confirm2, 92) | +14.1 [+8.5, +19.7] (UTRB-v1, 75 req., 4 families) | E |
| Qwen2.5-1.5B | hard-negative SFT | +19.0 [+14.8, +23.3] | +11.8 [+7.5, +16.4] / +11.1 [+7.2, +15.4] | +16.3 [+10.4, +22.4] | E |
| Qwen2.5-1.5B | calibrated threshold (M1-type) | 0 by construction (a threshold does not change forced choice) | 0 | 0 | — |
| Qwen2.5-1.5B | input-side arms (descriptions, prompts, GEPA) | ≤ 0 (confirm3: no arm improved forced choice) | — | — | C |
| Qwen2.5-7B (prompted) | — (vs the 1.5B base) | +16.9 [+12.4, +21.3] | +6.3 [+1.2, +11.6] | +13.6 [+6.7, +20.8] | E |
| Qwen2.5-1.5B | GRPO after SFT | ≈ 0 vs SFT (+0.2 forced, UTRB-v1) | — | — | earlier screening |
| **Granite 3.1 2B** | **M0–M5** | **NR** | **NR** | **NR** | ACL-1 preregistration |
| **Qwen2.5-1.5B, family-disjoint retrain** | **M0, M1, M3, M4** | **NR** | **NR** | **NR** | ACL-1 preregistration |

## 2. Joint correct-tool rate on unfamiliar tools: where propensity enters

| Arm (Qwen) | Unseen tools, strict, UTRB-v1 | Unseen tools, strict, confirm2 | Families, strict, UTRB-v1 | Missed-call rate on families |
|---|---|---|---|---|
| original SFT | +16.6 [+11.8, +21.3] | +11.4 [+7.0, +16.1] | — | — |
| control SFT | +13.5 [+9.2, +18.1] | +8.0 [+3.5, +12.6] | +12.8 [+7.2, +18.4] | 16.3 % |
| hard-negative SFT | +6.8 [+0.2, +13.0] | **−8.3 [−15.7, −0.7]** | +5.6 [−2.7, +13.9] | **28.2 %** |
| base | — | — | — | 4.9 % |

## 3. Hypothesis classification

| Question (from the brief) | Classification | Evidence |
|---|---|---|
| Do SFT improvements replicate across model families? | **Inconclusive (not tested)** | Granite arms registered, not run |
| Does SFT improve forced-choice tool discrimination? | **Supported** for Qwen (C); untested for Granite | confirm3 +13.9; confirm2 +9.6 |
| Do improvements remain after matching call rates? | **Supported** for Qwen (C + earlier analyses) | oracle threshold recovers 2.6 of 16.2 pp (F2); N7 matched-call-rate analysis |
| Does hard-negative training improve discrimination rather than only abstention? | **Partially supported** (Qwen, E) | forced +5.2 over control SFT on seen tools, n.s. on unseen tools / families; it also shifts propensity strongly towards NO_CALL, more so on unfamiliar tools |
| Does GRPO add value over SFT? | **Not supported** (Qwen, earlier screening + confirmation) | ≤ +1 pp; the optional Granite M5 was not run |
| Does SFT's discrimination gain transfer to unseen tools? | **Supported (exploratory)** | strict subsets of two sets: +9 to +13 pp forced choice |
| Does it transfer to unseen tool families? | **Partially supported (exploratory)** | +14 to +16 pp on a 75-request, 4-family strict subset of an inspected set; the family-disjoint confirmatory test is registered, not run |
| Is the propensity / discrimination distinction replicated? | **Supported within Qwen**, with a new instance | hard-negative SFT raises discrimination and abstention simultaneously, and the net joint effect depends on familiarity |

## 4. Effect on the manuscript's claims (v1.2, F3 wording)

| Claim | Effect of this phase |
|---|---|
| A: input-side methods give no discrimination gain | unchanged (no new input-side evidence); the novelty context is narrowed by the 2026 literature (ACL-0) |
| B: SFT gain is large | unchanged |
| C: the gain is mainly discrimination | **strengthened (exploratory):** it transfers to leakage-strict unseen tools on confirm2 (+9.1 vs +9.3 seen) and UTRB-v1, and to strict held-out families on UTRB-v1 |
| D: SFT vs 7B | **unchanged: secondary.** UTRB-v1 strict unseen tools favour SFT (+8.2 forced), but this is post hoc and confirm3's unfamiliar subset did not. Do not promote. |
| E: threshold transfer | unchanged |
| F: SFT ≥ GRPO | unchanged |
| **New, candidate:** hard negatives act on both axes | **exploratory**; registered as P6 + secondary contrasts on the clean split |
| **Correction:** UTRB-v1 held-out-family track | **46 % leaky** under strict rules; must not be used for any family claim (v1.2 does not) |
| **External validity** (one family) | **unchanged: still the main weakness** |
