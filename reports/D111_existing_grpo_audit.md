# D-111 Phase A: audit of the existing GRPO assets

This audit was written on 2026-12-30, before any D-111 training or inference. Sources:
- `DECISIONS.md`, entries D-044 to D-062 (archived agent-execution GRPO), D-073 to D-079 (Paper 1 PT-E and R), D-085 to D-091 (N4 and N7) and D-107 to D-110 (ACL tiers);
- the reports `PT_grpo_results.md`, `PT_R4_grpo_learning_curve.md`, `PT_R6_reward_signal_analysis.md`, `PT_N4_grpo_pilot_results.md`, `PT_N4_learning_signal_analysis.md`, `PT_N7_matched_call_rate_analysis.md`, `PT_N7B_inference_results.md` and `D110_final_report.md` / `D110_research_decision.md`;
- the code `paper1-post-training/train/grpo_routing.py` and the configs `pt_grpo.yaml` and `pt_n4_grpo_*.yaml`.

All earlier results, including the negative ones, are preserved unchanged. D-111 adds new runs and modifies no earlier record.

## 1. Which GRPO experiments have already been completed?

| Line | Decision | Start | Data | Reward | Budget | Outcome |
|---|---|---|---|---|---|---|
| Agent execution, P4 to P4-H (archived; not routing) | D-044 to D-062 | E2 / s20w execution SFT | multi-turn tool episodes | R3 / R4 (partial credit) | 15 to 75 steps | NO-GO three times (no transfer to the confirmatory set; zero-variance families; over-calling). Not comparable to routing. |
| PT-E arm C | D-073 to D-076 | base Qwen2.5-1.5B | `pt_bench` train_grpo (3,000) | 0/1 correctness (R0) | 150 steps × 64 rollouts | test joint +5.65 pp over base [+4.55, +6.75]; still rising |
| PT-E C-ext | D-075, D-076 | C step 150 | same | R0 | to 300 steps | +6.85 pp over base (secondary) |
| PT-E arm D | D-073 to D-076 | merged SFT (step 500) | same | R0 | 150 steps, step 50 selected | −0.15 pp vs SFT [−0.50, +0.15]; S3 FAIL |
| PT-E D2 | D-075, D-076 | merged SFT | difficulty-filtered pool | R0 | 150 steps | 0.0 pp vs SFT (S3b fail) |
| PT-R replication | D-078, D-079 | base / SFT, 3 seeds | same; fresh `confirm` split | R0 | to 300 steps | GRPO − base +4.23 [+3.15, +5.36]; SFT − GRPO +2.86 [+1.95, +3.79]; (SFT → GRPO) − SFT −0.43, equivalent within ±1 pp |
| N4 / N4-G (difficulty-aware) | D-085 to D-088 | merged hard-negative SFT (N2 S-HN, hn248) | N2 GRPO pool (1,200, hard negatives) | R0 (+ dynamic sampling / label anchoring variants) | 30 min per arm (59 to 74 steps) | overall +0.8 to +1.0; correct tool +2.7 to +4.0; **NO_CALL −4.7 to −8.1**; NO-GO |
| N7-A / N7-B (diagnostic, no training) | D-089 to D-091 | the N4-G checkpoints | N2 eval (opened) | — | — | GRPO from S-HN is **98 % a call-threshold effect**: AUROC −0.003; +0.1 [−0.5, +0.7] at the start's call rate; forced choice +0.3 [−0.1, +0.7] |

None of these runs used the ACL-tier (D-107) checkpoints, the ACL-1 data, a cost-sensitive reward, or the D-110 evaluation design (gold-removed NO_CALL twins, calibration splits, matched call rate, prevalence 10–90 %).

## 2. Which existing checkpoints are reusable?

- **D-107 Qwen2.5-1.5B LoRA SFT adapters** (`ckpt/acl/q_m3_s42`, `q_m4_s42`, plus the seed-43 copies):
  - `q_m3` is standard SFT (brief arm G1); `q_m4` is hard-negative SFT (G2).
  - Their sha256 values are frozen in `scripts/gpu/acl5_hashcheck.sh`. They were evaluated on ACL-6, ACL-7 and API-Bank (D-109, D-110).
  - **They are the D-111 GRPO start points.** As in PT-E arm D, they are merged in bf16 and GRPO trains a new LoRA on top.
- **The ACL-1 GRPO pool** `data/processed/pt/acl1/grpo_pool_hn.jsonl`: 1,200 prompts (684 CALL, 516 dataset-irrelevance NO_CALL), K 5–100, hard-negative distractors.
  - It was built in D-106 together with the D-107 SFT data, with the same request partition and the same seen-tool set.
  - **It has never been used for training**, so it is the natural pool: same task, same tool universe, no new data construction.
