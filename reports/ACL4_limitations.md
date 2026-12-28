# Paper 1 ACL extension — ACL-4: limitations

**Decision:** D-106. **Date:** 2026-12-28.

These limitations add to the 15 mandatory limitations of manuscript v1.2 (§14) and to `PT_limitations.md` items 1–59. They concern this phase and what an ACL reviewer will see.

## 1. Execution

1. **No Tier 1 experiment was executed.**
   - **Cause:** gpu-node-2's RTX 3090 has been off the PCIe bus since 2026-12-25 10:14 ET (Xid 79; the driver requires a node reboot). This session cannot reboot the node: it has no sudo, and a reboot is outside its authority.
   - **Other compute was not an option:**
     - gpu-node-1 is excluded by the brief;
     - cloud GPUs and paid APIs are not authorized;
     - CPU training of a 2–2.5 B model on the full preregistered budget is infeasible: about 88 s per 4-example step, i.e. weeks per arm.
   - **What exists:** every cross-family and family-disjoint result exists only as a preregistered plan.
2. **No new model inference.** All "new" numbers in ACL-3 are post hoc reanalyses of existing UTRB-v1 and confirm2 predictions for Qwen2.5.

## 2. Evidence status of this phase's findings

3. **The ACL-3 transfer results are exploratory.**
   - **UTRB-v1** is a development-era set inspected many times.
   - **confirm2** is spent.
   - **The strict leakage rules were defined in this phase,** after those sets had been analysed. They were not tuned to the outcome: they were registered for the new split before any output and applied unchanged. Still, the subsets are post hoc.
4. **The strict UTRB-v1 family subset is small:** 75 requests in 4 families. A family-level claim from it would rest on 4 clusters.
5. **The hard-negative propensity pattern is observed on two sets for one family.** The pattern: discrimination up, abstention on unfamiliar tools up, joint correct-tool down. It is a hypothesis for the preregistered P6 and secondary contrasts, not a finding about hard negatives in general.

## 3. Design limits of the new split (ACL-1)

6. **One data source.** Every tool request is from xlam-60k (APIGen; RapidAPI-derived tools). NO_CALL requests come from When2Call, xlam-irrelevance and Glaive. Generalization beyond these sources needs Tier 2.
7. **Families are embedding clusters** (bge-m3 k-means, k = 40), not curated API categories. The buffer makes them strictly separated in embedding and name space; it does not make them taxonomic.
8. **Ten held-out families, two of them small** (7 and 2 requests). The family-level statistic is registered on 8 families.
9. **A narrower training tool set** (1,241 trainable tools, 437 training golds) results from the strict buffers. Absolute accuracies are not comparable with N3 / UTRB-v1 numbers.
10. **NO_CALL construction:**
    - The NO_CALL candidates follow UTRB-v1 / N2 (BM25-plausible plus random). They are not the source-offered tools used by confirm2.
    - Joint accuracy depends on this construction and on the 26 % NO_CALL share (150 of 576 requests), as F2/F3 showed.
    - Prevalence shift is Tier 3.
11. **The provider-mention heuristic is crude.** Six family golds and 15 unseen golds share a provider string with training tools. They are kept and registered as a secondary subset.
12. **Rule-derived labels with no human validation** (declined by the owner, D-105). The automated audit flags about 13–24 % of tool requests per track as possibly ambiguous by embedding rank.
13. **Foundation-model exposure is unknown.**
    - Granite 3.1's instruction tuning included function-calling data. Qwen2.5 may also have seen xlam-60k.
    - "Unseen" means excluded from this study's training inputs.

## 4. Model choice

14. **Llama 3.2 3B (the brief's preferred model) is not used.** It is gated, and this account's Hugging Face token is invalid (expired); no ungated mirror was used. Granite 3.1 2B (Apache-2.0) is the primary second family, as selected in D-078 before any evaluation.
15. **M2 is a transferred prompt, not an optimized baseline** for Granite. No claim about prompt optimization on Granite may be made from it.
16. **The registered power is uneven.**
    - The power estimates are approximations that scale UTRB-v1 CI widths, not simulations.
    - P6 (hard − standard negatives) is underpowered for effects near +3 pp.

## 5. Reproducibility notes found in this phase

17. **Hash seed under `python -I`.** `python -I` ignores `PYTHONHASHSEED`, so a builder run as `PYTHONHASHSEED=0 python -I …` is not byte-reproducible unless it re-executes itself. `acl1_build.py` now re-executes with the seed set. The earlier S1 builders check only the environment variable, so they would be affected if run with `-I`; the documented commands do not use `-I` for them.
18. **The stored Hugging Face token has expired.** It makes even public downloads fail (401) unless `HF_HUB_DISABLE_IMPLICIT_TOKEN=1` is set. Execution sessions must set this, or refresh the token, to download Granite on gpu-node-2.

## 6. Venue-related

19. **The manuscript is in Typst.** ACL requires its official LaTeX template; this workstation has no LaTeX toolchain.
20. **The ARR deadline for ACL 2027 is 4 Jan 2027.** Tier 1 cannot complete before it unless the GPU is repaired immediately. Choosing a venue and cycle is the owner's decision.
