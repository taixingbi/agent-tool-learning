# P2-001: is this a distinct research direction?

**Decision: NO-GO as a new training method. CONDITIONAL GO as a measurement study.** Evidence and reading depth for every paper are in the [literature review](P2_001_literature_review.md).

## The question

Paper 2 would collect an agent's verified self-corrections automatically and train on them, so that the first tool call on new requests improves. Is that direction distinct enough from published work?

## The four categories

| Category | Status in the literature | Closest work |
|---|---|---|
| A. Learns to recover from tool failures | Well covered | Fission-GRPO, PRFC, Tool-Reflection-Bench |
| B. Stores recovery experience in external memory | Well covered | Reflexion, ExpeL, MetaClaw |
| C. Collects verified training examples automatically | Covered | CLEANER, STE, Sleep-Time Training, AgentHER |
| D. Updates weights to prevent future first-attempt failures | Covered | CLEANER, STE, PBT |

The planned idea is C followed by D. CLEANER and STE each do both.

## Claim by claim

| Candidate claim | Survives? | Why |
|---|---|---|
| First to train on an agent's own corrected tool calls | No | CLEANER replaces the failed call with the corrected one and trains on it |
| First to aim at first-attempt success rather than recovery | No | This is CLEANER's stated aim; STE drops the error history too |
| First to use corrected-over-failed preference pairs | No | TP-LLaMA; CLEANER reports a negative result for such pairs |
| First to learn from deployment failures | No | Sleep-Time Training, DEAL, Self-Direction |
| First to filter tool calls without reference labels | No | PBT |
| First to measure the correctness of automatically collected agent labels | No | AgentHER, by human audit |
| Measures how often a self-corrected **first action** that passes a label-free check is right, for each check, apart from task success | **Not found in our search** | CLEANER and STE accept corrections without reporting how many are right |
| Shows whether label precision predicts the later training gain | **Not found in our search** | Needs Stage 2 |

"Not found" is the result of one day of searching. It is not proof that no such paper exists.

## What would make it a paper

The strongest objection is: "this is CLEANER moved to function calling, with AgentHER's audit added." Two results would answer it:

1. The common acceptance rule, "the corrected call ran without an error", gives poor first-action labels for tool routing. This pilot tests that.
2. Label precision, or the kind of failure that gets corrected, changes what training achieves. Only Stage 2 can test that.

Result 1 alone is a data-quality audit, enough for a short or workshop paper. Result 2 is needed for a main-conference paper.

## What to do before any claim is made

- Read CLEANER, STE, Sleep-Time Training and PBT completely, including appendices.
- Find and read Agent "Early Experience", ToolReflect, CASTER and Step Rejection Fine-Tuning, which were seen only as citations or search results.
- Repeat the search just before submission. Three of the closest papers appeared in October and November 2026.
