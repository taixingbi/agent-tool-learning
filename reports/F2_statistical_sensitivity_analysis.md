# F2 — Statistical sensitivity analysis (D-105; post hoc, exploratory)

> **Status.** Every analysis in this report is **post hoc and exploratory**. The registered results remain the
> primary results:
> - E1 / D-104 on confirm3: `results/E1_analysis.json`;
> - D-095 on confirm2: `results/PT_confirm2_analysis.json`;
> - the UTRB-v1 screening analyses.
>
> **Order of work.**
> 1. The exclusion criteria, noise models and decision consequences were written in
>    `reports/F2_sensitivity_preregistration.md` and hashed in `results/F2_freeze.json` (commit `4845023`)
>    before any F2 output existed.
> 2. One amendment (A1, commit `8712b4b`) fixed a dictionary path after a crash that wrote no output.
> 3. No subset was added, removed or redefined after results were seen.
>
> **Data.** Only stored predictions are used. There was no inference, and no label was changed. Confirm3 is spent;
> its stored predictions are re-analysed, and no new method is evaluated on it.

**Code and output.** `paper1-post-training/skills/f2_sensitivity.py` writes `results/F2_sensitivity.json` (92 s on
CPU).

**Statistic.**
- Pooled item-level difference in joint accuracy, in percentage points.
- Paired request-clustered bootstrap: 10,000 resamples, seed 104001, all requests of a set resampled. Items
  excluded by a subset carry weight 0.
- **Unit: the request.** The five K-variants of a request are never treated as independent.

**Reproduction check.**
- **S0 (confirm3, full)** reproduces every registered E1 estimate and CI exactly.
- **R1 (confirm2, registered 609 requests)** reproduces every registered point estimate exactly. The CIs differ by
  ≤ 0.09 pp, because confirm2's registered analysis used another bootstrap seed. Example: C7 [+14.33, +18.33] vs
  registered [+14.38, +18.42].

**Feasibility rule (frozen).** A subset with fewer than 20 tool or 20 NO_CALL requests is `infeasible` for joint
accuracy, and only its components are interpreted. Joint accuracy mixes the two labels, so a subset that changes the
label mix changes what joint accuracy weights; components are given for this reason.

**Contrasts.**

| Id | Contrast | Type |
|---|---|---|
| C1 | 7B Q2 − P0 | input-side |
| C2 | 7B P3T − P0 | input-side |
| C3 | 7B P0-Cal − P0 | input-side |
| C4 | 7B QC2 − P0 | input-side |
| C5 | 1.5B L3 − base | input-side |
| C6 | 1.5B P3 − base | input-side |
| C7 | SFT − base | post-training |
| C8 | SFT − base + L3 | post-training |
| C9 | SFT − 7B P0 | cross-model |
| D7 | GRPO-anchoring − SFT | descriptive |

---

## 1. Confirm3 subsets

### 1.1 Subset sizes (requests: tool / NO_CALL)

| Subset | Rule | Items | Tool req | NO_CALL req | Feasible |
|---|---|---|---|---|---|
| S0 full | — | 2,200 | 220 | 220 | yes |
| S1a | − ambiguous items | 2,138 | 208 | 220 | yes |
| S1b | − ambiguous requests | 2,130 | 208 | 218 | yes |
| S2a | − near-duplicates (F1 found none) | 2,200 | 220 | 220 | yes (= S0) |
| S2b | − semantic neighbours of earlier Paper 1 requests | 1,900 | 173 | 207 | yes |
| S3a | − familiar gold (gold is an SFT-training gold) | 1,245 | **29** | 220 | yes, but 88 % NO_CALL items |
| S3b | − BFCL-exposed NO_CALL | 1,185 | 220 | **17** | **no** |
| S3c | − archived Phase-2 SFT rows | 1,075 | **1** | 214 | **no** |
| S4k | one K (each) | 440 | 220 | 220 | yes (one item per request) |
| S5d | dataset-irrelevant NO_CALL only | 2,115 | 220 | 203 | yes |
| S5e | environment NO_CALL only | 1,185 | 220 | 17 | **no** (= S3b) |
| S6 | − heuristic label flags (F1) | 2,063 | 195 | 220 | yes |
| S7 | − all flags (S1b ∪ S2a ∪ S2b ∪ S6) | 1,766 | 150 | 205 | yes |

