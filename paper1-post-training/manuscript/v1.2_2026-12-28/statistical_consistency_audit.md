# Statistical consistency audit — manuscript v1.2

- **v1.2 audit:** `reports/F4_statistical_consistency_audit.md` (repository root).
- **Corrections:** `reports/F4_errata.md`.
- **Earlier audits:** the v1.0 and v1.1 audits (`../v1.0_2026-12-27/`, `../v1.1_2026-12-28/`) are unchanged.

**Machine check of v1.2.** `scripts/audit_numbers.py` reads each value from its original result file, formats it as
printed, and asserts that it occurs in `sections/*.typ`:
- the 89 v1.1 checks, unchanged;
- 31 new checks against `results/F2_sensitivity.json` and `results/F1_data_quality_audit.json`, covering the
  sensitivity, shift and audit tables, the noise and oracle values, and the C9 decomposition.

Result: **120 checks, 0 mismatches** (`data/number_audit.json`).

**Corrections found while writing v1.2:**
- **SFT − base range.** The range "+15.40 to +16.78 in every feasible subset" was wrong as first written, because
  the per-K subsets span +11.14 to +21.36. The text now gives both ranges.
- **Rounding of 1.5 %.** "1.5 %" (16 / 1,100 confirm3 NO_CALL items above τ) is correct. The checker's subtraction
  from a 4-decimal stored fraction was off by rounding and was fixed.
