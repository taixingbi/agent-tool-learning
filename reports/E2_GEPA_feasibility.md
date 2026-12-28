# E2-A — GEPA implementation and feasibility audit

**Decision:** D-103.

**Scope:** E2 only. Inference only, on the shared Qwen2.5-7B service on gpu-node-1. There is no training, restart, reload or downtime. gpu-node-2 is not contacted, and nothing is spent on external APIs ($0). confirm3, human annotation and Paper 2 are excluded, and N9 stays paused.

**Verdict:** **feasible**, with the official GEPA implementation, the local 7B as both target and reflection model, and one registered configuration change: the reflection meta-prompt's "include niche facts" paragraph is replaced (§5).

## 1. Method and official implementation

| Item | Finding | Source |
|---|---|---|
| Paper | Agrawal et al., *GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning*. arXiv 2507.19457; latest version v2 (14 Feb 2026). ICLR 2026, oral. | arXiv abstract page; TeX source v2 |
| Official code | `github.com/gepa-ai/gepa`. The README calls it the official implementation. License MIT. | repository README; PyPI metadata |
| Package | **`gepa==0.1.4`**, released 2026-07-15 (latest on PyPI). The core package has **no required dependencies**; litellm, mlflow and wandb are optional extras and are not installed. | `pypi.org/pypi/gepa/json` |
| DSPy integration | `dspy.GEPA` (dspy 3.5.1). **Not used.** Our system is a single raw-completion routing prompt with the fixed `R_name` render. DSPy adapters impose their own prompt format (signature field markers), which would change the frozen output protocol and the render. The core `gepa.optimize` API with a custom `GEPAAdapter` is the documented route for non-DSPy systems. | GEPA README; `gepa/api.py` docstring |
| Installed integrity | `gepa-0.1.4.dist-info/RECORD` sha256 `67eea64a…` is recorded in `results/E2_freeze.json`. | — |

**Isolated environment:** `.venv-gepa` (Python 3.11.15, created with uv; git-ignored).
- **Pinned:** every package is pinned in `paper1-post-training/skills/requirements-e2.txt`.
- **Shared with the project venv:** it carries the same numpy (2.4.6), transformers (5.27.1), tokenizers (0.23.3) and jinja2 (3.1.6) as the project `.venv`.
- **Render check:** one sha256 over 1,756 rendered prompts (O2m, V2g and UTRB-v1; P0 and Q1) is identical in the two environments.
- **What is untouched:** the project `.venv`, the serving environment and the training environment are not modified.

## 2. Compatibility audit

| Requirement | Status |
|---|---|
| Local vLLM endpoint | **Yes.** The adapter scores candidates exactly as S4 request A does (`/v1/completions`, greedy, 32 tokens). The reflection LM is a plain callable on `/v1/chat/completions`, so no litellm is needed. |
| Separate target and reflection models | **Yes.** `adapter` (target) and `reflection_lm` are independent arguments. E2 uses the same served 7B for both. The GEPA paper did the same for its open model: "all modules … relying on the same model" (TeX l. 919), and prompts were "optimized fully using (and for) Qwen3-8B" (Obs. 6). |
| Custom routing metric | **Yes.** `GEPAAdapter.evaluate` returns per-example scores (1 if the routing decision is correct, else 0, i.e. joint accuracy). `make_reflective_dataset` returns GEPA's textual feedback μ_f. |
| Optimization and validation splits | **Yes.** `trainset` (D_feedback, used for minibatch reflection) and `valset` (D_pareto, used for Pareto tracking and the final choice) are separate arguments. |
| Budget control | `max_metric_calls`, `TimeoutStopCondition` and a custom health stopper. `run_dir` lets a run resume (needed for the registered extension). |
| Logging | `run_dir` holds the state, `candidates.json` and `run_log`. `GEPAResult.to_dict()` gives the candidates, their parents (lineage), aggregate and per-instance validation scores, the Pareto front and the discovery counts. The adapter and reflection ledgers record every evaluation and every reflection prompt and response. |

## 3. Workload in the GEPA paper and in E2

