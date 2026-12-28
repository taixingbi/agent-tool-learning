# E2-E — Frozen screening on UTRB-v1 (registered analysis)

**Decision:** D-103.

**Status:** **screening** on UTRB-v1, a development-era benchmark inspected in S1–S4. **Not independent confirmation.**

**Records:**
- the analysis is `results/E2_analysis.json` (`e2_analyze.py`, hashed in the pre-run freeze `2b7532c`);
- the prompts were frozen and pushed before any UTRB-v1 row was collected (`a12ede6`).

## 1. What was screened

| Arm | Prompt | Rows |
|---|---|---|
| P0 | original | S4 (reused; drift 0 / 258) |
| P0-Cal | P0 + τ₀ = 0.564 (fit on P0's O2m ∪ V2g, 3,300 items; development joint 67.27 %) | derived |
| Q1, Q2 | S4 model-specific | S4 |
| Q3 | S4 gated, = P0 text | S4 (an independent run of the same prompt) |
| QC | S4 Q-Control (flawed: duplicated protocol sentence; historical) | S4 |
| P3T | S2 P3 transferred (S3) | S4 |
| **GEPA** | **the registered GEPA arm = the seed, byte-identical to P0**. No GEPA candidate passed the V2g-H deployability check (optimization history §3) | **= P0 rows** (alias; no re-run) |
| **GEPA-Cal** | GEPA + its own development threshold. The prompt is identical, so τ_G = τ₀ and GEPA-Cal ≡ P0-Cal | derived |
| **QC2** | clean generic rewrite of P0, 63 tokens (band 69–93 missed; closest clean attempt) | **new** (2,840 items, 1,148 s) |
| **GEPAN** | GEPA-native best (candidate 8, 241 tokens), descriptive | **new** (2,840 items, 1,293 s) |

**Collection conditions:**
- the rows were sealed at collection (`results/pt_runs/e2/sealed/SEALED.json`; sha256 in the analysis);
- 0 skipped rows and 0 missing exact scores;
- 0 foreign requests.

## 2. Arm levels (identical 2,840 items / 568 requests; %, request-clustered 95 % CI for joint)

| Arm | Joint | NO_CALL | Correct tool | Forced | Unnecessary | Missed | Wrong tool | Invalid | Call rate | AUROC (S\*) |
|---|---|---|---|---|---|---|---|---|---|---|
| P0 = GEPA | 62.29 [59.15, 65.32] | 20.68 | 76.82 | 79.71 | 78.64 | 4.89 | 17.58 | 0.70 | 90.32 | 0.6725 |
| P0-Cal = GEPA-Cal | 62.54 [59.40, 65.60] | 22.04 | 76.67 | 79.71 | 77.96 | 5.18 | 18.15 | 0.00 | 90.46 | — |
| Q1 | 62.46 | 25.58 | 75.34 | 78.95 | 72.52 | 6.41 | 17.62 | 0.95 | 87.68 | 0.6857 |
| Q2 | 62.82 | 23.40 | 76.58 | 79.67 | 74.56 | 5.04 | 17.58 | 1.13 | 89.08 | 0.6778 |
| Q3 | 62.32 | 20.68 | 76.86 | 79.76 | 78.64 | 4.89 | 17.53 | 0.70 | 90.32 | 0.6725 |
| QC (S4, flawed) | 61.94 | 21.36 | 76.10 | 79.24 | 77.01 | 5.27 | 17.96 | 0.92 | 89.65 | 0.6653 |
| P3T | 63.20 | 26.12 | 76.15 | 79.57 | 72.79 | 5.89 | 17.29 | 0.77 | 88.10 | 0.6836 |
| **QC2** | 62.01 [58.84, 65.04] | 21.50 | 76.15 | 78.86 | 78.10 | 5.08 | 18.05 | 0.63 | 90.04 | 0.6759 |
| **GEPAN** | 61.87 [58.66, 64.93] | 19.05 | 76.82 | 78.91 | 78.78 | 3.18 | 18.43 | **1.73** | 90.99 | 0.6582 |

## 3. Registered contrasts (paired request-clustered bootstrap, 4,000 resamples; Holm over 6)

| ID | Contrast | Δ joint, pp [95 % CI] | Holm p | NO_CALL | Correct tool | Forced | Missed | Invalid |
|---|---|---|---|---|---|---|---|---|
| **C1 (primary)** | GEPA − P0 | **0.00 [0.00, 0.00]** (identical prompt) | 1.00 | 0 | 0 | 0 | 0 | 0 |
| **C2 (critical)** | GEPA − P0-Cal | **−0.25 [−0.60, +0.11]** | 1.00 | −1.36 | +0.14 | 0.00 | −0.29 | +0.70 |
| C3 | GEPA − Q1 | −0.18 [−1.20, +0.88] | 1.00 | −4.90 | +1.47 | +0.76 | −1.52 | −0.25 |
| C4 | GEPA − Q2 | −0.53 [−1.37, +0.32] | 1.00 | −2.72 | +0.24 | +0.05 | −0.14 | −0.42 |
| **C5 (critical)** | GEPA − QC2 | **+0.28 [−0.42, +0.95]** | 1.00 | −0.82 | +0.67 | +0.86 | −0.19 | +0.07 |
| C6 | GEPA-Cal − P0-Cal | 0.00 [0.00, 0.00] (identical) | 1.00 | 0 | 0 | 0 | 0 | 0 |

**Descriptive (not in Holm):**

| ID | Contrast | Δ joint [95 % CI] | Notes |
|---|---|---|---|
| D1 | GEPA − QC (S4, flawed) | +0.35 [−0.56, +1.23] | — |
| D2 | GEPA − P3T | −0.92 [−1.97, +0.07] | — |
| D3 | QC2 − P0 | −0.28 [−0.95, +0.42] | forced −0.86 [−1.66, −0.05] |
| **D4** | **GEPAN − P0** | **−0.42 [−1.51, +0.67]** | NO_CALL −1.63 [−3.33, 0.00]; missed −1.71 [−2.45, −1.03]; invalid **+1.02 [+0.56, +1.51]**; forced −0.81; 91 fixed / 103 broken |
| D5 | GEPA-Cal − GEPA | +0.25 [−0.11, +0.60] | — |
| D6 | GEPA − Q3 | −0.04 [−0.11, 0.00] | the run-to-run floor between two S4 runs of the same prompt |

## 4. Registered criteria and outcome

| Criterion | Met |
|---|---|
| A1 budget used (5,004 ≥ 4,500; no health stop) | yes |
| A2 search moved (11 non-seed candidates ≥ 3) | yes |
| A3 reflection usable (82.9 % of distinct evaluated proposals ≥ 50 %; 171 / 200 reflections) | yes |
| C1 ≥ +3 pp, CI > 0, Holm < 0.05 | no |
| beats P0-Cal (C2 CI > 0) | no |
| beats the clean control (C5 CI > 0) | no |
| protected metrics within 2 pp | yes (trivially) |
| beats P0 at matched call rate | no (−0.21 [−0.49, +0.04]) |
| C1's CI upper bound < 3 pp | yes |

**Registered outcome: NO-GO.** The reasoning and its qualifications are in `E2_GEPA_research_decision.md`.

**Realized precision:**
- The informative intervals have half-widths of 0.35 pp (C2), 0.69 pp (C5) and 1.09 pp (D4, GEPA-native).
- Every upper bound is ≤ +1.0 pp, far below the 3 pp minimum meaningful effect.

## 5. Subgroups (descriptive; Δ joint vs P0, pp)

| Subgroup | n | P0 | GEPAN | QC2 | P0-Cal |
|---|---:|---:|---:|---:|---:|
| K = 5 | 568 | 74.82 | +0.18 | −1.06 | +0.18 |
| K = 10 | 568 | 65.67 | +0.88 | +0.18 | +1.06 |
| K = 20 | 568 | 61.09 | −2.11 | +0.18 | 0.00 |
| K = 50 | 568 | 54.75 | 0.00 | −0.70 | 0.00 |
| K = 100 | 568 | 55.11 | −1.06 | 0.00 | 0.00 |
| ambiguous | 465 | 64.30 | +0.43 | −0.43 | −0.22 |
| unambiguous | 2,375 | 61.89 | −0.59 | −0.25 | +0.34 |
| high density | 456 | 66.01 | −1.32 | −1.32 | −0.44 |
| NO_CALL track | 735 | 20.68 | −1.63 | +0.82 | +1.36 |
| seen tool | 670 | 76.87 | +0.15 | −1.19 | +0.15 |
| unseen tool | 725 | 82.07 | −0.14 | −0.28 | −0.28 |
| unseen family | 710 | 71.41 | 0.00 | −0.56 | −0.28 |

- **No subgroup benefit:** no subgroup shows a GEPA-native gain of meaningful size. The largest is +0.88 pp at K = 10.
- **The registered GEPA arm:** it is P0, so every subgroup difference is 0.

## 6. Output-protocol check on the screened rows

- **GEPAN's appended sentence:** GEPAN's answers append "*This is the selected tool.*" on **1,057 of 2,840 items (37 %)**.
- **Effect on the greedy parser:** usually none, because it reads the first name. Some appended outputs are unparseable, e.g. "*balance_this is the selected tool.*", and multi-name outputs also appear.
- **Effect on rates:** GEPAN's invalid rate is 1.73 % (P0 0.70 %), and its mean output length is 7.8 tokens (P0 4.7).
- **Cause:** the protocol defect traced to the registered meta-prompt (optimization history §4).
- **QC2:** shows no such behavior (invalid 0.63 %).
