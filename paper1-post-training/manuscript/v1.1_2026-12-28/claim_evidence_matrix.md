# Claim-to-evidence matrix — manuscript v1.1 (D-104; extends v1.0, D-102)

**Scope:** every major claim in `main.typ` (sections 1–14), with its supporting evidence.

**How to read the table:**
- *Class* is one of: **IC** (independent confirmation: sealed set, single evaluation after a freeze; confirm3 = E1), **RS** (registered screening on the development-era UTRB-v1), **EX** (exploratory / diagnostic), **DE** (descriptive / historical).
- *Strength* is **strong**, **moderate** or **weak**.
- *Confirm?* says whether further confirmation is required before the claim can be stated without qualification.

**Paths:**
- File paths are relative to the repository root.
- "fig-data" means `paper1-post-training/manuscript/v1.1_2026-12-28/data/figure_data.json` (unchanged from v1.0), recomputed from stored UTRB-v1 rows by `scripts/make_figure_data.py`.
- Numbers marked ✓ are machine-checked against the source by `scripts/audit_numbers.py` (89 checks including 31 for E1, 0 mismatches; `data/number_audit.json`).

## A. Post-training (RQ1, RQ4)

| # | Claim | Experiment | Data / split | Checkpoints | Artifact | Statistics | Limitations | Class | Strength | Confirm? |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | SFT improves a 1.5B router over its base model | PT-R1 Q1; UTRB-v1; confirm2 C1 | Paper-1 confirm (1,388 primary); UTRB-v1 (2,840); confirm2 (3,045) | Qwen2.5-1.5B base vs LoRA SFT (seeds 42–44) | `results/PT_replication_comparison.json` ✓; `results/PT_confirm2_analysis.json` ✓; fig-data | paired bootstrap; Holm (Q1–Q5; C1–C5); +7.08 [+5.69, +8.57], +13.5, +16.35 [+14.38, +18.42] | one family; rule-derived labels | IC | strong | no |
| A2 | SFT beats GRPO-from-base, including at matched GPU time | PT-R1 Q3 / Q4 | Paper-1 confirm | SFT vs GRPO-C (3 seeds each) | `PT_replication_comparison.json` ✓ | +2.86 [+1.95, +3.79]; matched +3.12 [+2.16, +4.13], Holm 0.00025 | one GRPO recipe (binary reward, LoRA); equal-prompt contrast inconclusive | IC | strong (for this recipe) | no; a second family is optional |
| A3 | GRPO after SFT changes accuracy by < 1 pp | PT-R1 Q6; UTRB-v1; confirm2 | Paper-1 confirm; UTRB-v1; confirm2 | SFT→GRPO (1 seed) | `PT_replication_comparison.json` ✓ | TOST 90 % CI [−0.79, −0.14]; UTRB +0.28 [−0.11, +0.67] | one seed; one recipe | IC | moderate | no |
| A4 | Reward saturation: informative GRPO groups fall from 39.5 % (base) to 7.6 % (300 steps) and are 10.8 % at SFT | PT-R6 | GRPO pool (3,000) + dev; 8 samples at T = 1 | base, GRPO-C steps, SFT | `PT_replication_comparison.json` (`reward_signal`); `reports/PT_R6_reward_signal_analysis.md` | descriptive | mechanism, not causal; one reward design | EX | moderate | no |
| A5 | No later recipe improves forced choice beyond SFT | UTRB-v1 forced; confirm2 secondary | UTRB-v1 (2,105 tool items); confirm2 (1,520) | HN-SFT, curriculum, SFT→GRPO, GRPO variants, combined routers | `UTRB_comparison.json` ✓; `PT_confirm2_analysis.json` | all within ±0.7 pp (UTRB), ±0.5 pp (confirm2); CIs include 0 | single seeds except SFT | IC (confirm2, secondary) + EX | strong for "no gain ≥ ~2 pp" | no |
| A6 | Hard-negative SFT raises UTRB-v1 joint accuracy by +7.7 pp, via NO_CALL (13 → 73 %), not forced choice | N3 / N7; UTRB-v1 | UTRB-v1 | HN-SFT vs SFT | fig-data (+7.75 [+4.37, +11.13]); `UTRB_comparison.json` ✓ | paired bootstrap | the benchmark shares HN-SFT's NO_CALL construction | EX | strong (as description) | resolved by A7 |
| A7 | The hard-negative advantage reverses on confirm2 | confirm2 C2 | confirm2 | calibrated HN-SFT vs calibrated SFT | `PT_confirm2_analysis.json` ✓ | −4.99 [−6.96, −3.02], Holm rejected | single run; NO_CALL construction differs by design | IC | strong | no |
| A8 | The best GRPO variant gains +1.7 pp over its HN-SFT start through a call shift, with forced choice unchanged | confirm2 C3 | confirm2 | GRPO-anchor vs HN-SFT merged | `PT_confirm2_analysis.json` ✓ | +1.71 [+0.82, +2.63]; forced 88.6 vs 88.1 | arm frozen from UTRB-v1 (tie broken by a registered pair) | IC | moderate | no |
| A9 | Hard-negative SFT equals SFT at matched call rate on UTRB-v1, and SFT cannot reach it by any threshold | N7-B diagnostic | UTRB-v1 (thresholds from dev) | HN-SFT, SFT | `PT_N7B_analysis.json` ✓ | +0.4 [−1.0, +1.8]; −9.8 [−12.2, −7.4] | diagnostic; development-era data | EX | moderate | no |
| A10 | Training cost: SFT 0.35 GPU-h; GRPO 0.61 (150 steps) / 1.21 (300); one GRPO step = 5.8 SFT steps | PT-R3 | — | — | `PT_replication_comparison.json` (`training_compute`) | measured | one GPU type | DE | strong (as measurement) | no |

