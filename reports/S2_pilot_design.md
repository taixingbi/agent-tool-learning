# S2 — Minimum viable pilot: agent-side routing prompt and skill optimization

**Decision:** D-098. **Design only; nothing in this document has been run.** The pilot needs explicit approval:
- GPU windows on gpu-node-1;
- Bedrock spend;
- optional use of the shared 7B service.

Related documents:
- [Routing-skill definition](S2_routing_skill_definition.md).
- [Interference plan](S2_instruction_interference_plan.md).
- [Literature](S2_agent_prompt_literature_review.md) and [gaps](S2_research_gap_analysis.md).

## 1. Question and framing

**Question:** with third-party tools and model weights frozen, can the **agent-owned routing instructions** close part of the post-training gap, add to post-training, and fix the **call decision** (NO_CALL)? Does any gain reflect better decisions, or only a shifted call propensity?

**Framing:** an empirical study. No new optimizer is claimed; established ones are used as references.

**What earlier evidence predicts** (Paper 1 and the S1 NO-GO):
- **Small instruction-side effects are plausible.** In P1-E on base, an explicit NO_CALL instruction raised greedy NO_CALL accuracy by 9.2 pp (native format, Baseline confirm). It also raised P(call) AUROC from 0.858 to 0.893.
- **Most of the NO_CALL gap is the decision point**, which thresholds move. A prompt may act mainly as a threshold, and the design must detect that (§6).
- **The prior does not favour prompts over SFT:** SFT on UTRB-v1 is +13.4 pp over base.

## 2. Data (all CPU-built before any optimization; confirm3 stays sealed)

| Set | Contents | Use |
|---|---|---|
| **O2** (optimization) | the S1 O tool requests (1,122; K = 5–100). The S1 O NO_CALL requests are **replaced by their hard-candidate versions** from `n2/train_hn.jsonl` (same requests; candidates from the hard-negative builder used for UTRB-v1). Further `train_hn` dataset-irrelevance NO_CALL requests are added by the same pid-hash 70/30 rule, for about 820 NO_CALL requests in all | error mining only |
| **V2** (validation) | the S1 V tool requests (468) + hard-candidate NO_CALL (about 355 requests) | accept / reject, stopping, the matched-call-rate fit |
| **UTRB-v1** (2,840 items) | unchanged | final screening only; **no UTRB-v1 error is ever shown to an optimizer** |
| **confirm3** | sealed | not used |
| **confirm2** | historical | not used |

**Why the NO_CALL rows are replaced:**
- S1's O / V NO_CALL rows came from the N2 **control** split, whose candidates are random tools. Base answered 187 of 224 of them correctly, against 14% on UTRB-v1's hard NO_CALL items.
- Error mining on them would never see the real NO_CALL failure.
- **Only dataset-irrelevance NO_CALL rows are used**: xLAM-irrelevance, When2Call train, Glaive. No constructed gold-removed rows, because D-095 showed the construction changes conclusions.
- These rows were training data of the archived-in-Paper-1 `sft_hn` checkpoint only. Neither pilot model trained on them.

**Builder** (P0 of the pilot, CPU): `s2a_build.py`, to be written after approval:
- same independence audit as S1-A, plus pid / text / semantic disjointness from UTRB-v1 and confirm3;
- catalogue hashes recorded;
- deterministic (`PYTHONHASHSEED=0`).

## 3. Arms (system message only; identical original tool descriptions)

| Arm | Agent-side prompt | Feedback | Optimizer budget |
|---|---|---|---|
| **P0** | original R_name system prompt (81 tokens) | — | — |
| **PNC** | P0 + the project's existing hand-written NO_CALL rule (`conditions.NC_RULE`, P1-E): a fixed, non-optimized abstention prompt. Hand rules have beaten APO on unnecessary calls (2509.00482), and When2Tool (2605.09252) found that such prompts mainly shift call counts | — | 0 |
| **P1** | structured routing instructions (modules M1–M6, written once from the task definition only) | none | 1 call |
| **P2** (+ P2b, P2c) | generic, length-matched rewrites of P0 ("clearer and more complete"), no task-error information. Three independent rewrites give a **noise band** for meaning-preserving prompt changes (FormatSpread 2310.11324; multi-prompt evaluation 2401.00595); P2 is the registered control, P2b / P2c are base-only | none | 3 calls |
| **P3** | **single** error-driven rewrite of the whole prompt from categorized O2 errors of the target model | one pass | 1 categorization + 1 rewrite |
| **P3i** | **iterative** error-driven rewrite: the §4 loop on the whole prompt | yes | ≤ 3 rounds × 3 candidates |
| **P4** | **modular routing skill**: starts from P1's modules; the §4 loop edits **one module per candidate**; versioned | yes | ≤ 3 rounds × 3 candidates (same as P3i) |
| **P4-flat** | P4's final module texts as one paragraph (organization control) | — | 0 |
| **P4-perm** | P4's final modules in reversed order (section-order control; format / order effects are large and model-specific, Sclar et al. 2310.11324) | — | 0 |
| **P5** | **established optimizer: GEPA** (`gepa-ai/gepa`, reflective, Pareto-based), optimizing the system prompt only | yes | matched to P3i / P4: the same number of task-model V2 evaluations, ≤ 12 reflection calls |

