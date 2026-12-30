# D-110 Phase C: full fine-tuning vs LoRA (exploratory)

**Status: exploratory.**
- **Design limits:** one seed (42) and a full-FT learning rate fixed a priori (1e-5), not tuned on development data.
- **Claims:** no confirmatory claim (preregistration §5).

**Records:**
- `results/D110_phasec.json`;
- the supplementary freeze `results/D110_phasec_freeze.json` (committed before window `d110_w2`);
- training summaries in `results/pt_runs/d110_w2/` (gitignored).

## 1. Feasibility gate and setup

**Memory estimate.** Qwen2.5-1.5B-Instruct full fine-tuning with AdamW (fp32 master weights, fp32 moments, fp32 logits over a 152k vocabulary) does not fit 24 GB.

**Chosen setup:**
- fp32 master weights with bf16 autocast;
- Adafactor (factored second moments);
- gradient checkpointing;
- per-device batch 1 × 16 accumulation (the same effective batch of 16).

**Smoke test (3 steps):** passed.
- **Trainable parameters:** 1,543,714,304 of 1,543,714,304, verified, so this is full fine-tuning, not a partial update.
- **Memory:** peak 18.3 GB allocated, 22.4 GB reserved.

**Held equal to the LoRA arms:**
- base revision;
- frozen `train_std` / `train_hn` data;
- completion-only loss;
- 250 steps × 16 (one epoch);
- cosine schedule with warmup 0.03;
- weight decay 0, clipping 1.0, seed 42;
- evaluation sets and analysis.

**Changed** (method-specific; not tuned):
- parameter update: all parameters;
- learning rate 1e-5;
- optimizer: Adafactor;
- precision: fp32 master.

| | LoRA (D-107, frozen) | Full FT (D-110) |
|---|---|---|
| Trainable parameters | 18,464,768 (1.2 %) | 1,543,714,304 (100 %) |
| Training time (250 steps) | 24.3 min | 19.4 min |
| Peak GPU memory (allocated) | 12.3 GB | 18.5 GB |
| Final training loss, standard / hard-negative | 0.057 / 0.143 | 0.076 / 0.152 |

## 2. Results (primary populations of D-110; `paper1-tool-routing/paper/d110_materials/tables.md`, Table 7)

| Dataset | Method | SFT joint@0.5 | HN joint@0.5 | HN − SFT CALL acc. | HN − SFT matched-rate joint | HN − SFT at 10 % / 90 % NO_CALL |
|---|---|---|---|---|---|---|
| API-Bank | LoRA | 77.6 | 69.7 | −30.3 | −9.0 [−10.9, −7.1] | −25.8 / +10.1 |
| API-Bank | full FT | 79.3 | 69.8 | −25.4 | −7.3 [−9.3, −5.3] | −22.3 / +3.2 |
| ACL-7 | LoRA | 82.1 | 74.2 | −24.8 | −10.6 [−12.6, −8.6] | −21.4 / +5.7 |
| ACL-7 | full FT | 81.3 | 75.1 | −22.6 | −8.9 [−11.0, −6.9] | −19.3 / +6.9 |

**Full − LoRA, same arm:**

| Dataset | Arm | Differences |
|---|---|---|
| ACL-7 | both | all within ±1.7 (CIs include 0, except AUROC −1.6 for standard SFT) |
| API-Bank | standard SFT | more conservative: CALL −7.0, NO_CALL +10.5, missed calls +9.9; forced choice +3.5 |
| API-Bank | hard-negative SFT | close to LoRA (joint@0.5 +0.1) |

## 3. Answer (exploratory)

**The pattern also occurs under full fine-tuning of the same model.** On both datasets:
- hard-negative SFT increases missed calls substantially (−22.6 to −25.4 points of CALL accuracy);
- it keeps a gap at a matched call rate (−7.3 / −8.9);
- its ranking against standard SFT reverses between 10 % and 90 % NO_CALL.

**The hidden regression is therefore not specific to LoRA** for Qwen2.5-1.5B on these sets.

**Limitations:**
- one seed;
- one model;
- an untuned full-FT learning rate (a different rate could change the call criterion: full FT is already more conservative on API-Bank);
- Adafactor instead of AdamW.

**Confirming this would need** at least two seeds and a learning rate chosen on development data.
