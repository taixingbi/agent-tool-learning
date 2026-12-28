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
