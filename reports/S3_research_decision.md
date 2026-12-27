# S3 — Research decision

**Decision:** D-100, 2026-12-27.

**Registered outcome: B.** The 1.5B-optimized agent-side prompts give the 7B no meaningful benefit, and they hurt the 7B significantly less than they hurt 1.5B base.

## 1. Evidence

| Question | Answer |
|---|---|
| Do the S2 prompts improve Qwen2.5-7B? | **No.** Primary P4 − P0 = **+0.21 pp [−0.81, +1.16]**, so +3 pp is excluded. The other arms range from −0.56 to +0.88, all non-significant after Holm. |
| Is the S2 harm specific to 1.5B? | **Largely yes.** Interaction (P4 − P0)₇B − (P4 − P0)₁.₅B base = **+2.89 pp [+1.06, +4.68]**, Holm 0.018. Every arm's interaction is positive. |
| Is the NO_CALL gain a better decision or only less calling? | **Mainly less calling.** NO_CALL +4.8 pp, call rate −2.4 pp. P0 re-thresholded to P4's call rate scores the same (P4 − matched P0 +0.21 [−0.74, +1.16]). Call-score AUROC rises slightly (+0.017 [+0.006, +0.027]) with no operational gain. |
| Does tool discrimination improve? | **No.** Forced choice is −0.62 pp on 7B (−5.99 on 1.5B). The remaining losses fall on ambiguous items (−3.4 pp) and high-density items (−2.9 pp). |
| Does organization matter? | **No.** Modular − flat = −0.46 [−1.02, +0.11]. |
| Production cost | About +25 % prompt tokens. Latency and throughput are unchanged under prefix caching. |
| Prompts vs capability vs post-training | Prompts move accuracy −2.7 to +0.9 pp. The 7B checkpoint adds +12.0 pp. 1.5B SFT adds +13.6 pp (level with the 7B). 1.5B hard-negative SFT / GRPO adds +21–22 pp. |

## 2. What follows

**What is established:**
- **The S2 failure is mostly model-dependent.** The S2 negative result does **not** generalize as "agent-side instructions harm routers": on the 7B checkpoint the same instructions are harmless.
- **The S2 optimization result still stands, and now holds at 7B as well.** These instructions do not improve routing at either size, and their apparent NO_CALL benefit is reproducible with a call threshold.

**Robustness is not effectiveness.** The 7B is more *robust* to the prompts. Nothing shows that agent-side optimization is *effective* on it.

**What is not established:**
- **No 7B-specific optimization was tested.** The prompts were optimized (in practice, not edited) on 1.5B and only transferred.
- **Why a 7B-specific pilot is not justified now:**
  1. Neither base model accepted a single gated module edit, at 1.5B (S2) or here.
  2. On 7B a call threshold reproduces the prompts' only effect at no token cost.
  3. The tool-discrimination errors the prompts would need to fix are the ones that capability and post-training fix.
- **What it would take:** such a pilot would need to beat both a re-thresholded P0 and the generic rewrite. S3 gives no sign that it would.

**Capability caveat:** two checkpoints are compared. No causal size claim is made.

## 3. Recommendation

**1. Stop the static prompt-optimization line here.**
- **Proposed:** no frontier-model comparison and no 7B-specific optimization pilot.
- **Why:** Outcome B satisfies the registered condition for "further experiments only if justified", and the evidence above says they are not.
- **What reopening would take:** if the user wants the remaining open question closed, the cheapest version is a one-round, gated, 7B-specific module-edit pilot. It would run on the shared service with V2g gating and the matched-call-rate control registered as the comparator. It is **not** recommended and not started.

**2. Complete Paper 1 as a controlled empirical study**, *Static agent-side prompt optimization versus model post-training for tool routing*. It now has:
- **S1:** a negative result for tool descriptions.
- **S2:** a negative result for agent instructions at 1.5B, a propensity shift.
- **S3:** model-dependent harm, but no benefit at 7B; the prompts are equivalent to a threshold.
- **Post-training evidence:** SFT, hard-negative SFT and GRPO, all with identical items.

**3. Paper 2** (continual agent skill learning and failure recovery): **keep the direction and keep the experiments paused.**
- **Why the direction stays:** S1–S3 concern *static* optimization of one routing decision. They do not test continual adaptation, failure detection or diagnosis, recovery (retry, parameter correction, rerouting, checkpoints), execution feedback, or regression prevention and rollback. Those remain Paper 2's approved scope.
- **What S3 adds for Paper 2's design:**
  - instruction changes need a model-specific validation gate;
  - a 1.5B base router is fragile to instruction changes;
  - a call-threshold baseline must be part of any gate.

**4. Paper 3** (continual model learning): it stays prospective. The prompts' ceiling relative to post-training is consistent with its motivation.

## 4. Unchanged

**Benchmark sets and earlier results:**
- UTRB-v1 unchanged.
- confirm2 kept as historical evidence.
- **confirm3 sealed**, not evaluated.
- All previous dataset, checkpoint and prediction hashes preserved.

**Not done in S3:**
- no tool-description change;
- no training;
- no Bedrock or other paid call;
- no new prompt optimization;
- no Paper 2 experiment;
- N9 still paused.

**Awaiting explicit approval:** new prompt optimization, frontier-model evaluation, training, confirm3 evaluation and Paper 2 experiments.

## 5. Limitations

**Benchmark and models:**
- **UTRB-v1 is development-era** and was inspected in earlier phases. These are screening results, not confirmation.
- **One 7B checkpoint and two 1.5B variants.** No size-causal claim; there is no other family or model size.
- **Transferred prompts only.** The S2 loop accepted no edit, so P4 = P1. No 7B-optimized prompt exists.

**Controls and measurement:**
- **P2 is an imperfect length control:** wording and one mild sentence differ. There is no length-only ablation.
- **AUROC on 7B is partly a P(call)-only ranking:** P(NO_CALL) is outside the top-20 log-probs on 34–41 % of rows.
- **Interaction CIs are wide:** about ±1.8 pp. Non-significant secondary interactions (I2, I3 after Holm) are not read as equivalence.
- **Latency was measured with a warm prefix cache on shared hardware** at concurrency 1 and 8. Cold-cache cost was not measured.
- **Subgroups are descriptive** and not multiplicity-corrected.

**Reused rows and history:**
- **The 1.5B cells come from the S2 window server,** with a different engine instance and LoRA serving. Both noise floors are below 0.5 pp.
- **GRPO checkpoints and Kimi have only P0 predictions,** with no prompt cells. Kimi is historical: joint only, no forced choice, no log-probs.
- **`s3_unified.py` and the latency send-order correction were added after the freeze.** They are descriptive only, and no registered quantity changed.

## Report index

| Report | Contents |
|---|---|
| [S3_model_capability_preregistration.md](S3_model_capability_preregistration.md) | design, contrasts, MME, tolerances, stopping rules (frozen) |
| [S3_cross_model_prompt_transfer.md](S3_cross_model_prompt_transfer.md) | identical-item table, relative improvement, interactions, outcome |
| [S3_prompt_failure_mechanism_analysis.md](S3_prompt_failure_mechanism_analysis.md) | H1–H5 |
| [S3_unified_comparison.md](S3_unified_comparison.md) | prompts × models × post-training checkpoints × Kimi (historical) |
| [S3_efficiency_analysis.md](S3_efficiency_analysis.md) | tokens, latency, throughput, invalid outputs, noise, shared-service impact |
