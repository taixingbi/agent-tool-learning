# Paper 1 ACL extension: reviewer gap analysis after Tiers 1–3

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Supersedes** the open-item status in `ACL0_reviewer_gap_analysis.md` (D-106), which is kept unchanged.

| # | Likely reviewer concern | Status after D-109 | What remains |
|---|---|---|---|
| 1 | "SDT framing is not new" | **Conceded.** The paper cites Green & Swets, Cacioli 2026, AgentAbstain 2026 and Gupta 2026, and presents the decomposition as a lens | Wording only |
| 2 | "Prompt-optimization baseline is weak" | **Partly addressed.** E2 defect corrected and verified (0 extra-output proposals); model-specific GEPA, 2 seeds × 2 families, registered budget, selection on separate data, a fresh holdout; null with tight CIs | Local non-thinking 7B reflector with about 40 % empty reflections; no frontier reflector; no JTPRO / PA-Tool-style description optimization (descriptions frozen by design). **Expect this objection.** |
| 3 | "Gains are threshold artefacts" | **Addressed.** H2 (beyond the calibrated threshold), matched call rate, the D-107 oracle threshold | — |
| 4 | "Single benchmark / in-distribution only" | **Partly addressed.** T2 external (mixed); T3 a new sealed holdout with unseen tools and families | All tool requests are xLAM-derived (APIGen / RapidAPI) in T1 / T3; external discrimination gains are small or seed-dependent |
| 5 | "Contamination" | **Addressed for direct exposure.** Lexical and semantic near-duplicate rules registered before inference; three exposure forms reported | Foundation-model exposure unknown; tool-level project-history exposure (35–45 % of unseen golds were T1 golds) |
| 6 | "Hard-negative result is a labelling artefact" | **Open (moderate).** Paired contrasts; the effect replicates across seeds, families and tiers | No human audit of hard NO_CALL items; a sampled audit is recommended |
| 7 | "Two small models, two seeds" | **Unchanged.** Two families; two adapter seeds (seed variance in Qwen's HN criterion about 5 pp) | No larger models; no third seed |
| 8 | "Prevalence results are trivial reweighting" | **Conceded in framing.** Reported as reweighted (not independent runs), with prior-shift citations; the contribution is the size and sign of real intervention reversals | Present a Saerens / BBSE-style prior-adjusted baseline (descriptive here) |
| 9 | "Hidden regressions are known" | **Conceded in framing** (ToolFailBench). The specific replicated hard-negative case is the contribution | — |
| 10 | "Multiple comparisons / p-hacking" | **Addressed.** Preregistrations and freezes per tier, Holm, a single holdout evaluation, sensitivity populations, amendments recorded before evaluation | — |
| 11 | "Compute fairness" | **Partly addressed.** Costs reported descriptively; no claim of matched compute | — |
| 12 | "No argument generation or execution" | **Out of scope by design.** The paper studies the routing decision only and says so | Possible reviewer objection to scope |
| 13 | ARR format | **Open.** ACL LaTeX port, 8-page limit, Limitations section, Responsible NLP checklist (compute, held-out tuning, error bars, AI-assistant disclosure) | Not started; the manuscript is Typst |
| 14 | Human validation | **Declined by the owner** (D-105); an accepted limitation | State it in Limitations |
