# Paper 1 ACL extension — ACL-2: cross-model generalization

**Decision:** D-107. **Date:** 2026-12-28/29 (ET).

**Status:** **executed.** The registered Tier 1 arms ran on gpu-node-1 in one maintenance window and were evaluated once on the sealed ACL-1 holdout. The registered analysis was run once.
- **Preregistration:** [ACL1_preregistration.md](ACL1_preregistration.md), frozen in `results/ACL1_freeze.json`.
- **Amendment A1:** [ACL1_preregistration_amendments.md](ACL1_preregistration_amendments.md), committed before execution. It changes infrastructure and execution mechanics only.
- **Node correction:** the D-106 text below says gpu-node-2 was the authorized node. The owner has since stated that assignment was reversed in error: gpu-node-1 is this project's node, and gpu-node-2 belongs to another project. Nothing was run on, or sent to, gpu-node-2 in D-107.

**Numbers:** every number below comes from `results/ACL2_analysis.json` (registered) or `results/ACL4_secondary.json` (exploratory). Both are rendered in `results/ACL4_tables.md`.

**Units and CIs:**
- **Independent unit:** the request. There are 576 eval requests; each is evaluated at K ∈ {5, 10, 20, 50, 100}, giving 2,880 items.
- **CIs:** 95 %, from a paired request-clustered bootstrap (10,000 resamples).

## 1. What was run

| Arm | Granite 3.1 2B Instruct (`bbc2aed5`) | Qwen2.5-1.5B-Instruct (`989aa79`) |
|---|---|---|
| M0 base, R_name prompt | ✓ dev + eval (joint + forced) | ✓ |
| M1 dev-calibrated call threshold on M0 (derived, no inference) | ✓ (τ = 2.07) | ✓ (τ = 7.39) |
| M2 transferred P3 prompt (not optimized for Granite) | ✓ eval | not registered |
| M3 standard LoRA SFT (`train_std`), seed 42, step 250 | ✓ | ✓ |
| M4 hard-negative LoRA SFT (`train_hn`), seed 42, step 250 | ✓ | ✓ |
| M3 / M4 seed 43 (reproducibility) | see §6 | see §6 |
| M5 GRPO (optional) | dropped for time (A1) | — |

**Common protocol:**
- Every arm used the identical 2,880 eval items and the same R_name task instruction, rendered with each model's own chat template.
- Only the chat formatting differs between families; the task text is identical.
- Before the sealed eval, for both models, the eval-time prompt equalled the frozen tokenized training prefix on 240 of 240 dev validation rows.
- The first-token call scorer captured a median 99.7–99.9 % of first-token probability mass on dev for all six served models. Exact call-score extraction therefore works for Granite as well.

## 2. Primary (registered) results

Holm correction is over P1–P6. A family-cluster bootstrap is reported for every contrast.

| ID | Contrast | Diff (pp) [95 % CI] | Family-cluster CI | Holm p | Class |
|---|---|---|---|---|---|
| P1 | Granite M3 − M0, joint, all items | **+5.2** [+3.3, +7.2] | [+2.5, +7.4] | < 0.001 | supported |
| P2 | Granite M3 − M0, forced choice, tool items | **+6.5** [+4.5, +8.4] | [+4.2, +8.7] | < 0.001 | supported |
| P3 | Granite M3 − M1, joint, all items | **+6.2** [+3.7, +8.6] | [+1.7, +9.4] | < 0.001 | supported |
| P4 | Granite M3 − M0, forced, unseen families | +3.5 [−0.0, +7.1] | [+0.8, +6.0] (10 clusters) | 0.063 | **inconclusive** |
| P5 | Qwen M3 − M0, forced, unseen families | **+10.8** [+7.3, +14.4] | [+7.9, +13.5] (10 clusters) | < 0.001 | supported |
| P6 | Granite M4 − M3, forced, tool items | +2.9 [+1.5, +4.4] | [+1.4, +4.3] | < 0.001 | supported, **below the +3 pp minimum meaningful effect** |

