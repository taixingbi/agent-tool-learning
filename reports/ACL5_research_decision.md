# ACL5: research decision after Tier 2 (D-108)

**Decision:** **CONDITIONAL GO for Tier 3.** This is the registered rule (`acl5_analyze.decide`), unchanged by amendment A1.

It comes with a narrowing of the paper's claims: **the external evidence does not support broad generalization claims for the D-107 post-training findings.** Tier 3 may proceed only under the conditions in §3.

## 1. Against the registered criteria

| GO criterion (preregistration §8) | Met? | Evidence |
|---|---|---|
| H1 supported in both families and both source groups | **no** | Supported for Granite on MetaTool only. BFCL is +2.2 / +2.9, below +3 (ceiling). Qwen MetaTool is −2.0. |
| H2 at least partially supported, not "not supported" in a family | **no** (inconclusive) | E3 − E2 AUROC: BFCL −3.4 / −3.0; When2Call +0.5 / −2.1; MetaTool +1.9 / +1.5 |
| H4 supported or partially supported | yes (partially) | E3 beats the dev-calibrated base on When2Call only. E2 beats it with CI > 0 in 5 of 6 cells. |
| H5 supported | yes (joint accuracy) | No joint regression ≤ −3 pp, but large missed-call costs for hard negatives (§2) |
| Every supported primary robust on clean subsets | yes | T1g_mt: strict-unseen +7.5, history-clean +7.3 (but seed 43 +0.5) |

**NO-GO triggers:**
- H1 is not "not supported or inconclusive" in both families (Granite is partially supported);
- H5 is supported;
- the supported primary survives the clean subsets.

**None fired, so the result is CONDITIONAL GO.**

The brief's CONDITIONAL GO profile fits:
- limited and mixed external support;
- mixed families;
- meaningful benefits (standard SFT's joint gains) accompanied by an external regression (the hard-negative missed-call cost).

## 2. What changed relative to D-107

| D-107 claim | External result | Status |
|---|---|---|
| Standard SFT improves tool-selection discrimination (+6.5 / +13.2 forced, in-distribution) | +2–3 pp on BFCL and When2Call (ceiling); MetaTool Granite +7.3 at seed 42 only; Qwen none | **weakened**: in-distribution only, plus small external gains |
| Gains transfer to unseen tools (ACL-1 unseen-tool track) | strict-unseen external subsets match the full sets (small or seed-dependent) | **weakened** for independent tool inventories |
| Standard SFT does not change call discrimination; only hard negatives raise AUROC | externally, standard SFT raises AUROC (+1.5 to +11.0), and hard negatives add ≤ +1.9 or lose (−3.4) | **reversed** externally |
| Hard-negative SFT improves the call decision (AUROC 0.54 → 0.81) | not beyond standard SFT; acts mainly as an abstention shift | **not replicated** externally |
| The unfamiliar-tool abstention cost of hard negatives did not replicate | large missed-call cost on every external benchmark, both families, both seeds (CALL accuracy −4 to −28 pp vs E2) | **revived**, in an external form |
| Post-training gains are not a threshold artefact | true for standard SFT (beats the calibrated base and matched-rate base, +2.4 to +11.4); for hard negatives only on When2Call | **strengthened** (standard), **weakened** (hard negatives) |
| Fixed thresholds fail under prevalence shift | frozen D-107 τ: Qwen −11.6 on BFCL, +10.2 on MetaTool | **strengthened** (both directions) |
| Cross-family replication | H3 not supported; several secondary patterns replicate | **weakened** |

## 3. Conditions on Tier 3

1. **Manuscript first** ([evidence update](ACL_manuscript_evidence_update_D108.md)). No external generalization claim for tool discrimination or for hard-negative call-decision gains. Report the hard-negative missed-call cost as a main external finding, and BFCL / When2Call as one source group.
2. **Tier 3 robustness evaluations must carry**:
   - a CALL-only external set (missed calls);
   - a benchmark-calibrated threshold baseline;
   - matched-call-rate comparisons.

   Joint accuracy alone hides the abstention trade-off.
3. **Fresh held-out data for any further confirmation.** The Tier 2 test splits are spent, as is the ACL-1 holdout. For tool discrimination, an external set with headroom (large K or similar distractors, below the 92–97 % ceiling) is needed.
4. **Two seeds are not enough** where they disagree (MetaTool Granite). Any external tool-selection claim needs a third seed or a pre-specified seed-pooled estimate.
5. **Still out of scope:** human label validation and a third model family, as before.

## 4. What would have been NO-GO

- **H1:** no supported tool-selection contrast in either family. The current result is one: Granite, MetaTool, seed 42.
- **H5:** any material joint regression. There is none, although a missed-call rule would have flagged hard-negative SFT.
