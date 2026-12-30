# D-111 preregistration: GRPO intervention and hidden-regression study (Paper 1)

This preregistration was frozen on 2026-12-30, before any D-111 training, pilot or inference. It is committed together with the code, configs, data and window plan. No result of any D-111 model on any split exists at the time of commit.

Phase A (the audit of existing assets) is in [D111_existing_grpo_audit.md](D111_existing_grpo_audit.md).

## 1. Question and scope

The question is whether routing GRPO, applied to the frozen D-107 Qwen2.5-1.5B checkpoints, changes:
- tool-selection discrimination;
- call-decision discrimination;
- or only call propensity.

It also asks whether a cost-sensitive reward can reduce the missed-call regression of hard-negative SFT without trading it for false calls.

The scope is held fixed:
- **Task:** request + frozen candidate list → one tool name or NO_CALL (R_name, greedy).
- **Not in scope:**
  - no argument generation, multi-turn execution, new SFT, new model family, or Paper 2 work;
  - no tuning on any spent test set.

## 2. Arms (Qwen2.5-1.5B-Instruct @ `989aa798…`; LoRA)

| ID | Arm | Implementation | Served as |
|---|---|---|---|
| G0 | base | Qwen base | `d111_base` |
| G1 | standard SFT | D-107 `q_m3_s42`, merged in bf16 (`ckpt/d111/std_merged`) | `d111_std`; the original adapter `q_m3` on base is also evaluated (merge check) |
| G2 | hard-negative SFT | D-107 `q_m4_s42`, merged in bf16 (`ckpt/d111/hn_merged`) | `d111_hnf`; the adapter `q_m4` is also evaluated |
| G3 | base + GRPO | new LoRA on base | `g3` |
| G4 | standard SFT + GRPO | new LoRA on `std_merged` | `g4` |
| G5 | hard-negative SFT + GRPO | new LoRA on `hn_merged` | `g5` |
| G5-R0 | G5 with reward R0 (reward ablation, secondary) | new LoRA on `hn_merged` | `g5r0` |
| G5s43 | G5, seed 43 (replication; only if time permits) | new LoRA on `hn_merged` | `g5s43` |
| P2 | base + corrected GEPA prompt (D-109 selection) | `q_P2.txt` system prompt | `d111_base` with `_P2` tag |
| Xt | arm X + development-calibrated threshold | `fit_tau` on the ACL-8 cal split (unchanged D-107 rule) | derived |

- **Start points:** the GRPO starts are the merged checkpoints, as in PT-E arm D, so GRPO contrasts are computed against the merged starts (`d111_std`, `d111_hnf`).
- **Merge check:** the merged-versus-adapter agreement on every split is reported descriptively.
- **Training priority:** G5, then G4, G3, G5-R0, and G5s43 last.

## 3. Data

- **GRPO pool:** `data/processed/pt/acl1/grpo_pool_hn.jsonl`, rendered for Qwen in `inputs/grpo_pool_hn.qwen.jsonl`. It has 1,200 prompts (684 CALL, 516 NO_CALL; K 5–100; hard-negative distractors), and **no earlier run has trained on it.**
  - Every arm uses the same pool and the same prompt order (seed 42; seed 43 for G5s43).
  - The pool NO_CALL items are dataset-irrelevance requests, whereas the evaluation NO_CALL items are gold-removed twins. This construction difference is disclosed.
- **Development data (gate and descriptive learning):** ACL-1 dev (480 items; 240 CALL, 240 NO_CALL; K 5 / 20 / 100; used by D-107 only for the completeness gate).
- **Fresh confirmatory population: ACL-8.** It was built by `paper1-post-training/acl/d111_acl8_build.py`, a copy of the ACL-7 builder with seed 111001, and ACL-7 / D-110 added to the excluded history. Manifest: `data/manifests/derived/pt_acl8.json`.

  | Split | Requests | Items | Tracks | sha256 |
  |---|---:|---:|---|---|
  | holdout (sealed) | 216 | 1,728 | seen 80 / unseen-tool 56 / unseen-family 80 | `f1223daf…` |
  | cal (dev, calibration) | 80 | 640 | seen 40 / unseen-family 40 | `e945572b…` |

  - **Unseen-tool shortfall:** the holdout has 24 fewer unseen-tool requests than the 80 planned. Unseen-tool requests are nearly exhausted, and the shortfall is not back-filled.
  - **Item grid:** each request gives a CALL item and a gold-removed NO_CALL twin at K ∈ {5, 20} × {rand, hard}.