## B. Input-side optimization (RQ1, RQ3)

| # | Claim | Experiment | Data / split | Checkpoints | Artifact | Statistics | Limitations | Class | Strength | Confirm? |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Error-driven tool-description rewriting does not improve the 1.5B base model | S1 C4 | UTRB-v1 | 1.5B base | `S1_analysis.json` ✓ | +0.00 [−0.81, +0.81]; registered MDE 1.4–1.8 pp. **confirm3 (E1 C5, L3 library): −0.50 [−1.82, +0.77], confirmed null** ✓ | one rewriter (Kimi K3.1), 169 tools | RS + IC | strong | **no (confirmed, E1)** |
| B2 | Error feedback adds nothing over generic description rewriting | S1 C3 | UTRB-v1 | 1.5B base | `S1_analysis.json` ✓ | +0.25 [−0.49, +0.99] | as B1 | RS | moderate | yes |
| B3 | Agent-side prompts lower 1.5B accuracy | S2 C1–C7 | UTRB-v1 | 1.5B base, SFT | `S2_analysis.json` ✓ | primary −2.68 [−4.33, −1.02], Holm 0.005; all 10 variants' CIs < 0 (fig-data). **confirm3 (E1 C6, P3 on base): joint −0.14 [−1.68, +1.41], harm NOT replicated on joint; forced-choice harm replicated (−3.91 [−5.70, −2.23])** ✓ | P4 = P1; one generator; the length control also hurts; SFT-checkpoint arms not on confirm3 | RS (+ IC for base P3) | moderate: "no benefit" confirmed, joint harm screening-only | yes, for the joint harm |
| B4 | The same prompts are harmless but ineffective on the 7B; the harm is checkpoint-dependent | S3 C1, I1 | UTRB-v1 | 7B vs 1.5B | `S3_analysis.json` ✓ | +0.21 [−0.81, +1.16]; I1 +2.89 [+1.06, +4.68], Holm 0.018. **confirm3 (E1 C2, P3T on 7B): +0.50 [−0.41, +1.36], confirmed null** ✓ | two checkpoints; no causal size claim; the interaction I1 was not re-tested | RS + IC (7B part) | moderate–strong | no for "ineffective on the 7B"; yes for the interaction |
| B5 | A 7B self-optimizer accepted none of 9 gated edits; Q3 = P0 | S4-C | O2m feedback / V2g gate | 7B | `S4_optimization_log.json`; `data/s4_loop_exact.json` ✓ | gate rule; paired V2g deltas | weak gate (SE ≈ 0.7 pp); one optimizer, one seed per candidate | RS (procedure) | strong (as a fact) | no |
| B6 | No S4 arm beats P0, P0-Cal or the generic rewrite on UTRB-v1 | S4-D C1–C8 | UTRB-v1 | 7B | `S4_analysis.json` ✓ | all CIs include 0; Holm ≥ 0.64. **confirm3 (E1 C1 Q2 +0.36 [−0.55, +1.27]; C4 clean control QC2 +0.32 [−0.50, +1.09]; C3 P0-Cal 0.00): confirmed nulls** ✓ | the S4 generic control duplicates the protocol sentence (QC2 replaces it on confirm3); Q3 = P0 | RS + IC | strong | **no (confirmed, E1)** |
| B7 | 26 input-side variants (S1–S4), plus GEPA (E2), none improving with a CI excluding 0 | S1–S4, E2 | UTRB-v1 | 1.5B base / SFT, 7B | fig-data (`input_side_variants`) | per-variant paired CIs, uncorrected | not 26 independent experiments; descriptive count; only 6 preselected arms on confirm3 | DE | moderate | the 6 confirm3 arms: confirmed; the rest: screening only |
| B8 | The 7B, as optimizer, did not target its own dominant error | S4-A / S4-C | O2m | 7B | `S4A_failure_analysis.json`; `S4_optimization_log.json` | qualitative | one optimizer, temperature 0.7 | EX | weak–moderate | optional (stronger optimizer) |

