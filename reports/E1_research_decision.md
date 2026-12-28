# E1: research decision and Paper 1 readiness

**Decision:** D-104.
**Evidence:**
- `E1_confirm3_results.md`, `E1_call_propensity_analysis.md`, `E1_generalization_analysis.md` and `E1_confirm3_execution.md`;
- `results/E1_analysis.json` and `results/E1_audit.json`.

## 1. Registered outcome

**INPUT-SIDE NULL CONFIRMED.** On the independent confirm3 set (440 requests, 2,200 items, evaluated once), none of the following improves joint routing accuracy by the +3 pp minimum meaningful effect, and every 95 % CI excludes +3 pp:
- the 7B model-specific self-optimized prompt (Q2);
- the transferred structured prompt (P3T);
- the clean length-matched control (QC2);
- the frozen call threshold (P0-Cal);
- the 1.5B description library (L3);
- the 1.5B structured prompt (P3).

| Family | Contrasts | Range of Δ (pp) | Largest upper bound |
|---|---|---|---|
| 7B prompts / calibration | C1–C4 | 0.00 to +0.50 | +1.36 |
| 1.5B descriptions / prompt | C5–C6 | −0.50 to −0.14 | +1.41 |

**POST-TRAINING DIFFERENCE DETECTED:**
- SFT − 1.5B base = +16.18 [+13.91, +18.45];
- SFT − base with the best description library = +16.68 [+14.36, +19.00].

**CROSS-SCALE DIFFERENCE DETECTED, small:** SFT (1.5B) − 7B P0 = +2.73 [+1.05, +4.36], Holm 0.015.
- This is below the MME at the point estimate, it is on seen tools, and it is not detected with both arms at their frozen thresholds (+0.59 [−1.23, +2.32]).
- It is **not** an equivalence result in either direction, and **not** a general superiority result.

## 2. Answers to the E1 research questions

1. **Do the development-era input-side conclusions hold on independent data?** Yes.
   - Every input-side contrast replicated its UTRB-v1 sign or stayed at zero, and all shrank towards 0.
   - None became positive, and the propensity-not-discrimination mechanism replicated.
2. **Does post-training's advantage hold?** Yes.
   - SFT − base is the same size on confirm2 and confirm3 (+16.4 / +16.2) and larger than on UTRB-v1 (+13.4).
   - It is driven by discrimination: forced choice +13.9 and AUROC +0.051.
3. **Is the input-side null an artifact of thresholds?** No.
   - At a matched call rate on the unmodified 7B's own score, no prompt shows a meaningful gain (≤ +0.86 [0.00, +1.68]).
   - The frozen threshold equals greedy P0 (0.00).
4. **GEPA:**
   - The deployed GEPA arm is P0, so its confirm3 contrast is zero by construction.
   - GEPA's unfiltered native candidate is descriptively below P0 at a matched call rate (−0.95 [−1.91, −0.05]), replicating E2.
   - The template defect (all candidates instruct the router to append a sentence) remains a limitation. This is a result for one GEPA configuration, not for prompt optimization in general.

## 3. What E1 does not establish

- **No universal claims about prompts.** It does not show that prompt optimization is ineffective in general. Only the tested optimizers, prompts, library and models were confirmed null, on one task and one model family (Qwen2.5).
- **No universal claims about GRPO.** It does not show that GRPO fails in general. GRPO-anchoring is descriptive here: SFT-level discrimination with an over-abstaining call decision.
- **No equivalence claims.** It does not show that the 1.5B SFT is equivalent to, or generally better than, the 7B or the frontier model. Kimi was not evaluated on confirm3.
- **No validation of the labels.** The labels are rule-derived, with no human annotation.

## 4. Paper 1 readiness: **CONDITIONAL**

**Ready now:** the manuscript's central claims are supported on independent data with a registered, one-time analysis.
- Static input-side optimization did not improve routing.
- Its abstention effects are propensity shifts.
- Post-training changes discrimination.
- Abstention conclusions depend on the NO_CALL construction.

The revised manuscript (v1.1, 2026-12-28) integrates E2 and E1, with the limitations stated.

**Why not SUBMISSION-READY:** several claims depend on the validity of rule-derived labels, and no human has checked them.

| Claim | Label dependence | Without a label audit |
|---|---|---|
| Input-side null (paired contrasts C1–C6) | low: paired differences on identical items; label noise would have to correlate with the lever | stands |
| SFT − base +16 pp; forced-choice gain | low: effect is 5× any plausible noise | stands |
| Propensity vs discrimination split | low to moderate: forced choice uses the tool gold labels only | stands |
| **C9: SFT − 7B +2.7 pp** | **high**: 196 items / 114 requests decide it; a few percent label error among them could remove it | report as label-dependent |
| **Absolute NO_CALL accuracy levels and "genuine irrelevance"** | **high**: rests on the dataset's irrelevance rows being truly unanswerable with the offered catalogue | report as label-dependent |
| Ambiguous subgroup (62 items) | **high** by definition | descriptive only |

**The condition:** either complete the targeted human label audit below, or submit with C9 and the absolute NO_CALL levels explicitly labelled as dependent on unvalidated labels. The manuscript v1.1 already does the latter. The audit is recommended before submission to a venue that expects human-validated benchmarks.

## 5. Proposed targeted label audit (not performed; needs separate approval)

**Sample:** about 200 confirm3 requests, chosen without using any arm-specific score beyond the outcome disagreement:
1. **All 114 requests (196 items) where SFT and 7B P0 disagree** on correctness: 122 tool items and 74 NO_CALL items. This directly tests C9.
2. **All requests behind the 62 items flagged ambiguous** that are not already in set 1.
3. **A random 60 NO_CALL requests where every arm abstained,** stratified by `nocall_kind`. This checks the "genuine irrelevance" premise where no model disagreement points to an error.

**Protocol:**
- Two independent annotators see the request and the full candidate catalogue at K = 100, blind to arm outputs and existing labels.
- Each labels it {a specific tool, NO_CALL, ambiguous}, followed by adjudication.

**Report:**
- label-error rate per stratum, and agreement (Cohen's κ);
- C9 and NO_CALL accuracy recomputed on corrected labels, as a sensitivity analysis. It must not replace the registered result.

**Cost:** about 6–8 annotator-hours. No model calls are needed.

## 6. Status and next steps

- **confirm3 is spent.** It is not to be used for further selection or tuning.
- **Further work needs separate approval:**
  - additional experiments;
  - GEPA optimization (including a corrected-template rerun);
  - human annotation (including the audit above);
  - new training;
  - Paper 2 work.
- N9 remains paused.
