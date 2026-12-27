# S4-A — Qwen2.5-7B failure analysis (D-101)

**Data:** O2m (optimization feedback, 2,026 items / 1,426 requests). V2g is reported as a summary only. UTRB-v1 is not used.

**Source:**
- `results/S4A_failure_analysis.json`, written by `s4_opt.py a` with P0 on the shared 7B, 8 workers.
- Run: 2026-12-27, 10:40–11:08 AM ET; 0 foreign requests, 0 skipped rows.

**1.5B comparison:** historical S2 rows for the 1.5B base (`results/pt_runs/s2/s2P0m.n7sft.R_name.s1_opt.jsonl`).
- These rows have no forced choice and no exact score, so their forced-choice column reads 0.0 and is marked "—".
- They are used only for error categories.

## 1. Summary metrics (P0, O2m)

| Metric (%) | 7B | 1.5B base |
|---|---:|---:|
| joint | **64.46** | 48.52 |
| NO_CALL accuracy | 37.53 | 19.73 |
| correct tool (tool items) | 83.00 | 68.33 |
| forced choice | 87.50 | — |
| unnecessary-call rate | 62.35 | 75.91 |
| missed-call rate | 7.33 | 9.17 |
| wrong tool | 8.92 | 19.33 |
| invalid | 0.49 | 3.65 |
| call rate | 79.86 | 82.87 |

**V2g (7B P0):** joint 70.25, NO_CALL 32.54, correct tool 83.87, forced 87.61, missed 6.30, invalid 0.47, call rate 86.26.

## 2. Error categories (O2m counts)

| Category | 7B | 1.5B base |
|---|---:|---:|
| unnecessary call | **515** (71.5 % of errors) | 627 |
| missed call | 88 | 110 |
| wrong tool, other | 61 | 156 |
| wrong tool, similar | 46 | 76 |
| invalid output | 10 | 74 |
| **total** | **720** | 1,043 |

The 7B's errors are dominated by **over-calling**:
- 62 % of NO_CALL items get a tool call.
- All O2m NO_CALL items are of the `dataset_irrelevant` kind (n = 826).

Tool selection is comparatively good:
- correct tool 83 %;
- forced choice 87.5 %: when made to pick a tool, the 7B picks the right one 4.5 pp more often than its greedy output does.

## 3. Specific failure factors (7B vs 1.5B)

| Factor | 7B | 1.5B |
|---|---|---|
| Tool error at K = 20 vs K = 100 | 14.0 % vs 20.0 % | 21.0 % vs 42.3 % |
| Ambiguous vs unambiguous items (error %) | 45.5 % (n = 66) vs 35.2 % | 45.5 % vs 51.7 % |
| Similar distractor (gold–distractor cos ≥ 0.70, n = 710) vs other (tool error %) | 20.0 % vs 12.7 % | 32.4 % vs 30.6 % |
| Invalid outputs | 10 (9 invented or altered names, 1 extra text) | 74 (44 / 30) |

**Readings:**
- **Candidate overload** still hurts the 7B, but half as much as the 1.5B (+6 pp vs +21 pp from K = 20 to K = 100).
- **Similar distractors** matter for the 7B (+7 pp error) but barely for the 1.5B. The 1.5B errs broadly; the 7B's tool errors concentrate on near-duplicate tools.
- **Ambiguity** is a 7B-specific weak spot relative to its own baseline. The n is small (66).
- **Instruction following** is nearly solved at 7B (0.5 % invalid).

## 4. Error overlap (O2m items)

| | 1.5B right | 1.5B wrong |
|---|---:|---:|
| **7B right** | 887 | 419 |
| **7B wrong** | 96 | 624 |

Most 7B errors (624 / 720) are also 1.5B errors. These are items hard for both models.

## 5. Implication for S4-B / S4-C

This report was written after S4-C, but its numbers are those of S4-A, which fed the optimizer before any candidate existed.

**The 7B-specific problem is abstention:**
- The decision whether to call at all is miscalibrated towards calling.
- Discrimination between tools is the smaller problem.

**Hypothesis:**
- A prompt can raise NO_CALL accuracy.
- The registered risk is that it does so by moving the call threshold, which costs missed calls and correct-tool accuracy, rather than by improving the model's separation of call vs no-call.
- P0-Cal (a calibrated threshold on P0's exact score) and the matched call-rate analysis test exactly this.
