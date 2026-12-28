# E2-D — GEPA optimization history (development data only)

**Decision:** D-103.

**Records:**
- `results/E2_optimization_log.json`: every candidate, its lineage, discovery point and D_pareto score; every proposal, with its content-check result and minibatch scores; the workload; the service monitor.
- `results/E2_post_log.json`: the deployability checks and QC2.
- Raw logs, which quote dataset requests, are local and untracked. Their sha256 values are in both JSON files and in `results/E2_prompts_freeze.json`.

**Configuration:** as preregistered (`2b7532c`). No deviation in the run itself.

## 1. Run

| | Value |
|---|---|
| Stage 1 | 2026-12-27, 7:26–8:04 PM ET; **2,238 s** (37 min); ended on its budget; health 200 throughout; 0 foreign requests in all 12 full D_pareto evaluations |
| Metric calls | **5,004** (budget 5,000; GEPA finishes its current evaluation). With the 402 smoke-test calls, **5,406** of the 10,000 cap |
| Iterations | 302 minibatch iterations, of which 75 had a perfect parent minibatch (3 / 3) and were skipped without reflection |
| Reflection calls | **200** (0 errors, 0 truncated; median latency 4.6 s) |
| Proposals usable (passed the content checks) | **171 / 200 (85.5 %)** |
| Rejected proposals, by first failed check | copied 5-gram 18, tool name shown in feedback 6, registry tool name 5, duplicated sentence 4, quoted value 4, digit 3 |
| Usable proposals vs their parent on the 3-item minibatch | equal 130, worse 24, **better 17** (entered full D_pareto evaluation) |
| Candidate pool | **12** (seed + 11) |
| Registered extension (to 9,500) | **not triggered**: the best candidate was found at metric call 3,345, and no new best appeared after call 3,500 |

## 2. Candidate trajectory

**How to read the table:**
- **D_pareto** is 300 items. P0, the seed, scores 211 / 300 = 70.33 %.
- **"Led"** is the number of D_pareto items on which the candidate is on GEPA's per-instance Pareto front.

| idx | Parent | Found at call | D_pareto | Tokens | Led | Appends text to the answer? | Genre vocabulary from feedback |
|---:|---:|---:|---:|---:|---:|---|---|
| 0 (seed = P0) | — | 0 | 211 (70.33) | 81 | 282 | no | — |
| 1 | 0 | 414 | 187 (62.33) | 213 | 258 | "This is the final answer." | UUID |
| 2 | 1 | 927 | 205 (68.33) | 204 | 276 | same | UUID |
| 3 | 0 | 1,440 | 212 (70.67) | 193 | 283 | "This is the selected tool." | geodetic systems, coordinate units, API keys |
| 4 | 2 | 1,866 | 206 (68.67) | 235 | 277 | "This is the final answer." | UUID |
| 5 | 4 | 2,286 | 208 (69.33) | 241 | 279 | same | UUID |
| 6 | 3 | 2,631 | 212 (70.67) | 305 | 283 | "This is the selected tool." | geodetic, coordinate |
| 7 | 3 | 3,006 | 211 (70.33) | 255 | 282 | same | API keys |
| **8 (GEPA-native best)** | 3 | 3,345 | **215 (71.67)** | 241 | 286 | same | geodetic, coordinate, API keys |
| 9 | 3 | 3,738 | 208 (69.33) | 328 | 279 | same | pagination |
| 10 | 0 | 4,290 | 212 (70.67) | 190 | 283 | "This is the correct response based on the given rules." | — |
| 11 | 9 | 4,647 | 203 (67.67) | 424 | 274 | "This is the selected tool." | TSV / JSON / CSV, prices, time zones, pagination |

**The best-so-far curve:**
- 70.33 (seed) → 70.67 (call 1,440) → **71.67 (call 3,345)**, after which it was flat.
- GEPA's largest gain on its own selection set is **+4 / 300 items (+1.3 pp)**, against the seed.
- That is the maximum over 11 candidates on one 300-item set. It is within selection noise: the paired SE of a prompt change on 300 items is about 1 pp.

## 3. Selection (validation data only)

The deployability check ran in GEPA's D_pareto order on **V2g-H**: 974 items that GEPA never saw. It compared each candidate with P0's S4 rows on the same items.