- **Exposure audit** (`results/D111_contamination.json`; method of D-110):
  - **Exact overlap:** 0 with any ACL-1 file (D-107 and D-111 training), any evaluation file or ACL-7. 147 requests match training files of discontinued pre-ACL checkpoints (Baseline bench train, PT `train_sft` / `train_grpo`, N2, N9). No D-111 model was trained on those files, as with ACL-7 (127).
  - **Semantic near-duplicates:** 26 requests with bge-m3 cosine ≥ 0.90 to checkpoint training (14) or earlier evaluation (16) are excluded from the **primary population (190 requests)**.
  - **Gold exposure to the GRPO pool:** seen-track golds are pool golds for 48 / 80 requests and pool candidates for 80 / 80. Unseen-tool and unseen-family golds are 0 / 0 in the pool.
- **Descriptive only (spent; no confirmatory claim):**
  - the ACL-7 holdout (D-110);
  - the API-Bank test split (D-110; **evaluated twice because of the D-110 item-id defect, amendment A3** — this disclosure is kept);
  - ACL-1 dev.
  - BFCL, When2Call and MetaTool (D-108) are not re-run: there is no time budget for them, and they are spent.

## 4. Rewards

R0 and R1 are fixed in `paper1-post-training/configs/d111_grpo_{r0,r1,r1b}.yaml`.

| Outcome | R0 (PT-E, frozen) | R1 (primary) | R1b (registered fallback) |
|---|---:|---:|---:|
| correct tool | 1 | +1.0 | +1.0 |
| correct NO_CALL | 1 | +1.0 | +1.0 |
| wrong tool | 0 | −0.5 | −0.5 |
| false call | 0 | −0.5 | −1.0 |
| missed call | 0 | −1.0 | −1.0 |
| invalid output | 0 | −1.0 | −1.0 |

- **Why R1's weights:** they are the brief's illustrative weights, fixed a priori, with no search.
  - Within a CALL prompt's group, a missed call is the worst outcome, so the advantage pushes toward calling.
  - Within a NO_CALL prompt's group, a false call is still clearly below a correct abstention (gap 1.5).
- **Advantage, objective and logging:**
  - The advantage is the reward minus the group mean, without std scaling. This is unchanged and keeps the reward scale meaningful.
  - Everything else follows the N4-G uniform recipe: lr 1e-5, G 8, 8 prompts per step, k3 KL β 0.04 to the start, clip 0.2, max 32 new tokens, LoRA r16 / α32 on all 7 projections, dropout 0.
  - The trainer change is backward compatible: no `reward_weights` key means R0. It also logs each group's outcomes, for counterfactual diagnostics.

## 5. Dev-only reward gate and training budget (fixed before the pilot)

- **Pilot:** 30 steps of R1 from `hn_merged`, 1,920 rollouts on the first 240 pool prompts. The pilot is not an arm.
- **Dev evaluation:** the pilot and its start are evaluated on ACL-1 dev. `paper1-post-training/acl/d111_gate.py` then applies the gate.
- **Gate conditions:**
  - **V1 signal:** the mean share of zero-variance groups is ≤ 0.75. V1 is reported but does not change the reward.
  - **V2 format:** the pilot's dev invalid-output rate is ≤ 2 %.
  - **V3 no hacking:** the pilot's dev NO_CALL accuracy is at least the start's minus 10 pp, **and** its dev joint accuracy is at least the start's minus 2 pp.
- **Reward chosen:**
  - R1 if V2 and V3 hold; otherwise R1b, with no second pilot.
  - The chosen reward is used by G3, G4, G5 and G5s43. G5-R0 always uses R0.
