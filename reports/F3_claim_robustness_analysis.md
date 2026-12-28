# F3 — Robustness of the principal claims (D-105)

This report weighs each principal Paper 1 claim against three bodies of evidence:
- the registered results (UTRB-v1 screening, confirm2 and confirm3 confirmation, the Paper-1 confirm replication);
- the automated data-quality audit (`reports/F1_automated_data_quality_audit.md`);
- the post hoc sensitivity analyses (`reports/F2_statistical_sensitivity_analysis.md`).

The decision rules that F2 applies were frozen before its results existed. F3 adds no analysis. It states, for each
claim, the wording that the evidence supports.

**Evidence classes used below.**

| Class | Meaning |
|---|---|
| **Confirmed** | a registered contrast on a sealed set evaluated once |
| **Screening** | a registered contrast on UTRB-v1, which was inspected during development |
| **Exploratory** | post hoc, including every F2 analysis |
| **Descriptive** | a single run, a cross-set comparison or an estimate |

No human label validation exists. The research owner declined human annotation. Every label is rule-derived, and the
automated F1 checks do not establish semantic label validity.

---

## Claim A — Input-side optimization did not reach the prespecified +3 pp improvement

**Registered evidence.**
- **Confirm3 (E1, confirmed): six of six contrasts are confirmed nulls.** C1–C6 range from −0.50 to +0.50 pp, and
  every 95 % upper bound is ≤ +1.41 pp. The arms are:
  - 7B: Q2, P3T, QC2, P0-Cal;
  - 1.5B base: L3, P3.
- **UTRB-v1 (screening): no variant's CI excluded zero in the positive direction.** This covers S1–S4 and E2, 26
  description and prompt variants plus GEPA. The 1.5B prompts were harmful.

**Sensitivity (F2, exploratory).**
- **Every flag-based exclusion** (ambiguity, semantic neighbours, heuristic flags, all flags combined) keeps every
  upper bound below +3 pp. The largest is +2.61.
- **Exposure exclusions (S3a).** The familiar-gold exclusion is the only one feasible on confirm3. In it, C6 (1.5B P3)
  is **+5.46 [+3.54, +7.44]**.
  - S3a is 88 % NO_CALL items. The prompt's effect is unchanged in kind: NO_CALL +7.4, correct tool −9.0, forced
    choice −3.5.
  - The positive joint value is the prompt's shift towards abstaining, weighted by a NO_CALL-heavy mix.
- **The same label-mix effect on UTRB-v1.** When tool tracks are paired with all NO_CALL items (NO_CALL share
  26 % → 50 %), the propensity-shifting prompts gain:
  - P3T upper bound up to +4.31;
  - P3 up to +4.57.
- **Per K.** One item per request gives wider CIs. C6 at K = 10 is +3.64 [+0.68, +6.59]; at K = 100 it is −5.68.
- **Random label noise.** Every null holds in ≥ 99.8 % of symmetric draws up to ε = 0.20, and in ≥ 95 % of one-sided
  draws at ε = 0.10. At ε = 0.20 one-sided, C6 holds in 26 %.
- **Targeted errors** on 9–16 requests (2–4 %) would lift an upper bound to +3 pp.

**Assessment.**
- **Robust:** the input-side arms did not improve *tool discrimination* (forced choice), on any set or subset.
- **Qualified:** whether a propensity-shifting prompt raises *joint* accuracy depends on the share of NO_CALL items
  in the evaluation. At confirm3's registered 50 % mix, no arm reached +3 pp. When NO_CALL items dominate, the 1.5B
  P3 prompt does, at the cost of correct-tool accuracy.
- **Not shown:** that prompt optimization is ineffective in general. The result bounds the optimizers and
  configurations tested.

