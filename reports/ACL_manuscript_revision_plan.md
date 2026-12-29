# Paper 1 ACL extension: manuscript revision plan (ACL format)

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Base:** manuscript v1.2, which is **not modified**. The ACL version will be a new versioned directory.

**Evidence:**
- [ACL6_unified_results.md](ACL6_unified_results.md);
- [ACL_final_claim_matrix.md](ACL_final_claim_matrix.md);
- [ACL_manuscript_evidence_update_D109.md](ACL_manuscript_evidence_update_D109.md).

The D-106 plan is kept verbatim in the appendix. It is superseded where the text below differs.

## 1. Narrative and contributions (from the claim matrix; only "strongly supported" or "restricted scope" claims)

**Provisional title:** *Beyond Joint Accuracy: Disentangling Tool Discrimination and Call Decisions in LLM Tool Routing*. The title is not yet approved.

1. **Attribution on matched items.** Prompt optimization (S1–S4, E2 and the corrected model-specific GEPA), standard SFT, hard-negative SFT and threshold calibration are scored on three quantities: forced-choice tool discrimination, call-score AUROC and the call rate. This is the SDT lens, cited as such.
2. **Weight-side vs input-side.** Standard SFT raises discrimination and beats the calibrated threshold and matched-rate baselines in every tier (A1, A2, A6). Every input-side and threshold intervention moves only the criterion (B1, B2, B4, B8).
3. **Hard negatives.** The missed-call cost is large, replicated and mostly a criterion shift (A9, A10). The discrimination gain is specific to near-miss negative lists (A8).
4. **Evaluation under shift.** Joint accuracy hides missed-call regressions (C1). Rankings reverse with prevalence and with how the negatives are constructed (C2). Fixed thresholds do not transfer (B7). The paper recommends CALL-only metrics, matched-rate comparisons and prevalence sweeps.
5. **Protocol.** Leakage-controlled sealed holdouts with lexical and semantic near-duplicate rules registered before inference (C5).

## 2. Main paper (8 pages)

| Section | Content | Space |
|---|---|---|
| 1 Introduction | problem; the three quantities; contributions (§1); no novelty claim for SDT or prevalence math | 1 p |
| 2 Related work | tool-call decision / abstention (When2Call, BFCL irrelevance, MetaTool, PRISMS, SABEval, AgentAbstain, Gupta 2026); prompt / description optimization (GEPA, JTPRO, PA-Tool, Trace-Free+); post-training (ToolRL, Tool-N1, Hammer); prior shift (Saerens, BBSE, Brabec); hard negatives (DPR, RocketQA, SimANS) | 0.75 p |
| 3 Task, metrics, decomposition | routing task; S1 score; forced choice; call rate; prevalence-reweighted joint accuracy; matched-rate comparison | 0.75 p |
| 4 Data and protocol | ACL-1 / ACL-6 construction; leakage and semantic rules; external benchmarks (routing-only / adapted); spent-set policy | 0.75 p |
| 5 Interventions | input-side (incl. corrected GEPA: defect, budget, reflector, selection); SFT and hard-negative SFT; thresholds | 0.75 p |
| 6 Results | (a) three-dimension figure; (b) matched-rate table; (c) GEPA null; (d) hard vs random lists figure; (e) prevalence-crossover figure; (f) hidden-regression table; (g) external summary | 3 p |
| 7 Discussion and recommendations | what each intervention changes; practical evaluation checklist | 0.5 p |
| 8 Limitations (not counted) | the items in §4 | — |

## 3. Appendix

- full per-tier tables;
- every subset (track, K, NO_CALL source);
- threshold-robustness grid;
- GEPA candidates, costs and the E2 defect audit;
- leakage audits;
- seed-43 replication;
- prompts;
- the Responsible NLP checklist answers.

## 4. Limitations section (draft list)

- **Models:** two small model families; two adapter seeds.
- **Prompt optimization:**
  - one optimizer with a local 7B reflector (empty-reflection rate about 40 %);
  - descriptions frozen, so JTPRO / PA-Tool-style methods are not tested.
- **Data:**
  - one request source (xLAM) for CALL items in T1 / T3;
  - external benchmarks routing-only or adapted.
- **Labels:** no human label validation (the hard NO_CALL items especially).
- **Exposure:** foundation-model exposure unknown; partial tool-level project-history exposure.
- **Prevalence results:** prevalence curves are reweightings of fixed pools.
- **Scope:** only the routing decision; no arguments or execution.

## 5. Work items and order

1. **Port to the ACL LaTeX template** and write the 8-page main text from §2.
2. **Regenerate the figures** from `results/ACL2_analysis.json`, `ACL5_analysis.json` and `ACL6_analysis.json`. Use no numbers not in those files.
3. **Run a claim audit:** every sentence maps to a claim-matrix row; no "Removed" or "Contradicted" claim appears.
4. **Complete the Responsible NLP checklist:**
   - compute: D-107 5.6, D-108 0.35, D-109 1.9 GPU-h, plus earlier phases;
   - split sizes;
   - AI-assistant disclosure.
5. **Venue timing:**
   - **Not** the 4 Jan 2027 ARR cycle.
   - The next announced ARR deadline is 5 Apr 2027 (EMNLP 2027 site). Verify the date when planning.
   - Main vs Findings is the owner's choice (novelty risk moderate).

## 6. Optional strengthening (each needs approval)

These are not needed for the claims in §1. Each would address a reviewer concern from `ACL_reviewer_gap_analysis.md`:
- human audit of a sample of hard NO_CALL items (concern 6);
- a stronger reflector for GEPA (concern 2);
- a third adapter seed (concern 7).

---

## Appendix: D-106 revision plan (preserved verbatim; superseded where the D-109 text above differs)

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
