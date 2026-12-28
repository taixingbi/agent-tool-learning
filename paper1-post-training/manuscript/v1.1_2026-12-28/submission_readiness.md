# Submission-readiness assessment — manuscript v1.1 (D-104)

**Classification: CONDITIONAL.** The full reasoning is in [reports/E1_research_decision.md](../../../reports/E1_research_decision.md) §4.

**Status:**

| | |
|---|---|
| Experimental phases S0–S4, the post-training study, E2 (GEPA) and E1 (confirm3) | **complete** |
| Manuscript draft v1.1 | **complete**: E2 and E1 integrated. 11 figures; new tables for confirm3 and confirm3 propensity; 89 machine-checked numbers |
| confirm3 | **spent** (evaluated once, D-104) |

**What changed since v1.0:**
- v1.0's essential gap was independent confirmation of the input-side conclusions. E1 has now confirmed them for the six preselected arms.
- v1.0 also lacked an established optimizer. E2 has added one, GEPA, in one configuration.
- What remains is the label question and presentation.

## 1. Readiness by criterion

| Criterion | Status | Comment |
|---|---|---|
| Claims match evidence | **ready** | claim-to-evidence matrix (sections A–F); 89 machine-checked numbers, 0 mismatches; must-not-claim list extended for E1 / E2 |
| Post-training evidence | **ready** | multi-seed and compute-matched; SFT − base confirmed on three independent sets (Paper-1 confirm, confirm2, confirm3) |
| Input-side evidence | **ready, with scope** | five screening studies plus confirmed nulls for six arms on confirm3 (all upper bounds ≤ +1.41 pp) |
| Input-side evidence: open items | **disclosed** | the other screened variants are screening only; the 1.5B prompt's joint harm did not replicate (its forced-choice harm did) |
| Established optimizer | **ready, with scope** | GEPA in one configuration; template defect disclosed prominently; NO-GO bounded to that configuration |
| Statistics | **ready** | request-clustered paired bootstrap; Holm; MME-based confirmed-null rule; no equivalence language for C7–C9 |
| Labels | **condition** | rule-derived. The small SFT − 7B difference (C9) and the absolute NO_CALL levels depend on them (see below) |
| Generality | **gap (disclosed)** | one model family, two sizes |
| Reproducibility artifacts | **mostly ready** | code, freezes, hashes, audits and figure scripts committed; raw predictions are local and git-ignored (not redistributable) |
| Format and authors | **gap (presentational)** | Typst source and PDF; LaTeX conversion is mechanical; author placeholders remain |

## 2. Claims that depend on human label validation

| Claim | Dependence |
|---|---|
| Input-side nulls (paired contrasts) | low |
| SFT − base | low |
| Propensity / discrimination split | low to moderate |
| **SFT − 7B on confirm3 (+2.73 pp)** | **high**: 196 disagreement items decide it |
| **Absolute NO_CALL accuracy; "genuine irrelevance" premise** | **high** |
| Ambiguous-subgroup results | high (descriptive only) |

**Proposed targeted audit:** about 200 confirm3 requests (all 114 SFT / 7B disagreement requests, the ambiguous items, and 60 random NO_CALL requests); two blinded annotators; κ; a sensitivity re-analysis. It is **not performed** and needs separate approval (E1_research_decision §5).

## 3. Venue fit (indicative)

| Venue type | Fit |
|---|---|
| Workshop, or empirical / negative-results track | **submittable now** |
| Main ML / NLP conference | **submittable** once the label condition is met, or with C9 and the absolute NO_CALL levels explicitly marked as label-dependent (v1.1 does this) |
| Journal (for example TMLR) | as above, plus the label audit; a second model family strengthens the paper |

## 4. Overall judgement

**Independently confirmed:**
- the input-side nulls (six arms);
- SFT − base (three sets);
- the propensity / discrimination split on confirm3;
- the hard-negative reversal (confirm2).

**Bounded:**
- GEPA, by one configuration and a disclosed template defect;
- the cross-scale comparison, by seen tools and labels.

**The remaining condition** is the targeted label audit, or an explicit label-dependence disclaimer, which v1.1 includes. The other gaps are presentational.

## 5. Unfinished work (not started; each needs separate approval)

- targeted human label audit;
- second model family;
- corrected-template or stronger-reflector GEPA;
- LaTeX conversion and venue formatting;
- Paper 2.
