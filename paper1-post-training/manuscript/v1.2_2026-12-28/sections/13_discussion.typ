#import "../lib.typ": *
= Discussion <sec:discussion>

== What each lever changed

The clearest pattern in our data is a division of labour:
- *Input-side optimization* (rewritten descriptions, rewritten instructions and gated skill edits) moved the call threshold of a fixed model, or redistributed its choices towards the tools whose text changed. It did not improve the model's ability to separate call from no-call, or to pick the right tool.
- *Post-training* did change those abilities. SFT changed discrimination; hard-negative training changed the call score.
- *Larger capability* made the model robust to added instructions without making those instructions useful.

The division held on independent data and under the sensitivity analyses. On confirm3 none of the preselected input-side arms improved forced choice or reached the minimum meaningful effect, and SFT's gain was again a discrimination gain that no threshold on the base model could reproduce (@sec:robustness).

*Consequence for evaluation.* A calibrated threshold on the unmodified model is therefore a strong baseline for input-side interventions. A propensity shift, unlike a discrimination gain, also changes sign with the share of NO_CALL items. We recommend that any study claiming a prompt-level improvement in abstention report forced choice and a matched-call-rate comparison, and state the NO_CALL share of its evaluation.

== Why prompts did not help here

Three properties of the task plausibly limit what a static prompt can do:
+ *Little room in the instruction.* Routing is already fully specified by a short instruction, so there is little task knowledge left to add.
+ *The failures are not instruction-shaped.* The remaining failures are either discrimination among near-duplicate tools, which needs model knowledge, or an abstention boundary that depends on the dataset's convention.
+ *Small models are fragile to added text.* For the 1.5B, generic added text alone (the length control) degraded tool selection.

These are hypotheses consistent with our evidence, not tested mechanisms. They agree with concurrent findings:
- fine-tuning overtakes prompt optimization for small models on narrow tasks @spiegelhalter2026finetuning;
- reflective-optimization gains on validation data can reverse on held-out data @giummarra2026reflective.

*GEPA in context.* GEPA, run in one configuration with a 7B reflection model and a template defect, did not change this picture. Its selection-set gain reversed on held-out data, and its registered arm was the seed prompt. A stronger optimizer, a corrected meta-prompt, or a task with more instruction-shaped failure modes (for example multi-step policies or domain constraints) could behave differently. Reflective optimizers have reported large gains on other tasks @agrawal2026gepa, and optimizer choice alone can move tool-description results by several points @bodner2026decision.

== Abstention is a construction-dependent target

The reversal of the hard-negative result, and the frozen threshold that helped on one sealed set and hurt on another, are warnings for tool-use abstention benchmarks. What counts as "no tool applies" differs between:
- datasets whose NO_CALL rows are genuinely irrelevant and offer no related tools;
- datasets that offer the source's own unsuitable tools;
- datasets where plausible-looking tools are mined;
- datasets where the gold tool was removed.

A model can learn one convention and over-apply it to another. We recommend evaluating abstention on more than one construction, and reporting NO_CALL accuracy, forced choice and the NO_CALL share separately.

== Small post-trained routers versus larger models

*Against the 7B:*
- *confirm2:* the post-trained 1.5B router was not detectably different from the 7B or from the frontier model on joint accuracy.
- *confirm3:* it at least matched the prompted 7B. The registered difference (+2.7 pp) rested on tool items whose gold tools SFT had been trained on, and it did not survive their exclusion.

*How to read this:* the evidence supports "a fine-tuned 1.5B router can match a prompted 7B on this task, on familiar tools". It does not support "a 1.5B router beats a 7B router".

*Against the frontier model.* It selected tools far better (correct tool 95.6 vs 88.0 % on confirm2) but abstained less. Where selection among many near-duplicates matters most, the larger model's advantage is real.

== Operational trade-offs

*Training cost* (@tab:compute). All post-training ran on one consumer GPU: SFT 0.35 GPU-h, GRPO from base 0.61 GPU-h (150 steps), and hard-negative SFT about 0.4 GPU-h. At matched GPU time SFT was more accurate (@tab:replication).

*Input-side cost.* Input-side optimization needed no training.
- *Generation:* the frontier-model generators cost \$17.63 and \$1.95 at proxy list prices, and the 7B self-optimization had no API cost.
- *Evaluation load:* the 7B study still issued about 112,000 inference requests to evaluate its candidates.

*Serving.* Serving a post-trained 1.5B router was estimated at about \$0.02 per 1,000 decisions on an owned GPU, against about \$7.50 for the frontier model at proxy prices (@fig:cost).
- *Not billed:* these are estimates, not invoices.
- *Not normalized:* latencies come from different hardware and loads.
- *What they support:* an order-of-magnitude statement only.

*Regressions.* Input-side changes introduced as many errors as they fixed. Hard-negative training introduced many missed calls (18.7 % on UTRB-v1, 28.2 % on confirm2), which a deployment that values recall of tool calls would weigh heavily.

*Candidate count.* All local routers degraded as the number of candidates grew (@fig:scaling): SFT fell from 89.8 to 73.4 % between $K = 5$ and $K = 100$ on confirm2. Retrieval to a shortlist is a plausible remedy that we did not test.

== Implications for practitioners

These implications hold within the scope of this study:
+ *Start from a calibrated threshold on the deployed model.* Measure any prompt change against it, with forced choice and a matched call rate.
+ *Treat agent-instruction changes as model-specific.* A prompt that is harmless on one checkpoint can hurt another.
+ *If tool discrimination is the bottleneck, use SFT.* Plain SFT on routing data was the most cost-effective lever we found. GRPO with a binary reward added little once the policy was accurate.
+ *Validate abstention on the NO_CALL construction that matches the deployment,* and expect a threshold tuned on one construction not to transfer.
