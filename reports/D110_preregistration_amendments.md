# D-110 preregistration amendments

## A1: OLMo training wrapper and the post-training reload check (18:33 ET; before any OLMo training run)

**What happened in the registered smoke test (6 steps, not an arm):**
- **Training fit.** BF16 LoRA at batch 2 × 8 trained normally: peak 20.8 GB allocated, 22.2 GB reserved, about 17 s per step.
- **The reload check ran out of memory.** `src/training/sft_train.py` then runs a reload check that loads a **second copy** of the base model on the GPU to compare logits. For a 7B model that is 2 × 14.6 GB, and it ran out of memory after training had finished. (The trainer saves the adapter before this check.)
- **The wrapper misread it.** It treated this as a training OOM and started the 1 × 16 fallback. That rerun was stopped after 70 s, since it would fail at the same check.
- **The smoke job set the skip flag.** Its rc was masked, and the flag would have skipped OLMo training. The flag was cleared by hand before any training job started.

**Change (`scripts/gpu/d110_train.sh` only; `sft_train.py`, frozen for D-107, is unchanged):**
- **Accepting a completed run:** a run whose training completed (a `train_runtime` line) with a saved adapter is accepted when the only failure is that post-training OOM.
  - The adapter is the registered arm.
  - Its sha256 is recorded, and it is verified by loading and serving it in vLLM.
  - The in-process logit-equality reload check is **not performed for OLMo**, which is a documented deviation.
- **The memory fallback** still applies to an OOM during training.

**Unchanged:** the training data, hyperparameters, steps, seed and evaluation.

The protocol freeze is regenerated with the new wrapper hash. No D-110 row existed for the OLMo arms, and the Qwen evaluations then in progress do not depend on this script.
