# D-112 claim-evidence matrix (Paper 1, manuscript v3.0)

**Date:** 2026-12-30. **Covers:** every claim made in `paper1-tool-routing/paper/v3.0_acl_2026-12-30/`.

**Set names:** I1 = ACL-1, I2 = ACL-6, I3 = ACL-7, I4 = ACL-8. **Families:** Q = Qwen2.5-1.5B, G = Granite 3.1 2B, O = OLMo 2 7B.

**Units:** percentage points with 95 % bootstrap intervals over requests (dialogues for API-Bank). Seed 42 unless stated.

**Classes:** *strong* = registered, supported after Holm, replicated; *conditional* = holds only within a stated scope; *exploratory* = post hoc or single-seed; *inconclusive*; *contradicted*.

## 1. Claims in the paper

| # | Claim | Class | Data, families, seeds | Effect | Source | Contrary evidence and limits | Wording used |
|---|---|---|---|---|---|---|---|
| 1 | Standard SFT beats a threshold-calibrated base | **strong** | I2 (Q, G), I3 and API-Bank (Q, G, O) | +6.4 to +13.8, 8 / 8 supported; I4 +12.5 [10.2, 14.9] (descriptive) | `ACL6_analysis.json`, `D110_analysis.json`, `D112_intervals.json` | Q forced choice fell on MetaTool (−2.0). One training source | "in all three families, on the internal sets and API-Bank" |
| 2 | SFT's gain is discrimination, not propensity | **strong** | as 1 | matched rate +9.1 to +14.4; I3 and API-Bank forced +3.6 to +8.3, AUROC +8.1 to +11.6 | same | the matched rate depends on calibration transfer | "Calling more or less often cannot reproduce this gain" |
| 3 | The tested GEPA prompt changes propensity only | **conditional** | Q on I2, I3, I4, API-Bank | I2 forced −1.1 [−2.4, +0.1], AUROC +1.1 [0.0, 2.1]; I4 +0.1 and +0.1 | `ACL6`, `D110`, `D111` analyses | one optimizer, a 7B reflector, 33–46 % empty reflections; no Granite candidate was selected | "the GEPA prompt we tested"; "no general limit of prompting" |
| 4 | Hard-negative SFT hides a CALL regression against the base | **strong** for the pattern | 9 cells | 8 / 9 meet the rule; joint significantly up in 6; CALL −7 to −29 | `tab_hidden.tex` | **G on API-Bank is the exception** (CALL +15.8). Three adapters, not nine trainings. The rule was registered for I2 and applied descriptively elsewhere | "in 8 of 9 model–dataset cells" |
| 5 | Hard-negative SFT misses more calls than standard SFT | **strong** | 9 cells; seed 43 in Q and G | +8.9 to +32.8, 8 / 8 supported; seed 43 +19 to +23 | same | OLMo has one seed. **Size varies by seed:** G on API-Bank +8.9 and +23.3 | "in every cell" |
| 6 | The regression is not LoRA-specific | **exploratory** | Q, 1 seed, I3 and API-Bank | missed +24.6 and +27.6 | `D110_phasec.json` | untuned learning rate | "exploratory check with one seed" |
| 7 | The SFT ranking reverses with the NO_CALL share | **conditional** | I2, I3, API-Bank | standard SFT ahead at 10 % in 8 / 8; hard-negative ahead at 90 % in 6 / 8 | `tab_reversal.tex` | **G on API-Bank −4.0 (opposite); O on I3 +1.8 [−0.7, 4.3]** | "can flip"; "not in every model" |
| 8 | On internal sets the missed calls sit on random lists | **exploratory**, very consistent | I2, I3, I4; all families; seed 43 | random +39 to +50, hard −1 to +4 | `D112_posthoc.json`, `D112_intervals.json` | post hoc | labelled post hoc |
| 9 | With request and gold fixed, the distractors change the decision | **exploratory**, very consistent | I3, 414 pairs, 5 hard-negative models | 122–148 pairs against 1–2 the other way; other models ≤ 10 | `D112_flips.json` | post hoc; I3 only | "miss the call on the random list and get it right on the hard list" |
| 10 | On internal sets the cost is a list-dependent criterion | **exploratory** | I3 (Q, G, O), I4 | one threshold −6.5 to −8.0; one per list type −1.0 to +0.2, all intervals include 0 | `D112_posthoc.json` | uses unlabelled test scores; a diagnostic, not a rule | "mostly a criterion that depends on the kind of list" |
| 11 | On API-Bank discrimination is lost | **exploratory** | Q, G, O | within-K AUROC −2.6 to −8.0; per-K matching −4.1 to −8.0 | same | cause unknown | "We do not know why" |
| 12 | Hard-negative training lists carry a label cue | fact about the data | training file | list-only AUROC 75.9 against 45.6 | same | none | stated as fact |
| 13 | The model learned that cue | **exploratory** | I1–I4, API-Bank, external | gains of +24 to +27 where the cue is 82–84; −8 to +5 where weak | same | **MetaTool: cue 93, gain < 2.** Within a list type homogeneity predicts misses weakly (51–63). Tools Inside-Out sees a live-call drop with the reverse asymmetry | "behaves as if"; "correlational" |
| 14 | After hard-negative SFT, GRPO trades missed for false calls | **strong** within Q | I4 registered; seed 43; 0/1 reward; I3 and API-Bank descriptive | missed −13.4, false +8.6, AUROC −0.1, matched +0.7 [−0.5, 1.8] | `D111_analysis.json` | one model, 100 steps. On API-Bank AUROC +1.1 [0.8, 1.4] | "Under the tested reward formulations and training budget…" |
| 15 | GRPO after standard SFT adds no measurable discrimination | **conditional** | Q, I4, 1 seed | all < 1 point; −2.6 [−4.2, −0.9] against SFT + τ | same | most rollout groups had equal rewards | "every … change is below one point" |
| 16 | GRPO from the base adds some discrimination | **conditional** | Q, I4, 1 seed | forced +3.2 [1.7, 4.7]; AUROC +2.1; matched rate +2.2, the last two below the 3-point margin | same | forced choice: I3 +1.1, **API-Bank −0.5** | "small discrimination gains from the base model are the exception" |
| 17 | GRPO after hard-negative SFT beats that model with a calibrated threshold | **conditional** | Q, I4 | +3.0 [1.2, 4.7] | same | at a matched rate the difference is +0.7 [−0.5, 1.8]; the threshold transfers poorly | stated together with the reason |

## 2. Claims withdrawn or narrowed from v2.0

| v2.0 statement | Now | Reason |
|---|---|---|
| Hard negatives give "a genuine discrimination gain" on near-miss lists | **withdrawn** | The I2 gain (+24 to +27) is confounded with the list cue. On I3 and I4, with one distractor rule for both classes, it is +1 to +5 |
| "40 % semantic and 20 % lexical neighbours of the gold" | **corrected** | The lexical part matches the *request*, and NO_CALL training items get no semantic neighbours |
| Hard negatives "leave tool selection unchanged" | **narrowed** to internal sets | API-Bank, Q: forced choice −9.1 (seed 43: −1.0) |
| "Prompts move only the criterion" | **narrowed** to the tested prompt | one optimizer |

## 3. Not claimed

- GRPO in general can only move thresholds.
- Prompts in general cannot improve discrimination.
- Hard negatives in general harm routing.
- A scale effect from OLMo.
- Results on official benchmarks or on production traffic.
