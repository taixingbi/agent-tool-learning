# ACL5-A: public benchmark audit (D-108, Tier 2)

**Question.** Which public benchmarks can test the D-107 findings outside the project's own benchmark, using the frozen D-107 router? The router reads a request and a list of candidate tools (name and description) and outputs one tool name or `NO_CALL`.

**Answer.** Three benchmarks are usable, each in part:

- **BFCL v4 single-turn:** routing-only evaluation of an official subset. Tool name only; arguments are not scored.
- **When2Call test (MCQ):** adapted evaluation. `tool_call` maps to CALL and `cannot_answer` to NO_CALL. `request_for_info` is kept as its own category and is never scored as NO_CALL.
- **MetaTool Task 2, Subtasks 1, 2 and 3:** routing-only evaluation of the official items in the frozen router prompt.

None of these is an official leaderboard score, and none is reported as one.

**Independence.** The When2Call test set was **built from BFCL v2 Live items**: every item carries a BFCL `source_id`, and 3,266 of the 3,394 eligible items map to an eligible BFCL v4 item. BFCL and When2Call are therefore **one source group** ("BFCL-derived"), and MetaTool is the second, independent group. The Tier 3 GO criterion of "two independent benchmark evaluations" is read as *both groups* (preregistration §8).

Item construction: `paper1-post-training/acl/acl5_build.py`. Counts and hashes: `results/ACL5_manifest.json`. Raw-data manifests: `data/manifests/bfcl_v4.json`, `data/manifests/when2call.json` and `data/manifests/metatool.json`.

## 1. BFCL v4 single-turn

| | |
|---|---|
| Source | `ShishirPatil/gorilla` @ `6ea5797` (already held since D-002), `berkeley-function-call-leaderboard/bfcl_eval/data` |
| Paper | Patil et al., *The Berkeley Function Calling Leaderboard (BFCL)*, ICML 2025 |
| License | Apache-2.0 |
| Official protocol | The model emits function calls. The AST checker scores name, argument names and values against acceptable-value lists. Irrelevance passes when no call is decoded. Live relevance passes on any call. |
| Splits | No official train / test split; every category is test data. The project froze its own dev 300 / holdout 3,175 split (D-016). |

**Fit with the router:**
- **Single decision:** yes, in the `simple_python`, `multiple`, `live_simple`, `live_multiple`, `irrelevance` and `live_irrelevance` categories.
- **Genuine NO_CALL:** yes. `irrelevance` and `live_irrelevance` offer functions that cannot serve the request; the official rule is "no call".
- **Candidate descriptions:** yes (name, description, parameter schema). The frozen router sees name and description only, truncated at 400 characters.
- **Unique correct tool:** yes for the four call categories. Each has exactly one ground-truth call, so exactly one function name is correct; multiple acceptable tools never occur.
- **Parameters:** the official task requires argument generation. **This is not evaluated:** only the function-name decision is scored.
- **Excluded as incompatible:**
  - parallel categories (several calls);
  - multi-turn categories;
  - 98 items whose first turn has a system message as well as the user message;
  - 4 items with zero functions.
- **Reserved:** the confirmatory set (`simple_java`, `simple_javascript`, `live_relevance`; D-023: frozen, never scored, used only for decontamination) is left untouched.

**Adaptation.** The name-only decision is a sub-task of the official one. A correct name with wrong arguments counts as correct here but would fail the official checker. `simple_python` and `live_simple` offer a single function (K = 1), so for them forced choice is trivial and only the call decision is informative. Forced-choice metrics use K ≥ 2 items only.

**Eligible (test / dev):**
- 2,686 / 247 items;
- test: 1,706 CALL and 980 NO_CALL;
- NO_CALL prevalence 36.5 %;
- K from 1 to 37; 1,376 items have K = 1.

## 2. When2Call (test split, MCQ file)

| | |
|---|---|
| Source | `nvidia/When2Call` (HF), file `test/when2call_test_mcq.jsonl` (already held since D-023) |
| Paper | Ross et al., *When2Call: When (not) to Call Tools*, NAACL 2025 |
| License | CC-BY-4.0 |
| Official protocol | Multiple-choice log-likelihood over four candidate responses (direct answer, tool call, request for information, cannot answer), scored by F1 and tool-hallucination rate. A 300-item LLM-as-judge subset needs a judge model and is not used. |
| Splits | test MCQ 3,652; test LLM-judge 300 (a subset of the MCQ items); train_sft and train_pref |
| Construction | Every test item is derived from a BFCL v2 Live Simple / Multiple item: `tool_call` keeps the target tool; `cannot_answer` removes it; `request_for_info` holds out a required argument. |

