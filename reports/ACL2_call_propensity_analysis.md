# Paper 1 ACL extension — ACL-2: call propensity vs tool discrimination

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Sources:**
- registered levels and contrasts: `results/ACL2_analysis.json`;
- exploratory threshold transfer and matched-rate-by-track analyses: `results/ACL4_secondary.json`;
- rendered tables: `results/ACL4_tables.md`.

**Framing (signal-detection terms; ACL-0):**
- **Call propensity** is the criterion: how often the router calls a tool.
- **Call discrimination** is the call-score AUROC: separating tool requests from NO_CALL requests.
- **Tool discrimination** is forced-choice accuracy: picking the right tool when made to choose.

## 1. Three axes per arm

All items. Forced choice is over tool items.

| Arm | Call propensity | False-call rate | Missed-call rate | Call AUROC | Forced choice | Joint |
|---|---|---|---|---|---|---|
| Granite M0 | 87.6 | 81.9 | 6.5 | 0.564 | 76.2 | 57.3 |
| Granite M1 (dev τ) | 82.2 | 74.1 | 14.9 | 0.564 | 76.2 | 56.4 |
| Granite M2 (P3) | 76.5 | 68.9 | 16.8 | 0.544 | 74.1 | 54.8 |
| Granite M3 | 90.8 | 86.7 | 7.1 | 0.543 | 82.7 | 62.5 |
| Granite M4 | 86.0 | 61.6 | 4.5 | 0.810 | 85.6 | 71.0 |
| Qwen M0 | 92.4 | 90.1 | 3.8 | 0.510 | 68.9 | 51.0 |
| Qwen M1 (dev τ) | 58.9 | 58.1 | 40.8 | 0.510 | 68.9 | 41.5 |
| Qwen M3 | 92.8 | 87.9 | 5.0 | 0.554 | 82.1 | 62.1 |
| Qwen M4 | 81.6 | 52.4 | 7.7 | 0.827 | 83.4 | 70.6 |

## 2. Findings

1. **Standard SFT (M3) works on tool discrimination, not on propensity.**
   - Its call rate stays within 3 pp of M0 in both families.
   - Its call AUROC stays at chance level (0.54–0.55).
   - All of its joint gain is on tool items: joint on tool items +8.0 (Granite) and +13.4 (Qwen); on NO_CALL items −2.9 (Granite) and +4.8 (Qwen).

   This is the propensity-independent gain that Paper 1 claims, and it now holds in a second family.
2. **Hard-negative SFT (M4) moves the call decision, and not only the criterion.**
   - **Criterion:** the call rate falls by 4.8 pp (Granite) and 11.2 pp (Qwen) relative to M3.
   - **Sensitivity:** the call AUROC rises from 0.54–0.55 to 0.81–0.83.
   - **Matched call rate:** M0 re-thresholded to M4's own call rate reaches joint 57.1 (Granite) and 47.7 (Qwen), against M4's 71.0 and 70.6. M3 re-thresholded to M4's rate reaches 62.0 and 60.6 (exploratory, `ACL4_secondary.json`), so it also stays well below M4.

   **Correction:** D-106 read the post hoc UTRB-v1 pattern as "hard negatives act mainly on propensity". On ACL-1 that reading is **not supported**: hard negatives raise the *sensitivity* of the call decision.
3. **Calibrating the threshold on the base model does not help, and can hurt badly.**
   - M1's threshold maximizes dev joint accuracy. Dev is 50 % NO_CALL; eval is 26 % NO_CALL by item, so the threshold over-abstains on eval.
   - Qwen M1 loses 9.5 pp joint: the missed-call rate goes from 3.8 to 40.8 %.
   - Granite M1 changes joint by −1.0 [−2.3, +0.3].
   - With M0's call AUROC near 0.5, no threshold can do much: the base models' first-token call score barely separates tool requests from NO_CALL requests.

   The comparison "SFT vs calibrated threshold" (P3) is therefore easy to pass. The informative test is the matched call rate (finding 2), and it also favours SFT.