**GEPA paper (Qwen3-8B, Table 1; Appendix E, read from the TeX source):**
- **Budget:** 1,839–7,051 rollouts per benchmark (aggregate 3,936). It was matched to MIPROv2 "heavy", within 10.15 %.
- **Reflection calls:** 17–90 per run (Appendix N).
- **Minibatch:** 3.
- **D_pareto:** 300 (PUPA: 111).
- **Rollout allocation:** "the majority of GEPA's rollout budget is spent on validation."
- **Plateau:** optimal test performance was reached after as few as 678 rollouts (IFBench).

**One E2 iteration:**
- 3 parent and 3 child metric calls on an O2m minibatch;
- 1 reflection call;
- if the child strictly improves on the minibatch: 300 more metric calls (a full D_pareto evaluation).

**Smoke test 2 (the configuration E2 registers), 201 metric calls:**

| | Requests | Prompt tokens | Output tokens | Time |
|---|---|---|---|---|
| Target model | 153 | 172,747 | 731 | 138.7 s wall in total |
| Reflection model | 24 | 15,833 | 4,463 | median 3.8 s per reflection |

- A 30-item validation evaluation took 8.3 s, about 3.6 items/s at 8 workers.

**Projection for the registered stage 1 (5,000 metric calls):**
- **Iterations:** about 100–150, giving roughly 70–110 reflection calls once perfect-minibatch skips are excluded.
- **Volume:** about 5 M target prompt tokens.
- **Wall time:** 40–80 min.
- **Against the caps:** this is well inside the 6-hour cap and uses at most 8 concurrent requests.

**Budget sufficiency:**
- 5,000 metric calls exceeds the paper's aggregate mean (3,936) and lies inside its per-benchmark range.
- The reflection-call count is expected to be at or above the paper's range (17–90).
- **Judgement:** the approved budget allows a **meaningful** GEPA comparison by the paper's own standard.
- **Comparison with S4:** S4's Q3 loop used 9 candidates and 9 V2g evaluations (11,466 item evaluations, each of three requests), but only 9 proposals. GEPA spends its budget on many cheap minibatch proposals.

**Registered extension (within the approved 10,000 maximum):**
- **When:** only if GEPA is still improving at the end of stage 1 (rule in the preregistration).
- **How:** the same run resumes up to 9,500 metric calls.
- **Cap:** with the 402 smoke-test calls, the total stays ≤ 10,000.

## 4. Reproducibility requirements

