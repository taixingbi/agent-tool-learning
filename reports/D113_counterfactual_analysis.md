# D-113 counterfactual analysis: same request, different list

**Data:** 508 matched CALL pairs (254 requests, K = 5 and 20) on the sealed ACL-9 holdout. Within a pair, the request, gold tool, K and gold position are identical; only the distractors change. Source: `results/D113_analysis.json`, `pairs`. Intervals are 95 % request bootstrap.

## Verdict

- **The shortcut is real behaviour, and the training data causes it.** Models trained with the cue miss the call on the unrelated list and make it on the near-miss list, almost never the reverse.
- **Removing the cue from the training data removes the asymmetry,** in both families and both Qwen seeds.

## Call flips on CALL pairs

"Asymmetry" is the share of pairs called only on the near-miss list minus the share called only on the random list. The last two columns count pairs.

| Family | Training | Call flips % | Asymmetry | Missed on random, correct on near-miss | Reverse |
|---|---|---:|---:|---:|---:|
| Qwen | S0 base | 8.7 | +1.6 | 9 | 10 |
| | S1 standard SFT | 7.5 | −2.0 | 6 | 20 |
| | S2 original hard-negative | 46.9 | +46.9 | 185 | 0 |
| | **S4 cue kept** | 28.3 | +28.3 | 101 | 0 |
| | **S3 balanced** | 6.9 | +0.6 | 7 | 15 |
| | S5 no near-misses | 8.9 | −3.0 | 4 | 28 |
| Qwen, seed 43 | S4 / S3 / S5 | 22.2 / 7.9 / 11.2 | +21.1 / +0.8 / −1.0 | 76 / 7 / 14 | 1 / 17 / 29 |
| Granite | S0 base | 11.2 | +3.3 | 18 | 13 |
| | S1 standard SFT | 3.9 | −0.8 | 0 | 11 |
| | S2 original hard-negative | 37.2 | +36.8 | 152 | 0 |
| | **S4 cue kept** | 39.2 | +39.2 | 159 | 0 |
| | **S3 balanced** | 6.9 | +1.4 | 6 | 11 |

**Registered contrast S3 − S4 (H3).** Relative reduction in call flips: Qwen 76 % [68, 83], Granite 82 % [76, 88]; both Holm p < 0.001. Seed 43: 65 % [52, 76]. The registered minimum was 30 %.

**Manipulation check.** S4's asymmetry had to be at least 10 points. It is 28.3 [23.9, 32.9] in Qwen, 21.1 [16.9, 25.4] in seed 43 and 39.2 [34.4, 44.0] in Granite. Passed.

## NO_CALL pairs flip too, in every arm

When the list turns from random to near-miss, the call decision changes in 28–62 % of NO_CALL pairs, most often in the base model (62 %) and standard SFT (55 %). Much of this is a labelling issue: in 35 % of near-miss NO_CALL items an AI reader found a tool that could serve the request. These flips are therefore not evidence of a shortcut.

## Uninformative request (exploratory, E3)

On development lists, the request is replaced by "Please help me with this." The call score then depends only on the list. The table shows how well it separates near-miss from random lists (AUROC; 50 = not at all).

| | S0 | S1 | S2 | S4 | S3 | S5 |
|---|---:|---:|---:|---:|---:|---:|
| Qwen | 60.3 | 65.9 | 81.9 | 81.2 | 68.4 | 63.4 |
| Qwen, seed 43 | – | 65.9 | 77.4 | 79.5 | 67.5 | 60.3 |
| Granite | 52.3 | 58.9 | 78.1 | 76.0 | 63.9 | – |

The scores of cue-trained models follow list type with no usable request. Balanced training brings this back to roughly the level of standard SFT. The input is out of distribution and has no confidence intervals, so this is supporting evidence only.

## What this does not show

- Which property of the list the models use (similarity cluster, lexical overlap, or another correlate).
- How the models represent it internally.
- Behaviour on lists built by other recipes.
