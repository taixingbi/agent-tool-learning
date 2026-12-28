# Paper 1 ACL extension — ACL-1: dataset and contamination audit

**Decision:** D-106. **Date:** 2026-12-28. **Status:** built, audited and frozen **before any model was trained or evaluated on it**.

**Code:**
- `paper1-post-training/acl/acl1_build.py`: split and holdout (deterministic; re-executes itself with `PYTHONHASHSEED=0`).
- `acl1_make_inputs.py`: tokenized inputs.
- `acl3_leakage.py`: independent leakage audit.
- `acl1_quality.py`: F1-method heuristics.

**Records:**
- `data/manifests/derived/pt_acl1.json` and `pt_acl1_inputs.json`;
- `results/ACL3_leakage_audit.json` and `results/ACL1_quality.json`;
- the freeze in `results/ACL1_freeze.json`.

**Data:** `data/processed/pt/acl1/` is gitignored (third-party text). Its sha256 values are in the manifests.

## 1. Status of the earlier evaluation sets (verified from the repository)

| Set | Status | Use in this phase |
|---|---|---|
| confirm3 | **spent**: evaluated once on 10 arms (E1, D-104), then reanalysed post hoc (F2, D-105); it informed manuscript claims | not used for any new method or confirmation |
| confirm2 | **spent**: evaluated once (D-095) | not used |
| UTRB-v1 (N2 eval) | development-era, inspected many times | post hoc reanalysis only (ACL-3), labelled exploratory |
| Paper 2 reserved requests and the Paper 2 tool-hash group | reserved | never used, not even as distractors |

## 2. Tool partition (6,444 registry tools)

| Set | Definition | Tools |
|---|---|---:|
| **H**: held-out families | 10 of the 40 bge-m3 k-means families (k = 40, seed 85001, the N2 clustering): the 4 N2 held-out families (9, 20, 23, 29) + 6 drawn at random (seed 106001) from families with 40–200 seen tools (1, 5, 14, 17, 21, 33); extended to every registry entry sharing a normalized name | 1,784 |
| **B**: family buffer | any other tool with cosine ≥ 0.80, name-token Jaccard ≥ 0.5 or an identical description to some H tool; name-extended | 1,275 |
| **U**: unseen tools | the never-trained Paper 1 "unseen" hash group + a random 12 % of the remaining seen-group names (182 names), outside H and B | 692 |
| **BU**: alias buffer | any other tool with cosine ≥ 0.88, name-token Jaccard ≥ 0.5 or an identical description to some U tool; name-extended | 521 |
| **T**: trainable | seen hash group minus H, B, U, BU | 1,241 |
| Paper 2 group | excluded everywhere | 931 |

**Families vs tools.**
- **Unseen family:** the whole semantic neighbourhood (family + buffer) is absent from every training input.
- **Unseen tool:** the tool and its aliases are absent, but its family is trained.

**What is held out.** H, B, U and BU appear in **no** training input: no gold, no distractor, no dev candidate. Only T tools appear in training and dev. 437 distinct T tools are training golds; 1,086 distinct names appear in training candidate lists.

**Cost of strictness.** The trainable tool set is narrower than N2's: 1,241 trainable tools against about 3,500 seen non-held tools in N2. This makes the unseen-family test conservative; a narrower training distribution should transfer less, not more.

## 3. Requests

**Sources:**
- pool rows from the four public sources used throughout Paper 1:
  - xlam-60k (CC BY 4.0);
  - xlam-irrelevance (CC BY 4.0);
  - When2Call train (CC BY 4.0);
  - Glaive v2 (Apache-2.0);
- never a Paper 2 reserved pid and never the Paper 2 request region.

**Prior files checked:** 61 earlier project data files (every evaluation-like and training file under `data/processed/pt` and `data/processed/paper1`). They hold 19,995 pids in evaluation-like files and 13,708 pids that appear only in training files.

**Training requests:**
- from the training region;
- pid never in an evaluation-like file;
- earlier *training-only* use allowed, since it concerns earlier checkpoints that are not compared here;
- template-skeleton disjoint from each other.

