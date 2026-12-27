# S3 — Why S2 failed: evidence on H1–H5

**Decision:** D-100.

**Sources:**
- `results/S3_analysis.json` (registered analysis);
- the latency correction in `results/S3_unified.json` (descriptive).

**Scope:** UTRB-v1, 2,840 identical items. Subgroup analyses are descriptive and not multiplicity-corrected.

## Per-cell components (%)

| Cell | Joint | NO_CALL acc. | Correct tool | Forced choice | Unnecessary call | Missed call | Wrong tool | Invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base P0 | 50.35 | 14.01 | 63.04 | 65.89 | 73.47 | 5.61 | 28.22 | 5.56 |
| base P4 | 47.68 | 23.81 | 56.01 | 59.90 | 70.20 | 8.41 | 31.73 | 4.40 |
| SFT P0 | 63.98 | 13.33 | 81.66 | 82.47 | 86.53 | 1.90 | 15.87 | 0.46 |
| SFT P4 | 62.57 | 11.97 | 80.24 | 80.86 | 87.89 | 1.52 | 17.96 | 0.25 |
| 7B P0 | 62.32 | 20.68 | 76.86 | 79.76 | 78.64 | 4.89 | 17.53 | 0.70 |
| 7B P2 | 61.76 | 23.54 | 75.11 | 79.71 | 75.65 | 7.36 | 17.01 | 0.60 |
| 7B P3 | 63.20 | 26.12 | 76.15 | 79.57 | 72.79 | 5.94 | 17.24 | 0.77 |
| 7B P4 | 62.54 | 25.44 | 75.49 | 79.14 | 73.74 | 6.56 | 17.39 | 0.63 |
| 7B P4-flat | 62.99 | 25.85 | 75.96 | 79.57 | 72.65 | 6.60 | 16.86 | 0.81 |

## H1 — Instruction sensitivity: **supported. The 7B is far less sensitive.**

**P2, the generic rewrite** (same policy, about 220 more system tokens, one mild extra sentence):
- 1.5B base: −2.29 pp, with forced choice −3.80.
- 7B: −0.56 [−1.48, +0.35], with forced choice −0.05 [−0.96, +0.89].
- Interaction I2: +1.73 [+0.28, +3.17] (Holm 0.15).

**Every arm:** every arm's interaction against base is positive (+1.7 to +2.9 pp).

**Why it matters:** the S2 observation that "longer instructions hurt" is a property of the 1.5B base router, not of these instructions in general.

**Limit of this evidence:** P2 is an imperfect length control. It differs in wording as well as length, and there is no length-only ablation, so no causal length claim is made.

## H2 — Call propensity versus decision quality: **the same propensity shift, without the tool-discrimination cost.**

**On 7B, P4 shifts the model the same way as on 1.5B base, but by about half as much:**

| Measure | P4 − P0 on 7B (pp) |
|---|---|
| NO_CALL accuracy | +4.76 [+2.83, +6.76] |
| Unnecessary calls | −4.90 |
| Missed calls | +1.66 [+0.92, +2.46] |
| Correct tool | −1.38 [−2.49, −0.28] |
| Overall call rate | −2.39 [−3.20, −1.58] |

**Forced choice:** essentially unchanged on 7B, at −0.62 [−1.67, +0.44]. On 1.5B base it fell by −5.99.

