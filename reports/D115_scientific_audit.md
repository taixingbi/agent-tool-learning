# D-115 scientific audit: the candidate-list intervention (D-113, D-114) and manuscript v3.2

**Verdict: the central result is sound. No scientific blocker was found. Five statements in v3.2 go further than the evidence and are corrected in v3.3.**

**Updated the same day** after two further checks: resampling by gold tool on every set (`d115_tool_clusters.py`) and the list-only cue in public data (`d115_public_audit.py`). They weaken findings 1 and 2 in part and add finding 5 and §8.

**Method.** `paper1-post-training/acl/d115_audit.py` shares no code with the frozen analyses. It starts from the raw generations, rescores them, and uses its own bootstrap with a different seed. Output: `results/D115_audit.json`. The audit is post hoc and changes no registered result. The review folder (key and AI labels) was not read.

## 1. What must change in the manuscript

| # | v3.2 says or implies | What the stored results show | Severity |
|---|---|---|---|
| **1** | "The hidden regression is absent" after balancing | True on I5 and I3. **On API-Bank, balanced Qwen still meets the definition in both seeds** (joint +21.8 and +21.4; CALL accuracy −7.3 and −10.8 against the base). With APIs resampled instead of dialogues, seed 42 becomes uncertain (CALL [−13.5, +0.5]); seed 43 holds. v3.2 reports the missed calls there but never says this | MAJOR |
| **2** | "The effect is on the criterion, not on discrimination" | True on I5. **On API-Bank, balancing also improves discrimination over the control in all four runs**: forced choice +2.0 to +4.6, AUROC +3.1 to +5.6, joint +5.1 to +8.1 at a matched rate, all intervals above 0. With APIs resampled, the AUROC and joint gains hold and the **forced-choice gains do not**. API-Bank has one list type, so a list-type criterion cannot explain it. On I3 with rates matched per list type, Qwen keeps +1.6 [0.4, 2.7] | MAJOR |
| **3** | "The benefit comes from removing the cue, not from harder refusals" (abstract) | The no-near-miss set was trained for **Qwen only** | MAJOR |
| **4** | At one matched rate the gain over standard SFT is "below one point and not significant" | True on I5. On I3: Qwen +2.8 [1.3, 4.3], Granite +2.2 [0.9, 3.4]. On API-Bank, Granite seed 43: **−2.3 [−4.0, −0.8]**. "No consistent gain" is the accurate wording | MINOR |
| **5** | The list cue explains the regression of the *original* hard-negative models | Only in part. Balancing removes 59 to 86 % of the matched control's excess missed calls over standard SFT, but **30 to 34 % (Qwen) and 50 to 80 % (Granite)** of the original models' excess. In Qwen about half is already gone in the control, whose NO_CALL requests differ. That mix was not varied by itself | MAJOR |

Finding 2 is favourable to balanced training in part, but it narrows the paper's explanation. It is reported for that reason.

## 2. Checks and results

| Question | Check | Result |
|---|---|---|
| **Scoring** | 24,384 generations (12 models × 2,032 items) rescored from raw text | **0 outcomes differ** |
| **Recomputation** | Missed calls, false calls, forced choice and flips for four runs | Every point equal; interval ends within 0.2 points (flips within 1) |
| **Train and test separation** | Normalized request text of five training sets against I5, its calibration set, I3 and API-Bank | **0 shared requests**; 0 golds of the unseen tracks occur in any training list |
| **Calibration and test** | Calibration set (I4 calibration split) against I5 | 0 shared requests |
| **Matched evaluation pairs** | Request and gold position within each pair | 508 of 508 identical |
| **Matched control** | Request, label, list size, gold position and order across S3, S4 and S5 | Identical in all 4,000 rows. 2,040 lists are the same in S3 and S4; 980 CALL and 980 NO_CALL lists swap type |
| **Resampling unit** | 254 requests have 217 distinct gold tools. Bootstrap by gold tool | Interval ends move by at most 0.3 points |
| **Fixed thresholds in matched-rate analysis** | Thresholds refitted in every draw | No conclusion changes; see §4 |
| **One subset drives it?** | Seen tools, unseen tools, unseen families, K = 5 and 20 | Fewer missed calls in all 20 cells. Weakest: Qwen seed 43, unseen tools, −1.2 (20 requests) |
| **A few requests drive it?** | Direction per request | 66 to 126 requests improve, 8 to 17 get worse |
| **One dataset drives it?** | Same contrast on I5, I3 and API-Bank | Fewer missed calls in all 12 run × set cells (−6.2 to −15.7), every interval below 0 |

