# Paper 1 ACL extension — ACL-1: preregistration (cross-family and family-disjoint post-training)

**Decision:** D-106.

**Registered:** 2026-12-28, before any model was trained or evaluated on ACL-1 data. The freeze record (`results/ACL1_freeze.json`) hashes:
- this file;
- the data and its manifests;
- the tokenized inputs;
- the configs;
- the analysis code;
- the transferred prompt.

**Committed and pushed before execution.** Any later change is an amendment: dated, justified and appended at the end of this file, without editing the text above it.

**Execution status at registration:** not started.
- **Reason:** the only authorized GPU node (gpu-node-2) has a fault: Xid 79 "GPU has fallen off the bus" since 2026-12-25, recovery action "node reboot required".
- **When it runs:** this plan executes in the first session after the node passes the health gate in §8.

## 1. Hypotheses

**Primary hypotheses (confirmatory on the sealed ACL-1 eval).** Granite 3.1 2B is the new family; Qwen2.5-1.5B is retrained.

| ID | Statement | Contrast |
|---|---|---|
| H1 | SFT improves routing in a non-Qwen family. | P1: Granite M3 − M0, joint accuracy, all 2,880 items |
| H2 | The improvement includes tool discrimination. | P2: Granite M3 − M0, forced choice, all tool items |
| H3 | The improvement is not reproduced by calibrating the call threshold of the unchanged model. | P3: Granite M3 − M1, joint accuracy, all items |
| H4 | The discrimination gain transfers to tool families that are absent from training. | P4: Granite M3 − M0, forced choice, unseen-family track |
| H5 | The same transfer holds for Qwen under the family-disjoint protocol. | P5: Qwen M3 − M0, forced choice, unseen-family track |
| H6 | Hard negatives add discrimination beyond standard SFT. | P6: Granite M4 − M3, forced choice, all tool items |

**Secondary contrasts** (reported with 95 % CIs, without multiplicity control):
- every pair in `SECONDARY_PAIRS` of `acl2_analyze.py`, on joint, correct-tool and forced choice, overall and by track, for both families;
- matched-call-rate joint accuracy: M0 re-thresholded to M3's / M4's call rate, and the reverse;
- call-score AUROC;
- the transfer gap: gain on unseen − gain on seen;
- family-level sign consistency;
- M2 vs M0, the transferred-prompt effect, interpreted as **transfer**, never as an optimized prompt baseline;
- M5 (optional GRPO) vs M3 / M4;
- the provider-disjoint and flag-free subsets.

## 2. Arms

| Arm | Granite 3.1 2B Instruct @ `bbc2aed5` | Qwen2.5-1.5B-Instruct @ `989aa79` | Inference |
|---|---|---|---|
| M0 | original instruct model, R_name prompt | same | joint + forced on eval; joint on dev |
| M1 | M0 with a call threshold on S1 = log p(call) − log p(NO_CALL), fitted on M0's **dev** rows (the UTRB/N7 `fit_tau` rule); a call keeps M0's tool if M0 called, else M0's forced choice | same | derived (no new inference) |
| M2 | M0 with the frozen agent prompt P3 (`skills/prompts/P3.txt`, sha256 `9042d64a…`, written for and selected on Qwen-1.5B in S2) as the system message. **Transferred, not optimized for this model.** | **not run** (P3 was developed on this model; its Qwen results exist) | joint + forced on eval |
| M3 | LoRA SFT on `train_std` (random distractors), config `acl1_sft_granite.yaml`, final step 250 | `acl1_sft_qwen.yaml` | joint + forced on eval; joint on dev |
| M4 | LoRA SFT on `train_hn` (hard negatives; the same requests, labels and K), same config | same | as M3 |
| M5 (optional) | GRPO from M4 with the N4 label-anchoring configuration on `grpo_pool_hn`, 25 steps | not run | joint + forced on eval |

**Fixed choices:**
- **Seeds:** M3 and M4 use seed 42; seed 43 is run for M3 and M4 of both families if the window allows. **The primary analysis uses seed 42**; seed 43 is reported as a reproducibility check.
- **No checkpoint selection:** the final step is used, so dev is used **only** to fit M1's threshold.
- **No hyperparameter tuning:** the configs are N3's frozen configuration, with max length 3,328 for both models.
- **Memory fallback:** if Granite runs out of memory at step 1, use per-device 1 × accumulation 16 (the same effective batch). This is not a tuning choice.

**Evaluation protocol:**
- `pt_eval.py`: greedy, R_name prompt rendered with each model's own chat template (`routing.conditions.render`);
- joint mode with first-token `p_call` / `p_nc`;
- forced choice via vLLM structured choice over candidate names (the same protocol as UTRB-v1 / confirm3);
- identical items for every arm.

## 3. Data (frozen)

From the [dataset audit](ACL1_dataset_and_contamination_audit.md):

| Split | Contents |
|---|---|
| training | 4,000 requests (`train_std` / `train_hn`) |
| GRPO pool | 1,200 |
| dev | 160 requests, seen + NO_CALL only |
| sealed eval | 576 requests × 5 K = 2,880 items: 150 seen tool / 150 unseen tool / 126 unseen family (10 families) / 150 NO_CALL |

**Seal.** The eval file is read only by `pt_eval.py` and by `acl2_analyze.py`. No eval output may be inspected before the arms are complete and the analysis is run once.

## 4. Metrics

