# ACL5: external benchmark results (D-108, Tier 2)

**Question.** Do the D-107 post-training findings hold on independent public benchmarks? The D-107 checkpoints are used frozen: no new training, no prompt, threshold or adapter changes.

**Answer in one paragraph.** Partly, and less than in-distribution.

- **Joint routing accuracy.** Standard SFT (E2) improves it on every benchmark in both families, by +2.3 to +17.3 pp. This mostly comes from fewer unnecessary calls. On When2Call it clearly exceeds what re-thresholding the base model achieves.
- **Tool selection (forced choice).** Gains are small where the base model is already near ceiling: BFCL +2.2 / +2.9, below the +3 pp minimum. On MetaTool they are inconsistent: Granite +7.3 at seed 42 but +0.5 at seed 43, and Qwen −2.0.
- **Call decision.** Hard-negative SFT (E3) does **not** improve CALL vs NO_CALL discrimination beyond standard SFT externally. Its AUROC is −3.4 / −3.0 points on BFCL, +0.5 / −2.1 on When2Call, and only +1.9 / +1.5 on MetaTool.
- **Missed calls.** E3 mostly shifts the model towards abstaining, and it misses many more needed calls than E2: −4 to −28 pp CALL accuracy. This replicates at seed 43.

The registered decision is **CONDITIONAL GO** ([ACL5_research_decision.md](ACL5_research_decision.md)).

**Status of every number below:**
- BFCL v4 single-turn and MetaTool Task 2 are **routing-only evaluations of official items**;
- When2Call is an **adapted** evaluation (`tool_call` → CALL, `cannot_answer` → NO_CALL, `request_for_info` reported separately);
- **none is an official benchmark score**.

The primary subset is ckpt_clean on the test splits. Full tables (rendered from `results/ACL5_analysis.json`) are in [results/ACL5_tables.md](../results/ACL5_tables.md).

## What ran

**Window.** One gpu-node-1 window, inference only:
- the shared 7B was down **20 min 48 s** (08:40:35 → 09:01:23 ET) and was restored and verified;
- about 0.35 exclusive GPU-hours;
- peak 75 °C, no Xid ([results/ACL5_window_acl5_w1.json](../results/ACL5_window_acl5_w1.json)).