**Two exposure exclusions are infeasible by construction.** Almost every confirm3 tool request is an archived
Phase-2 SFT row (219 / 220), and almost every NO_CALL request is BFCL-exposed (203 / 220). Exposure therefore cannot
be separated from the set by exclusion. The familiar-gold exclusion (S3a) is feasible, but it leaves only 29 tool
requests.

### 1.2 Joint-accuracy contrasts by subset (Δ pp [95 % CI])

| Subset | C1 Q2 | C2 P3T | C3 P0-Cal | C4 QC2 | C5 L3 | C6 P3 |
|---|---|---|---|---|---|---|
| S0 full | +0.36 [−0.55, +1.27] | +0.50 [−0.41, +1.36] | 0.00 [−0.36, +0.36] | +0.32 [−0.50, +1.09] | −0.50 [−1.82, +0.77] | −0.14 [−1.68, +1.41] |
| S1a | +0.28 [−0.65, +1.17] | +0.42 [−0.47, +1.31] | 0.00 [−0.37, +0.37] | +0.23 [−0.60, +0.97] | −0.75 [−2.09, +0.56] | −0.05 [−1.60, +1.50] |
| S1b | +0.28 [−0.65, +1.18] | +0.42 [−0.47, +1.31] | 0.00 [−0.37, +0.37] | +0.23 [−0.60, +0.98] | −0.75 [−2.09, +0.56] | −0.05 [−1.61, +1.51] |
| S2b | +0.32 [−0.65, +1.31] | +0.84 [−0.10, +1.78] | −0.05 [−0.47, +0.36] | +0.26 [−0.63, +1.06] | −0.42 [−1.84, +0.92] | +0.68 [−0.98, +2.35] |
| S3a | +0.64 [−0.34, +1.69] | +1.61 [+0.57, +2.72] | +0.08 [−0.40, +0.56] | −0.08 [−1.28, +0.92] | −0.32 [−1.79, +1.12] | **+5.46 [+3.54, +7.44]** |
| S5d | +0.38 [−0.57, +1.31] | +0.52 [−0.42, +1.42] | 0.00 [−0.38, +0.38] | +0.33 [−0.52, +1.12] | −0.52 [−1.90, +0.81] | −0.19 [−1.80, +1.40] |
| S6 | +0.24 [−0.67, +1.15] | +0.19 [−0.68, +1.02] | −0.05 [−0.39, +0.29] | +0.15 [−0.62, +0.84] | −0.34 [−1.76, +0.99] | +0.19 [−1.40, +1.77] |
| S7 | +0.40 [−0.61, +1.39] | +0.57 [−0.39, +1.50] | −0.11 [−0.51, +0.28] | +0.28 [−0.55, +1.05] | −0.45 [−1.93, +0.94] | +0.91 [−0.83, +2.61] |

