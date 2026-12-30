# D-111 final report: GRPO intervention and hidden-regression study (Paper 1)

**Date:** 2026-12-30. The session ran from 07:49 to about 13:15 ET (about 5.5 h of the 8 h budget).

**Model and node:** Qwen2.5-1.5B-Instruct, LoRA, on gpu-node-1 only (RTX 3090). gpu-node-2 was not contacted. There was no paid API, cloud or Bedrock use.

**Records:**
- the preregistration [D111_preregistration.md](D111_preregistration.md), committed before any training or inference (`165d6c9`);
- the analysis freeze `results/D111_freeze.json` (`f650761`), committed before any sealed row existed;
- results `results/D111_analysis.json` and `results/D111_reward_diagnostics.json`;
- tables and figures in `paper1-tool-routing/paper/d111_materials/`.

## 1. What was done

| Phase | Outcome |
|---|---|
| A. Audit | [D111_existing_grpo_audit.md](D111_existing_grpo_audit.md). Earlier routing GRPO used only the 0/1 reward R0. From base it gained +4 to +6 pp; from SFT starts it was saturated (S3 fail; equivalence within ±1 pp). From hard-negative SFT (N4-G) it was a call-threshold shift (N7). The D-107 adapters and the never-used ACL-1 GRPO pool were reused. |
| B. Design | Arms G0–G5, plus G5-R0 (reward ablation), G5 seed 43, the GEPA prompt (P2) and calibrated thresholds. 18 Holm primaries on a **fresh holdout, ACL-8**: 216 requests / 1,728 items. 26 near-duplicates were excluded, leaving **190 primary requests**. The 147 exact overlaps are all with discontinued pre-ACL training files; none are with ACL-1, any evaluation file or ACL-7. |
| C. Reward | R0 (PT-E) vs R1 (cost-sensitive: missed −1, false call −0.5, wrong −0.5, invalid −1). The registered dev gate (30-step pilot) kept **R1** and set S = 100 steps per arm. Reward details: [D111_reward_analysis.md](D111_reward_analysis.md). |
| D. Training | Five complete GRPO runs: G5, G4, G3, G5-R0, G5 seed 43. Each ran 100 steps (6,400 rollouts), took 43.8–44.7 min, peaked at 9.46 GB, and none was incomplete. |
| E. Evaluation | ACL-8 cal, then the sealed ACL-8 holdout (confirmatory). ACL-7, API-Bank and ACL-1 dev are descriptive only. The 27 sealed files were verified against their collection hashes, and the analysis was run once. |
| F. Cost | [D111_intervention_cost_comparison.md](D111_intervention_cost_comparison.md). |
| G. Restoration | Verified (§8). |

## 2. Main results (ACL-8 holdout, 190 requests, 50 % NO_CALL; seed 42)

| Arm | Joint | CALL acc. | NO_CALL acc. | Missed | False call | Forced | AUROC |
|---|---:|---:|---:|---:|---:|---:|---:|
| G0 base | 66.8 | 80.4 | 53.2 | 5.1 | 45.3 | 84.3 | 82.3 |
| G1 standard SFT | 79.5 | 89.6 | 69.5 | 3.3 | 30.4 | 91.2 | 93.2 |
| G1 + cal. τ | 83.6 | 83.0 | 84.1 | 12.6 | 15.9 | 91.2 | 93.2 |
| G2 hard-negative SFT | 70.9 | 63.0 | 78.7 | 30.3 | 21.3 | 91.6 | 85.6 |
| G3 base + GRPO | 72.5 | 81.3 | 63.7 | 7.5 | 35.7 | 87.5 | 84.4 |
| G4 SFT + GRPO | 81.0 | 89.2 | 72.8 | 4.1 | 27.1 | 91.7 | 93.4 |
| G5 HN-SFT + GRPO (R1) | 73.0 | 76.2 | 69.9 | 16.8 | 29.9 | 92.2 | 85.5 |
| G5-R0 (reward R0) | 72.8 | 73.3 | 72.2 | 20.0 | 27.6 | 92.2 | 85.6 |
| G5 seed 43 | 72.8 | 76.7 | 68.9 | 16.1 | 30.8 | 92.2 | 85.7 |

### Registered primaries (Holm over 18)

| | Missed call ↓ | False call (tol. +5) | Forced | AUROC | Matched-rate joint | vs start + cal. τ |
|---|---|---|---|---|---|---|
| **G5 − G2** | **−13.4** [−15.9, −11.1] supported | **+8.6** [+6.6, +10.7] regression | +0.7 [0.0, +1.4] not supported | −0.1 [−0.5, +0.4] not supported | +0.7 [−0.5, +1.8] not supported | +3.0 [+1.2, +4.7] sig., < MME |
| **G4 − G1** | +0.8 [−0.1, +1.8] not supported | −3.3 [−4.9, −1.8] within tol. | +0.5 [−0.1, +1.3] not supported | +0.2 [−0.2, +0.6] not supported | +0.3 [−0.5, +1.1] not supported | **−2.6** [−4.2, −0.9] opposite |
| **G3 − G0** | +2.4 [+0.8, +3.9] opposite | −9.6 [−12.1, −7.2] within tol. | **+3.2** [+1.7, +4.7] supported | +2.1 [+1.3, +2.8] sig., < MME | +2.2 [+0.8, +3.6] sig., < MME | +1.4 [−0.2, +3.1] inconclusive |

