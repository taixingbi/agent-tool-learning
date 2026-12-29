# Paper 1 ACL extension: next-phase plan

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Recommendation:** **GO for ACL manuscript preparation** ([ACL6_research_decision.md](ACL6_research_decision.md)), with the restricted claim set in [ACL_final_claim_matrix.md](ACL_final_claim_matrix.md).

Tier 3 is executed:
- a corrected, model-specific GEPA, 2 seeds × 2 families;
- a new sealed holdout, now spent;
- distribution-shift, matched-rate, threshold and hidden-regression analyses;
- one gpu-node-1 window of 1 h 55 min 36 s, restored.

The D-108 plan (with D-107 and D-106 inside it) is kept verbatim in the appendix.

## Session E: ACL manuscript preparation (no compute)

1. **Write the ACL version** in a new versioned directory, following [ACL_manuscript_revision_plan.md](ACL_manuscript_revision_plan.md): the narrative, 8-page layout, figures and Limitations.
2. **Claim audit** against [ACL_final_claim_matrix.md](ACL_final_claim_matrix.md). Apply the "must not claim" list in [ACL_manuscript_evidence_update_D109.md](ACL_manuscript_evidence_update_D109.md) §4.
3. **ACL LaTeX port and Responsible NLP checklist.** The compute figures are in the evidence update §5.
4. **Timing:** not the 4 Jan 2027 ARR cycle. Plan against the next announced deadline, 5 Apr 2027 (verify), and leave the Main / Findings choice to the owner.

## Optional strengthening (each needs separate approval; none is needed for the registered claims)

1. **Human audit** of a stratified sample of hard NO_CALL items (ACL-6 hard lists), to bound label noise in the H3 interaction.
2. **GEPA with a stronger reflector**, on new held-out data only. The ACL-6 holdout is spent.
3. **A third adapter seed** (seed 44) for both families, for the variance of the hard-negative criterion.
4. **A description-level optimizer** (JTPRO / PA-Tool style). This requires a decision to unfreeze tool descriptions, which changes the study's scope.

## Out of scope throughout

These are unchanged:
- Paper 2, Paper 3, N9;
- new training without approval;
- reuse of any spent set (ACL-1, Tier 2 test splits, ACL-6 holdout, confirm2, confirm3) for selection or confirmation.

## Appendix: D-108 record (preserved verbatim; superseded where the D-109 text above differs)

# Paper 1 ACL extension — next-phase plan

**Decision:** D-108. **Date:** 2026-12-29 (ET).

**Recommendation:** **CONDITIONAL GO for Tier 3** ([ACL5_research_decision.md](ACL5_research_decision.md)), with narrowed external claims.

Tier 2 (Session C of the D-107 plan) is executed:
- BFCL v4 single-turn (routing-only), When2Call test (adapted) and MetaTool Task 2 (routing-only);
- the frozen D-107 adapters of both families at both seeds;
- one gpu-node-1 window, 20 min 48 s of downtime, restored.

The D-107 plan is kept verbatim in the appendix.

## Session B′: manuscript evidence integration (no compute; before Tier 3)

1. **Apply [ACL_manuscript_evidence_update_D108.md](ACL_manuscript_evidence_update_D108.md):**
   - external tool discrimination: small near the ceiling, seed-dependent on MetaTool;
   - hard negatives: no external call-decision gain beyond standard SFT, and a large, seed-stable missed-call cost;
   - standard SFT: joint gains not explained by a threshold;
   - two-way threshold transfer.
2. **Report BFCL and When2Call as one source group,** and label every Tier 2 number as routing-only or adapted.
3. **Format and compute accounting.** Format work is as in D-107 (SDT framing, ACL LaTeX port, 8-page limit, Responsible NLP checklist). Record compute: D-107 about 5.6 GPU-h; D-108 about 0.35 GPU-h of inference.

## Session D: Tier 3 (needs API approval for strong reflectors; conditions from ACL5_research_decision.md §3)