| Subset | C7 SFT − base | C8 SFT − base + L3 | C9 SFT − 7B | D7 GRPO − SFT |
|---|---|---|---|---|
| S0 full | +16.18 [+13.91, +18.45] | +16.68 [+14.36, +19.00] | +2.73 [+1.05, +4.36] | −5.55 [−7.77, −3.41] |
| S1a | +15.43 [+13.19, +17.63] | +16.18 [+13.90, +18.46] | +2.01 [+0.38, +3.58] | −5.38 [−7.61, −3.20] |
| S1b | +15.40 [+13.16, +17.62] | +16.15 [+13.87, +18.45] | +2.21 [+0.65, +3.72] | −5.59 [−7.81, −3.44] |
| S2b | +15.95 [+13.58, +18.31] | +16.37 [+13.97, +18.75] | +2.53 [+0.83, +4.21] | −5.11 [−7.40, −2.89] |
| S3a | +16.31 [+13.33, +19.31] | +16.63 [+13.63, +19.69] | **+0.32 [−1.60, +2.13]** | +1.37 [−0.87, +3.57] |
| S5d | +16.78 [+14.41, +19.10] | +17.30 [+14.90, +19.71] | +2.88 [+1.14, +4.56] | −5.82 [−8.11, −3.60] |
| S6 | +15.56 [+13.30, +17.81] | +15.90 [+13.63, +18.18] | +1.55 [+0.05, +3.00] | −4.70 [−6.89, −2.59] |
| S7 | +15.40 [+13.11, +17.70] | +15.86 [+13.49, +18.25] | +1.76 [+0.30, +3.22] | −4.30 [−6.55, −2.21] |

The infeasible subsets S3b / S5e (17 NO_CALL requests) and S3c (1 tool request) are listed in
`results/F2_sensitivity.json`. They are not interpreted for joint accuracy.

### 1.3 Reading, against the frozen consequences (§6 of the plan)

**Claim A (input-side null).** The frozen rule: if any C1–C6 reaches a CI upper bound ≥ +3 pp in S1b, S2b, S3a, S6
or S7, the claim is qualified to the subsets where it holds.
- **The rule fired once: C6 in S3a, +5.46 [+3.54, +7.44].**
  - S3a keeps all 220 NO_CALL requests but only 29 tool requests, so 88 % of its items are NO_CALL.
  - The P3 prompt's components are the same as on the full set: NO_CALL +7.36 [+5.42, +9.34], correct tool −8.97
    [−14.67, −3.45], call rate −7.55.
  - The positive joint value is therefore the prompt's propensity shift (fewer calls) weighted by a NO_CALL-heavy
    label mix. No improvement in tool selection is involved: forced choice is −3.45 here and −3.91 on the full set.
- **Every other input-side contrast in every feasible flag-based subset keeps its upper bound below +3 pp.** The
  largest is C2 in S3a, at +2.72.
- **Qualification adopted for the manuscript.**
  - The input-side arms did not reach +3 pp at confirm3's evaluated label mix (50 % NO_CALL) or in any flag-based
    exclusion.
  - For the 1.5B P3 prompt, whose effect is a call-propensity shift, joint accuracy rises above +3 pp when NO_CALL
    items dominate the evaluation, at a cost in correct-tool accuracy.

**Per-K results (descriptive).** One item per request gives wider CIs. Some per-K upper bounds reach or exceed +3 pp:

| Contrast | K | Δ [95 % CI] |
|---|---|---|
| C2 | 100 | +1.36 [−0.68, +3.64] |
| C4 | 50 | +1.59 [0.00, +3.18] |
| C5 | 50 | +1.14 [−1.59, +3.86] |
| C6 | 5 | +1.14 [−1.82, +4.32] |
| C6 | 10 | +3.64 [+0.68, +6.59] |
| C6 | 50 | +0.68 [−2.05, +3.64] |
| C6 | 100 | −5.68 [−9.09, −2.50] |

- Only C6 at K = 10 has a point estimate above +3.
- C6 varies in sign across K. NO_CALL gains at small K (+9.5 to +11.4) are offset by correct-tool losses that grow
  with K (−16.4 at K = 100).
- The per-K subsets were not in the frozen trigger list. They are reported, not used to qualify the claim. They show
  that the registered pooled estimate averages over a K-dependent trade-off for C6.

**Claim B (SFT gain).** The frozen rule: C7 / C8 are downgraded if they lose a CI lower bound > +3 in S1b, S3a, S6
or S7, or at ε = 0.10 symmetric noise in more than half the draws.
- **The rule did not fire.** C7 ranges from +15.40 to +16.78 over the feasible subsets, with every lower bound
  ≥ +13.11. This includes S3a: +16.31 [+13.33, +19.31], where the tool side has unfamiliar golds only.
