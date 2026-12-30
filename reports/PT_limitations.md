# Paper 1 — Limitations (status after the replication session, D-078)

This lists what prevents stronger conclusions from the Paper 1 evidence. Every limitation below is a property of the measured experiments, not a proposed remedy.

## Data and labels

1. **No human annotation.**
   - **Rule-labelled items:** hard-track labels (the gold kept by rule against lexically competitive distractors) and gold-removed NO_CALL labels (the `could_satisfy` rule) are not human-verified.
   - **Affected results:** all hard-track results, and NO_CALL results on gold-removed items, are **provisional**.
   - **Annotation packet:** prepared, but no labels exist (`paper1-post-training/annotation/`).
2. **Strong lexical shortcut.**
   - **How strong:** a per-item BM25 router already picks the gold on 94–98% of seen- and unseen-tool items, test and confirm (`results/PT_R1_audit.json`).
   - **Consequence:** those tracks mostly measure NO_CALL decisions and the residual non-lexical cases.
   - **Where routing is not keyword-solvable:** only the hard track (BM25 21–22% correct) and the items where BM25 is wrong; these are smaller and provisional.
3. **Functional aliases.**
   - **How many:** 184 / 600 test and 157 / 500 confirm unseen-tool items have a gold whose description is near-identical (token Jaccard ≥ 0.5) to a trained tool under another name.
   - **How results are reported:** with and without them, plus a "novel functionality" tier (Jaccard < 0.3; 165 test and 114 confirm items).
   - **Caveat:** token Jaccard is a proxy for functional novelty, not a semantic judgement.
4. **Small unseen-family track on confirm.** Only 88 unused BFCL / When2Call-test rows remained (target 250), so family CIs on confirm are wide.
5. **Confirm composition.**
   - **Source region:** 334 of 1,688 confirm rows come from the training region (never trained on; same skeleton and near-duplicate exclusions), because the reserved region was exhausted for seen-tool and dataset-irrelevance rows.
   - **Check:** results are also reported on the reserved rows only.
6. **Synthetic, public tool registry.**
   - **What the registry is:** xLAM / Glaive / BFCL / When2Call descriptions, a mostly single-sentence style, and candidate sets of K ≤ 20.
   - **Consequence:** no claim about enterprise tool registries, long descriptions, or hundreds of candidates.

## Design

7. **Seeds.**
   - **What exists:** three seeds for Qwen SFT and GRPO from base; one seed for D (SFT → GRPO), C-ext and the exposure-matched SFT; one seed for every Granite arm.
   - **Statistics:** seed spread is reported, but three seeds give only a rough estimate of training variance.
   - **Interpretation:** the confirm CIs are evaluation uncertainty conditional on those seeds.
8. **Two model families, both small.** Qwen2.5-1.5B and Granite 3.1 2B. Llama 3.2 3B (preferred) was not accessible (gated). Results may not transfer to larger models or other families.
9. **One GRPO recipe.**
   - **What was fixed:** a binary decision reward, lr 1e-5, β 0.04, G = 8, LoRA r16.
   - **Consequence:** no claim that GRPO *cannot* match SFT; only that this recipe did not, at the measured budgets.
   - **Untested:** larger learning rates, other KL coefficients, larger groups, curriculum or hard-item pools.
10. **Compute matching is approximate.**
    - **SFT checkpoint times:** SFT GPU time per checkpoint assumes linear time in steps.
    - **GRPO token counts:** approximate (prompt tokens estimated with the pool mean).
    - **What is reported:** wall-clock on one RTX 3090 (GRPO includes rollout generation with HF `generate`, not vLLM). A faster rollout engine would shift the GRPO curve left.
11. **Reused test split.** The original test split has been opened. In this session it serves only regression, seed replication and fixed-list curves, but its numbers are no longer blind; the fresh confirm split carries the new confirmatory claims.

## Scope

12. **Single-decision routing only.** No argument generation, tool execution, multi-turn or multi-tool calls, and no online learning (Paper 2, not started).

## Frontier comparison (D-080)

13. **No paired frontier comparison on the Paper 1 split.**
    - **What exists:** the frontier model (Kimi K3.1) was evaluated on the Baseline P1-B benchmark only.
    - **Consequence:** trained-router vs frontier statements need a separately registered evaluation on identical items.
    - **Frontier-run caveats:** that run is non-deterministic (temperature unsupported), and its cost is estimated at Kimi K3 prices.
