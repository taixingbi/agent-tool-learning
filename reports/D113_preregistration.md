# D-113 preregistration: does a candidate-list shortcut cause hidden missed calls?

Frozen on 2026-12-30, before any D-113 training or inference. It is committed together with the data hashes, code and window plan. No output of any model on the new holdout exists at commit time.

**Already known at freeze time:** the dataset audit (H1, H2) uses no model output and was computed before this freeze (`results/D113_shortcut_audit.json`). Results for S0–S2 on *earlier* sets are known from D-107 to D-112. The predictions below were formed with that knowledge.

## 1. Question

In the original hard-negative training data, near-miss lists occur only on CALL items. Does this association cause the model to miss calls when distractors are unrelated? Does removing the association, with everything else held fixed, reduce those misses without unacceptable side effects?

## 2. Arms

| ID | Training data | Seeds | Role |
|---|---|---|---|
| S0 | none (base model) | – | reference |
| S1 | D-107 standard SFT | 42, 43 | reference, existing checkpoints |
| S2 | D-107 hard-negative SFT | 42, 43 | reference, existing checkpoints |
| **S3** | matched set, list type **independent** of the label | 42, 43 | intervention |
| **S4** | same matched set, near-miss lists **only on CALL** | 42, 43 | control for S3 |
| S5 | same matched set, **no** near-miss lists | 42, 43 | ablation: removes the cue without adding near-misses to NO_CALL |

- **Models:** Qwen2.5-1.5B-Instruct (all arms) and Granite 3.1 2B Instruct (S0–S4, seed 42).
- **Why S4 is needed:** S2's NO_CALL requests differ from the new set, which adds unavailable-tool and intrinsic items. S3 against S2 is therefore confounded with the rebuild. S3 against S4 is the causal contrast.
- **Why S5 is needed:** a published result suggests that near-misses in refusals can themselves cause missed calls. S5 separates "cue removed" from "near-misses added to NO_CALL".
- **Recipe:** the frozen D-107 configs. LoRA r16 / α32, lr 1e-4 cosine, bf16, completion-only loss, 250 steps at batch 16 (one epoch). The final adapter is the arm. There is no checkpoint selection and no tuning.

## 3. Training data (`d113_train_build.py`)

- **Shared by S3, S4 and S5:** 4,000 requests, their order, labels, K, NO_CALL kind and the gold tool's position.
- **Labels:** 2,280 CALL. 1,720 NO_CALL, of which 684 unavailable-tool (the gold is removed), 800 dataset-irrelevant and 236 intrinsic (no tool needed).
- **List types:** near-miss (NM: 40 % semantic neighbours, 20 % lexical matches, rest random) and random (LR: 20 % lexical, rest random). Lexical matching is the same in both, so only the semantic slots differ.
- **Counts:** S3 and S4 each contain exactly 2,280 NM and 1,720 LR lists. In S4, NM means CALL. In S3, the NM share is 57 % in every label × kind × K cell.

| | S3 | S4 | S5 |
|---|---:|---:|---:|
| NM lists on CALL / NO_CALL | 1,300 / 980 | 2,280 / 0 | 0 / 0 |
| Qwen training tokens | 2,886,633 | 2,897,334 | 2,925,053 |
| flagged ambiguous (cosine 0.80–0.88 to an anchor) | 193 | 131 | 64 |

**Residual differences that remain:**
1. Which tools fill the lists differs, by design.
2. S3's NO_CALL lists contain near-misses, so S3 also changes how hard NO_CALL items are. S5 addresses this.
3. S3 has slightly more flagged items, and possibly more wrong NO_CALL labels.
4. The list alone still predicts the label a little in S3 (AUROC 60.3, against 97.8 in S4), because a real gold tool is not exchangeable with a stand-in.

## 4. Evaluation population: ACL-9 (`d113_acl9_build.py`), sealed

- **Construction:** the ACL-7 / ACL-8 list rules, unchanged. The holdout is *not* built with the new training recipe.
- **Matched pairs:** each CALL request and its gold-removed twin appear at K = 5 and 20, each with a random and a near-miss list. Within a pair the request, label, K, prompt format and gold position are identical (508 of 508 pairs). Earlier sets did not fix the gold position.
- **Exposure rule** (as in D-109 to D-111): requests with bge-m3 cosine ≥ 0.90 to any training request of a compared checkpoint, or to any earlier evaluation request, are excluded before inference. This removes 42 of 412.

| Primary population | Requests | Items |
|---|---:|---:|
| **Core:** CALL + unavailable-tool twin (108 seen, 20 unseen-tool, 126 unseen-family) | 254 | 2,032 (50 % NO_CALL) |
| Irrelevant NO_CALL | 37 | 148 |
| Intrinsic NO_CALL | 79 | 316 |
| **Total** | **370** | **2,496** |

