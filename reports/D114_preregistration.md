# D-114 preregistration: Granite, second seed of the candidate-list intervention

Frozen on 2026-12-31, before any D-114 training or inference, together with the code hashes (`results/D114_freeze.json`).

## Question

D-113 found that balancing the candidate lists (S3), against a matched set that keeps the list cue (S4), reduced missed calls and call flips. Qwen had two seeds, Granite one. Does the Granite effect hold with training seed 43?

## What is new and what is reused

- **Two new trainings:** Granite 3.1 2B Instruct, S4 then S3, seed 43. Data files, configs, trainer, step count (250) and the final-adapter rule are the frozen D-113 ones, unchanged. Only the seed differs.
- **Reused:** Granite standard and hard-negative SFT with seed 43 (D-107 adapters, hashes checked in the window); base and seed-42 rows from D-113.
- **Evaluation:** the D-113 protocol: ACL-8 development data for thresholds, ACL-9 as the main set, neutral requests, then ACL-7 and API-Bank as descriptive sets.
- **Serving check:** seed-42 S4 is run again on development data and compared with its D-113 rows.

## What this can and cannot show

- **ACL-9 is spent.** Its D-113 results are known. This run tests whether the effect survives another training seed on the *same* requests. It is not a test on new data.
- Nothing is chosen from observed test results: there is no tuning, no checkpoint selection and no new threshold.
- Seeds are reported separately. They are not pooled or counted as independent requests.

## Tests and verdict (S3 − S4, seed 43, 254 core requests)

The D-113 rule for a second seed, with the D-113 thresholds:

| Quantity | Replicates if | Minimum size |
|---|---|---|
| Missed calls | 95 % interval below 0 | reduction ≥ 5 points |
| Call flips, relative reduction | 95 % interval above 0 | ≥ 30 % |
| False calls | upper bound < +3 points | – |
| Forced choice | lower bound > −2 points | – |
| Cue check: S4 calls only on the near-miss list minus only on the random list | ≥ 10 points, interval above 0 | – |

- **REPLICATED:** all five hold, both minimum sizes are met, and S3 shows no hidden regression against the base.
- **PARTLY REPLICATED:** at least one of the first two replicates, but another condition fails.
- **NOT REPLICATED:** neither of the first two replicates.
- **INCONCLUSIVE:** the cue check fails, or a training run does not finish.

Intervals: paired bootstrap over requests, 10,000 draws, seed 113201. Holm over the two effect tests. The D-113 decision itself is not recomputed.

**Secondary, all reported:** S3 against standard and hard-negative SFT of the same seed; matched call rates (one threshold, and one per list type); AUROC; random and near-miss lists; irrelevant and intrinsic requests; items without the automatic ambiguity flag; ACL-7 and API-Bank; and the difference in effect between the seeds.

## Not done, by instruction

The human-review key and the AI-generated labels are not opened. The label-cleaned repeat of D-113 (amendment A1) needs those labels, so **it is not repeated for this seed**. The hash check skips the review folder.

## Operations

One window (`d114_w1`) on gpu-node-1; gpu-node-2 is not contacted. Idle check, watchdog (155 min), hardware guard and automatic restoration as in D-113. The session ends by 7:07 AM ET. If a training fails, the plan stops and the shared service is restored.
