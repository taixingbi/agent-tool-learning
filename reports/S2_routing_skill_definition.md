# S2 — The agent-owned routing skill: definition and scope

**Decision:** D-098 (preparation only; CPU; nothing has been run).

**What changes and what stays fixed.** S2 optimizes only what an agent developer controls: the **agent system prompt** and a **reusable routing skill**. The **third-party tool catalogue** and the **model parameters** stay frozen.

**S1 is preserved as a separate negative result** for *tool-description* optimization (D-097). Its NO-GO is not carried over to agent-side optimization: S1 edited per-tool text, which redistributed choices between tools, whereas an agent-side rule applies to every request.

## 1. Architecture

```text
User request
    |
Agent system prompt  ─┐
Agent-owned routing skill ─┘  ← the only optimized component (system message)
    |
Original third-party tools (names, descriptions[:400], order: frozen; user message byte-identical to Paper 1 R_name)
    |
Frozen LLM (Qwen2.5-1.5B base or the original SFT; greedy, 32 tokens, single call)
    |
One tool name, or NO_CALL
```

**Implementation:** `paper1-post-training/skills/s2_prompt.py`.
- `render_s2(tok, ex, system_text)` changes only the system message.
- `render_s2(tok, ex, P0)` reproduces Paper 1's R_name render exactly (tested in `tests/test_s2.py`).

## 2. What is frozen, and how it is verified

| Frozen element | Verification |
|---|---|
| Tool names, descriptions, candidate sets, candidate order, tool_ids | `catalogue_hash(item)` = sha256 of (request, [(tool_id, name, description)…]). Set hashes are in `results/S2_catalogue_hashes.json`: UTRB-v1 `c2bc16cf…`, O `f43ce1a5…`, V `4b4d1847…`. Every S2 item file must reproduce them |
| The R_name user message (tool list, request, final answer line) | built by the unchanged `conditions._routing_user`; test: the user message is a substring of every S2 render |
| Registry | `registry.jsonl` sha256 `26f1b692…` |
| Schemas, parameters, functionality, permissions | not part of the routing input; never read or written by S2 |
| Labels | the item files are reused unchanged |
| Model weights | base @ 989aa79; SFT adapter sha256 `11ff784a2bc1…` (S1 freeze) |
| Decoding and parser | `pt_eval.py` and `parse_greedy`, unchanged; single call; max 32 tokens |
| confirm3 | sealed (`68c084d0…`); not read by S2 |

**Not changed:** S2 rewrites no tool description. A prompt may refer to tools only generically ("the listed tools"). It must never quote a tool name, description, request or benchmark answer. This is checked by the rule checks in §5.

## 3. The routing skill

The skill is a **versioned document of decision modules**, maintained separately from the catalogue and from the weights. It is reusable across models and catalogues.

| Module | Purpose (its content is what the optimizer edits) |
|---|---|
| M1 Call necessity | decide whether any external tool is needed at all (requests answerable from general knowledge, chit-chat, or no fitting tool → NO_CALL) |
| M2 Intent | identify the requested action and its object (what must be done, to what) |
| M3 Candidate comparison | compare each candidate's described capability with that action and object |
| M4 Near-duplicate discrimination | separate functionally similar tools (scope, input type, granularity) |
| M5 Rejection | reject tools that only share keywords, cover a different domain, or need inputs the request lacks |
| M6 Final validation | before answering, check that the chosen tool can do the whole request; otherwise NO_CALL |

**Assembly** (`assemble(skill, layout)`):
- A preamble, then the modules, then the fixed output-format rule ("Output only one tool name from the list, or NO_CALL, and nothing else.").
- `layout="modular"`: numbered, titled sections.
- `layout="flat"`: the identical module texts as one paragraph.

**Versioning:** every accepted edit produces a new skill version. Each version records:
- its parent;
- the module edited;
- the evidence: error categories and counts, no request text;
- the validation result;
- the sha256 of the assembled prompt.

Rollback means re-deploying a parent version. Those are properties of a maintenance process and are reported as such. **They are not accuracy claims.**

**Scope (unchanged from Paper 1):** a single routing decision per request. **There is no argument generation, execution, retry or multi-step workflow.**
- An instruction to "reason" cannot produce visible reasoning: the answer is one greedy call capped at 32 tokens, and the format rule stays last.
- **A separate reasoning-call arm** (two calls: rationale, then answer) is defined in the pilot design but excluded from the minimum pilot. Its cost and latency differ, so it is evaluated separately.

## 4. When "modular" can be claimed

**What the model sees:** a modular skill and a flat prompt with **the same content** differ only in organization: headers, numbering and line breaks.

| Comparison | What it isolates |
|---|---|
| P4 (modular) vs P4-flat (identical module texts, one paragraph) | organization, at identical content |
| P4 vs P3 / P2 | content and optimization procedure, at matched length |
| Leave-one-module-out ablations of P4 | the causal contribution of each module's content ([S2_instruction_interference_plan](S2_instruction_interference_plan.md)) |

**Rule:**
- If P4 and P4-flat do not differ (CI including 0), no accuracy benefit of modularization is claimed.
- If an arm's assembled model input is byte-identical to another arm's, the two are one condition.
- Modularity may still be defended for **maintenance** (independent versioning, targeted edits, rollback), but only as an engineering property.

## 5. Content rules for every agent-side prompt (checked automatically, before any evaluation)

1. **Length:** every prompt is within the registered band of **300 ± 30 Qwen2.5 tokens**. P0 is 81 tokens and is the only exception. Length alone is controlled by the generic rewrite P2.
2. **Content limits:** no tool name, tool description fragment, request text, entity, number or quoted string from any benchmark or optimization item. The checks are:
   - word 5-grams against O, V, UTRB-v1 requests and the registry descriptions;
   - every tool name in the registry (6,444);
   - confirm3 is checked only as a 5-gram count, without evaluation.
3. **Format:** ends with the fixed output-format rule; no request for explanations or reasoning text.
4. **Semantic sanity:** an automated judge checks that the prompt describes a routing policy and contains no task-specific answers. **This is not human validation.**

## 6. Units and denominators

- **Unit of evaluation:** the item (request × K); **unit of resampling:** the request.
- **Prompt overhead:** system tokens and total prompt tokens per item; latency is within-window.
- **Maintenance:** versions, accepted / rejected edits, and the size of each diff.