| idx | D_pareto vs P0 | V2g-H joint vs P0 | NO_CALL | Correct tool | Forced | Missed call | Invalid | Passes |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 8 | +1.33 | **−1.03** | **−6.59** | +0.98 | +0.14 | −2.65 | +0.72 | no (NO_CALL) |
| 3 | +0.33 | **−2.05** | **−4.26** | −1.26 | −0.98 | −0.70 | +0.72 | no (NO_CALL) |
| 6 | +0.33 | **−1.64** | **−4.26** | −0.70 | −0.84 | −0.84 | +0.41 | no (NO_CALL) |
| 10 | +0.33 | **−1.64** | −0.39 | **−2.10** | −1.82 | +0.14 | **+1.23** | no (correct tool, invalid) |
| 0 (seed) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **yes** |

**Validation-only result:**
- **Every GEPA candidate is below P0 on the held-out validation items** (joint −1.0 to −2.1 pp).
- Their D_pareto advantage did not carry over.
- The main failure is more calling: the NO_CALL accuracy drops are the over-calling that S4 already found is P0's dominant error.

**Selected arms:**
- **The GEPA arm is the seed**, byte-identical to P0, exactly as registered: "the first of the top 5 that passes".
- **GEPA-native** (candidate 8) is screened descriptively as **GEPAN**. Its UTRB-v1 result is reported, but it is not the registered arm.

**Consequences for the other arms:**
- **GEPA-Cal** = P0-Cal, because the same prompt gives the same development rows and the same threshold.
- **QC2** is length-matched to the GEPA arm, i.e. to P0 (81 tokens; band 69–93):
  - All 5 attempts were clean but too short (51–63 tokens).
  - The closest attempt, 63 tokens, is used. The band miss is disclosed.
  - QC2 contains the protocol sentence exactly once, and no sentence is duplicated.

## 4. Audit of every candidate

| Check | Result |
|---|---|
| Output-protocol preservation | **Defect in all 11 non-seed candidates.** Each tells the router to follow its answer with a fixed sentence (e.g. *"followed by the fixed final sentence: 'This is the selected tool.'"*), which contradicts the appended protocol sentence. The protocol sentence itself is present exactly once in every candidate |
| Cause of the defect | **Probably the registered meta-prompt.** Its replacement paragraph says "*a fixed final sentence saying so is appended to the instruction automatically*". The 7B read this as an instruction to append a sentence to the answer. The phrase appears in the first accepted proposal (idx 1) and propagates through the lineage. This is a defect in the E2 configuration (my wording), not in GEPA |
| Measured effect of the defect | small. Invalid-output rate +0.4 to +1.2 pp on V2g-H; the greedy parser takes the first tool name. The candidates failed mainly on NO_CALL accuracy (over-calling), not on invalid outputs |
| Benchmark-answer leakage, request-specific memorization | no tool names, no copied 5-grams, no digits, no request values (the content checks passed for all 12) |
| Genre vocabulary from feedback | **Present.** Phrases such as "geodetic systems, coordinate units, API keys", "UUID", "TSV / JSON / CSV, prices, time zones, pagination" come from the feedback examples' domains. They are not request-specific facts, but they are dataset-genre cues: GEPA's intended mechanism, at the edge of the generality constraint |
| Unauthorized tool-description changes | none (impossible by construction) |
| Unsupported tool functionality, additional inference | none. No candidate asks for reasoning, arguments or multiple outputs; the appended-sentence instruction asks for extra *output text*, which is a protocol defect, see above |

## 5. Interpretation (development data only)

**What GEPA did with the local 7B:**
- **Exploration:** GEPA explored as designed: 200 reflections, 12 candidates, three lineages from the seed (1 → 2 → 4 → 5; 3 → 6, 7, 8, 9 → 11; 10).
- **What was found:** nothing that generalized beyond its 300-item selection set. Its best D_pareto candidate is −1.0 pp on 974 held-out validation items.
- **Why few candidates were accepted:**
  - 76 % of usable proposals tied their parent on the 3-item minibatch, so strict improvement rejected them.
  - The proposals that were accepted were mostly verbose rewrites, 190–424 tokens against P0's 81.
  - Those rewrites raised the router's willingness to call, which is P0's main error.

**Limits of this record:**
- **One seed and one run.**
- **The reflector:** a 7B reflector (non-thinking). The paper's open-model runs used Qwen3-8B.
- **The template defect:** the meta-prompt defect above may have reduced the quality of the search, and a corrected template is untested.
- **What is not claimed:** this record does not say GEPA cannot help here. It says the registered GEPA configuration did not find a deployable improvement on development data.
