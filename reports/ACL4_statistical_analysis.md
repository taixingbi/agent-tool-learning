# Paper 1 ACL extension — ACL-4: statistical analysis

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Code:** `paper1-post-training/acl/acl2_analyze.py`. Its sha256 is `1cb6a0c3…`, identical to the freeze, and was checked immediately before the run. The analysis ran **once**, at 2026-12-28 23:22 ET, after all seed-42 arms were complete. The seed-43 runs were already fixed in the plan and cannot be influenced by the analysis.

## 1. Protocol as registered (unchanged)

| Item | Registered | Applied |
|---|---|---|
| Unit | the request; the 5 K-instances of a request are resampled together | ✓: 576 request clusters for all-item contrasts, 426 for tool items, 150 per seen or unseen track, 126 for families |
| Primary inference | paired request-clustered bootstrap, 10,000 resamples, seed 106201, two-sided | ✓ |
| Family uncertainty | second bootstrap over tool families (NO_CALL requests as singletons), every contrast | ✓: 185 clusters (all items), 35 (tool items), 10 (held-out families, descriptive) |
| Multiplicity | Holm over P1–P6 | ✓ |
| Minimum meaningful effect | +3 pp (P1, P2, P4, P5, P6); for P3 only "M3 > M1" | ✓ |
| Exclusions | none; invalid outputs count as wrong; flagged items included | ✓ |

**Counts:**
- 2,880 items are **not** 2,880 independent observations. Every CI resamples requests.
- Eligibility for the family-level consistency count is ≥ 10 requests, which 8 of the 10 families meet (f17 has 7 requests, f33 has 2).

## 2. Primary results

| ID | Diff (pp) | 95 % CI (request) | 95 % CI (family) | Raw p | Holm p | Class |
|---|---|---|---|---|---|---|
| P1 | +5.2 | [+3.3, +7.2] | [+2.5, +7.4] | < 0.001 | < 0.001 | supported |
| P2 | +6.5 | [+4.5, +8.4] | [+4.2, +8.7] | < 0.001 | < 0.001 | supported |
| P3 | +6.2 | [+3.7, +8.6] | [+1.7, +9.4] | < 0.001 | < 0.001 | supported |
| P4 | +3.5 | [−0.0, +7.1] | [+0.8, +6.0] | 0.063 | 0.063 | inconclusive |
| P5 | +10.8 | [+7.3, +14.4] | [+7.9, +13.5] | < 0.001 | < 0.001 | supported |
| P6 | +2.9 | [+1.5, +4.4] | [+1.4, +4.3] | < 0.001 | < 0.001 | supported, below +3 pp |

"< 0.001": none of the 10,000 resamples had the opposite sign. Holm multiplies the smallest raw p by 6, and for P4 its adjusted p equals the raw p (it is the largest of the six).

**Effect sizes in context:**

| Contrast | Effect | Context |
|---|---|---|
| P2 | +6.5 pp forced choice | a 27 % reduction of M0's forced-choice error (23.8 → 17.3 %) |
| Qwen M3 − M0, tool items | +13.2 pp | a 42 % error reduction |
| P5 | +10.8 pp on held-out families | a 29 % error reduction |

**Seed 43** (reproducibility check, not registered inference). The same code was rerun with the seed-43 adapters:
- P1–P3 and P5 supported, at +5.8, +7.1, +6.8 and +9.8;
- P4 +5.9 [+2.4, +9.7], Holm p 0.003;
- P6 +1.7, below +3 pp.

The registered classes are the seed-42 ones in the table above.

## 3. Interpretation rules applied

- **P4.** A non-significant P4 is **not** evidence of equivalence or of no transfer. Its CI ([−0.0, +7.1]) contains both 0 and effects larger than the minimum meaningful effect.
- **P6.** It is significant but below the minimum meaningful effect. By the registered reading, hard negatives are a small additional discrimination intervention for Granite. The stronger effect of hard negatives is on call/no-call sensitivity, which is outside P1–P6.
- **P3** is passed easily, because M1 is itself worse than M0. Dev prevalence (50 % NO_CALL) differs from eval (26 %). P3 should not be presented as a strong control on its own; the matched-call-rate analysis is the better control (descriptive).
- **Secondary and exploratory results** carry no multiplicity control and are labelled as such in every report. The provider-disjoint and flag-free subsets were registered as secondary subsets; they were computed after the registered run, with the frozen audit's rules.

## 4. Power, in retrospect

The preregistration's approximations held:
- observed P2 CI half-width ±2.0 (predicted ±2.5);
- P4 / P5 half-width ±3.6 (predicted ±4.6);
- P6 half-width ±1.5 (predicted ±1.5–2).

