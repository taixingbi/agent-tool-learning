# F2 — Statistical sensitivity analysis: frozen exclusion criteria and procedures (D-105)

**Status: written and hashed before any F2 sensitivity output was computed.** Hashes are in
`results/F2_freeze.json`. The code is `paper1-post-training/skills/f2_sensitivity.py`. The output will be
`results/F2_sensitivity.json`, described in `reports/F2_statistical_sensitivity_analysis.md`.

## 0. What this analysis is, and what it is not

- **All F2 analyses are post hoc and exploratory.** The registered results stay primary:
  - E1 / D-104 on confirm3;
  - D-091 on confirm2;
  - the UTRB-v1 screening analyses.
- **No new inference and no new labels.** No label is changed and no frozen file is written. Only stored
  per-item predictions are re-scored.
- **Confirm3 is spent.** Existing confirm3 predictions are re-analysed. No new method is evaluated on it.
- **What the analyst had seen when this plan was written.** The full-set confirm3, confirm2 and UTRB-v1 results
  were known, and so were the E1 descriptive subgroups (ambiguous / unambiguous, by K, by NO_CALL kind).
  - The F1 audit counts were known; they define some exclusions below.
  - No result of any subset below had been computed for any contrast, except the E1 subgroup *levels*.
  - Freezing therefore protects against choosing subsets after seeing their contrast results. It does not
    make F2 confirmatory.
- **Every subset below is reported, whatever its result.** A subset too small to estimate is still reported,
  with its counts, and marked `infeasible` (rule in §3).

## 1. Unit, statistic and arms

- **Unit:** the request. The five candidate-count (K) variants of a request are never treated as independent.
- **Statistic:** joint accuracy, i.e. correct tool on tool items and correct NO_CALL on NO_CALL items. An invalid
  output is an error.
- **Bootstrap:** the paired request-clustered bootstrap of E1.
  - 10,000 resamples, seed 104001, over all requests of the set.
  - A subset is handled by giving excluded items weight 0, so the cluster structure is unchanged.
  - The point estimate and CI are the pooled item-level difference (percentage points).
- **Components reported per contrast:** NO_CALL accuracy, correct-tool rate, forced choice (tool items) and the
  call-rate difference.

**Arms (stored sealed files, verified against each `SEALED.json`):**

| Set | Arms (file) |
|---|---|
| confirm3 (440 req) | the ten E1 arms (`results/pt_runs/e1/sealed/`); derived P0-Cal and SFT-Cal with the frozen E1 thresholds |
| confirm2 (610 req) | base `c2.n7sft`, SFT `c2.sftconv`, GRPO-anchoring `c2.anc025` (`confirm2/sealed/`); 7B P0 `confirm2_7b/sealed/` |
| UTRB-v1 (568 req) | base `s1L0.n7sft` (C5, C7, C8) and `s2P0.n7sft` (C6); B+L3 `s1L3.n7sft`; B+P3 `s2P3.n7sft`; SFT `s1L0.sftconv`; 7B P0 / P3T / Q2 `s4/`; QC2 `e2/`; P0-Cal from `s4/P0`; GRPO-anchoring `n4g/final_eval.anc025` |

**Contrasts.** These are the nine registered E1 contrasts, C1–C9 (C1–C6 input-side, C7–C9 post-training and
cross-model), and the descriptive D7 (GRPO-anchoring − SFT). Each is computed where both arms exist in a set.
Confirm2 has C7, C9 and D7. Claim C adds forced choice, SFT − base, on tool items.

## 2. Frozen subsets

Each subset is defined only from item provenance and the F1 flags. None is defined from predictions or
outcomes. Request-level means that all five K variants are removed.

**confirm3:**

| Id | Subset | Definition |
|---|---|---|
| S0 | full | all 2,200 items (must reproduce `results/E1_analysis.json`) |
| S1a | − ambiguous items | drop items with `flag_ambiguous` (gold–distractor cosine ≥ 0.80) |
| S1b | − ambiguous requests | drop requests with any ambiguous item |
| S2a | − near-duplicates | drop requests in a within-set or cross-set near-duplicate pair (F1: bge-m3 cosine ≥ 0.95 or 5-gram Jaccard ≥ 0.5) |
| S2b | − semantic neighbours | drop requests with `semantic_flag` (cosine 0.85–0.90 to an earlier Paper 1 request) |
| S3a | − familiar gold | drop tool requests whose gold name (exact) is a gold of the SFT training set (`train_sft.jsonl`); keep all NO_CALL |
| S3b | − BFCL-exposed NO_CALL | drop NO_CALL requests with archived Phase-1 BFCL evaluation exposure; keep all tool requests |
| S3c | − archived Phase-2 SFT rows | drop requests with `archived_sft_row` |
| S4k | one candidate count | items with K = k, for k in 5, 10, 20, 50, 100 (one item per request) |
| S5d | dataset-irrelevant NO_CALL | all tool items + NO_CALL items of kind `dataset_irrelevant` |
| S5e | environment NO_CALL | all tool items + NO_CALL items of kind `env_no_tool` |
| S6 | − heuristic flags | drop tool requests whose gold is not the embedding top-1 at every K (F1), and NO_CALL items where a candidate's name tokens all occur in the request |
| S7 | − all flags (combined) | the union of S1b, S2a, S2b and S6 exclusions |

**confirm2:**

