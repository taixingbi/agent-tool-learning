# F4 — Statistical consistency audit across manuscript versions and artifacts (D-105)

**Scope.** This audit checks whether the numbers that Paper 1 reports for the same quantity agree across:
- manuscript v1.0 and v1.1;
- the E1 / E2 / D-095 (confirm2) result files;
- the new F1 / F2 artifacts.

It also checks whether the statistical procedures are described consistently. It is CPU-only, with no inference and
no new data.

The machine number check for manuscript v1.2 is in §4. Corrections that change manuscript text are listed separately
in `reports/F4_errata.md`. Historical reports and earlier manuscript versions are not edited.

## 1. Reproduction of registered values from stored rows

| Registered result | Registered value | Recomputed in F2 (`results/F2_sensitivity.json`) | Agreement |
|---|---|---|---|
| E1 C1–C9 on confirm3 (all nine) | `results/E1_analysis.json` | S0 subset | identical to 2 decimals, point estimates and CIs (same seed 104001) |
| confirm2 C1 SFT − base | +16.35 [+14.38, +18.42] | +16.35 [+14.33, +18.33] | point identical; CI differs ≤ 0.09 pp (seed: registered analysis used its own seed) |
| confirm2 C4 SFT − 7B | +0.23 [−1.67, +2.07] | +0.23 [−1.64, +2.10] | point identical; CI ≤ 0.03 pp |
| confirm2 levels (base / SFT / 7B / SFT-Cal / GRPO-anchoring) | 65.55 / 81.90 / 81.67 / 85.35 / 81.94 | the same | identical |
| UTRB-v1 S4 C5 (Q2 − P0) | +0.53 [−0.32, +1.37] | +0.53 [−0.35, +1.41] | point identical; CI seed difference |
| UTRB-v1 S4 C6 (P0-Cal − P0) | +0.25 [−0.11, +0.60] | +0.25 [−0.07, +0.56] | point identical |
| UTRB-v1 S2 C4 (P3 − P0, base) | −1.83 [−3.27, −0.39] | −1.83 [−3.35, −0.42] | point identical |
| UTRB-v1 S1 primary (L3 − original) | +0.00 [−0.81, +0.81] | 0.00 [−0.81, +0.85] | point identical |
| UTRB-v1 calibrated SFT − SFT | +0.3 to +0.4 (v1.1 table: 64.2 vs 63.8) | +0.39 | consistent |

Interpretation of CI differences: every UTRB-v1 analysis used 4,000 resamples with its own seed, and confirm2 used
10,000 with its own seed. F2 uses 10,000 resamples with seed 104001 everywhere. Differences of ≤ 0.1 pp in CI ends are
Monte Carlo error. No conclusion changes.

## 2. The same quantity reported with different values

| # | Quantity | Values found | Source of the difference | v1.2 resolution |
|---|---|---|---|---|
| 1 | UTRB-v1 SFT − base (joint) | +13.49 (`UTRB_comparison.json` / v1.1 figure data; printed +13.5 in §6, §11); +13.38 [+11.30, +15.46] (S1 rerun used in E1 comparison and v1.1 Fig. 11) | two stored runs of the same checkpoints on UTRB-v1: the D-093-era runs and the S1 control rows. Base 50.35 vs 50.49; SFT 63.84 vs 63.87 | report +13.5 as the cross-method value; state that a second stored run gives +13.4 |
| 2 | UTRB-v1 SFT − 7B | +1.48 (Table 4: 7B − SFT −1.5 [−3.6, +0.6]); +1.55 [−0.49, +3.59] (figure-data recomputation, printed −1.6 [−3.6, +0.5] in §9); +1.58 [−0.42, +3.63] (F2: S1 SFT run vs S4 7B run); +1.65 [−0.39, +3.70] (S3 analysis, registered counterpart in E1 comparison) | three 7B runs (UTRB-era, S3, S4) and two SFT runs, with different bootstraps | report "+1.5 to +1.7 across stored runs, every CI includes 0"; Fig. 11 keeps the registered counterpart (+1.65); erratum E-04 |
| 3 | UTRB-v1 forced choice, SFT − base | +16.5 (65.9 → 82.4, forced-only runs `n7b/t1.*`); +16.10 (F2: forced field of the S1 rows) | separate forced-choice runs of the same checkpoints | keep +16.5 (registered); F2 value noted |
| 4 | 7B P0 joint on UTRB-v1 | 62.36 (UTRB-era run), 62.29 (S4 three-request run) | two runs of the same prompt; 0.07 pp apart | both are real runs; v1.2 prints 62.4 in Table 4 (UTRB-era) and uses S4 rows for the S4 contrasts |
| 5 | C9 disagreement set on confirm3 | "196 items / 114 requests" (E1 decision report, v1.1 limitations); "108 requests" (F2 noise base) | 114 = requests with any item where exactly one arm is correct; 108 = requests whose net wins are nonzero (6 requests cancel) | both correct; v1.2 uses 196 items in 114 requests, with 108 net |
| 6 | Familiar gold on confirm3 | 191 / 220 (S1A, exact gold name); 192 / 220 (F1, normalised name) | name normalisation | v1.2 uses 191 (exact), as registered |
| 7 | confirm2 request count | 610 in the file; 609 eligible | one request excluded under the frozen rule (pid p034485, near-duplicate of a training request) | unchanged; F1 shows that this is the only training overlap on confirm2 |
| 8 | GRPO from base seed SD on Paper-1 confirm | ± 0.6 in earlier reports; ± 0.5 in v1.0 / v1.1 | rounding of a stored 4-decimal SD (v1.0 audit, finding 1) | ± 0.5 kept |
| 9 | Calibrated-SFT gain on confirm2 | +3.4 (v1.1); 85.35 − 81.90 = 3.45 from the rounded levels | the exact difference is 105 / 3,045 items = 3.448 pp, which rounds to +3.4 | +3.4 is correct |