1. **Corrected GEPA / model-specific prompt optimization** (unchanged scope from D-106 / D-107).
2. **Robustness suite.** Every Tier 3 robustness evaluation carries:
   - an external CALL-only set (missed calls);
   - a benchmark-calibrated threshold baseline;
   - matched-call-rate comparisons, alongside joint accuracy.
3. **Distribution shift:**
   - NO_CALL prevalence sweeps (descriptive on spent outputs; confirmatory only on new held-out data);
   - candidate-count (K) shift, including K < 5, which never appears in training.
4. **New held-out data for any confirmatory claim.** ACL-1 and the Tier 2 test splits are spent. An external tool-discrimination test needs headroom (large K or similar distractors).

## Further Tier 1 / Tier 2 follow-ups (optional, only with new sealed data)

- **Seeds 44+ for both families.** MetaTool showed seed disagreement (Granite forced +7.3 vs +0.5).
- **A missed-call-aware regression rule** in any future preregistration. The D-108 H5 rule used joint accuracy only.
- **P4 power** (Granite family transfer): a new family-disjoint sealed set of about 500 family requests.

## Out of scope throughout

These are unchanged:
- Paper 2, Paper 3, N9;
- human annotation;
- a third model family, unless separately approved;
- any reuse of spent test splits for method selection.

## Appendix: D-107 record (preserved verbatim; superseded where the D-108 text above differs)

# Paper 1 ACL extension — next-phase plan

**Decision:** D-107. **Date:** 2026-12-29 (ET).

**Recommendation:** **CONDITIONAL GO for Tier 2** ([ACL4_research_decision.md](ACL4_research_decision.md)). Tier 1 is executed: Session A of the D-106 plan is done, including seed 43 for both families. Only M5 (optional GRPO) was not run. The D-106 plan is kept verbatim in the appendix.

## Session B: ACL evidence update and writing (no compute)

1. **SFT finding.** Integrate D-107: SFT discrimination gains replicate in Granite. Unseen-tool transfer holds in both families; held-out-family transfer is confirmed in Qwen and inconclusive in Granite.
2. **Hard negatives.** Replace the D-106 exploratory "hard negatives raise abstention on unfamiliar tools" with the D-107 result: not reproducible across seeds and families. The main effect is call/no-call AUROC (+0.25 to +0.27).
3. **Thresholds.** Describe the threshold baseline together with prevalence: dev is 50 % NO_CALL, eval 26 %.
4. **Format.** SDT reframing, contrary literature, ACL LaTeX port, 8-page limit and the Responsible NLP checklist, as in D-106.
5. **Compute accounting.** Record D-107 compute: about 5.6 GPU-h on one RTX 3090.

## Session C: Tier 2 (CPU mapping + about 1–3 GPU-h; preregister first)

1. **BFCL single-turn** (simple / multiple / irrelevance / live) as K-way + NO_CALL. Run the Granite and Qwen M0 / M3 / M4 adapters from D-107 **unchanged**, with no retraining.
2. **When2Call test split** for CALL vs NO_CALL. Audit overlap with the When2Call train rows used in ACL-1 training.
3. **MetaTool / ToolE** for awareness and similar-choice selection.
4. **Contamination audit:** extend `acl3_leakage.py` to each benchmark; freeze; evaluate once.
5. **Window.** One gpu-node-1 window, serving the existing adapters. Restore the shared 7B afterwards.

## Further Tier 1 (optional, only with a new sealed set)

- **P4 power.** Settling Granite family transfer at the observed +3.5 pp needs about 4× the family requests (about 500). That means a new family-disjoint sealed set, because ACL-1 is spent.
- **Seeds.** Seeds 44+ for both families, to bound seed variance of the hard-negative call-recall effects.
- **M5.** GRPO from M4 (registered optional, dropped in D-107).

## Session D: Tier 3 (needs API approval)

Unchanged from D-106:
- corrected GEPA;
- JTPRO-style joint optimization;
- a Granite-specific prompt optimizer;
- NO_CALL prevalence sweeps on the existing ACL-1 outputs (CPU; descriptive only, the holdout is spent);
- ablations.

## Out of scope throughout

