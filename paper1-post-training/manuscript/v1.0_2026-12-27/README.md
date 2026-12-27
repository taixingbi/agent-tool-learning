# Paper 1 manuscript v1.0 (2026-12-27; D-102)

**Working title (provisional):** *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study*

**Status:**

| | |
|---|---|
| Experiments (Baseline, post-training, S1–S4) | complete |
| This manuscript | complete full draft |
| Submission readiness | not yet (see [submission_readiness.md](submission_readiness.md)) |

**How it was produced:** CPU only, from existing artifacts. No inference, no training, no paid API calls, no confirm3 evaluation and no human annotation. Earlier drafts (`../archive/paper1_draft_v0.1_2026-12-25.md`, `../paper1_*_v0.2–v0.4`) are unchanged.

## Contents

| Path | What |
|---|---|
| `main.typ`, `lib.typ`, `sections/*.typ` | manuscript source (Typst) |
| `main.pdf` | compiled manuscript |
| `references.bib` | verified bibliography |
| `citation_audit.md`, `citation_keys_by_topic.md` | citation audit and novelty assessment |
| `figures/fig1–fig9.{svg,pdf}` | publication figures |
| `data/figure_data.json` | figure / table data, recomputed from stored UTRB-v1 rows or copied from frozen result JSONs (sources and sha256 inside) |
| `data/s4_loop_exact.json` | exact S4 gate deltas recomputed from the stored V2g rows |
| `data/number_audit.json` | output of the numerical consistency audit |
| `claim_evidence_matrix.md` | claim-to-evidence matrix, with contradictions flagged |
| `statistical_consistency_audit.md` | statistical consistency audit |
| `submission_readiness.md` | submission-readiness assessment |
| `remaining_experiments_proposal.md` | prioritized proposals (none executed) |
| `scripts/` | `make_figure_data.py`, `make_figures.py`, `audit_numbers.py` |
| `requirements-manuscript.txt` | figure and PDF toolchain versions |

## Rebuild

```
# from the repository root
HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/manuscript/v1.0_2026-12-27/scripts/make_figure_data.py
python3 paper1-post-training/manuscript/v1.0_2026-12-27/scripts/audit_numbers.py        # 0 mismatches expected
cd paper1-post-training/manuscript/v1.0_2026-12-27
pip install -r requirements-manuscript.txt                                             # in a separate environment
python scripts/make_figures.py
python -c "import typst; typst.compile('main.typ', output='main.pdf')"
```

## Figure inventory

| # | File | Content | Data / n | Protocol / uncertainty |
|---|---|---|---|---|
| 1 | `fig1_lever_overview` | effect of each optimization lever vs its own baseline | UTRB-v1, 2,840 items | paired request-clustered bootstrap 95 % CI |
| 2 | `fig2_sft_vs_grpo_compute` | dev accuracy vs training GPU-hours, SFT vs GRPO (3 seeds) | Paper-1 dev, 620 items | descriptive curves; the independent result is in Table 3 |
| 3 | `fig3_input_side_variants` | all 26 (+1) input-side variants by checkpoint | UTRB-v1, 2,840 | paired CIs, uncorrected |
| 4 | `fig4_nocall_vs_forced` | NO_CALL accuracy vs forced-choice accuracy | UTRB-v1 (735 / 2,105); confirm2 (1,525 / 1,520) | point estimates |
| 5 | `fig5_propensity_vs_discrimination` | (a) matched-call-rate contrasts; (b) call-score AUROC | UTRB-v1 | 95 % CIs (a); AUROC ranges (b) |
| 6 | `fig6_corrected_vs_introduced` | items fixed vs broken per change | UTRB-v1, 2,840 | counts |
| 7 | `fig7_accuracy_cost_latency` | accuracy vs estimated cost and p50 latency | UTRB-v1 | estimates; environments differ |
| 8 | `fig8_candidate_scaling` | joint accuracy by K | UTRB-v1 (568 / K); confirm2 (609 / K) | point estimates, single runs |
| 9 | `fig9_utrb_vs_confirm2` | joint and NO_CALL accuracy on both sets | UTRB-v1 2,840; confirm2 3,045 | point estimates |

## Table inventory

| # | Label | Content | Evidence class |
|---|---|---|---|
| 1 | `tab:sets` | evaluation sets and their status | — |
| 2 | `tab:status` | evidence classes | — |
| 3 | `tab:replication` | SFT / GRPO registered contrasts, Paper-1 confirm | independent confirmation |
| 4 | `tab:utrb` | selected routers on UTRB-v1 | exploratory / descriptive |
| 5 | `tab:registered` | S1–S4 registered contrasts | registered screening |
| 6 | `tab:s4loop` | nine Q3 candidates on V2g | registered procedure |
| 7 | `tab:confirm2` | confirm2 registered contrasts | independent confirmation |
| A1 | `tab:artifacts` | result files and producing code | — |