**Final wording.**
> On the independent confirmation set (50 % NO_CALL), none of the six preselected tool-description and agent-prompt
> arms reached the prespecified +3 pp improvement in joint accuracy (all upper bounds ≤ +1.41 pp). None improved
> forced-choice tool discrimination. Their effects on joint accuracy were changes in how often the router abstains,
> so their sign and size depend on the share of NO_CALL items. On a NO_CALL-dominated subset (88 % NO_CALL), one
> 1.5B prompt exceeded +3 pp while lowering correct-tool accuracy. These results bound the optimizers we tested,
> not prompt optimization in general.

**Strength:** strong for "no discrimination gain" and for "no +3 pp joint gain at the evaluated mix"; moderate for
joint accuracy across label mixes.

---

## Claim B — SFT improves the 1.5B router substantially

**Registered evidence.**

| Set | SFT − base (joint) | Class |
|---|---|---|
| Paper-1 confirm (1,388 items; three seeds) | +7.08 [+5.69, +8.57] | confirmed |
| UTRB-v1 | +13.38 | screening |
| confirm2 | **+16.35 [+14.38, +18.42]** | confirmed |
| confirm3 | **+16.18 [+13.91, +18.45]** | confirmed |
| confirm3, SFT − base with the best description library (C8) | +16.68 | confirmed |

The smaller Paper-1 gain is on a lexically easy split, where BM25's top-1 is the gold on 94–98 % of standard items.

**Sensitivity (F2).**
- **Feasible confirm3 subsets.** C7 ranges from +15.40 to +16.78, with every lower bound ≥ +13.11. This includes:
  - the familiar-gold exclusion: +16.31 [+13.33, +19.31];
  - all flags removed: +15.40 [+13.11, +17.70].
- **Confirm2 subsets.** +14.97 to +17.51. It is as large on unseen tools (+17.03) as on seen tools (+17.51).
- **Label noise.**
  - Under 20 % symmetric random noise the mean SFT − base is +9.7 pp, and the lower bound stays above +3 pp in
    every draw.
  - Targeted errors would have to hit 31 requests (7 %) to bring the lower bound to +3, and 53 to bring the point
    estimate to 0. Each of these requests would have to be one that favours the base model.

**Assessment.** **Robust.** The gain is large on every set and survives every feasible exclusion and every noise
level tested. Its *size* depends on the set: it is larger where the base model over-calls. Its *sign and
substance* do not.

**Final wording.**
> SFT improved the 1.5B router by +16.4 pp (confirm2) and +16.2 pp (confirm3) in joint accuracy. The gain was
> similar on unseen and seen tools (confirm2). It remained above +15 pp when ambiguous or heuristically flagged
> items, or tool requests with training-set gold tools, were excluded, and above +9 pp under a hypothetical 20 %
> label-error rate.

**Strength: strong.**

---

## Claim C — SFT's gain is improved tool discrimination, not only a change in call propensity

**Registered evidence.**

| Set | Forced choice, base → SFT | Class |
|---|---|---|
| confirm3 | 77.8 → 91.7 (**+13.91 [+10.83, +16.94]**) | confirmed |
| confirm2 | 79.5 → 89.1 (+9.6) | confirmed |
| UTRB-v1 | 65.9 → 82.4 | screening |

- **Call-score AUROC on confirm3** rose by +0.051.
- **Call rate on confirm3** fell by 5.4 pp, so SFT also abstains more. Both mechanisms are present.

**Sensitivity (F2, exploratory).**
- **Forced choice across feasible confirm3 subsets:** +12.5 to +13.9.
  - Familiar-gold exclusion: +11.72 [+5.88, +18.46], 29 requests.
  - Forced choice grows with K, from +6.8 at K = 5 to +22.7 at K = 100.
- **Forced choice under label noise** holds at ε = 0.20 in 88 % of symmetric draws.
- **Oracle propensity bound.**
  - Re-thresholding the base model's own exact call score at SFT's call rate gives 79.09.
  - Even at the joint-optimal threshold chosen on confirm3 itself, the base reaches only 79.36.
  - SFT stays +13.55 [+11.36, +15.64] ahead. A threshold, even an optimistic one, recovers 2.6 of the 16.2 pp.

