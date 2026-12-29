# ACL-1 preregistration — amendments

**Applies to:** [ACL1_preregistration.md](ACL1_preregistration.md), frozen in `results/ACL1_freeze.json` at 2026-12-28T22:57:10Z.

**Why a separate file:** the preregistration asks for amendments to be appended to it. That file is hashed in the freeze record, and the frozen-hash test (`tests/test_acl.py`) checks it, so appending would break the freeze check. Amendments are therefore recorded here, dated, and committed before the work they govern.

## A1 — 2026-12-29 01:40 UTC (2026-12-28 20:40 ET), decision D-107, before any training or evaluation

**Recorded:** before any ACL-1 model was trained and before any ACL-1 dev or eval row was generated. `results/pt_runs/acl*` did not exist and `ckpt/acl` did not exist on any node.

**Summary:** the amendment changes infrastructure and execution mechanics only. Hypotheses, arms, data, configurations, metrics, statistics and decision rules are unchanged.

### A1.1 GPU node (owner correction)

The D-107 brief corrects the D-106 node assignment, which the owner states was reversed in error:
- gpu-node-1 belongs to this project (tool routing);
- gpu-node-2 belongs to a different project and is out of scope.

**§8 of the preregistration therefore reads as follows:**
1. **Node health on gpu-node-1:**
   - `nvidia-smi` lists the RTX 3090;
   - no NVRM Xid is logged in the current boot;
   - disk free space is at least 50 GB;
   - the shared 7B service is idle (running = waiting = 0, no client connections) before it is stopped.

   The 60 s burn test is replaced by the live guard below. Training load is itself the burn.
2. **Shared service:** the owner authorizes one maintenance window that stops the shared Qwen2.5-7B vLLM service on gpu-node-1. After the window, the service is restored with its recorded original launch line (`scripts/gpu/vllm_original_launch.sh`) and verified:
   - HTTP 200;
   - `/v1/models` = Qwen/Qwen2.5-7B-Instruct with max_model_len 4096;
   - test inference "2+2" = 4;
   - GPU memory.

   Restoration has priority over every optional arm.
3. **No contact with gpu-node-2.**
4. **Code transfer:** code, inputs and plans are copied to the node and their sha256 is checked against the freeze on arrival (unchanged).

**Stop rules (§7) are enforced by `scripts/acl_run.sh`,** which polls the node every 30 s. It stops our running job if any of these occurs:
- the temperature is above 85 °C on 4 consecutive samples;
- any new NVRM Xid appears;
- disk free space falls below 50 GB;
- nvidia-smi fails.

The node trap then restores the service.

### A1.2 Execution mechanics (no change to what is estimated)

1. **One consolidated window,** to minimize downtime of the shared service. Within it, each family's adapters are trained before that family's model is served, because M0, M2 and the LoRA arms are served from one vLLM instance.
   - **Order:** Granite M3, M4 → Granite M0, M3, M4 and M2 inference → Qwen M3, M4 → Qwen M0, M3, M4 inference → seed 43.
   - **Effect:** every arm is still produced by the frozen configuration. Order affects only which arms exist if the window is cut short.
2. **Seed 43** (registered as "if the window allows") runs behind two time guards:
   - Granite seed 43 starts only if at most 200 min have passed since the service stopped;
   - Qwen seed 43 starts only if at most 290 min have passed.
3. **M5 (optional GRPO) is dropped** for time, as the D-107 brief prescribes. P1–P6 do not involve M5.
4. **Dev integrity gate before the sealed eval.** For each family, the dev rows (registered: "joint on dev") are produced first. `paper1-post-training/acl/acl2_check.py` then checks completeness only:
   - one row per item;
   - no HTTP-skipped rows;
   - p_call / p_nc present.

   It computes no accuracy. A failure stops the window before the sealed eval is touched. After each sealed run, the same script checks completeness only:
   - row count;
   - ids;
   - no skips;
   - forced choice present on tool items.
5. **Registered OOM fallback,** implemented in `scripts/gpu/acl_train.sh`: if a run fails with a CUDA OOM, it is rerun once with `--batch 1` (1 × 16, the same effective batch).
6. **Validation directories:** `sft_train.py` reads `val_*.jsonl.gz` from a directory, so each model's frozen `val_dev.<model>.jsonl.gz` is copied unchanged into `inputs/val_<model>/`. The sha256 is identical to the freeze. Validation loss is logged every 62 steps for monitoring only, with no selection.
7. **Hugging Face:** no token is used. Both pinned revisions (Granite `bbc2aed5`, Qwen `989aa79`) are already in gpu-node-1's local cache, and the window runs with `HF_HUB_OFFLINE=1`.

### A1.3 Disclosures (unchanged facts, restated)

- **Fresh requests:** 567 of the 576 eval requests were never used anywhere in the project. 9 were used in earlier development-era files and are disclosed in the [dataset audit](ACL1_dataset_and_contamination_audit.md). They are kept in the primary analysis, as frozen.
- **Phase B compatibility check (dev and training data only).** For both models:
  - the eval-time prompt rendered by `pt_eval.py` equals the frozen tokenized training prefix on 240 of 240 dev validation rows;
  - no BOS token is added at inference that training lacked;
  - the M2 system prompt hash is `9042d64a…`, as frozen.
- **Granite LoRA serving** in vLLM 0.17.1 has not been exercised before on this node. If serving fails, the Granite block is skipped (window/skip_acl_g) and reported as "not run". No fallback model is substituted.
