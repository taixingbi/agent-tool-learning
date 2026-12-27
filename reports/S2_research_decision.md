# S2 — Research decision: agent-side routing prompt and skill optimization

**Decision:** D-098. **Research preparation only.** S2 used:
- **compute:** CPU only, with no GPU or node contact and no Bedrock calls;
- **models:** no training;
- **tools:** no tool-description rewriting;
- **benchmarks:** confirm3 was not evaluated;
- **papers:** no Paper 2 experiment; N9 remains paused.

**Recommendation: CONDITIONAL GO** for the minimum pilot in [S2_pilot_design.md](S2_pilot_design.md). The conditions are in §6. **Nothing has been run.**

## 1. Correction of direction (recorded)

**What changes:**
- **S1** (D-097) optimized third-party tool descriptions. It stays a **valid, separate negative result** for that target.
- **S2** optimizes only the **agent-owned** routing prompt and routing skill, with the catalogue and weights frozen. S1's NO-GO is not carried over.

**Catalogue integrity:**
- Catalogue set hashes are in `results/S2_catalogue_hashes.json`: UTRB-v1 `c2bc16cf…`, O `f43ce1a5…`, V `4b4d1847…`; registry `26f1b692…`.
- Every S2 render keeps the R_name user message byte-identical. P0 reproduces R_name exactly (tested).

## 2. Verified literature findings

The [review](S2_agent_prompt_literature_review.md) covers about 95 verified entries on top of S0.

**Agent-side system-prompt optimization for tool use exists:**
- PRISM: BFCL prompt-only lifts of 2.0–7.4 pp, but regressions down to −13.5.
- Reinforced Agent: BFCL irrelevance 87.6 → 90.4.
- MAS-PromptBench.

All of them use large API models and have no fine-tuning arms.

**Prompt-only abstention instructions mostly shift propensity.** When2Tool (Qwen3-1.7B–32B) shows this, as do the over-refusal analogues XSTest and OR-Bench. No verified study shows a prompt-only skill improving call / no-call **discrimination** at about 1.5B.

**Small models:**
- They are more prompt-sensitive: EffGen reports +11.2% at 1.5B against +2.4% at 32B.
- They lose to LoRA under GEPA: Spiegelhalter (Qwen3 ≤ 4B).
- They are poor *optimizers*: Revisited OPRO.

**Modular organization at identical content** has no reliable accuracy evidence: Skill Blocks and the preregistered wiki ablation found none. Format and order effects, however, are large: up to 76 points in FormatSpread.

**Transfer of optimized prompts is unreliable:** in Chess APO, 16 of 49 model pairs were negative. **Base → SFT transfer of the same model is unstudied.**

## 3. Closest competing methods

| Work | Why it is close | What it lacks |
|---|---|---|
| PRISM (2609.05736) | system-prompt-only optimization of frozen tool agents with gated acceptance | small models, NO_CALL routing, SFT / RL |
| When2Tool / Probe&Prefill (2605.09252) | prompt modes for tool necessity on small Qwen3; finds the propensity effect | the main threat to S2 |
| ERGO (2607.20497) | error-driven decision rules for confusable classes; ≈ P3 / P3i | — |
| SkillOpt (2605.23904) | versioned skill document, strict held-out gate, transfer; ≈ P4 | — |
| Spiegelhalter et al. (2612.05231) | APO vs LoRA on Qwen3 ≤ 4B | — |
| mmGRPO / BetterTogether | prompt optimization combined with post-training | — |
| Reinforced Agent (2604.27233) | agent-side GEPA on BFCL irrelevance | — |

## 4. Remaining gaps ([gap analysis](S2_research_gap_analysis.md))

All of these are empirical, not mechanism novelty:

| # | Gap |
|---|---|
| G1 | agent-side optimization vs SFT / GRPO on the same ≤ 2B router, same labels, single decision with NO_CALL |
| G2 | decision quality vs call propensity: AUROC, matched call rate, calibration baseline |
| G3 | base → SFT transfer with negative flips |
| G4 | content vs organization of a modular skill, with causal module ablations |
| G5 | length-matched placebo band |
| G6 | survival after a 1.5B → 7B upgrade (optional) |

## 5. Recommended approach and minimum pilot

