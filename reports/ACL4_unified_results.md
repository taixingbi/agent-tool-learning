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
