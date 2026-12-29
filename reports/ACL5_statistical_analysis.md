# ACL5: statistical analysis (D-108, Tier 2)

## 1. Procedure (as registered)

**Code and hashes.** `paper1-post-training/acl/acl5_analyze.py` was frozen in `results/ACL5_freeze.json`, together with the 44 hashed files including items, subsets and plan. It was tested on synthetic rows (`tests/test_acl5.py`). Before the run, all 44 freeze hashes and all 30 sealed-file hashes were re-verified, with no mismatch.

**Run.** The analysis ran **once**, at 09:03 ET on 2026-12-29 → `results/ACL5_analysis.json`.

**Units.** A K-list item is an item; the independent unit is a cluster:

| Benchmark | Cluster | Clusters |
|---|---|---|
| BFCL | the offered function set (live categories reuse sets) | 1,307 for 2,672 decision items; 420 for the 1,112 forced-choice items |
| When2Call | the BFCL v2 source item; `tool_call`, `cannot_answer` and `request_for_info` variants stay together | 1,035 |
| MetaTool | the query, so the similar / reliability pair stays together | 792 |

The 10,117 items are therefore not treated as 10,117 independent requests.

**Bootstrap.**
- Paired cluster bootstrap, 10,000 resamples, seed 108201, with one fixed resample set per (benchmark, subset, selector).
- AUROC is recomputed under cluster weights in each resample (`wauroc`, checked against brute force with ties and weights).
- A second bootstrap over gold tools is reported for every primary contrast.

**Multiplicity and effect sizes.** Holm over the ten primary contrasts. Minimum meaningful effect +3 pp for accuracy, +3 AUROC points.

**Classes.** These are the registered D-106 classes, with amendment A1 applied ([amendments](ACL5_preregistration_amendments.md)): a significant *negative* effect is "not supported (opposite direction)". This changes three labels and no hypothesis class.

## 2. Primary contrasts

| Id | Effect [95 % CI] | Tool-cluster CI | Raw p | Holm p | Class (A1) |
|---|---|---|---|---|---|
| T1g_bfcl | +2.2 [+1.2, +3.3] | [+1.1, +3.5] | < 0.001 | < 0.001 | supported, below +3 |
| T1q_bfcl | +2.9 [+1.5, +4.4] | [+1.4, +4.6] | < 0.001 | < 0.001 | supported, below +3 |
| T1g_mt | +7.3 [+5.2, +9.5] | [+4.4, +10.3] | < 0.001 | < 0.001 | **supported** |
| T1q_mt | −2.0 [−4.5, +0.4] | [−5.4, +1.3] | 0.109 | 0.218 | not supported (upper bound < +3) |
| C1g_bfcl | −3.4 [−4.8, −2.1] | [−5.4, −1.7] | < 0.001 | < 0.001 | not supported (opposite direction) |
| C1q_bfcl | −3.0 [−4.6, −1.7] | [−5.3, −1.1] | < 0.001 | < 0.001 | not supported (opposite direction) |
| C1g_w2c | +0.5 [−0.7, +1.7] | [−2.8, +3.5] | 0.435 | 0.435 | not supported (upper bound < +3) |
| C1q_w2c | −2.1 [−3.2, −1.0] | [−5.5, +1.1] | < 0.001 | < 0.001 | not supported (opposite direction) |
| C1g_mt | +1.9 [+1.4, +2.5] | [+1.2, +2.7] | < 0.001 | < 0.001 | supported, below +3 |
| C1q_mt | +1.5 [+0.8, +2.1] | [+0.8, +2.2] | < 0.001 | < 0.001 | supported, below +3 |

Raw p-values and the remaining fields are in `results/ACL5_analysis.json → primary`. The tool-cluster bootstrap widens the When2Call intervals: When2Call items reuse BFCL live tools across many source items. No class would change under it, except that C1q_w2c's CI would cover 0.

