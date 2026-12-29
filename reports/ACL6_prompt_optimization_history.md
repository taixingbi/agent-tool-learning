# ACL Tier 3 (ACL-6): prompt optimization history (corrected GEPA)

**Decision:** D-109. **Date:** 2026-12-29 (ET).

**Records:**
- `results/ACL6_gepa_runs.json` (cost and budget records; no third-party text);
- `paper1-post-training/acl/prompts/acl6/` (every candidate, `*_index.json`, `*_selection.json`, the frozen final prompts);
- `results/ACL6_prompt_freeze.json` (committed in `ab8fb6f` before any holdout row existed).

**Raw logs:** ledgers, reflections and metric rows are kept under `results/pt_runs/acl6/` (gitignored; they contain request text).

## 1. Configuration actually run

**Software and settings:**
- **GEPA:** official `gepa` 0.1.4, `gepa.optimize`, one component.
- **Search:** Pareto selection, minibatch 6, strict-improvement acceptance, no merge.
- **Score:** 0.9 · correct + 0.1 · P(correct call decision).
- **Data:** feedback = `opt` (360 items), D_pareto = `pareto` (107 items).
- **Reflector:** Qwen2.5-7B-Instruct, FP8 weight-only (Marlin), 8,192-token context, served by this project inside window `acl6_w1`.
- **Targets:** Qwen2.5-1.5B-Instruct (`t3_q`) and Granite 3.1 2B Instruct (`t3_g`), served beside the reflector. Amendment A1 set the memory shares to 0.45 / 0.36.

**Smoke gates (development only):**

| Family | Proposals | Format violations | "This is the selected tool" | Other violations | Result |
|---|---:|---:|---:|---|---|
| Granite | 7 | **0** | **0** | 2: a copied 5-gram; an empty instruction | pass |
| Qwen | 5 | **0** | **0** | 1: a copied 5-gram | pass |

**The E2 extra-output failure is absent** from every smoke and main proposal: 0 format violations in all four main runs.

## 2. Budget and cost per run (registered: 3,000 metric calls or 40 min)

| Run | Wall (s) | Metric calls | Target requests | Target prompt / completion tokens | Reflections (empty) | Reflection prompt / completion tokens | Proposed | Accepted | Validator rejections |
|---|---:|---:|---:|---|---|---|---:|---:|---:|
| Granite s0 | 343 | 3,052 | 2,884 | 1.32 M / 16.5 k | 76 (25) | 81.4 k / 9.2 k | 34 | 19 | 4 |
| Granite s1 | 359 | 3,052 | 2,854 | 1.42 M / 16.1 k | 76 (30) | 82.0 k / 10.4 k | 37 | 19 | 4 |
| Qwen s0 | 226 | 3,028 | 2,806 | 1.20 M / 12.9 k | 74 (34) | 81.5 k / 8.1 k | 31 | 19 | 4 |
| Qwen s1 | 260 | 3,111 | 2,901 | 1.41 M / 13.4 k | 72 (33) | 82.7 k / 10.5 k | 36 | 20 | 3 |

- **What stopped the runs.** All four ended on the **metric-call budget**, after 4–6 minutes. Calls to the small targets were cheap, so the 40-minute cap never bound. The budget was not increased.
- **Validator rejections:**
  - an empty instruction (25-token system message), when the reflector returned an empty code fence;
  - a 5-gram copied from a request or description, e.g. "to determine if it can";
  - one over-long proposal (469 tokens, Qwen s1).

**Reflector limitation (observed, not fixable within the protocol).**
- **33–46 % of reflections** (25–34 per run) returned only an empty code fence ("```", 2 tokens, `finish_reason` stop).
- GEPA then proposed an empty instruction, which the band rejected.
- So about 40–45 usable proposals were made per run, not 72–76.
- **Cause:** the 7B (FP8) answering GEPA's "write the new instruction within ``` blocks" instruction with an empty block. It was not a context or timeout error: there were 0 reflection errors.
- **Effect:** it lowers the effective search breadth. It is recorded as a limitation of the local reflector.

