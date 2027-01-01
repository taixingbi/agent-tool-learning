# P2-002: human review protocol

**No human has reviewed anything yet.** The workflow and page are ready and tested. All workload numbers below come from an **oracle reviewer**: the hidden benchmark label standing in for a perfect person.

## Workflow

```
failure -> correction -> execution -> automated checks -> review queue -> human verdict -> Experience Store
```

1. Load corrections into the store: `experience/ingest.py`.
2. Make a review page for a chosen policy:
   `python experience/review.py queue STORE review.html --policy disagreement`
3. Open the page in a browser. It works offline and sends nothing anywhere.
4. Judge each case and press **Save feedback file**.
5. Import it: `python experience/review.py import STORE feedback.json`

## What the reviewer sees

The request, both tool calls with their results, the agent's diagnosis, and the available tools. **The automated decision appears only after a verdict is chosen**, so it cannot steer the reviewer.

## What the reviewer decides

| Verdict | Meaning | Effect |
|---|---|---|
| Right (positive) | The second call is the right next step | `human_verified` |
| Partly right (partial) | Right direction, but something is wrong or missing | `unverified` |
| Wrong (negative) | Wrong tool, wrong values, or a call when none was needed | `rejected` |
| Cannot tell (uncertain) | The page does not show enough | `unverified` |
| Not reviewed | No verdict yet | unchanged |

The reviewer may also correct the tool, the parameters, the diagnosis and the outcome. A corrected call is used for training **only** together with the verdict "Right", which then means "right after my correction".

## Rules for judging

1. Judge the second call only, not the first.
2. Every value must come from the request or follow from it. An invented status, time or address is **wrong**, even if the tool accepted it.
3. A call that leaves out a condition the user gave is **wrong**.
4. If the user left out something essential, asking is right and calling is **wrong**.
5. An empty result can still be right, if the search itself is right.
6. If unsure, choose "Cannot tell". Do not guess.

Before real use, two people should judge the same 50 cases separately, and their agreement should be reported.

## Estimated workload

**No human reviewed anything in this run.** The hidden label plays an **oracle reviewer** who is always right, so these numbers are a best case. Each flagged request has one proposed correction. New requests: 107 proposed corrections from 468 requests. The automated rule is V3-Mistral (Mistral says yes, and its own answer matches).

| Policy | Reviews per 100 requests | Kept | Right | Precision | Reviews per right label |
|---|---|---|---|---|---|
| No review | 0 | 27 | 26 | 96.3% | 0 |
| Audit 20% of accepted cases | 0.6 | 27 | 26 | 96.3% | 0.12 |
| Every accepted case | 5.8 | 26 | 26 | 100% | 1.04 |
| **Mistral's yes and its own answer disagree** | **7.1** | 38 | **37** | **97.4%** | **0.89** |
| Low confidence (0.05 to 0.95) | 9.4 | 35 | 35 | 100% | 1.26 |
| High-risk calls (they change something) | 10.3 | 29 | 28 | 96.6% | 1.71 |
| Every recovered case | 22.9 | 42 | 42 | 100% | 2.55 |

Reviewing disagreements works best: it adds 11 right labels for 33 reviews.

**Does this hold across experiments and checkers?**

| Checker and signals compared | No review | Review disagreements | Reviews per 100 requests |
|---|---|---|---|
| P2-001: 7B yes against 7B's own answer | 54.5% | 91.5% (43/47) | 16.6 |
| New data: 7B yes against 7B's own answer | 45.9% | 87.0% (40/46) | 11.1 |
| New data: 7B yes against Mistral yes | 60.8% | 70.4% (38/54) | 8.1 |
| New data: Mistral yes against Mistral's own answer | 96.3% | 97.4% (37/38) | 7.1 |

The policy replicates when a yes/no check is compared with an independent *answer*. Comparing two yes/no checks is weaker, because both models often accept the same wrong call.

Totals differ slightly from the verification report: here each request's first correction that ran is judged, there the first one the rule accepts. Time per case is unknown until real people use the page.

Source: `results/P2_002_review_workload_*.json`.