**Assessment.** **Robust.** Most of SFT's joint gain is a discrimination gain:
- forced choice +13.9;
- the base model cannot reach SFT by moving its threshold.

A smaller part is propensity: SFT abstains more on NO_CALL items, contributing +16.7 pp NO_CALL accuracy on confirm3.
The two can be separated because forced choice does not depend on the call threshold.

**Final wording.**
> SFT's gain was predominantly a gain in tool discrimination. Forced-choice accuracy rose by +13.9 pp on confirm3
> and +9.6 pp on confirm2, and no threshold on the base model's own call score closed more than 2.6 of the 16.2 pp
> joint gap.

**Strength: strong.**

---

## Claim D — SFT versus the prompted 7B

**Registered evidence.** C9 SFT − 7B P0:

| Set | Δ | Class |
|---|---|---|
| UTRB-v1 | +1.65 [−0.39, +3.70] | screening |
| confirm2 | +0.23 [−1.67, +2.07] | confirmed; no difference detected |
| confirm3 | **+2.73 [+1.05, +4.36]**, Holm p = 0.015 | confirmed; difference detected |

On confirm3, forced choice is +2.27 [−0.27, +4.78], not detected. With both models at their frozen thresholds the
difference is +0.59 [−1.23, +2.32].

**Disclosure: confirm3 favours familiar tools.**
- All 220 confirm3 tool requests are seen-tool requests.
- 191 of 220 (87 %) have a gold tool that is also a gold in SFT's training data.
- The 7B was not trained on these tools.

**Sensitivity (F2, exploratory).** The frozen downgrade rule fired on both of its criteria.
- **Familiar-gold exclusion:** +0.32 [−1.60, +2.13]. No difference is detected once the 191 familiar-gold requests
  are removed. Only 29 tool requests remain, and their tool-side component is +2.76 [−1.60, +7.83], too imprecise
  either way.
- **Adversarial label errors.** Three targeted requests (0.68 % of 440) make the lower bound ≤ 0. Nine make the point
  estimate ≤ 0. Under the milder drop model, 9 requests break significance.
- **Random label errors.** At ε = 0.10 the CI excludes 0 in 81 % (symmetric) or 54 % (one-sided) of draws. At
  ε = 0.20, in 46 % or 3 %.
- **Other confirm3 subsets.** Ambiguous requests removed +2.21; heuristic flags removed +1.55 [+0.05, +3.00]; all
  flags removed +1.76; three of five per-K CIs include 0.
- **Confirm2 subsets:** no difference detected in any subset except one NO_CALL-source subset (+2.30). Seen-tool
  subset −1.72 [−3.83, +0.40].
- **Disagreement decomposition.**
  - On confirm3, SFT wins 128 and the 7B wins 68 of the 196 disagreement items. The net advantage is entirely on tool
    items: net +60, of which 32 are 7B wrong-tool and 28 are 7B missed-call items. NO_CALL is net 0.
  - Wrong-tool disagreements depend on whether the rule-derived gold is the only acceptable tool. Missed-call
    disagreements depend on whether the request truly needs a tool. Both are exactly the label decisions that were not
    human-validated.
- **Oracle threshold.** The 7B at its test-set-optimal threshold still trails SFT by +2.45 [+0.77, +4.05]. The
  difference is not a threshold artifact; it is a tool-item difference, and that is where it is label-dependent.

**Assessment.** **Fragile; downgraded.** The confirm3 result is a registered positive, but it does not survive the
familiar-gold exclusion. A handful of targeted label errors would reverse it, and it was not detected on the two
other sets. It must not be a headline, and it must not be read as "a 1.5B router beats a 7B router".

