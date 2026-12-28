# E2 — Research decision: established prompt-optimizer baseline (GEPA)

**Decision:** D-103.

**Registered outcome: NO-GO**, for the tested configuration only:
- GEPA 0.1.4 (official), with Qwen2.5-7B as both target and reflection model;
- the registered reflection meta-prompt;
- 5,004 metric calls, one seed;
- UTRB-v1 screening.

**What this does not mean:** it is not independent confirmation, and it is not generalized to other GEPA configurations, reflection models or prompt optimizers.

## 1. Answer to the research question

*Can an established prompt optimizer improve agent tool-routing accuracy beyond the original prompt, threshold calibration and our previous model-specific prompt optimization?*

**In this configuration, no.**

1. **GEPA did search.** It ran its full registered budget: 5,004 metric calls, 200 reflections, 171 usable proposals and 12 candidates. All three adequacy flags pass.
2. **Its best gain did not carry over.** On its own selection set (300 V2g items), its best candidate beat P0 by +4 items (+1.3 pp), the maximum over 11 candidates. On 974 held-out validation items, **every** GEPA candidate was below P0: joint −1.0 to −2.1 pp. Three of the four broke the NO_CALL tolerance, and one broke the correct-tool tolerance.
3. **The registered GEPA arm is P0.** The validation-only deployability rule chose the first passing candidate in GEPA's ranking, which is the seed. The primary contrast is therefore **GEPA − P0 = 0.00** by construction.
4. **On the critical contrasts it does no better:**
   - GEPA − P0-Cal = **−0.25 [−0.60, +0.11]**;
   - GEPA − clean control = **+0.28 [−0.42, +0.95]**;
   - GEPA − S4 Q1 / Q2 = −0.18 and −0.53 (n.s.);
   - all Holm p = 1.00.
5. **GEPA's own unfiltered choice** (GEPA-native, candidate 8; descriptive) is −0.42 [−1.51, +0.67] vs P0, and −0.95 [−1.97, +0.11] vs P0 at a matched call rate.
   - Its exact-score AUROC is lower (−0.014 [−0.027, −0.002]).
   - Its invalid outputs are higher (+1.0 pp).
   - Its prompt is 3× longer, with +39 % median latency.
   - It shifts propensity towards calling and does not improve discrimination.
6. **Precision is sufficient:** every relevant 95 % upper bound is ≤ +1.0 pp, well below the 3 pp minimum meaningful effect. The NO-GO is not an under-powered null.

## 2. Why NO-GO and not INCONCLUSIVE

**The registered mapping:**
- INCONCLUSIVE is for runs where implementation, budget, reflection capability or statistical uncertainty prevents a defensible conclusion.
- All three registered adequacy flags pass, and the intervals exclude a 3 pp gain.
- The registered outcome is therefore NO-GO.

**Qualification (reported with the outcome; it does not change it):**
1. **A defect in the registered meta-prompt (my wording).**
   - **The cause:** the replacement paragraph's phrase "*a fixed final sentence saying so is appended to the instruction automatically*" led the 7B to tell the router to append a sentence to its answer.
   - **Where it appears:** in all 11 GEPA candidates.
   - **Its measured cost is small:** invalid outputs +0.4 to +1.2 pp on V2g-H, and +1.0 pp for GEPA-native on UTRB-v1.
   - **It is not the main failure.** The candidates failed on NO_CALL accuracy (over-calling) by 4–7 pp.
   - **What stays open:** it may still have degraded the search. A corrected-template run is **untested**.
2. **A weak reflector.** Qwen2.5-7B-Instruct, a non-thinking model, reflected on its own errors. The GEPA paper's open-model results used Qwen3-8B. A stronger reflection model is untested and would need paid-API approval.
3. **One seed and one run.** GEPA's search is stochastic.
4. **A short-instruction task.** The task has binary per-item scores, and GEPA's minibatch of 3 makes ties dominant: 76 % of usable proposals tied their parent and were rejected. GEPA's mechanism has little signal per iteration here.
5. **Screening only.** UTRB-v1 was inspected repeatedly in S1–S4.

