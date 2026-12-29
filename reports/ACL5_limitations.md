# ACL5 limitations (D-108, Tier 2)

## Benchmark status and construction

1. **No official benchmark scores.** BFCL and MetaTool were evaluated routing-only on official items, and When2Call through a label map. None of the numbers can be compared with leaderboards, and none may be reported as a BFCL, When2Call or MetaTool score.
2. **Arguments are not scored.** The router predicts a tool name or NO_CALL. BFCL's official task also scores arguments, so a correct name with wrong arguments counts as correct here.
3. **The official prompt protocols are replaced.** The frozen D-107 prompt replaces When2Call's MCQ likelihood protocol and MetaTool's instruction and few-shot prompt. Results measure the D-107 router on these items, not the models on the benchmarks as designed.
4. **`request_for_info` is not evaluated as a decision.** The router does not see parameter schemas, so it cannot detect a missing argument. These items are descriptive only.
5. **Distribution differences from training:**
   - **Candidate count:** BFCL and When2Call are mostly K ≤ 4, with 1,376 BFCL items at K = 1. K = 1 never occurs in training, where K is 5–100. Forced choice is near ceiling there (92–97 %), which limits what tool-selection contrasts can show.
   - **NO_CALL construction:** the external NO_CALL items are easier than the D-107 hard negatives (base AUROC 0.76–0.95 vs 0.51–0.56).
6. **MetaTool data quality.** Queries are LLM-generated, some are vague or read as assistant turns (especially in Subtask 2), and labels are the official ones without human review.

## Independence and contamination

7. **BFCL and When2Call are one source.** When2Call test is derived from BFCL v2 live (3,266 of 3,394 items map to BFCL v4 items). The design treats them as one source group; MetaTool is the only independent second group.
8. **No BFCL item is project-history-clean.** Every eligible item was evaluated in earlier phases (the D-016 dev / holdout split, UTRB-era benches, confirm3), and 2,404 of 2,710 When2Call test items match those requests. None was training data for the evaluated checkpoints. The history-clean BFCL subset is empty, and the When2Call one cannot support the decision contrasts. Earlier design choices (prompt condition, decoding) were made with BFCL dev results visible.
9. **Pre-training exposure is unknown** for all three benchmarks. MetaTool and BFCL predate both base models. Results are "external to this study's training data", not "uncontaminated".

## Statistical and design limits

10. **Two families, two seeds.** H3 is not supported, and the only fully supported tool-selection effect (Granite MetaTool +7.3) does not reproduce at seed 43 (+0.5). The study cannot separate family, seed and benchmark effects beyond what is reported, and it supports no universal-generalization claim.
11. **The H5 regression rule covers joint accuracy only.** Large missed-call increases from hard-negative SFT (CALL accuracy −4 to −28 pp vs standard SFT; −40 pp vs base for Qwen on MetaTool similar) sit inside unchanged joint accuracy. They are reported as registered secondary results but do not enter the decision rule. This was a design choice, and in hindsight it is a weakness.
12. **H4 is registered for the hard-negative arm only.** Standard SFT passes the equivalent check more often (5 of 6 cells with CI > 0), but that is a secondary result.
13. **Label direction.** The class function mislabelled significant negative effects (amendment A1). The correction is mechanical and changes no hypothesis class, but it was written after the run.
14. **Degenerate subsets.** When2Call history-clean AUROC intervals are not estimable (8 decision items).
15. **Matched-call-rate comparisons are oracle comparisons.** The rate is set on the test split; they are descriptive only.
16. **The test splits are spent.** Any further method comparison needs new held-out data. MetaTool Subtask 2's remaining queries are not independent of Subtasks 1 / 3, because queries are shared.

## Scope

17. **Excluded:**
    - parallel, multi-turn and argument-level BFCL;
    - When2Call's LLM-judge split;
    - MetaTool's awareness and multi-tool tasks;
    - optimized prompt baselines (Tier 3);
    - a third model family;
    - human label validation.
18. **The transferred-prompt arm (D-107 M2) was not re-run externally.** No claim is made about prompt baselines on these benchmarks.