**Held-out requests (eval and dev):**
- pid never in an evaluation-like file;
- skeleton-disjoint from every evaluation-like file;
- **fresh requests first**, i.e. in no earlier project file at all. 567 of 576 eval requests and 160 of 160 dev requests are fresh. The 9 others were seen only in training by earlier PT-era checkpoints, never evaluated.

**Request-level disjointness (every one a rejection):**
- pid;
- exact normalized text;
- template skeleton;
- trigram Jaccard ≥ 0.5;
- TF-IDF ≥ 0.80.

The checks run between eval, dev and training. TF-IDF is applied in **both** directions; the builder iterates until the reverse check is clean, which excluded 2 training requests. Further rejections:
- 135 held-out candidates were near-duplicates of an already held request;
- 5 were near-duplicates of a training request;
- 12,039 training candidates were rejected for overlap or template.

## 4. Sets

| File | Items | Requests | Composition | K | Flagged (0.80 ≤ cos < 0.88 distractor) |
|---|---:|---:|---|---|---:|
| `train_std` (arm M3) | 4,000 | 4,000 | 2,280 tool (seen) / 1,720 NO_CALL (dataset irrelevance) | 5:783, 10:1,263, 20:1,020, 50:568, 100:366 | 4 |
| `train_hn` (arm M4) | 4,000 | the same | the same labels and K; hard mix (40 % semantic, 20 % lexical, rest random) | same | 118 |
| `grpo_pool_hn` (arm M5) | 1,200 | 1,200 (disjoint) | 684 tool / 516 NO_CALL | mixed | 42 |
| `dev` | 480 | 160 | 80 seen-tool + 80 NO_CALL; K = 5, 20, 100; candidates from T only | — | 6 |
| **`eval` (sealed)** | **2,880** | **576** | **150 seen tool / 150 unseen tool / 126 unseen family / 150 NO_CALL**; the same request at K = 5, 10, 20, 50, 100 | — | 310 |

**Independent units:**

| Track | Requests | Distinct gold tools | Families |
|---|---:|---:|---|
| seen tool | 150 | 117 | many |
| unseen tool | 150 | 109 | families are trained |
| unseen family | 126 | 103 | **10 held-out families**: 15, 12, 15, 15, 7, 15, 15, 15, 15, 2 requests (families 1, 5, 9, 14, 17, 20, 21, 23, 29, 33) |
| NO_CALL | 150 | — | sources: When2Call 87, xlam-irrelevance 53, Glaive 10 |

- At most 2 requests per gold tool.
- **The family level is the weakest unit:** 10 families, and two of them (17 and 33) have fewer than 10 requests. Family-level statements are registered on the 8 families with at least 10 requests (ACL-1 preregistration).

**Source caveat.** Every tool request is from xlam-60k (APIGen; RapidAPI-derived tools). External validity beyond this source needs Tier 2.

## 5. Leakage audit (independent re-check, `acl3_leakage.py`)

Each check compares an evaluation gold with every tool shown in any training input or dev candidate list.

| Check | Seen tool | Unseen tool | Unseen family |
|---|---:|---:|---:|
| normalized name in training | 150 (by design) | **0** | **0** |
| alias: cosine ≥ 0.88 to a training tool | 150 | **0** | **0** |
| near: cosine ≥ 0.80 | 150 | 38 | **0** |
| identical description | 150 | **0** | **0** |
| name-token Jaccard ≥ 0.5 (related endpoints) | 150 | **0** | **0** |
| shared API / service mention (heuristic) | 66 | 15 | 6 |
| max cosine to any training tool (median / 99th pct / max) | 1.0 | 0.76 / 0.88 / 0.88 | 0.69 / 0.78 / 0.795 |
| requests with any overlap with training or dev | 0 of 576 | | |
| held-out golds in any training or dev candidate list | 0 | | |

**Registered gates: all pass.** The gates are:
- unseen tracks: no name, alias, description or name-token hit;
- the family track: no tool within 0.80;
- 0 request overlap in both directions;
- 0 held-out golds in training or dev.