- **Per K:** C7 grows with K, from +11.14 (K = 5) to +21.36 (K = 50) and +18.64 (K = 100).

**Claim D (SFT − 7B).** The frozen rule: C9 is fragile if it loses CI lower bound > 0 in S1b, S3a, S6 or S7, or if
the adversarial m(ii) ≤ 5 % of requests.
- **The rule fired on both criteria.**
  - **S3a:** +0.32 [−1.60, +2.13]. Without familiar-gold tool requests, no SFT advantage is detected. The tool-side
    component over the 29 remaining tool requests is +2.76 [−1.60, +7.83], too imprecise either way.
  - **Adversarial minimum:** m(ii) = 3 requests (0.68 %); §3.
- **Other flag subsets:**
  - S1b +2.21 [+0.65, +3.72];
  - S6 +1.55 [+0.05, +3.00];
  - S7 +1.76 [+0.30, +3.22].
- **Per K:** three of five per-K CIs include 0.

**C9 is therefore classified as fragile.** See F3 for the downgraded wording.

## 2. Confirm2 and UTRB-v1 subsets

### 2.1 Confirm2 (R1 = registered 609 requests)

| Subset | Tool / NO_CALL req | C7 SFT − base | C9 SFT − 7B | D7 GRPO − SFT |
|---|---|---|---|---|
| R0 all 610 | 305 / 305 | +16.36 [+14.33, +18.33] | +0.23 [−1.64, +2.10] | +0.03 [−2.43, +2.39] |
| R1 registered | 304 / 305 | +16.35 [+14.33, +18.33] | +0.23 [−1.64, +2.10] | +0.03 [−2.43, +2.40] |
| R2a − ambiguous items | 277 / 301 | +16.63 [+14.50, +18.71] | −0.14 [−2.05, +1.79] | −0.07 [−2.64, +2.40] |
| R2b − ambiguous requests | 277 / 270 | +16.27 [+14.09, +18.38] | +0.04 [−1.90, +2.03] | −0.44 [−3.07, +2.12] |
| R3s seen-tool + NO_CALL | 137 / 305 | +17.51 [+15.05, +19.96] | −1.72 [−3.83, +0.40] | +6.83 [+4.26, +9.36] |
| R3u unseen-tool + NO_CALL | 159 / 305 | +17.03 [+14.63, +19.32] | −1.03 [−3.21, +1.16] | +4.22 [+1.44, +6.97] |
| R3f unseen-family + NO_CALL | **8** / 305 | infeasible | infeasible | infeasible |
| R4x xLAM-irrelevance NO_CALL | 304 / 165 | +14.97 [+12.65, +17.30] | +1.28 [−0.82, +3.38] | −4.35 [−7.23, −1.55] |
| R4w When2Call / Glaive NO_CALL | 304 / 140 | +15.77 [+13.65, +17.97] | +2.30 [+0.13, +4.51] | −5.77 [−8.63, −3.02] |
| R5 − familiar gold | 176 / 305 | +16.88 [+14.52, +19.18] | −0.91 [−3.06, +1.21] | +3.24 [+0.47, +5.95] |
| R6 − heuristic flags | 269 / 294 | +17.43 [+15.29, +19.54] | +0.77 [−1.04, +2.59] | −1.81 [−4.29, +0.54] |

- **C7 is stable** (+14.97 to +17.51) and is as large on unseen tools (+17.03) as on seen tools (+17.51).
- **C9 is never detected in either direction**, except +2.30 on the When2Call NO_CALL subset.
- **D7 changes sign with the label mix.** GRPO-anchoring abstains more, so it gains on NO_CALL-heavy subsets (R3s,
  R3u, R5) and loses on subsets with fewer NO_CALL items (R4x, R4w). This is the expected signature of a call-propensity
  difference.