- **Exact text overlap:** 265 of the 412 requests appear in training files of discontinued checkpoints that are not compared here. None appears in a training file of S1–S5 or in an earlier evaluation file. The holdout is new for every compared model, but most requests are not new to the project.
- **Shortfalls (not back-filled):** 13 unseen-tool, 34 unseen-family, 21 irrelevant requests.
- **Calibration:** ACL-8 cal (development data).
- **Descriptive only:** ACL-7 and API-Bank (spent) for the new arms.

## 5. Hypotheses, tests and thresholds

Contrasts are S3 − S4 on the core population, seed 42.

| | Quantity | Success | Test |
|---|---|---|---|
| H3 | **call-flip rate** on CALL pairs (the model calls on one list and not on the other) | relative reduction ≥ 30 % | Holm p < 0.05 |
| H4 | **missed-call rate** | reduction ≥ 5 points | Holm p < 0.05 |
| H5a | false-call rate on unavailable-tool items | upper 95 % bound < +3 points | noninferiority bound |
| H5b | forced-choice accuracy | lower 95 % bound > −2 points | noninferiority bound |
| H6 | hidden regression against S0 (joint ≥ −1 point, one class down ≥ 5 points with the interval below 0) | absent in S3, present in S4 | descriptive rule |

- **Holm family:** H3 and H4 in both model families (four tests).
- **H1, H2 (data only):** list-only AUROC in S2's data above 50, and lower in S3's than in S4's.
- **Nonsignificance is never read as noninferiority.** If an interval crosses the margin, the result is "inconclusive".
- **Why these values:** they are the brief's proposals, kept because the design can resolve them. On spent ACL-8 rows (190 requests) the interval half-width was 3.6 points for missed calls, 2.6 for false calls and 1.4 for forced choice. With 254 requests we expect about 3.1, 2.3 and 1.3. H5a can therefore pass only if the true increase is below about 0.7 points. A failure of H5a may reflect limited power.
- **Manipulation check:** S4 must reproduce the shortcut behaviour. On CALL pairs, "called only on the near-miss list" minus "called only on the random list" must be ≥ 10 points with its interval above 0. If this fails, S4 is not a valid control and the decision is INCONCLUSIVE.

## 6. Statistics

- Paired bootstrap over requests: all lists, K values and labels of a request move together. 10,000 resamples, seed 113201.
- Seeds and families are reported separately and never pooled. Seed 43 is a replication: both effects must have the same sign with intervals excluding 0.

## 7. Secondary analyses (no Holm)

- S3 against S1, S2, S5 and S0. S5 against S4 and S1.
- **Propensity or discrimination:** AUROC, forced choice, and joint accuracy at (a) the development threshold, (b) a development-calibrated 50 % call rate, (c) S4 set to S3's call rate, with one threshold and with one per list type. If S3's gain disappears under (c), it is reported as a criterion change.
- Transitions within pairs in both directions, for CALL and NO_CALL. Changes in the call score and in forced choice.
- Random and near-miss lists, seen and unseen tools and families, K, and unflagged items only.
- False calls on irrelevant and intrinsic items.
- **Simulated** NO_CALL shares from 10 % to 90 %, with crossover points.
- **E3 (exploratory):** ACL-8 cal lists with the request replaced by "Please help me with this." This is out of distribution. It shows whether the call score tracks list type, not how the model reasons.

## 8. Label quality

- Every distractor passes the D-107 validity rules against the gold (or the removed gold, or the nearest tool).
- **Frozen rule for ambiguous items:** all contrasts are repeated without items flagged as ambiguous. The primary result uses all items.
- A blinded packet of 100 stratified items is prepared for author review. A blinded AI reading may be reported, labelled as such. **No human validation is claimed.**

## 9. Decision rule

- **GO:** H3, H4, H5a and H5b hold in Qwen (seed 42) and Granite, Qwen seed 43 replicates H3 and H4, and S3 shows no hidden regression.
- **CONDITIONAL GO:** H3 or H4 holds in Qwen, but any other condition fails.
- **NO-GO:** neither H3 nor H4 holds in Qwen.
- **INCONCLUSIVE:** the manipulation check fails, or training or data failures leave no matched pair.

A causal claim is limited to "changing the list–label association in the training data changed this behaviour, for these models and this recipe". It never extends to the model's internal mechanism.

## 10. Operations

- One window (`d113_w1`) on gpu-node-1. gpu-node-2 is not contacted. No GRPO.
- Idle preflight, watchdog, thermal / Xid / disk guard and automatic restoration, as in D-111.
- A 5-step pilot checks the pipeline. It is not an arm.
- **Order:** Qwen S4, S3 (seed 42); S4, S3 (seed 43); S5 (42, 43); Qwen evaluation; Granite S4, S3; Granite evaluation. If time runs short, S5 is skipped first, then Granite. No result decides what is trained next.
- A run that does not reach step 250 is excluded, not compared.
- **Stop:** the window must close by 23:00 ET. The session ends by 23:49 ET.
- The analysis runs once, on frozen code. Changes are recorded as amendments.