- **Budget:**
  - **Steps:** S = 25·⌊3600 s / (1.15 × the pilot's median step time) / 25⌋, clamped to [50, 150]. S is identical for every registered arm.
  - **Guard:** each run stops at 70 minutes. A run that hits the guard before step S is **incomplete**: it is served as `<arm>_inc`, reported separately, and never compared as if it had finished.
  - **Checkpoint:** the final checkpoint at step S is the registered arm. There is no checkpoint selection.
- **Recorded:** the gate writes `results/D111_gate.json`.

## 6. Infrastructure and safety

- **Node:** one maintenance window `d111_w1` on gpu-node-1 only. gpu-node-2 is never contacted.
- **Window procedure:** `scripts/d111_run.sh` → `p3_window_local.sh` → node `p2_window.sh`:
  - idle preflight and plan checksum before the shared service is stopped;
  - the EXIT trap restores the original Qwen2.5-7B-Instruct service; the detached watchdog is a second line of defence;
  - the hardware guard every 30 s (> 85 °C × 4, new Xid, disk < 50 GB, nvidia-smi failure) stops our own job only.
- **Restoration verification:** HTTP 200, model identity, `max_model_len` 4096, functional answers, GPU memory baseline, no leftover processes, argv identical to the recorded launch.
- **Integrity:**
  - The D-107 adapter hashes are checked before anything runs (`acl5_hashcheck.sh`).
  - Merged-checkpoint and new-adapter sha256 values are recorded at serve time.

## 7. Metrics

Each metric is reported per arm on the primary population:
- joint accuracy (equal to 50 % prevalence on ACL-8);
- CALL accuracy (correct tool among CALL items) and NO_CALL accuracy;
- missed-call rate (on CALL items) and false-call rate (on NO_CALL items);
- forced-choice tool accuracy (constrained to the candidate names);
- call-score AUROC (S1 = log p_call − log p_nc, first token);
- call rate;
- invalid-output rate;
- matched-call-rate joint accuracy (each arm at the cal-derived threshold whose cal call rate equals the cal CALL share, 50 %; the D-110 deployable rule);
- prevalence-reweighted joint accuracy at 10, 20, …, 90 % NO_CALL. This is **simulated reweighting** of class-conditional estimates, not an observed workload.

## 8. Primary contrasts (Holm family of 18; ACL-8 primary population)

For each pair (start X → GRPO arm Y) in {(G2 `d111_hnf` → G5), (G1 `d111_std` → G4), (G0 `d111_base` → G3)}:

| Key | Metric (Y − X unless stated) | Direction | Threshold | Hypothesis |
|---|---|---|---|---|
| miss | missed-call rate | −1 (decrease) | MME 3 pp | H2 (for G5); propensity |
| fc | false-call rate | regression test | tolerance +5 pp | H2 / H3 |
| forced | forced-choice accuracy | +1 | MME 3 pp | H1 (tool discrimination) |
| auroc | call AUROC (×100) | +1 | MME 3 | H1 (call discrimination) |
| mr | matched-call-rate joint (both arms at the cal rule) | +1 | MME 3 pp | H5 |
| vt | Y joint − (X + cal τ) joint | +1 | MME 3 pp | "beats development-calibrated threshold" |

- **Bootstrap:** paired, 10,000 resamples of whole request clusters (a request's CALL and NO_CALL items move together), seed 111201. The p-value is the two-sided bootstrap p; Holm is applied across all 18.
- **Classes** (the frozen D-109 / D-110 rules, `acl6_analyze.classify`):
  - **supported:** Holm p < 0.05 and |Δ| ≥ the MME, in the registered direction;
  - **significant, below the MME;**
  - **not supported:** significant in the opposite direction, or the CI's upper bound in the registered direction is below the MME;
  - **inconclusive:** otherwise.
- **False-call contrast (fc):**
  - **regression:** Holm p < 0.05, Δ > 0 and Δ ≥ +5 pp;
  - **within tolerance:** CI upper bound < +5 pp;
  - **increase below tolerance:** significant, 0 < Δ < 5 pp, CI upper ≥ 5;
  - **inconclusive:** otherwise.
- **Statistical nonsignificance is never read as equivalence.**

## 9. Hypothesis rules

- **H1 (GRPO changes discrimination beyond threshold adjustment):**
  - per arm, supported if its forced **or** auroc contrast is supported;
  - overall: supported if all 3 arms are, partially supported if 1–2 are, not supported if every forced and auroc contrast is classed not supported, inconclusive otherwise.
- **H2 (GRPO mitigates the hard-negative missed-call regression):**
  - **supported:** G5 miss supported **and** G5 fc within tolerance;
  - **recovery with a false-call cost:** miss supported but fc a regression or an increase below tolerance;
  - **not supported / inconclusive:** by the miss class.
  - The result is also labelled **threshold-like** if G5's mr and auroc are both not supported, or both not significant.
- **H3 (GRPO introduces its own hidden regression; descriptive, from the bootstraps, no Holm):**
  - For each GRPO arm, against its start and against G0, a hidden regression is present if the joint Δ point is ≥ 0 while CALL accuracy or NO_CALL accuracy declines by ≥ 5 pp with the CI upper bound < 0.
  - The G4 and G3 miss and fc contrasts are reported in the same table.
- **H4 (rankings depend on prevalence and list construction; secondary, uncorrected):**
  - **Prevalence:** the rankings of G0–G5 (and P2, Xt) at each prevalence from 10 to 90 %, with crossover points.
  - **Ends tests:** joint@0.1 and joint@0.9 differences, both directions, for (G4 vs G5), (G2 vs G5) and (G1 vs G4). A reversal needs both ends significant in opposite directions.
  - **Subsets:** rand vs hard, and the seen / unseen-tool / unseen-family tracks.
- **H5 (GRPO improvements survive matched call rate):**
  - per arm, supported if mr is supported;
  - it is read jointly with each arm's raw joint Δ, reported as a secondary.

## 10. Secondary and descriptive analyses (no Holm; labelled exploratory where post hoc)

- **Reward ablation:** G5 − G5-R0 on miss, fc, joint, forced and auroc (both arms at step S).
- **Seed replication:** G5s43 − G2, the same six metrics (if run).
- **Other comparisons:**
  - GRPO vs SFT arms: G4 − G5, and G3 − G1 / G2;
  - G5 against base G0 (the D-110 hidden-regression framing);
  - P2 − G0;
  - Y + cal τ vs X + cal τ.
- **Oracle-matched rate (diagnostic, not deployable):** X thresholded to Y's holdout call rate, as in N7.
- **Descriptive replication:** all of the above on ACL-7 holdout and API-Bank test (spent; no confirmatory reading) and ACL-1 dev.
- **Training and reward diagnostics:**
  - reward distribution and per-class reward;
  - within-group variance, zero-advantage share (actual, and counterfactual R0 or R1 from the logged outcomes);
  - KL, entropy estimate, invalid rate, call rate on CALL and NO_CALL prompts;
  - reward-hacking checks (call everything, NO_CALL everything, format exploits).
- **Costs:** GPU time, rollouts, generated tokens, processed tokens, peak VRAM, inference latency. Measured values are separated from estimates.

## 11. Research decision rule (fixed now)

- **NO-GO for further GRPO expansion** if H1 and H5 are not supported for any GRPO arm, i.e. if GRPO changes only call propensity, whatever H2's class. A negative GRPO result does not imply that Paper 1 failed; the GRPO results then enter the paper as a bounded negative or threshold-like finding.
- **CONDITIONAL GO (one replication)** if G5's H2 or H5 is supported on ACL-8 at seed 42 but is not replicated by G5s43 (or G5s43 was not run). The one replication is the G5 seed contrast.
- **GO (finalize Paper 1 with the GRPO comparison)** if the registered pattern is clear and consistent: either the GRPO effects are supported and replicated by seed 43, or they are bounded as not supported with CIs inside the MME.
- **Readiness:** publication readiness is assessed separately; experimental completion is not equated with it.

## 12. Analysis code and freeze

- **Code:** `paper1-post-training/acl/d111_analyze.py` is written before any holdout row is read and tested on synthetic rows.
- **Freeze:** it is frozen by hash in `results/D111_freeze.json`, committed before the sealed ACL-8 rows are analysed.
- **Collection:** sealed rows are written under `results/pt_runs/d111/sealed/`, with their sha256 at collection.
- **Run once:** the analysis is run once. Any deviation is recorded as an amendment, in a separate file.
