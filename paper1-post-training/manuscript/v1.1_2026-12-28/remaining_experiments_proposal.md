# Prioritized remaining-experiment proposal — manuscript v1.0 (D-102), status updated for v1.1

**v1.1 status update (2026-12-28):**
- **E1 has been executed** (D-104; confirm3 evaluated once, now spent): `reports/E1_*.md`.
- **E2 has been executed** (D-103; GEPA, one configuration, registered NO-GO): `reports/E2_GEPA_*.md`.
- **E3, the targeted human annotation, is not performed.** It is refined in `reports/E1_research_decision.md` §5 as an audit of about 200 confirm3 requests.
- **E4 and the remaining items are not performed.**

The table below is the original v1.0 proposal, kept for the record.

**Status:** proposals only. **Nothing here has been run.** Each item needs explicit approval. Items are listed only if they support a specific manuscript claim that existing evidence cannot support. None is proposed to add results for their own sake.

**Cost basis:**
- Shared 7B: earlier S3 / S4 runs took about 25 min per 2,840-item cell, inference only.
- 1.5B inference: one GPU window.
- Kimi: proxy list prices, as in S1 / S2.

| ID | Experiment | Claim supported | Why existing evidence is insufficient | Expected value | Workload / cost | Priority |
|---|---|---|---|---|---|---|
| **E1** | **confirm3 evaluation** of the frozen input-side arms. Proposed arms: P0, P0-Cal, best S2 prompt, transferred P3, S4 Q1 / Q2, and the S1 error-driven library (base); 1.5B base, 1.5B SFT, 7B. One evaluation, after a written freeze of arms, thresholds and contrasts | B1–B7, C1 (input-side nulls; prompt effect = threshold shift) | all input-side evidence is screening on UTRB-v1, which was inspected repeatedly; confirm3 (440 requests) was built for this purpose and is sealed | turns the input-side conclusions from screening into confirmation. A null is informative; a reversal would be important | about 3–4 h of shared-7B inference plus one 1.5B window; \$0 API; about 1 day including freeze and analysis | **essential** |
| **E2** | **One established prompt optimizer**: GEPA (or MIPROv2) optimizing the 7B's system prompt under a matched rollout budget. Development data only (O2m / V2g); screened on UTRB-v1, then included in the E1 freeze | B6, B8 ("tested optimizers"); answers the obvious reviewer question | S4 used the 7B as its own optimizer; reflective optimizers report gains elsewhere. Without one established baseline the input-side null is easy to dismiss as weak optimization | establishes whether the null holds for a strong optimizer; either outcome is publishable | GEPA with a local reflector: about 0.5–1 day of shared-7B time. With a frontier reflector: estimated < \$30 at proxy prices (needs separate approval) | **essential for a main venue**; optional for a workshop |
| **E3** | **Targeted human annotation**: 300–400 items stratified by NO_CALL construction (UTRB-v1 request-matched vs confirm2 irrelevance), the ambiguity flag and the hard-distractor track. Two annotators plus adjudication; label "should a tool be called / which" | A6 / A7, D5 (the abstention-convention explanation and the hard-distractor gap) | the reversal is explained by NO_CALL construction, but the labels are rule-derived. Whether UTRB's request-matched NO_CALL items are genuinely "no call" is a human judgement | validates or qualifies the central abstention finding; measures label noise | about 8–12 annotator-hours; no GPU; requires an annotation protocol and annotators (not fabricated, not LLM-judged) | **recommended** |
| E4 | **Second model family** (for example a 1.5–3B model of another family): base, SFT and P0 / P0-Cal / one prompt, on UTRB-v1 and confirm2 | A1, A2, B3 / B4 generality; RQ3 | one family; transfer and robustness claims are family-specific | tests whether "prompts move the threshold; SFT moves discrimination" holds beyond Qwen2.5 | 1 SFT run (about 0.4 GPU-h) plus inference windows; about 1–2 days | optional (strengthens a journal version) |
| E5 | **Equivalence test** of SFT 1.5B vs 7B on confirm2, with a pre-specified margin (for example ±2 pp), using the existing predictions | D2 | only "no difference detected" can be claimed now | allows a bounded-difference claim | analysis only, if a margin is registered before re-analysis; but confirm2 has been opened, so this would be post hoc | optional; low value (post hoc) |
| E6 | **Exact call score for the 1.5B arms** (request C) on UTRB-v1 | C2 / C3 (AUROC comparisons) | S2 and earlier AUROC used the top-20 score; truncation is smaller for 1.5B but unquantified | removes a measurement caveat | one 1.5B inference window (about 1 h per cell) | optional |

## Not proposed

- **More prompt variants or optimization rounds on UTRB-v1.** This would increase the number of screening results without addressing the confirmation gap.
- **Further GRPO variants or longer training.** The registered evidence already explains the null through reward saturation, and an additional recipe would not change a manuscript claim.
- **Paper 2 experiments.** These are out of scope for Paper 1.

## Recommended order (if approved)

1. Freeze E2 on development data.
2. Freeze the complete E1 arm list, including E2's output.
3. Evaluate confirm3 once.
4. Run E3 in parallel, since it needs no GPU.
