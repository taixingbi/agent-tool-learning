# S1-D — Unified comparison on identical items (screening)

**Decision:** D-097. This is **screening evidence on UTRB-v1**, the development-era benchmark inspected since D-086. **It is not an independent confirmation**: confirm3 is sealed and was not evaluated.

**Analysis:**
- **Registered:** `paper1-post-training/skills/s1_analyze.py` → `results/S1_analysis.json`.
- **Exploratory:** `s1_posthoc.py` → `results/S1_posthoc.json`, marked as such wherever used.
- **Tables:** `s1_tables.py` → `paper1-post-training/skills/tables/`.

**How the cells were run:**
- All 8 cells ran in **one window**, on the **identical 2,840 items** (568 requests × K = 5, 10, 20, 50, 100).
- Every cell used the same R_name prompt, greedy decoding, joint routing plus forced choice.
- Only the description text of the library's tools differs between cells.
- CIs are 95%, paired and request-clustered: 4,000 bootstrap resamples, seed 93001.

## 1. All metrics (UTRB-v1, 2,840 items)

| Cell | Joint | Forced choice | NO_CALL acc. | Correct tool | Unnecessary call | Missed call | Wrong tool | Invalid | Prompt tokens | Latency p50 / p95 (s) |
|---|---|---|---|---|---|---|---|---|---:|---|
| **E0** Base + L0 original | 50.49 [47.39, 53.56] | 66.22 [62.91, 69.43] | 14.01 | 63.23 | 73.20 | 5.75 | 27.84 | 5.67 | 879 | 1.046 / 1.722 |
| **E1** Base + L1 structured | 50.56 [47.50, 53.56] | 66.32 [63.11, 69.49] | 14.42 | 63.18 | 72.93 | 6.22 | 27.03 | 5.92 | 960 | 1.144 / 1.865 |
| **E2** Base + L2 generic | 50.25 [47.15, 53.38] | 66.32 [63.09, 69.52] | 13.20 | 63.18 | 74.01 | 6.03 | 27.27 | 5.92 | 952 | 1.145 / 1.889 |
| **E3** Base + L3 error-driven | 50.49 [47.46, 53.52] | 65.75 [62.48, 68.96] | 13.74 | 63.33 | 74.97 | 5.51 | 27.79 | 5.42 | 938 | 1.136 / 1.839 |
| **E4** SFT + L0 original | 63.87 [60.42, 67.18] | 82.33 [79.32, 85.11] | 13.06 | 81.62 | 86.80 | 1.90 | 16.06 | 0.35 | 879 | 1.153 / 1.884 |
| **E5** SFT + L1 structured | 64.01 [60.63, 67.36] | 82.33 [79.35, 85.10] | 13.20 | 81.76 | 86.53 | 1.57 | 16.15 | 0.46 | 960 | 1.296 / 2.083 |
| **E6** SFT + L2 generic | 63.91 [60.53, 67.29] | 82.23 [79.27, 85.06] | 13.06 | 81.66 | 86.80 | 1.66 | 16.20 | 0.39 | 952 | 1.268 / 2.077 |
| **E7** SFT + L3 error-driven (transferred) | 63.56 [60.18, 66.90] | 81.95 [78.99, 84.73] | 12.93 | 81.24 | 86.94 | 1.81 | 16.58 | 0.32 | 938 | 1.263 / 1.990 |

**How to read the metrics:**
- **Denominators:**
  - joint and invalid: all 2,840 items;
  - forced choice, correct tool, missed call and wrong tool: the 2,105 tool items;
  - NO_CALL accuracy and unnecessary call: the 735 NO_CALL items.
- **Latency:** per request within this window, from the workstation client at 48 concurrent workers. Comparisons are within this window only.
- Latency rises 8–12% with the longer descriptions; it is not a serving benchmark.

## 2. By K, by partition and by ambiguity (joint, %)