All metrics are as implemented in `paper1-post-training/acl/acl2_analyze.py` (hashed in the freeze):
- joint routing accuracy;
- CALL/NO_CALL decision accuracy;
- balanced accuracy;
- correct-tool accuracy;
- forced-choice accuracy;
- call precision;
- tool-call precision;
- call recall;
- false tool-call rate;
- missed-call rate;
- invalid-output rate;
- call propensity;
- call-score AUROC (S1);
- matched-call-rate joint accuracy;
- the M1 calibrated-threshold baseline.

**Counting and exclusion rules:**
- Invalid outputs count as wrong.
- No item is excluded from the primary analysis.
- Flagged-ambiguous items are included.

## 5. Statistics

- **Unit of resampling:** the request. The five K-instances of a request are never treated as independent.
- **Primary inference:** a paired request-clustered bootstrap, 10,000 resamples, seed 106201, with two-sided bootstrap p-values.
- **Family clustering:** a second bootstrap resamples tool families (NO_CALL requests as singleton clusters) and is reported for every contrast. For the unseen-family track it has only 10 clusters, so it is descriptive.
- **Multiplicity:** Holm over P1–P6 (familywise α = 0.05).
- **Reporting:** effect sizes with 95 % CIs. A non-significant result is **not** evidence of equivalence.
- **Minimum meaningful effect:** **+3 pp** (unchanged from Paper 1). It applies to P1, P2, P4, P5 and P6. For P3 the registered question is only whether M3 beats M1 (lower bound > 0); the size is reported.

**Evidence classes** for each primary contrast:

| Class | Condition |
|---|---|
| supported | Holm p < 0.05 and point estimate ≥ +3 pp |
| supported, below the minimum meaningful effect | Holm p < 0.05, point estimate < +3 pp |
| not supported | 95 % CI upper bound < +3 pp |
| inconclusive | otherwise |

**Family-level consistency** (secondary): among the 8 held-out families with ≥ 10 requests, the number with a positive M3 − M0 forced-choice difference. It is *consistent* if ≥ 6 of 8.

**Power** (approximation, not a simulation). It scales the paired CI half-widths observed on UTRB-v1 by √n:

| Contrast | Expected 95 % CI half-width | 80 %-power MDE (≈ 1.43 × half-width) | Reference effect (Qwen, UTRB-v1, post hoc) |
|---|---|---|---|
| P2 (426 tool requests) | about ±2.5 pp | about 3.6 pp | +19 / +12 / +16 pp (seen / unseen / family) |
| P4, P5 (126 family requests) | about ±4.6 pp | about 6.6 pp | +16 pp |
| P6 (hard negatives − standard) | about ±1.5–2 pp | about 2.5 pp | +5.2 (seen), +1–3 (unseen); **underpowered for effects near +3 pp** |
| P1, P3 | about ±2 pp | about 3 pp | — |

## 6. Decision criteria for the research question

| Outcome | Condition | Meaning |
|---|---|---|
| **GO** (cross-family generalization supported) | P1, P2 and P3 *supported*, and P4 *supported* | B and C replicate in a second family and transfer to held-out families. The manuscript may claim cross-family and unseen-family generality *within this data source*. |
| **CONDITIONAL GO** | P2 *supported* and either P3 or P4 not supported | Discrimination gains replicate, but transfer or the threshold control is weaker. The claim is narrowed accordingly. |
| **NO-GO** | P2 not *supported* | SFT's discrimination gain does not replicate in Granite. Paper 1's B/C claims stay Qwen-specific and must be stated as such. |

**Reading H6:**
- **P6 supported:** hard negatives are a discrimination intervention.
- **P6 not supported with M4 lowering the call rate:** hard negatives act mainly on propensity, which is what the post hoc UTRB-v1 analysis suggests.

## 7. Stopping criteria

**Per session:**
- **Stop the affected job if:**
  - the GPU is not healthy (§8);
  - temperature stays above 85 °C (the repository threshold);
  - any NVRM Xid error is logged during the run;
  - out-of-memory persists after the registered fallback;
  - disk free space falls below 50 GB.
- **No retry with a changed configuration.** A run that fails for an infrastructure reason may be repeated once, unchanged.

**Order of work:** Granite M0 → Granite M3 → Granite M4 → Qwen M0 → Qwen M3 → Qwen M4 → Granite M2 → seed 43 → M5 (optional).

**If the window ends early:** the analysis runs on completed arms only. Contrasts with a missing arm are reported as "not run", never imputed.

## 8. Infrastructure gate (before any GPU job)

1. **Node health.** On gpu-node-2:
   - `nvidia-smi` lists the RTX 3090 with no "Unknown Error";
   - no Xid in `journalctl -k -b 0`;
   - a 60 s matrix-multiply burn completes below 85 °C.
2. **No vLLM restore.** The brief forbids restoring vLLM on gpu-node-2 after training. Any vLLM used for evaluation is started for the job and stopped after it.
3. **No contact with gpu-node-1.**
4. **Code and plans are copied to the node.** It has no git checkout. Hashes are checked against the freeze on arrival.

## 9. What this plan cannot show

- **Pre-training exposure.** Neither base model's exposure to xlam / When2Call / Glaive can be ruled out. "Unseen" means unseen in this study's training inputs.
- **Data source.** All tool requests come from one source (xlam-60k). External benchmarks are Tier 2.
- **Prompt optimization.** M2 is a transferred prompt. A model-specific optimizer for Granite is Tier 3, so no "prompt optimization fails on Granite" claim may be made from M2.
- **Label validation.** Labels are rule-derived, with no human validation (owner's decision).

## Amendments

(none)