**Arms.** Five served arms per family: E0 base, E2 / E3 standard / hard-negative SFT at seed 42, E4 / E5 at seed 43. Two arms are derived from E0: E1 (frozen D-107 threshold) and E1b (threshold calibrated on the benchmark's dev split). All 8 adapters matched their D-107 sha256 before serving.

**Scale.** 101,170 evaluation rows (two requests each).
- dev gate: 30 / 30 pass;
- sealed completeness: 30 / 30 pass;
- 0 skipped rows;
- forced-choice INVALID 0 % on dev;
- greedy invalid ≤ 1.5 % on test.

**Analysis.** The registered analysis ran once at 09:03 ET; the code and sealed-row hashes matched the freeze.

| Benchmark (status) | Test items (ckpt_clean) | Clusters | NO_CALL prevalence | K |
|---|---|---|---|---|
| BFCL v4 single-turn (routing-only) | 2,672 decision items; 1,112 forced (K ≥ 2) | 1,307 (420 forced) | 36.4 % | 1–37 (half K = 1) |
| When2Call test (adapted) | 1,861 decision items, plus 843 `request_for_info` | 1,035 | 44.4 % | 1–37 |
| MetaTool Task 2 (routing-only) | 1,584 decision items (similar + reliability), plus 1,315 scenario | 792 | 50.0 % (decision items) | 10 (scenario 5–15) |

## Levels (ckpt_clean test; decision items; forced = K ≥ 2 tool items, MetaTool similar)

| Family | Benchmark | Arm | Joint | Forced | CALL acc | NO_CALL acc | Call AUROC |
|---|---|---|---|---|---|---|---|
| Granite | BFCL | E0 / E2 / E3 | 82.8 / 85.3 / 81.7 | 94.4 / 96.6 / 95.8 | 93.9 / 94.9 / 90.9 | 69.8 / 73.0 / 71.0 | 0.901 / 0.919 / 0.885 |
| Granite | When2Call | E0 / E2 / E3 | 68.5 / 76.5 / 75.3 | 92.7 / 94.9 / 94.3 | 90.1 / 91.8 / 87.3 | 48.1 / 62.0 / 65.4 | 0.790 / 0.861 / 0.866 |
| Granite | MetaTool | E0 / E2 / E3 | 78.0 / 80.2 / 77.8 | 67.7 / 75.0 / 73.5 | 74.2 / 71.5 / 65.4 | 97.7 / 99.5 / 99.9 | 0.945 / 0.960 / 0.979 |
| Qwen | BFCL | E0 / E2 / E3 | 77.8 / 83.8 / 78.0 | 92.8 / 95.7 / 95.3 | 96.0 / 96.0 / 82.6 | 54.4 / 67.4 / 74.9 | 0.864 / 0.908 / 0.877 |
| Qwen | When2Call | E0 / E2 / E3 | 60.3 / 77.7 / 75.4 | 91.2 / 94.1 / 94.4 | 95.0 / 92.8 / 77.6 | 27.1 / 64.4 / 78.0 | 0.762 / 0.872 / 0.851 |
| Qwen | MetaTool | E0 / E2 / E3 | 64.3 / 79.0 / 73.7 | 76.6 / 74.6 / 77.9 | 94.6 / 70.3 / 54.7 | 57.7 / 99.2 / 100.0 | 0.926 / 0.964 / 0.979 |

On MetaTool scenario items (all CALL, secondary), joint accuracy for E0 / E2 / E3 is:
- Granite 53.7 / 63.3 / 41.9;
- Qwen 65.2 / 56.3 / 22.5.

So hard-negative SFT abstains on most scenario requests that need a tool.

**External call-score AUROC is high even for the base models (0.76–0.95).** The D-107 holdout's NO_CALL items were near-miss hard negatives, where base AUROC was 0.51–0.56. The external NO_CALL items are offered unrelated tools (BFCL irrelevance) or have the gold tool removed (When2Call, MetaTool), which is an easier call decision.

## Primary contrasts (Holm over ten; labels after amendment A1)

| Id | Contrast | Diff [95 % CI] | Holm p | Class | Seed 43 |
|---|---|---|---|---|---|
| T1g_bfcl | Granite E2 − E0 forced, BFCL | +2.2 [+1.2, +3.3] | < 0.001 | supported, below +3 | +2.0 [+1.0, +3.0] |
| T1q_bfcl | Qwen E2 − E0 forced, BFCL | +2.9 [+1.5, +4.4] | < 0.001 | supported, below +3 | +2.9 [+1.6, +4.3] |
| T1g_mt | Granite E2 − E0 forced, MetaTool | **+7.3 [+5.2, +9.5]** | < 0.001 | **supported** (robust on strict-unseen and history-clean) | **+0.5 [−1.6, +2.6]** |
| T1q_mt | Qwen E2 − E0 forced, MetaTool | −2.0 [−4.5, +0.4] | 0.218 | not supported | −3.4 [−6.1, −0.8] |
| C1g_bfcl | Granite AUROC E3 − E2, BFCL | −3.4 [−4.8, −2.1] | < 0.001 | not supported (opposite direction) | −2.9 [−4.4, −1.5] |
| C1q_bfcl | Qwen AUROC E3 − E2, BFCL | −3.0 [−4.6, −1.7] | < 0.001 | not supported (opposite direction) | −2.6 [−4.0, −1.3] |
| C1g_w2c | Granite AUROC E3 − E2, When2Call | +0.5 [−0.7, +1.7] | 0.435 | not supported | +3.8 [+2.3, +5.3] |
| C1q_w2c | Qwen AUROC E3 − E2, When2Call | −2.1 [−3.2, −1.0] | < 0.001 | not supported (opposite direction) | +0.5 [−0.7, +1.6] |
| C1g_mt | Granite AUROC E3 − E2, MetaTool | +1.9 [+1.4, +2.5] | < 0.001 | supported, below +3 | +1.4 [+0.9, +1.9] |
| C1q_mt | Qwen AUROC E3 − E2, MetaTool | +1.5 [+0.8, +2.1] | < 0.001 | supported, below +3 | +2.0 [+1.4, +2.7] |

AUROC differences are in points (×100). Seed-43 columns replace E2 with E4 and E3 with E5.

## Hypotheses (registered rules; [ACL5_statistical_analysis.md](ACL5_statistical_analysis.md))

| Hypothesis | Granite | Qwen | Overall |
|---|---|---|---|
| H1 external tool discrimination (standard SFT) | partially supported | inconclusive | **partially supported** |
| H2 external call-decision discrimination beyond standard SFT (hard negatives) | inconclusive | inconclusive | **inconclusive** (three of six contrasts significantly *negative*) |
| H3 cross-family replication | | | **not supported** |
| H4 gains not explained by the threshold (E3 beats the dev-calibrated base E1b by ≥ +3 pp) | 1 of 3 benchmarks | 1 of 3 | **partially supported** (When2Call only; standard SFT E2 beats E1b with CI > 0 in 5 of 6 family × benchmark cells, by ≥ +3 pp in 3) |
| H5 no material negative transfer (joint accuracy) | | | **supported** (no joint regression ≤ −3 pp) |

H5 covers joint accuracy only. Large **missed-call** regressions for hard-negative SFT sit inside unchanged joint accuracy ([ACL5_call_decision_analysis.md](ACL5_call_decision_analysis.md)).

## Reproduction

```bash
python3 -I paper1-post-training/acl/acl5_build.py                       # items (needs data/raw/{bfcl_v4,when2call,metatool})
HF_HUB_OFFLINE=1 .venv-bfcl/bin/python -I paper1-post-training/acl/acl5_embed.py
.venv/bin/python -I paper1-post-training/acl/acl5_contamination.py      # subsets
bash scripts/acl5_run.sh 200                                            # gpu-node-1 window (owner authorization required)
.venv/bin/python -I paper1-post-training/acl/acl5_analyze.py --arms results/ACL5_arms.json
.venv/bin/python -I paper1-post-training/acl/acl5_class_fix.py          # amendment A1 labels
.venv/bin/python -I paper1-post-training/acl/acl5_exploratory.py        # exploratory
.venv/bin/python -I paper1-post-training/acl/acl5_tables.py
```

The test splits are **spent**: they were evaluated once, and no further method may be tuned or re-evaluated on them.