| Cell | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 | Direct (gold modified, 230) | Exposed (modified distractor, 1,371) | Untouched (1,239) | Ambiguous | Unambiguous |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E0 | 64.44 | 54.58 | 50.35 | 45.42 | 37.68 | 57.83 | 44.86 | 55.37 | 47.53 | 51.07 |
| E1 | 64.61 | 56.16 | 51.23 | 45.07 | 35.74 | 71.30 | 42.74 | 55.37 | 47.53 | 51.16 |
| E2 | 63.91 | 55.63 | 50.35 | 45.77 | 35.56 | 68.70 | 42.60 | 55.29 | 47.53 | 50.78 |
| E3 | 64.61 | 55.46 | 51.58 | 44.54 | 36.27 | 69.13 | 43.03 | 55.29 | 47.96 | 50.99 |
| E4 | 73.59 | 67.43 | 63.91 | 57.75 | 56.69 | 80.00 | 59.88 | 65.29 | 68.39 | 62.99 |
| E5 | 74.12 | 67.61 | 63.73 | 58.27 | 56.34 | 82.17 | 59.52 | 65.62 | 68.82 | 63.07 |
| E6 | 74.12 | 67.08 | 64.08 | 57.57 | 56.69 | 80.43 | 59.59 | 65.62 | 67.74 | 63.16 |
| E7 | 73.59 | 66.90 | 64.08 | 57.92 | 55.28 | 80.43 | 59.45 | 64.97 | 67.74 | 62.74 |

**Partition definitions** (by the L3 modified set; L1 / L2 modify a superset of 194 / 197 tools):
- **Direct:** the gold tool's description was rewritten.
- **Exposed:** a rewritten tool is among the distractors, and the gold is unchanged.
- **Untouched:** no candidate changed, so the prompt is byte-identical to L0.

## 3. Registered contrasts (difference, a − b, in pp)

| Contrast | Joint (pp) | Holm p | NO_CALL acc. | Correct tool | Forced choice | Call rate, tool items | Call rate, NO_CALL items | Direct | Exposed | Untouched |
|---|---|---:|---|---|---|---:|---:|---|---|---|
| C1_struct_vs_orig_base | +0.07 [-0.74, +0.88] | 1.000 | +0.41 [-0.25, +1.13] | -0.05 [-1.14, +1.07] | +0.10 [-0.90, +1.14] | -0.86 | -0.27 | +13.48 [+8.33, +19.11] | -2.12 [-3.41, -0.82] | +0.00 [-0.32, +0.33] |
| C2_generic_vs_orig_base | -0.25 [-1.13, +0.70] | 1.000 | -0.82 [-1.76, +0.00] | -0.05 [-1.19, +1.16] | +0.10 [-1.02, +1.25] | -0.62 | +0.82 | +10.87 [+4.74, +17.37] | -2.26 [-3.57, -0.92] | -0.08 [-0.69, +0.56] |
| C3_error_vs_generic_base | +0.25 [-0.49, +0.99] | 1.000 | +0.54 [-0.55, +1.79] | +0.14 [-0.75, +1.05] | -0.57 [-1.42, +0.28] | +0.67 | +0.95 | +0.43 [-3.75, +4.62] | +0.44 [-0.73, +1.60] | +0.00 [-0.66, +0.65] |
| C4_PRIMARY_error_vs_orig_base | +0.00 [-0.81, +0.81] | 1.000 | -0.27 [-1.25, +0.76] | +0.10 [-0.94, +1.17] | -0.48 [-1.40, +0.43] | +0.05 | +1.77 | +11.30 [+5.60, +17.69] | -1.82 [-2.98, -0.67] | -0.08 [-0.62, +0.47] |
| C5_error_vs_orig_sft | -0.32 [-0.85, +0.25] | 1.000 | -0.14 [-0.73, +0.43] | -0.38 [-1.06, +0.37] | -0.38 [-1.04, +0.32] | +0.14 | +0.14 | +0.43 [-3.28, +4.09] | -0.44 [-1.36, +0.48] | -0.32 [-0.67, -0.08] |
| C6_base_opt_vs_sft_orig | -13.38 [-15.46, -11.27] | 0.000 | +0.68 [-2.31, +3.80] | -18.29 [-20.79, -15.86] | -16.58 [-19.05, -14.15] | -6.56 | -11.84 | -10.87 [-20.00, -1.82] | -16.85 [-19.71, -14.10] | -10.01 [-12.81, -7.27] |

**Holm p** is computed over the six registered contrasts. C4 is the primary contrast.

**Contrasts by K:**

| Contrast | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 |
|---|---:|---:|---:|---:|---:|
| C1_struct_vs_orig_base | +0.18 | +1.58 | +0.88 | -0.35 | -1.94 |
| C2_generic_vs_orig_base | -0.53 | +1.06 | +0.00 | +0.35 | -2.11 |
| C3_error_vs_generic_base | +0.70 | -0.18 | +1.23 | -1.23 | +0.70 |
| C4_PRIMARY_error_vs_orig_base | +0.18 | +0.88 | +1.23 | -0.88 | -1.41 |
| C5_error_vs_orig_sft | +0.00 | -0.53 | +0.18 | +0.18 | -1.41 |
| C6_base_opt_vs_sft_orig | -8.98 | -11.97 | -12.32 | -13.20 | -20.42 |