- Paper 2 and Paper 3;
- N9;
- reuse of confirm2 / confirm3 / ACL-1 eval for confirmation or tuning;
- human annotation, unless the owner reverses D-105.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — next-phase plan

**Decision:** D-106. **Date:** 2026-12-28. **Recommendation:** CONDITIONAL GO for **further Tier 1 execution** ([ACL4_research_decision.md](ACL4_research_decision.md)).

## Session A: Tier 1 execution (GPU; about 3–4 GPU-h primary, about 6 with seeds)

**Preconditions (owner):**
- gpu-node-2 rebooted and healthy, or another GPU explicitly authorized;
- the Hugging Face token refreshed, or anonymous download used.

| Step | Work | Gate / stop rule |
|---|---|---|
| A0 | node gate: `nvidia-smi`, no Xid in this boot, 60 s burn < 85 °C, disk > 50 GB; copy the code and the frozen ACL-1 inputs; verify sha256 against `results/ACL1_freeze.json` | any failure stops the session's GPU work |
| A1 | Granite M0: vLLM serve; `pt_eval.py` joint + forced on `acl1/eval.jsonl`; joint on `acl1/dev.jsonl` | the invalid-output rate is reported, not tuned |
| A2 | Granite M3 / M4 SFT (seed 42), final step 250; memory fallback 1 × 16 only on OOM | > 85 °C sustained or any Xid: stop |
| A3 | Granite M3 / M4 inference (joint + forced) | — |
| A4 | Qwen M0 / M3 / M4 on ACL-1 (train + inference) | — |
| A5 | Granite M2 (transferred P3) inference | — |
| A6 | seed 43 for M3 / M4 (both families), if time allows; M5 optional | — |
| A7 | `acl2_analyze.py` once, on the complete arms; report the P1–P6 classes and the GO / CONDITIONAL GO / NO-GO outcome as registered | no reanalysis with a changed specification except as a labelled amendment |

## Session B: writing (no compute; can run in parallel with A)

1. **SDT reframing.** Propensity = criterion; discrimination = sensitivity. Cite the 2026 LLM-SDT and call-propensity work (ACL-0 annex).
2. **Address the contrary literature.** JTPRO, PA-Tool and Trace-Free+ (input-side gains); ToolRL and Tool-N1 (RL > SFT). Scope the claims.
3. **Port to the official ACL LaTeX template** (it needs a TeX installation or Overleaf, owner's choice). Write an 8-page main text, a Limitations section and double-column appendices.
4. **Integrate the ACL-3 corrections:**
   - the UTRB-v1 family-track leakage;
   - the strict-subset transfer results (exploratory);
   - the hard-negative two-axis observation (exploratory).
5. **Fill in the Responsible NLP checklist:** total compute including non-final runs; per-split sizes; AI-assistant disclosure.

## Session C: Tier 2, after A (CPU mapping + about 1–3 GPU-h)

1. **BFCL single-turn** (simple / multiple / irrelevance / live). Map items to one-of-K or NO_CALL; exclude parallel / multi-call items by a registered rule; score names only.
2. **When2Call (test split)** for CALL vs NO_CALL. Our training uses When2Call *train* NO_CALL rows, so run a request-level overlap audit first.
3. **MetaTool / ToolE** for awareness plus similar-choice selection.
4. **Contamination audit with `acl3_leakage.py`,** extended to each benchmark. Preregister before inference.

## Session D: Tier 3 (needs API approval for strong reflectors)

1. corrected-template GEPA, 2 seeds, a stronger reflector, matched budget;
2. JTPRO-style joint instruction + description optimization;
3. a model-specific optimizer for Granite;
4. NO_CALL prevalence shift (π ∈ {0.1 … 0.9}) on ACL-1 outputs (CPU);
5. ablations (K, density, LoRA rank, data size) and ≥ 3 seeds for the headline SFT arms.

## Out of scope throughout

- Paper 2 and Paper 3;
- N9 (paused);
- any reuse of confirm2 / confirm3 for new methods;
- human annotation, unless the owner reverses D-105.
