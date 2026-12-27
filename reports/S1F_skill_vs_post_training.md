# S1-F — Skill optimization versus model post-training

**Decision:** D-097.
- Screening evidence on UTRB-v1: identical 2,840 items in every cell; paired, request-clustered 95% CIs; Holm over the six registered contrasts.
- Source: `results/S1_analysis.json`. Exploratory additions come from `results/S1_posthoc.json` and are marked.

## 1. Registered contrasts

| Contrast | Question | Joint Δ (pp) | Holm p |
|---|---|---|---:|
| C1 E1 − E0 | structured vs original (base) | +0.07 [−0.74, +0.88] | 1.00 |
| C2 E2 − E0 | generic rewrite vs original (base) | −0.25 [−1.13, +0.70] | 1.00 |
| C3 E3 − E2 | error-driven vs generic (base) | +0.25 [−0.49, +0.99] | 1.00 |
| **C4 E3 − E0** | **base + optimized skills vs base + original (primary)** | **+0.00 [−0.81, +0.81]** | 1.00 |
| C5 E7 − E4 | SFT + optimized (transferred) vs SFT + original | −0.32 [−0.85, +0.25] | 1.00 |
| C6 E3 − E4 | base + optimized skills vs SFT + original | **−13.38 [−15.46, −11.27]** | < 0.001 |

**Descriptive:**

| Contrast | Joint Δ (pp) |
|---|---|
| E4 − E0 (the SFT gain on these items) | **+13.38 [+11.30, +15.46]** |
| E5 − E4 | +0.14 [−0.49, +0.81] |
| E6 − E4 | +0.04 [−0.53, +0.63] |
| E7 − E6 | −0.35 [−0.85, +0.14] |
| E3 − E1 | −0.07 [−0.81, +0.70] |

**Reading the contrasts:**
- **C6.** Skills do not replace SFT here, and that conclusion does not rest on a non-significant difference: the gap is −13.4 pp with a CI far from 0.
- **C4.** A gain larger than +0.81 pp from the optimized library on base is ruled out at 95%.

## 2. Fraction of the SFT improvement recovered by skills

The fraction is (E_lib − E0) / (E4 − E0), on the identical items, with a paired bootstrap CI:

| Library | Recovered fraction |
|---|---|
| L3 error-driven | **0.00 [−0.06, +0.06]** |
| L1 structured | 0.01 [−0.06, +0.07] |
| L2 generic | −0.02 [−0.09, +0.05] |

**No library recovers more than about 6% of the SFT gain** (upper 95% bound).

## 3. Complementarity and transfer (base → SFT)

**Transfer.** The base-optimized library, applied unchanged to SFT, gives −0.32 pp [−0.85, +0.25].
- There is no measurable transfer benefit, and no significant harm.
- By partition (registered): direct +0.43, exposed −0.44, untouched −0.32. The untouched change is at the serving-noise floor.

**Complementarity.**
- Skill optimization adds nothing on top of SFT (C5 ≈ 0).
- It adds nothing on base either (C4 = 0).
- The interaction (C5 − C4) is −0.32 pp, so the two are neither complementary nor substitutes on this benchmark.

**Why transfer is uninformative here.** The SFT checkpoint is close to **insensitive to descriptions**:
- on items whose gold was rewritten, joint 80.0 → 80.4;
- forced choice +0.0 (L3) and +1.2 to +1.8 (L1 / L2), every CI including 0 (exploratory).

A null transfer result is therefore not evidence that the edits were model-specific. The SFT router simply does not read the new text differently.

## 4. Tool discrimination vs call propensity

**Aggregate (registered):**

| Contrast | Forced choice (discrimination) | Call rate, tool items | Call rate, NO_CALL items (unnecessary calls) |
|---|---|---:|---:|
| C4 base L3 − L0 | −0.48 [−1.40, +0.43] | +0.05 | +1.77 |
| C1 base L1 − L0 | +0.10 [−0.90, +1.14] | −0.86 | −0.27 |
| C2 base L2 − L0 | +0.10 [−1.02, +1.25] | −0.62 | +0.82 |
| C5 SFT L3 − L0 | −0.38 [−1.04, +0.32] | +0.14 | +0.14 |
| C6 base L3 − SFT L0 | −16.58 [−19.05, −14.15] | −6.56 | −11.84 |

