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

<!--WORKLOAD-->