"< 0.001" means no bootstrap resample crossed zero. With 10,000 resamples, the bootstrap p-value is 0.

**Registered decision rule (§6 of the preregistration):**
- GO requires P1, P2, P3 and P4 all *supported*. P4 is *inconclusive*, so **GO is not reached**.
- P2 is supported and P4 is not, so the registered outcome is **CONDITIONAL GO**. Discrimination gains replicate in a second family, but transfer to held-out families is not established for Granite. The claim narrows accordingly.

## 3. Qwen versus Granite

Levels are percentages over all 2,880 items. Forced choice is over the 2,130 tool items.

| Arm | Joint | Forced | Correct-tool | False-call | Missed-call | Call propensity | Call AUROC | Invalid |
|---|---|---|---|---|---|---|---|---|
| Granite M0 | 57.3 | 76.2 | 72.2 | 81.9 | 6.5 | 87.6 | 0.564 | 3.6 |
| Granite M3 | 62.5 | 82.7 | 80.2 | 86.7 | 7.1 | 90.8 | 0.543 | 0.7 |
| Granite M4 | 71.0 | 85.6 | 82.8 | 61.6 | 4.5 | 86.0 | 0.810 | 0.9 |
| Qwen M0 | 51.0 | 68.9 | 66.6 | 90.1 | 3.8 | 92.4 | 0.510 | 3.1 |
| Qwen M3 | 62.1 | 82.1 | 80.0 | 87.9 | 5.0 | 92.8 | 0.554 | 0.6 |
| Qwen M4 | 70.6 | 83.4 | 78.8 | 52.4 | 7.7 | 81.6 | 0.827 | 0.4 |

**Observations:**
1. **The SFT discrimination gain replicates in Granite, at about half the Qwen size.** Forced choice, M3 − M0, tool items:
   - Granite +6.5 [+4.5, +8.4];
   - Qwen +13.2 [+11.2, +15.3].

   Granite's base model starts higher (forced 76.2 vs 68.9), and the two SFT models end at nearly the same level (82.7 vs 82.1).
2. **Standard SFT does not teach abstention in either family.**
   - False-call rate: Granite 81.9 → 86.7, Qwen 90.1 → 87.9.
   - Call-score AUROC stays near chance (0.51–0.56).

   Its joint gain comes from choosing the right tool, not from deciding better when to call.
3. **Hard-negative SFT changes both axes in both families:**
   - false calls fall by 25 pp (Granite) and 36 pp (Qwen) relative to M3;
   - call-score AUROC rises to 0.81–0.83;
   - forced choice rises a little further, by +2.9 (Granite) and +1.4 (Qwen).
4. **Gains grow with the candidate count K** (exploratory, `ACL4_tables.md`, by-K section). Forced-choice M3 − M0:
   - Granite: 0.0 pp at K = 5, +11.5 pp at K = 100;
   - Qwen: +5.9 at K = 5, +23.7 at K = 100.

## 4. Seen tools, unseen tools and unseen families

These are secondary contrasts, so no multiplicity control is applied. The registered primaries are P4 and P5.

Forced choice, M3 − M0:

| Track (requests) | Granite | Qwen |
|---|---|---|
| seen tools (150) | +8.4 [+5.2, +11.7] | +12.8 [+9.3, +16.4] |
| unseen tools (150) | +7.1 [+3.3, +10.7] | +15.6 [+12.1, +19.2] |
| unseen families (126) | +3.5 [−0.0, +7.1] (P4) | +10.8 [+7.3, +14.4] (P5) |

**Transfer gap** (unseen − seen, point estimates):

| Comparison | Granite | Qwen |
|---|---|---|
| unseen tools − seen | −1.3 | +2.8 |
| unseen families − seen | −4.9 | −2.0 |

**Family-level sign consistency** (registered secondary: 8 held-out families with ≥ 10 requests; consistency threshold ≥ 6 of 8):
- Granite M3 − M0: 7 of 8 positive;
- Qwen M3 − M0: 8 of 8;
- M4 − M0: 8 of 8 in both families.

