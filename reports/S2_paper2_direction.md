# S2 — Paper 2 direction: continual agent-side skill learning (foundations only)

**Decision:** D-098.
- **No Paper 2 experiment is started.** Titles and contributions are provisional.
- This **refines** [S0's Paper 2 foundations](S0_paper2_continual_skill_learning.md); it does not replace them.
- The change: the adapted object is the **agent-owned routing skill** (S2), not tool descriptions (S1) or weights.

## 1. Working direction

A deployed routing agent keeps the third-party catalogue and, by default, the model weights fixed. It maintains a **versioned routing skill** and adapts it when the environment changes:

| Change | Concrete instance available in this project |
|---|---|
| **Foundation-model upgrade** | Qwen2.5-1.5B base → its SFT checkpoint (a post-training "upgrade"); 1.5B → 7B (shared service); a frontier model (Kimi K3.1) |
| **Third-party tools evolve** | registry descriptions are frozen in Paper 1, but tool *sets* can change: tools added, removed or replaced by near-duplicates. A drift stream must use registered, rule-based catalogue changes; it must never rewrite third-party text itself |
| **New tools appear** | unseen-tool and unseen-family tracks (UTRB-v1, confirm2); the K = 5 → 100 scale |
| **Request distribution shifts** | domain and source shifts (xLAM / BFCL / When2Call / environments); NO_CALL share; ambiguity / density mix |
| **Instructions need refinement** | the S2 loop (error mining → module edit → gated accept → version), run continually |

**Priority:** skill-level adaptation first. Parameter updates are a comparison arm, not the default.

## 2. What already exists (so the mechanisms are not novel)

The full lists are in S0 §2 and the S2 review §3 / §9.

| Mechanism | Existing work |
|---|---|
| Versioned skills, gated commits, rollback | SRT 2611.36802, EvoSkillQA 2612.13341, GraphSkillAA, Skill-V, SkillOpt 2605.23904 |
| Instruction-level attribution | SkillPlumber 2611.25429 |
| Skills going stale under upstream change | Repo2Skill-Evo 2608.21964 |
| Prompt migration after model changes | PromptBridge 2512.01420, TRAS / APM 2507.09839, MAPO 2407.04118 |
| Negative flips under upgrades | Regression Bugs 2105.03048, MUSCLE 2407.09435 |
| Prompt regression testing | 2311.11123, RETAIN 2409.03928 |
| Drift of a fixed prompt across model versions | 2307.09009 |

**Strong negative baselines:**
- context + feedback without a library ≈ an explicit library (ContinualSkillBench);
- self-generated skills help little (SkillsBench).

## 3. Remaining gap (narrow, empirical)

None of the works above studies **single-decision tool routing with NO_CALL** on **small open models** when the model is upgraded (base → post-trained → larger) and the catalogue changes. The measurements would be:
- per-item **negative flips** (tool-or-abstain);
- the decision-vs-propensity decomposition of S2;
- a held-out set never used as feedback.

**Candidate research questions for Paper 2 (to be registered later):**
1. **Upgrade.** After a model upgrade, which is better: keep the skill, revert to P0, re-optimize fully, or re-optimize only the modules with regressions? Measured by negative flips and the cost of each.
2. **Tool drift.** When tools are added or removed, does a gated, module-level skill update prevent regressions on untouched tools better than re-optimizing the whole prompt?
3. **Request shift.** Under a request-distribution shift (e.g. the NO_CALL share rising), does continual skill refinement track the optimal call threshold, or does it only re-tune propensity (the S2 matched-call-rate test applied over time)?
4. **When to update weights instead.** At what point does a skill update stop paying and a weight update (SFT / GRPO) become cheaper for the same accuracy?

## 4. Preconditions before any Paper 2 experiment

1. **S2 must show an agent-side effect beyond propensity** (criterion 3 of the [pilot design](S2_pilot_design.md)). Without a real skill effect, continual skill learning has nothing to maintain. That would be the same reasoning that kept Paper 2 paused after S1.
2. **A registered drift stream**: model, catalogue and request events, with a sealed held-out stream. confirm3 is not usable: it stays reserved for Paper 1 confirmation.
3. **A literature re-check:** the area is moving fast (about 15 overlapping 2026 preprints in S0, plus SRT / EvoSkillQA / SkillPlumber / Repo2Skill-Evo here).
4. Separate approval.

## 5. Environments (unchanged from S0)

- **First:** BFCL.
- **Second:** AppWorld.
- **Third:** τ²-bench.

**Paper 1's routing benchmarks:** UTRB-v1, confirm2 and confirm3 are the natural static anchor. Their sealed or historical status must be preserved.
