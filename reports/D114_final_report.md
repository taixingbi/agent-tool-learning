# D-114 final report: does the Granite effect hold with a second training seed?

**Verdict: REPLICATED** (registered rule). **The size of the effect depends on the seed, and so does the comparison with standard SFT.**

Balanced and cue-kept Granite 3.1 2B were trained again with seed 43. Data, recipe, tests and thresholds are those of D-113. The holdout (ACL-9) is also the same, so this tests another training run, not new data.

## Registered results (balanced − cue kept, 254 requests)

| | Seed 42 (D-113) | **Seed 43 (D-114)** | Condition | Met |
|---|---|---|---|---|
| Missed calls | −15.7 [−18.2, −13.1] | **−10.6 [−13.2, −8.1]** | interval below 0, ≥ 5 points | yes |
| Call flips, relative reduction | 82 % [76, 88] | **75 % [67, 82]** | interval above 0, ≥ 30 % | yes |
| False calls | −4.7 [−6.6, −2.9] | **−5.8 [−7.8, −3.9]** | upper bound < +3 | yes |
| Forced choice (choosing the tool) | −0.5 [−1.7, +0.8] | **+0.4 [−0.9, +1.8]** | lower bound > −2 | yes |
| Cue check on the control | 39.2 [34.4, 44.0] | **32.5 [28.0, 37.3]** | ≥ 10 points | yes |
| Hidden regression against the base | control only | **control only** | absent in balanced | yes |

Holm-adjusted p is below 0.001 for both effect tests. The missed-call effect is **5.0 points [2.6, 7.4] smaller** with seed 43.

## Levels, seed 43 (%)

| Arm | Missed, random lists | Missed, near-miss lists | False calls | Forced choice | AUROC | Joint | Call flips |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 10.2 | 6.1 | 32.1 | 88.5 | 86.4 | 74.4 | 11.2 |
| Standard SFT | 3.5 | 2.8 | 28.8 | 91.8 | 93.8 | 80.6 | 3.7 |
| Original hard-negative SFT | 43.9 | 5.3 | 20.3 | 92.4 | 87.6 | 74.8 | 39.2 |
| Cue kept (control) | 36.4 | 3.1 | 22.5 | 92.4 | 88.1 | 76.1 | 33.3 |
| **Balanced** | **11.4** | **6.9** | **16.7** | **92.8** | **94.4** | **84.3** | **8.5** |

## Discrimination

- **Choosing the tool:** unchanged against the control.
- **Call or no call:** pooled AUROC rises by 6.3 points. Within each list type it barely moves (+0.4 [0.1, 0.7] random, +0.3 [−0.9, +1.4] near-miss).
- **Matched call rates:** +8.4 [6.8, 10.0] points of joint accuracy with one threshold, but **+0.3 [−1.1, +1.8]** with one per list type.
- **Reading, as in D-113:** balancing repairs a list-dependent criterion. It does not make the model better at telling requests apart.

## Negative and contradictory results

1. **Balanced training misses more calls than standard SFT, and more so with this seed:** +6.0 points [3.9, 8.4], against +2.7 with seed 42. At one matched call rate the joint difference is −0.2 [−1.6, +1.2]: no gain.
2. **API-Bank contradicts seed 42.** Balanced training misses **15.8 points more** calls than standard SFT [12.9, 18.8]; with seed 42 the difference was −0.8 [−3.5, +2.0]. Forced choice (−5.4) and AUROC (−2.2) are lower too, and it stays behind at a matched call rate (−2.3 [−4.0, −0.8]). D-113 had seen this cost only in Qwen.
3. **On near-miss lists it misses 3.7 points more calls** than the control [1.8, 5.9].
4. **Some list sensitivity remains:** 4.7 points more call flips than standard SFT [2.3, 7.2].
5. **At low NO_CALL shares standard SFT is better** (−2.8 [−4.9, −0.8] at 10 %). The simulated crossover is at about 27 %.
6. Requests that need no tool: +0.6 [0.0, +1.6] false calls against the control.

**Other descriptive checks agree with the main result:** ACL-7, balanced − cue kept, −12.2 missed and −5.4 false; API-Bank −11.9 missed and −0.9 [−2.4, +0.6] false. Without items flagged as ambiguous by the automatic rule: −12.0 missed, −5.2 false.

## Effect on the paper

[Manuscript v3.2](../paper1-tool-routing/paper/v3.2_acl_2026-12-31/main.pdf) adds the seed. v3.1 is unchanged.

| v3.1 | v3.2 |
|---|---|
| Granite's intervention has one seed | Two seeds per family; the later start of this seed is disclosed |
| False calls fall by 3 to 5 points | 3 to 6 |
| 3 to 4 more points of missed calls than standard SFT | 2.7 to 6.0 |
| The API-Bank cost is reported for Qwen only | Also for Granite, as dependent on the seed (−0.8 and +15.8) |

The central claim is stronger, because it now holds in two families with two seeds each. The case for balanced training as a *method* is weaker. The D-113 decision (GO for external human review) stands and applies to v3.2.

## Execution record

| Item | Value |
|---|---|
| Session | started 4:07 AM ET, 2026-12-31; limit 7:07 AM |
| Service | idle at the check; stopped 4:10:18, verified 6:04:02 AM ET; down 1 h 54 min |
| Restored | health 200, Qwen2.5-7B-Instruct, context 4,096, identical launch arguments, correct answers, 20,205 MiB, no leftover processes |
| Training | 2 runs, 250 of 250 steps each, no failures; hashes in `results/D114_window.json` |
| Reused | base and seed-42 rows (D-113); standard and hard-negative seed-43 adapters (D-107, hashes verified) |
| GPU | peak 76 °C; 0 new Xid errors |
| Serving check | seed-42 control run again: 634 of 640 predictions identical |
| Analysis check | the seed-42 levels and main contrasts recomputed in the same run equal D-113 exactly |
| Tests | 339 passed, 6 skipped |

## Deviations and limits

- **Amendment A1:** the first analysis run crashed on a wrong path in its last step, before anything was printed or saved. One line was moved; no statistic changed ([record](D114_preregistration_amendments.md)).
- **The label-cleaned repeat was not run for this seed.** It needs the AI-generated labels, which were not to be opened. The false-call reduction for seed 43 therefore includes items whose NO_CALL label is doubtful. With seed 42, cleaning reduced it from −4.7 to −3.5.
- **The review folder was not opened,** neither the key nor the AI labels.
- **Two seeds** show that the sign is stable. They do not give a reliable estimate of the spread between seeds.
- The local anonymized bundle is still the D-113 one. It does not contain D-114.

**Still open before submission:** the human label check, author approval, a repeated literature search, and archive hosting.