14. **The paired Kimi comparison is one non-deterministic run** (D-082).
    - **Run:** Kimi K3.1 on the Paper 1 confirm split. Temperature cannot be set, so repeated runs can differ (dev smoke tests differed by 2.5 pp on 40 items).
    - **Not a sealed confirmation:** the split had been analysed before.
    - **Cost:** estimated at Kimi K3 prices.
    - **Scale comparison:** now interface-matched (D-083). The Kimi K = 100 position variants were not run (budget).
    - **Generality:** one frontier model only; claims do not extend to "frontier LLMs" in general.
15. **Scale-benchmark tool overlap.** Half of the scale gold tools (105 / 210) and about 80% of candidates are Paper 1 training tools. There is no request overlap. Scale results are "unseen requests over a mostly trained registry".
16. **Functional equivalence is not measured.** Hard distractors were built dissimilar to the gold, so confusion between genuinely equivalent tools is untested. Paraphrase perturbations were not run (they would need an LLM rewriter).
17. **Latency setups differ.** Local latencies come from a dedicated RTX 3090; 7B latency from a shared service; Kimi latency from Bedrock at concurrency 4. Local GPU costs rest on stated assumptions ($0.25–2.00 per GPU-hour, 10–100% utilisation).

## Methodological phase (D-086)

18. **N3 / N4 are single-seed pilots.** The N4 GRPO arms failed in D-086 (OOM) and were completed in D-087 with a memory-only fix (generation chunk 16; the sampled rollouts therefore differ from a 64-chunk run). The dynamic-sampling arm completed 59 steps vs 74 for the others in the same 30-minute budget.
19. **N2 labels are rule-derived:**
    - **Ambiguity:** 16% of eval items are flagged (a distractor at cosine 0.80–0.88 to the gold).
    - **NO_CALL track:** dataset-irrelevance labels with plausible tools; the very low NO_CALL accuracy of earlier models may partly reflect label ambiguity.
    - **No human annotation.**