Exact text overlap is a weak test. The embedding check (cosine ≥ 0.90) was run before inference in D-113 and was not repeated here.

## 3. Two kinds of uncertainty

The manuscript's intervals are **within-seed**: they describe the choice of test requests for one fixed pair of trained models. They say nothing about another training run.

| Missed calls, balanced − cue kept | Seed 42 | Seed 43 | Difference between seeds | Within-seed standard error | Between-seed SD (1 df) |
|---|---:|---:|---:|---:|---:|
| Qwen | −8.8 | −6.2 | 2.6 [0.4, 4.8] | 1.2, 1.1 | 1.8 |
| Granite | −15.7 | −10.6 | 5.0 [2.6, 7.5] | 1.3, 1.3 | 3.6 |

- **Training variability is at least as large as sampling error.** In both families the seeds differ by more than request sampling explains.
- **With the training run as the unit there are four observations.** All have the same sign. An exact sign test gives p = 0.125, which cannot reach 0.05 with four runs.
- **A rough interval over runs** (these two families, pooled within-family seed variance, 2 degrees of freedom) is −10.3 [−16.4, −4.2]. It assumes normality and equal variances. It is descriptive.
- **What this supports:** a stable direction in four of four trainings, and an uncertain size. It does not support a precise effect or a claim about other models.
- **Reusing I5 for Granite's second seed** tests another training run on the same requests. It is not external validation.
- **The comparison with standard SFT is less stable** than the main contrast. On API-Bank the Granite gap is −0.8 with one seed and +15.8 with the other. Two seeds cannot say which is typical.

## 4. Calibration or discrimination?

Joint accuracy, balanced − cue kept on I5. Thresholds were refitted in each of 2,000 draws.

| | Qwen 42 | Qwen 43 | Granite 42 | Granite 43 |
|---|---|---|---|---|
| One matched rate | +7.3 [6.0, 8.9] | +6.1 [4.6, 7.5] | +10.7 [8.9, 12.3] | +8.6 [6.9, 10.3] |
| **Matched per list type** | **−0.2 [−1.4, 0.7]** | **+0.2 [−1.0, 1.2]** | **+0.1 [−1.2, 1.1]** | **+0.5 [−0.7, 1.4]** |
| Pooled AUROC | +5.8 | +4.6 | +8.0 | +6.3 |
| AUROC, random lists | +0.3 | +0.3 | +0.5 | +0.4 |
| AUROC, near-miss lists | +0.5 | +0.2 | +0.5 | +0.3 |

- **On I5 the reading holds.** The per-list-type intervals lie within ±2 points. That is inside the 3-point margin, so this is evidence of a small or zero effect, not only a failure to find one.
- Small AUROC gains on random lists are statistically clear (0.3 to 0.5 points) but tiny.
- Pooled AUROC alone would mislead: it rises 5 to 8 points because the criterion no longer moves between list types.
- **On API-Bank the reading fails** (finding 2 above).
- Matching uses test-set call rates. It is a diagnostic, not something a deployed system can do.

## 5. Is the causal claim supported?

**Yes, for this statement:** changing which lists go with which labels in the training data changed missed calls, for two model families and one recipe.

