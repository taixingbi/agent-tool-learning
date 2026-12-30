# D-110: statistical analysis

**Code and runs.** `paper1-post-training/acl/d110_analyze.py`, frozen in `results/D110_freeze.json`. Its final registered run follows amendments A1–A3 (`reports/D110_preregistration_amendments.md`). Exploratory Phase C: `d110_phasec.py`.

**Outputs:** `results/D110_analysis.json`, `results/D110_phasec.json`; tables in `paper1-tool-routing/paper/d110_materials/tables.md`.

## 1. Protocol as applied

| Item | Value |
|---|---|
| Units | API-Bank: dialogues (212 clusters; 1,596 k5 / k10 items). ACL-7: requests (207 clusters after excluding 33 semantic near-duplicates; 1,656 items). A cluster holds the CALL and gold-removed NO_CALL items of one request or dialogue |
| Bootstrap | 10,000 cluster resamples, seed 110201; paired across arms; 95 % percentile CIs; two-sided bootstrap p |
| Primaries | 24 = 2 datasets × 3 families × {H1_bal, H2_miss, H3_p01, H3_p09}; Holm |
| Minimum effects | H1 +3 pp; H2 +5 pp (missed-call tolerance); H3 ends are directional significance tests, and a reversal needs both ends |
| Classes | the D-109 function: a significant effect in the opposite direction is never "supported" (`tests/test_acl6.py`, `tests/test_d110.py`) |
| Prevalence | 10–90 % in steps of 10, reweighting fixed class-conditional estimates (simulated shifts, not observed workloads) |
| Seeds | the seed-43 adapters (Qwen, Granite) are reported separately, as secondary replicates; OLMo has one seed |

## 2. Results

**Primaries.**
- **H1 and H2:** all 12 supported. Holm p < 0.001 each; the smallest effect is Granite H2 on API-Bank, +8.9 [+5.2, +12.8].
- **H3, ten of 12 ends supported, one inconclusive, one opposite:**
  - inconclusive: OLMo, ACL-7, at 90 %: +1.8 [−0.7, +4.3];
  - opposite: Granite, API-Bank, at 90 %: −4.0 [−5.7, −2.4].

**Findings** (registered rule):

| Finding | API-Bank | ACL-7 |
|---|---|---|
| H1 | supported | supported |
| H2 | supported | supported |
| H3 | partially supported | partially supported |

**Minimum detectable effects** (80 % power at each contrast's Holm step):
- H1: 3.3–4.6 pp;
- H2: 5.7–8.4 pp.

All supported effects exceed their MDE. The closest is Granite API-Bank H2: +8.9 against an MDE of 7.4.

**Seed variability (Qwen and Granite; secondary):**
- seed-43 HN − SFT missed calls: +22.2 / +23.3 (API-Bank) and +20.3 / +20.7 (ACL-7);
- seed-43 SFT + τ − base + τ: +11.2 / +15.9 (API-Bank) and +10.6 / +10.1 (ACL-7).

The adapter seeds agree in sign and approximate size on every H1 / H2 contrast.

## 3. Things the analysis does not license

- **No pooling across datasets or tiers.** API-Bank, ACL-7 and the D-107 to D-109 sets are separate tables.
- **No equivalence claims.** For example, OLMo's ACL-7 90 % end is inconclusive, not "no difference".
- **Construction scope.** All D-110 NO_CALL items are gold-removed lists, so H2 / H3 statements about NO_CALL are conditional on that construction.
- **Not independent experiments.** Prevalence points are reweightings.
- **No confirmatory weight for Phase C.** It is exploratory (one seed, untuned learning rate).

## 4. Integrity record

- **Freezes:** committed before the evaluations they cover. Amendments:
  - A1 (training wrapper; before OLMo training);
  - A2 → A3 (API-Bank duplicate ids). The first API-Bank test evaluation is **invalid**: the evaluator used another item's prompt for duplicated ids. It was quarantined, the items rebuilt and the set re-evaluated once. The invalid numbers are not reported.
- **API-Bank calibration and ACL-7:** unaffected (unique ids).
- **Completeness:**
  - ACL-7 holdout: SFT arms passed `acl2_check --sealed` for Qwen and Granite;
  - all 36 sealed files hold complete rows (`results/D110_sealed_hashes.json`);
  - 0 skipped rows reported by `pt_eval`.
- **Tests:** `tests/test_d110.py` checks the H3 end classes, that a negative effect is never supported, the finding rules and the count of 24 primaries. The full suite passes.
