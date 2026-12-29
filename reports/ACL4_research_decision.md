# Paper 1 ACL extension — ACL-4: research decision (D-107)

**Date:** 2026-12-29 (ET).

**Decision:** **CONDITIONAL GO** for the next research phase (Tier 2). This is the outcome the preregistration's rule gives (§6).

## 1. Basis

**What replicates in a second model family, on a leakage-controlled, preregistered, once-evaluated holdout:**
- **SFT improves tool discrimination, not only call propensity.**
  - Granite: forced choice +6.5 pp (P2) and joint +5.2 pp (P1).
  - Qwen: forced choice +13.2 pp.
  - The call rate is essentially unchanged; re-thresholding the base model does not reproduce the gain.
- **The gain transfers to tools excluded from training.** Unseen-tool forced choice: Granite +7.1, Qwen +15.6.

**What is weaker than hoped:**
- **Held-out families.** Transfer is confirmed for Qwen (P5 +10.8; seed 43 +9.8). It is registered-inconclusive for Granite's standard SFT (P4 +3.5 [−0.0, +7.1]), although 7 of 8 families are positive, the seed-43 rerun gives +5.9 [+2.4, +9.7], and Granite hard-negative SFT reaches +6.8 [+3.3, +10.5] as a secondary contrast.
- **Hard negatives as a discrimination intervention.** The additional discrimination gain is small: +2.9 Granite (below +3 pp), +1.4 Qwen.

**What changed from the D-106 exploratory picture:**
- Hard negatives mainly improve **call/no-call sensitivity** (AUROC 0.54 → 0.81, NO_CALL accuracy +25 to +36 pp), not only the call criterion.
- **Their abstention cost on unfamiliar tools is not reproducible.** It is +5 pp for Qwen at seed 42 and −1.4 at seed 43; −5.2 and +0.6 for Granite. Seed-to-seed variation in missed-call rates (±1–2.5 pp) is of the same size. The 28 % missed-call level does not replicate.
- A dev-calibrated threshold is not a fair standalone baseline when dev and eval prevalence differ.

## 2. Manuscript consequences (ACL evidence update; v1.2 is not overwritten)

| Claim | Status after D-107 |
|---|---|
| SFT improves genuine tool discrimination (not only propensity) | **strengthened**: replicated in Granite 3.1 2B |
| The gain transfers to unseen tools | **strengthened**: preregistered, leakage-clean, two families |
| The gain transfers to unseen tool families | **narrowed**: Qwen yes; Granite inconclusive. State as "in one of two families confirmed; the other positive but not significant" |
| Hard negatives trade discrimination for abstention on unfamiliar tools (D-106, exploratory) | **not supported as a reproducible effect**: it appears in 1 of 4 family × seed runs. Hard negatives mainly improve call/no-call discrimination (AUROC +0.25 to +0.27, reproduced across seeds) |
| Threshold calibration cannot explain SFT gains | **supported**, reported with the prevalence caveat and the matched-rate control |
| A transferred prompt does not substitute for SFT | supported as a transfer result only; no claim about optimized prompts for Granite |
| Generality | two families (1.5 B and 2.5 B), one data source, one holdout. No universal claim |

## 3. Conditions on the GO

1. **Report P4 as inconclusive.** Do not upgrade it with the family-cluster CI or the secondary M4 result.
2. **Use a new sealed set for any further confirmation.** The ACL-1 holdout is spent and must not be reused for confirmation or tuning.
3. **Preregister Tier 2 before inference,** with its own contamination audit. Tier 2 covers external benchmarks: BFCL single-turn, When2Call test, MetaTool.
4. **Keep Tier 3 out of scope until separately approved.** That covers optimized prompt baselines, a corrected GEPA and Granite-specific optimization, which needs API approval. Until then, no claim may say that prompt optimization cannot match SFT.

## 4. Why not GO, and why not NO-GO

**Not GO:** the registered GO requires P4 *supported*.

**Not NO-GO:** NO-GO requires P2 not supported. P2 is supported with a lower bound of +4.5 pp.

---

## Appendix: D-106 record (preserved verbatim; superseded where the D-107 text above differs)

# Paper 1 ACL extension — ACL-4: research decision

**Decision:** D-106. **Date:** 2026-12-28.

## 1. What this phase established

