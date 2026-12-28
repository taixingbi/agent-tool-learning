# Statistical consistency audit — manuscript v1.0 (D-102)

**Scope:** whether the numbers, intervals and statistical statements in `main.typ` match the original result files, and whether the analyses are used consistently with their registration status. This was a CPU-only audit: no inference and no new data.

## 1. Method

1. **Machine-checked numbers.** `scripts/audit_numbers.py` (stdlib only) reads each value from its original result file. It formats the value as the manuscript prints it, and asserts that the string occurs in the manuscript sources. Coverage:
   - Paper-1 replication (Q1–Q6 and levels);
   - every row of the UTRB-v1 table;
   - every registered S1–S4 contrast quoted in Table 5;
   - all five confirm2 contrasts and the levels quoted;
   - the matched-call-rate diagnostics;
   - fixed / broken counts;
   - all nine S4 gate candidates (36 values).

   Result: **58 checks, 0 mismatches** (`data/number_audit.json`).
2. **Recomputation from rows.** `scripts/make_figure_data.py` recomputes every UTRB-v1 paired contrast in Figures 1, 3 and 6 and Section 9 from the stored prediction rows. It uses the same 2,840 items, a request-clustered bootstrap with 4,000 resamples and seed 93001. Where a registered value exists, the recomputed value matches it exactly:
   - S2 primary −2.68 [−4.33, −1.02];
   - S3 primary +0.21 [−0.81, +1.16];
   - S4 Q2 +0.53 [−0.32, +1.37].
3. **Exact recomputation of the S4 gate table.** The optimization log stores deltas to 3 decimals, so 4 of the 36 table values sit on rounding boundaries. All 36 were recomputed exactly (as rational numbers) from the stored V2g rows (`data/s4_loop_exact.json`).
4. **Manual review** of statistical statements: registration status, multiplicity, direction of tests, and equivalence language.

## 2. Findings

| # | Finding | Severity | Resolution |
|---|---|---|---|
| 1 | GRPO-from-base seed SD on the Paper-1 confirm split is printed as ± 0.6 in six earlier reports. The per-seed values (94.67, 94.81, 93.80) give a sample SD of 0.547 → ± 0.5. The stored 4-decimal value 0.0055, rounded half-up, is the likely origin | minor (presentation) | manuscript uses ± 0.5; earlier reports left unchanged and flagged here |
| 2 | `reports/S4_prompt_optimization_history.md` prints −0.86, +3.26, −0.54 and +0.54 for four gate deltas whose exact values are −0.8547, +3.2544, −0.5342 and +0.5342 (double rounding of the 3-decimal log) | minor | manuscript uses exact values; no gate decision changes (all 9 fail on other criteria) |
| 3 | The S2 / S3 call-score AUROC values use the top-20 first-token approximation, which is truncated on 35–45 % of 7B rows. For the 7B P0 the exact and top-20 AUROC differ by 0.004 (0.6725 vs 0.6682) | known measurement limitation | stated in §3.3, §8 and Limitations; S4 values are exact |
| 4 | The "26 variants, none improving" count is a descriptive tally of uncorrected per-variant CIs across four studies, not a test | interpretation | stated as descriptive; Limitations say the variants are not independent |
| 5 | S1 has no Holm family: its registered decision used CI-based criteria | consistency | Table 5 caption states this |
| 6 | The S4 primary contrast compares two runs of the identical prompt (Q3 = P0), so it measures repeatability (1 item fixed, 0 broken), not optimization | interpretation | stated in §7.3, Table 5 and Limitations |
| 7 | "No difference detected" contrasts (SFT vs 7B; SFT vs Kimi on confirm2) have no registered equivalence margin | interpretation | the manuscript never uses "equivalent" for them; only the Q6 TOST (margin ±1 pp) supports equivalence language |
| 8 | The confirm2 bootstrap used 10,000 resamples, the other sets 4,000. The Paper-1 confirm bootstrap is item-level (one item per request), UTRB-v1 / confirm2 request-clustered | consistency | stated in §5.4 |
| 9 | The UTRB-v1 cross-method table (30 methods) is descriptive. Its CIs are uncorrected, and it mixes registered checkpoints with exploratory arms | interpretation | Table 4 is labelled exploratory / descriptive |
| 10 | The cost and latency comparison mixes environments (48-way concurrency on a local GPU, a shared service, API concurrency 4) | interpretation | the figure caption and §10 state order-of-magnitude only |
| 11 | The development-era benchmark UTRB-v1 was used both to choose the frozen GRPO arm for confirm2 (tie broken by a registered pair) and to screen S1–S4 | design | stated; confirm2 C3 is labelled accordingly |

**Severity:** no finding changes a registered decision, a contrast direction or a significance statement.

## 3. Uncertainty and power notes

- **UTRB-v1.** The paired SE of a prompt contrast on the 7B is about 0.50 pp (registered power: MDE80 1.4 pp at α = 0.05, 1.8 pp at α = 0.05 / 8). The +3 pp MME is therefore well powered. S1's half-width of 0.81 pp excludes the registered MDE.
- **V2g gate.** The paired SE is about 0.7 pp, so a null edit passes the +0.5 pp joint criterion about 24 % of the time (disclosed in the S4 preregistration). In practice every candidate was rejected on protected metrics.
- **NO_CALL tolerance on UTRB-v1.** Power to detect a 2 pp NO_CALL drop is about 0.64. Protected-metric non-violations are therefore weak evidence of no harm.

## 4. Reproducing the audit

```
HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/manuscript/v1.0_2026-12-27/scripts/make_figure_data.py
python3 paper1-post-training/manuscript/v1.0_2026-12-27/scripts/audit_numbers.py      # exit 0 = all checks pass
```