**Common settings:**
- **Optimizer / reflection LM:** Kimi K3.1 (Bedrock), the same model as S1.
- **Target models:** every feedback arm is optimized for **base** (primary). P3 is also optimized once for **SFT** (P3-sft), from SFT's O2 errors, to test "optimize for the deployed model" against transfer.
- **Length:** every arm except P0 is held to 300 ± 30 tokens, and candidates outside the band are rejected before evaluation. P2 is length-matched to the band, so "longer prompt" is controlled.
- **Why GEPA:** it is the closest well-documented reflective prompt optimizer, with public code and a DSPy integration, and reports beating GRPO with far fewer rollouts on 8B models. Spiegelhalter et al. report it is not competitive with LoRA on small Qwen3 models. **Including it tests that claim at 1.5B.** OPRO, ProTeGi and TextGrad are covered by P3 / P3i, which follow the ProTeGi-style critique → edit → select scheme. They are not run separately, to keep the pilot minimal.

**Out of the minimum pilot** (defined, separately approvable):
- **R1 reasoning-call arm** (two calls: rationale, then answer) — different cost, evaluated separately.
- **DSPy-MIPROv2** with demonstrations — demonstrations change the input format.
- **Kimi as a target.**

## 4. Error-driven feedback loop (P3i, P4; P5 uses GEPA's own loop under the same budget)

```text
version v  ──▶ 1. evaluate v on O2 (target model, joint, P(call) logged)
              2. categorize errors: unnecessary call | missed call | wrong tool (near-duplicate / lexical / other) | invalid
              3. diagnose: which rule / module is weakest (largest category, with examples)
              4. Kimi proposes 3 candidate edits (P4: each edits ONE module; P3i: whole prompt)
                 → content rules (length band, no names / requests / numbers, format rule last) → reject if violated
              5. evaluate each candidate on V2
              6. corrected vs newly introduced errors on V2 (per category, per transition)
              7. accept the best candidate iff  V2 joint ≥ current + 0.5 pp
                                          AND no V2 regression > 1.0 pp in NO_CALL acc., correct tool, forced choice
                                          AND invalid ≤ current + 0.5 pp
              8. version it (parent, module, evidence counts, V2 result, prompt sha256)
              9. stop after 3 rounds, or after 2 consecutive rejections, or when the budget is reached
```

**What the optimizer sees:**
- error categories and counts;
- up to 8 examples per category from **O2 only**: the request, the chosen and the correct tool with their *original* descriptions;
- the current prompt or module.

**Rules for proposed edits:**
- Proposed rules must be **general decision rules**. They are rejected if they contain any tool name, request fragment, entity or number (§5 of the definition).
- The optimizer never sees V2 errors, only the accept / reject result and aggregate V2 metrics. It never sees UTRB-v1 or confirm3.

**Single vs iterative:**
- **P3 vs P3i** tests whether iteration adds anything over one rewrite, as "A Single Rewrite Suffices" found it does not.
- **P4 vs P3i** tests module-level against whole-prompt editing at equal budget.

## 5. Evaluation (registered)

**Cells:**
- **W2 (registered core), UTRB-v1, identical 2,840 items, joint + forced:**
  - base: P0, PNC, P1, P2, P3, P3i, P4, P4-flat, P4-perm, P5 (10 cells);
  - SFT: P0, PNC, P2, P3, P4, P4-flat, P5, P3-sft (8 cells).