### 2.2 UTRB-v1 (screening data, repeatedly inspected)

| Subset | Tool / NO_CALL req | C1 Q2 | C2 P3T | C6 P3 | C7 SFT − base | C9 SFT − 7B |
|---|---|---|---|---|---|---|
| U0 full | 421 / 147 | +0.53 [−0.35, +1.41] | +0.92 [−0.07, +1.94] | −1.83 [−3.35, −0.42] | +13.38 [+11.30, +15.46] | +1.58 [−0.42, +3.63] |
| U1b − ambiguous requests | 328 / 147 | +0.59 [−0.34, +1.52] | +1.52 [+0.46, +2.60] | −1.60 [−3.29, +0.04] | +11.92 [+9.71, +14.19] | +1.09 [−0.93, +3.16] |
| U3s seen + NO_CALL | 134 / 147 | +1.21 [0.00, +2.46] | +2.56 [+1.11, +4.07] | +1.78 [−0.37, +3.88] | +9.25 [+6.21, +12.38] | −2.28 [−4.83, +0.44] |
| U3u test-unseen + NO_CALL | 145 / 147 | +1.16 [0.00, +2.32] | +1.99 [+0.61, +3.43] | +2.33 [+0.21, +4.46] | +7.95 [+5.37, +10.63] | −0.55 [−3.04, +2.03] |
| U3f held-out family + NO_CALL | 142 / 147 | +1.45 [+0.36, +2.53] | +2.84 [+1.38, +4.31] | +2.42 [+0.26, +4.57] | +8.30 [+5.58, +11.09] | −1.87 [−4.47, +0.79] |
| U4 − familiar gold | 171 / 147 | +0.88 [−0.25, +2.01] | +1.82 [+0.52, +3.19] | +1.64 [−0.38, +3.65] | +9.37 [+6.73, +12.05] | −0.38 [−2.79, +2.08] |
| U5 − heuristic flags | 329 / 70 | +0.27 [−0.75, +1.28] | +0.05 [−1.03, +1.12] | −4.54 [−6.37, −2.85] | +17.35 [+14.70, +20.01] | +4.11 [+1.57, +6.75] |

- **The label-mix effect again.** The track subsets U3s / U3u / U3f and U4 raise the NO_CALL share from 26 % to
  about 50 %. Under that mix:
  - the propensity-shifting prompts P3T and P3 move up, and some upper bounds exceed +3 pp;
  - SFT − base moves down, because SFT's UTRB-v1 NO_CALL accuracy is low (13 %).
- U5 removes most NO_CALL items (70 left) and moves all of them the other way.
- **Forced choice, which does not depend on the label mix, is unchanged in sign everywhere:**
  - P3: −1.7 to −4.8;
  - SFT − base: +13.5 to +18.2.
- **Non-replication of the screening harm.** UTRB-v1 is screening data. The C6 harm on the full set (−1.83) is the
  registered screening result that did not replicate on confirm3.
- **Forced-choice values for GRPO-anchoring on UTRB-v1 in the JSON are not valid.** The file used
  (`n4g/final_eval.anc025`) carries no forced-choice field. UTRB-v1 forced choice for that arm comes from the separate
  forced-only run (`n7b/t1.anc025`) used in the registered analysis. Joint values are unaffected.
- **C9 counterpart on UTRB-v1.** F2 uses the S4 three-request 7B run and gets +1.58 [−0.42, +3.63]. The registered
  counterpart, from the UTRB-era 7B run, is +1.65 [−0.39, +3.70]. The two 7B runs of the same prompt differ by
  0.07 pp. This is reconciled in F4.

## 3. Label-noise sensitivity (hypothetical noise models)

No human estimate of the label-error rate exists. These models ask how much label error, of which kind, would change
each conclusion.

