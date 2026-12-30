# D-111 reward design and diagnostics

**Scope:** Qwen2.5-1.5B-Instruct, routing GRPO with LoRA, on the ACL-1 GRPO pool (1,200 prompts, 57 % CALL).

**Sources:**
- `results/D111_gate.json` (the registered dev gate);
- `results/D111_reward_diagnostics.json` (per-step logs of every run);
- `results/D111_analysis.json` (held-out effects);
- the configs `paper1-post-training/configs/d111_grpo_{r0,r1,r1b}.yaml`.

Everything in §1–§4 comes from training and development data. The held-out comparison of R0 and R1 (§5) is a registered secondary contrast, read after the freeze. **No reward weight was changed after any test result was seen.**

## 1. Rewards compared

| Outcome | R0 (the PT-E reward) | R1 (cost-sensitive; selected) | R1b (fallback; not used) |
|---|---:|---:|---:|
| correct tool / correct NO_CALL | 1 / 1 | +1 / +1 | +1 / +1 |
| wrong tool | 0 | −0.5 | −0.5 |
| false call | 0 | −0.5 | −1.0 |
| missed call | 0 | −1.0 | −1.0 |
| invalid output | 0 | −1.0 | −1.0 |

- **Advantage:** the reward minus the group mean (no std scaling), G = 8.
- **How R1 shapes the advantage:**
  - Within a CALL prompt, a missed call now sits 0.5 below a wrong tool, so abstaining under uncertainty is pushed toward calling.
  - Within a NO_CALL prompt, a false call stays 1.5 below a correct abstention.
- **What the reward cannot do:** it never compares a CALL prompt against a NO_CALL prompt. A group-relative advantage only ranks rollouts **of the same prompt**.

## 2. The registered dev gate (30-step R1 pilot from hard-negative SFT)

| Quantity | Start (G2, merged) | Pilot after 30 steps |
|---|---:|---:|
| ACL-1 dev joint | 77.3 | 77.3 |
| dev CALL accuracy | 82.5 | 83.8 |
| dev NO_CALL accuracy | 72.1 | 70.8 |
| dev missed calls | 10.8 | 9.6 |
| dev false calls | 27.5 | 28.8 |
| dev invalid output | 0.8 | 0.8 |

- **Conditions:** V1 held (signal: 63 % zero-variance groups, threshold 75 %), V2 held (format) and V3 held (no hacking).
- **Choice:** R1 was kept, so R1b was never used.
- **Budget:** median step time 26.7 s, so S = 100 steps for every arm.
- **Disclosure: the pilot is a prefix of the G5 run.** Same start, seed and prompt order, so G5 reproduces the pilot's first steps. The pilot is not an arm and was evaluated only on dev.

## 3. Learning signal

Shares of zero-variance groups are given for the first and last 10 steps. Each cell shows the actual share under the run's own reward, then the counterfactual R0 share computed on **the same rollouts** from the logged per-group outcomes.

| Run (reward) | Zero-variance groups, first 10 steps (actual / R0) | Last 10 steps (actual / R0) | Mixed groups drawn | KL / token, last 10 | Entropy est., first → last |
|---|---|---|---:|---:|---|
| G5 HN-SFT + GRPO (R1) | 0.68 / 0.70 | 0.76 / 0.78 | 29.0 % | 0.029 | 0.17 → 0.11 |
| G5-R0 HN-SFT + GRPO (R0) | 0.69 / 0.69 | 0.73 / 0.73 | 28.9 % | 0.039 | 0.18 → 0.09 |
| G5 seed 43 (R1) | 0.74 / 0.80 | 0.85 / 0.85 | 27.8 % | 0.007 | 0.13 → 0.05 |
| G4 SFT + GRPO (R1) | 0.60 / 0.66 | 0.64 / 0.70 | 33.6 % | 0.019 | 0.16 → 0.15 |
| G3 base + GRPO (R1) | 0.49 / 0.63 | 0.68 / 0.75 | 40.9 % | 0.028 | 0.44 → 0.12 |

- **Signal exists but saturates.**
  - From the SFT starts, 60–76 % of groups carry no signal, and the share rises during training. This is the PT-E / PT-R pattern again (`D111_existing_grpo_audit.md` §4).
  - From base, signal starts higher (51 % mixed) and still falls to about 33 % by the end.