- **W3 (registered secondary), base, joint only:** P4 leave-one-module-out (6), P2b, P2c (noise band), the 2 × 2 interaction (3); optional GRPO-from-base × {P0, P4} (2).

**Protocol:** joint plus forced choice (pt_eval `--forced`); first-token P(call) logged.

**Metrics:**
- joint, NO_CALL accuracy, correct-tool accuracy, forced-choice accuracy;
- unnecessary-call, missed-call, wrong-tool and invalid rates;
- K = 5–100; ambiguous / unambiguous; high-density items;
- P(call) AUROC (threshold-free call-decision quality);
- system and total prompt tokens; latency p50 / p95 (same window).

**V2 (secondary):** the same cells, joint. V2 is not independent of the feedback arms because it was the gate, so it is reported as the selection set.

**Statistics:** paired, request-clustered bootstrap (4,000 resamples, seed 93001).

**Negative flips:** for every contrast, report the per-item negative-flip rate (correct under P0, wrong under P_x) next to the mean change, as in model-update regression work (2105.03048, MUSCLE 2407.09435). Mean gains can hide large flip counts, and transfer of optimized prompts is often harmful (Chess APO 2610.00416: 16 of 49 model pairs negative).

## 6. Separating decision quality from call propensity (registered)

1. **Threshold-free:** AUROC of S1 = log P(call) − log P(no-call) from the first token, tool vs NO_CALL items, P_x vs P0. A pure propensity shift leaves AUROC unchanged.
2. **Matched call rate:**
   - Re-threshold P0 on V2 (τ on S1) so that P0's V2 call rate equals P_x's V2 call rate. Apply that τ to P0 on UTRB-v1, using the forced-choice tool for called items, as in the D-094 calibrated protocol.
   - Compare joint with P_x.
   - **A prompt counts as "better decisions" only if it beats P0-at-matched-call-rate (CI > 0).**
3. **Discrimination:** forced-choice accuracy, which has no call decision.
4. **Trade-off curve:** NO_CALL accuracy against missed-call rate for every arm, overlaid on P0's threshold curve.

## 7. Contrasts and criteria (to be frozen before the first window)

**Primary:** **C1 = P4 − P0 (base, UTRB-v1, joint, all items).**

**Holm family (9 contrasts):**
- PNC − P0 (fixed hand-written abstention rule);
- P4 − PNC (does optimization beat the hand rule?);
- P1 − P0;
- P2 − P0;
- P4 − P2 (content beyond length; also against the P2 / P2b / P2c band, descriptively);
- P4 − P4-flat (organization);
- P4 − P3i (module vs whole-prompt);
- P4(SFT) − P0(SFT) (transfer / complementarity);
- P5 − P0 (established optimizer).

**Descriptive:**
- P3 − P0 (single error-driven rewrite);
- P3i − P3 (iteration);
- P3-sft − P4(SFT) (optimize-for-target vs transfer);
- P4(base) − P0(SFT) and the recovered fraction (P4 − P0) / (SFT − P0);
- error attribution by category, as in S1-F.

| # | Screening criterion |
|---|---|
| 1 | C1 ≥ **+3 pp**, 95% CI > 0 |
| 2 | P4 − P2 CI > 0 (not length or rewriting alone) |
| 3 | P4 beats P0-at-matched-call-rate (CI > 0) **or** raises AUROC (CI > 0) — better decisions, not only propensity |
| 4 | NO_CALL accuracy + ≥ 5 pp, with missed-call rate ≤ +3 pp and correct-tool accuracy ≥ −2 pp |
| 5 | invalid-output rate ≤ +1 pp |
| 6 | cost ≤ the approved caps; downtime ≤ 60 min per window |

**Decision mapping:**
- **GO:** 1–5 hold.
- **CONDITIONAL GO:** C1's CI > 0 but some of 1–4 fail, or the gain is confined to one model or one error type.
- **NO-GO:** C1's upper bound < +3 pp **and** P4 − P2 CI includes 0.
- **INCONCLUSIVE:** C1's CI contains both 0 and +3.

## 8. Power

**Lower-bound proxy.** The S1 cells changed prompt text for the same model, so their request-level SD of paired differences is a floor:
- base joint 10.0–11.1 pp → MDE₈₀ 1.2–1.3 pp;
- NO_CALL (147 requests) 4.4–6.2 pp → MDE 1.0–1.4 pp;
- SFT about 30% lower.