4. **Dev-fitted thresholds transfer to unseen families no better than to seen tools** (exploratory; each arm's own dev threshold applied to eval).

   Missed-call rate on held-out families, untuned → at dev τ:

   | Arm | Untuned | At dev τ |
   |---|---|---|
   | Granite M3 | 11.6 | 22.1 |
   | Qwen M3 | 6.0 | 29.4 |
   | Qwen M4 | 11.1 | 21.1 |
   | Granite M4 | 6.3 | 6.3 (τ ≈ 0.17, essentially the greedy decision) |

   The prevalence shift between dev and eval dominates, and it acts in the same direction on every track.
5. **The transferred prompt (M2, Granite) lowers propensity indiscriminately.**
   - The call rate falls 11 pp;
   - NO_CALL accuracy rises +11.6;
   - tool-item joint falls −7.5 and forced choice −2.2.

   This matches the 2026 literature's observation that prompting moves call rates without improving discrimination. It is a transferred, not an optimized, prompt.

**Seed 43** reproduces findings 1–3:
- M3 call AUROC 0.55 in both families; M4 0.81 (Granite) and 0.80 (Qwen);
- M0 at M4's call rate: 56.9 vs 70.5 (Granite) and 49.1 vs 68.1 (Qwen).

## 3. Implications for the manuscript

- **Supported in two families:** "SFT improves tool discrimination at an unchanged call propensity".
- **Revised:** "hard negatives mainly lower propensity" (D-106, exploratory) becomes "hard negatives improve call/no-call discrimination (AUROC +0.27) and add a small further gain in tool discrimination".
- **Threshold baselines:** they must be reported together with prevalence. A dev-fitted threshold is prevalence-specific, and the evaluation prevalence (26 % NO_CALL by item) differs from dev (50 %).

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — ACL-2: call-propensity analysis

**Decision:** D-106. **Date:** 2026-12-28.

**Status:**
- **Cross-family call-propensity analysis:** registered, **not run** (no GPU).
- **This report:**
  1. fixes how propensity and discrimination are separated in the registered analysis;
  2. gives the existing Qwen evidence by tool familiarity (post hoc, UTRB-v1), which motivates the registered secondary contrasts.

## 1. How the registered analysis separates the two axes

**Discrimination: which tool, given that a tool is needed.**
- **forced-choice accuracy:** a structured choice over candidate names, with no NO_CALL option, on tool items;
- **tool-call precision:** correct tool / calls.

**Propensity: whether to call.**
- **call propensity:** calls / items;
- **false tool-call rate:** calls on NO_CALL items;
- **missed-call rate:** NO_CALL on tool items;
- **call-score AUROC:** on S1 = log p(call) − log p(NO_CALL). It is a *ranking* measure of the call decision, independent of the threshold.

**Controls.**
- **M1, the calibrated threshold.** M0 with an S1 threshold fitted on dev only. A post-training gain that M1 reproduces is a propensity gain.
- **Matched call rate.** M0 is re-thresholded to M3's / M4's call rate on its own S1 score. This is descriptive: it uses the evaluation set and is never a method.
- **Oracle bound (F2 method).** M0's best possible threshold on the evaluation set. It is an upper bound on what any threshold can do.

**Joint accuracy is a label-mix mixture:**

  joint = π · (NO_CALL accuracy) + (1 − π) · (correct-tool accuracy), with π = 0.26 on the ACL-1 eval.

Every propensity effect is therefore reported **with its sign at other π** (secondary; the full prevalence-shift analysis is Tier 3).

## 2. Existing evidence: propensity depends on tool familiarity (UTRB-v1, Qwen, post hoc)

From `results/ACL3_posthoc_utrb.json`. Tool tracks give forced choice / missed-call rate (%), all requests.

| Arm | NO_CALL accuracy | Seen tool | Unseen tool | Unseen family |
|---|---:|---|---|---|
| Base 1.5B | 14.0 | 62.5 / 6.7 | 74.8 / 5.2 | 60.0 / 4.9 |
| Original SFT | 13.1 | 81.2 / 1.0 | 88.7 / 0.6 | (invalid: trained) |
| Control SFT (random negatives) | 19.6 | 76.3 / 11.0 | 84.7 / 6.8 | 73.2 / 16.3 |
| **Hard-negative SFT** | **73.5** | 81.5 / 13.7 | 87.2 / 13.9 | 76.2 / **28.2** |
| Qwen2.5-7B | 20.7 | 79.4 / 3.3 | 84.6 / 4.0 | 75.2 / 7.3 |

**Readings:**
1. **The original SFT and the 7B raise discrimination without raising abstention.** Their missed-call rates stay low on every track.
2. **Hard-negative SFT moves both axes at once:**
   - **Discrimination** improves on every track (forced choice +16 to +19 pp over base on seen tools and families).
   - **The criterion** shifts strongly towards NO_CALL: NO_CALL accuracy goes from 14 to 74 %.
   - **The criterion shift depends on familiarity:** missed calls are 13.7 % on seen tools and 28.2 % on held-out families.
   - **The net effect:** the joint gain on unfamiliar families shrinks to +5.6 pp [−2.7, +13.9] (strict subset), against +12.8 for control SFT.
3. **The pattern holds on confirm2** (§3b of the [unseen-tool report](ACL3_unseen_tool_generalization.md)). Hard-negative SFT's forced choice rises by +11.1 pp on strict unseen tools while its joint correct-tool rate falls by 8.3 pp.

**Interpretation (hypothesis, for the registered test).** Hard-negative training teaches the router that a plausible-looking candidate is often wrong. On unfamiliar tools the model lowers its willingness to call, not only its errors. Discrimination and propensity are therefore not independent consequences of training data design. The registered P6 contrast and the secondary contrasts below test this on the clean split for two families:
- missed-call rate, M4 − M3, by track;
- joint correct-tool, M4 − M3, by track;
- the AUROC difference.

## 3. Existing evidence on the calibration control (from E1 / F2, unchanged)

- **Input-side methods.** On confirm3, every input-side NO_CALL gain was matched by a calibrated threshold on the unchanged model.
- **SFT on confirm3:**
  - forced choice +13.9 pp;
  - call-score AUROC +0.051;
  - call rate −5.4 pp.
- **Oracle threshold.** The best possible threshold on the base model recovers 2.6 of SFT's 16.2 pp.

The registered P3 (M3 − M1) tests the threshold control on Granite with a dev-fitted threshold.