1. **Literature and venue (ACL-0).**
   - **Not novel:** the propensity / discrimination distinction is criterion vs sensitivity in signal-detection terms. It is already applied to LLM abstention, and 2026 work states that prompting moves call rates indiscriminately.
   - **Defensible:** a controlled attribution of *which intervention class moves which axis*.
   - **Contrary evidence:** strong input-side baselines (JTPRO, PA-Tool, Trace-Free+) and RL-over-SFT results (ToolRL, Tool-N1) must be addressed.
   - **Venue mechanics:** ACL 2027's ARR deadline is 4 Jan 2027. ACL requires its LaTeX template, 8 pages and a Limitations section.
2. **A clean family-disjoint benchmark design (ACL-1),** built and frozen before any model output.
   - **Families:** 10 held-out families with a similarity buffer.
   - **Unseen tools:** 182 additional held-out seen-group tools with an alias buffer.
   - **Requests:** request-disjoint in both directions.
   - **Holdout:** a sealed 576-request holdout (126 family / 150 unseen / 150 seen / 150 NO_CALL).
   - **Leakage:** every gate passes.
   - **Supporting work:** preregistration, frozen configs, tested analysis code and a CPU-verified Granite training path.
3. **A correction to the existing benchmark (ACL-3).** Under strict tool-level rules, UTRB-v1's held-out-family track is leaky for 66 of 142 requests, and its unseen-tool track and confirm2's are partly leaky too.
4. **Exploratory support for claim C's generality (ACL-3, Qwen, post hoc).**
   - **Unseen tools:** SFT's forced-choice gain holds on leakage-strict unseen tools (confirm2 +9.1 vs +9.3 seen; UTRB-v1 +11 to +13).
   - **Held-out families:** it also holds on a strict 4-family subset (+14 to +16).
5. **A candidate new finding (exploratory).** Hard-negative SFT improves discrimination and simultaneously raises abstention on unfamiliar tools. This lowers its joint gain on unseen tools and families, and on confirm2 it reverses the gain. It is a direct instance of the paper's two-axis thesis and is registered for the confirmatory test (P6 + secondary contrasts).
6. **Not established:** cross-family generality. The Granite and Qwen family-disjoint experiments were not run, because of the gpu-node-2 hardware fault (Xid 79, node reboot required).

## 2. Effect on the manuscript

| Claim | Status |
|---|---|
| **Strengthened (exploratory)** | C: transfer to unseen tools and families |
| **Unchanged** | A (with narrower novelty framing), B, E, F; D stays secondary |
| **Must be added before ACL submission** | the SDT framing; the contrary literature; the UTRB-v1 family-track leakage note (for any family statement); the hard-negative two-axis observation, labelled exploratory |
| **Main weakness, unchanged** | one model family |

## 3. Recommendation for the next session: **CONDITIONAL GO, further Tier 1 execution**

**GO on the scientific gates:**
- The design is preregistered and frozen.
- Its leakage audit passes.
- The training path is verified.
- The exploratory Qwen evidence makes a positive cross-family result plausible but not assured. That is the right situation for a confirmatory test.

**Conditional on:**
1. **GPU health.** gpu-node-2 is rebooted and passes the node gate in preregistration §8. Otherwise the owner names another authorized GPU; the brief currently forbids gpu-node-1 and cloud GPUs.
2. **Hugging Face access.** A valid token, or anonymous downloads with `HF_HUB_DISABLE_IMPLICIT_TOKEN=1`. Granite is ungated.
3. **No change to the registered plan.** Any change, such as a model switch to Phi-4-mini, is an amendment written before any output.

**Priority:**
- **Tier 1 execution first.** It addresses the single most damaging reviewer objection (R1) and is ready to run: about 3–4 GPU-h for the primary analysis.
- **Tier 2** (BFCL / When2Call / MetaTool) after Tier 1.
- **Tier 3** (corrected GEPA, JTPRO-style joint optimization, model-specific optimizer) before any general statement about prompt optimization.

**Venue timing (owner's decision; no venue selected here):**
- **A 4 Jan 2027 ARR submission** would have to rest on the current single-family evidence. It would also need the LaTeX port and an 8-page rewrite within a week.
- **On the evidence as it stands,** an ACL Main submission would be weak on external validity. A later cycle after Tier 1 (and ideally Tier 2) is scientifically stronger.

## 4. What this decision does not do

It does not:
- reopen N9;
- start Paper 2 or Paper 3;
- use confirm2 or confirm3 for any new method;
- treat automated label checks as human validation;
- select a venue or predict acceptance.