**Realistic.** A system prompt reaches **every** item and may flip NO_CALL decisions wholesale, so the variance will be larger:
- if 30% of NO_CALL items flip with request-level clustering, SD ≈ 50 pp, giving **MDE ≈ 10–12 pp for NO_CALL accuracy** on UTRB-v1's 147 NO_CALL requests;
- for joint (568 requests), the corresponding MDE is ≈ 2.5–3 pp.

**Consequences:**
- **The +3 pp joint criterion is adequately powered; the +5 pp NO_CALL criterion may not be.** A NO_CALL result inside that range is reported as inconclusive, not negative.
- The independent NO_CALL power that confirm3 would add (220 genuine NO_CALL requests) is reserved for a later, separately approved confirmation.

**Serving-noise floor:** 0.65–1.5% of items change on identical prompts (S1), and it lies inside every paired CI. P0 is re-run in the same window as every other arm.

## 9. Compute and cost estimates (to be recalculated before execution)

**Throughput** (S1, same server): about 21 items/s joint + forced and 25 items/s joint-only per model at about 880 prompt tokens. S2 prompts add about 220 system tokens (+25%), so this plan assumes about 17–20 items/s.

| Step | Where | Work | Estimate |
|---|---|---|---|
| P0 data | CPU | build O2 / V2 (hard NO_CALL), audits, freeze, renderers, smoke tests | CPU only |
| P1 / P2 / P3 generation | Bedrock (before W1, except P3) | P1 and P2 need no model errors. P3 needs base errors on O2: **reused** from S1 (same P0 prompt) for tool items; the hard-NO_CALL O2 rows need a short base run in W1 | ≈ 5 calls |
| **W1** (≤ 60 min) | gpu-node-1 window + Bedrock | base on O2 hard NO_CALL (≈ 820 items, 1 min); SFT on O2 (≈ 6.4k items, 5 min); P3, P3-sft; loops P3i, P4 and P5 (GEPA) **concurrently** on one server, each ≤ 3 rounds × (O2 subset 1,500 items + 3 × V2 2,700 items) ≈ 9.6k items per round | ≈ 3 × 29k = 87k item evaluations, with Kimi waits overlapped: **≈ 45–55 min**. A time guard stops the loops at 50 min, keeping the accepted versions |
| **W2** (≤ 60 min) | gpu-node-1 window | the 18 registered core cells, joint + forced (≈ 2.6 min each) | **≈ 47–50 min** |
| **W3** (≤ 40 min) | gpu-node-1 window | 11 secondary cells, joint only (≈ 2 min each) + optional GRPO × {P0, P4} | **≈ 25–30 min** |
| S (optional) | shared 7B service, no downtime | model-upgrade check: P0, P3, P4 (base-optimized) on Qwen2.5-7B, UTRB-v1 joint + forced, 8 workers | ≈ 60 min of service time |
| Total | | **3 windows, ≈ 2.1–2.3 h of shared-7B downtime in all, each ≤ 60 min; 0 training** | |

**Bedrock estimate:**
- about 70–100 Kimi calls in total: generation, P3i / P4 candidates, GEPA reflection, judge checks;
- each call is about 4–8k input tokens and 1–3k output tokens (reasoning-heavy, as measured in S1) at about $0.05–0.10 at K3 proxy prices;
- **about $8–15, plus about $1 of smoke tests. Requested cap: $25.**
- The ledger stops at the cap, as in S1.

**Scaling down** if only one window is approved, in a registered order:
- drop P5 (GEPA) and P3i;
- run the P4 loop with 2 rounds;
- evaluate P0, P1, P2, P3, P4 and P4-flat × 2 models (12 cells ≈ 32 min).

This fits one window of ≈ 55 min, but loses the established-optimizer, iteration and causal-ablation comparisons.

## 10. Safety and integrity (as in S1)

**GPU and service:**
- gpu-node-1 only; the read-only preflight runs first, and checkpoint hashes are verified.
- Watchdog at 57 min; after the window, the shared 7B is restored and verified (health, model list, test inference, GPU memory).

**Bedrock:**
- The `research-user` profile, with a ledger and cap.
- The Bedrock reservation window (2027-01-04 05:00Z – 01-05 06:30Z) is avoided.

**Data and freeze:**
- confirm3 stays sealed, and UTRB-v1 errors are never shown to an optimizer.
- The catalogue hashes are verified before every window.
- Every script, prompt template, item file and criterion is frozen (sha256) before W1.