- **R1 adds signal only where wrong-tool and missed-call outcomes co-occur in a group.**
  - Counterfactually, R1 lowers the zero-variance share by 0–14 points against R0 on the same rollouts. The largest drop is from base (0.49 vs 0.63), where wrong-tool, missed-call and invalid outcomes are mixed.
  - From the hard-negative start the gain is only 1–3 points: most uninformative groups are all-correct, and R1 cannot change that.
- **KL and entropy:**
  - KL stays small: ≤ 0.04 per token (k3, β 0.04).
  - Entropy falls in every run, most from base (0.44 → 0.12): the policy sharpens on its own outputs.

## 4. What the rollouts show: missed calls versus false calls

Rates are measured on the GRPO pool rollouts at T = 1, first 10 → last 10 steps.

| Run | Missed calls (CALL prompts) | False calls (NO_CALL prompts) | Invalid |
|---|---|---|---|
| G5 (R1) | 10.8 % → 4.2 % | 7.1 % → 12.9 % | 2.7 % → 1.6 % |
| G5-R0 (R0) | 11.1 % → 6.9 % | 7.1 % → 11.4 % | 3.0 % → 1.4 % |
| G5 seed 43 (R1) | 12.2 % → 4.1 % | 7.7 % → 15.9 % | 1.6 % → 1.1 % |
| G4 (R1) | 3.5 % → 6.1 % | 35.8 % → 28.2 % | 4.1 % → 3.7 % |
| G3 (R1) | 4.9 % → 7.8 % | 54.0 % → 49.6 % | 9.7 % → 3.0 % |

- **Direction:** GRPO moves each start toward the error it makes most often.
  - The hard-negative start abstains too often, so it learns to call more.
  - The standard-SFT and base starts call too often, so they learn to abstain more.
- **Reward hacking checks:** no reward hacking is visible.
  - Invalid outputs fall in every run.
  - No run collapses to always-call or always-abstain: ACL-8 call rates are 54–64 % against a 50 % true CALL share.
  - Completions stay 4–5 tokens long, with no format exploits.

## 5. Held-out consequence of the reward choice

These are registered secondary contrasts on ACL-8, G5 (R1) − G5-R0 (R0), both at step 100:

| Metric | Δ (pp) [95 % CI] |
|---|---|
| missed-call rate | −3.2 [−4.5, −2.0] |
| false-call rate | +2.2 [+1.2, +3.4] |
| joint accuracy | +0.3 [−0.6, +1.1] |
| forced choice | +0.0 [−0.4, +0.4] |
| call AUROC (×100) | −0.1 [−0.2, −0.0] |
| call rate | +2.7 [+1.9, +3.6] |

- **R1 moves the same model further along the same trade-off.** About 3 fewer missed calls cost about 2 more false calls. Joint accuracy and discrimination do not change.
- **Both rewards produce the G5 hidden regression** (§5 of `D111_final_report.md`):
  - G5-R0 − G2: missed calls −10.3, false calls +6.3;
  - G5 − G2: −13.4 / +8.6.

## 6. Conclusions on reward design

1. **The reward implementation worked as intended.**
   - Signal was present (28–41 % of drawn groups mixed over a run; up to 51 % early from base) and KL stayed small.
   - There was no format or class-collapse hacking.
   - The negative held-out result is therefore not a broken-reward artefact.
2. **A cost-sensitive reward changes how far GRPO moves the call threshold, not whether it discriminates better.**
   - R1's asymmetry (missed −1.0 vs false −0.5) buys about 3 pp fewer missed calls than R0, for about 2 pp more false calls.
3. **Within-prompt advantages can trade only like against like.**
   - Missed calls (on CALL prompts) and false calls (on NO_CALL prompts) are never compared within a group, so no per-outcome weighting can teach the router which prompts need a tool. That is exactly the discrimination the hard-negative regression lacks.
   - This is a mechanism-level reason, consistent with N7, that no reward-weight change within this family is likely to remove the trade-off.
4. **Not tested** (and not claimed):
   - rewards that compare across prompts (for example pairwise CALL/NO_CALL twins in one group);
   - other advantage normalisations;
   - larger group sizes;
   - longer training;
   - other models.
