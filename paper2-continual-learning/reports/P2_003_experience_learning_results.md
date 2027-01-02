# P2-003: storing and reusing verified repairs

2027-01-01. Exploratory.

**Storing works. Reuse was not tested, so nothing here shows continual learning. Decision: INCONCLUSIVE.**

## What was stored

38 repairs from S1, from 21 templates: 22 from R4, 9 from R1, 7 from R3. Each had an alarm, a changed call, Mistral's approval and a match with Mistral's own answer.

A fixed procedure turned changes seen in at least three repairs into seven rules. They are not reviewed and not used anywhere.

| Tool | Parameter | Change | Repairs |
|---|---|---|---|
| `book_review_call` | `start_local` | write it in the required date form | 8 |
| `expense_totals` | `aggregation` | check it against the words of the request | 5 |
| `expense_totals` | `category` | leave it out unless asked | 3 |
| `update_incident` | `assignee`, `severity`, `status` | leave each out unless asked | 3 each |
| `query_metrics` | `aggregation` | give it when the request states it | 3 |

**The store is cleaner than a real one would be.** The gate itself reads no label, but on S1 the R3 and R4 retries exist only for failures chosen with the hidden label.

## What was not tested

The planned test compared first attempts on new requests with no experience (E0), with the most similar repair (E1) and with short rules (E2). It was dropped for lack of time after the computer restarted. The code is ready in [learn.py](../p2_003/learn.py).

Even a positive result would show transfer **within templates** only, since S1 and S2 share them.

## Skills

No skill was generated. Seven rules, each from 3 to 8 repairs and untested on new requests, are too little evidence.
