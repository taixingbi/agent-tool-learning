# P2-004: experience reuse

**Not run. Decision: INCONCLUSIVE.** There is no evidence for or against reuse.

## Why

The plan allows only repairs that come from alarmed requests and are accepted by V3, with at least 20 repairs from 8 templates. Neither step was run: GPU time ended after the repair experiments.

There are 25 R4 repairs that match Mistral's answer, from 8 templates in 4 families. They were **not** put in the bank: V3 did not approve them, and they come from failures chosen with the hidden label. Using them would break the plan.

## What is ready

| Part | State |
|---|---|
| S4: 340 later requests, 70 templates, including templates and families not in S2 or S3 | Built; no model has answered it |
| Bank builder, arms E0 to E4, analysis | Written; tested with a scripted model |
| Similarity search (BGE-small) | Written; **never run with the real model** |
| Rule against using repairs from the same template | Tested |

## To run it

1. Ask Mistral for its answers to the other S3 requests.
2. Run R4 on every alarmed request of S2 and S3, then V3.
3. If the bank is large enough, run E0 to E4 on S4.

With the speeds of this session, Mistral's part alone needs about 1 to 2 hours of GPU time.

**A limit to expect:** most matching repairs concern counting and totals. Such a bank may teach "use `count`" and little else. S4's unseen families will show whether anything transfers.