Details are in [ACL3_unseen_tool_generalization.md](ACL3_unseen_tool_generalization.md) and [ACL3_unseen_family_generalization.md](ACL3_unseen_family_generalization.md).

## 5. Input-side baselines (H5)

**M1, the dev-calibrated threshold:**
- M1 is *worse* than M0 in both families: joint −1.0 [−2.3, +0.3] for Granite and −9.5 [−12.7, −6.2] for Qwen.
- **Mechanism.** Dev is 50 % NO_CALL by item (seen tools + NO_CALL only), while eval is 26 %. A threshold that maximizes dev joint accuracy over-abstains on eval. Qwen M1's missed-call rate rises from 3.8 to 40.8 %.
- **Consequence for P3.** P3 (M3 beats M1) is therefore a weak test. The stronger statements come from two other measurements:
  - P1, M3 beats M0 itself;
  - the matched-call-rate comparison, which re-thresholds M0 on its own score to the arm's call rate. It uses the eval set, so it is descriptive.

**Matched call rate** (joint accuracy, %):

| | Granite | Qwen |
|---|---|---|
| M0 at M3's call rate | 57.8 | 50.8 |
| M3 | 62.5 | 62.1 |
| M0 at M4's call rate | 57.1 | 47.7 |
| M4 | 71.0 | 70.6 |

No re-thresholding of the base model reproduces either SFT arm.

**M2, the transferred P3 prompt, Granite only:**
- joint −2.5 [−4.1, −0.8];
- forced −2.2 [−3.4, −0.9] relative to M0;
- it lowers the call rate (87.6 → 76.5) at the cost of correct tools.

P3 was written for and selected on Qwen-1.5B. This is a **transfer** result. It is not evidence that prompt optimization fails on Granite; a Granite-specific optimizer is Tier 3.

## 6. Seed 43 (reproducibility)

**What this is:** the registered analysis code rerun with the seed-43 adapters in place of seed 42; M0 and M1 are unchanged (`results/ACL4_secondary_seed43_registered.json`). This is a **reproducibility check, not the registered result**: the registered primary analysis is seed 42, and its classes stand as reported.

| ID | Seed 42 (registered) | Seed 43 (reproducibility) |
|---|---|---|
| P1 Granite M3 − M0 joint | +5.2 [+3.3, +7.2] supported | +5.8 [+3.9, +7.7] supported |
| P2 Granite M3 − M0 forced | +6.5 [+4.5, +8.4] supported | +7.1 [+5.1, +9.0] supported |
| P3 Granite M3 − M1 joint | +6.2 [+3.7, +8.6] supported | +6.8 [+4.3, +9.2] supported |
| P4 Granite M3 − M0 forced, families | +3.5 [−0.0, +7.1] **inconclusive** | +5.9 [+2.4, +9.7] supported |
| P5 Qwen M3 − M0 forced, families | +10.8 [+7.3, +14.4] supported | +9.8 [+6.5, +13.3] supported |
| P6 Granite M4 − M3 forced | +2.9 [+1.5, +4.4] below +3 pp | +1.7 [+0.3, +3.2] below +3 pp |

**Seed-to-seed paired differences** (seed 43 − seed 42, same arm):
- **Tool discrimination is stable:** forced choice changes by −0.8 to +0.6 pp.
- **Family transfer:** Granite M3 changes by +2.4 [+0.0, +4.9] on held-out families.
- **Missed-call rates move by 1–2.5 pp:**
  - Granite M3 −1.6, M4 +0.9;
  - Qwen M3 +2.5, M4 −2.3.