**Final wording.**
> On confirm3, the fine-tuned 1.5B router at least matched the prompted 7B. The registered difference (+2.7 pp
> [+1.0, +4.4]) was confined to tool items whose gold tools mostly occurred in SFT's training data (87 %). It was
> not detected when those requests were excluded, could be reversed by label errors on a few requests, and was not
> detected on confirm2 (+0.2) or UTRB-v1 (+1.6). We treat it as a secondary, label-dependent observation, not as
> evidence that the smaller model is better.

**Strength: weak** (secondary; label-dependent; familiar-tool advantage).

---

## Claim E — A frozen SFT threshold helped on confirm2 (+3.4) but hurt on confirm3 (−2.1)

**Registered evidence.** SFT-Cal − SFT (frozen τ on the top-20 call score):

| Set | Δ joint | Class |
|---|---|---|
| confirm2 | +3.45 | confirmed: the τ was frozen before evaluation, the contrast is descriptive |
| confirm3 | −2.14 [−3.73, −0.59] | confirmed |
| UTRB-v1 | +0.39 | screening |

**Documented distribution differences (F1, F2; descriptive).**
- **Tool items.** SFT's call score is nearly the same on all three sets (medians 5.75 / 6.00 / 5.88). The threshold
  therefore turns a similar share of tool items into missed calls: 11.3 / 11.8 / 13.3 %.
- **NO_CALL items: the sets differ sharply.**

| | UTRB-v1 | confirm2 | confirm3 |
|---|---|---|---|
| NO_CALL items above τ (unnecessary calls the threshold can remove) | 71.4 % | 10.8 % | 1.5 % |
| raw SFT NO_CALL accuracy | 13.1 % | 75.9 % | 94.8 % |

- **NO_CALL construction differs.**
  - Every confirm2 NO_CALL item contains 1–7 tools that the source dataset offered with that request. The mean is
    2.0 for xLAM irrelevance and 2.6 for When2Call.
  - No confirm3 NO_CALL item does. Its candidates are also further from the request (median maximum cosine 0.45,
    against 0.51 on confirm2 and 0.62 on UTRB-v1).
- **The arithmetic of the reversal.**
  - On confirm2 the threshold removes many unnecessary calls (NO_CALL +13.3) at a moderate tool cost (−6.5): net
    +3.45.
  - On confirm3 there are almost no unnecessary calls left to remove (NO_CALL +3.7), and the tool cost is similar
    (−8.0): net −2.14.

**What is not established.**
- That NO_CALL construction *causes* the different score distributions. The sets also differ in source dataset (xLAM
  and When2Call vs BFCL live irrelevance), language mix (confirm3 includes non-English irrelevance rows) and tool
  familiarity.
- Construction was not manipulated while holding the others fixed.

**Final wording.**
> A threshold frozen on development data raised SFT's joint accuracy on confirm2 (+3.4 pp) but lowered it on
> confirm3 (−2.1 pp). The difference is accounted for by the NO_CALL score distributions. On confirm2, 10.8 % of
> NO_CALL items, which offer the source dataset's own unsuitable tools, fall above the threshold. On confirm3, which
> offers no such tools, 1.5 % do, while the threshold's cost on tool items is similar. We attribute the reversal to
> these documented differences in NO_CALL construction and source as a hypothesis. It was not tested by
> manipulation.

**Strength:** strong for the reversal as an observation; the causal explanation is a hypothesis.

---

## Claim F — SFT versus GRPO

**Registered evidence: Paper-1 confirm, confirmed, three seeds.**

| Contrast | Δ [95 % CI] | Result |
|---|---|---|
| SFT − GRPO from base | +2.86 [+1.95, +3.79] | every seed pair |
| SFT − GRPO at matched GPU time (0.35 vs 0.41 GPU-h) | +3.12 [+2.16, +4.13] | |
| SFT − GRPO on the same 1,200 prompts | +0.72 [−0.29, +1.73] | inconclusive; SFT used 9.5× less GPU time |
| (SFT → GRPO) − SFT | −0.43 | equivalent within ±1 pp (90 % CI [−0.79, −0.14]) |

