# P2-002 analysis plan (written before any P2-002 model output)

2027-01-01. Known at this point: all P2-001 results and the failure analysis of its 346 wrong first attempts.

## What P2-001 already had

Arm B3n already showed the agent its previous tool, parameters, result and error. B3 added a diagnosis. So H2 and H3 repeat existing prompts, and "history was missing" cannot explain P2-001's weak recovery. But one comparison was unfair: plain retry (B1) was sampled at temperature 0.7, the history arms were greedy. Greedy decoding favours repeating the same call. **Here every arm uses the same temperature (0.7), the same seeds and two samples.**

## Data

468 new in-house requests, one user message each: 350 `fresh` (P2-001's tasks, new values) and 118 `orders` (other tools; for testing only, never exported). Each has one of 73 candidate lists of 6 to 14 tools in random order. Requests seen in any earlier set were removed. BFCL and API-Bank get no new inference; their stored P2-001 steps are analysed only.

## Direction A: retry arms

Run on every wrong first attempt and every flagged one (error, or 7B check below 0.5). Agent: Qwen2.5-1.5B.

| Arm | The agent sees |
|---|---|
| H0 | the request only |
| H1 | + previous tool and parameters |
| H2 | + result or error (= B3n) |
| H3 | + its own diagnosis (= B3, without tool removal) |
| H4 | H2 + an action chosen by diagnosis: remove the tool; keep the tool and change parameters; repeat after an outage; or answer/ask without a tool. Errors are diagnosed by rule, silent failures by the agent |
| H4c (exploratory) | as H4, silent failures diagnosed by the 7B checker |
| H4o (**oracle**, upper bound) | as H4, with the true failure category. It never gets the right tool or values |
| H5 (exploratory) | H2 + rule-based feedback: unknown or missing parameter names, and values that do not appear in the request |

**Primary measure:** recovery success on wrong first attempts, averaged over two samples. **Primary comparison:** H3 − H2 and H4 − H2. **GO** if the gain is at least 5 points and the 95% interval (resampling templates) is above zero; **CONDITIONAL GO** if the estimate is at least 5 points or the gain holds in one failure type only; otherwise **NO-GO**.

**Predictions:** (1) H3 and H4 are within 5 points of H2. (2) With matched sampling H2's repeat rate falls clearly below 73% but stays above H0's. (3) Silent parameter errors stay below 10% recovery in every non-oracle arm. (4) H4o beats H4, so diagnosis is a bottleneck.

## Direction B: verification

| Rule | Accept when the call ran without error and ... |
|---|---|
| V0 | nothing else |
| V1 | the 7B checker says yes (P2-001's rule) |
| V2 | Mistral Small 3.2 24B (4-bit) says yes, same prompt |
| V3 | the checker says yes **and** a model solving the request alone makes an equivalent call (V3-7B, V3-Mistral, V3-mixed: Mistral check with the 7B call) |
| V4 | the checker says yes to four separate questions: is a tool needed, right tool, right parameters, fitting result (V4-7B, V4-Mistral) |

Threshold 0.5 everywhere. Applied to (a) stored P2-001 corrections, in-house; (b) new corrections from H2, H3 and H4. Agents: Qwen 1.5B and, if time allows, Granite 2B, whose calls written inside prose are read leniently and reported both ways.

**Measures:** precision, recall, false acceptance and false rejection on executed corrections; right labels per 100 requests; cost. **Comparison:** the solving model's own answer on the same flagged requests. 80% precision is a reference target. **Prediction:** (5) V2 is more precise than V1 by at least 10 points; (6) V3 with a cross-family model reaches 80%; (7) Mistral's own answers give more right labels than any self-correction rule.

## Human review

No human reviews anything in this run. Workload is estimated with the hidden label acting as an **oracle reviewer**, always named so.

## Limits set in advance

Recovery rates count "no call" as right when none is needed, whatever the text says; such cases are reported apart. Two samples per arm measure the average, not the best of two.
