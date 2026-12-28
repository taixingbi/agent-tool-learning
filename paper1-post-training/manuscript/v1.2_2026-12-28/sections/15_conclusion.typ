#import "../lib.typ": *
= Conclusion <sec:conclusion>

We compared tool-description optimization, agent-side prompt optimization and model post-training for single-decision tool routing, on identical items and with controls that separate call propensity from tool discrimination.

*Input-side optimization.*
- *Screening:* in five preregistered screening studies no input-side variant improved routing, including an established reflective optimizer in one configuration.
- *Confirmation:* on an independent sealed set, evaluated once, none of the six preselected arms reached the minimum meaningful effect, and none improved discrimination.
- *Mechanism:* where these arms changed abstention, a threshold on the unmodified model's own call score did the same. Their effect on joint accuracy is therefore a propensity effect, whose sign depends on how many NO_CALL items the evaluation contains.

*Post-training.*
- *SFT:* it changed what the model could discriminate. Its gains replicated on two independent sets (+16.4 and +16.2 pp) and survived ambiguity exclusions, exposure exclusions and hypothetical label noise of up to 20 %. No threshold on the base model came close.
- *GRPO:* SFT beat GRPO at matched compute, and GRPO after SFT moved only the call decision, consistent with saturation of the binary reward.

*Abstention.* Abstention results proved construction-specific. The clearest development gain reversed on an independent set, and a frozen threshold helped on one sealed set and hurt on another, in line with documented differences in the NO_CALL items.

*Scale.* On the newest set the fine-tuned 1.5B router at least matched the prompted 7B. Its small registered advantage depended on tools seen in training and on a few labels, so we do not claim that the smaller model is better.

*Bounds.* These conclusions hold for:
- one task (single-decision routing);
- one model family and two sizes;
- the optimizers we tested, with GEPA in a single configuration with a known template defect;
- rule-derived labels without human validation.

*Further work.* Several steps would strengthen these conclusions; none is part of this paper:
- a second model family;
- stronger or corrected prompt optimizers, evaluated on fresh sealed data with unseen tools;
- an abstention evaluation that varies NO_CALL construction while holding the source fixed.
