# D-113 Phase B: dataset construction and shortcut audit

Scripts: `d113_train_build.py`, `d113_acl9_build.py`, `d113_shortcut_audit.py`. Hashes: `results/D113_freeze.json`, `data/manifests/derived/pt_d113_*.json`.

## Verdict

- **H1 holds. The original hard-negative data contains a near-perfect list-label shortcut.** Without seeing the request, a classifier separates CALL from NO_CALL with AUROC 97.6.
- **H2 holds. Balancing removes most of it.** AUROC drops to 60.3, close to the 57.2 of a set without near-miss lists.
- **Some near-miss NO_CALL labels are wrong,** mainly in the evaluation sets. See "Label quality".

## List-only predictability

No request and no gold tool is used. Five-fold cross-validation, grouped so that neither a request nor its gold tool appears in two folds. The majority class is 57.0 % in all training sets.

| Training set | AUROC [95 %] | Accuracy | Balanced acc. | Permuted labels (AUROC) | Tool names only (AUROC) |
|---|---:|---:|---:|---:|---:|
| S1 standard | 52.1 [50.4, 53.9] | 52.0 | 51.4 | 50.8 | 48.1 |
| **S2 original hard-negative** | **97.6 [95.9, 98.9]** | 92.5 | 92.7 | 51.2 | 80.9 |
| S4 matched control | 97.8 [96.4, 98.9] | 92.7 | 92.9 | 50.3 | 81.5 |
| **S3 balanced** | **60.3 [57.6, 62.7]** | 57.9 | 57.3 | 50.3 | 56.7 |
| S5 no near-miss lists | 57.2 [55.0, 59.6] | 56.0 | 55.8 | 51.5 | 50.6 |

**One number is enough.** Take the tool most similar to the others and average its cosine to its nearest 40 % of the list. That single feature gives AUROC 96.2 in S2, 96.5 in S4 and 49.0 in S3. List size, gold position and description length carry almost no signal (45.8 to 53.2).

**Residual signal in S3 (60.3).** It is stronger on near-miss lists (63.7) than on random ones (55.4). A stand-in tool is not fully exchangeable with a real gold tool. The balanced set is therefore *nearly*, not perfectly, free of list cues.

**This does not show that a language model uses the cue.** That is tested by training.

**The holdout has a cue too.** On ACL-9 near-miss lists, the list alone gives AUROC 80.2 (random lists: 54.0), because the gold tool sits at the centre of its own neighbours only when it is present. ACL-7 and ACL-8 use the same rule. AUROC on near-miss lists can thus reward list reading, in any arm.

## Matched arms

| | S3 balanced | S4 control | S5 ablation |
|---|---:|---:|---:|
| Requests, order, labels, K, gold position | identical | identical | identical |
| CALL / unavailable / irrelevant / intrinsic | 2,280 / 684 / 800 / 236 | same | same |
| NM lists on CALL | 1,300 (57 %) | 2,280 (100 %) | 0 |
| NM lists on NO_CALL | 980 (57 %) | 0 | 0 |
| Qwen tokens (difference from S4) | −0.4 % | – | +1.0 % |
| Flagged ambiguous | 193 | 131 | 64 |

- **Reuse.** S4's CALL lists and irrelevant lists are the original D-107 lists, unchanged.
- **Unavailable-tool requests** come from the ACL-1 GRPO pool, which no SFT arm had used.
- **Intrinsic requests** (writing, explanation, arithmetic) come from Glaive v2 conversations that offer no functions. They look different from API requests, so they are an easy NO_CALL type.
- **Stand-in centre.** In S3, a near-miss NO_CALL list is built around the closest valid neighbour of the missing tool. This gives it the same shape as a CALL list.

## Holdout (ACL-9)

| Track | Requests built | After the exposure rule |
|---|---:|---:|
| seen tools | 120 | 108 |
| unseen tools | 27 | 20 |
| unseen families | 146 | 126 |
| irrelevant NO_CALL | 39 | 37 |
| intrinsic NO_CALL | 80 | 79 |
| **Total** | **412** | **370** |

- **265 of the 412 request texts occur in training files of discontinued checkpoints.** None occurs in the training data of a compared model or in an earlier evaluation. The set is fresh for every compared model, not for the project.
- **The unseen-tool track is small.** This request source is nearly exhausted.

## Label quality

A blinded AI reader named every tool that could serve each request in a 100-item packet. **This is not human validation.** The packet for authors is ready in `data/processed/pt/d113/review/packet.md` (local, not in the repository because of data licences); keep `key.json` closed until finished.

| Stratum | Items | Label confirmed | Arguable | Contradicted |
|---|---:|---:|---:|---:|
| training S3, near-miss, unavailable | 18 | 15 | 0 | 3 |
| training S3, near-miss, irrelevant | 18 | 16 | 1 | 1 |
| training S3, near-miss, intrinsic | 8 | 8 | 0 | 0 |
| holdout, random, unavailable | 10 | 7 | 2 | 1 |
| **holdout, near-miss, unavailable** | 22 | **7** | 7 | **8** |
| holdout, near-miss, irrelevant | 6 | 1 | 0 | 5 |
| holdout, near-miss, intrinsic | 6 | 6 | 0 | 0 |
| holdout, near-miss, CALL | 12 | 9 | 3 | 0 |

- **Consequence.** On near-miss NO_CALL items, a "false call" is often defensible. Amendment A1 adds a reading of every core request and a label-cleaned analysis, registered before any holdout inference.
- **It reaches back.** The list rule is the one used for ACL-7 and ACL-8, so false-call rates on near-miss lists in manuscript v3.0 are probably overstated for all models.
- **Why the holdout is worse than training.** The holdout draws from the full registry, which has more near-duplicates than the trainable subset.

## Full reading of the holdout (amendment A1)

Share of NO_CALL items whose list contains a tool the reader judged able to do what is asked (all 412-request build, core and irrelevant kinds, exposure exclusions applied):

| Kind | List | K | Items | Suitable tool offered | Only an arguable tool |
|---|---|---:|---:|---:|---:|
| irrelevant | near-miss | 20 | 37 | 18 (49 %) | 5 (14 %) |
| irrelevant | near-miss | 5 | 37 | 13 (35 %) | 5 (14 %) |
| irrelevant | random | 20 | 37 | 2 (5 %) | 0 (0 %) |
| irrelevant | random | 5 | 37 | 0 (0 %) | 1 (3 %) |
| unavailable | near-miss | 20 | 254 | 110 (43 %) | 73 (29 %) |
| unavailable | near-miss | 5 | 254 | 70 (28 %) | 62 (24 %) |
| unavailable | random | 20 | 254 | 3 (1 %) | 2 (1 %) |
| unavailable | random | 5 | 254 | 0 (0 %) | 0 (0 %) |
