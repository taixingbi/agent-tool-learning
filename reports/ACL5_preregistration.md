# ACL5-C: preregistration, Tier 2 external benchmark generalization (D-108)

**Status:** frozen before any inference on external benchmark items. The file hashes are recorded in `results/ACL5_freeze.json` and pushed to `main` before the window opens.

**Frozen code:** item construction (`acl5_build.py`), contamination subsets (`acl5_contamination.py`), the registered analysis (`acl5_analyze.py`, tested on synthetic rows in `tests/test_acl5.py`), the dev gate (`acl5_devgate.py`), and the window plan and jobs.

**Changes after the freeze** go to a separate amendment file, written before the affected step, and are disclosed.

The audits this design rests on:
- [ACL5_public_benchmark_audit.md](ACL5_public_benchmark_audit.md)
- [ACL5_benchmark_compatibility.md](ACL5_benchmark_compatibility.md)
- [ACL5_external_contamination_audit.md](ACL5_external_contamination_audit.md)

## 1. Arms (no training; frozen D-107 checkpoints)

| Arm | Granite 3.1 2B Instruct (`bbc2aed`) | Qwen2.5-1.5B-Instruct (`989aa79`) |
|---|---|---|
| E0 base | served as `t2_g` | served as `t2_q` |
| E1 base + **frozen D-107 threshold** (zero-shot transfer) | τ = 2.0744 on S1 | τ = 7.3874 on S1 |
| E1b base + **benchmark-dev threshold** (benchmark-specific calibration) | fitted on E0's dev rows of each benchmark (decision items only) | same |
| E2 standard SFT, seed 42 | `g_m3_s42` (`f5b4b9bc…`) | `q_m3_s42` (`ed1d8856…`) |
| E3 hard-negative SFT, seed 42 | `g_m4_s42` (`3365e529…`) | `q_m4_s42` (`ae2067cb…`) |
| E4 standard SFT, seed 43 | `g_m3_s43` (`eb348ecd…`) | `q_m3_s43` (`7acb16f6…`) |
| E5 hard-negative SFT, seed 43 | `g_m4_s43` (`0a5be166…`) | `q_m4_s43` (`8c770e65…`) |

**Thresholds.** S1 = log p(call) − log p(NO_CALL), from the top-20 first-token log-probabilities. The frozen τ values come from `results/ACL2_analysis.json` (fitted on ACL-1 dev in D-107).

**E1 and E1b are derived from E0's rows, exactly as M1 was in D-107** (`acl2_analyze.derive_m1`). A call keeps E0's tool if E0 called; otherwise it takes E0's forced choice. E1b uses the D-107 `fit_tau` rule (maximise dev joint accuracy) on the benchmark's dev split only.

**Checkpoint integrity.** The full sha256 of each adapter is checked on the node before serving (`scripts/gpu/acl5_hashcheck.sh`); a mismatch aborts the window.

**What is not changed:**
- the router prompt (`R_name`), decoding, and each model's own chat template;
- the adapters and the thresholds.

## 2. Benchmarks, eligibility and mapping (registered; `acl5_build.py`)

| Benchmark | Status class | Eligible test items (dev) | CALL items | NO_CALL items | Other |
|---|---|---|---|---|---|
| BFCL v4 single-turn @ `6ea5797` | routing-only on an official subset | 2,686 (247) | 1,706: `simple_python` 366, `multiple` 184, `live_simple` 227, `live_multiple` 929 | 980: `irrelevance` 220, `live_irrelevance` 760 | — |
| When2Call test MCQ | adapted | 2,710 (684) | 1,036 `tool_call` | 826 `cannot_answer` (≥ 1 tool) | 848 `request_for_info` (separate) |
| MetaTool Task 2 @ `35e81bb` | routing-only on official items | 2,910 (880) | 795 similar (S1); 1,320 scenario (S2, secondary) | 795 reliability (S3) | — |