**Fit with the router:**
- **Single decision:** yes for `tool_call` against `cannot_answer`.
- **Genuine NO_CALL:** `cannot_answer` with at least one remaining tool is a genuine "no listed tool fits". The 258 `cannot_answer` items with **zero** tools are excluded, because the frozen router needs a list.
- **`request_for_info` is not NO_CALL.** The right action is a clarifying question, and the router does not see parameter schemas, so it cannot detect a missing argument. Converting these items to NO_CALL would change the label semantics. They are kept as a third category, `rfi`, and only their call rate is reported (descriptive).
- **Unique correct tool:** yes (`target_tool`).
- **Parameters:** not evaluated.
- **The official MCQ protocol is not reproduced.** The router's own decision replaces the four-way likelihood choice, so this is an **adapted** evaluation, not an official When2Call score.

**Eligible (test / dev):**
- 2,710 / 684 items, split by `source_id` with 20 % for dev (seed 108001);
- test: 1,036 `tool_call`, 826 `cannot_answer` and 848 `request_for_info`;
- NO_CALL prevalence 44.4 % in the decision items.

The `tool_call` / `cannot_answer` pairs share the same request, with the gold tool present or removed. This gives a minimal-pair test of the call decision.

## 3. MetaTool (ToolE)

| | |
|---|---|
| Source | `github.com/HowieHwong/MetaTool` @ `35e81bb` (anonymous shallow clone, 2026-12-29). Kept: `dataset/tmp_dataset/*.json`, `plugin_des.json`, `LICENSE`. `tool_embedding.pkl` was never loaded (untrusted pickle). |
| Paper | Huang et al., *MetaTool Benchmark for Large Language Models: Deciding Whether to Use Tools and Which to Use*, ICLR 2024 |
| License | MIT |
| Official protocol | The model generates an answer to the official prompt (task instructions plus 5 few-shot examples); tool names are parsed from the text. |
| Tasks | Task 1: tool-usage awareness (yes / no, no tool list). Task 2: Subtask 1 similar-choice selection (one of 10, similar distractors); Subtask 2 scenario selection (5 / 10 / 15 tools); Subtask 3 reliability (the correct tool is removed, so the right answer is "None"); Subtask 4 multi-tool (two tools). |
| Data | 199 OpenAI-plugin tools; queries generated by ChatGPT / GPT-4 |

**Fit with the router:**
- **Task 1: excluded.** It has no candidate list, and adding one would change the task.
- **Subtask 4: excluded.** It needs two tools.
- **Subtask 1 (similar):** single decision with a unique gold among K = 10; label CALL.
- **Subtask 3 (reliability):** the same 995 queries as Subtask 1 with the gold removed. These are genuine NO_CALL items ("None" in the official task), giving a second minimal-pair call-decision test.
- **Subtask 2 (scenario):** label CALL. It is **secondary**: 1,800 items reuse 1,060 queries across scenario lists, and some queries read as assistant turns rather than user requests.
- **Parameters:** none in the official task.

**Adaptation.** The official instruction and few-shot examples are replaced by the frozen router prompt. Candidates are parsed from the official list, in the official order. A description stored as a Python list literal is joined, with duplicates removed.

**Eligible (test / dev):**
- split by gold tool, with 20 % of the 199 tools for dev (seed 108002);
- test: 795 similar, 795 reliability and 1,320 scenario items;
- dev: 200, 200 and 480;
- NO_CALL prevalence in the decision items (similar + reliability) is 50 %.

## 4. Summary

| Benchmark | Status here | Tool discrimination | Call decision | Primary use |
|---|---|---|---|---|
| BFCL v4 single-turn | routing-only on an official subset | `multiple`, `live_multiple` (K ≥ 2) | all eligible CALL vs `irrelevance` / `live_irrelevance` | H1, H2 |
| When2Call test | adapted (label map; RFI separate) | secondary only (derived from BFCL live) | `tool_call` vs `cannot_answer` (minimal pairs) | H2 |
| MetaTool Subtasks 1 / 3 (2 secondary) | routing-only on official items | Subtask 1 (K = 10, similar distractors) | Subtask 1 vs Subtask 3 (minimal pairs) | H1, H2 |

Not used:
- BFCL parallel, multi-turn and confirmatory categories;
- the When2Call LLM-judge split (needs a judge model) and its zero-tool items;
- MetaTool Task 1 and Subtask 4.

The compatibility details are in [ACL5_benchmark_compatibility.md](ACL5_benchmark_compatibility.md), and contamination is covered in [ACL5_external_contamination_audit.md](ACL5_external_contamination_audit.md).
