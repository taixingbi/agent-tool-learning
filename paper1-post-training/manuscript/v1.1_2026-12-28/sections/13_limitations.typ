#import "../lib.typ": *
= Limitations <sec:limitations>

*Evidence status.*
- *UTRB-v1 is a development-era benchmark that we inspected repeatedly.* All input-side screening results (S1–S4, E2) and the cross-method UTRB-v1 comparison are screening or descriptive, not confirmatory.
- *confirm3 covers only the preselected arms.* It confirmed the input-side null for six arms: 7B Q2, P3T, QC2 and P0-Cal, and 1.5B L3 and P3. The other screened variants, and the S1 / S2 arms on the SFT and GRPO checkpoints, have screening evidence only.
- *confirm3 is independent but not globally untouched.* It is independent of every evaluated checkpoint's training data and of every prompt-optimizer input (0 overlap on six checks). But its tool requests come from the archived pool that earlier SFT data were drawn from, and its NO_CALL requests from a dataset row pool used in an early evaluation. All its tool requests are seen-tool, and 191 of 220 have a gold tool from SFT's training data. This favours the post-trained arms in its SFT contrasts, especially SFT − 7B.
- *One evaluation, two technical interruptions.* confirm3 was evaluated once, with one complete pass per arm. Two technical interruptions occurred before any row was persisted: a thread-unsafe import on the 7B, and GPU memory exhaustion on the 1.5B server. Both were fixed by registered amendments that changed no arm, prompt, threshold or analysis.

*Number and independence of variants.*
- *Not 26 experiments.* The input-side studies screened 26 description or prompt variants. These are not 26 independent experiments: variants share items, baselines, generators and, in several cases, content.
- *S2:* the gated modular skill accepted no edit and is byte-identical to the structured-instruction prompt (P4 = P1).
- *S4:* the gated iterative arm accepted none of nine candidates and is identical to P0 (Q3 = P0). It is not a successfully optimized prompt, and its primary contrast measures run-to-run repeatability.

*Optimizers.*
- *S4 used Qwen2.5-7B as its own optimizer,* at temperature 0.7 with one seed per candidate. S1 and S2 used a single frontier model as generator.
- *GEPA was run in one configuration only.* That is one seed, the 7B as its own reflection model, and a registered meta-prompt.
  - *Template defect:* the meta-prompt's replacement paragraph mentioned "a fixed final sentence … appended automatically", and every accepted candidate then instructed the router to append a sentence (invalid outputs +0.4 to +1.2 pp).
  - *Untested:* a corrected template, a stronger reflection model and more seeds.
  - *Scope of the result:* the E2 NO-GO bounds this configuration, not GEPA. GEPA's registered arm was the seed prompt, so its confirm3 contrast is zero by construction.
- *Not evaluated:* MIPRO, TextGrad, OPRO and stronger frontier optimizers in S4. Their exclusion was budget-driven and documented before the runs.
- *Our null results bound the optimizers we tested,* not prompt optimization in general. Optimizer choice is known to matter for tool descriptions @bodner2026decision.

*Controls and gates.*
- *Flawed control.* The S4 generic-rewrite control contains a duplicated protocol sentence, a generation flaw that the registered content checks did not detect. Contrasts against it include that duplication.
- *Imprecise gate.* The S2/S4 validation gate has limited statistical precision: the paired SE is about 0.7 pp against a +0.5 pp threshold, so a null edit passes the joint criterion about 24 % of the time. Its decisions rested on the protected metrics.
- *Distribution shift.* The optimization and gate sets draw NO_CALL items from genuine irrelevance rows, whereas UTRB-v1 uses request-matched plausible tools. Candidates were therefore selected on a different NO_CALL distribution from the one they were screened on.

*Models and causality.*
- *Model coverage.* We used one model family (Qwen2.5) and two sizes. The 1.5B and 7B checkpoints do not identify a causal effect of model size.
- *Seeds.* Post-training used LoRA with one recipe per method. Only SFT and GRPO from base have three seeds.
- *Untested replication.* A second model family was planned but not run.

*Measurement.*
- *Truncated call score.* Call-score analyses before S4 used a top-20 approximation that is truncated on many 7B items (35–45 %). S4 introduced an exact full-vocabulary score; earlier S2/S3 AUROC values are partly a ranking by P(call).
- *Hard-negative scope.* Hard-negative training's advantage on UTRB-v1 did not generalize to confirm2. Most of its apparent gains concern NO_CALL rather than forced-choice discrimination, which it did not improve.
- *Shortcut.* The Paper-1 split is lexically easy: a BM25 shortcut solves most standard items.

*Labels, costs and runs.*
- *Labels.* All labels are rule-derived (dataset annotations, checked gold removal, mined distractors) and have not been independently validated by humans. Ambiguity and density annotations are automatic.
  - *Robust claims:* paired contrasts on identical items (the input-side nulls, SFT − base) are robust to label noise unless the noise correlates with the arm.
  - *Label-dependent claims:* the small confirm3 SFT − 7B difference (decided by 196 disagreement items) and all absolute NO_CALL levels.
  - *Proposed check:* a targeted human audit of those items, not performed (@sec:conclusion).
- *Cost.* The frontier model's cost is estimated from measured tokens and a proxy list price; it is not billing. Local costs assume a GPU price and utilisation.
- *Latency.* Latencies come from different hardware, loads and services and are not hardware-normalised.
- *Frontier run.* The frontier model was run once, non-deterministically, with joint routing only: no forced choice and no call scores.

*Scope.* We evaluate a single routing decision. Parameter generation, tool execution, multi-step planning and multi-agent orchestration were not evaluated.
