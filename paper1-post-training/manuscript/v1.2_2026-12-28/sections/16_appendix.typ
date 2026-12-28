#import "../lib.typ": *
= Reproducibility <app:repro>

== Artifacts

*Released.*
- All code, manifests, registrations, freezes and aggregate results are in the project repository.
- Raw third-party text and model weights are not redistributed. Datasets are rebuilt from their public sources by the build scripts, and checked against the sha256 values in the manifests.
- Per-item predictions are stored locally and hashed in the result files. They contain third-party request text and are not redistributed.

@tab:artifacts lists the result file behind each group of results, and @tab:registration the order in which each study was registered.

*Licensing.* Source data are CC BY 4.0 (xLAM, When2Call) and Apache 2.0 (BFCL, Glaive); the few third-party rows the repository redistributes are listed with their licences in its third-party notices. The base models are used under their published licences. The repository does not yet declare a licence for its own code and project-generated data; one must be chosen before an artifact release.

#figure(
  table(
    columns: (1fr, 2.3fr, 1.1fr),
    align: left,
    thline,
    table.header([*Evidence*], [*Result file (sha256 prefix)*], [*Producing code*]),
    hline,
    [Paper-1 confirm replication], [`results/PT_replication_comparison.json` (`d7946d77`); freeze `PT_R_freeze_r1.json` (`94434b31`)], [`paper1-post-training/eval/`],
    [UTRB-v1, 30 methods], [`results/UTRB_comparison.json` (`81c17c86`); manifest `benchmark/manifests/utrb_v1.json` (`7578d9aa`)], [`paper1-post-training/benchmark/`],
    [confirm2], [`results/PT_confirm2_analysis.json` (`c9e2a76a`); freeze `PT_confirm2_freeze.json` (`7627642e`)], [`paper1-post-training/benchmark/`],
    [Post-training diagnostics], [`results/PT_N7B_analysis.json` (`4f40533f`)], [`paper1-post-training/eval/`],
    [Tool descriptions], [`results/S1_analysis.json` (`94caf989`)], [`skills/s1_*.py`],
    [Agent prompts (1.5B)], [`results/S2_analysis.json` (`0ad9967b`)], [`skills/s2_*.py`],
    [Transfer to the 7B], [`results/S3_analysis.json` (`1fbd704d`)], [`skills/s3_*.py`],
    [7B self-optimization], [`results/S4_analysis.json` (`85412934`); prompts `S4_prompts_freeze.json` (`37b32c9f`)], [`skills/s4_*.py`],
    [GEPA], [`results/E2_analysis.json` (`2e8169b5`); freeze `E2_freeze.json` (`d6c7845d`)], [`skills/e2_*.py`],
    [confirm3 confirmation], [`results/E1_analysis.json` (`3e99c0b8`); freeze `E1_freeze.json` (`57e0624d`); integrity audit `E1_audit.json` (`cea1bd47`); comparison `E1_generalization.json` (`df93ed7d`)], [`skills/e1_*.py`],
    [confirm3 overlap audit], [`results/S1A_confirm3_audit.json` (`f69aa24d`)], [`skills/s1a_audit.py`],
    [Data-quality audit], [`results/F1_data_quality_audit.json` (`ebec4463`); outcome census `F1_prediction_outcomes.json` (`779dd67f`)], [`skills/f1_audit.py`, `skills/f1_outcomes.py`],
    [Sensitivity analysis], [`results/F2_sensitivity.json` (`417afb29`); freeze `F2_freeze.json` (`86991b35`)], [`skills/f2_sensitivity.py`],
    [Efficiency], [`results/UTRB_efficiency.json` (`24b15d34`)], [`paper1-post-training/benchmark/`],
    [This manuscript's figures], [`data/figure_data.json`], [`scripts/make_figure_data.py`, `make_figures.py`, `make_e1_figure.py`, `make_sensitivity_figure.py`],
    thline,
  ),
  caption: [Result files behind every number in the paper. Paths are relative to the repository root, except the manuscript's own files, which are relative to the manuscript directory. `skills/` is `paper1-post-training/skills/`.],
) <tab:artifacts>

*Internal identifiers.* The repository uses short identifiers for the studies:
- S1 for the tool descriptions;
- S2 for the agent prompts;
- S3 for the transfer study;
- S4 for the 7B self-optimization;
- E2 for GEPA;
- E1 for the confirm3 confirmation;
- F1 / F2 for the data-quality audit and the sensitivity analysis.

The feedback and gate sets are O2m and V2g.

== Registration order

Each study was registered and frozen before any candidate or output existed. The freezes are commits in the project history:

#figure(
  table(
    columns: (auto, 1fr),
    align: left,
    thline,
    table.header([*Study*], [*Freeze commits*]),
    hline,
    [Agent prompts], [`1caa6d6`, re-issued twice before any prompt was saved (`2ccb28d`, `e43f61b`); results `6836f09`],
    [Transfer], [`fed7873`; results `af77e86`],
    [7B self-optimization], [design `e933136`; final prompts frozen before screening `2dd51a2`; results `0857260`],
    [GEPA], [`2b7532c`; frozen prompts before screening `a12ede6`],
    [confirm2], [freeze `b11bfd2`, before any confirm2 output],
    [confirm3], [freeze `9fa4bd5` and amendments `69d1e64`, `8eac185`, before any confirm3 output],
    [Sensitivity analysis], [freeze `4845023` and amendment `8712b4b`, before any sensitivity output],
    thline,
  ),
  caption: [Order of registration and results.],
) <tab:registration>

