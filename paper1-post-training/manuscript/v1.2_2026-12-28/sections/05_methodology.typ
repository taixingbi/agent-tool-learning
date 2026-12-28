#import "../lib.typ": *
= Experimental Methodology <sec:method>

== Routers, prompts and inference

*Routers.*
- *Local routers:* Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct @qwen2024qwen25, served with vLLM @kwon2023vllm in fp16 with prefix caching. The two checkpoints share a tokenizer and chat template, so identical prompts give identical model inputs.
- *Frontier baseline:* Kimi K3.1 @kimiteam2026k3#footnote[Accessed through a managed cloud API. No technical report specific to K3.1 exists; we cite the K3 family report.] through a managed API. Greedy decoding cannot be enforced there and no log-probabilities are exposed, so this model has joint-routing results only, from a single non-deterministic run.
- *Retrieval and lexical baselines:* random, keyword overlap, BM25, bge-m3 and a supervised two-stage logistic-regression router.

*Default prompt (P0).*
- *System message:* an 81-token instruction to output exactly one tool name or `NO_CALL` (@app:prompts).
- *User message:* the request followed by the candidate list (name and description, in a fixed order).
- *Decoding:* greedy, at most 32 new tokens.

*Requests per item.* Each item receives up to three requests:
+ greedy generation, with top-20 first-token log-probabilities;
+ forced choice by constrained decoding over the candidate names (tool items);
+ in the 7B self-optimization study and the independent confirmation, the exact log-probability of the `NO_CALL` first token, read from prompt log-probabilities.

== Post-training (1.5B)

All post-training uses LoRA (low-rank adaptation) @hu2022lora on Qwen2.5-1.5B-Instruct and one consumer GPU. The full configurations are in @app:config.
- *SFT:* one epoch over the 8,000-row training split (about 0.35 GPU-hours).
- *GRPO (group relative policy optimization)* @shao2024deepseekmath: a verifiable 0/1 decision reward, groups of 8 rollouts per prompt, and a KL penalty to the start, for 150 steps from the base model (300 in an extended run).
- *SFT→GRPO:* 50 GRPO steps from the SFT checkpoint, with and without an offline difficulty-filtered prompt pool.
- *Hard-negative arms:* SFT on the hard-negative data (HN-SFT), a matched control with random distractors, a curriculum variant, and three GRPO variants started from HN-SFT (uniform sampling, dynamic sampling @yu2025dapo, and label anchoring).
- *Calibrated variants:* SFT and HN-SFT with call thresholds fitted on development data.

Seeds 42 / 43 / 44 exist for SFT and GRPO from base; every other arm has one seed.

== Input-side optimization studies <sec:input-methods>

Five studies optimized what the model _reads_ while keeping its weights fixed (@tab:arms). Each was preregistered before any candidate or output existed. The preregistration fixed:
- the arms;
- the primary and critical contrasts;
- a minimum meaningful effect (MME) of +3 pp joint accuracy;
- protected-metric tolerances;
- an outcome mapping.

Each was then screened on UTRB-v1.
- *Feedback and gate sets.* Optimizers saw only errors on a separate feedback set (2,026 items).
- *Gate rule.* Gated loops accepted an edit only if it gained at least +0.5 pp joint accuracy on a separate gate set (1,274 items) with no protected metric degrading by more than 1 pp.

#figure(
  table(
    columns: (auto, 1.25fr, 2.2fr),
    align: (left, left, left),
    thline,
    table.header([*Study*], [*Router*], [*Arms (notation used in tables)*]),
    hline,
    [Tool descriptions], [1.5B base and SFT], [original descriptions; structured (L1), generic length-matched (L2) and error-driven (L3) rewrites of 200 frequently implicated tools by a frontier model],
    [Agent prompts], [1.5B base and SFT], [P0 default; P1 structured instructions; P2 generic length-matched rewrite of P0; P3 error-driven rewrite; P4 gated modular skill (no edit accepted, so P4 = P1); P4-flat],
    [Transfer], [7B], [the six frozen agent-prompt arms, unchanged; P3T denotes P3 transferred to the 7B],
    [7B self-optimization], [7B], [Q1 one-shot self-rewrite; Q2 self-optimized concise skill; Q3 gated iterative editor (no edit accepted, so Q3 = P0); Q-Control generic rewrite; P0-Cal, P0 with a development-fitted threshold],
    [GEPA], [7B], [GEPA @agrawal2026gepa with a 7B reflection model, 5,004 metric calls; registered arm = GEPA's held-out-validated choice (the seed, P0); GEPA-native = GEPA's own choice; QC2 a clean length-matched control],
    thline,
  ),
  caption: [The five input-side studies and their arms. All prompts other than P0 were generated, not hand-written. Generation details, gates and the GEPA configuration are in @app:config. #status[Registered screening on UTRB-v1.]],
) <tab:arms>