20. **Held-out families:** the held-out-family track is unseen only for N2-trained arms (the original checkpoints saw those tools).
21. **N2 eval no longer sealed.** It was inspected in D-086 before the GRPO arms were evaluated on it (D-087). GRPO results on it are registered-pilot results, not confirmatory. A fresh confirmation set is required for any claim.
22. **The threshold-shift analysis is post-hoc.** The "selection accuracy when both models call" check was run after the freeze and was not registered. Greedy-only outputs give one operating point per checkpoint, so call-rate-matched comparisons are not yet possible (they need call scores).
23. **G4 passes by construction** for dynamic sampling and anchoring, which select or create mixed groups. It measures signal use, not learning.
24. **N7 call scores are first-token approximations** (top-20 log-probs; name-prefix splitting; floor effects for the base model; drift with K). The downward matched-call-rate results are exact given the score. Upward matching and forced-choice discrimination need inference (N7-B, not run).
25. **The N7 two-stage composite is post-hoc** (one dev-chosen threshold on an inspected set) and is not evidence for a trained decoupled method.
26. **N7-B scores:** vLLM returned post-constraint log-probs, so sequence-level call scores could not be computed. All score-based N7-B results use the first-token score. Forced-choice accuracy is score-free but differs from deployed behaviour (no NO_CALL option).
27. **N7-B invalid forced outputs:** 1 dev item (6 of 9 models) and 1 eval item (Base), counted as wrong. The probable cause is prefix-overlapping candidate names; it is unconfirmed because the raw constrained text was not stored.
28. **N2-confirm2 is smaller than targeted** (610 requests vs 1,000–1,500), because few genuine, independent NO_CALL rows remain. Unseen-family coverage is 8 requests (descriptive only). Its unseen golds were shown in earlier Baseline evaluations (inference only). The ambiguity flags are heuristic and unverified.
29. **N7-E mechanisms are within-K associations**, not causal estimates. Distractor density, context length and description length co-vary.
30. **N9 functional relations are lexical rules, not validated.** The ten relation tags come from name / description heuristics. `equivalent` pairs are excluded and `unclassified` ones are flagged, but false negatives (a "distractor" that is also correct) cannot be ruled out without annotation.
31. **N9 ambiguity is confounded with density.** Flag rates are 0% (low), 39% (mid) and 70% (high) in diag; there are 2.2 possibly-equivalent near-duplicates per K = 100 high item. Within-triple density effects may partly reflect label noise. Arm differences are biased toward zero, not inflated.
32. **The N9 diag set is supply-limited.** It has 396 requests (planned 450) and 239 golds (≤ 4 requests per gold), and golds must have ≥ 24 valid near-duplicates, which selects dense registry regions. The primary MDE is ≈ 3.9–5.1 pp, so a +3 pp effect has ~40–60% power. Diag measures seen-tool discrimination only; unseen-tool and held-out-family checks rely on the inspected N2 eval.
33. **Uneven N9 relation coverage.** 55–60% of near-duplicates are "same operation, different entity"; creation vs modification is nearly absent. Per-relation results can only be descriptive.
34. **Pre-existing N2 / confirm2 overlap.** One N2 `train_hn` request (trained by S-HN and the arms derived from it) near-duplicates confirm2 request p034485 (TF-IDF 0.842). N8's one-directional TF-IDF check missed it. It is registered for exclusion in any future confirm2 analysis.
35. **N9 runtime and memory are estimates** (scaled from N3), until the in-window preflight measures them.
36. **UTRB-v1 is development-era.** It is the inspected N2 eval minus 32 training-overlapping requests. It is the fixed primary benchmark for comparisons, not a confirmation set. Confirmatory claims need confirm2, after a method and protocol freeze.
37. **UTRB-v1 is incomplete today.** The 7B, Kimi, the SFT / GRPO seeds 43 / 44, SFT → GRPO and filtered / extended GRPO have no predictions on it, so the 3-seed rows and the frontier reference are missing. Original GRPO has no forced-choice rows.
38. **Legacy benchmarks are not clean under the UTRB rules.** PT test and PT-R1 confirm contain 42–51 near-duplicate requests relative to PT SFT data (trigram ≥ 0.5 / TF-IDF ≥ 0.80). PT-R1 shares 194 requests with Baseline train (this affects the CPU supervised baseline only). Their published results stand with this caveat.
39. **UTRB NO_CALL is distribution-matched to N2 / N9 training**, which uses the same NO_CALL construction. This favours those arms on NO_CALL; it is not item contamination.
40. **The ambiguity analysis is lexical.** "Lexically ambiguous" and "contradicting" are token- and BM25-based proxies. A request can identify a tool by paraphrase. The density-error attenuation (−18.1 → −4.7 pp) is associational and single-seed. The human-validation packet (180 items) is prepared but not annotated.
41. **The Kimi cost estimate is not billing.** It uses the "Kimi K3" list price (K3.1 is not listed) and bills every prompt token at the cache-write price.
42. **UTRB NO_CALL measures a convention.** NO_CALL items carry request-matched "plausible" tools. The tools models call on them are as request-similar (bge-m3 cosine about 0.60–0.63) as correct tools (about 0.61–0.64). Only N2-trained arms learned to abstain there. Overall accuracy and NO_CALL comparisons with Kimi, the 7B and PT-era models are convention-dependent.
43. **UTRB distractors were mined with BM25 and bge-m3.** The request's BM25 top tools and the gold's bge-m3 neighbours are distractors at every K, so the retrieval routers are adversarially disadvantaged. BM25's argmax is the same distractor at every K.
44. **Kimi:** joint routing only (no constrained decoding on Bedrock); no call scores; sampling parameters unsupported; non-deterministic decoding; proxy (K3) pricing; one run. The unambiguous high-density contrast rests on 200 items / 77 requests.
45. **Latency and throughput come from different environments** (window load, shared service, Bedrock, CPU) and are not hardware-normalised. The 7B ran at 8 workers on a shared service.
46. **Single seed** for every UTRB-v1 row except original SFT / GRPO (3 seeds). The 7B and Kimi are single runs.
47. **The P1-E4 hybrid was not evaluated on UTRB-v1:** its native-prompt 1.5B and P1-E 7B components do not exist on these items.
48. **Confirm2 is a single evaluation of single runs.** There are three training seeds only for original SFT / GRPO. C4 and C5 "no difference" are not equivalence tests. The held-out-family track has 8 requests. Confirm2 labels are rule-derived (N8), not human-validated.
49. **The best GRPO arm was frozen from UTRB-v1** (a tie broken by the earlier registered pair). The confirm2 NO_CALL construction (genuine irrelevance rows) differs from UTRB-v1's, which is why C2 reversed. Neither construction is human-validated.
50. **Kimi on confirm2:** one run, joint only, proxy pricing. One aggregate count was displayed before the frozen analysis ran.
51. **S1 is screening on UTRB-v1, a development-era benchmark inspected since D-086.** confirm3 (440 requests, below the ~640 target) is sealed and was not evaluated. No S1 result is a confirmation.
52. **S1 tested one optimizer (a single error-driven Kimi K3.1 rewrite) on 169 of 6,444 tools, for two 1.5B checkpoints.** Iterative / coordinated optimizers, uniform full-catalogue rewrites, larger routers and the frontier model were not tested. Semantic preservation was checked automatically (rule checks plus a two-call LLM judge), with no human validation. The judge reverted 28 L3 texts but only 1 L1 and 0 L2, so the modified sets differ slightly.
53. **S1 interference is library-level.** Edits were evaluated together, so per-edit causal effects are not identified. Serving nondeterminism changes 0.65–1.5% of predictions on identical prompts (the base L0 re-run agreed with the stored D-094 rows on 97.8% of items). The partition and attraction analyses in `S1_posthoc.json` are exploratory.
54. **S2 (agent-side prompts) is a one-window screening pilot on UTRB-v1.** Arms: P0–P4 and P4-flat; no GEPA, iterative whole-prompt, hand rule, module ablations or 7B / frontier targets. The gated loop accepted no edit, so P4 equals P1. The NO-GO applies to these instructions on 1.5B routers. The P2 placebo shows that adding about 220 system tokens alone hurts; length, position and wording are not separated. SFT was trained only with the original system prompt.
55. **S3 (7B transfer) is screening on UTRB-v1 with one 7B checkpoint.** The prompts were optimized on 1.5B (in practice unedited: P4 = P1) and only transferred; no 7B-specific optimization was run, so the null 7B effect does not show such optimization would fail. Two checkpoints do not identify a size effect. On 7B, P(NO_CALL) is outside the top-20 first-token log-probs on 34–41 % of rows, so its AUROC is partly a P(call) ranking. Latency was measured with a warm prefix cache on shared hardware; `s3_unified.py` and the P1 / P4 send-order latency correction were added after the freeze (descriptive).
56. **S4 (7B-specific prompt optimization) is screening on UTRB-v1 with one 7B checkpoint and one optimizer, the 7B itself** (temperature 0.7, one seed per candidate). No frontier optimizer or GEPA-scale search was run. The V2g gate is weak (paired SE ≈ 0.7 pp vs a +0.5 pp threshold); it rejected all 9 Q3 candidates on protected metrics, so Q3 = P0 and C1 measures run-to-run noise. Rounds 2–3 re-drew from the same state. Q-Control repeats the protocol sentence (a generation flaw frozen as generated). P0-Cal maps invalid outputs to the forced tool. `s4_unified.py` was added after the freeze (descriptive).
57. **E2 (GEPA) is screening on UTRB-v1, in one configuration.**
    - **Configuration:** official `gepa` 0.1.4; Qwen2.5-7B as both target and reflection model (non-thinking); seed 0, one run; 5,004 metric calls; minibatch 3 with binary scores (ties dominate acceptance).
    - **Meta-prompt:** the registered meta-prompt replaces GEPA's "niche facts" paragraph. Its wording ("a fixed final sentence … appended automatically") led every accepted candidate to instruct an appended answer sentence (invalid outputs +0.4 to +1.2 pp).
    - **Untested:** a corrected template, a stronger or frontier reflector, merge, other seeds and larger budgets.
    - **Arm identity:** the registered GEPA arm is P0, by the validation-only deployability rule. GEPA-native is descriptive.
    - **Not confirmation:** no E2 result is a confirmation. The registered GEPA arm (= P0) has a confirm3 contrast of zero by construction (E1); GEPA-native on confirm3 is descriptive.