"Not supported" here means the upper bound lies below the 3 pp MME, or the effect is significant in the opposite direction ("opposite").

### Hypotheses

| Hypothesis | Classification |
|---|---|
| H1 (discrimination beyond threshold) | **Partially supported:** only G3 (base + GRPO; forced +3.2). Bounded as not supported for G4 and G5. |
| H2 (GRPO mitigates the hard-negative missed-call regression) | **Recovery with a false-call cost**, threshold-like. |
| H3 (GRPO's own hidden regression) | **Present for G5** (and G5-R0, G5 seed 43). Absent for G3 and G4. |
| H4 (prevalence / construction dependence) | **Supported** (descriptive): G5 vs G2 reverses at 59 % NO_CALL. G5's false-call cost sits almost entirely in hard lists. |
| H5 (survives matched call rate) | **Not supported for G5 or G4** (bounded below the MME). Significant but below the MME for G3. |

The registered decision rule returns **GO**.

## 3. Answers to the twelve questions

1. **Does GRPO improve tool discrimination?**
   - **From base, slightly:** forced choice +3.2 [+1.7, +4.7] (supported, just above the 3 pp MME). It is concentrated in hard lists (+5.0) and K = 20 (+6.3). It is about half of standard SFT's gain (+6.9).
   - **From either SFT start, no:** G4 +0.5 [−0.1, +1.3] and G5 +0.7 [0.0, +1.4], both bounded below the MME.
2. **Does GRPO improve call-decision discrimination?**
   - **Not meaningfully.** AUROC: G3 +2.1 (significant, below the MME), G4 +0.2, G5 −0.1 (both bounded).
3. **Can GRPO mitigate hard-negative SFT's missed-call regression?**
   - **It reduces missed calls by 13.4 pp** (30.3 → 16.8), and seed 43 replicates this (−14.2).
   - **But the reduction is a call-threshold shift.** At a matched call rate the gain is +0.7 [−0.5, +1.8], with no AUROC or forced-choice change. Thresholding G2 itself at G5's observed call rate recovers all but +0.9 pp of G5's joint accuracy.
4. **Does the recovery introduce new false-call regressions?**
   - **Yes:** false calls +8.6 pp [+6.6, +10.7], beyond the registered 5 pp tolerance.
   - **The cost is construction-dependent:**
     - on random lists, missed calls −21.1 with false calls +0.5;
     - on hard (near-miss) lists, missed calls −5.8 with false calls **+16.6**.
5. **Does GRPO outperform development-calibrated threshold adjustment?**
   - **After standard SFT, no:** G4 is 2.6 pp below G1 + τ. Calibrated, they tie: +0.7 [−0.1, +1.4].
   - **After hard-negative SFT, yes on joint accuracy** (G5 − (G2 + τ) +3.0 [+1.2, +4.7], significant but below the MME). The calibrated threshold fails there: the cal-to-holdout shift makes G2 + τ worse than G2.
   - **From base, inconclusive:** +1.4 [−0.2, +3.1].
6. **Do improvements survive matched-call-rate evaluation?**
   - **G5 and G4: no** (+0.7 and +0.3, bounded).
   - **G3: partly:** +2.2 [+0.8, +3.6], significant but below the MME.
7. **Does GRPO introduce its own hidden regressions?**
   - **Yes, from the hard-negative start:** joint +2.2 [+0.6, +3.8] while NO_CALL accuracy falls −8.8 [−10.9, −6.8]. It is the mirror image of hard-negative SFT's own hidden regression (joint +4.1 over base while CALL accuracy falls −17.4).
   - The same holds with reward R0 (−6.4 NO_CALL) and at seed 43 (−9.7).
   - **G3 and G4 show none.**
8. **Does distribution-dependent ranking reversal persist?**
   - **Yes, and GRPO adds a new instance:**
     - G5 vs G2: +11.0 at 10 % NO_CALL, −6.6 at 90 %; crossover at 59 %.
     - Standard SFT (+τ) and G4 lead at every prevalence.
     - G2 rises to second place from 80 % NO_CALL upward, and G5 never leads.
   - These rankings use **simulated reweighting** of the fixed class pools, not observed workloads.
9. **How much additional training cost does GRPO introduce?**
   - **Measured:** 44 GPU-minutes per arm (100 steps, 6,400 rollouts, about 26–30 k generated and 4.6 M processed tokens, 9.5 GB peak).
   - **For comparison:** 24 GPU-minutes for SFT (4,000 demonstrations, 2.8 M tokens, 22 GB peak) and 0 for a threshold.
   - Its discrimination gains per GPU-minute were the lowest of the trained interventions (descriptive; not compute-matched).
10. **Which manuscript claims change?**
    - See [D111_manuscript_evidence_update.md](D111_manuscript_evidence_update.md).
    - **Strengthen:** the hidden-regression and prevalence-reversal framing, which GRPO now reproduces in reverse.
    - **Add:** a bounded GRPO result.
    - **Narrow:** any "RL fixes over-abstention" reading.
    - **Remove:** nothing.
11. **Is further GRPO experimentation scientifically justified?**
    - **Not within this reward family.** Within-prompt group advantages cannot compare CALL and NO_CALL prompts (reward analysis §6). The registered R0/R1 ablation shows the reward weight moves G5 only along the same trade-off (−3.2 missed, +2.2 false).
    - A different objective, such as cross-prompt or paired rewards, would be a new study, not a continuation needed for Paper 1.
12. **Is Paper 1 ready for final manuscript revision and ACL-style review?**
    - **Experimentally, yes:** GO for final revision.
    - Publication readiness still depends on the writing and the reviewer-facing limitations: one model for GRPO, single-seed arms except G5, automatic (unannotated) labels, and no human annotation (by the owner's decision).

## 4. Descriptive replication on spent sets (no confirmatory reading)

| Set | G5 − G2 missed | G5 − G2 false call | G5 − G2 forced / AUROC | G3 − G0 forced / AUROC |
|---|---|---|---|---|
| ACL-7 (spent) | −12.3 | +6.8 | +0.6 / −0.1 | +1.1 / +2.4 |
| API-Bank (spent; evaluated twice in D-110, A3) | −16.9 | +8.4 | +1.1 / +1.1 | −0.5 / +2.4 |
| ACL-1 dev | −5.4 | +7.5 | +0.0 / +0.4 | +5.8 / +4.4 |

- **G5 trade-off:** the same trade appears in every set.
- **G3 forced-choice gain:** present on ACL-7 and dev, absent on API-Bank. This independent-benchmark inconsistency qualifies the single-seed G3 discrimination claim.

## 5. Deviations, incomplete work and limitations

- **Deviations (none affects any registered contrast):**
  1. **SSH tunnel:** the workstation tunnel died silently during the 4 h training phase. The base server was up at 12:02:50 ET and was reached at 12:07:16 after a fresh tunnel was started. No job failed; the window ran about 4.5 min longer.
  2. **Pilot = prefix of G5:** the R1 pilot is the first 30 steps of the G5 trajectory (same seed and order). It was used only for the dev gate.
  3. **Seed-43 opt-in:** the G5 seed-43 run was opted in during the window, as preregistered ("time permitting"). It was registered as a secondary arm, outside the Holm family.
  4. **No unregistered amendments:** none were needed. The dev gate chose R1, so R1b was not used.
- **Not run:**
  - GRPO for Granite or OLMo (out of scope);
  - seed replication of G3 and G4;
  - BFCL, When2Call and MetaTool re-evaluation (spent; no time budget registered for it).
- **Limitations:**
  - One model, and one GRPO seed for G3 and G4.
  - A fixed 100-step budget derived from throughput; no learning-curve checkpoint selection.
  - **Construction mismatch between pool and evaluation:** the GRPO pool's NO_CALL items are dataset-irrelevance requests, while every evaluation NO_CALL is a gold-removed twin.
  - Automatic labels.
  - ACL-8's unseen-tool track is short (56 of 80 requests).
  - Prevalence curves are reweighted, not observed.

## 6. Infrastructure

- **Window:** one window `d111_w1`. Stopped 08:05:38 ET, healthy 12:32:42 ET, **downtime 16,024 s (4 h 27 min)**.
- **Preflight:** idle (0 running, 0 waiting, 0 established client connections).
- **Hardware:** the hardware guard took 477 samples, peak **77 °C**, 0 Xid, no stop.
- **GPU use:**
  - training about 3.9 GPU-h (pilot 0.22 h + 5 × 0.74 h);
  - evaluation serving about 0.5 h;
  - peak VRAM 9.5 GB (training) and 22.0 GB (vLLM serving).

## 7. Commits

| Commit | Content |
|---|---|
| `165d6c9` | preregistration, audit, ACL-8, code |
| `f650761` | analysis freeze |
| gate commit | registered dev gate |
| `d566a0c` | results, tables, figures |
| final commit | reports and documentation |

## 8. Restoration verification (12:32–12:34 ET)

- HTTP 200 after 70 s.
- `/v1/models` serves `Qwen/Qwen2.5-7B-Instruct` with `max_model_len` 4096.
- Test answers: "4" and "Paris".
- GPU memory 20,205 MiB, equal to the pre-window baseline.
- 0 experimental processes; 0 Xid.
- The launch argv is identical to the pre-window `ps` record, apart from a trailing space in the `ps` output.
- The watchdog was stopped.