**Reading:**
- The SFT discrimination gains (P1, P2, P3, P5) reproduce across seeds.
- P4 is positive in both seeds and passes at seed 43. Its seed-42 class remains *inconclusive*. Together, the two seeds indicate a real but small Granite family-transfer effect: +3.5 / +5.9, against Qwen's +10.8 / +9.8.
- **The hard-negative missed-call trade-off does not reproduce.** At seed 43, M4 − M3 missed calls on held-out families are −1.4 [−4.6, +1.9] for Qwen (seed 42: +5.1) and +0.6 [−2.1, +3.7] for Granite (seed 42: −5.2). The seed-42 Qwen cost is within seed variation.
- Hard negatives' NO_CALL gain reproduces: +27.2 and +22.1 pp NO_CALL accuracy at seed 43, with AUROC 0.81 and 0.80.

## 7. What this does and does not show

**Shown:**
- In two model families (Qwen2.5-1.5B and Granite 3.1 2B), LoRA SFT on this data source improves forced-choice tool discrimination on seen tools and on tools excluded from training;
- the improvement is not reproduced by re-thresholding the unchanged model;
- hard-negative SFT additionally creates a usable call / no-call signal.

**Not shown:**
- transfer to whole held-out tool families for Granite (P4 inconclusive; the point estimate is +3.5 pp and 7 of 8 families are positive, but the 95 % CI touches 0);
- generality beyond two families, beyond one data source (xlam-60k) or beyond these sizes (1.5–2.5 B);
- any comparison with an optimized prompt baseline for Granite.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — ACL-2: cross-model generalization

**Decision:** D-106. **Date:** 2026-12-28.

**Status:** **not executed: blocked by a hardware fault on the only authorized GPU node.** The experiment is fully preregistered, its data and code are frozen, and its training path is verified on CPU. No reduced-budget pilot was run, for the reasons in §3.

## 1. The infrastructure finding

All checks on gpu-node-2 (the experimental RTX 3090 node named in the brief) were read-only.

| Check (2026-12-28, 17:28 and 17:57 ET) | Result |
|---|---|
| `nvidia-smi` | "No devices were found"; "Unable to determine the device handle for GPU0 0000:01:00.0: Unknown Error" |
| kernel log, current boot | **Xid 79 "GPU has fallen off the bus"** at 2026-12-25 10:14:04 ET, then Xid 154 "GPU recovery action changed … (Node Reboot Required)" |
| error stream since | about 57,000 `nvidia-modeset: Error while waiting for GPU progress` messages (every 5 s, still continuing) |
| PCI | the device is still enumerated (GA102, 10de:2204) |
| an `nvidia-bug-report.log.gz` in the home directory | dated 2026-12-25 11:06 ET, i.e. someone already investigated |
| node uptime | 3 days 9 h, i.e. not rebooted since the fault |
| sudo | requires a password, so the session cannot reboot or reset the GPU |

**Decision:** the GPU work stops here, and safe independent work continues.
- **Rebooting the node is not attempted.** It is outside this session's authority, needs root, and Xid 79 often has a power, thermal or PCIe cause that a reboot may not fix.
- **gpu-node-1 is not used** (the brief excludes it).
- **Cloud GPUs and paid APIs** are not authorized.

**Owner action needed:**
1. Reboot gpu-node-2.
2. Check `nvidia-smi` and the kernel log for a recurrence.
3. Consider checking the PSU, riser and slot if Xid 79 recurs under load.

## 2. What was prepared and verified instead

| Item | Status |
|---|---|
| Model selection | Granite 3.1 2B Instruct @ `bbc2aed5` (Apache-2.0; IBM lineage; chosen in D-078 before any evaluation). Llama 3.2 3B is inaccessible: gated, and the Hugging Face token is expired. SmolLM3 is rejected because of its Qwen3-generated post-training data. Phi-4-mini (MIT) is the backup. |
| Data | family-disjoint training sets (`train_std` / `train_hn`, 4,000 requests each), GRPO pool, dev, sealed eval: all frozen ([ACL-1 audit](ACL1_dataset_and_contamination_audit.md)) |
| Tokenized inputs | Qwen and Granite, each with its own chat template; Granite 3.25 M tokens per arm, max 3,078 |
| Configs | `acl1_sft_granite.yaml`, `acl1_sft_qwen.yaml` (N3 settings, max length 3,328) |
| Analysis code | `acl2_analyze.py` (all brief metrics, P1–P6 with Holm, M1 derived from dev), tested on synthetic predictions |
| **Granite SFT code path** | **verified on CPU** (details below) |

