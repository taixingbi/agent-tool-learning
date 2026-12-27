# S4-C — Prompt optimization history (D-101)

**Source:** `results/S4_optimization_log.json` (sha256 `5532ea5f…`, hashed in `results/S4_prompts_freeze.json`).
- The log holds every optimizer reply, check result, V2g metric set, delta, fixed/broken count and decision.
- Prompts are in `paper1-post-training/skills/prompts/s4/`.

**Run:**
- 2026-12-27, 11:08 AM – 1:41 PM ET, 9,167 s; within the 210-min cap.
- Optimizer: the shared Qwen2.5-7B itself, via `/v1/chat/completions`, temperature 0.7.
- 12 optimizer calls, 11,116 prompt tokens and 358 completion tokens; every call passed checks on its first attempt.
- 15 evaluations; 0 foreign requests and 0 skipped rows in each.

**Data:**
- Feedback came only from O2m errors.
- Gate decisions used only V2g.
- UTRB-v1 and confirm3 were not read.

**Prompts, frozen 1:41 PM ET** (commit `2dd51a2`, pushed before screening):

| Arm | Tokens | sha256 | Origin |
|---|---:|---|---|
| P0 | 81 | `54d6a648…` | S1 default |
| P3-Transfer | 308 | `9042d64a…` | S2 P3, unchanged |
| Q1 | 94 | `9b6622fb…` | one-shot rewrite from the O2m error report |
| Q2 | 70 | `23d81185…` | one-shot concise skill from category counts |
| **Q3** | **81** | **`54d6a648…` (= P0)** | gated loop; no candidate accepted |
| Q-Control | 85 | `6c0714dd…` | generic rewrite of P0, length band 69–93 |

## 1. One-shot arms

**Q1:**
> Always choose the most precise matching tool. If multiple tools seem suitable, select the one with the closest match. Prioritize exact matches over similar-sounding tools. Only choose NO_CALL if no tool fits the request at all. Avoid tools with broader or narrower scopes than required. Ensure the selected tool's functionality aligns with the request's intent. *(+ protocol sentence)*

**Q2:**
> Always choose the most precise fitting tool. If no tool fits, answer NO_CALL. Avoid choosing similar but differently scoped tools. Refrain from selecting unrelated tools. Ensure the answer is exactly one listed tool name or NO_CALL. *(+ protocol sentence)*

**Optimizer behaviour:**
- Both prompts spend most of their words on tool precision, although 72 % of the errors it was shown were unnecessary calls.
- Q1 even says "Only choose NO_CALL if no tool fits the request at all", which pushes towards calling.
- **The 7B as optimizer did not translate its own error profile into an abstention rule.**

**Q-Control:**
> Based on the user request and available tools, select and provide the exact name of an appropriate tool if one exists. If no suitable tool is available, respond with NO_CALL. *(protocol sentence, twice)*

- **Generation flaw:** the optimizer's reply already ended with the protocol sentence, and the registered builder appended it again.
- The registered checks do not test for repetition, so the prompt passed. It was frozen as generated, not edited after the fact.
- Its V2g and UTRB results include this duplication.

## 2. Q3 gated loop (3 rounds × 3 candidates)

**Procedure:**
- Each round targets the top-3 O2m error categories of the current version: unnecessary call, missed call, wrong tool (other).
- Each candidate adds one 5–50-token rule before the protocol sentence.
- Δ is the paired V2g difference versus the current version, in pp.
- Gate: joint ≥ +0.5; NO_CALL, correct tool and forced choice ≥ −1.0; missed ≤ +1.0; invalid ≤ +0.5.

