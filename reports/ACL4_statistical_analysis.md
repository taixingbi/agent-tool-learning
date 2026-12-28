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