== Environment and commands

*Hardware and serving.*
- *Training:* LoRA on one NVIDIA RTX 3090 (24 GB).
- *Inference:* vLLM 0.17.1, fp16, prefix caching, greedy decoding with at most 32 new tokens.
- *Models:* Qwen2.5-1.5B-Instruct (revision `989aa79`) and Qwen2.5-7B-Instruct (revision `a09a354`).
- *Frontier model:* Kimi K3.1 through a managed API.

*Statistics and figures.*
- Statistical code is pure Python and NumPy, with fixed bootstrap seeds.
- The figures need matplotlib ≥ 3.8; the PDF is compiled with the `typst` Python package 0.15.2 (`requirements-manuscript.txt`).

*Reproducing the audit and sensitivity analyses.* No model access is needed; the stored predictions are required.
```
PYTHONHASHSEED=0 .venv/bin/python paper1-post-training/skills/f1_audit.py
PYTHONHASHSEED=0 .venv/bin/python paper1-post-training/skills/f1_outcomes.py
.venv/bin/python paper1-post-training/skills/f2_sensitivity.py
```

*Rebuilding the manuscript.*
```
python scripts/make_figure_data.py && python scripts/make_figures.py
python scripts/make_e1_figure.py && python scripts/make_sensitivity_figure.py
python scripts/audit_numbers.py
python -c "import typst; typst.compile('main.typ', output='main.pdf')"
```

== Compute and cost summary

#figure(
  table(
    columns: (1.4fr, 1.6fr),
    align: left,
    thline,
    table.header([*Item*], [*Amount*]),
    hline,
    [SFT (one seed)], [0.35 GPU-h, one RTX 3090],
    [GRPO from base], [0.61 GPU-h (150 steps); 1.21 GPU-h (300 steps)],
    [Hard-negative SFT], [about 0.4 GPU-h],
    [Description and prompt generation (frontier model)], [\$17.63 and \$1.95, estimated from measured tokens at proxy list prices (not billed)],
    [7B self-optimization and GEPA], [no external cost; about 112,000 inference requests (self-optimization) and 5,004 metric calls (GEPA) on a shared 7B service],
    [confirm3 evaluation], [10 arms × 2,200 items × 3 requests; no external cost],
    [Data-quality audit and sensitivity analysis], [CPU only, under two minutes in total],
    thline,
  ),
  caption: [Compute and cost. Frontier-model costs are estimates, not invoices.],
) <tab:compute>

= Configurations <app:config>

== Post-training

- *LoRA:* rank 16, all linear layers.
- *SFT:* 500 steps × batch 16, one epoch over 8,000 rows; learning rate $10^(-4)$ (cosine).
- *GRPO* @shao2024deepseekmath:
  - *Reward:* a verifiable 0/1 decision reward (exact tool or `NO_CALL`).
  - *Rollouts:* groups of 8 rollouts per prompt at temperature 1, 8 prompts per step.
  - *Objective:* clipped objective ($epsilon = 0.2$), k3 KL penalty to the start ($beta = 0.04$), learning rate $10^(-5)$.
  - *Runs:* 150 steps from base; 300 steps in an extended run.
- *SFT→GRPO:* 50 steps from the SFT checkpoint, plus a variant with an offline difficulty-filtered prompt pool.
- *Hard-negative arms:*
  - _hard-negative SFT_ (HN-SFT) on the hard-negative data;
  - a _matched control_ with the same requests and random distractors;
  - a _curriculum_ variant in difficulty order;
  - three GRPO variants started from HN-SFT: uniform sampling, dynamic sampling @yu2025dapo, and label anchoring.