- **Disagreement items.** For two arms a, b, the items where exactly one arm is correct.
- **Swap model, worst case per error.** A mislabelled request swaps the winner on each of its disagreement items.
- **Drop model, milder.** The true label is neither arm's answer, so the request's disagreement items become wrong
  for both arms.
- **Random draws:** 500 per ε, seed 105001, each with a 2,000-resample bootstrap CI.
- **`holds`:**
  - input-side: CI upper < +3;
  - C7 / C8: CI lower > +3;
  - C9: CI lower > 0.

### 3.1 Random noise (fraction of draws in which `holds` is met; confirm3)

| Contrast | Disagreement requests (a / b favoured) | ε = 0.05 sym | ε = 0.10 sym | ε = 0.20 sym | ε = 0.10 one-sided | ε = 0.20 one-sided |
|---|---|---|---|---|---|---|
| C1 Q2 | 62 (34 / 28) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| C2 P3T | 59 (34 / 25) | 1.00 | 1.00 | 1.00 | 1.00 | 0.998 |
| C3 P0-Cal | 16 (8 / 8) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| C4 QC2 | 44 (27 / 17) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| C5 L3 | 123 (55 / 68) | 1.00 | 1.00 | 1.00 | 1.00 | 0.97 |
| C6 P3 | 163 (77 / 86) | 1.00 | 1.00 | 0.998 | 0.954 | **0.262** |
| C7 SFT − base | 219 (206 / 13) | 1.00 | 1.00 (mean +12.9) | 1.00 (mean +9.7) | 1.00 | 1.00 |
| C8 SFT − base + L3 | 224 (208 / 16) | 1.00 | 1.00 | 1.00 | 1.00 | 0.998 |
| C9 SFT − 7B | 108 (70 / 38) | 0.972 | **0.81** | **0.456** | **0.54** | **0.026** |
| C7 forced choice | 103 (98 / 5), tool req | 1.00 | 1.00 | 0.882 | 1.00 | 0.866 |
| confirm2 C7 | 311 (284 / 27) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

"One-sided" means that only requests favouring the claim can be mislabelled:
- for positive claims, requests favouring a;
- for input-side nulls, requests favouring the baseline, which is the worst case for the null.

The full grid (ε = 0.01–0.20, means and 95 % ranges of the point estimate) is in the JSON.

### 3.2 Adversarial minimum (confirm3)

The table gives the smallest number of mislabelled requests, chosen to be the most damaging, that breaks each claim.

| Contrast | Swap: point estimate crosses its target | Swap: `holds` fails | Drop: `holds` fails |
|---|---|---|---|
| C1 Q2 | 24 | 14 (3.2 % of 440) | never |
| C2 P3T | 23 | 13 (3.0 %) | never |
| C3 P0-Cal | never | never | never |
| C4 QC2 | never | 16 (3.6 %) | never |
| C5 L3 | 28 | 14 (3.2 %) | 44 (10 %) |
| C6 P3 | 18 | 9 (2.0 %) | 22 (5.0 %) |
| C7 SFT − base | 53 (to 0) | 31 (7.0 %; lower bound to +3) | 97 (22 %) |
| C8 SFT − base + L3 | 55 | 32 (7.3 %) | 102 (23 %) |
| C9 SFT − 7B | **9** (to 0) | **3 (0.68 %)** | **9 (2.0 %)** |

The targets are:
- input-side: point estimate +3, or upper bound +3;
- C7–C9: point estimate 0, or lower bound +3 (C7, C8) / 0 (C9).

**Reading.**
- **The SFT gain survives any random noise level tested.** Even at ε = 0.20 symmetric, the mean SFT − base is
  +9.7 pp, and the lower bound stays above +3 in every draw. Targeted errors would have to hit 31 requests (7 %), each
  chosen to favour the base model, to bring the lower bound to +3.