P4's observed effect (+3.5) is below the 80 %-power MDE (about 6.6 pp). The inconclusive result is therefore the expected outcome for an effect of that size.

## 5. Deviations

There are no deviations in the analysis. The execution amendment (A1) is documented in [ACL1_preregistration_amendments.md](ACL1_preregistration_amendments.md). One bug was fixed in an *exploratory* script before its results were used: the family-cluster bootstrap in `acl4_secondary.py` first grouped all seen and unseen tool items into one cluster. It now uses the frozen script's family / cluster rule.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — ACL-4: statistical analysis

**Decision:** D-106. **Date:** 2026-12-28.

## 1. Analyses run in this phase (all post hoc, exploratory)

| Analysis | Data | Unit and method | Multiplicity | Output |
|---|---|---|---|---|
| UTRB-v1 per-track reanalysis, all and strict subsets | existing predictions of base 1.5B, original SFT, control SFT, hard-negative SFT, Qwen 7B | paired request-clustered bootstrap (5 K per request resampled together), 10,000 resamples, seed 106101; second bootstrap over tool families (gold's bge-m3 cluster; held-out family for held tools) | Holm within the reported post hoc family: strict-subset and seen-track contrasts, forced and joint, 44 tests | `results/ACL3_posthoc_utrb.json` |
| Transfer gap (unseen-track gain − seen-track gain) | as above | independent bootstraps of the two tracks, difference of the bootstrap draws | none (descriptive) | same file |
| Per-family gains | the 4 N2 families, strict subset | point estimates; sign count | none | same file |
| confirm2 strict reanalysis | existing predictions; p034485 excluded | paired request-clustered bootstrap, 10,000, seed 106301 | none | `results/ACL3_confirm2_posthoc.json` |

**Correctness checks:**
- **The non-strict values reproduce the D-093 tables.** The UTRB-v1 "all" levels recompute the published UTRB-v1 numbers: for example base forced choice on seen tools 62.5 and original SFT 81.2, as in `PT_unified_comparison.md`. Differences of ±0.5 in CI endpoints are bootstrap seed effects.
- **The strict subsets are rule-based.** They come from `acl3_leakage.py`, whose rules were fixed for the new split before any output existed and were applied to the old sets unchanged. No subset was chosen by its result.

## 2. Reading the intervals

- **Width.** The CIs are request-level, and the five K-instances are never treated as independent. For example, the strict UTRB-v1 family subset is 75 requests (375 items), not 375 observations.
- **Family-cluster bootstrap:**
  - **Unseen tools:** 18–20 clusters. The intervals widen by about 1.5×; the SFT gains stay positive.
  - **Held-out families:** only 4 clusters, so the family-cluster interval is **not interpretable** as population inference over families. It is reported for completeness.
- **Non-significance is not equivalence.** For example, hard-negative − control SFT on strict unseen tools, +1.0 [−1.0, +2.9], does not show that hard negatives are useless for unseen tools. It shows that the effect is below about +3 pp, or that this sample is too small to detect it.
- **Holm.** Within the 44 reported post hoc tests:
  - **SFT − base forced choice:** adjusted p < 0.001 on every strict subset.
  - **Hard-negative − control SFT, joint, strict unseen tools:** adjusted p = 0.023.
  - **SFT − 7B, forced choice, strict unseen tools:** adjusted p < 0.001.
  - None of these is confirmatory.

## 3. Registered statistics for the confirmatory run (unchanged from ACL-1)

- **Inference:** paired request-clustered bootstrap, 10,000 resamples, seed 106201, with a family-cluster bootstrap for every contrast.
- **Primary contrasts:** Holm over P1–P6 (α = 0.05).
- **Minimum meaningful effect:** +3 pp.
- **Evidence classes:** supported / supported below the minimum meaningful effect / not supported / inconclusive.
- **Family-level consistency:** ≥ 6 of 8 eligible families positive.
- **Power** (scaled from UTRB-v1 CI widths): about 3.6 pp MDE for P2, about 6.6 pp for P4 / P5. P6 is underpowered near +3 pp.
- **Code:** `acl2_analyze.py`, frozen (sha256 in `results/ACL1_freeze.json`) and tested on synthetic predictions (`tests/test_acl.py`).

## 4. Multiple-comparison note for the paper

**A future manuscript must report the post hoc tests with their analysis family.** Holm here covers only the 44 tests of this reanalysis, not every analysis in the project. They must also be kept separate from the registered P1–P6.
