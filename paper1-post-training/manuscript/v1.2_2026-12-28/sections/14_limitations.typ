#import "../lib.typ": *
= Limitations <sec:limitations>

== Labels and data

- *No independent human label validation.* All ground-truth labels are rule-derived: dataset annotations, checked gold removal and mined distractors. The research owner decided not to conduct human annotation or human label review. Ambiguity and density annotations are automatic.
- *Automated checks do not resolve semantic ambiguity.* The data-quality audit (@sec:audit) establishes structural correctness and independence from the evaluated checkpoints. It does not establish that the rule-derived gold is the decision a human would make. Its heuristics flag 11–22 % of tool requests as possibly debatable, and they cannot detect, for example, two tools that do the same thing.
- *Which claims depend on labels.*
  - *Paired contrasts on identical items:* the input-side nulls and SFT − base are robust to random label noise (@sec:robustness).
  - *Label-dependent results:* the small SFT − 7B difference on confirm3 and all absolute NO_CALL levels. Targeted errors on 2–4 % of confirm3 requests could also lift an input-side upper bound to the minimum meaningful effect.
- *Familiar-tool advantage.* Every confirm3 tool request is a seen-tool request, and 191 of 220 have a gold tool that occurs in SFT's training data. This favours the post-trained arms, especially against the 7B.
- *Historical exposure.*
  - *Within the project:* confirm3 is independent of every evaluated checkpoint's training data and of every prompt-optimizer input. Its tool requests nevertheless come from the archived pool that earlier-project SFT data were drawn from, and its NO_CALL requests from public irrelevance rows used in an early evaluation. These exposures cannot be removed by exclusion.
  - *Pre-training:* all sources are public, and whether they appear in the routers' pre-training data is unknown.
- *Construction differences.* The evaluation sets differ in NO_CALL construction, source dataset, language mix and tool familiarity at once. Our account of the threshold reversal is therefore a hypothesis.

== Evidence status

- *Repeated inspection of UTRB-v1.* UTRB-v1 is a development-era benchmark that we inspected repeatedly. All input-side screening results and the cross-method UTRB-v1 comparison are screening or descriptive, not confirmatory.
- *Confirm3 covers only the preselected arms.* It confirmed the input-side null for six arms. The other screened variants, and the description and prompt arms on the SFT checkpoint, have screening evidence only.
- *Confirm3 is spent.* It was evaluated once, with one complete pass per arm. Two technical interruptions occurred before any row was persisted, and both were fixed by registered amendments that changed no arm, prompt, threshold or analysis. No further method can be evaluated on it.
- *The sensitivity analyses are post hoc.* They were specified before they were run, but after the registered results were known. They are exploratory, their intervals are uncorrected, and the oracle thresholds are optimistic by construction.

== Optimizers and controls

- *The GEPA reflection-template defect.* The registered meta-prompt's replacement paragraph mentioned "a fixed final sentence … appended automatically". Every accepted candidate then instructed the router to append a sentence, adding +0.4 to +1.2 pp invalid outputs.
- *GEPA's limited configuration.* GEPA was run with one seed and with the 7B, a limited-capability model, as its own reflection model.
- *GEPA's selected prompt equals P0.* Its registered confirm3 contrast is zero by construction. The result bounds this configuration, not GEPA. A corrected template, a stronger reflection model and more seeds are untested.
- *Self-optimization.* The 7B was its own optimizer, at temperature 0.7 with one seed per candidate. The description and agent-prompt studies used a single frontier model as generator.
- *Not evaluated:* MIPRO, TextGrad, OPRO and stronger frontier optimizers for the 7B. The exclusion was budget-driven and documented before the runs. Our null results bound the optimizers we tested, not prompt optimization in general.
- *Non-independent variants.* The 26 screened variants share items, baselines and generators. Two gated arms accepted no edit (P4 = P1; Q3 = P0).
- *A flawed control.* The 7B generic-rewrite control contains a duplicated protocol sentence.
- *An imprecise gate.* The validation gate has a paired SE of about 0.7 pp against a +0.5 pp threshold, so a null edit passes its joint criterion about 24 % of the time.

== Models and measurement

- *Single model family.* We used one model family (Qwen2.5).
- *Limited model sizes.* We used two sizes (1.5B and 7B). These do not identify a causal effect of model size. A second family was not run.
- *Post-training breadth.* Post-training used LoRA with one recipe per method. Only SFT and GRPO from base have three seeds, and GRPO used one binary reward.
- *Truncated call score.* Call-score analyses before the 7B self-optimization study used a top-20 approximation that is truncated on 35–45 % of 7B items.
- *Lexical shortcut.* The Paper-1 confirm split is lexically easy: a BM25 shortcut solves most of its standard items.

== Costs and runs

- *Estimated rather than billed frontier-model costs.* The frontier model's costs are estimated from measured tokens and a proxy list price; they are not billing records. Local costs assume a GPU price and utilization.
- *Non-normalized hardware latency.* Latency comparisons come from different hardware, loads and services and are not normalized.
- *Single frontier run.* The frontier model was run once, non-deterministically, with joint routing only: no forced choice and no call scores.

== Scope

We evaluate a single routing decision. Parameter generation, tool execution, multi-step planning and multi-agent orchestration were not evaluated.
