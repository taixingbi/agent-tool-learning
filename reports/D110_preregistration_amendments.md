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

## A2 (post hoc, after the first analysis run): API-Bank test item identity (about 22:12 ET)

**The defect.** The API-Bank builder formed item ids from the dataset's own `id` field, which restarts at 0 in every dialogue file. The 1,995 test items therefore carry only 40 distinct ids.
- **What was intact:** every item was evaluated, and `pt_eval` writes one row per input line, in input order.
- **What broke:** the analysis keyed items and rows by id, so the first run collapsed API-Bank to 32 items in 5 dialogues. That run's API-Bank numbers are invalid and are not reported.

**The fix:**
- **Keying:** API-Bank test items and their output rows are keyed by line position. `d110_analyze.rekey` asserts that ids and labels agree line by line for every rows file.
- **Unchanged:** the data, the model outputs, the clusters (dialogue files), the contrasts, the metrics and the thresholds.
- **Not affected:** ACL-7 (1,920 / 1,920 unique ids) and the API-Bank calibration split (800 / 800 unique).
- **Procedure:** the analysis is re-run once with the fix, and the freeze is regenerated with the new analysis-code hash.

## A3 (supersedes A2): the first API-Bank test evaluation is invalid; rebuilt items, one re-evaluation (about 22:17 ET)

**Root cause.** A2 assumed the duplicated ids affected only the analysis. They also affected the evaluation: `pt_eval` renders prompts into a dictionary keyed by item id, so every API-Bank test item whose id repeated was sent **another item's prompt and candidate list**, while being scored against its own gold.
- **The symptoms:**
  - base CALL accuracy of about 6 %;
  - 65 % invalid outputs;
  - forced-choice accuracy below chance at K = 5.
- **What is affected:** all window-1 API-Bank **test** rows, which are invalid.
- **What is not affected:**
  - API-Bank calibration (800 unique ids);
  - ACL-7 holdout and calibration (unique ids).

**What models saw.** They saw at most the 40 prompts that happened to be stored last per id. Most API-Bank test items were never shown. Nothing was tuned on the invalid outputs. The first-run API-Bank numbers are not reported anywhere as results.

**Correction:**
1. **Rebuild:** `d110_apibank_build.py` now sets uid = position in the dataset file, so all 1,995 ids are unique. The dataset's own id is kept in provenance. Candidate draws are re-sampled with the same rules, because the RNG is keyed by uid. The calibration file is byte-identical to the evaluated one (restored; sha256 `2111d127…`).
2. **Quarantine:** the invalid rows are moved to `results/pt_runs/d110/sealed/invalid_A3/`, kept as evidence and excluded from analysis.
3. **Re-evaluation:** the rebuilt API-Bank test split is evaluated **once**, in window `d110_w3`:
   - the same frozen adapters;
   - inference only;
   - the API-Bank test split only.

   The Phase C full-FT models, evaluated in window `d110_w2` after this amendment is committed, read the rebuilt file.
4. **Analysis:** the analysis code no longer re-keys (it asserts unique ids). The registered contrasts, metrics and thresholds are unchanged.

**Status.** The API-Bank test set is treated as **re-opened once because of a pipeline defect**, and this is reported in the paper materials.

**A3 addendum (file naming only).** In window `d110_w3` the base models were served as `t6_q` / `t6_g` / `t6_o`, while adapters kept their names. The analysis reads API-Bank **test** rows of the base arms from these names. Calibration rows come from window `d110_w1` (`t4_*`) and are unchanged.

**A3 execution note.** Window `d110_w3` (752 s downtime, restored and verified) re-evaluated Qwen and Granite.
- **Why OLMo was not evaluated:** the analysis-code re-freeze for the A3 addendum had been regenerated locally but not yet committed when the OLMo job started. `eval_apibank.sh` therefore refused to run, as designed.
- **What was done:** the freeze was committed, and a short window `d110_w4` serves OLMo alone to evaluate the rebuilt API-Bank test split once.
