# E2 — Call propensity versus discrimination (mandatory analysis)

**Decision:** D-103.

**Status:** screening on UTRB-v1; not confirmation.

**Sources:**
- `results/E2_analysis.json` (registered);
- `results/E2_gepan_matched_call_rate.json` (a descriptive supplement for GEPA-native, labelled as not registered).

## 1. The registered GEPA arm

**The arm is P0.** The registered GEPA arm is the seed prompt, because no GEPA candidate passed the validation-only deployability check. The propensity questions therefore have trivial answers for the arm itself:

| Question | Registered GEPA arm (= P0) |
|---|---|
| Improves tool discrimination (forced choice)? | no change (0.00) |
| Improves call vs no-call separation (exact-score AUROC)? | no change (0.6725 vs 0.6725) |
| Changes only willingness to call? | no change |
| Introduces missed calls? | no |
| Corrects errors threshold calibration cannot? | no. **GEPA − P0-Cal = −0.25 [−0.60, +0.11]**. GEPA-Cal is identical to P0-Cal, because the prompt and therefore the development threshold are the same |

**At matched call rate (registered):**
- **Method:** P0 thresholded on S\* to the GEPA prompt's V2g call rate (86.3 %).
- **Result:** GEPA − P0 = −0.21 [−0.49, +0.04]. This is the difference between greedy decoding and thresholded decoding of the same prompt.

**GEPA vs P0-Cal cross-table (2,840 items):**

| | P0-Cal correct | P0-Cal wrong |
|---|---|---|
| GEPA correct | 1,761 | 8 (7 missed calls, 1 unnecessary call fixed by greedy decoding) |
| GEPA wrong | 15 (11 unnecessary calls, 4 invalid outputs) | 1,056 |

**What calibration does here:** it repairs P0's 20 invalid outputs (by taking the forced choice) and moves a few NO_CALL decisions. GEPA, being P0, corrects nothing that calibration cannot.

## 2. GEPA-native (candidate 8; descriptive)

| Diagnostic | GEPAN − P0 | Reading |
|---|---|---|
| Joint | −0.42 [−1.51, +0.67] | no gain |
| Forced choice (tool discrimination at a fixed call decision) | −0.81 [−2.11, +0.47] | no better discrimination |
| Exact-score AUROC (call vs no-call separation) | **−0.014 [−0.027, −0.002]** (0.658 vs 0.673) | **worse** separation |
| Call rate | +0.67 [−0.14, +1.51] | slightly more willing to call |
| NO_CALL accuracy | −1.63 [−3.33, 0.00] | more unnecessary calls |
| Missed calls | **−1.71 [−2.45, −1.03]** | fewer missed calls: the propensity shift |
| Invalid outputs | **+1.02 [+0.56, +1.51]** | the appended-sentence protocol defect |
| Fixed / broken vs P0 | 91 / 103 | net −12 items |

**At matched call rate (descriptive supplement):**
- **Method:** P0 thresholded to GEPAN's V2g-H call rate (89.0 %; P0's resulting UTRB-v1 call rate 92.6 %, joint 62.82 %).
- **Result:** GEPAN − matched P0 = **−0.95 [−1.97, +0.11]**.
- **Components:** correct tool −1.28 [−2.63, +0.05]; NO_CALL 0.00; invalid +1.73 [+1.23, +2.25].

**Conclusion for GEPA-native:**
- GEPA's own best candidate is a **propensity shift towards calling** (fewer missed calls, more unnecessary calls), plus a protocol defect (invalid outputs).
- It brings **no** discrimination gain: forced choice is unchanged or lower, and the exact-score AUROC is lower.
- At P0's matched call rate it is, if anything, worse.
- On the held-out validation set V2g-H the same pattern appeared before screening: NO_CALL −6.6 pp, missed calls −2.7 pp.

## 3. Comparison with the other input-side arms

**Ranges across the arms:**
- Exact-score AUROC: 0.658 (GEPAN) to 0.686 (Q1). Only Q1's +0.013 [+0.001, +0.025] has a CI excluding 0 (descriptive; as in S4).
- Matched-call-rate differences vs P0: from −0.56 (QC) to +0.88 (P3T). Every CI includes 0.

**The QC2 control:** as clean generic rewrite, QC2 is −0.28 [−0.95, +0.42] vs P0, and −0.49 [−1.20, +0.21] at matched call rate. Its forced choice is −0.86 [−1.66, −0.05].

**Overall:** in E2, as in S2–S4, the input-side variants move the call threshold by small amounts. None improves tool discrimination or call-vs-no-call separation beyond what thresholding P0's own score achieves.