## C. Propensity vs discrimination (RQ2)

| # | Claim | Experiment | Data / split | Checkpoints | Artifact | Statistics | Limitations | Class | Strength | Confirm? |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Prompt NO_CALL gains equal a threshold on the unmodified model at the same call rate | S2 / S3 / S4 matched-call-rate (registered) | UTRB-v1; τ from V2g | 1.5B base, 7B | `S2_analysis.json`, `S3_analysis.json`, `S4_analysis.json` | arm − matched P0: −2.68 (base); −0.63 to +0.85 (7B, S3); −0.56 to +0.88 (S4); CIs include 0 for the 7B | development-era; top-20 score in S2/S3 | RS | moderate–strong | yes |
| C2 | Prompts barely change call-score separation (AUROC ranges 0.58–0.60, 0.63–0.65, 0.665–0.686 per checkpoint) | S2–S4 | UTRB-v1 | all three | `S2/S3/S4_analysis.json` | AUROC; S3 ΔAUROC +0.017 [+0.006, +0.027] | top-20 truncation before S4 | RS / EX | moderate | no |
| C3 | Post-training changes the call score (HN-SFT AUROC 0.65 → 0.87 on UTRB-v1) | UTRB-v1 | UTRB-v1 | SFT, HN-SFT, GRPO-uni | `UTRB_comparison.json` ✓ | AUROC | construction-specific (confirm2: SFT 0.948, HN-SFT 0.941) | EX | moderate | no |
| C4 | The 7B's over-calling is not a miscalibrated threshold: the calibrated P0 gains +0.25 pp | S4 C6 | UTRB-v1 | 7B | `S4_analysis.json` ✓; `E1_analysis.json` ✓ | +0.25 [−0.11, +0.60]; **confirm3 (E1 C3): 0.00 [−0.36, +0.36]** | single checkpoint | RS + IC | strong | **no (confirmed, E1)** |
| C5 | The top-20 call score is truncated on 35–45 % of 7B items; the exact score changes AUROC little (0.6725 vs 0.6682) | S3 / S4 | UTRB-v1 | 7B | `S4_analysis.json` ✓ (`p_nc_top20_truncated_share`) | measured | — | DE | strong | no |
| C6 | Input-side changes fix about as many items as they break; model changes are lopsided | fixed / broken counts | UTRB-v1 | all | fig-data ✓ | counts | descriptive | DE | moderate | no |

## D. Capability and generalization (RQ3)

| # | Claim | Experiment | Data / split | Checkpoints | Artifact | Statistics | Limitations | Class | Strength | Confirm? |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | The 7B beats the 1.5B base model by +11.9 pp with the same prompt | UTRB-v1 | UTRB-v1 | 7B vs 1.5B base | fig-data ✓ | +11.94 [+9.72, +14.26] | no causal size claim | DE | strong (as description) | no |
| D2 | SFT 1.5B vs 7B: no difference detected on UTRB-v1 or confirm2; **a small difference detected on confirm3 (+2.73 [+1.05, +4.36], Holm 0.015)** | UTRB-v1; confirm2 C4; E1 C9 | UTRB-v1; confirm2; confirm3 | SFT vs 7B P0 | fig-data ✓; `PT_confirm2_analysis.json` ✓; `E1_analysis.json` ✓; `E1_generalization.json` ✓ | +1.65 [−0.39, +3.70] (S3 counterpart); +0.23 [−1.67, +2.07]; +2.73 [+1.05, +4.36]; at frozen thresholds +0.59 [−1.23, +2.32] | not an equivalence test; confirm3 tools all seen in SFT training (191/220 golds); below the +3 pp MME at its point estimate; **label-dependent** (196 disagreement items) | IC | moderate: direction consistent, size uncertain | **yes: targeted label audit** (E1_research_decision §5) |
| D3 | SFT 1.5B vs Kimi K3.1 on joint accuracy: no difference detected on confirm2; Kimi far better on tool choice, worse on NO_CALL | confirm2 C5 | confirm2 | SFT vs Kimi | `PT_confirm2_analysis.json` ✓ | −1.12 [−3.12, +0.79]; correct tool 95.6 vs 88.0 | single non-deterministic Kimi run; joint only | IC | moderate | no |
| D4 | Accuracy degrades with K for all routers; on UTRB-v1 the frontier model degrades least | UTRB-v1; confirm2 by K | both | all | fig-data | descriptive by K | single runs | DE | moderate | no |
| D5 | On the Paper-1 split SFT matches Kimi on the primary composite but trails by −13.9 pp on hard distractors | PT-F1 | Paper-1 confirm | SFT (3 seeds), Kimi | `reports/PT_F1_frontier_paired_comparison.md`; `results/PT_F_comparison.json` | +0.2 [−0.7, +1.1]; −13.9 [−18.6, −9.6] | retrospective (split analysed before); provisional hard labels | DE | moderate | optional (human audit of hard labels) |

