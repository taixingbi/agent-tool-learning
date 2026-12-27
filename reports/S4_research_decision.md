# S4 — Research decision

**Decision:** D-101, 2026-12-27.

**Registered outcome: NO-GO** for model-specific agent-side prompt optimization of Qwen2.5-7B.

**Why:**
- The gated iterative optimizer (Q3) accepted no edit in 3 rounds × 3 candidates, so Q3 = P0.
- No S4 prompt beats P0, its calibrated threshold (P0-Cal) or the generic rewrite (Q-Control) on UTRB-v1.
- The prompts' NO_CALL gains are reproduced by thresholding P0's own exact call score at the same call rate.

## 1. Evidence

| Question | Answer |
|---|---|
| What limits the 7B? (S4-A, O2m) | **Abstention.** 515 of 720 errors (72 %) are unnecessary calls; NO_CALL accuracy is 37.5 %. Correct tool is 83 % and forced choice 87.5 %. |
| Can the 7B optimize its own prompt from O2m errors? (S4-C) | **No accepted edit.** All 9 Q3 candidates failed the V2g gate. Rules against over-calling raised NO_CALL 4.7–7.7 pp but cost 2.4–3.6 pp missed calls and 1.4–1.9 pp correct tool. The best net gain was +0.63 pp, within noise. The one-shot rewrites (Q1, Q2) mostly targeted tool precision; Q1 even discourages NO_CALL. |
| Primary C1, Q3 − P0 | **+0.04 [0.00, 0.11]**, Holm 1.00. Q3 is P0's text, so this is the screen's run-to-run noise floor. |
| Critical C2, Q3 − P0-Cal | **−0.21 [−0.56, +0.14]** |
| Critical C3, Q3 − Q-Control | **+0.39 [−0.53, +1.27]** |
| One-shot arms vs P0 | Q1 +0.18 [−0.88, +1.20]; Q2 +0.53 [−0.32, +1.37]; Q-Control −0.35; P3-Transfer +0.92. None has a CI excluding 0; all Holm ≥ 0.64. |
| Decision quality or propensity? | **Propensity.** AUROC of the exact score is 0.665–0.686 for every arm (Δ ≤ +0.013). At a matched call rate, arm − P0 ranges from −0.56 to +0.88, every CI includes 0. P0-Cal's τ sits near greedy (+0.25 [−0.11, +0.60]): the score itself separates the classes poorly. |
| Regressions | Every NO_CALL gain comes with tool-item losses, largest on unseen tools (Q1 −3.45 pp), high-density catalogues and ambiguous requests. Fixed / broken counts are near parity. |
| Cost | Q1, Q2 and Q-Control are within ±13 system tokens of P0, so serving cost is equal. Optimization and screening took about 112k requests over about 5 h on the shared 7B, with 0 foreign-traffic interference and no paid calls. |
| Place in S1–S4 and post-training | **Prompt-side levers:** 26 prompt or description variants across S1–S4; none improves joint with a CI excluding 0; S2's 10 are significantly harmful. **Model scale:** 1.5B → 7B adds +11.9 pp. **Post-training:** hard-negative SFT / GRPO on the 1.5B add +21–22 pp and lead the 7B by +9.9 pp [6.9, 12.8]. The gap is NO_CALL (20.7 % vs 65–73 %), not tool choice (forced 79.7 % vs 81.7–82.9 %). |

## 2. What follows

**What is established:**
1. **The S2/S3 finding holds with a model-specific optimizer, a corrected propensity measure and a calibrated baseline.**
   - Static agent-side prompting does not improve routing on this 7B.
   - The prompts' only effect, fewer unnecessary calls, is a shift of the call threshold. P0's own score with a threshold does the same at no token cost.
2. **The 7B's failure is not miscalibration of a good score.**
   - Its call / no-call separation is weak (AUROC ≈ 0.67).
   - A prompt that only moves the threshold cannot fix that.
   - Post-training on hard negatives raises NO_CALL accuracy to 65–73 % on the 1.5B, where no prompt or threshold came close.
3. **Self-optimization by the 7B failed qualitatively.**
   - Shown an error report dominated by unnecessary calls, its whole-prompt rewrites addressed tool precision.
   - Its single-rule edits were generic sentences ("only select a tool if it clearly matches") that act as a threshold.

**What is not established:**
- **Optimizer strength:** a stronger optimizer (a frontier model) or a larger search (GEPA-scale) was not tried; both were outside the approved budget and scope.
  - The evidence argues against expecting much. A threshold-equivalent edit cannot beat P0-Cal, and P0-Cal itself gains only +0.25 pp.