**Other evidence.**
- **Confirm2 (confirmed), three seeds each:** SFT 82.55 ± 0.63 vs GRPO from base 72.19 ± 2.10 (joint). Forced choice
  89.19 ± 0.10 vs 82.72 ± 0.38.
- **Best GRPO variant (GRPO-anchoring from HN-SFT):**
  - confirm2: +1.71 [+0.82, +2.63] over its HN-SFT start, with forced choice unchanged (88.6 vs 88.1);
  - confirm3 (descriptive): −5.55 [−7.77, −3.41] vs SFT, forced choice −1.36 [−3.18, +0.45], NO_CALL 99.1 %,
    missed calls 20.0 %.
- **Reward saturation (diagnostic, development data).** The share of 8-sample rollout groups with mixed rewards:

| Setting | Mixed groups |
|---|---|
| base start | 39.5 % |
| step 300 of GRPO from base | 7.6 % |
| at the SFT checkpoint | 10.8 % (87.5 % of prompts all-correct) |
| during GRPO from SFT | 12 % (88 % zero-variance groups), with KL 10–20× below GRPO from base |

**Sensitivity (F2).** GRPO-anchoring − SFT changes sign with the label mix:
- confirm2 NO_CALL-heavy subsets: +3.2 to +6.8;
- confirm2 subsets with fewer NO_CALL items: −4.4 to −5.8;
- confirm3: −4.3 to −5.6 over feasible subsets.

Its forced choice stays within ±1.4 pp of SFT. This is the signature of a call-propensity difference, not a
discrimination difference.

**Assessment.**
- **Robust empirical observations, within this setting:**
  - SFT beat GRPO-from-base at matched compute, in every seed pair.
  - No GRPO variant improved forced choice beyond SFT.
  - GRPO after SFT moved the call decision.
- **Mechanism.** The observed saturation of the binary reward is a mechanism consistent with these results. It is
  not shown to hold for other reward designs, other tasks, larger models or longer training.
- **Exposure-matched comparison.** At matched prompt exposure the comparison was inconclusive.

**Final wording.**
> In this setting (Qwen2.5-1.5B, LoRA, a binary exact-match reward), SFT outperformed GRPO trained from the base
> model at matched GPU time in every seed pair. No GRPO variant improved forced-choice discrimination beyond SFT, and
> GRPO after SFT changed only the call decision. The binary reward's informative-group share fell from 39.5 % to
> 7.6 % during training and was 10.8 % at the SFT checkpoint, consistent with reward saturation. These observations
> do not establish that GRPO is generally inferior: other rewards, models and training budgets were not tested.

**Strength:** strong for the empirical comparison in this setting; the mechanism is supported but specific to the
reward design.

---

## Summary of final claim strengths

| Claim | Strength | Headline? |
|---|---|---|
| A. Input-side arms: no +3 pp joint gain at the evaluated mix; no discrimination gain | strong (joint across label mixes: moderate) | yes |
| B. SFT gain substantial | strong | yes |
| C. SFT gain is discrimination | strong | yes |
| D. SFT vs 7B | weak; secondary; label-dependent; familiar-tool advantage | **no** |
| E. Threshold reversal across NO_CALL constructions | strong observation; causal explanation a hypothesis | secondary |
| F. SFT > GRPO in this setting; GRPO moves the call decision | strong in setting; mechanism specific | yes, scoped |

**Manuscript consequences.** Each item below was decided by rules written before the F2 results:
1. **Downgrade C9** everywhere: abstract, introduction, discussion and conclusion. Wording: "at least matched".
   Report the familiar-gold sensitivity next to it.
2. **Qualify Claim A** by label mix, and state that the effects are propensity effects.
3. **Keep Claims B and C as the central findings.**
4. **Present Claim E's explanation as a hypothesis** grounded in documented distributions.
5. **Keep Claim F scoped** to the tested reward and model.