- **The input-side nulls survive symmetric random noise at every ε.** They also survive one-sided noise up to
  ε = 0.10, except C6, which holds in 95 % of draws. At ε = 0.20 one-sided, C6 holds in 26 %. Targeted errors on 9–16
  requests (2–4 %) would lift an input-side upper bound to +3 pp. A set of 440 requests cannot rule out a small,
  targeted label bias against the prompt arms. The nulls are robust to random noise, not to adversarial noise.
- **C9 is label-fragile.** Three targeted requests break its significance (nine under the milder drop model), and at
  10 % random noise it holds in 81 % (symmetric) or 54 % (one-sided) of draws.

### 3.3 C9 disagreement decomposition (primary sets; items)

| Disagreement type | confirm3 | confirm2 | UTRB-v1 |
|---|---|---|---|
| tool: SFT correct / 7B wrong tool | 54 | 57 | 178 |
| tool: SFT correct / 7B missed call | 35 | 77 | 53 |
| tool: SFT correct / 7B invalid | 2 | 5 | 8 |
| tool: SFT wrong tool / 7B correct | 22 | 48 | 124 |
| tool: SFT missed call / 7B correct | 7 | 12 | 11 |
| tool: SFT invalid / 7B correct | 2 | 5 | 3 |
| NO_CALL: SFT correct / 7B unnecessary call | 37 | 65 | 8 |
| NO_CALL: SFT unnecessary call / 7B correct | 27 | 130 | 64 |
| NO_CALL: SFT invalid / 7B correct | 10 | 2 | 0 |
| **SFT wins / 7B wins** | **128 / 68** | 204 / 197 | 247 / 202 |
| tool: both wrong, different answers | 30 | 53 | 138 |

- **On confirm3, SFT's net advantage comes from tool items:** +60 net (91 SFT wins vs 31 7B wins). NO_CALL is net 0
  (37 vs 37). On tool items:
  - 7B wrong tool vs SFT wrong tool: 54 vs 22 (net 32);
  - 7B missed call vs SFT missed call: 35 vs 7 (net 28).
- **Both of these are label-dependent.** A wrong-tool disagreement turns on whether the rule-derived gold is the
  only acceptable tool. A missed-call disagreement turns on whether the request truly needs a tool.
- **On confirm2 the tool-side SFT advantage is offset by SFT's unnecessary calls** on NO_CALL items: 130 vs 65.

## 4. Propensity versus discrimination: oracle bounds (Claims C and D)

These are post hoc diagnostics, not methods. The reference arm keeps its own forced-choice tool, and its exact call
score S\* is re-thresholded on confirm3 itself. Two thresholds are used:
- (a) SFT's call rate;
- (b) the joint-optimal threshold, chosen on confirm3, which is optimistic by construction.

| Reference re-thresholded | Raw joint | Joint at SFT's call rate | Joint at oracle threshold | SFT − oracle | Forced choice (ref / SFT) |
|---|---|---|---|---|---|
| 1.5B base (confirm3) | 76.73 | 79.09 | 79.36 | **+13.55 [+11.36, +15.64]** | 77.82 / 91.73 |
| 7B P0 (confirm3) | 90.18 | 90.41 | 90.45 | **+2.45 [+0.77, +4.05]** | 89.45 / 91.73 |
| 7B P0 (UTRB-v1) | 62.29 | 62.50 | 62.96 | +0.92 [−1.02, +2.89] | 79.71 / 82.33 |

**Reading.**
- **The base model cannot reach SFT by moving its threshold.** The best threshold chosen on the test set itself
  recovers 2.6 of SFT's 16.2 pp. SFT's gain is a discrimination gain, matching its forced-choice gain of +13.9 pp.
- **C9 is not a threshold artifact either.** The oracle-thresholded 7B still trails SFT by +2.45 pp on confirm3. What
  remains of C9 is a tool-item difference, and it is the part that is label-dependent and fragile (§1.3, §3).

## 5. Calibration and distribution shift (Claim E; descriptive)

Frozen SFT threshold τ = 2.868 on the top-20 call score, fitted on development data and frozen at confirm2.