## 3. Trajectories (D_pareto aggregate score, the graded score; seed = P0)

| Run | Seed | Best (index) | Accepted candidate lengths (tokens) |
|---|---:|---:|---|
| Granite s0 | 0.841 | **0.877** (c03) | 164–221 |
| Granite s1 | 0.841 | **0.868** (c17) | 135–341 |
| Qwen s0 | 0.792 | **0.838** (c19) | 157–289 |
| Qwen s1 | 0.792 | **0.838** (c04) | 153–383 |

GEPA improved its own Pareto score by 3–5 points in every run.

## 4. Development selection (`sel`, 220 requests / 440 items; registered rule)

**Granite** (40 validator-clean candidates + 2 existing prompts evaluated):
- **P0:** joint **78.2 %** (CALL 79.3, NO_CALL 76.3, invalid 2.0).
- **Best eligible GEPA candidate:** 77.5 % (s0 c02; s1 best 76.8 %).
- **Selection outcome:** for **both seeds, no candidate beat P0**, so the deployable choice is **P0**, recorded as "no improvement".
- **GEPA-native:**
  - s0 c03: 75.0 % (NO_CALL 68.8, invalid 3.0);
  - s1 c17: 74.8 % (CALL 81.8, NO_CALL 62.5, invalid 2.7).
  - Both shifted towards calling and lost on `sel`, despite the best Pareto scores.
- **Existing prompts:** PNC 78.2 % (ties P0; chosen as P1 by the max rule), S2-P3 74.5 %.

**Qwen:**
- **P0:** joint **69.3 %** (CALL 77.1, NO_CALL 55.6, invalid 1.1).
- **Seed 0 selected s0 c11: 70.5 %** (CALL 73.9, NO_CALL 64.4, invalid 1.8). That is +1.1 pp on `sel`, achieved by **moving towards NO_CALL**: −3.2 pp CALL, +8.8 pp NO_CALL.
- **Seed 1:** no improvement (best eligible 68.6 %), so P3 = P0.
- **GEPA-native:** s0 c19 69.1 %, s1 c04 67.5 %.
- **Existing prompts:** S2-P3 69.3 % (P1), PNC 69.3 %.

**Pattern across families and seeds:**
- **Pareto gains did not carry over to `sel`.** The best Pareto candidates were never the best `sel` candidates.
- **The only selected improvement is small and works through the criterion.** It is +1.1 pp in one of four runs, and it comes from a criterion shift, not visibly from discrimination.
- **Other routing lessons repeat:** this mirrors the E2 lesson that Pareto-set gains are mostly selection noise and propensity.

## 5. Manual audit of the frozen prompts

**Qwen P2** (`q_P2.txt`, 8 numbered rules + P0's protocol sentence):
- no tool names, examples, digits or copied phrases;
- **no output beyond one identifier or NO_CALL**;
- leans strongly towards NO_CALL: "multiple tasks … answer NO_CALL", "ambiguous or incomplete … NO_CALL";
- rule 4 is awkwardly worded but not contradictory.

**GEPA-native prompts:**
- **Granite s1 c17 contains contradictory rules.** Rule 6 says "ambiguous … respond with NO_CALL", while rule 10 says to select a tool if its description "matches it, even partially".
- **The validator does not detect contradictions.** It is a descriptive arm, not deployable.

**Leakage:** no frozen prompt contains a tool name, request phrase or example. That is checked automatically and by reading.

## 6. Frozen final prompts (`ACL6_prompt_freeze.json`)

| Arm | Granite | Qwen |
|---|---|---|
| P1 | PNC (P0 + the hand-written NO_CALL rule) | S2-P3 |
| P2 (R3) | **P0**: no improvement | **s0 c11** |
| P3 (R3b) | **P0**: no improvement | **P0**: no improvement |
| PN0 / PN1 (descriptive) | s0 c03 / s1 c17 | s0 c19 / s1 c04 |

**Cross-family coverage is therefore incomplete in its effect:** only one of four registered optimizations (Qwen seed 0) yields a prompt that differs from P0. Optimizer robustness cannot be claimed from it.
