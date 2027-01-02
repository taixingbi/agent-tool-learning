# Paper 2: learning from verified self-correction

Can a tool-using agent collect its own training data? It makes a wrong tool call, corrects it, a checker accepts the correction, and the pair (request, corrected first call) is stored for training, so that the next first call is right.

**Status (P2-004):** evidence about which parameter is wrong helps a 7B agent repair its calls: 3.9% to 25.0%, a gain of 21.1 points [7.1, 44.7]. But the evidence comes from a stronger model whose own answer was right for 84% of the same requests, so using that answer directly works better. Comparing the two models' answers finds 92% of failures. The full check of corrections and the reuse of repairs are not tested yet. **Do not start offline training.** Start with the [P2-004 final report](reports/P2_004_final_report.md).

No model was trained in P2-001 to P2-004. Paper 1 is unchanged.

## Pipeline

```
request -> first call -> execution -> error, or checker says no?
                                        | yes
           diagnosis -> corrected call -> execution -> checker accepts?
                                                         | yes           | no
                                               training example     kept as "unverified"
```

The hidden reference is used only to score the results. It never reaches the agent or the checker.

## Reports

**P2-004**

| Report | Content |
|---|---|
| [Final report](reports/P2_004_final_report.md) | Eleven decisions, limits, next step |
| [Model capability](reports/P2_004_model_capability.md) | 7B and 24B on the same requests and failures |
| [Parameter repair](reports/P2_004_parameter_recovery.md) | Registered results, oracle arms, baselines |
| [Verification](reports/P2_004_verification.md) | Finding failures; which corrections to accept |
| [Experience reuse](reports/P2_004_experience_reuse.md) | Not run; what is ready |
| [Analysis plan](reports/P2_004_analysis_plan.md) | Rules, predictions and one amendment |

**P2-003**

| Report | Content |
|---|---|
| [Final report](reports/P2_003_final_report.md) | Decisions, limits, next step |
| [Parameter recovery](reports/P2_003_parameter_recovery_results.md) | Does evidence help the agent repair a value? |
| [Verification](reports/P2_003_verification_results.md) | Detection and verification on new requests; data yield |
| [Second agent](reports/P2_003_cross_model_results.md) | The same test with a 7B agent |
| [Experience](reports/P2_003_experience_learning_results.md) | What was stored; why reuse is untested |
| [Analysis plan](reports/P2_003_analysis_plan.md) | Rules and predictions fixed in advance |

**P2-002**

| Report | Content |
|---|---|
| [Final report](reports/P2_002_final_report.md) | Nine decisions, bottleneck, next experiment |
| [History-aware retry](reports/P2_002_history_aware_results.md) | Does seeing the failure help? |
| [Verification](reports/P2_002_verification_results.md) | Which accepted corrections can be trusted |
| [Human review protocol](reports/P2_002_human_intervention_protocol.md) | Review page, rules, estimated workload |
| [Experience store](reports/P2_002_experience_store_design.md) | How corrections are stored and gated |
| [Failure analysis](reports/P2_002_failure_analysis.md), [plan](reports/P2_002_analysis_plan.md) | Why P2-001 failed; rules fixed in advance |

**P2-001**

| Report | Content |
|---|---|
| [Final report](reports/P2_001_final_report.md) | Eight decisions, what worked, what failed |
| [Pilot results](reports/P2_001_pilot_results.md) | All measurements |
| [Data quality audit](reports/P2_001_data_quality_audit.md) | Why the data is not ready |
| [Analysis plan](reports/P2_001_analysis_plan.md) | Rules and predictions fixed before scoring, with four amendments |
| [Novelty assessment](reports/P2_001_novelty_assessment.md), [literature review](reports/P2_001_literature_review.md) | What is already published |
| [Asset audit](reports/P2_001_asset_audit.md), [benchmark report](reports/P2_001_benchmark_report.md) | What was reused, and which data may be used for what |
| [Offline training protocol](reports/P2_001_offline_training_protocol.md) | Proposed Stage 2, not started |

## Code

| Path | Role |
|---|---|
| `selfcorrect/envs.py` | Runs calls in three environments; keeps the hidden label separate |
| `selfcorrect/build_items.py` | Builds requests and removes ones already used |
| `selfcorrect/run.py`, `engine.py`, `prompts.py` | Local model stages and all prompt text |
| `selfcorrect/observe.py` | Executes calls; writes labels to a separate file |
| `selfcorrect/analyze.py`, `dataset.py` | Results; training rows and their audit |
| `selfcorrect/stored_traces.py`, `explore.py` | Analysis of older episodes; exploratory checks |
| `schemas/`, `tests/` | Data schemas; tests |

| `p2_002/` | P2-002: requests, model stages, analyses; `run_gpu.sh` runs every model stage |
| `p2_003/` | P2-003: new requests, evidence hints, retries, analyses, review packet |
| `p2_004/` | P2-004: new requests, eight retry arms, guarded model runner, analyses, empty-field rule, reuse experiment (not run) |
| `experience/` | Experience store, review page, loading and checks |

## Run it

It needs an Apple-silicon Mac with about 10 GB of free memory and the model weights in the local cache. Every step resumes after a stop.

```sh
PYTHONHASHSEED=0 .venv-bfcl/bin/python paper2-continual-learning/selfcorrect/build_items.py
sh paper2-continual-learning/selfcorrect/pipeline.sh qwen1.5b
sh paper2-continual-learning/selfcorrect/explore.sh
sh paper2-continual-learning/selfcorrect/second_agent.sh granite2b   # then lenient.py for the post hoc reading
.venv-p2/bin/python paper2-continual-learning/selfcorrect/analyze.py qwen1.5b
.venv-p2/bin/python paper2-continual-learning/selfcorrect/dataset.py qwen1.5b judge
# P2-002: needs P2-001's outputs, about 20 GB of free memory and about 6 hours up to "PART 1 DONE"; the second agent comes after
sh paper2-continual-learning/p2_002/run_gpu.sh 2359
# P2-003, analyses from stored outputs (the order of the model stages is in p2_003/run_small.sh and p2_003/big.py)
.venv-p2/bin/python paper2-continual-learning/p2_003/recovery.py qwen1.5b
.venv-p2/bin/python paper2-continual-learning/p2_003/verify.py qwen1.5b
# P2-004: window2.sh runs the model stages (STOP and MID are clock times; it refuses to start beside another GPU job); then the analyses
sh paper2-continual-learning/p2_004/window2.sh 2342 2315
.venv-p2/bin/python paper2-continual-learning/p2_004/scores.py recovery
.venv-p2/bin/python paper2-continual-learning/p2_004/scores.py verification
```

`.venv-p2` is Python 3.12 with `mlx-lm` 0.32.2, `numpy`, `jsonschema` and `pytest`. `.venv-bfcl` holds the BFCL package. Model outputs and training rows go to `data/processed/p2/` and are not committed. API-Bank's code must be downloaded to `data/raw/p2_apibank/`; see the benchmark report.

## Data rules

- Only the in-house `collect` requests may become training data.
- BFCL and API-Bank are for evaluation only.
- Scripted outages are never mixed with natural failures.
- A call that failed because a service was down is never stored as a rejected action.
