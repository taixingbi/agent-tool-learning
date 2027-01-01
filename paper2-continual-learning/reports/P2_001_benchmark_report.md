# P2-001 Phase C: benchmark reuse and evaluation design

**Result: CONDITIONAL GO.** Three executable sources exist and their labels pass our tests. But only one may supply training examples, and its requests are templated.

## What each benchmark can support

| | In-house environment | BFCL v4 multi-turn | API-Bank (official code) | BFCL single-turn, MetaTool, When2Call |
|---|---|---|---|---|
| Executes calls | yes | yes | yes | **no** |
| Resettable state | yes | yes (replay earlier turns) | yes (fresh databases) | no |
| Tool-selection errors | yes | yes | yes | label only |
| Argument errors | yes | yes | yes | label only |
| Runtime recovery | yes | yes | yes | no |
| Check of the outcome without the reference | not built in | not built in | not built in | no |
| Hidden label | state and result checks | official state and response checkers | official per-API checkers | reference call |
| May supply training data | **yes** | no (repository rule) | no (Paper 1 test set) | no |
| Items | 471 natural + 25 with a scripted outage | 474 turns that need exactly one call | 364 call points | – |

**No benchmark supplies independent runtime verification.** Every one checks against a reference. An agent in use has no reference, so the pilot had to add verifiers of its own. Using a benchmark's checker as "the verifier" would make label precision 100% by definition; we use it only to score.

ToolSandbox was considered and not needed: three executable sources were enough, and its licence is not a standard open-source one (see the [S0 note](../../reports/S0_paper2_continual_skill_learning.md)).

## Offline labels versus genuine recovery

| | Offline label scoring (Paper 1) | Executable recovery (this pilot) |
|---|---|---|
| What is scored | chosen name against the label | result and state after running the call |
| Arguments | ignored | count |
| Other valid routes | wrong | right if the outcome is the same |
| Agent sees feedback | no | result or error |

## Splits

| Split | Items | Use | Status |
|---|---|---|---|
| `collect` | 471 | data collection | used |
| `collect_injected` | 25 | scripted outages, reported apart | used |
| `dev` (new phrasing) | 66 | Stage 2 choices | **built, not run** |
| `heldout` (new phrasing) | 88 | Stage 2 first-attempt accuracy | **built, not run** |
| `heldout_unseen_tool` | 48 | time-zone tool | **built, not run** |
| `heldout_unseen_family` | 23 | read-versus-write requests | **built, not run** |
| BFCL | 240 of 474 | test of the method | used, never exported |
| API-Bank | 200 of 364 | test of the method | used, never exported |

- Hashes: [manifest](../results/P2_001_items_manifest.json). Generated prompts that occurred in any earlier in-house set were dropped (422), as were duplicates (69).
- The held-out splits are **too small** to detect a gain of a few points. Stage 2 must add requests, for example from the 2,720 reserved ones.
- "Unseen tool" means the tool is never the right answer in `collect`. It is still in the candidate list.

## Label checks

| Check | Result |
|---|---|
| Every in-house reference call passes its own hidden check | 721 of 721 |
| Every in-house call known to be wrong fails | all |
| Every BFCL reference call passes | 474 of 474 |
| API-Bank reference calls pass the dataset's own checker | 364 of 379; the **15 that fail were dropped** as dataset defects |
| Same call, same outcome when repeated | yes |
| Public item file contains no label field | yes |

Two traps we hit: API-Bank's checker changes the reference object it is given, and API-Bank stores some list arguments as text. Both are handled and tested.

## Limits

- **One reference step.** A harmless look-up first (for example listing a folder) counts as wrong. This lowers measured first-attempt accuracy and label precision, most of all on BFCL.
- **Undo.** Each attempt starts from the restored state. Real systems often cannot undo a write.
- **Earlier turns are replayed from the reference**, so errors do not build up.
