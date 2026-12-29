# ACL Tier 3 (ACL-6): research decision

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Basis:**
- the registered analysis (`ACL6_statistical_analysis.md`), run once on the new sealed holdout, which is now spent;
- the Tier 1–3 synthesis (`ACL6_unified_results.md`);
- the novelty update (`ACL6_novelty_update.md`).

## Decision: GO for ACL manuscript preparation, with the restricted claim set in `ACL_final_claim_matrix.md`

**This is the registered rule outcome** (preregistration §9):
- H2, H4 and H6 supported;
- corrected GEPA evaluated in both families with both seeds;
- no critical validity defect.

**It does not authorize submission.** "GO" means the manuscript can now be rewritten around evidence that is complete for its claims. It does not mean a submission is ready.

**The novelty clause was considered and not applied.** The registered clause lets novelty lower this decision. I did not apply it, because:
- the differentiated contribution is empirical, not conceptual (§3);
- the decision concerns *preparation*;
- novelty risk bears on the venue (Main vs Findings), which is the owner's choice.

## 1. Answers to the research questions

| RQ | Answer (confirmatory unless marked) |
|---|---|
| RQ1 strong prompt optimization | **No genuine discrimination gain.** Corrected, model-specific GEPA (official 0.1.4, local 7B reflector, 2 seeds × 2 families, registered budget): in Granite no candidate beat P0 on development data; in Qwen the selected prompt's forced-choice −1.1 and AUROC +1.1 both stay below +3, and its +1.6 joint gain is a criterion shift that a calibrated threshold reproduces (H1 not supported). Scope: this optimizer and this reflector only |
| RQ2 attribution | **The interventions act on different dimensions.** Standard SFT raises discrimination (forced +7.9 / +5.3, AUROC +6.0 / +4.5) and survives threshold calibration (H2: +9.0 / +6.4 at p = 0.5) and matched call rates (+9.6 / +9.5). Hard-negative SFT shifts the criterion towards NO_CALL and adds discrimination only on near-miss negative lists. Prompts and thresholds move only the criterion |
| RQ3 prevalence shift | **Rankings depend on prevalence** (H5). Hard-negative vs standard SFT: −21.3 / −15.9 at 10 % NO_CALL, +13.2 / +9.9 at 90 %; crossover at p ≈ 0.59 in both families. Calibrated and prompt-shifted bases reverse at small magnitude. A fixed historical threshold fails in both directions |
| RQ4 conditional shift | **Negative construction dominates.** On hard lists (dataset-offered near-miss tools), base and standard SFT are at chance (AUROC 52–55) and hard-negative SFT reaches 76–79 (H3 interaction +27.0 / +24.1). On random lists hard-negative SFT abstains from easy calls (CALL 49 / 59 % vs 98 %). Tool novelty (seen, unseen tool, unseen family) and NO_CALL source shift levels by only a few points (secondary) |
| RQ5 hidden regressions | **Yes** (H4). Hard-negative SFT vs base: +4.0 / +1.5 joint with −15.9 / −7.4 CALL; frozen D-107 τ in Granite: −0.5 joint, −6.7 CALL. Also AUROC gains without operating-point gains, and tool-selection gains without routing gains |
| RQ6 robustness | **Post-training findings replicate** across both families and both adapter seeds (9 / 9 non-degenerate checks), across Tiers 1–3 for standard SFT, and across Tiers 2–3 for the hard-negative cost. **Prompt-optimization robustness is not assessable:** only 1 of 4 GEPA runs produced a non-P0 prompt |

## 2. GO criteria (brief §14) checked

| Criterion | Status |
|---|---|
| Corrected prompt optimization evaluated against credible baselines | **met.** The E2 defect was fixed and verified (0 format violations); model-specific; 2 seeds; compared with the hand-written prompt, the calibrated threshold, the matched rate and both SFT arms. **Limitation:** a local 7B reflector, 33–46 % of whose reflections were empty |
| Principal findings supported by valid held-out evidence | **met.** A fresh sealed holdout; registered primary population excluding semantic near-duplicates; 10,000-resample paired bootstrap, Holm; sensitivity on the full holdout gives identical classes |
| Distribution-dependent effects and hidden regressions characterized | **met** (H3, H4, H5 supported; separate mechanism analyses) |
| Manuscript claims reflect Tiers 1–3 | **to be applied** via `ACL_manuscript_evidence_update_D109.md` and `ACL_final_claim_matrix.md` |
| No unresolved critical validity defect | **met, with moderate open risks** (§4). None changes a registered conclusion |