== Input-side studies

*Tool descriptions.*
- *Rewriter:* a frontier model rewrote the descriptions of 200 tools, using error evidence from at least two development requests per tool. After a semantic-preservation check, 169–197 tools were modified per library.
- *Libraries:* L1 structured; L2 generic and length-matched; L3 error-driven, built from categorized development errors.
- *Primary contrast:* L3 vs the original descriptions on the base model.

*Agent prompts.* Five system prompts were generated by the same frontier model:
- P1, structured routing instructions written once from the task definition;
- P2, a generic, length-matched rewrite of P0 (length control);
- P3, a single error-driven rewrite of the whole prompt from categorized development errors;
- P4, a modular routing skill edited by a gated loop: up to 3 rounds × 3 single-module candidates;
- P4-flat, P4's content as one paragraph.

*Gate.* The gate required a gain of at least +0.5 pp joint accuracy on the gate set, with no protected metric degrading by more than 1 pp. Feedback came only from feedback-set errors.

*Transfer.* The six frozen agent prompts were run unchanged on the 7B. Registered interactions compared each prompt's effect on the 7B with its effect on the 1.5B.

*7B self-optimization.* The 7B acted as its own optimizer, at temperature 0.7:
- Q1, a one-shot rewrite from an error report;
- Q2, a concise skill from category counts;
- Q3, a gated iterative editor in the style of reflective prompt evolution: 3 rounds × 3 single-rule candidates, each targeting one of the top error categories, with the same gate;
- Q-Control, a generic rewrite of P0 in Q3's length band.

Two further arms required no generation: P0-Cal (P0 with a development-fitted call threshold) and P3T (the 1.5B error-driven rewrite, transferred).
- *Primary contrast:* Q3 − P0.
- *Critical contrasts:* Q3 − P0-Cal and Q3 − Q-Control.

*GEPA.*
- *Implementation:* the official `gepa` package (0.1.4), with the 7B as reflection model.
- *Budget:* 5,004 metric calls.
- *Selection set:* 300 items of the gate set. The remaining 974 request-disjoint items were reserved for the registered deployability check.
- *Meta-prompt:* one paragraph of the default meta-prompt was replaced by a generality constraint. A content check rejected candidates containing tool names, copied 5-grams, digits or short quoted values.
- *Control:* QC2 is a clean, length-matched generic rewrite of P0, generated by the same model.

== The 7B gated-editor candidates <app:gate>

@tab:s4loop lists the nine candidate rules and their gate-set results.

#figure(
  table(
    columns: (auto, 2.2fr, auto, auto, auto, auto, auto),
    align: (left, left, right, right, right, right, right),
    thline,
    table.header([*Target*], [*Candidate rule (verbatim)*], [*Δ joint*], [*Δ NO_CALL*], [*Δ correct*], [*Δ missed*], [*Gate*]),
    hline,
    [over-calling], ["Only select a tool if it clearly matches the user request."], [+0.31], [+5.62], [−1.60], [+2.46], [fail],
    [over-calling], ["Ensure all listed tools match the request topic and scope."], [+0.24], [+4.73], [−1.39], [+2.35], [fail],
    [over-calling], ["Ensure all selected tools directly match the user request."], [+0.63], [+7.69], [−1.92], [+3.63], [fail],
    [missed calls], ["Consider all tools that could partially match the request before choosing NO_CALL."], [−0.55], [+0.30], [−0.85], [+0.21], [fail],
    [missed calls], ["Consider all provided tools even if a specific answer seems obvious."], [0.00], [−1.18], [+0.43], [−0.64], [fail],
    [missed calls], ["Consider tools that could partially match the request if no exact match is found."], [−0.39], [−0.59], [−0.32], [+0.11], [fail],
    [wrong tool], ["Ensure the chosen tool matches the user's intent and request details."], [+0.16], [+2.96], [−0.85], [+1.28], [fail],
    [wrong tool], ["Ensure the selected tool matches the user's intent and request details."], [+0.24], [+3.25], [−0.85], [+1.39], [fail],
    [wrong tool], ["Ensure the chosen tool matches the user's intent and request type."], [+0.08], [+1.78], [−0.53], [+0.53], [fail],
    thline,
  ),
  caption: [The nine Q3 candidates generated by the 7B, evaluated on the gate set (1,274 items; paired differences vs P0 in pp). Gate: Δ joint ≥ +0.5 and no protected metric worse by more than 1 pp (0.5 pp for invalid outputs). A null edit passes the joint part of the gate about 24 % of the time (paired SE ≈ 0.7 pp), so the gate's protection rests on the protected metrics. #status[Registered procedure; development data.]],
) <tab:s4loop>

