#import "../lib.typ": *
= Limitations <sec:limitations>

*Evidence status.*
- *UTRB-v1 is a development-era benchmark that we inspected repeatedly.* All input-side results (S1–S4) and the cross-method UTRB-v1 comparison are screening or descriptive, not confirmatory.
- *confirm3, built for the prompt studies, remains sealed and unevaluated.* No input-side conclusion has independent confirmation.
- *The independent confirmations concern post-training and capability contrasts only:* the Paper-1 confirm split and confirm2.

*Number and independence of variants.*
- *Not 26 experiments.* The input-side studies screened 26 description or prompt variants. These are not 26 independent experiments: variants share items, baselines, generators and, in several cases, content.
- *S2:* the gated modular skill accepted no edit and is byte-identical to the structured-instruction prompt (P4 = P1).
- *S4:* the gated iterative arm accepted none of nine candidates and is identical to P0 (Q3 = P0). It is not a successfully optimized prompt, and its primary contrast measures run-to-run repeatability.

*Optimizers.*
- *S4 used Qwen2.5-7B as its own optimizer,* at temperature 0.7 with one seed per candidate. S1 and S2 used a single frontier model as generator.
- *Not evaluated:* GEPA and other established optimizers (for example MIPRO, TextGrad or OPRO), and stronger frontier optimizers in S4. Their exclusion was budget-driven and documented before the runs.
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
- *Cost.* The frontier model's cost is estimated from measured tokens and a proxy list price; it is not billing. Local costs assume a GPU price and utilisation.
- *Latency.* Latencies come from different hardware, loads and services and are not hardware-normalised.
- *Frontier run.* The frontier model was run once, non-deterministically, with joint routing only: no forced choice and no call scores.

*Scope.* We evaluate a single routing decision. Parameter generation, tool execution, multi-step planning and multi-agent orchestration were not evaluated.