58. **E1 (confirm3) confirms only the preselected arms, once, on seen tools.**
    - **Coverage:** six input-side arms (7B Q2, P3T, QC2, P0-Cal; 1.5B base L3, P3), SFT, the 1.5B base, the 7B P0 and GRPO-anchoring (descriptive). Other screened variants, the SFT-checkpoint prompt arms, the hard-negative arms and Kimi were not evaluated.
    - **Independence:** independent of every evaluated checkpoint's training data and of every optimizer input, but not globally untouched. Tool requests come from archived Phase-2 SFT rows (219 / 220), and NO_CALL requests have Phase-1 BFCL evaluation exposure (203 / 220). All tool requests are seen-tool; 191 / 220 have an SFT-training gold.
    - **Labels:** rule-derived. C9 (SFT − 7B +2.73) is decided by 196 disagreement items and is label-dependent.
    - **One pass per arm:** single greedy runs. Two technical interruptions occurred before any row was persisted (amendments A1, A2); the second needed a separately approved second window. Wall-clock exceeded the 8-hour budget while awaiting that approval.
    - **Status:** confirm3 is spent.
59. **D-105 (final audit and manuscript completion) adds no new evidence. It qualifies the existing evidence.**
    - **No human labels:** human annotation and human label review were intentionally declined by the research owner. Human label validation is not done, and the automated audit (F1) does not substitute for it. It establishes structural correctness and independence only; its semantic heuristics flag 11–22 % of tool requests as possibly debatable without judging them.
    - **Post hoc sensitivity (F2):** every analysis was frozen before it ran, but after the registered results were known, so all are exploratory. Intervals are uncorrected, and the oracle thresholds are optimistic by construction.
    - **Exposure:** exposure exclusions are infeasible on confirm3, which leaves 1 tool request or 17 NO_CALL requests after them. Only the familiar-gold exclusion is feasible, and it keeps 29 tool requests.
    - **SFT − 7B on confirm3 is fragile:** not detected without familiar-gold requests; 3 targeted label errors remove it. It is reported as "at least matched".
    - **Input-side joint effects depend on the label mix** (propensity shifts). The 1.5B P3 prompt exceeds +3 pp on an 88 % NO_CALL subset while lowering correct-tool accuracy. Targeted label errors on 2–4 % of confirm3 requests could lift an input-side upper bound to +3 pp.
    - **Construction:** candidate sets are not nested across K (erratum E-01; statistics unaffected).
    - **Release:** the repository declares no licence; the LaTeX version was not produced (no toolchain).