| | UTRB-v1 | confirm2 (609) | confirm3 |
|---|---|---|---|
| NO_CALL share of items | 26 % | 50 % | 50 % |
| SFT call score, tool items: median [5th, 95th] | 5.75 [1.67, 10.13] | 6.00 [1.47, 10.50] | 5.88 [1.30, 10.25] |
| SFT call score, NO_CALL items: median [75th, 95th] | 4.39 [6.00, 8.75] | −3.75 [+0.10, +5.01] | −6.04 [−3.87, −0.03] |
| NO_CALL items *above* τ (raw SFT would call; the threshold can remove them) | 71.4 % | 10.8 % | **1.5 %** |
| tool items *below* τ (the threshold turns them into missed calls) | 11.3 % | 11.8 % | **13.3 %** |
| raw SFT NO_CALL accuracy | 13.1 | 75.9 | 94.8 |
| frozen-threshold SFT − SFT: NO_CALL / correct tool / joint | +15.5 / −4.9 / +0.39 | +13.3 / −6.5 / **+3.45** | +3.7 / −8.0 / **−2.14** |
| source-offered tools among NO_CALL candidates (mean) | 0 | 2.0 (xLAM irrelevance), 2.6 (When2Call) | 0 |
| max request–candidate cosine on NO_CALL items, median (F1) | 0.62 | 0.51 | 0.45 |

**Documented differences.**
- On tool items, SFT's call-score distribution is nearly the same on all three sets, so the threshold costs about the
  same share of tool items (11–13 %).
- What differs is the NO_CALL side:
  - **confirm2:** 10.8 % of NO_CALL items sit above τ. They are mostly items that offer the source's own unsuitable
    tools, and the threshold removes those unnecessary calls. Net +3.45.
  - **confirm3:** the NO_CALL items offer no source tools and are far from every candidate. Raw SFT already abstains
    on 94.8 %, and only 1.5 % of NO_CALL items remain for the threshold to fix. The threshold's cost on tool items is
    unchanged. Net −2.14.

**Not shown.** That the NO_CALL source causes the reversal. The sets also differ in source dataset (xLAM / When2Call
vs BFCL live irrelevance), language mix and tool familiarity. The arithmetic above explains the reversal given the
score distributions. Why the distributions differ is a hypothesis: the evidence is consistent with NO_CALL
construction, but construction was not manipulated.

## 6. Summary

| Claim | Registered result | Sensitivity verdict |
|---|---|---|
| A. Input-side arms do not reach +3 pp | 6 / 6 confirmed nulls | **Holds, qualified.** It holds in every flag-based exclusion and under random label noise. One label-mix exception: the 1.5B P3 prompt exceeds +3 pp joint when 88 % of items are NO_CALL, through fewer calls and worse tool choice. Targeted errors on 2–4 % of requests could break the CI-based null. |
| B. SFT gain is substantial | +16.18 [+13.91, +18.45] | **Robust.** +15.40 to +16.78 across feasible subsets. Lower bound > +3 under 20 % random noise; 31 targeted requests (7 %) needed to reach +3. |
| C. SFT gain is discrimination | forced choice +13.91 | **Robust.** Forced choice +12.5 to +13.9 across subsets. A test-set-optimal threshold on the base recovers 2.6 of 16.2 pp. |
| D. SFT > 7B on confirm3 | +2.73 [+1.05, +4.36] | **Fragile.** Not detected without familiar-gold requests (+0.32 [−1.60, +2.13]); 3 targeted requests break it; holds in 81 % of draws at 10 % random noise. Not detected on confirm2 or UTRB-v1. |
| E. Frozen threshold reverses (+3.45 → −2.14) | descriptive | **Explained arithmetically by documented score distributions.** The cause of the distribution difference is not established. |
| F. GRPO-anchoring − SFT | −5.55 (confirm3), +0.03 (confirm2) | **A call-propensity difference.** Its sign follows the label mix of the subset. Forced choice is within ±1.4. |