## 3. Novelty position (from `ACL6_novelty_update.md`)

**Not contributions:**
- separating criterion from discrimination (SDT; already applied to LLMs: Cacioli 2026, AgentAbstain 2026, Gupta 2026);
- prevalence reweighting or prior-shift thresholds (Saerens 2002; Lipton 2018; Brabec 2020);
- "aggregates hide failures" (ToolFailBench).

**What is differentiated** is an **attribution study on matched items with held-out data**:
- **(a)** weight-side vs input-side interventions decomposed into three dimensions on one sealed holdout, with the input-side null now covering a corrected, model-specific GEPA;
- **(b)** the **hard-negative missed-call regression** in a generative router, replicated across two families, two seeds, a new sealed set and three external benchmarks, with its mechanism separated (criterion shift + construction-specific discrimination);
- **(c)** the **sign flips** of joint-accuracy rankings with prevalence and negative construction, against stable discrimination rankings.

**Precedent and risk:**
- **Partial precedents:** Hammer (selection vs irrelevance trade-off), When2Call (over-conservative SFT) and retrieval false-negative work.
- **Novelty risk for ACL Main:** moderate. Findings is a realistic fallback.

## 4. Open risks (none critical)

1. **Hard NO_CALL label validity.** The hard lists use the source datasets' own offered tools, and base models answer NO_CALL on only 6–13 % of them.
   - **The risk:** with no human audit, part of that difficulty may be label ambiguity. This scales the H3 interaction's size.
   - **What still stands:** paired contrasts on identical items keep the direction interpretable.
2. **The prompt-optimizer scope is narrow.**
   - **What was run:** one optimizer and one local non-thinking reflector, with about 40 % empty reflections and a 3,000-call budget per run.
   - **What was not run:** P4 (JTPRO-style optimization) is out of scope because descriptions are frozen.
   - **Consequence:** the claim must say "this optimizer configuration".
3. **Project-history exposure of tools.** 35–45 % of unseen-tool and unseen-family holdout golds were ACL-1 evaluation golds, with different requests. Foundation-model exposure is unknown everywhere.
4. **GEPA had no K = 50 optimization examples.** The GEPA optimization and Pareto data come from the D-107 training pool and have K ≤ 20.
5. **Two families and two adapter seeds.** These are small 1.5B / 2B models only.

## 5. Recommendation for the manuscript (details: `ACL_manuscript_revision_plan.md`)

**Narrative:** *Beyond Joint Accuracy: Disentangling Tool Discrimination and Call Decisions in LLM Tool Routing* remains a fitting provisional title. The paper's thesis becomes:

> "joint accuracy conflates three separable quantities; across three evaluation tiers, weight-side SFT moves tool discrimination, hard-negative SFT and every input-side or threshold intervention move the call criterion, and the criterion's cost (missed calls) is invisible at a single prevalence."

**Timing:**
- **Do not target the 4 Jan 2027 ARR cycle** (six days away): the LaTeX port, the 8-page limit, the Responsible NLP checklist and the claim rewrite are not done.
- **The next announced ARR deadline is 5 Apr 2027** (EMNLP 2027 site).

**Optional work that would strengthen the paper** (each needs approval; none is needed for the registered claims):
- **(a)** a human audit of a sample of hard NO_CALL items;
- **(b)** a stronger reflector (paid or larger local model) for GEPA;
- **(c)** a third adapter seed for the hard-negative criterion variance (Qwen seeds differ by about 5 pp CALL);
- **(d)** a JTPRO-style optimizer, which needs a decision to unfreeze descriptions.

**Unchanged:** manuscript v1.2. **Out of scope:** Paper 2, Paper 3 and N9.