- **GEPA:** seed 0. GEPA's own RNG drives candidate and minibatch sampling.
- **Reflection calls:** each carries its own seed (5001 + call index) and runs at temperature 0.6, top-p 0.95, top-k 20 (the paper's Qwen3 settings).
- **Target model:** decoding is greedy, so it is deterministic up to vLLM batching.
- **Drift check:** 258 P0 rows re-scored on 2026-12-27 had 0 decision disagreements with the S4 rows.
- **Determinism limit:** exact replay of a sampled reflection is not guaranteed under concurrent load. Every reflection prompt and response is therefore stored, and the run is reproducible **from its logs**.
- **Pins and hashes:** the package, the environment, the data split ids and all code are hashed in `results/E2_freeze.json`.

## 5. Smoke tests (O2m only; candidates discarded)

Both tests used:
- **Trainset:** O2m minus 30 items.
- **Valset:** those 30 O2m items.
- **Budget:** 200 metric calls.
- **Data:** V2g, UTRB-v1 and confirm3 were not read.

| | Smoke 1 (GEPA default meta-prompt) | Smoke 2 (registered meta-prompt) |
|---|---|---|
| Reflection responses parsed | 24 / 24 | 24 / 24 |
| Proposal length (whole system prompt) | 363–1,031 tokens | 140–375 tokens |
| Proposals passing every content check (registered rules) | **0 / 24** | **20 / 24** |
| Main defects | 23 / 24 copy training requests, tool names and values verbatim (e.g. "*there is a tool named top_players_by_matchmaking …*"); 24 / 24 contain digits; many embed worked examples | 3 copy a 5-gram; 1 names a tool; 1 has a digit |
| Wall time | 354 s | 139 s |

**Finding 1 — the default meta-prompt asks for memorization.**
- **The cause:** GEPA's default reflection template tells the reflection model to "*identify all niche and domain specific factual information about the task and include it in the instruction*".
- **The effect:** in tool routing this means pasting specific requests and tool names into the agent prompt, which E2 forbids (request-specific memorization; benchmark-answer leakage).
- **The remedy:** E2 uses GEPA's supported `reflection_prompt_template` parameter. The default template is kept **verbatim except that one paragraph**, which is replaced by a generality constraint: no copied or paraphrased requests, tool names, descriptions, numbers or quoted values; no examples; under about 350 words; the answer stays one tool name or NO_CALL.
- **What is unchanged:** GEPA's search, which still runs on that meta-prompt: candidate selection, reflective mutation, minibatch acceptance and Pareto tracking.
- **Why a stronger reflection model would not help:** this is an instruction in the template, not a capability limit, so a stronger model would follow it too.

**Finding 2 — the content checks.**
- **Mechanism:** a proposal that fails the checks scores 0 on its minibatch without being run, so GEPA rejects it through its own acceptance rule.
- **Smoke 2 calibration:** GEPA-7B proposals often quote generic output templates (e.g. "*This is the final answer.*"). These are not request values. Telling the router to append them is already penalized by the metric, as an invalid output.
- **Registered quote rule:** only value-like quotes of ≤ 3 words are rejected. Longer copied phrases are caught by the 5-gram check.

**Finding 3 — the acceptance rule.**
- **What happened:** in smoke 2, clean proposals tied their parent on the 3-item minibatch, and none was strictly better within 33 iterations.
- **Why:** with binary per-item scores, ties are common. GEPA's default `strict_improvement` rule rejects ties, and about a quarter of minibatches were already perfect (and skipped).
- **What E2 does:** this is GEPA's registered default behavior and is not changed. It is the reason the stage-1 budget is 5,000 calls rather than a few hundred.

**Finding 4 — the 7B can perform GEPA reflection.**
- **Reliability:** every response was parseable, and 1 of 48 hit the 1,024-token limit (smoke 1).
- **Context:** the longest reflection prompt was 737 tokens, well inside the 4,096-token context.
- **No blocker:** no approval for a stronger reflection model is requested before the main run.
- **The limitation to state:** Qwen2.5-7B-Instruct, a non-thinking model, is a weaker reflector than the paper's Qwen3-8B. A NO-GO or INCONCLUSIVE result will be qualified by this.

## 6. Feedback design (GEPA's μ_f)

**Per minibatch example, the reflection model sees:**
- the user request;
- the number of offered tools;
- only the *relevant* offered tools (the correct tool and the tool the router chose, with descriptions). The full K = 100 candidate lists would not fit the reflection model's 4,096-token context;
- the router's output;
- a one-sentence verdict.

**Examples of the verdict:**
- *Correct*;
- *Incorrect: none of the offered tools can handle this request; the correct answer was NO_CALL*;
- *Incorrect: the correct tool was X; the assistant chose Y*;
- *not exactly one offered tool name*.

**Against leakage:** tool names shown in feedback are banned from candidate prompts (identifier-like names as substrings; plain names of ≥ 9 characters as whole words), in addition to the registry-wide S2/S4 ban.

## 7. Contamination and data access

- **O2m** is GEPA's feedback set (D_feedback).
- **D_pareto** is 300 items / 190 requests of V2g, request-stratified with V2g's NO_CALL share.
- **V2g-H** is the other 974 items / 616 requests of V2g. It is used only after GEPA, for the deployability check.
- **Checks recomputed in the freeze, all 0:**
  - O2m vs V2g;
  - O2m ∪ V2g vs UTRB-v1;
  - D_pareto vs V2g-H, by pid and by normalized text.
- **confirm3:** O2m and V2g are hash-verified subsets of S2's O2 and V2, which have 0 overlap with confirm3 (`results/S2A_data_audit.json`).
- **UTRB-v1 and confirm3** are never optimization feedback, and E2 does not read confirm3 at all.
