# S1 — Research decision after the minimum skill-optimization pilot

**Decision:** D-097.

**Recommendation: NO-GO.** Close the single error-driven skill-rewrite direction for 1.5B routers. Keep the negative result as a Paper 1 finding. Do not expand the optimization study. **No further experiment has been started.**

## 1. Registered rule and outcome

The decision rules were registered in [S1B](S1B_preregistered_pilot.md) §6 before the window.

| Criterion | Required | Observed | Met |
|---|---|---|---|
| 1. C4 (base L3 − L0, UTRB-v1 joint) ≥ +3 pp | ≥ +3.0 | **+0.00** | no |
| 2. C4 95% CI excludes 0 | lower > 0 | [−0.81, +0.81] | no |
| 3. Error-driven beats generic (C3 CI > 0) | lower > 0 | +0.25 [−0.49, +0.99] | no |
| 4a. NO_CALL accuracy, no material regression | lower > −2 pp | −0.27 [−1.25, +0.76] | yes |
| 4b. Correct-tool accuracy, no material regression | lower > −2 pp | +0.10 [−0.94, +1.17] | yes |
| 5. Not explained by length alone | C3 > 0 | +0.25 (inside noise) | formally yes, uninformative |
| 6. Budget | ≤ $30 and ≤ 60 min downtime | $17.63 and 41.1 min | yes |

**Registered NO-GO condition:** C4's upper CI bound is below +3 pp (it is +0.81), **and** C3's CI includes 0. Both hold.

**The result is adequately powered, not inconclusive:**
- C4's half-width is 0.81 pp, against a registered MDE of 1.4–1.8 pp.
- A modified tool is present in 56% of items.
- So the CI rules out the registered minimum effect by a wide margin.

**The secondary evidence points the same way or worse:**
- **V (held-out, joint):** base L3 − L0 is **−1.49 pp [−2.76, −0.24]**; L1 −2.65 and L2 −1.95.
- **Transfer to SFT (C5):** −0.32 [−0.85, +0.25].
- **Recovered fraction of the SFT gain:** 0.00 [−0.06, +0.06].

## 2. What the pilot established (screening; UTRB-v1 and V; not confirmation)

1. **Skill optimization does not substitute for SFT at 1.5B.**
   - Base plus optimized skills is 13.4 pp below SFT plus original descriptions ([−15.5, −11.3]).
   - SFT's advantage is discrimination (+16.6 pp forced choice) and output validity.
2. **It is not complementary either.** The same library, transferred to SFT, changes nothing (−0.32 pp). The SFT router is almost insensitive to description text.
3. **Error feedback adds nothing over feedback-free rewriting** of the same tools at the same length: C3 +0.25; L3 vs L1 −0.07.
4. **The mechanism is redistribution, not improvement.**
   - On the base model, a rewritten (longer, specific) description raises that tool's selection on its own items: +11 to +13 pp joint, with both discrimination and call rate rising.
   - It lowers accuracy where the tool is a distractor: −2 pp; wrong picks of rewritten tools 30 → 47.
   - On UTRB-v1 the two cancel; on V, exposed items dominate and the net is negative.
   - This is **library-level** interference; no per-edit causal claim is made.
5. **What post-training fixes and skills do not:**
   - SFT fixes 474 of base's 1,406 UTRB-v1 errors; the library fixes 61, 50 of them shared with SFT.
   - Wrong-tool confusions, invalid outputs and missed calls need post-training.
   - Unnecessary calls on genuine NO_CALL requests are fixed by neither (505 of 538). Call calibration remains the open problem, as in D-095.

## 3. What this does not establish

- **Other optimizers:** coordinated / iterative refinement, GEPA, the Decision-Models adapters. None was run (excluded by the brief).
- **Other models:** larger or frontier routers (7B, Kimi). Their sensitivity to descriptions may differ.
- **Other benchmarks:** catalogues where **all** candidates are rewritten uniformly. Here only 169 of 6,444 tools changed, so rewritten and original descriptions were mixed in one prompt.
- **Confirmation:** confirm3 is **sealed and was not evaluated**. These are screening results on a development-era benchmark. They are not presented as confirmed findings.

## 4. Recommendation

**NO-GO for expanding skill optimization** in its current form:
- no coordinated refinement;
- no established optimizers;
- no cross-model matrix;
- no production retrieval work on top of it.

The registered screen failed with adequate power, and the controls show that error feedback was not the active ingredient.

**For Paper 1:**
- **Report.** Report this as an empirical negative result on top of the completed post-training study:
  - post-training, not description optimization, delivers the gains at 1.5B;
  - partial description edits redistribute a small router's choices;
  - one rewrite with error feedback is no better than generic rewriting (consistent with "A Single Rewrite Suffices": no gain from coordination, here not even from feedback).
- **Framing.** Keep the framing empirical: no algorithmic novelty is claimed.
- **Data limits.** Disclose:
  - the 97.8% L0 re-run agreement (base);
  - the serving-noise floor;
  - the automated (not human) semantic checks;
  - the 28 judge reverts concentrated in L3.

**Not started, and only if you decide it is scientifically justified (each would need separate approval and a new preregistration):**
- **(a) Uniform-rewrite boundary test.** This is the one hypothesis the data suggest, and it is **post-hoc**: if every candidate is rewritten in the same style, the salience asymmetry disappears, and any remaining direct-item benefit could become a net gain.
  - Rewriting every UTRB-v1 candidate tool (about 6,400 registry tools) would cost far more than this pilot: about $0.03 per tool for a single L2-style call, so roughly $200 at proxy prices.
  - A preregistered subset could be scoped instead.
  - **I do not recommend it as a priority.**
- **(b) Evaluating confirm3.** Not recommended: there is no method to confirm. confirm3 should stay sealed for a future frozen comparison.
- **Unchanged:** Paper 2 remains paused, and N9 remains paused.

## 5. Integrity notes

**Process integrity:**
- **Freeze.** confirm3 was sealed and committed (`4ef9e3d`) before any skill text was generated. The pilot was frozen (`2aa3de3`) before the window, and all 22 frozen files were unchanged afterwards.
- **Data isolation.** No UTRB-v1, V, confirm2 or confirm3 data was shown to the optimizer.
- **Changes before the freeze.** The registered analysis was the one that ran. Three changes were made before the freeze, and each is recorded:
  - the judge-confirmation rule (after an N2-dev smoke test);
  - the hash-seed pin for deterministic builds;
  - the lexical O/V-vs-confirm3 check.
- **Exploratory analysis.** It is labelled as such and lives in `results/S1_posthoc.json`.

**Noncritical issues:**
- **Sensitive-data grep match.** The grep matched `test@gmail.com` in one library text. It is a placeholder default from a public xLAM email-validation tool schema, not personal data. It was pushed in `448573d` before inspection, because the grep step did not fail closed. Later commits use a fail-closed check.
- **Bedrock throttling.** 22 calls failed after retries, leaving 3 tools unchanged.
- **Window over the estimate.** The window ran 41 min against the 32 min estimated, within the limit.
