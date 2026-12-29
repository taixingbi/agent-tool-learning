# ACL5-A: benchmark compatibility with the frozen D-107 router (D-108)

**Router under test.** The D-107 router is frozen and used as is:
- prompt condition `R_name`;
- system prompt and user template from `paper1-tool-routing/routing/conditions.py`;
- each model's own chat template;
- greedy decoding with top-20 first-token log-probabilities (call score S1 = log p(call) − log p(NO_CALL));
- a second, constrained pass that forces a choice among the candidate names.

Nothing in the prompt, decoding, adapters or thresholds changes for Tier 2.

## Status classes used in every Tier 2 report

| Class | Meaning | Benchmarks |
|---|---|---|
| Official benchmark evaluation | the benchmark's own prompt, output format and scorer | **none** |
| Routing-only evaluation of an official subset | official items and labels; only the tool-name / NO_CALL decision is scored | BFCL v4 single-turn (6 categories); MetaTool Task 2 Subtasks 1, 2, 3 |
| Adapted benchmark evaluation | official items; labels mapped to CALL / NO_CALL by a registered rule that differs from the official scoring | When2Call test (MCQ → routing; RFI kept separate) |

**No Tier 2 number may be reported as a BFCL, When2Call or MetaTool score.** Tables label each figure with its status class.

## Per-criterion matrix

| Criterion | BFCL v4 single-turn | When2Call test | MetaTool Task 2 |
|---|---|---|---|
| Single-decision routing | yes (6 categories) | yes (`tool_call`, `cannot_answer`) | yes (Subtasks 1–3) |
| Genuine NO_CALL | `irrelevance`, `live_irrelevance` | `cannot_answer` with ≥ 1 tool | Subtask 3 (reliability) |
| Candidate descriptions | yes, plus schemas (unused) | yes, plus schemas (unused) | yes (name and description only) |
| Unique correct tool | yes (one call per item) | yes (`target_tool`) | yes (Subtasks 1, 2) |
| Multiple acceptable tools | none in eligible items | none | none |
| Parameters / execution required officially | yes (AST arguments) — **not scored** | MCQ over responses — **not reproduced** | no |
| Evaluable with the frozen router | yes | yes, after the label map | yes |
| Does adaptation change the task? | yes, partly: names only, arguments not scored | yes: MCQ likelihood → routing decision; RFI not mapped | partly: official prompt and few-shot examples → frozen prompt |
| Candidate count K | 1–37 (1,376 items with K = 1) | 1–37 | 5, 10, 15 |
| NO_CALL prevalence (test decision items) | 36.5 % | 44.4 % | 50.0 % (Subtasks 1 + 3) |

## Distribution shift relative to D-107 training

The D-107 adapters were trained on ACL-1 items:
- **Candidate counts:** K ∈ {5, 10, 20, 50, 100}.
- **Request source:** xlam-60k / When2Call-train / xlam-irrelevance / Glaive.
- **Label mix:** 43 % NO_CALL.

Tier 2 differs from this in three registered ways:
1. **Candidate count:** BFCL and When2Call are mostly K ≤ 4, and K = 1 never occurs in training. MetaTool matches the training range (K = 10).
2. **Tool distribution:**
   - BFCL `simple_python` and `multiple` are Python library and math functions;
   - BFCL live and When2Call are user-contributed enterprise APIs;
   - MetaTool is consumer plugins.
3. **NO_CALL construction:** BFCL irrelevance offers unrelated functions; When2Call and MetaTool remove the gold tool from an otherwise relevant list (minimal pairs).

## Incompatible or reserved parts (documented, not forced into the formulation)

| Part | Reason |
|---|---|
| BFCL parallel / parallel_multiple / live_parallel* | several calls per item |
| BFCL multi-turn | multi-step, state |
| BFCL simple_java / simple_javascript / live_relevance | project confirmatory set (D-023), reserved |
| BFCL items with a system message (98) or zero functions (4) | the router takes one user request and a non-empty list |
| When2Call `cannot_answer` with zero tools (258) | empty list |
| When2Call `request_for_info` as NO_CALL | label semantics differ (clarify ≠ no tool), and the router cannot see required parameters. Kept as `rfi`; descriptive only. |
| When2Call LLM-judge split | needs a judge model (paid or extra API) |
| MetaTool Task 1 (awareness) | no candidate list |
| MetaTool Subtask 4 | two tools required |
