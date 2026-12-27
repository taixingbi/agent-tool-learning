#import "../lib.typ": *
= Discussion <sec:discussion>

*What each lever changed.* The clearest pattern in our data is a division of labour:
- *Input-side optimization* — rewritten descriptions, instructions and gated skill edits — moved the call threshold of a fixed model, or redistributed its choices towards the tools whose text changed. It did not improve the model's ability to separate call from no-call, or to pick the right tool.
- *Post-training* did change those abilities. SFT changed discrimination; hard-negative training changed the call score.
- *Larger capability* made the model robust to added instructions without making those instructions useful.

This explains why a calibrated threshold on the unmodified model is a strong baseline for input-side interventions. It is also why we recommend that any study claiming a prompt-level improvement in abstention report a matched-call-rate comparison.

*Why prompts did not help here.* Three properties of the task plausibly limit what a static prompt can do:
+ *Little room in the instruction.* Routing is already fully specified by a short instruction, so there is little task knowledge left to add.
+ *The failures are not instruction-shaped.* The failures that remain are either discrimination among near-duplicate tools, which needs model knowledge, or an abstention boundary that depends on the dataset's convention.
+ *Small models are fragile to added text.* For the 1.5B, generic added text alone (the length control) degraded tool selection.

These are hypotheses consistent with our evidence, not tested mechanisms. They agree with concurrent findings:
- fine-tuning overtakes prompt optimization for small models on narrow tasks @spiegelhalter2026finetuning;
- reflective-optimization gains on validation data can reverse on held-out data @giummarra2026reflective.

A stronger optimizer, or a task with more instruction-shaped failure modes (for example multi-step policies or domain constraints), could behave differently. Reflective optimizers have reported large gains on other tasks @agrawal2026gepa, and optimizer choice alone can move tool-description results by several points @bodner2026decision.

*Abstention is a construction-dependent target.* The reversal of the hard-negative result is a warning for tool-use abstention benchmarks more broadly. What counts as "no tool applies" differs between:
- datasets whose NO_CALL rows are genuinely irrelevant;
- datasets where plausible-looking tools are offered;
- datasets where the gold tool was removed.

A model can learn one convention and over-apply it to another. We recommend evaluating abstention on more than one construction, and reporting NO_CALL and forced-choice accuracy separately.

*Small post-trained routers versus larger models.* On the sealed confirmation set the post-trained 1.5B router was not detectably different from the 7B or the frontier model on joint accuracy, at a much lower estimated serving cost. This is a statement about one task, one model family and one set. It is not equivalence, and it is not a general ranking. The frontier model selected tools far better, and the 1.5B router degraded faster with the number of candidates on the development benchmark. Where tool selection among many near-duplicates matters most, the larger model's advantage is real.

*Implications for practitioners* (within the scope of this study):
+ *Start from a calibrated threshold on the deployed model.* Measure any prompt change against it.
+ *Treat agent-instruction changes as model-specific.* A prompt that is harmless on one checkpoint can hurt another.
+ *If tool discrimination is the bottleneck, plain SFT on routing data is the most cost-effective lever we found.* GRPO with a binary reward adds little once the policy is accurate.
+ *Validate abstention behaviour on the NO_CALL construction that matches the deployment.*