| Id | Subset | Definition |
|---|---|---|
| R0 | all 610 | |
| R1 | registered primary | drop pid p034485 (609 requests; must reproduce `PT_confirm2_analysis.json`) |
| R2a / R2b | ambiguity | R1 minus ambiguous items / requests |
| R3s / R3u / R3f | tool track | tool items of track `seen_tool` / `unseen_tool` / `unseen_family`, each + all NO_CALL items |
| R4x / R4w | NO_CALL source | all tool items + NO_CALL from `xlam_irrelevance` / from `when2call_train` (incl. glaive) |
| R5 | − familiar gold | R1 minus tool requests whose gold is an SFT training gold |
| R6 | − heuristic flags | R1 minus the S6 rule |
| R7 | per K | as S4k on R1 |

**UTRB-v1 (screening data; repeatedly inspected in development):**

| Id | Subset | Definition |
|---|---|---|
| U0 | full | 2,840 items |
| U1a / U1b | ambiguity | minus ambiguous items / requests |
| U2 | − near-duplicates | minus requests in a near-duplicate pair (F1) |
| U3s / U3u / U3f | tool group | tool items with gold group `seen` / `test_unseen` / held-out family (`gold_family_held_out`), each + all NO_CALL items |
| U4 | − familiar gold | minus tool requests whose gold is an SFT training gold |
| U5 | − heuristic flags | minus the S6 rule |

## 3. Reporting rules

For every subset × contrast, report:
- the number of items, the requests (clusters), the tool and NO_CALL requests;
- the difference and its 95 % CI;
- the components;
- a `holds` flag for the claim being tested:
  - **input-side (C1–C6):** the null holds if the CI upper bound < +3 pp.
  - **post-training (C7, C8):** holds if the CI lower bound > +3 pp.
  - **C9:** "SFT > 7B detected" if the CI lower bound > 0; reported as the two-sided CI.
  - **D7:** reported only.

**Infeasible subsets.** A subset with fewer than 20 tool requests or fewer than 20 NO_CALL requests is
`infeasible` for joint accuracy. It is reported with counts and per-label components only. Joint accuracy mixes
the two labels, so its value depends on the label mix; components are always given.

## 4. Label-noise sensitivity (confirm3 primary; confirm2 C7 / C9 secondary)

No human error rate exists, so these are hypothetical noise models, not estimates. For two arms a, b, a
**disagreement item** is one where exactly one arm is correct.

**Swap model.** If a request's label is wrong, every disagreement item of that request swaps winner: the correct
arm becomes wrong and the wrong arm becomes correct. Items where both arms are correct, or both are wrong, are
unchanged.
- This is the most adverse case per mislabelled request. It assumes the true label equals the losing arm's
  answer.
- A milder model, in which the true label is neither answer, is the "drop" model below.

**Analyses:**

1. **Random noise.**
   - Each request is mislabelled independently with probability ε, for ε ∈ {0.01, 0.02, 0.05, 0.10, 0.20}.
   - Draws: 500 per ε, seed 105001.
   - Per draw: the point estimate, and a 2,000-resample clustered bootstrap CI (the first 2,000 rows of the
     E1 resample matrix).
   - Reported: the mean and 2.5–97.5 % range of the point estimate, and the fraction of draws in which the
     §3 `holds` criterion is met.
   - Two variants:
     - **(a) symmetric:** any request may be mislabelled;
     - **(b) one-sided:** only requests that favour arm a can be mislabelled (the worst case for a positive
       claim). For input-side nulls, only requests that favour b, which is the worst case for the null.
2. **Adversarial minimum.**
   - Requests are ranked by their per-request swap effect, most favourable to the claim first, and taken
     greedily.
   - Reported: the smallest number m of mislabelled requests that
     - (i) brings the point estimate to 0 (C7–C9) or to +3 pp (C1–C6);
     - (ii) makes the `holds` criterion fail.
   - m is reported in requests, as % of all requests, and as % of the requests with any disagreement item.
3. **Drop model.** For C9 and C7, the same as (2), but each flipped disagreement item becomes wrong for both
   arms.
4. **Disagreement decomposition, C9** on confirm3, confirm2 and UTRB-v1.
   - Disagreement items are split by label (tool / NO_CALL) and by outcome pair, e.g. SFT correct_tool vs 7B
     missed_call.
   - This shows which error type carries the difference. Descriptive.

## 5. Calibration and distribution shift (Claim E; descriptive)

This is descriptive. No threshold is refit.

- **Score distributions.** SFT's top-20 call score, quantiles for tool and NO_CALL items, on confirm2 and
  confirm3. Also the position of the frozen τ = 2.868 in each (the fraction of tool and NO_CALL items below τ).
- **Raw vs calibrated SFT.** Components (NO_CALL accuracy, missed call, wrong tool) on each set.
- **By NO_CALL source.** The same breakdown on each set, and the number of source-offered tools in the
  candidates.
- **Causal language.** Only documented differences are reported. Causal explanations are labelled as hypotheses.

## 6. What would change the manuscript

These criteria were written before the results.

**Claim A, input-side null.**
- If S1b, S2b, S3a, S6 or S7 gives a CI upper bound ≥ +3 pp for any C1–C6, the claim is qualified to the
  subsets where it holds.
- If the null holds in all of them, it stays as written ("did not achieve the +3 pp effect").

**Claim B, SFT gain.**
- If C7 / C8 lose `holds` in S1b, S3a, S6 or S7, or at ε = 0.10 symmetric noise in more than half the draws, the
  claim is downgraded from "substantial" to "positive, label-dependent".

**Claim D, SFT vs 7B.**
- If the adversarial m(ii) is ≤ 5 % of the 440 requests, or if C9 loses its lower bound > 0 in S1b, S3a, S6 or
  S7, C9 is reported as fragile and is not used as a finding beyond "SFT at least matched the 7B on this set".
  It is secondary in every case.
