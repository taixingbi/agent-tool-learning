# P2-001 Phase A: what Paper 1 and earlier phases give Paper 2

**Result: GO for reuse.** Paper 2 needed new code only for executing API-Bank and BFCL turns behind one interface, the recovery loop, the verifier and the analysis. Nothing in Paper 1 was changed.

## Asset matrix

| Asset | Where | Purpose until now | Fit for Paper 2 | Change needed | Contamination risk | Decision |
|---|---|---|---|---|---|---|
| In-house executable environment: 15 tools plus 5 expense tools, resettable state, hidden validators | `src/environment/` | Phases 3 to 4-H | High: state checks, errors, unlimited fresh tasks | Judge the first call alone, without the final answer text | New tasks can repeat old prompts: **422 of 1,212 generated prompts had been seen before** and were dropped | **Reuse; only source of training examples** |
| BFCL v4 multi-turn simulators and reference calls | `.venv-bfcl` package, `scripts/bfcl_mt/safe_exec.py` | Evaluation only (repository rule) | High: 474 turns need exactly one call, each with a real state | Replay earlier turns, run one call | Training on it would spoil a public benchmark | **Reuse for evaluation only** |
| BFCL v4 single-turn | `data/raw/bfcl_v4` | Paper 1 test sets | Low: reference labels, **no execution** | none | Paper 1 test data | Not used |
| API-Bank level 1, text | `data/raw/d110/apibank` | Paper 1 test set | Labels only | none | **Paper 1 final test set** | Not used for training |
| API-Bank, official executable code | downloaded in this pilot to `data/raw/p2_apibank` (MIT, gitignored) | not in the repository before | High: 53 API classes with databases and checkers | Isolate the databases per attempt; skip 4 tools that need the network or a large model | Same dialogues as Paper 1's test set | **Evaluation only** |
| MetaTool, When2Call, xLAM | `data/raw/` | Paper 1 | Labels, no execution | none | Partly Paper 1 test data | Keep for Stage 2 (xLAM as ordinary SFT data) |
| Tool-call parser | `src/evaluation/parser.py` | All phases | Direct | none | none | **Reuse** |
| Base model Qwen2.5-1.5B-Instruct (pinned revision), Granite 3.1 2B | public weights, run locally | Paper 1 bases | Direct | Local MLX engine | none | **Reuse** |
| SFT and GRPO checkpoints | only on the GPU node | Paper 1 | Would show whether trained routers self-correct | Node access is not allowed in this pilot | none | Not run; their **stored episodes** are used instead |
| Stored episodes of base, SFT and GRPO models | `results/p3_runs`, `p4_runs`, `p4e_runs` (gitignored) | Phases 3 to 4-E | High: natural retries with full traces | Re-score the first call | Some are test tasks, so analysis only | **Reuse, analysis only** |
| Shared 7B vLLM service | GPU node | Sibling projects | Possible verifier | none | none | **Not touched**: a 4-bit copy of the same model runs locally |
| vLLM client | `src/inference/client.py` | GPU windows | Needs a server | none | none | Not used |
| Grouped bootstrap habit, plan-before-run, artifact guard | `scripts/check_artifacts.py`, Paper 1 analyses | Paper 1 | Direct | none | none | **Reuse** |
| Near-miss and list-only checks | `paper1-post-training/acl/d113_*`, `d116_*` | Paper 1's shortcut | Needed for the audit of collected data | Apply the idea to new data | none | **Reuse the method** |
| Reserved Paper 2 requests (10,327 tools, 2,720 requests) | [S0 note](../../reports/S0_paper2_continual_skill_learning.md) | Reserved for Paper 2 | Routing labels only, no execution | none | Clean | Keep for Stage 2 evaluation |
| Human-review materials, AI label files | `data/processed/release`, `results/D113_ai_*` | Paper 1 | none | none | Would bias annotators | **Not opened** |

## Two corrections to the plan's assumptions

1. **Paper 1's benchmarks are mostly not executable.** Paper 1 scored tool choice against labels. Genuine runtime recovery needs the in-house environment, BFCL's multi-turn simulators or API-Bank's own code.
2. **The SFT and GRPO checkpoints are not on this machine.** Only the base models could be run without the GPU node.

## Existing directory

`paper2-online-continual-learning/` holds an older one-page plan. It is unchanged; this directory is the active one.