## 3. Statistical-procedure consistency

| Check | Finding | Severity / resolution |
|---|---|---|
| Unit of analysis | Every request-clustered set (UTRB-v1, confirm2, confirm3) resamples requests, so the five K-variants stay together. Paper-1 confirm has one item per request. F2 keeps this | consistent |
| Candidate sets across K | Described as "nested" in v1.0 / v1.1 §3.1. F1 shows they are drawn separately per K (about 75 % of K = 5 tool distractors reappear at K = 10). Clustering remains correct | text error; **E-01** |
| Multiplicity | Holm within each registered family. F2 sensitivity CIs are uncorrected and labelled exploratory | consistent; v1.2 states that F2 is uncorrected |
| Equivalence language | Only the SFT→GRPO TOST (±1 pp) supports equivalence. C9 / confirm2 C4 / C5 are "no difference detected" | consistent; v1.2 additionally downgrades the confirm3 C9 *positive* to "at least matched" (F3 Claim D) |
| Joint-accuracy label mix | The joint metric is an item-weighted mixture of NO_CALL and tool accuracy. Subsets that change the label mix change propensity contrasts (F2 §1.3, §2.2). v1.1 compared joint accuracy across sets without stating this explicitly | presentation; v1.2 states it in Methods and in the robustness section |
| Oracle thresholds (F2 §4) | Chosen on confirm3 itself. Optimistic by construction, and reported only as bounds, never as methods | v1.2 labels them post hoc bounds |
| Missing / invalid rows | 0 skipped rows on all sets. Invalid outputs are scored as errors (counts in `results/F1_prediction_outcomes.json`) | consistent |
| Internal artifact field | `results/F1_data_quality_audit.json` `predictions.*.invalid` keys on a non-existent outcome label (reads 0) | internal; superseded by `F1_prediction_outcomes.json`; no report or manuscript number uses it |
| F2 UTRB-v1 GRPO forced choice | `n4g/final_eval.anc025` has no forced-choice field, so F2's UTRB-v1 D7 forced values (about −82) are invalid | internal; not used; F2 report §2.2 states it |

## 4. Machine number check of manuscript v1.2

`paper1-post-training/manuscript/v1.2_2026-12-28/scripts/audit_numbers.py` extends the v1.1 checker, which has 89
checks. The new checks read values from `results/F2_sensitivity.json` and `results/F1_data_quality_audit.json`, format
them as printed, and assert that they occur in the v1.2 sources. The result is recorded in the v1.2 manuscript
directory (`data/number_audit.json`) and summarised in `reports/PAPER1_FINAL_RESEARCH_DECISION.md`.

## 5. Conclusion

- **No discrepancy changes a registered decision, a contrast's direction or a significance statement.**
- **Two items change manuscript text:** the "nested" wording (E-01) and the inconsistent UTRB-v1 SFT − 7B values
  (E-04).
- **One claim is revised on evidence, not on error:** the C9 framing (E-05). See `reports/F4_errata.md`.