| Candidate | Rule | Δ joint | Δ NO_CALL | Δ correct | Δ forced | Δ missed | Δ invalid | fixed / broken | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| r1.c1 (unnecessary) | "Only select a tool if it clearly matches the user request." | +0.31 | +5.62 | −1.60 | −0.75 | +2.46 | −0.08 | 22 / 18 | fail |
| r1.c2 (missed) | "Consider all tools that could partially match the request before choosing NO_CALL." | −0.55 | +0.30 | −0.86 | −0.64 | +0.21 | +0.16 | 13 / 20 | fail |
| r1.c3 (wrong tool) | "Ensure the chosen tool matches the user's intent and request details." | +0.16 | +2.96 | −0.86 | −0.86 | +1.28 | +0.08 | 14 / 12 | fail |
| r2.c1 | "Ensure all listed tools match the request topic and scope." | +0.24 | +4.73 | −1.39 | −0.43 | +2.35 | 0.00 | 21 / 18 | fail |
| r2.c2 | "Consider all provided tools even if a specific answer seems obvious." | 0.00 | −1.18 | +0.43 | 0.00 | −0.64 | +0.16 | 7 / 7 | fail |
| r2.c3 | "Ensure the selected tool matches the user's intent and request details." | +0.24 | +3.26 | −0.86 | −0.75 | +1.39 | +0.08 | 16 / 13 | fail |
| r3.c1 | "Ensure all selected tools directly match the user request." | **+0.63** | +7.69 | −1.92 | −0.11 | +3.63 | −0.16 | 32 / 24 | fail (correct, missed) |
| r3.c2 | "Consider tools that could partially match the request if no exact match is found." | −0.39 | −0.59 | −0.32 | −0.32 | +0.11 | 0.00 | 15 / 20 | fail |
| r3.c3 | "Ensure the chosen tool matches the user's intent and request type." | +0.08 | +1.78 | −0.54 | −0.75 | +0.54 | −0.08 | 12 / 11 | fail |

**Outcome:** no candidate was accepted in any round, so as preregistered (§5 step 5), **Q3 = P0**.
- Rounds 2 and 3 started from the same version and the same targets as round 1.
- Only the generation seed differed, so they are re-draws rather than refinements.

**What the loop shows:**
1. **Every rule aimed at over-calling worked as a threshold shift** (r1.c1, r2.c1, r3.c1):
   - NO_CALL accuracy rose 4.7–7.7 pp;
   - missed calls rose 2.4–3.6 pp and correct tool fell 1.4–1.9 pp.
   - The net joint gain was ≤ 0.63 pp, inside V2g noise (paired SE ≈ 0.7 pp).
   - Forced choice barely moved (−0.1 to −0.75), so tool discrimination was not improved: the rules changed *whether* the model calls, not *which* tool it picks.
2. **Rules aimed at missed calls or wrong tools** were neutral or harmful (Δ joint −0.55 to +0.24).
3. **No single rule improved both sides** of the call / no-call trade-off. Whether a prompt can do better than P0's own exact score with a recalibrated threshold is tested on UTRB-v1 by C2 (Q3 − P0-Cal) and the matched call-rate analysis.

## 3. V2g validation of the arms (descriptive; not a gate for one-shot arms)

| Arm (V2g) | joint | NO_CALL | correct | forced | missed | invalid | call rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| P0 (= Q3) | 70.25 | 32.54 | 83.87 | 87.61 | 6.30 | 0.47 | 86.26 |
| Q1 | 70.72 | 36.98 | 82.91 | 87.71 | 7.80 | 1.02 | 83.44 |
| Q2 | 70.64 | 34.02 | 83.87 | 88.36 | 6.52 | 0.63 | 85.56 |
| Q-Control | 70.17 | 31.66 | 84.08 | 88.25 | 6.62 | 0.71 | 86.03 |
| P3-Transfer | 70.80 | 37.57 | 82.80 | 87.93 | 8.87 | 0.71 | 82.81 |

**Readings:**
- All arms are within ±0.6 pp joint of P0 on V2g.
- The arms with higher NO_CALL accuracy (Q1, P3-Transfer) also have lower call rates and more missed calls: the same trade-off as the Q3 candidates.

**GEPA:** not run. Its search needs far more rollouts than the 9-candidate budget; the reason is documented in the preregistration §4.