## F. E1 / E2 (v1.1)

| # | Claim | Experiment | Data / split | Artifact | Statistics | Limitations | Class | Strength | Confirm? |
|---|---|---|---|---|---|---|---|---|---|
| F1 | Every preselected input-side arm is a confirmed null on independent data | E1 C1–C6 | confirm3 (2,200 / 440) | `results/E1_analysis.json` ✓; `reports/E1_confirm3_results.md` | Holm 9; max upper bound +1.41 pp < +3 pp MME ✓ | 6 arms only; one family; confirm3 not globally untouched; seen tools | IC | strong | no |
| F2 | On confirm3, prompts change propensity, not discrimination; at matched call rate no 7B prompt gains > +0.86 pp | E1 matched call rate, forced choice, AUROC | confirm3 | `E1_analysis.json` ✓; `reports/E1_call_propensity_analysis.md` | matched Q2 +0.41, P3T +0.86 [0.00, +1.68], QC2 +0.32, GEPA-native −0.95 ✓ | thresholds from development rows; 1.5B base has no frozen threshold | IC | strong | no |
| F3 | SFT − base is +16.2 pp on confirm3, through discrimination (forced choice +13.9) | E1 C7, C8 | confirm3 | `E1_analysis.json` ✓ | +16.18 [+13.91, +18.45]; +16.68 vs base + L3 ✓ | seen tools | IC | strong | no |
| F4 | GRPO-anchoring keeps SFT-level discrimination but over-abstains on confirm3 | E1 D7 (descriptive) | confirm3 | `E1_analysis.json` ✓ | −5.55 [−7.77, −3.41]; forced −1.36 [−3.18, +0.45]; NO_CALL 99.1, missed 20.0 | descriptive; one checkpoint | DE (on IC data) | moderate | no |
| F5 | Frozen call thresholds do not transfer reliably across NO_CALL constructions | E1 C3, D6 | confirm3 vs confirm2 / UTRB-v1 | `E1_analysis.json` ✓ | SFT-Cal −2.14 [−3.73, −0.59] (confirm2: +3.4); P0-Cal 0.00 (UTRB-v1: +0.25) ✓ | two thresholds | IC (C3) + DE (D6) | moderate | no |
| F6 | GEPA (one configuration) does not beat P0 or calibrated P0; its selection-set gain reverses on held-out data | E2 | O2m / V2g / V2g-H / UTRB-v1; confirm3 (descriptive GEPA-native) | `results/E2_analysis.json`; `reports/E2_GEPA_research_decision.md`; `E1_analysis.json` | E2 C2 −0.25 [−0.60, +0.11]; GEPA arm = P0 (confirm3 contrast 0 by construction); GEPA-native confirm3 −0.64 [−1.64, +0.32] ✓ | one seed; 7B reflector; **template defect** (append-sentence instruction) | RS + DE | moderate for this configuration only | yes, for any claim beyond this configuration |

## E. Efficiency (RQ4)