## 3. What E2 adds to the Paper 1 evidence

**One more null, from the established optimizer.**
- The input-side null now includes an established reflective optimizer, as well as the project's own optimizers:
  - S1 Kimi-generated description libraries;
  - S2 frontier-generated prompts;
  - S3 transfer;
  - S4 self-optimization.
- A reviewer's "the optimizer was weak" objection is answered for GEPA in this configuration: GEPA explored more than S4 (200 proposals vs 12) and found nothing that generalized.

**The same mechanism as before:**
- What GEPA found on its own 300-item selection set was a propensity shift towards calling.
- That shift did not survive held-out validation.
- This matches S2–S4: input-side changes move the call threshold, and calibration of P0's own score does as well or better.

**A methodological lesson:**
- **Why it matters:** GEPA's default meta-prompt asks the reflection model to put "niche and domain specific factual information" into the instruction.
- **What it caused:** in tool routing, that produced request and tool-name memorization in 23 of 24 smoke-test proposals.
- **What follows:**
  - GEPA-optimized routing prompts need explicit leakage controls before their benchmark scores can be trusted;
  - a validation set **separate from GEPA's own Pareto set** is necessary. Its D_pareto gains reversed on V2g-H.

## 4. Required manuscript changes (for a v1.1 revision; v1.0 unchanged)

**Abstract and introduction:** "26 input-side variants" becomes "**26 input-side variants, a clean generic control and one established optimizer (GEPA; its own best candidate screened as well)**". GEPA is to be described as **tested with a local 7B reflector**, with the configuration stated.

**§2 Related work:**
- Remove "no established optimizer was tested" as a limitation.
- Cite GEPA (Agrawal et al., ICLR 2026) as the established baseline that was tested (`agrawal2026gepa` in `references.bib`).

**§7 Input-side methods (new subsection):**
- the GEPA setup;
- the meta-prompt change and the smoke-test finding;
- the trajectory (best D_pareto +1.3 pp);
- the deployability reversal on V2g-H.

**Table 5 (registered results):**
- add E2 rows: C1–C6;
- add GEPA-native (descriptive);
- add QC2.

**§8 Propensity:** add GEPA-native at matched call rate (−0.95) and its AUROC (−0.014). Figure 4 / 5 and the variant figure (Figure 3) gain GEPA-native and QC2 points.

**§10 Efficiency:** add GEPA's optimization workload (37 min, 6.4 M target tokens, 200 reflections) and GEPA-native's latency (+39 %).

**§12 Discussion:** the input-side null holds for an established reflective optimizer *in this configuration*. GEPA's validation-set gains were selection noise and propensity.

**§13 Limitations:**
- drop "no established optimizer tested";
- add a single GEPA configuration: 7B reflector, a meta-prompt defect, one seed, a minibatch of 3 with binary scores;
- add that a stronger reflector and a corrected template are untested;
- keep "screening only".

**Claim matrix:** B6 and B8 move from "not tested" to "tested: GEPA (one configuration), screening".

**Must-not-claim additions:**
- "GEPA does not work for tool routing";
- "prompt optimization is ineffective";
- "E2 is confirmation".

**Submission readiness:** the E2 requirement for a main venue is met in its screening form. E1 (confirm3) remains essential.

## 5. Next steps (each needs explicit approval; nothing started)

1. **E1 confirm3** with the frozen representatives (`E1_confirm3_proposed_protocol.md`). GEPA is represented by P0 (identical) and optionally by GEPA-native, descriptively.
2. **Optional E2 follow-ups.** Neither is needed for the registered conclusion; both would broaden it.
   - **(a) A corrected-template GEPA run.** A one-phrase fix to the meta-prompt; the same budget, local 7B and $0. It is a sensitivity analysis, to be registered as such.
   - **(b) GEPA with a stronger reflection model.** A frontier model via Bedrock, which is **paid** and needs a cap.
3. **Further prompt variants are not recommended.** Twenty-six variants, a clean control and one established optimizer have now shown the same pattern.

**Unchanged:** N9 stays paused, and Paper 2 and Paper 3 are unchanged.
