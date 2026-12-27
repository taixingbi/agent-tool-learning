# S4-D — Screening on UTRB-v1: validation and regression results (D-101)

**Status:** screening on UTRB-v1 (development-era, previously inspected). This is **not** confirmation; confirm3 stays sealed.

**Source:**
- `results/S4_analysis.json`, from the registered `s4_analyze.py`.
- Rows in `results/pt_runs/s4/sealed/` (gitignored); every file's sha256 matches `SEALED.json`.

**Run:**
- 2026-12-27, 1:42–3:50 PM ET, 7,698 s.
- 6 arms × 2,840 items × 3 requests at 8 workers; 0 foreign requests, 0 skipped rows, 0 missing exact scores.
- P0-Cal needs no inference; it is derived from the P0 rows.

**Prompts:** frozen and pushed before the run (`results/S4_prompts_freeze.json`, commit `2dd51a2`). The screening script verified every hash.

## 1. Arm metrics (UTRB-v1, 2,840 items, %)

| Arm | joint [95 % CI] | NO_CALL | correct tool | forced | unnecessary | missed | invalid | call rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| P0 | 62.29 [59.15, 65.32] | 20.68 | 76.82 | 79.71 | 78.64 | 4.89 | 0.70 | 90.32 |
| P0-Cal (τ = 0.564) | 62.54 | 22.04 | 76.67 | 79.71 | 77.96 | 5.18 | 0.00 | 90.46 |
| P3-Transfer | 63.20 | 26.12 | 76.15 | 79.57 | 72.79 | 5.89 | 0.77 | 88.10 |
| Q1 | 62.46 | 25.58 | 75.34 | 78.95 | 72.52 | 6.41 | 0.95 | 87.68 |
| Q2 | 62.82 | 23.40 | 76.58 | 79.67 | 74.56 | 5.04 | 1.13 | 89.08 |
| **Q3 (= P0 text)** | **62.32** | 20.68 | 76.86 | 79.76 | 78.64 | 4.89 | 0.70 | 90.32 |
| Q-Control | 61.94 | 21.36 | 76.10 | 79.24 | 77.01 | 5.27 | 0.92 | 89.65 |

**By candidate count K** (joint, %):

| Arm | K = 5 | 10 | 20 | 50 | 100 |
|---|---:|---:|---:|---:|---:|
| P0 | 74.82 | 65.67 | 61.09 | 54.75 | 55.11 |
| P3-Transfer | 74.82 | 67.43 | 62.50 | 56.34 | 54.93 |
| Q1 | 72.36 | 67.43 | 62.15 | 55.99 | 54.40 |
| Q2 | 74.30 | 67.43 | 61.62 | 54.75 | 55.99 |
| Q3 | 74.82 | 65.67 | 61.09 | 54.93 | 55.11 |
| Q-Control | 73.94 | 65.32 | 60.21 | 55.46 | 54.75 |

## 2. Registered contrasts

All contrasts are paired and request-clustered (568 clusters, 4,000 resamples); Holm is applied over 8.

| ID | Contrast | Δ joint [95 % CI] | Holm p | Δ NO_CALL | Δ correct | Δ forced | Δ missed | Δ invalid | fixed / broken |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **C1** | **Q3 − P0 (primary)** | **+0.04 [0.00, 0.11]** | 1.00 | 0.00 | +0.05 | +0.05 | 0.00 | 0.00 | 1 / 0 |
| **C2** | **Q3 − P0-Cal** | **−0.21 [−0.56, 0.14]** | 1.00 | −1.36 | +0.19 | +0.05 | −0.29 | +0.70 | 9 / 15 |
| **C3** | **Q3 − Q-Control** | **+0.39 [−0.53, 1.27]** | 1.00 | −0.68 | +0.76 | +0.52 | −0.38 | −0.21 | 83 / 72 |
| C4 | Q1 − P0 | +0.18 [−0.88, 1.20] | 1.00 | +4.90 | −1.47 | −0.76 | +1.52 | +0.25 | 93 / 88 |
| C5 | Q2 − P0 | +0.53 [−0.32, 1.37] | 1.00 | +2.72 | −0.24 | −0.05 | +0.14 | +0.42 | 80 / 65 |
| C6 | P0-Cal − P0 | +0.25 [−0.11, 0.60] | 1.00 | +1.36 | −0.14 | 0.00 | +0.29 | −0.70 | 15 / 8 |
| C7 | Q3 − P3-Transfer | −0.88 [−1.90, 0.07] | 0.64 | −5.44 | +0.71 | +0.19 | −1.00 | −0.07 | 74 / 99 |
| C8 | Q-Control − P0 | −0.35 [−1.23, 0.56] | 1.00 | +0.68 | −0.71 | −0.48 | +0.38 | +0.21 | 72 / 82 |