**By partition, base, UTRB-v1 (exploratory):**

| Library | Direct: forced choice | Direct: call rate | Exposed: forced choice | Exposed: call rate |
|---|---|---:|---|---:|
| L3 | **+5.65 [+1.11, +10.67]** | +6.09 | −1.97 [−3.46, −0.53] | −1.38 |
| L1 | +8.85 [+4.68, +13.20] | +5.77 | −2.00 | −3.14 |
| L2 | +6.91 [+1.67, +12.65] | +4.00 | −1.42 | −2.27 |

**Base model.** On its own items, a rewritten description improves both discrimination (forced choice) and the decision to call. On items where it is a distractor, both get worse. These effects cancel in aggregate.

**SFT vs base (C6).**
- SFT's advantage is mostly **discrimination**: +16.6 pp forced choice.
- SFT also calls more often: +6.6 pp on tool items, but also +11.8 pp on NO_CALL items, which is why its NO_CALL accuracy is no better.
- Skill optimization moved neither dimension in aggregate.

## 5. Which routing errors need post-training rather than skill optimization?

The base L0 errors on UTRB-v1 (1,406 items) are classified by whether skills (E3), SFT (E4), both, or neither fix them:

| Base L0 error type | Errors | Fixed by skills only | Fixed by SFT only | Both | Neither |
|---|---:|---:|---:|---:|---:|
| wrong tool | 586 | 3 | **282** | 30 | 271 |
| unnecessary call (NO_CALL item) | 538 | 3 | 29 | 1 | **505** |
| invalid output | 161 | 4 | **45** | 4 | 108 |
| missed call | 121 | 1 | **68** | 15 | 37 |
| **Total** | **1,406** | **11** | **424** | **50** | **921** |

**Reading the attribution:**
- **SFT fixes 474 of the 1,406 base errors; the optimized library fixes 61, 50 of which SFT also fixes.**
- Fixes are not net gains: the library also breaks 61 previously correct items ([S1E](S1E_skill_interference_analysis.md)).
- **Wrong-tool discrimination, output-format validity and missed calls need post-training** at this model size.
- **Unnecessary calls on genuine NO_CALL requests are fixed by neither**: 505 of 538. This matches the D-095 finding that call calibration, not descriptions, is the open problem.

## 6. Cost of each route (details in [S1_cost_and_efficiency](S1_cost_and_efficiency.md))

| Route | Labelled data | Compute | Gain on UTRB-v1 (joint) |
|---|---|---|---|
| SFT (original, D-076 / D-079) | 8,000 training rows | 0.348 GPU-h training (RTX 3090) | **+13.38 pp** |
| L3 single error-driven rewrite | 1,346 O requests (5,834 items) of base predictions | 5,834 base forward passes (229 s); 891 Kimi calls, ≈ $17 (proxy) | +0.00 pp |
| L1 / L2 rewrites (no feedback) | none (selection reused) | included in the ≈ $17 | +0.07 / −0.25 pp |

**Supervision-matched reference.** Smaller SFT subsets (P1200 / P2400) exist from D-078, but were not evaluated on UTRB-v1, so no supervision-matched SFT cell exists for this comparison. It is not substituted from another dataset.

## 7. What can and cannot be claimed

**Can be claimed (screening, UTRB-v1):**
- At 1.5B, a single error-driven rewrite of 169 tool descriptions does **not** improve routing, either on the frozen base model or after SFT.
- It recovers **none** of the SFT gain; the upper 95% bound is about 6%.
- It is **indistinguishable** from length-matched generic and structured rewrites.

**Cannot be claimed:**
- Generality to other optimizers (iterative, coordinated, GEPA), to larger models, or to the 7B / Kimi routers. Those were not run.
- That descriptions "do not matter". Direct-item effects of +11 pp on base show that they do; the effect is redistributive.
- Confirmation of any of this. confirm3 is sealed and was not evaluated.