**Exclusion and mapping rules** are listed in the `acl5_build.py` docstring and the compatibility report.

**Splits:**
- **BFCL:** the frozen D-016 split (dev → dev, holdout → test).
- **When2Call:** 20 % of `source_id`s go to dev (seed 108001).
- **MetaTool:** 20 % of the 199 gold tools go to dev (seed 108002).

**Dev data is used only for:**
- smoke tests;
- the dev gate (§6);
- the E1b threshold.

**Ground truth.** Gold is the official single correct function or tool (BFCL ground-truth call name, When2Call `target_tool`, MetaTool `tool`). No eligible item has several acceptable tools, and the harness scores a gold list in any case. NO_CALL items are correct only with `NO_CALL`. An invalid greedy output counts as "no call" in decision metrics and as wrong in joint accuracy, as in D-107.

## 3. Metrics (per arm, benchmark, subset and selector; `acl5_analyze.metrics`)

**Accuracy measures:**
- joint routing accuracy (decision items);
- forced-choice accuracy (tool items with K ≥ 2);
- correct-tool accuracy;
- CALL accuracy (call recall);
- NO_CALL accuracy;
- balanced accuracy.

**Calling behaviour:**
- tool-call precision and tool-call recall;
- call precision;
- false tool-call rate and missed tool-call rate;
- invalid-output rate (greedy and forced);
- call propensity;
- call-score AUROC (S1; CALL vs NO_CALL decision items).

