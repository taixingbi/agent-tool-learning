# S2 — Instruction interference: plan for causal and observational measurement

**Decision:** D-098 (design only).

**Question.** Improving one routing rule may degrade another decision. The pilot separates the two kinds of evidence:
- **causal effects**, from controlled ablations in which one module changes and everything else is identical;
- **observational associations**, from transitions between arms that differ in several ways.

**What S1 showed.** An edit's direct gain can be cancelled by collateral losses: on base, the direct items gained +11 pp, the exposed items lost −2 pp, and the net was 0. Interference must therefore be measured, not assumed away.

## 1. Expected trade-offs (hypotheses to test, not assumptions)

| Rule | Plausible collateral effect | Metric that exposes it |
|---|---|---|
| M1 call necessity / M5 rejection ("call only if a tool clearly fits") | fewer unnecessary calls, **more missed calls**; lower correct-tool recall | NO_CALL accuracy vs missed-call rate; correct-tool accuracy on tool items |
| M4 near-duplicate discrimination | better wrong-tool rate on dense items, but over-thinking on easy items or a bias toward "more specific" names | wrong-tool rate by density tercile; K = 5 vs K = 100 |
| M6 final validation ("check the tool can do the whole request") | more NO_CALL on partially specified requests | missed calls on tool items, by request length |
| Longer instructions in general | more invalid outputs or format drift in a 1.5B model, and lost attention to the tool list at K = 100 (instruction density, IFScale 2507.11538; MePO 2505.09930 warns that heavy prompts overwhelm small models) | invalid-output rate; accuracy by K; P2 (length-matched generic) vs P0 |
| Reasoning-style wording ("think about…") in a single 32-token call | the model starts writing reasoning, so the parse fails | invalid outputs; first-token distribution |
| Any system-prompt change on **SFT** (trained only on P0's system prompt) | a distribution shift that lowers SFT accuracy regardless of content | SFT: P2 − P0 (pure-change control) vs P4 − P0 |
| Module order or format | a presentation effect at identical content (FormatSpread 2310.11324) | P4 vs P4-flat vs P4-perm |

## 2. Causal designs (registered)

| Design | Cells | What it identifies |
|---|---|---|
| **Leave-one-module-out (LOMO)** on the final P4 | P4 minus M_i, i = 1…6, base, UTRB-v1 joint. The module text is replaced by nothing, and the band rule is waived for ablations, so length differs by that module's length | the marginal causal effect of module i **given the others**: Δ_i = P4 − P4\M_i, per metric |
| **Length-matched LOMO** (if W2 time allows) | M_i replaced by a length-matched neutral text (from P2) | separates module content from module length |
| **Add-one** (on V2 only, within the W1 loop) | each accepted edit is evaluated against its parent | the causal effect of each **accepted edit**, at the time it was accepted (logged per version, on V2) |
| **Pairwise interaction** for the two modules with the largest \|Δ_i\| | P4, P4\M_a, P4\M_b, P4\M_a\M_b (2 × 2), base, UTRB-v1 | interaction I_ab = Δ_ab − Δ_a − Δ_b, i.e. whether two rules conflict (I < 0) or complement (I > 0) |
| **Organization** | P4 vs P4-flat vs P4-perm | presentation, with content fixed |
| **Pure-change control** | P2 − P0 for each model | the effect of *any* prompt change (incl. the SFT distribution shift) |

**Rules:**
- Causal statements are made **only** from these within-arm ablations, which change one factor at a time.
- Statements from comparing P3 / P3i / P5 with P4 are **observational**: those prompts differ in many ways at once.
- The two are reported in separate tables.

## 3. Per-item interference accounting (for every contrast)

For each pair (P_x, P0) and each ablation:

| Quantity | Definition |
|---|---|
| Fixed / broken items | P0-wrong → P_x-correct / P0-correct → P_x-wrong (**negative-flip rate** = broken ÷ P0-correct) |
| By error type | fixed and broken counts within unnecessary call, missed call, wrong tool (near-duplicate / other) and invalid |
| By slice | K; NO_CALL vs tool items; flag_ambiguous; high density |
| Call-decision shift | Δ call rate on tool items and on NO_CALL items; Δ P(call) AUROC; matched-call-rate comparison ([pilot design §6](S2_pilot_design.md)) |
| Confusion change | before / after tool-confusion pairs (gold → chosen), top 15 |
| Noise floor | the share of items changing between two runs of the **same** prompt in the same window. The P0 re-run is compared with the S1 L0 rows on UTRB-v1 (identical P0 prompt), and the 0.65–1.5% S1 floor is reused as the reference |

**Reporting threshold.** A transition count is interpreted only if it exceeds the noise floor by a bootstrap margin: the request-clustered CI of (broken − expected broken from the floor) must exclude 0.

## 4. Regression prevention inside the optimization loop (P3i, P4)

- The accept gate already enforces **no V2 regression > 1.0 pp** in NO_CALL accuracy, correct tool and forced choice, and invalid ≤ +0.5 pp.
- **Every candidate is logged with its V2 fixed / broken counts**, including rejected ones, so the loop's own interference is observable.
- **Held-out check.** V2 was used for selection, so gate decisions can overfit it; validation gains have reversed on held-out data in the GEPA / SkillOpt replication, 2610.26020. Each accepted version's UTRB-v1 effect is therefore reported **only after the loop has finished**. UTRB-v1 is never used to accept or reject.

## 5. Cost

| Item | Cost |
|---|---|
| LOMO | 6 cells × ≈ 2 min (joint only), in W2, time-guarded |
| 2 × 2 interaction | 3 more cells ≈ 6 min. Optional: runs only if W2 has time after the registered cells; otherwise it moves to a later approved window |
| Add-one | inside the W1 loop at no extra cost (V2 evaluations already happen) |
| GPU / API | no extra API cost |

**Dropping order** if W2 runs short (registered): 2 × 2 interaction, then length-matched LOMO, then LOMO.