**The CPU check** (`results/ACL2_granite_cpu_dryrun.json`):
- **Run:** `sft_train.py --cpu-dry-run`, 2 optimizer steps, fp32, with the GPU lock file's training versions (torch 2.10.0, transformers 4.57.6, peft 0.17.1), on the frozen `sft_hn.granite` inputs.
- **Model:** 2.56 B parameters; 28.2 M trainable (LoRA r16 on q/k/v/o/gate/up/down, 1.10 %).
- **Training:** mean train loss 0.073, dev validation loss 0.949.
- **Adapter save / reload:** identical logits (maximum difference 0.0, argmax agreement 1.0).
- **Merged vs unmerged:** maximum logit difference 6.8 × 10⁻⁴, argmax agreement 1.0.

**What the dry run does not cover:**
- it is a code check only; no evaluation item was scored;
- GPU memory and bf16 behaviour;
- vLLM serving of the Granite model;
- the forced-choice protocol.

These are gates in the execution session (preregistration §8).

## 3. Why no reduced-budget pilot

**The brief allows "a properly preregistered reduced-budget pilot" if the budget cannot support a full replication.** The binding constraint here is not budget but the **absence of any authorized GPU**. The options:

| Option | Assessment |
|---|---|
| CPU training of Granite at the registered budget | about 98 s per 4-example step on this workstation; 250 steps × 16 examples ≈ 27 h per arm in fp32, plus CPU inference on 5,490 items per arm. Infeasible in 8 h. |
| A CPU pilot with a tiny training budget (e.g. 20 steps) | would test a different intervention, a barely trained adapter, so it could not answer the registered question; it would also consume the sealed holdout on an uninformative run. **Rejected.** |
| CPU inference of Granite M0 only (no training) | about 5,000 forward passes with 0.3–3 k-token prompts on CPU: many hours, with no M3 to compare against. Spending sealed-holdout evaluations on M0 alone gives no contrast. **Rejected.** |
| Apple-GPU (MPS) training | it is a GPU, so the brief's "only gpu-node-2" constraint applies; numerics also differ from the registered bf16/CUDA stack. **Not used.** |

**The sealed ACL-1 holdout therefore remains unread.**

## 4. Results

**None.** Every Granite contrast (P1–P4, P6) and the Qwen family-disjoint contrast (P5) are **not run**.
- **Exploratory Qwen evidence:** [ACL3_unseen_tool_generalization.md](ACL3_unseen_tool_generalization.md), [ACL3_unseen_family_generalization.md](ACL3_unseen_family_generalization.md), [ACL2_call_propensity_analysis.md](ACL2_call_propensity_analysis.md).
- **Existing post-training evidence:** [ACL2_post_training_results.md](ACL2_post_training_results.md).

## 5. Execution checklist for the next session

1. **Node gate** (preregistration §8):
   - `nvidia-smi` healthy;
   - no Xid in the current boot;
   - a 60 s burn below 85 °C;
   - more than 50 GB of free disk.
2. **Copy the code and frozen inputs** to the node; it has no git checkout. Verify the sha256 values against `results/ACL1_freeze.json`.
3. **Download Granite** with `HF_HUB_DISABLE_IMPLICIT_TOKEN=1`, or after refreshing the token.
4. **Run jobs in the registered order:** Granite M0 → M3 → M4 → Qwen M0 → M3 → M4 → Granite M2 → seed 43 → M5 (optional). Use `pt_eval.py` joint + forced on `acl1/eval.jsonl`, and joint on `acl1/dev.jsonl` for M0.
5. **Run `acl2_analyze.py` once** on the completed arms. Write the results and the GO / CONDITIONAL GO / NO-GO decision under the registered criteria.
6. **Do not restore vLLM on gpu-node-2.** Stop any evaluation server after use.
