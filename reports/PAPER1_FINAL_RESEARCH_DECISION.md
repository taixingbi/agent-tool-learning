# Paper 1 — Final research decision (D-105)

**Date:** 2026-12-28 (ET).
**Scope:** the approved final audit and manuscript-completion phase (F1–F7). It was CPU-only, with no inference,
training, paid API call, GPU-node contact or human review.
**Final manuscript:** `paper1-post-training/manuscript/v1.2_2026-12-28/main.pdf`, built from `main.typ`.

## 1. Decisions

| Question | Decision |
|---|---|
| Are the Paper 1 experiments complete? | **Yes.** Every authorized experiment is done. confirm3 is spent. N9 stays paused. No experiment is pending |
| Was human label validation done? | **No: intentionally declined by the research owner.** This is an accepted limitation, not an unfinished task. It is not described as resolved by the automated checks |
| Is the manuscript complete? | **Yes.** Manuscript v1.2: full Typst source and PDF (43 pages); 120 / 120 numbers machine-checked against the result files; all 70 cited keys resolve; figures and tables checked visually |
| Is it scientifically defensible? | **Yes, with the qualified claims below.** The core claims survive every feasible automated audit and sensitivity analysis. One registered result (SFT − 7B) is downgraded |
| Is it ready for a specific venue? | **Not assessed.** No venue was selected, and none may be without approval. The LaTeX port is blocked (no toolchain) |
| Acceptance | **Not guaranteed**, and no claim about acceptance is made |

## 2. What survived the audit and the sensitivity analyses

| Claim | Final wording (v1.2) | Strength |
|---|---|---|
| Input-side optimization | The six preselected description and prompt arms did not reach the +3 pp minimum effect on confirm3 (50 % NO_CALL; all upper bounds ≤ +1.41) and did not improve forced choice. Their joint effects are propensity shifts that depend on the NO_CALL share. This bounds the tested optimizers only | **strong** (discrimination; evaluated mix); **moderate** (joint across label mixes) |
| SFT effectiveness | +16.4 (confirm2) and +16.2 pp (confirm3); +15.40 to +16.78 across feasible exclusions; above +9 pp under 20 % hypothetical label noise | **strong** |
| Tool discrimination | Forced choice +13.9 pp (confirm3), +9.6 (confirm2). A test-set-optimal threshold on the base recovers only 2.6 of 16.2 pp | **strong** |
| SFT vs GRPO | SFT beat GRPO from base at matched GPU time in every seed pair; no GRPO variant improved forced choice; GRPO after SFT moved only the call decision; consistent with binary-reward saturation. Not a general claim about GRPO | **strong** within the setting |
| Threshold transfer | A frozen SFT threshold: +3.4 (confirm2) vs −2.1 (confirm3). Accounted for by documented NO_CALL score distributions (10.8 % vs 1.5 % of NO_CALL items above τ). The causal attribution to construction is a hypothesis | observation **strong**; explanation **hypothesis** |
| **SFT vs 7B** | **Downgraded.** "On confirm3 the fine-tuned 1.5B at least matched the prompted 7B." The registered +2.73 [+1.05, +4.36] is not detected without familiar-gold tool requests (+0.32 [−1.60, +2.13]); 3 targeted label errors break it; it was not detected on confirm2 or UTRB-v1. It is secondary and is not in the headline | **weak** |

The frozen F2 rules fired twice:
- the C9 downgrade;
- the qualification of the input-side null by label mix (C6, 1.5B P3, +5.46 on an 88 % NO_CALL subset).

Both changes are in the manuscript. No claim was removed for being unfavourable. No subset was chosen after seeing
results.

## 3. Final interpretation

**SFT versus prompt optimization.**
- In single-decision tool routing with Qwen2.5 1.5B / 7B, SFT changed what the router could discriminate.
- The evaluated input-side methods did not. These were error-driven and generic description rewrites, agent-prompt
  rewrites, gated editors, 7B self-optimization and GEPA in one configuration.
- Where the input-side methods helped abstention, a threshold on the unmodified model did the same.

This is a statement about the tested methods and setting, not about prompt optimization in general.

**SFT versus 7B.** The evidence supports "a fine-tuned 1.5B router can match a prompted 7B on familiar tools". It
does not support "a 1.5B router beats a 7B router". The frontier model selected tools better but abstained less.

## 4. Remaining scientific limitations

These are disclosed in manuscript §14:
- **Labels:**
  - no independent human label validation; rule-derived labels;
  - automated checks cannot resolve semantic ambiguity.
- **Models:**
  - single model family; two sizes;
  - familiar-tool advantage for the post-trained model (191 / 220 confirm3 golds are SFT-training golds).
- **Data:**
  - historical exposure of the public sources and of archived project pools;
  - UTRB-v1 inspected repeatedly;
  - confirm3 spent.
- **GEPA:**
  - reflection-template defect;
  - one seed and a limited reflection model;
  - its selected prompt equals P0.
- **Costs:**
  - estimated, not billed, frontier-model costs;
  - non-normalized hardware latencies.
- **Analysis:** the sensitivity analyses are post hoc.

## 5. What would be needed for venue submission

None of these items is authorized or started:
1. **Venue choice**, by the owner.
2. **Format conversion:**
   - a LaTeX port in the venue template, diffed against the v1.2 PDF;
   - anonymization review;
   - page-limit edits.
3. **Repository licence.** The repository declares none, and the owner must choose one before an artifact release.
4. **Optional new evidence, each needing separate approval:**
   - a second model family;
   - a corrected-template, multi-seed GEPA run;
   - a fresh sealed set with unseen tools;
   - human label validation.

## 6. Execution record

| Item | Value |
|---|---|
| Start / end (ET) | 2026-12-28 14:22 / 15:04 (wall-clock, by the system clock) |
| Phases | F1 audit · F2 freeze and sensitivity · F3 claims · F4 matrix, consistency audit, errata · F5/F6 manuscript v1.2 · F7 reproducibility and checks |
| Compute | CPU only; no GPU-node contact; no paid API; no inference |
| Tests | 294 passed, 6 skipped (5 new F1/F2 tests) |
| Frozen-hash checks | E1 freeze 49 / 49; F2 freeze 9 / 9 (one recorded amendment); dataset hashes (confirm3, confirm2, UTRB-v1 source) match |
| Number audit | 120 checks, 0 mismatches |
| Sensitive-data scan | the fail-closed staged-diff scan was clean on every commit |
| Commits | `4845023` F1 + F2 freeze · `8712b4b` F2 amendment A1 · `84d1f8d` F1 / F2 reports · `c5a896f` F3 · `69d6c42` F4 · `b1f21a6` manuscript v1.2 · `b0e3673` F7 · the docs commit (README, ROADMAP, DECISIONS, indexes, limitations) |