**Matched call rate:**
- **Method:** P0's V2g threshold is set to P4's V2g call rate (83.2 % against P0's greedy 86.3 %; τ = 1.31).
- **Result:** re-thresholded P0 scores **62.32 %**, the same as greedy P0. P4 − matched P0 is **+0.21 [−0.74, +1.16]**.
- **The other arms:** P2 −0.63, P3 +0.85, P4-flat +0.56; every CI includes 0.
- **Reading:** on 7B the prompts behave like a lower call threshold on P0.

**AUROC of the first-token call score:**
- **Result:** P4 0.685 vs P0 0.668, a difference of **+0.017 [+0.006, +0.027]**. P3 gives +0.017 [+0.004, +0.028]. P2 gives −0.014 [−0.024, −0.004].
- **Reading:** the structured skill slightly improves how call scores *rank* tool items against NO_CALL items. That gain does not become better greedy decisions at any matched operating point tested.
- **Caveat:** P(NO_CALL) falls outside the top-20 first-token log-probs on 34–41 % of 7B rows, where S1 is floored. These AUROCs are therefore partly P(call)-only rankings.

**Conclusion:**
- No prompt improves 7B decisions at a matched call rate.
- The extra NO_CALL accuracy is again mostly call propensity.
- What differs from 1.5B is that the 7B pays almost no tool-discrimination cost for it.

## H3 — Tool discrimination by subgroup: **the prompts help nowhere; they hurt most on ambiguous and dense items.**

P4 − P0, joint pp (7B and 1.5B base), with forced-choice change for tool items:

| Subgroup | Items | Base ΔJ | 7B ΔJ [95 % CI] | 7B Δ forced |
|---|---:|---:|---|---:|
| Seen tool | 670 | −7.46 | −2.09 [−4.46, +0.18] | −1.49 |
| Unseen tool | 725 | −6.76 | −1.66 [−3.40, 0.00] | −1.52 |
| Unseen family | 710 | −6.90 | −0.42 [−2.10, +1.42] | +1.13 |
| NO_CALL | 735 | +9.80 | +4.76 [+2.83, +6.76] | — |
| Ambiguous (UTRB flag) | 465 | −3.87 | **−3.44 [−6.73, −0.22]** | −1.72 |
| Unambiguous | 2,375 | −2.44 | +0.93 [−0.09, +1.92] | −0.30 |
| High density | 456 | −3.95 | −2.85 [−5.97, +0.01] | −2.41 |
| Similar distractor present (tool items) | 1,830 | −6.67 | −1.31 [−2.55, −0.10] | −0.55 |
| No similar distractor (tool items) | 275 | −9.45 | −1.82 [−4.07, +0.56] | −1.09 |
| K = 5 / 10 / 20 / 50 / 100 | 568 each | +0.9 / −2.1 / −3.0 / −5.5 / −3.7 | +0.35 / +1.41 / −0.53 / +0.70 / −0.88 | −0.5 / −1.0 / −1.9 / 0.0 / +0.2 |

**Readings:**
- **No subgroup improves.** No subgroup shows a significant gain in tool discrimination from any prompt, on either model.
- **Where the 7B still loses:** its remaining losses sit on ambiguous and high-density items, where an instruction to abstain when unsure costs correct calls.
- **Candidate count:** on 7B there is no monotonic trend with K.

**Error categories (counts of 2,840):**

| Category | 7B P0 | 7B P4 |
|---|---:|---:|
| Unnecessary call | 578 | 542 |
| Missed call | 103 | 138 |
| Wrong tool, similar distractor present | 355 | 349 |
| Wrong tool, no similar distractor | 14 | 17 |
| Invalid | 20 | 18 |

**Items changed by P4:**
- **On 7B:** 97 fixed, 91 broken. Of the 7B's 1,070 P0 errors, P4 fixes 97.
- **On 1.5B base:** 142 fixed, 218 broken.

## H4 — Cross-model transfer: **the prompts transfer as roughly neutral, not as improvements.**

**What transfers:** the prompts were developed on 1.5B base.
- On 7B, none of them has a significant effect: −0.56 to +0.88 pp.
- On 1.5B SFT, all of them hurt: −0.9 to −1.5 pp.

**Error attribution:** each of 1.5B base P0's 1,410 errors is checked against three fixes (counts overlap):

| Fix | Errors fixed |
|---|---:|
| The P4 prompt (on base) | 142 |
| SFT (P0) | 476 |
| The 7B checkpoint (P0) | **502** |
| None of the three | 716 |

**By error type:**
- **Wrong tool:** the 7B fixes 292 and SFT 315; the prompt fixes 33.
- **Unnecessary calls:** most remain unfixed by anything (427 of 540).

**Reading:**
- Model capability (larger checkpoint or post-training) removes the tool-discrimination errors.
- Prompting does not.
- As registered, a null result for transferred prompts does not rule out a 7B-optimized prompt.

## H5 — Instruction organization: **no meaningful format effect.**

**On 7B:**
- **Accuracy:** P4 (numbered modules, 298 system tokens) − P4-flat (one paragraph, 263 tokens) is **−0.46 [−1.02, +0.11]**. The flat version is slightly ahead, as on 1.5B base (−1.09, significant there).
- **Invalid outputs:** 0.63 vs 0.81 %.
- **Output tokens:** 4.61 vs 4.61.
- **Latency:** identical (see the efficiency report).

**Caveat:** the inputs differ in text as well as layout, so this is a format-plus-wording comparison, not a test of modularity as such.

**Conclusion:** organizing the same rules into modules gives no accuracy benefit at either size.

## Summary of the S2 failure hypotheses

| Hypothesis | Verdict |
|---|---|
| H1 instruction sensitivity | **supported**: the S2 harm is largely 1.5B-specific. The 7B tolerates the longer instructions (interaction +1.7 to +2.9 pp vs base). |
| H2 propensity, not decisions | **supported on 7B as well**: the gains match a re-thresholded P0. AUROC is slightly better, but there is no operational gain. |
| H3 tool discrimination | **no improvement anywhere**. The 7B avoids 1.5B's discrimination loss but still loses on ambiguous and dense items. |
| H4 transfer | the prompts transfer as **neutral** to 7B and **harmful** to SFT. This is not a test of 7B-specific optimization. |
| H5 organization | **no meaningful effect**; flat ≥ modular. |