**C1 measures repeatability, not optimization.** Q3 is byte-identical to P0, so C1 compares two independent runs of the same prompt on the shared server:
- 1 item fixed, 0 broken;
- greedy predictions differ on 1 item and forced choices on 1 item (P0 vs Q3 rows);
- exact log P(NO) differs by more than 0.001 on 1,276 items (median |Δ| 0.0000, max 0.203 nats), which is batch-level floating-point nondeterminism in fp16.

This is the run-to-run noise floor of the screen (≈ 0.04 pp).

**Other arms vs P0-Cal and Q-Control (descriptive, uncorrected):**

| Contrast | vs P0-Cal | vs Q-Control |
|---|---|---|
| Q1 | −0.07 [−1.09, 0.95] | +0.53 [−0.49, 1.51] |
| Q2 | +0.28 [−0.60, 1.13] | +0.88 [0.11, 1.65] |
| P3-Transfer | +0.67 [−0.32, 1.69] | +1.27 [0.14, 2.43] |

The two intervals that exclude 0 are against Q-Control, whose own V2g and UTRB results include its duplicated protocol sentence. None survives a multiplicity correction, and none is a registered contrast.

## 3. Registered outcome

| Criterion | Result |
|---|---|
| C1 ≥ +3.0 pp MME, CI > 0, Holm < 0.05 | **no** (+0.04) |
| Q3 beats P0-Cal (C2 lower bound > 0) | **no** |
| Q3 beats Q-Control (C3 lower bound > 0) | **no** |
| Protected metrics within tolerance (C1) | yes (trivially: Q3 = P0) |
| Q3 beats P0 at matched call rate | **no** (−0.18 [−0.49, 0.11]) |
| C1 upper bound < MME | yes (0.11) |

**Mapping:** C1's upper bound is below the MME and the critical contrasts do not exclude 0. Under the preregistered mapping (§7), the outcome is **NO-GO**.

## 4. Regressions and subgroups (Δ joint vs P0, pp; descriptive, uncorrected)

| Subgroup (n) | P3-T | Q1 | Q2 | Q3 | Q-C | P0-Cal |
|---|---:|---:|---:|---:|---:|---:|
| ambiguous (465) | −2.15 | −1.72 | +0.22 | 0.00 | +1.29 | −0.22 |
| unambiguous (2,375) | +1.52 | +0.55 | +0.59 | +0.04 | −0.67 | +0.34 |
| high density (456) | −1.75 | −1.75 | −0.22 | 0.00 | −1.10 | −0.44 |
| seen tool (670) | −0.60 | −0.45 | −0.45 | +0.15 | −0.60 | +0.15 |
| unseen tool (725) | −1.52 | **−3.45** | −0.41 | 0.00 | −1.38 | −0.28 |
| unseen family (710) | +0.14 | −0.42 | +0.14 | 0.00 | −0.14 | −0.28 |
| NO_CALL (735) | +5.44 | +4.90 | +2.72 | 0.00 | +0.68 | +1.36 |

**Regression pattern:**
- Every prompt that gains on NO_CALL items loses on tool items, most of all on unseen tools, high-density catalogues and ambiguous requests.
- Q1's −3.45 pp on unseen tools is the largest single regression.
- Per-arm fixed / broken counts are near parity (for example Q1 93 / 88; P3-T vs Q3 99 / 74), so the prompts re-shuffle which items are right rather than adding new correct ones.

**Error categories (P0 → arm, counts):**
- Unnecessary calls fall from 578 to 533–548 in the "abstention-leaning" arms (Q1, Q2, P3-T).
- Missed calls rise from 103 to 106–135 in the same arms.
- Similar-distractor wrong tools stay at 349–365 in every arm.

## 5. Compatibility with S3

S4 re-ran P0 and P3-Transfer with request C, which adds the exact score:

| Arm | Greedy disagreements vs S3 rows | Forced disagreements | Δ joint vs S3 |
|---|---:|---:|---:|
| P0 | 1 | 1 | −0.04 |
| P3-Transfer | 3 | 4 | 0.00 |

The S3 and S4 measurements are interchangeable.
