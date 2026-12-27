#import "../lib.typ": *
= Conclusion <sec:conclusion>

We compared tool-description optimization, agent-side prompt optimization and model post-training for single-decision tool routing, on identical items and with controls that separate call propensity from tool discrimination.
- *Input-side optimization.* In four preregistered screening studies, it did not improve routing. Where it changed abstention, a threshold on the unmodified model's own call score did the same.
- *Model capability.* It made a model robust to added instructions but did not make those instructions useful. A model optimizing its own prompt reproduced the threshold-shift pattern.
- *Post-training.* It was the lever that changed what the model could discriminate. SFT gave large, replicated and independently confirmed gains, and it beat GRPO at matched compute because the binary reward saturates.
- *Abstention.* Gains in abstention proved construction-specific: the clearest development gain reversed on an independent set.

These conclusions are bounded by one task, one model family, the optimizers we tested and a development-era screening benchmark. The most important open steps are evaluating the input-side conclusions on the sealed confirmation set, testing an established prompt optimizer, and validating the rule-derived labels with targeted human annotation.
