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
