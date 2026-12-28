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