## 4. Secondary: held-out validation requests V (544 requests, 2,416 items; joint only)

V comes from the same train request region as the optimization set O, but no V request was shown to the optimizer. Most V golds are frequent, well-described tools, and many of them were selected.

| Cell | V joint |
|---|---|
| E0 Base + L0 original | 75.04 [72.41, 77.54] |
| E1 Base + L1 structured | 72.39 [69.59, 75.12] |
| E2 Base + L2 generic | 73.10 [70.38, 75.79] |
| E3 Base + L3 error-driven | 73.55 [71.00, 76.13] |
| E4 SFT + L0 original | 89.90 [87.73, 91.95] |
| E5 SFT + L1 structured | 89.86 [87.65, 91.89] |
| E6 SFT + L2 generic | 89.53 [87.27, 91.57] |
| E7 SFT + L3 error-driven (transferred) | 89.98 [87.88, 91.97] |

| Contrast (V) | Joint (pp) | Direct | Exposed | Untouched |
|---|---|---|---|---|
| C1_struct_vs_orig_base | -2.65 [-3.99, -1.32] | +4.85 [+0.00, +9.82] (n=330) | -4.52 [-6.05, -3.02] (n=1768) | +0.00 [+0.00, +0.00] (n=318) |
| C2_generic_vs_orig_base | -1.95 [-3.25, -0.59] | +6.06 [+0.78, +11.38] (n=330) | -3.88 [-5.32, -2.44] (n=1778) | +0.65 [+0.00, +1.69] (n=308) |
| C3_error_vs_generic_base | +0.46 [-0.66, +1.59] | — | — | — |
| C4_PRIMARY_error_vs_orig_base | -1.49 [-2.76, -0.24] | +7.19 [+2.40, +12.33] (n=320) | -3.44 [-4.87, -1.96] (n=1715) | +0.00 [+0.00, +0.00] (n=381) |
| C5_error_vs_orig_sft | +0.08 [-0.63, +0.82] | +3.44 [+0.00, +7.22] (n=320) | -0.47 [-1.21, +0.24] (n=1715) | -0.26 [-0.84, +0.00] (n=381) |
| C6_base_opt_vs_sft_orig | -16.35 [-18.58, -14.14] | — | — | — |

The V partition columns are **exploratory** (`S1_posthoc.json`); the V joint contrasts are registered.

## 5. Compatibility of the L0 cells with the stored D-094 rows

| Model | Joint accuracy, stored (D-094) | Joint accuracy, re-run (this window) | Same prediction | Same outcome | Same forced choice |
|---|---:|---:|---:|---:|---:|
| Base | 50.35 | 50.49 | 97.78% | 98.38% | 98.38% |
| SFT | 63.84 | 63.87 | 99.05% | 99.40% | 99.19% |

**The base model falls below the registered 99% agreement threshold.** As registered, the stored rows are reported alongside and not substituted; the same-window re-run is the L0 cell for every contrast.

**Source of the disagreement:**
- It is serving nondeterminism: batched bf16 inference in vLLM.
- Even within this window, **1.53% (base) and 0.65% (SFT) of items with byte-identical prompts** (the untouched partition, L0 vs L3) changed prediction (exploratory).
- This noise floor is inside every paired CI above.

## 6. Summary of the screening result

**Primary.** Base + L3 vs base + L0 (C4) is **+0.00 pp [−0.81, +0.81]**.
- The registered minimum meaningful effect was +3 pp, so it is excluded.
- Power was adequate: the CI half-width is 0.81 pp, against a pre-registered MDE of 1.4–1.8 pp.

**Controls.** No library changed aggregate joint accuracy for either model; every |Δ| ≤ 0.35 pp, and every CI includes 0:
- structured (C1);
- generic (C2);
- error-driven vs generic (C3, +0.25 [−0.49, +0.99]);
- transferred to SFT (C5, −0.32 [−0.85, +0.25]).

**Mechanism (base model; see [S1E](S1E_skill_interference_analysis.md)):**
- **Rewriting any description makes that tool more likely to be chosen.**
- It gains on its own items: +11 to +13 pp on direct items, for **every** library, including the two without error feedback.
- It loses on items where it is a distractor: −1.8 to −2.3 pp on exposed items.
- The two cancel on UTRB-v1.
- On V, where exposed items dominate, the net effect is negative: −1.5 to −2.7 pp.

**SFT checkpoint.** It is nearly insensitive to the descriptions; every partition changes by less than 1 pp.