60. **D-106 (ACL extension, Tier 1) ran no new experiment.**
    - **Not run:** the cross-family (Granite 3.1 2B) and family-disjoint (Qwen) post-training experiments are preregistered and frozen but not executed. gpu-node-2's GPU is off the bus (Xid 79). Paper 1 remains single-family.
    - **Exploratory only:** its new numbers are post hoc reanalyses of existing UTRB-v1 / confirm2 predictions on strict subsets defined in this phase.
    - **Leakage:** under strict tool-level rules, UTRB-v1's held-out-family track is leaky for 66 / 142 requests, and the unseen-tool tracks of UTRB-v1 and confirm2 are partly leaky (alias / related-endpoint overlap). The SFT gains survive on the strict subsets.
    - **The new holdout:** one data source (xlam-60k tools), 10 embedding-cluster families (2 small), a narrower training tool set, unknown foundation-model exposure, rule-derived labels.
    - **Other:** Llama 3.2 was not accessible. `python -I` ignores `PYTHONHASHSEED` (builders must re-execute themselves). Full list: [ACL4_limitations.md](ACL4_limitations.md).

61. **D-107 (ACL Tier 1 executed)** replicates SFT's discrimination gain in a second family, but leaves these limits:
    - **Scope:** two model families (1.5–2.5 B), one data source (xlam-60k) and one holdout, which is now spent; two seeds.
    - **Held-out families:** Granite transfer is registered-inconclusive (P4 +3.5 [−0.0, +7.1]).
    - **Baselines:** the dev-calibrated threshold (M1) is weakened by a dev/eval NO_CALL prevalence shift (50 % vs 26 %). The prompt baseline on Granite (M2) is transferred, not optimized.
    - **Hard negatives:** the D-106 abstention concern was not reproducible across seeds. Seed variation in missed-call rates (±1–2.5 pp) is as large as the effects.
    - **Not run:** M5 (GRPO).
    - Full list: [ACL4_limitations.md](ACL4_limitations.md).