Abbreviations and notation are collected in @tab:abbrev.

*Preselection for confirmation.* After screening, six input-side arms were frozen for the independent confirmation on confirm3:
- 7B Q2, P3T, QC2 and P0-Cal;
- the 1.5B base with L3 descriptions and with the P3 prompt.

They were fixed in the confirmation's preregistration, before confirm3 was opened:
- the description study's primary arm (L3);
- the error-driven agent prompt (P3), which was also the transferred prompt;
- the arm with the largest screening point estimate in the transfer study (P3T) and in the 7B self-optimization study (Q2);
- the GEPA study's clean length-matched control (QC2);
- the calibrated reference (P0-Cal).

GEPA's registered arm is P0, so its confirm3 contrast is zero by construction; GEPA-native is reported descriptively.

== Statistics and evidence status <sec:stats>

*Uncertainty.* Every interval is a 95 % percentile interval from a paired bootstrap @efron1979bootstrap @field2007clustered. On UTRB-v1, confirm2 and confirm3 it is request-clustered: the five $K$-variants of a request are resampled together. UTRB-v1 analyses use 4,000 resamples; confirm2 and confirm3 use 10,000. On the Paper-1 confirm split every item is a distinct request (4,000 resamples). Paired differences are always computed on identical items.

*Multiplicity.* Registered contrast families use Holm's step-down correction @holm1979simple: 7 contrasts in the agent-prompt study, 9 in the transfer study, 8 in the self-optimization study, 6 in the GEPA study, 5 on confirm2 and 9 on confirm3. Subgroup and sensitivity analyses are uncorrected and descriptive.

*Decision rules on confirm3 (preregistered).*
- *Confirmed null:* the 95 % upper bound is below the +3 pp MME.
- *Confirmed positive:* Δ ≥ +3 pp, CI > 0, Holm p < 0.05, protected metrics within 2 pp, and a gain over the calibrated reference.
- *Inconclusive:* otherwise. An inconclusive result is never reported as a null.
- *Post-training and cross-model contrasts:* reported as "difference detected" or "not detected", never as equivalence.

*Evidence classes.* We distinguish five classes throughout (@tab:status). The post hoc sensitivity analyses of @sec:robustness were specified, and their code hashed, before they were run. They are nonetheless exploratory: the registered results remain primary.

#figure(
  table(
    columns: (auto, 1fr, 1.2fr),
    align: left,
    thline,
    table.header([*Class*], [*Results*], [*What it supports*]),
    hline,
    [Independent confirmation], [Paper-1 confirm: SFT vs base, GRPO vs base, SFT vs GRPO (3 seeds), compute- and exposure-matched contrasts, SFT→GRPO equivalence. confirm2: 5 registered contrasts. confirm3: 9 registered contrasts covering six input-side arms, SFT and the 7B], [directional claims on held-out data from the same source distribution],
    [Registered screening], [registered contrasts of the five input-side studies on UTRB-v1], [decisions to stop or continue a line of work; not confirmatory effect sizes],
    [Exploratory / diagnostic], [hard-negative and GRPO-variant pilots, matched-call-rate analyses of post-training, subgroup and error analyses], [mechanism hypotheses],
    [Post hoc sensitivity], [automated data-quality audit; exclusion, label-noise, decomposition and oracle-threshold analyses on stored predictions (@sec:robustness)], [robustness of registered conclusions; not new effect estimates],
    [Descriptive / historical], [frontier-model runs, cross-study tables, efficiency and cost estimates], [context; never ranked across sets],
    thline,
  ),
  caption: [Evidence classes used in this paper. The claim-to-evidence matrix in the supplementary material assigns every claim to one class.],
) <tab:status>