**Approach:**
- **Arms:** P0, a hand-written abstention rule (PNC), P1 structured, P2 generic length-matched (plus a P2 band), P3 single error-driven rewrite, P3i iterative, **P4 modular routing skill** (module-level gated edits, versioned), P4-flat and P4-perm, and P5 **GEPA** at a matched budget.
- **Shared settings:** identical original tool descriptions; single call.
- **Optimization:** for base on **O2**, the S1 O tool requests plus hard-candidate dataset-irrelevance NO_CALL rows. Gating on **V2**, final screening on **UTRB-v1**, and confirm3 stays sealed.

**Registered evaluation** (§5–8 of the design):
- **Primary:** P4 − P0, base, UTRB-v1 joint. Holm over 9 contrasts.
- **Criteria:**
  - ≥ +3 pp with CI > 0;
  - P4 beats P2;
  - **better decisions, not only propensity**: P4 beats P0-at-matched-call-rate, or raises AUROC;
  - NO_CALL accuracy ≥ +5 pp, with missed calls ≤ +3 pp and correct tool ≥ −2 pp;
  - invalid outputs ≤ +1 pp.
- **Mapping:** GO / CONDITIONAL / NO-GO / INCONCLUSIVE, with NO-GO when the upper bound is below +3 and P4 − P2 includes 0.
- **Loop stopping:** at most 3 rounds × 3 candidates; accept only on V2 joint ≥ +0.5 pp, with no regression > 1 pp on NO_CALL, correct tool or forced choice. Stop after 2 consecutive rejections, at the budget, or at a 50-minute time guard.

**Power:**
- Joint MDE is about 1.2–3 pp, which is adequate.
- NO_CALL MDE could be as large as about 10–12 pp under heterogeneous flips (147 requests). A NO_CALL result in that range will be reported as inconclusive.

## 6. Compute, cost and conditions

| Resource | Estimate (recalculate before execution) |
|---|---|
| GPU | **3 gpu-node-1 windows**, each ≤ 60 min: W1 optimization ≈ 45–55 min; W2 18 core cells ≈ 47–50 min; W3 ablations and noise band ≈ 25–30 min. About 2.1–2.3 h of shared-7B downtime in all; 0 training |
| Shared 7B (optional, no downtime) | upgrade check, P0 / P3 / P4 on Qwen2.5-7B: ≈ 60 min of service time |
| Bedrock (Kimi K3.1 as optimizer / reflection LM only) | ≈ 70–100 calls, **≈ $8–15** at K3 proxy prices plus ≈ $1 of smoke tests. **Requested cap: $25** |
| One-window fallback | P0, P1, P2, P3, P4, P4-flat × 2 models, with a 2-round P4 loop. Loses GEPA, iteration and causal ablations |

**Conditions for GO:**
1. approval of the windows (3, or the one-window fallback) and of the Bedrock cap;
2. O2 / V2 built and audited on CPU first: disjoint from UTRB-v1 and confirm3, catalogue hashes verified;
3. scripts, prompt templates, item files and criteria frozen (sha256) before W1;
4. the Bedrock reservation window (2027-01-04 05:00Z – 01-05 06:30Z) avoided;
5. "SFT dominates" and "propensity only" accepted in advance as publishable outcomes.

## 7. Scientific limitations

- **Prior evidence expects a weak or propensity-only effect:** When2Tool, Spiegelhalter and S1. Paper 1's agent-side story may end up as a negative or partial result.
- **The SFT checkpoint was trained on P0's system prompt.** Any prompt change shifts its input distribution; P2 − P0 on SFT measures that effect.
- **The optimizer (Kimi) is not the target (1.5B).** Its prompts may suit large models better.
- **Screening on UTRB-v1, a development-era benchmark.** Confirmation would need confirm3 (440 requests), under a separate approval.
- **The NO_CALL feedback rows come from N2 training splits.** They are hard-candidate dataset-irrelevance rows, which differ from confirm3's BFCL irrelevance rows.
- **Automated content checks only;** there is no human validation.
- **Literature caveats:** 2026 preprints and several id / date mismatches; re-check before writing.

## 8. Commits

- `f67aef5` — S2 renderer, catalogue hashes, tests.
- `3f674d7` — the seven S2 reports and the doc updates (D-098).
- Both are pushed to `origin/main`.
