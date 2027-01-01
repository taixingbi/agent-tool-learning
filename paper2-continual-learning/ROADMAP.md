# Paper 2 roadmap

| Stage | Question | Status |
|---|---|---|
| 1. Collect data automatically | Are verified self-corrections right often enough to train on? | **Pilot done: with one check, about half are right. A double check looks better, on few labels** |
| 2. Train offline | Does such data raise first-attempt accuracy on new requests? | **Conditional; do not start yet**. [Protocol](reports/P2_001_offline_training_protocol.md) ready |
| 3. Learn online | Can it be repeated without forgetting? | Not started; depends on Stage 2 |

## Before Stage 2

1. **Repeat the double check on new requests.** A label is accepted only if the checker approves it and a model from another family makes the same call. Aim for at least 80% label precision, and 90% for a full GO. At the pilot's rate (about 6 right labels per 100 requests), 500 labels need about 8,000 requests.
2. **Cases execution cannot check:** no tool needed, and information missing.
3. **More varied requests:** at least 30 templates with right labels, and many tool lists.
4. **At least 600 held-out requests**, hashed before training.
5. **A human check** of about 100 accepted labels.

## Questions for the author

1. Continue as a measurement study, test the double check at scale, or stop?
2. May BFCL multi-turn requests be used for training? The repository rule says evaluation only; this pilot kept to it.
3. May a stronger checker be used? It needs either a paid service or a GPU window.

## Stop rule

If a better checker still gives under 80% precision, stop the self-correction line. Labelling failures with a larger model is then the simpler method, but it is known distillation.
