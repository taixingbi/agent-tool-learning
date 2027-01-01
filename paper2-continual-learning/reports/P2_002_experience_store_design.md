# P2-002: Experience Store design

A local SQLite file that keeps every correction with the evidence for and against it. Code: `experience/store.py` (Python standard library only). It is a record, not a memory the agent uses: **nothing in it guides a tool call yet.**

## How an experience becomes trusted

```
                       every automated rule accepts
  unverified  ------------------------------------->  auto_verified
      |  ^                                                |
      |  | human: partly right / cannot tell              |
      |  +------------------------------------------------+
      |
      +-- human: right ------------------------------->  human_verified
      +-- human: wrong ------------------------------->  rejected
```

- **Code cannot set a status.** The status is worked out from the evidence each time evidence is added.
- **A human verdict outranks every checker.** A later automated check cannot undo it; only a newer human verdict can.
- **All rules must accept.** If one rule later refuses, the experience drops back to `unverified`.
- **Simulated reviewers never count.** Their entries are marked and change nothing.
- **Evidence cannot be edited or deleted.** The database blocks it. Every status change is logged with its reason.

## What is stored

| Plan field | Column |
|---|---|
| Experience ID | `id`, from a hash of request, tools, calls and model |
| Original request; candidate tools | `request`; `candidate_tools` (full definitions) |
| Initial tool, parameters, result | `initial_tool`, `initial_parameters`, `initial_result` |
| Failure type | `failure_evidence` (error, checker, or user report) and optional `failure_type` |
| Diagnosis | `diagnosis` (the agent's own) |
| Retry history | `retry_history`: every attempt in order, with results |
| Corrected tool, parameters, result | `corrected_tool`, `corrected_parameters`, `corrected_result` |
| Verification evidence and status | table `checks`; `status` |
| Human feedback and status | table `feedback`; `human_status` |
| Model version | `model_version`, with the weight revision |
| Tool schema version | `tool_schema_version`, a hash of the definitions shown |
| Provenance; time | `provenance` (experiment, split, template, synthetic or not); `created_at` in UTC |

**Hidden benchmark labels are refused.** They stay in the analysis files.

## Safeguards

| Risk | Handling |
|---|---|
| The same case stored twice | Same hash, same ID; the second copy is ignored |
| A tool changes later | Its schema hash no longer matches, so old experiences can be found and re-checked |
| Test data leaks into training | Export accepts only the `fresh` and `collect` splits |
| An outage taught as a wrong tool | Outage failures never become a rejected action |
| Untrusted data used by accident | Export takes `human_verified` only. `auto_verified` must be named; anything else raises an error |
| Old file, new code | A schema version is stored and checked |

## Later uses

| Use | What is ready | What is missing |
|---|---|---|
| SFT and DPO data | `training_rows()`, tested | Enough trusted experiences |
| Semantic retrieval | Word-overlap search over trusted experiences | Embeddings; a test of whether it helps |
| Runbooks and skills | Failure type, tool and template are searchable | Everything else; **not started on purpose** |

## Small retrieval test (exploratory)

We stored 326 P2-001 corrections, 56 of them auto-verified, and searched them with 66 new requests. We asked only whether the most similar experience used the right tool.

| Searched | Right tool stored at all | Most similar one has the right tool |
|---|---|---|
| Auto-verified only (56) | 19 of 66 | 3 of 66 |
| Including unverified (326) | 52 of 66 | 25 of 66 |

**Trusted memory is too narrow to be useful today.** The unverified row shows the limit of this search, not a recommendation: many of those corrections are wrong. Six of the 66 requests need no tool, which this search cannot express.

## Limits

One file and one writer at a time; no access control; no encryption. The stored requests are synthetic. Real user data would need consent, redaction and a deletion rule, which append-only evidence does not yet support.