62. **D-108 (ACL Tier 2, external benchmarks)** gives only partial external support, and leaves these limits:
    - **Status:** routing-only (BFCL, MetaTool) or adapted (When2Call) evaluations, not official scores; arguments not scored.
    - **Independence:** BFCL and When2Call share a source; BFCL items are all project-history exposed; pre-training exposure is unknown.
    - **Ceiling:** short candidate lists put base forced choice at 92–97 %.
    - **Seeds:** the only supported tool-selection effect (Granite MetaTool) is not seed-robust.
    - **Regression rule:** the registered H5 rule used joint accuracy, which hides hard negatives' 4–28 pp CALL-accuracy cost.
    - **Labels:** amendment A1 corrects a label-direction defect, with no decision change.
    - Full list: [ACL5_limitations.md](ACL5_limitations.md).
63. **D-109 (ACL Tier 3)** supports the post-training and evaluation claims on a new sealed holdout, and leaves these limits:
    - **Prompt optimization:** one optimizer (official GEPA 0.1.4) with a local non-thinking 7B reflector (FP8). 33–46 % of reflections were empty, the budget was 3,000 metric calls per run, and the optimization data had K ≤ 20. Only 1 of 4 runs produced a prompt that differs from P0, so optimizer robustness is not assessable; description-level optimizers are out of scope.
    - **Labels:** the hard NO_CALL lists use the source datasets' own offered tools and are not human-audited. This bounds the size, not the direction, of the hard-negative interaction.
    - **Exposure:** 35–45 % of unseen-tool and unseen-family holdout golds were ACL-1 evaluation golds (new requests); foundation-model exposure is unknown.
    - **Scope:** CALL requests all come from xLAM; two small model families and two adapter seeds (Qwen hard-negative criterion varies by about 5 pp across seeds).
    - **Prevalence:** prevalence curves reweight fixed class pools; they are not independent experiments.
    - **H6:** the consistency score includes degenerate GEPA checks; it is supported for the post-training findings only.
    - Details: [ACL6_research_decision.md](ACL6_research_decision.md) §4.
64. **D-110 (generalization and robustness)** leaves these limits:
    - **NO_CALL construction:** NO_CALL items in both new sets are gold-removed lists. The hard-negative mechanism differs from the dataset-offered lists of ACL-6.
    - **API-Bank:**
      - routing-only, not the official metric;
      - native K ≤ 4;
      - its test split was evaluated twice because of a duplicate-id pipeline defect; the first run is invalid and disclosed.
    - **OLMo:**
      - one seed;
      - family and size are confounded;
      - the in-process adapter reload check was not run (amendment A1).
    - **Phase C:** exploratory (one seed; untuned full-FT learning rate; Adafactor).
    - **Exposure:** foundation-model exposure is unknown; 118 of 240 ACL-7 requests were training inputs of discontinued pre-ACL checkpoints.
    - **Labels:** no human label audit.
    - Details: [D110_research_decision.md](D110_research_decision.md).
65. **D-111 (GRPO)** leaves these limits:
    - **Scope:** one model (Qwen2.5-1.5B); one reward family (group-relative advantages with per-outcome weights, R0 / R1); a fixed 100-step budget from a throughput rule; no checkpoint selection.
    - **Seeds:** G3 and G4 have one seed; only G5 is replicated (seed 43).
    - **Construction mismatch:** GRPO pool NO_CALL items are dataset-irrelevance requests; every evaluation NO_CALL item is a gold-removed twin.
    - **ACL-8:** the unseen-tool track is short (56 / 80); 147 requests were training inputs of discontinued pre-ACL checkpoints (none of D-107 / D-111); 26 near-duplicates excluded.
    - **G3's forced-choice gain** is single-seed and absent on the spent API-Bank set.
    - **Labels:** automatic; no human label audit.
    - Details: [D111_research_decision.md](D111_research_decision.md).