- **Not reusable as D-111 arms:**
  - the PT-E, R and N4-G GRPO adapters: different training data (`pt_bench`, N2), different start checkpoints and spent evaluation sets;
  - the archived agent-execution checkpoints: a different task.

  They remain historical context.

## 3. Which reward functions were previously evaluated?

- **Routing:** a single reward, R0 (1 for a correct tool or a correct NO_CALL, 0 for anything else, including invalid output).
  - The variants changed *sampling*, never the reward: difficulty filtering (D2), dynamic sampling, label anchoring.
  - **No routing reward has ever distinguished missed calls from false calls or wrong tools.**
- **Agent execution (archived):** R1 to R4, partial-credit rewards with execution and format terms. They belong to a different task and are not reused.

## 4. Why did earlier GRPO fail to outperform SFT consistently?

1. **Saturation (zero-variance groups).**
   - The SFT policy solves 87–90 % of training prompts in all 8 samples, so arm D received almost no gradient: 7.2–7.3 of 8 groups had zero variance, and KL stayed ≤ 0.004.
   - GRPO from base also saturates its own pool, from 39.5 % informative groups down to 7.6 % (PT-R6).
2. **A floor that R0 cannot learn.** 5.7–7.1 % of prompts are never solved, so their advantage is always zero. SFT cuts that floor to 1.7 %.
3. **Restoring signal did not help.**
   - Difficulty filtering (D2) and dynamic sampling raised the share of informative groups to 53–91 %, with no test gain.
   - The limitation is therefore what the reward can teach, not only how many groups carry signal.
4. **Rollout cost versus demonstration cost.** At matched compute and exposure, SFT wins or ties (Q4 +3.12, Q5 +0.72 inconclusive).

## 5. Did earlier GRPO change call propensity, call-decision discrimination or tool-selection discrimination?

- **Call propensity: yes.**
  - From the hard-negative start (N4-G), R0 GRPO converted missed calls into calls, at about 2 correct to 1 wrong. It also raised unnecessary calls: NO_CALL −4.7 to −8.1 pp.
  - So R0 moved the call threshold toward calling, because the hard-negative start abstains too often.
- **Call-decision discrimination: no.** Call AUROC changed by −0.003. At the start's call rate the gain is +0.1 [−0.5, +0.7] pp.
- **Tool-selection discrimination: no measurable change.** Forced choice moved +0.3 [−0.1, +0.7] pp, and selection accuracy when both models call by +0.1 to +0.3 pp.
- **From base (PT-E):** the joint gains (+4 to +6 pp) were not decomposed into call and selection parts on a matched design. Position bias fell (+21 → +8 pp gap), so part of the gain is format and ordering robustness.

## 6. Were earlier comparisons affected by exposure, reward imbalance or contamination?

- **Exposure:**
  - PT-E arm C (150 × 64 rollouts) against SFT (500 × 16 demonstrations) differ in exposure. PT-R added compute- and exposure-matched contrasts (Q4, Q5).
  - In N4-G, the GRPO arms saw the N2 pool on top of the SFT data; the start was the reference.
- **Reward imbalance:**
  - R0 rewards a correct NO_CALL and a correct tool equally, and penalises missed calls, false calls and wrong tools equally (0).
  - On the 57 % CALL pool, the gradient direction from a hard-negative start is dominated by missed-call groups, so R0 can only move the threshold. **This motivates the cost-sensitive R1 tested in D-111.**
- **Contamination and spent sets:**
  - The N4-G comparison used the N2 eval, which had already been inspected (D-086, D-087); it was a pilot comparison, not confirmatory.
  - PT-E and R used sealed test and confirm splits (now spent).
  - No GRPO result was confounded by training on evaluation requests, as far as the audit records (`PT_R1_integrity.json`, the N2 audit).

## 7. Consequences for the D-111 design

- **Reuse:** the D-107 Qwen adapters (start points) and the unused ACL-1 GRPO pool. No new SFT.
- **Rewards:**
  - keep R0 as the reference, as a reward ablation from the hard-negative start;
  - test a cost-sensitive R1, whose weights are fixed a priori and gated on dev only.
- **Diagnose before claiming:**
  - report AUROC, forced choice and matched call rate for every GRPO arm, because the earlier GRPO gains were threshold shifts (N7);
  - log the share of zero-variance groups, both actual and counterfactual for R0, to see whether the start saturates.
- **New confirmatory population:** ACL-8, a fresh holdout built like ACL-7 and excluding everything evaluated before (D-110, ACL-7).
  - ACL-7, API-Bank, ACL-1 dev and the earlier PT, N2 and N9 sets are spent or development data. They are used descriptively only.