- **Other models:** no other model family or size was tested.

## 3. Recommendation

**1. Stop agent-side static prompt optimization (S1–S4 line).**
- Proposed: no frontier optimizer, no GEPA run, no further 7B prompt rounds.

**2. Complete Paper 1 as a controlled study:** *Static agent-side prompt optimization versus model post-training for tool routing.* It now has:
- **S1:** tool descriptions, null.
- **S2:** agent prompts at 1.5B, harmful; a propensity shift.
- **S3:** transfer to the 7B, harmless but null.
- **S4:** 7B-specific self-optimization, no accepted edit and null on screening. Gains are equivalent to a threshold; discrimination is weak.
- **Post-training,** on identical items, as the comparison.
- **Next step, if approved:** writing, using the S1–S4 unified table (`S4_unified_comparison.md`).

**3. Paper 2** (continual agent-side skill learning and failure recovery): **keep the direction; experiments stay paused.**
- S4 adds a design requirement: every skill-update gate needs a matched-call-rate or calibrated-threshold baseline, and a protected-metric gate on missed calls and correct tool.
- A model-generated edit passed the joint part of the gate only within noise.

**4. Paper 3** (continual model learning): it stays prospective. S4 strengthens its motivation: the abstention failure is fixed by training, not by inputs.

## 4. Unchanged

**Benchmark sets and earlier results:**
- UTRB-v1 unchanged (hash-verified).
- confirm2 kept as historical evidence.
- **confirm3 sealed**, not read.
- All previous dataset, checkpoint and prediction hashes preserved.

**Data hygiene:**
- O2m feedback and V2g gating were disjoint from each other and from UTRB-v1.
- No UTRB-v1 errors were used as feedback.

**Not done in S4:**
- no tool-description change;
- no training;
- no Bedrock, Kimi or other paid call;
- no confirm3 evaluation;
- no Paper 2 experiment;
- N9 not reopened;
- the shared 7B was not restarted or flushed.

**Awaiting explicit approval:** any expansion of scope, including new prompt optimization, frontier models, training, confirm3 and Paper 2.

## 5. Limitations

**Benchmark and models:**
- **UTRB-v1 is development-era and previously inspected;** these are screening estimates.
- **One 7B checkpoint;** the post-training rows are 1.5B. No 7B post-training row exists.

**Optimization procedure:**
- **The optimizer was the 7B itself at temperature 0.7,** with one seed per candidate. A different optimizer could write different rules.
- **The V2g gate is weak** (paired SE ≈ 0.7 pp vs a +0.5 pp threshold), as disclosed in the preregistration. Here it rejected everything, on the protected metrics.
- **Rounds 2–3 re-drew from the same state,** because round 1 accepted nothing. In effect this is 9 independent single-rule draws, not an iterative trajectory.

**Arm construction:**
- **Q-Control repeats the protocol sentence** (a generation flaw the registered checks did not catch). It was frozen as generated, so C3 and C8 include that duplication.
- **P0-Cal turns every invalid output into a forced tool call,** which contributes +0.70 pp of its invalid difference.

**Reused rows and analysis:**
- **Run-to-run nondeterminism:** 1 greedy prediction, 1 forced choice and tiny exact-score differences (max 0.20 nats) between two identical-prompt runs.
- **`s4_unified.py` was written after the freeze.** It is descriptive only; no registered quantity changed. Kimi is historical: joint only, no paired CI.
- **Subgroups are descriptive** and uncorrected.

## Report index

| Report | Contents |
|---|---|
| [S4_model_specific_preregistration.md](S4_model_specific_preregistration.md) | design, arms, gate, contrasts, MME, outcome mapping (frozen before any candidate) |
| [S4_7B_failure_analysis.md](S4_7B_failure_analysis.md) | S4-A: 7B error profile on O2m vs 1.5B |
| [S4_prompt_optimization_history.md](S4_prompt_optimization_history.md) | S4-C: every candidate, gate result, validation |
| [S4_validation_and_regression_results.md](S4_validation_and_regression_results.md) | S4-D: UTRB-v1 arms, contrasts C1–C8, outcome, regressions |
| [S4_call_propensity_analysis.md](S4_call_propensity_analysis.md) | exact score, AUROC, P0-Cal, matched call rate |
| [S4_efficiency_analysis.md](S4_efficiency_analysis.md) | tokens, latency, workload, shared-service impact |
| [S4_unified_comparison.md](S4_unified_comparison.md) | S1–S4 × post-training × Kimi on identical items |