**Residual risks:**
1. **Provider mentions.** 6 family golds and 15 unseen golds name the same API or service as a training tool. The regex heuristic also catches generic strings such as "RapidAPI service". These are kept and registered as a secondary *provider-disjoint* subset.
2. **Unseen-tool similarity is by design.** 38 unseen-tool golds have a training tool between 0.80 and 0.88, which is expected when the tool's own family is trained. This is what separates "unseen tool" from "unseen family".
3. **The transferred prompt.** P3 (M2's frozen system prompt) contains no tool name. The only substring hit is the generic word "results".
4. **Foundation-model exposure is unknown.**
   - xlam-60k, When2Call and Glaive are public.
   - Qwen2.5, Granite 3.1 and any other base model may have seen them in pre-training or instruction tuning. Granite's documented function-calling training is a specific risk.
   - **"Unseen" means excluded from this study's training inputs, not unseen by the foundation model.** The comparison is within one base model (M3 − M0), so exposure common to both arms cancels; exposure interacting with SFT does not.

## 6. Label quality (automated, F1 method; flags only, never relabelling)

`results/ACL1_quality.json`:
- **Structural:** all checks pass on 2,880 items, among them:
  - single gold in candidates;
  - unique tool IDs and names;
  - label, text and gold constant across K;
  - no empty description;
  - no distractor sharing the gold's name.
- **Nesting:** candidate sets are **not** nested across K, the same construction as UTRB-v1 / confirm2 (erratum E-01).
- **NO_CALL plausibility:**
  - the median maximum request–candidate bge-m3 cosine is **0.64** (UTRB-v1 0.62, confirm2 0.51, confirm3 0.45);
  - 223 of 750 NO_CALL items have a candidate at cosine ≥ 0.70;
  - 483 of 750 have a candidate whose name tokens all occur in the request. These are lexical (BM25) distractors and possible ambiguity.
  - NO_CALL labels are the datasets' own irrelevance labels; no gold-removed rows are used.
- **Tool items where the gold is not the embedding top-1 at every K:** seen 20/150, unseen 30/150, family 30/126. These are possibly ambiguous, or simply hard.
- **No human validation:** declined by the owner (D-105). These are rule-derived labels.

## 7. Model audit

| Model | Role | Licence / access | Template / interface | Memory and throughput (estimate) |
|---|---|---|---|---|
| **IBM Granite 3.1 2B Instruct** @ `bbc2aed5` | **primary non-Qwen family** (selected under D-078 before any evaluation; independent IBM lineage) | Apache-2.0, ungated (anonymous download works) | own chat template (`<\|start_of_role\|>…<\|end_of_text\|>`); R_name prompt renders deterministically and ends on the assistant role; completion `<name><\|end_of_text\|>`; LoRA modules q/k/v/o/gate/up/down as Qwen; vLLM `GraniteForCausalLM` supports LoRA | 2.5 B parameters; 49 k vocabulary (Qwen 151 k, so smaller logits). Inputs: 3.25 M tokens per arm, max 3,078. Expected under 24 GB at per-device 2 × 8 with gradient checkpointing (fallback 1 × 16). About 8–10 s/step, so 250 steps ≈ 35–45 min per arm. |
| Qwen2.5-1.5B-Instruct @ `989aa79` | the original family, retrained on ACL-1 for the matched comparison | Apache-2.0 | as Paper 1 | N3 measured 5.7 s/step and peaked at 23 GB at seq 3,072; ACL-1 max 2,654 tokens |
| Llama 3.2 3B Instruct | preferred by the brief | **not accessible**: gated, and this account's Hugging Face token is invalid (401); no ungated mirror used (as D-078) | — | — |
| Phi-4-mini-instruct (3.8B) | backup family | MIT, ungated | native `<\|tool\|>` format; the R_name prompt would be rendered as text | about 1.5× Granite compute; QLoRA may be needed at K = 100 |
| SmolLM3-3B | rejected as a "different family" | Apache-2.0 | — | its post-training used Qwen3-generated data (model card / blog) |

**CPU code-path check.** A Granite SFT dry run on CPU (2 steps, fp32, `sft_train.py --cpu-dry-run`) was attempted in this session. Its outcome is recorded in [ACL2_cross_model_generalization.md](ACL2_cross_model_generalization.md).