| # | Claim | Artifact | Limitations | Class | Strength |
|---|---|---|---|---|---|
| E1 | Post-trained 1.5B ≈ \$0.02 per 1,000 decisions vs ≈ \$7.50 for Kimi (UTRB-v1); \$0.0066 vs \$3.14 (Paper-1 split) | `UTRB_efficiency.json`; `reports/PT_F4_accuracy_latency_cost.md` | assumed GPU price and utilisation; proxy list price, not billing | DE | order of magnitude only |
| E2 | S2/S3 prompts add about 25 % prompt tokens with no measurable latency change under prefix caching | `S2_analysis.json`, `S3_analysis.json` (`efficiency_cells`, latency probe) | warm cache; shared hardware | DE | moderate |
| E3 | Hard-negative training raises missed calls (1.9 → 18.7 % UTRB-v1; 28.2 % confirm2) | `UTRB_comparison.json` ✓; `PT_confirm2_analysis.json` ✓ | — | IC / DE | strong |

## Claims deliberately not made

- Prompt optimization is ineffective in general.
- Small post-trained models outperform larger or frontier models in general.
- Equivalence with the 7B or Kimi; general superiority of the fine-tuned 1.5B over the 7B (confirm3 C9 is small, seen-tool and label-dependent).
- That GEPA does not work for tool routing (one configuration with a template defect), or that GRPO universally fails.
- That confirm3 is globally untouched (it is independent of the evaluated checkpoints and optimizer inputs only).
- Causal effects of model size or distractor density.
- Validated labels.
- Hardware-normalised latency.
- Any Kimi forced-choice result.
- Novelty of an optimization algorithm.
- Any capability beyond the single routing decision.

## Contradictions and discrepancies found (flagged, not silently resolved)

1. **GRPO seed SD on the Paper-1 confirm split.**
   - Earlier reports print 94.4 ± 0.6 (`reports/PT_replication_summary.md`, `PT_R2_multiseed_results.md`, `PT_F1_frontier_paired_comparison.md`, `PT_F4_accuracy_latency_cost.md`, `PT_manuscript_outline.md`, `PT_manuscript_evidence_update.md`).
   - The per-seed values (0.9467, 0.9481, 0.9380) give a sample SD of 0.547 pp, which prints as ± 0.5 at one decimal (`aggregate.C_grpo.sd` = 0.0055 stored with 4 decimals).
   - The stored SD is 0.0055 (4 decimals); rounding it half-up gives 0.6, which is the likely origin. The manuscript uses ± 0.5. The older reports are left unchanged; see the statistical consistency audit.
2. **S4 gate-table rounding.**
   - `reports/S4_prompt_optimization_history.md` rounds the 3-decimal log values a second time. They print −0.86 (exact −0.8547), +3.26 (exact +3.2544) and −0.54 / +0.54 (exact −0.5342 / +0.5342).
   - The manuscript uses values recomputed exactly from the stored V2g rows (`data/s4_loop_exact.json`).
   - No decision is affected, since every candidate fails the gate either way.
3. **"Hard-negative advantage" across benchmarks.** UTRB-v1 gives +7.7 pp and confirm2 −5.0 pp. This is a genuine reversal, reported as such (A6 / A7). It is not resolved by choosing one benchmark.
4. **Forced choice of the 7B vs SFT.**
   - UTRB-v1: −2.6 [−5.0, −0.2], CI excludes 0.
   - confirm2: −1.18 [−3.36, +1.05], CI includes 0.
   - Both are reported; neither is described as equivalence.
5. **SFT − 7B across sets (v1.1).** UTRB-v1 +1.65 [−0.39, +3.70] and confirm2 +0.23 [−1.67, +2.07] (no difference detected) versus confirm3 +2.73 [+1.05, +4.36] (difference detected). The intervals overlap and all estimates are positive. This is reported as a small, set-dependent, label-dependent difference, not resolved by choosing one set.
6. **1.5B agent-prompt harm (v1.1).** S2's harm on the base model (UTRB-v1 −1.83 [−3.27, −0.39]) did not replicate on joint accuracy on confirm3 (−0.14 [−1.68, +1.41]). Its mechanism did (NO_CALL +7.36, correct tool −7.64, forced choice −3.91). The manuscript states that the joint harm is screening evidence only; "no benefit" is confirmed.
7. **UTRB-v1 SFT − 7B interval (v1.1).**
   - §9 and D2 give 7B − SFT = −1.6 [−3.6, +0.5], from the v1.0 figure-data bootstrap.
   - E1's generalization table and §11.2 give SFT − 7B = +1.65 [−0.39, +3.70], from S3's registered analysis (`sft_gain_minus_q7_P0`).
   - The point estimates agree. The interval endpoints differ by ≤ 0.11 pp because they come from two bootstrap runs with different resample draws. No conclusion is affected; both are kept with their sources.
