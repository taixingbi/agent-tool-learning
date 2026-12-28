# Paper 1 ACL extension — manuscript revision plan (ACL format)

**Decision:** D-106. **Date:** 2026-12-28.

**Base:** manuscript v1.2, which is **not modified** in this phase. The ACL version will be a new versioned directory, written after Session A (see [next-phase plan](ACL_next_phase_plan.md)).

**Venue:** not selected; the format targets ACL / ARR rules.

## 1. Proposed contribution statements

Each statement is conditional on the stated evidence; nothing in brackets may be claimed until it exists.

1. **A controlled attribution study.** Input-side interventions (description rewriting, agent prompts, model-specific optimization, GEPA, calibrated thresholds) and weight-side interventions (SFT, hard-negative SFT, GRPO) are scored on the same tool-routing task. Each is separated into a criterion component (call propensity) and a sensitivity component (forced-choice discrimination).
2. **The asymmetry.** In the tested configurations, input-side methods moved only the criterion; a dev-calibrated threshold reproduced their gains. SFT moved sensitivity: an oracle threshold on the base recovers 2.6 of 16.2 pp. [Cross-family: pending Granite P1–P3.]
3. **Generalization.** SFT's sensitivity gain transfers to tools and tool families excluded from training under a strict leakage protocol. [Confirmatory: pending P4/P5 on the family-disjoint ACL-1 holdout; currently exploratory on Qwen.]
4. **Hard negatives act on both axes.** They raise discrimination and abstention together, with abstention concentrated on unfamiliar tools, so their joint benefit depends on tool familiarity. [Pending P6 + secondary contrasts; currently exploratory.]
5. **A leakage-controlled benchmark protocol for unseen-tool / unseen-family routing.** Family and alias buffers, two-way request disjointness, and a released audit script.

## 2. Revised research questions

- **RQ1.** Do input-side interventions change discrimination, or only the call criterion?
- **RQ2.** Does post-training change discrimination, and does it survive threshold matching? Across model families?
- **RQ3.** Does the discrimination gain transfer to unseen tools and unseen tool families?
- **RQ4.** How do hard negatives and RL trade discrimination against propensity?

## 3. Main paper (8 pages) vs appendix

| Main paper | Appendix |
|---|---|
| task and two-axis (SDT) framing; metrics | full metric definitions; the label-mix identity |
| benchmark construction summary + leakage protocol (one table) | the full leakage audit; buffers; per-family sizes; UTRB-v1 correction |
| arms (one table) | configs, prompts, GEPA details, the S4 gate table |
| RQ1 results: input-side vs threshold (one figure) | per-arm tables; F2 sensitivity |
| RQ2 results: SFT vs base / threshold / oracle, two families (one figure) | per-K, per-track tables; seeds |
| RQ3 results: transfer by track (one figure) | family-level results |
| RQ4 results: hard negatives / GRPO on both axes (one table) | the GRPO learning-signal analysis |
| Limitations (required section, not counted) | Responsible NLP checklist answers |

## 4. New tables and figures

1. **Figure: two-axis plane.** Forced-choice accuracy against call propensity (or AUROC) per arm, both families, with arrows from base to each intervention.
2. **Figure: transfer by track.** Gain over base, seen / unseen / family, per family and per arm.
3. **Table: leakage protocol and gate results** for the new holdout.
4. **Table: hard negatives on both axes.** Forced choice, missed calls and joint, by track.
5. **Figure: joint accuracy as a function of NO_CALL prevalence π.** An analytic mixture from the per-label accuracies; no new inference.

## 5. Claims needing stronger evidence (do not state without it)

- **Cross-family generality of B / C:** Granite P1–P3.
- **Unseen-family generalization:** P4 / P5.
- **Hard negatives as a two-axis intervention:** P6 + secondary.
- **Anything about prompt optimization in general:** Tier 3 strong baselines.
- **External validity:** Tier 2 benchmarks.

## 6. Claims to narrow or remove

| Claim | Action |
|---|---|
| propensity vs discrimination as a new concept | **remove**; present it as SDT applied to tool routing |
| "prompt optimization does not help" | **narrow** to "the tested input-side methods and configurations" |
| SFT vs 7B | **keep secondary**: "at least matched on familiar tools" |
| GRPO vs SFT | **narrow** to the 1.5B model and the tested reward / configurations; discuss ToolRL / Tool-N1 |
| any held-out-family statement from UTRB-v1 | **remove** (leaky) |
| "unseen tools" | define it as excluded from training inputs, not from pre-training |

## 7. Remaining reviewer concerns after the plan

These remain open even after Session A:
- a single data source (Tier 2);
- rule-derived labels with no human validation (accepted limitation);
- strong prompt baselines (Tier 3);
- two families at 1.5–2.5 B (scale);
- a seed count of 1–2.
