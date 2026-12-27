# S2 — Research gap analysis: agent-side routing optimization

**Decision:** D-098. The analysis is based on the [verified review](S2_agent_prompt_literature_review.md) and the project's own evidence (P1-E, D-094 / D-095, S1).

## 1. What already exists, so no mechanism novelty is claimed

| Element of the S2 plan | Closest existing work |
|---|---|
| Optimizing a frozen agent's **system prompt** for tool use | PRISM (2609.05736), Reinforced Agent (2604.27233), MAS-PromptBench (2606.23664), AvaTaR, SPRIG, MetaSPO |
| Error-driven decision rules for confusable choices, single vs iterative | ERGO (2607.20497), ProTeGi, PromptAgent, ETGPO; A Single Rewrite Suffices (2606.30775) |
| A versioned skill document with a strict held-out gate, rollback and transfer | SkillOpt (2605.23904), SRT, EvoSkillQA, ACE |
| Prompt-only abstention instructions | When2Tool (2605.09252): **mostly propensity shifts**, including Qwen3-1.7B; MetaTool; AbstentionBench |
| Prompt optimization vs / with post-training | Spiegelhalter (2612.05231: LoRA beats GEPA on Qwen3 ≤ 4B), BetterTogether, mmGRPO, Training-Free GRPO |
| Cross-model transfer and upgrades | SPRIG, SkillOpt, Chess APO (often harmful), MAPO / PromptBridge, MUSCLE |

## 2. Gaps that remain defensible (empirical; stated cautiously)

| # | Gap | Why it is still open | Risk |
|---|---|---|---|
| **G1** | A **controlled comparison of agent-side prompt / skill optimization against SFT and GRPO** on the same frozen ≤ 2B model, the same labels and the same single-decision routing task with NO_CALL, with costs on every axis | PRISM, Reinforced Agent and MAS-PromptBench have no fine-tuning arms and no small models. Spiegelhalter has no tool routing or NO_CALL. BetterTogether and mmGRPO are 7–8B and not routing | the outcome "SFT dominates" is likely (Spiegelhalter; S1). It must be publishable |
| **G2** | **Decision quality vs call propensity** for agent-side NO_CALL instructions at 1.5B, measured threshold-free (AUROC), at matched call rate and against a calibration baseline | When2Tool shows the propensity effect with prompt *modes*, but not for *optimized* routing skills or at matched call rate against a re-thresholded P0. No verified study shows a prompt-only skill improving call / no-call **discrimination** at 1.5B | prior evidence points to a negative result (When2Tool, XSTest / OR-Bench analogues) |
| **G3** | **Transfer across post-training**: base-optimized instructions applied to their own SFT checkpoint (and SFT-optimized vs transferred), with per-item negative flips | no direct study found. The evidence is across families, sizes or versions, mixed (Chess APO) | SFT was trained on P0's system prompt, so a pure prompt-change effect is confounded. Controlled by P2 − P0 on SFT |
| **G4** | **Content vs organization** of a modular routing skill at identical content (flat, reordered), plus causal leave-one-module-out and interaction effects | packaging studies found no quality effect but lacked small models and routing (Skill Blocks, the wiki ablation). Format sensitivity is large (FormatSpread). The only accuracy ablation is small and confounded (EvoSkill-GUI) | likely null for organization; it then supports "modularity is a maintenance property only" |
| **G5** | **Length-matched placebo controls** (P2 band) for agent-prompt optimization | rarely reported; "Not All Drift Is a Mechanism" (2610.18412) supports placebos | methodological contribution only |
| **G6** | Whether instructions optimized on a 1.5B router **survive a model upgrade** (1.5B → 7B of the same family) | upward / within-family transfer is often positive (Optimize Cheap, NPO), but not studied for routing skills with NO_CALL | optional cell set (shared 7B service) |

**Not gaps (do not claim):**
- a new prompt optimizer;
- modular skills as a concept;
- versioning / rollback;
- error-driven rule induction;
- "agent-side instead of tool-side" as a novelty.

## 3. What would make S2 publishable, whatever the outcome

A preregistered, adequately powered comparison that reports:
- the recovered fraction of the SFT gain;
- complementarity with SFT;
- propensity-vs-decision decomposition (AUROC, matched call rate, the noise band);
- causal module ablations;
- negative flips and costs.

S1 (tool-description optimization: redistribution, NO-GO) and S2 then together characterize **which side of the routing input** small-model optimization can and cannot exploit.

## 4. Main threats

1. **The prompt may act as a threshold.** P(call) thresholds on P0 already gave large NO_CALL gains in P1-E, so a prompt that only shifts propensity will look like a NO_CALL "improvement". The design tests this explicitly (matched call rate, AUROC).
2. **SFT may be brittle to any system-prompt change.** P2 − P0 on SFT measures the size of that effect.
3. **Overfitting the gate.** V2 accept / reject gains may not hold on UTRB-v1 (2610.26020). UTRB-v1 is never used for selection, and confirm3 stays sealed for a later confirmation.
4. **The optimizer differs from the target.** Kimi writes the prompts for a 1.5B model. Revisited OPRO shows small models are poor optimizers, so a strong external proposer is the right choice, but its texts may suit large models better (MePO).