- Assignment is by construction. Requests, labels, list sizes, gold positions, order, recipe and seed are held fixed.
- The control reproduces the behaviour (calls only on the near-miss list minus only on the random list: 28 to 39 points).
- Two different ways of removing the association, balancing and dropping near-misses, give the same gain in Qwen.

**Limits that remain:**

1. **Shortcut or missing coverage?** The control contains no CALL example with a random list. "The model learned the cue" and "the model never saw that combination" are the same manipulation here. No arm varies the strength of the association.
2. **Two things move together** between S4 and S3: near-miss lists leave 980 CALL items and enter 980 NO_CALL items. The no-near-miss arm separates them, in Qwen only.
3. **Which property is read** (similarity among tools, topic, size) is not identified.
4. **Standard SFT is not a matched control.** Its NO_CALL requests differ. Comparisons with it are descriptive.
5. **Evaluation lists share the design** of the training lists: two synthetic types. API-Bank is the only external test, and there the cue does not explain the remaining gap to standard SFT.

## 6. Dependence on definitions

- **Hidden-regression cut-offs.** Over nine settings (joint tolerance 0, 1, 2; class drop 3, 5, 8), original hard-negative SFT meets the definition on I5 and I3 in all nine, in both families. The cue-kept control does so on I5 when the drop is 3 or 5, but mostly not at 8. Balanced training never does on I5 or I3; balanced Qwen does on API-Bank at 3 and 5 in both seeds.
- **Labels.** With items an AI reader found servable removed, the drop in false calls shrinks (Qwen −4.0 to −1.9; conservative −0.6, not significant). Missed calls use CALL items only and are not affected by that problem. **No human has checked any label. This remains the main open risk.**

## 7. Classification

| Item | Class |
|---|---|
| Scientific blocker | none found |
| Findings 1 to 3 and 5 | MAJOR, wording; fixed in v3.3 |
| Finding 4; two kinds of uncertainty not shown in numbers | MINOR; fixed in v3.3 |
| Human label check | **open gate, owned by the author** |
| Cue strength never varied; near-miss-free arm in one family; two seeds | limits; need training, which is out of scope |

## 8. Checks added after the first version

**Gold tools as the resampling unit.** API-Bank's 212 dialogues use only 49 gold APIs, and one API supplies 21 % of the items.

| Registered test on API-Bank | By dialogue | By API | Class by API |
|---|---|---|---|
| Granite, hard-negative − standard SFT, missed calls | +8.9 [5.2, 12.8] | [1.0, 17.3], Holm p = 0.058 | **inconclusive** |
| OLMo, the same models' joint accuracy at 90 % NO_CALL | +4.8 [2.5, 7.1] | [0.6, 8.2], Holm p = 0.058 | **inconclusive** |
| The other ten | | wider | unchanged |

All I3 tests keep their class. The registered verdicts are not changed. The paper reports both units.

**I5 has a list cue of its own.** A classifier that sees only the list predicts the label with AUROC 54.0 on random and **80.2 on hard** lists. Removing the gold tool also removes the centre of a hard list. Missed calls and forced choice use CALL items only, so the registered tests are not affected. Hard-list AUROC and false calls may be.

**Does the cue exist in public training data?** At equal list length and with lexical features: xLAM plus its irrelevance set 57.0 [55.8, 58.3]; When2Call preference data 48.5; our hard-negative data 92.1; our standard data 52.0. The strong cue comes from mining around the gold tool, not from public data as distributed. This limits how common the problem is claimed to be.

**Against standard SFT on I5.** One matched rate: −0.2 to +1.1, every interval includes 0. Matched per list type: +1.1 to +1.6. Hard-list AUROC: +4.2 to +5.2, but the cue-kept models share most of it. This is not a matched comparison.

**API-Bank, balanced − standard SFT, missed calls:** Qwen +10.4 and +12.9; Granite −0.8 and +15.8 [6.4, 24.7]. Most of the Granite swing comes from the reference: standard SFT misses 21.8 % with one seed and 9.3 % with the other.