= Prompts <app:prompts>

*P0 (default system prompt, 81 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["You are a tool router. You receive a user request and a list of available tools. Decide whether one of the available tools should be called to handle the request. If yes, answer with exactly that tool's name. If none of the tools is appropriate, answer NO_CALL. Do not answer the request, do not explain, and do not write arguments: output only one tool name or NO_CALL."])

*Q1 (7B self-optimized one-shot rewrite, 94 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["Always choose the most precise matching tool. If multiple tools seem suitable, select the one with the closest match. Prioritize exact matches over similar-sounding tools. Only choose NO_CALL if no tool fits the request at all. Avoid tools with broader or narrower scopes than required. Ensure the selected tool's functionality aligns with the request's intent." + protocol sentence])

*Q2 (7B self-optimized concise skill, 70 tokens):*
#block(inset: (left: 1em), text(size: 9pt)["Always choose the most precise fitting tool. If no tool fits, answer NO_CALL. Avoid choosing similar but differently scoped tools. Refrain from selecting unrelated tools. Ensure the answer is exactly one listed tool name or NO_CALL." + protocol sentence])

The description libraries, the remaining agent prompts (P1–P4, P4-flat), the GEPA candidates and QC2 are in the repository (`paper1-post-training/skills/libraries/` and `prompts/`).

= Metric Definitions and Abbreviations <app:metrics>

== Metric definitions

- *Denominators.* Joint accuracy counts all items. NO_CALL accuracy and the unnecessary-call rate count NO_CALL items. Correct tool, wrong tool, missed call and forced choice count tool items.
- *Call rate.* The share of all items with a candidate call.
- *Call-score AUROC.* Computed over all items, with tool items as positives.
- *Fixed / broken counts.* Counts of items whose joint outcome changes from wrong to right, or from right to wrong, between two arms on identical items.
- *Minimum meaningful effect (MME).* +3 pp joint accuracy, fixed in every preregistration.

== Abbreviations

#figure(
  table(
    columns: (auto, 1fr, auto, 1fr),
    align: left,
    thline,
    table.header([*Term*], [*Meaning*], [*Term*], [*Meaning*]),
    hline,
    [AUROC], [area under the ROC curve], [LoRA], [low-rank adaptation],
    [BFCL], [Berkeley Function-Calling Leaderboard], [MME], [minimum meaningful effect (+3 pp)],
    [BM25], [lexical ranking function], [NO_CALL], [the router abstains: no tool is called],
    [CI], [95 % bootstrap confidence interval], [pp], [percentage points],
    [GEPA], [genetic-Pareto reflective prompt evolution], [SFT], [supervised fine-tuning],
    [GRPO], [group relative policy optimization], [TOST], [two one-sided tests (equivalence)],
    [HN-SFT], [SFT on hard-negative data], [UTRB-v1], [Unified Tool Routing Benchmark (development)],
    [$K$], [number of candidate tools per item], [$S$, $S^*$], [call score (top-20 / exact)],
    [KL], [Kullback–Leibler divergence], [$tau$], [call threshold],
    thline,
  ),
  caption: [Abbreviations and notation. Arm labels (P0–P4, P3T, Q1–Q3, QC2, L1–L3, P0-Cal) are defined in @tab:arms.],
) <tab:abbrev>

= Supplementary Figures <app:figures>

#figure(
  placement: none,
  image("../figures/fig7_accuracy_cost_latency.svg", width: 100%),
  caption: [UTRB-v1 joint accuracy versus estimated serving cost and p50 latency.
  - *Cost.* The local 1.5B models assume \$0.50 per GPU-hour at 30 % utilization. The frontier model's cost is measured tokens times a proxy list price, not an invoice.
  - *Latency.* Latencies come from different hardware and load (local 1.5B: 48 concurrent requests; 7B: shared service; frontier model: API at concurrency 4) and are not normalized.

  #status[Descriptive.]],
) <fig:cost>

#figure(
  placement: none,
  image("../figures/fig8_candidate_scaling.svg", width: 100%),
  caption: [Joint accuracy by candidate count $K$ on UTRB-v1 (568 items per $K$) and confirm2 (609 items per $K$). The same requests appear at every $K$ within a set. Single run per router. #status[Descriptive.]],
) <fig:scaling>
