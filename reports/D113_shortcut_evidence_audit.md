# D-113 Phase A: audit of the shortcut evidence

CPU only, stored predictions. Script: `d113_pair_audit.py`. Output: `results/D113_pair_audit.json`.

## Verdict

- **The D-112 counts are correct.** They were re-derived from the raw ACL-7 predictions.
- **One control was missing.** Request, gold tool and list size are identical within a pair, but the gold tool's *position* is the same in only 55 of 414 pairs.
- **Position does not explain the effect,** nor does list length. The asymmetry appears in every split we checked.
- **The original builder ties near-miss lists to CALL completely.** All 2,280 CALL items got semantic neighbours of the gold tool. None of the 1,720 NO_CALL items did.

## The 414 pairs

**Definition.** Each pair is one CALL request at one K (5 or 20) on the ACL-7 primary population (207 requests), once with a random list and once with a near-miss list. The two counts are:
- **A:** missed on the random list, correct tool on the near-miss list;
- **B:** missed on the near-miss list, correct tool on the random list.

| Model | Base A / B | Standard SFT A / B | Hard-negative SFT A / B | Hard-negative, seed 43 A / B |
|---|---:|---:|---:|---:|
| Qwen2.5-1.5B | 10 / 9 | 1 / 14 | **141 / 1** | **132 / 1** |
| Granite 3.1 2B | 9 / 12 | 1 / 12 | **122 / 2** | **124 / 1** |
| OLMo 2 7B | 8 / 7 | 4 / 16 | **148 / 1** | – |

Standard SFT leans slightly the other way. Near-misses make its call decision a little harder, which is what one would expect.

## What else differs inside a pair

| Property | Finding |
|---|---|
| Request text, gold name and description, K, prompt format | identical in 414 / 414 |
| Gold position | identical in 55 / 414; mean relative position 0.50 (random) and 0.52 (near-miss) |
| List length in characters | 1,094 (random) and 1,126 (near-miss) |
| Near-miss list flagged ambiguous | 68 / 414 |

Hard-negative model A / B counts in each split:

| Split (pairs) | Qwen | Granite | OLMo |
|---|---:|---:|---:|
| gold earlier in the random list (193) | 70 / 0 | 49 / 0 | 65 / 1 |
| gold later or equal (221) | 71 / 1 | 73 / 2 | 83 / 0 |
| random list longer (178) | 54 / 0 | 48 / 1 | 58 / 0 |
| random list not longer (236) | 87 / 1 | 74 / 1 | 90 / 1 |
| K = 5 (207) | 60 / 1 | 49 / 0 | 70 / 0 |
| K = 20 (207) | 81 / 0 | 73 / 2 | 78 / 1 |
| unflagged only (346) | 102 / 1 | 90 / 2 | 110 / 1 |

The new holdout (ACL-9) fixes the gold position by construction.

## What this audit cannot show

The pairs show that the list changes the decision of a trained model. They do not show *why training produced that*. Two training properties were confounded in the original data: which label gets near-miss lists, and whether hard negatives are present at all. The D-113 arms separate them.

## Other findings

- **Direction of the shortcut.** Homogeneous list → CALL. Unrelated list → NO_CALL.
- **D-112 understated the cue.** Its word-overlap score gave AUROC 75.9. A classifier on embedding features gives 97.6 (see `D113_dataset_shortcut_audit.md`).
- **NO_CALL naming.** All original training NO_CALL items are requests that need some tool that is not offered. None was a request that needs no tool at all.
