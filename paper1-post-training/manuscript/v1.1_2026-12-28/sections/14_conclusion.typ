#import "../lib.typ": *
= Conclusion <sec:conclusion>

We compared tool-description optimization, agent-side prompt optimization and model post-training for single-decision tool routing, on identical items and with controls that separate call propensity from tool discrimination.
- *Input-side optimization.* It did not improve routing in five preregistered screening studies, including an established reflective optimizer in one configuration. On an independent sealed set, evaluated once, every preselected input-side arm was a confirmed null, with every upper bound below the minimum meaningful effect. Where prompts changed abstention, a threshold on the unmodified model's own call score did the same.
- *Model capability.* It made a model robust to added instructions but did not make those instructions useful. A model optimizing its own prompt reproduced the threshold-shift pattern.
- *Post-training.* It was the lever that changed what the model could discriminate. SFT gave large gains, replicated on two independent sets (+16.4 and +16.2 pp), and it beat GRPO at matched compute because the binary reward saturates. GRPO after SFT moved only the call decision.
- *Abstention.* Gains in abstention proved construction-specific. The clearest development gain reversed on an independent set, and frozen call thresholds helped, did nothing or hurt depending on the NO_CALL construction.
- *Scale.* On the newest set the fine-tuned 1.5B router exceeded the prompted 7B by a small margin on seen tools. That is not a general ranking.

*Bounds on these conclusions:* one task, one model family, the optimizers we tested (GEPA in a single configuration with a known template defect), and rule-derived labels.

*Open steps:*
- *A targeted human label audit:* about 200 confirm3 requests, covering every item on which the fine-tuned router and the 7B disagree, the flagged ambiguous items and a random NO_CALL sample. The small cross-scale difference and the absolute NO_CALL levels depend on these labels; the paired input-side nulls and the SFT gain largely do not.
- *A second model family.*
- *Stronger or corrected prompt optimizers,* evaluated on fresh sealed data.
