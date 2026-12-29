# ACL5: tool-selection discrimination on external benchmarks (D-108)

**Metric.** Forced-choice accuracy: decoding is constrained to the candidate names, so the call decision is removed. It is computed on tool items with K ≥ 2 (BFCL `multiple` / `live_multiple`, When2Call `tool_call`, MetaTool similar and scenario).

**Data.** Test splits, ckpt_clean subset. Registered values come from `results/ACL5_analysis.json`; exploratory values from `results/ACL5_exploratory.json`.

**Status.** Routing-only (BFCL, MetaTool) or adapted (When2Call); not official scores.

## 1. Registered H1 contrasts: standard SFT (E2) − base (E0)

| Family | BFCL (1,112 items, 420 clusters) | MetaTool similar (792 items) | When2Call `tool_call` (secondary) |
|---|---|---|---|
| Granite | +2.2 [+1.2, +3.3] (supported, below +3) | **+7.3 [+5.2, +9.5] (supported)** | +2.2 (94.9 vs 92.7) |
| Qwen | +2.9 [+1.5, +4.4] (supported, below +3) | −2.0 [−4.5, +0.4] (not supported) | +2.9 (94.1 vs 91.2) |
| Granite, seed 43 (E4 − E0) | +2.0 [+1.0, +3.0] | **+0.5 [−1.6, +2.6]** | +2.2 |
| Qwen, seed 43 | +2.9 [+1.6, +4.3] | −3.4 [−6.1, −0.8] | +2.9 |

**Levels, E0 → E2:**
- BFCL: Granite 94.4 → 96.6, Qwen 92.8 → 95.7;
- MetaTool similar: Granite 67.7 → 75.0 (E4 68.2), Qwen 76.6 → 74.6 (E4 73.2).

**Robustness of T1g_mt** (the only fully supported H1 contrast):
- strict-unseen-tool subset: +7.5 [+5.3, +9.8];
- history-clean subset: +7.3 [+5.2, +9.6];
- tool-cluster bootstrap: +7.3 [+4.4, +10.3];
- **but at seed 43 the gain vanishes** (+0.5). E4 − E2 on MetaTool forced choice is −6.8 [−8.8, −4.8].

The Granite MetaTool gain is therefore a property of one training seed, not of standard SFT as a method.

## 2. Why BFCL gains are small: a ceiling (EXPLORATORY, by K)

| | K = 2 | K = 3 | K = 4 | K = 5–9 |
|---|---|---|---|---|
| Granite E0 → E2, BFCL | 96.3 → 97.4 (+1.1) | 94.2 → 96.3 (+2.0) | 92.4 → 95.1 (+2.7) | 94.0 → 97.0 (+3.0) |
| Qwen E0 → E2, BFCL | 95.9 → 97.0 (+1.1) | 94.8 → 96.0 (+1.2) | 87.0 → 94.6 (**+7.6**) | 92.3 → 95.6 (+3.4) |
| Qwen E0 → E2, When2Call | 96.8 → 95.1 (−1.6) | 92.9 → 96.4 (+3.6) | 83.2 → 91.6 (**+8.4**) | 91.5 → 93.8 (+2.3) |

The base models already pick the right tool 92–97 % of the time on BFCL's short lists. The gain appears where there is headroom, which is consistent with D-107's finding that gains grow with K (there, K = 5 → 100).

The external benchmarks do not reach the large-K regime where D-107's gains were largest. MetaTool (K = 10, similar distractors) is the only external test with real headroom, and there the result is seed-dependent (Granite) or null (Qwen).

## 3. Hard-negative SFT and tool selection

- **E3 − E0 forced choice:**
  - BFCL: +1.4 (Granite), +2.5 (Qwen);
  - When2Call: +1.6 / +3.3;
  - MetaTool: +5.8 / +1.3.
- **E3 − E2 forced choice:** within ±1.5 everywhere except Qwen MetaTool (+3.3 [+1.5, +5.2]).

Hard negatives neither help nor hurt tool selection given a call, much as in D-107 (P6 +2.9 / +1.7). Their external cost is in the call decision ([ACL5_call_decision_analysis.md](ACL5_call_decision_analysis.md)).

## 4. Unfamiliar tools

The strict_unseen_tool subsets exclude any item whose gold shares a name, alias (bge ≥ 0.88), description or name tokens with a D-107 training tool. They give the same picture:
- BFCL: Granite +2.0 [+1.0, +3.1], Qwen +3.0 [+1.6, +4.7];
- MetaTool: Granite +7.5, Qwen −1.9 [−4.4, +0.4].

All external tools are new to the checkpoints except the flagged golds (0.7 % of MetaTool, 7.5 % of When2Call and 8.7 % of BFCL tool items). In D-107, transfer to held-out tools inside the ACL-1 distribution was supported (forced +7.1 / +15.6). **It does not carry over at that size to independently constructed tool inventories.**

## 5. Claim update

**"SFT improves genuine tool discrimination"**, D-107 (in-distribution, two families, both seeds):

| | Status after D-108 |
|---|---|
| In-distribution (ACL-1) | unchanged: supported |
| External, small K (BFCL, When2Call) | small (+2–3 pp, below the minimum meaningful effect; near ceiling) |
| External, K = 10 with similar distractors (MetaTool) | not established: Granite +7.3 at seed 42 only, Qwen null |