**Context and baselines:**
- NO_CALL prevalence of every benchmark, subset and dev split;
- matched-call-rate joint accuracy (an arm re-thresholded on its own S1 score to a comparison arm's call rate; descriptive);
- calibrated-threshold performance (E1, E1b).

**Selectors.** Decision items are:
- BFCL: all CALL and NO_CALL items;
- When2Call: `tool_call` and `cannot_answer`;
- MetaTool: S1 and S3.

**`request_for_info`** items get only their call rate and the share of calls on the target tool (descriptive). No metric is pooled across benchmarks.

## 4. Subsets

**Primary analysis subset:** **ckpt_clean**, test split (`results/ACL5_contamination.json`).

**Also reported** for every primary contrast (§5.4):
- official_eligible;
- history_clean (empty for BFCL);
- strict_unseen_tool.

The subset rules were fixed before any inference and are not changed after results.

## 5. Hypotheses and contrasts

### 5.1 Ten primary contrasts (Holm-corrected together)

| Id | Hypothesis | Family | Contrast | Benchmark / selector |
|---|---|---|---|---|
| T1g_bfcl, T1q_bfcl | H1 | Granite, Qwen | E2 − E0 forced-choice accuracy | BFCL tool items with K ≥ 2 (`multiple`, `live_multiple`) |
| T1g_mt, T1q_mt | H1 | Granite, Qwen | E2 − E0 forced-choice accuracy | MetaTool similar (K = 10) |
| C1g_bfcl, C1q_bfcl | H2 | Granite, Qwen | AUROC(E3) − AUROC(E2), call score | BFCL decision items |
| C1g_w2c, C1q_w2c | H2 | Granite, Qwen | AUROC(E3) − AUROC(E2) | When2Call `tool_call` vs `cannot_answer` |
| C1g_mt, C1q_mt | H2 | Granite, Qwen | AUROC(E3) − AUROC(E2) | MetaTool similar vs reliability |

**Evidence classes** (the D-107 rule, `acl2_analyze.classify`):
- **supported:** Holm-adjusted p < 0.05 and effect ≥ +3 (pp, or AUROC points ×100);
- **supported, below the +3 minimum meaningful effect:** p < 0.05 but effect < +3;
- **not supported:** the 95 % CI upper bound is < +3;
- **inconclusive:** otherwise.

**Non-significance is never read as equivalence.**

### 5.2 Hypothesis classification (implemented in `acl5_analyze.decide`)

**H1, external tool discrimination.** For each family:
- **supported** if both T1 contrasts (BFCL and MetaTool) are *supported*;
- **partially supported** if one is;
- **not supported** if both are "not supported";
- **inconclusive** otherwise.

Overall H1 combines the families: the same class in both families is kept. Otherwise it is *partially supported* if either family is supported or partially supported, *not supported* only if both are, and *inconclusive* otherwise.

**H2, external call-decision discrimination beyond standard SFT.** For each family, two source groups are checked: BFCL-derived (C1 on BFCL **or** When2Call is *supported*) and MetaTool (C1 on MetaTool is *supported*).
- **supported** if both groups are;
- **partially supported** if one is;
- **not supported** if all three C1 contrasts are "not supported";
- **inconclusive** otherwise.

Families are combined as for H1.

**H3, cross-family replication.**
- **supported** if H1 *and* H2 are supported in both families;
- **partially supported** if one of them is (or both are at least partially supported in both families);
- **not supported** otherwise.

**H4, calibration robustness.** For each family, count the benchmarks where E3 − E1b joint accuracy is ≥ +3 pp with CI > 0, i.e. hard-negative SFT beats the base model with a benchmark-calibrated threshold.
- **supported** if both families have ≥ 2 of 3 such benchmarks;
- **partially supported** if some family has ≥ 1;
- **not supported** otherwise.

The threshold-free contrasts (forced choice, AUROC), the frozen-threshold E1 and matched-call-rate comparisons are reported alongside.

**H5, no material negative transfer.** A *material regression* is an E2 − E0 or E3 − E0 joint-accuracy difference ≤ −3 pp with CI upper bound < 0, for any family and benchmark (12 checks).
- **supported** if there are none;
- **not supported** if there are ≥ 3, or any ≤ −10 pp;
- **partially supported** otherwise.

CALL-accuracy and NO_CALL-accuracy changes are reported as trade-offs.

### 5.3 Secondary (registered, descriptive, no multiplicity correction)

**Pairwise contrasts.** For each family and benchmark, the pairs:
- E2−E0, E3−E0, E3−E2;
- E1−E0, E1b−E0;
- E2−E1, E3−E1, E2−E1b, E3−E1b;
- E4−E0, E5−E0, E5−E4;
- E4−E2, E5−E3.

Each pair is compared on:
- joint accuracy;
- forced choice;
- CALL accuracy;
- NO_CALL accuracy;
- balanced accuracy;
- AUROC;
- `rfi` call rate.

**Also reported:**
- matched-call-rate (E0 at the rate of E2, E3, E4 and E5; E2 at the rate of E3);
- a threshold-transfer table (E0, E1, E1b, E2–E5);
- levels for every arm, subset, selector and BFCL / MetaTool category.

### 5.4 Registered robustness

**Subsets and seeds.** Every primary contrast is repeated:
- on official_eligible, history_clean and strict_unseen_tool;
- with seed-43 arms (E4 for E2, E5 for E3);
- with a tool-cluster bootstrap.

**A supported primary is *robust*** if its CI excludes 0 on:
- strict_unseen_tool;
- for MetaTool, also history_clean. BFCL has no history-clean subset, and When2Call's history-clean subset has almost no decision items.

**Seed robustness** means the same direction with the CI excluding 0 for the seed-43 arm.

Any other analysis is labelled **exploratory**.

## 6. Execution protocol

1. **One window on gpu-node-1** (`scripts/acl5_run.sh` → `p3_window_local.sh` + `p2_window.sh`; plan `scripts/gpu/plans/acl5_w1.plan`; jobs `acl5_w1_jobs.txt`):
   - preflight: health 200, no running or waiting requests, no client connections, original launch line recorded;
   - stop only the verified shared-7B listener;
   - hash check;
   - serve Granite base + 4 adapters, then Qwen base + 4 adapters;
   - the EXIT trap restores the shared 7B, with a detached watchdog as backup;
   - hardware guard: > 85 °C for 4 samples, a new Xid, < 50 GB disk, or nvidia-smi failure stops our jobs.
2. **Per family, dev first.** All three dev splits run for all five served arms. Then the **dev gate** (`acl5_devgate.py`):
   - completeness: one row per item, nothing skipped, scores and forced choice present;
   - output defects: forced-choice INVALID ≤ 1 % and greedy invalid ≤ 20 %.

   A failure is a critical evaluation defect. The job list stops before any test row exists, and the defect is documented; no method is modified and re-run in this session.
3. **Sealed test.** `pt_eval.py --forced` runs once per benchmark. Rows go to `results/pt_runs/acl5/sealed/` with their sha256 recorded at collection. The completeness check (`acl2_check.py --sealed`) reads no outcome.
4. **Analysis.** `acl5_analyze.py` runs **once**, after both families are complete, with the frozen code (its hash is checked against the freeze). No model, prompt, threshold, subset or rule is changed after any test outcome is seen. The test splits are spent after this run.
5. **Stopping rules:**
   - a hardware stop or failed gate ends the window, and the service is restored;
   - if Granite cannot be served, the Qwen block still runs;
   - restoring the service takes priority over seed-43 arms. Inside the jobs the order is E0 E2 E3 E4 E5, and a time cut drops seed 43 first.

## 7. Statistics

**Units.** A K-list item is an item; the independent unit is a cluster:
- **BFCL:** the offered function set (live categories reuse sets; 420 clusters for the 1,112 forced-choice items);
- **When2Call:** the BFCL v2 source item, all variants together;
- **MetaTool:** the query, so each similar / reliability pair stays together.

**Bootstrap.** Paired cluster bootstrap, 10,000 resamples, seed 108201, one fixed resample set per (benchmark, subset, selector). AUROC is recomputed per resample under cluster weights. A second bootstrap over gold tools is reported for every primary contrast. Holm is applied over the ten primary contrasts.

**Minimum meaningful effect:** +3 pp for accuracy, +3 AUROC points.

**Power (approximate).** Discordance between E0 and E2 forced choice was 0.15–0.18 in D-107; assume 0.20 and a design effect of about 1.4 (BFCL). The minimum detectable effect for T1 (80 % power) is then:
- about 4.4 pp at α = 0.05;
- about 5.8 pp at the smallest Holm level (α = 0.005).

For the AUROC contrasts, a standard error of about 1–1.5 points gives a minimum detectable effect of about 3–5 points.

**Effects near +3 may therefore be inconclusive.** That is reported, not resolved by changing tests.

## 8. Tier 3 decision (implemented in `acl5_analyze.decide`)

**GO:**
- H1 supported (both families, both source groups);
- H2 at least partially supported overall, and not "not supported" in either family;
- H4 supported or partially supported;
- H5 supported (no material regression);
- every supported primary robust on the clean subsets.

**NO-GO:**
- H1 is not supported or inconclusive in **both** families; **or**
- H5 is not supported; **or**
- no supported primary survives the clean-subset check.

**CONDITIONAL GO:** everything else. This covers:
- limited coverage (e.g. one source group);
- mixed families;
- small clean subsets or wide CIs;
- benefits with regressions.

A NO-GO is preserved and goes into the manuscript evidence update.

## 9. Known limitations at registration

- **Not official scores.** None of the three is an official benchmark score; all are routing-only or adapted evaluations.
- **Project history.** BFCL and When2Call are not project-history-clean (every BFCL item was evaluated before). MetaTool is the only history-clean benchmark.
- **Shared source.** When2Call and BFCL share a source.
- **Pre-training exposure** is unknown for all three.
- **Candidate-count shift.** BFCL and When2Call are mostly K ≤ 4, including K = 1, which never occurs in training.
- **MetaTool query quality.** Some queries are vague or read as assistant turns; the official labels are kept.