**Non-significance is not equivalence.** T1q_mt (−2.0, CI to +0.4) and C1g_w2c (+0.5, CI to +1.7) exclude effects of +3 or more. They do not show that the arms are equivalent.

## 3. Registered robustness

| Primary | strict_unseen_tool | history_clean | seed 43 |
|---|---|---|---|
| T1g_bfcl | +2.0 [+1.0, +3.1] | (empty) | +2.0 [+1.0, +3.0] |
| T1q_bfcl | +3.0 [+1.6, +4.7] | (empty) | +2.9 [+1.6, +4.3] |
| T1g_mt | +7.5 [+5.3, +9.8] | +7.3 [+5.2, +9.6] | **+0.5 [−1.6, +2.6]** |
| T1q_mt | −1.9 [−4.4, +0.4] | −2.0 [−4.4, +0.4] | −3.4 [−6.1, −0.8] |
| C1g_bfcl | −3.9 [−5.4, −2.5] | (empty) | −2.9 [−4.4, −1.5] |
| C1q_bfcl | −3.5 [−5.2, −2.0] | (empty) | −2.6 [−4.0, −1.3] |
| C1g_w2c | +1.2 [−0.1, +2.5] | not estimable (8 decision items; bootstrap degenerate, NaN) | +3.8 [+2.3, +5.3] |
| C1q_w2c | −1.4 [−2.6, −0.1] | not estimable | +0.5 [−0.7, +1.6] |
| C1g_mt | +1.9 [+1.3, +2.5] | +1.9 [+1.3, +2.5] | +1.4 [+0.9, +1.9] |
| C1q_mt | +1.4 [+0.8, +2.1] | +1.5 [+0.9, +2.1] | +2.0 [+1.4, +2.7] |

The official_eligible subset gives the same values to within 0.1 (`secondary["<id>|subset=official_eligible"]`).

**The only supported primary, T1g_mt, is robust on the clean subsets but not seed-robust.** The registered decision rule uses seed 42 and the clean subsets; seed robustness is a registered secondary criterion. Both are reported.

## 4. Hypotheses and decision (registered rule, `acl5_analyze.decide`; unchanged by A1)

| | Granite | Qwen | Overall | Basis |
|---|---|---|---|---|
| H1 | partially supported | inconclusive | **partially supported** | T1g_mt supported; BFCL below +3; T1q_mt not supported |
| H2 | inconclusive | inconclusive | **inconclusive** | no C1 supported; MetaTool below +3; BFCL negative |
| H3 | | | **not supported** | neither H1 nor H2 holds in both families |
| H4 | 1 of 3 | 1 of 3 | **partially supported** | E3 − E1b ≥ +3 with CI > 0 on When2Call only |
| H5 | | | **supported** | 0 of 12 joint-accuracy checks ≤ −3 pp with CI < 0 |

**Registered Tier 3 decision: CONDITIONAL GO.** H1 is not "not supported / inconclusive" in both families, H5 holds, and the GO conditions are not met.

## 5. Realised power

| Contrast group | Realised CI half-widths | Prospective MDE (§7 of the preregistration) |
|---|---|---|
| T1 BFCL | about 1.0–1.5 pp | 4.4 pp |
| T1 MetaTool | about 2.2–2.5 pp | 4.4 pp |
| AUROC contrasts | about 0.6–1.6 points | — |

The study was powered as planned or better. The small BFCL effects are therefore estimated precisely: below +3 because of the ceiling, not because of noise.

## 6. Deviations and disclosures

1. **Amendment A1** (post-run label correction; no decision change).
2. **Degenerate bootstrap.** The When2Call history_clean AUROC bootstrap is degenerate (NaN; 4 occurrences in the JSON), and the rule does not use it.
3. **Exploratory analyses** (`results/ACL5_exploratory.json`: forced choice by K, minimal pairs) were written after the run and are labelled exploratory.
4. **The test splits are spent.**
