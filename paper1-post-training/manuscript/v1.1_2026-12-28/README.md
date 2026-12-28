# Paper 1 manuscript v1.1 (2026-12-28; D-104)

**Working title (provisional):** *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical Study*

**What v1.1 is:** v1.0 ([../v1.0_2026-12-27/](../v1.0_2026-12-27/README.md), D-102), unchanged there, revised to integrate:
- **E2** (D-103): the GEPA baseline. New §7.4 and Fig. 10, taken from the [E2 supplement](../v1.1_E2_supplement_2026-12-27/README.md), which is also unchanged.
- **E1** (D-104): the one-time confirm3 confirmation:
  - new §7.5, §8.1 (Tab. `propensity3`) and §11.2 (Tab. `confirm3`, Fig. 11);
  - a revised abstract, introduction, related work, benchmarks, methodology, discussion, limitations and conclusion;
  - the claim matrix (new section F) and the submission-readiness file.

**Status:**

| | |
|---|---|
| Experiments (Baseline, post-training, S1–S4, E2, E1) | complete; confirm3 **spent** |
| This manuscript | complete full draft v1.1 |
| Submission readiness | **CONDITIONAL** (see [submission_readiness.md](submission_readiness.md)) |

**How it was produced:** CPU only, from committed result files. No inference, training, paid API calls or human annotation took place for the manuscript itself. The E1 inference is documented in `reports/E1_confirm3_execution.md`.

## Contents

| Path | What |
|---|---|
| `main.typ`, `lib.typ`, `sections/*.typ` | manuscript source (Typst) |
| `main.pdf` | compiled manuscript |
| `references.bib` | verified bibliography |
| `citation_audit.md`, `citation_keys_by_topic.md` | citation audit and novelty assessment |
| `figures/fig1–fig11.{svg,pdf}` | publication figures (fig10 copied from the E2 supplement's figS1; fig11 from `scripts/make_e1_figure.py`) |
| `data/figure_data.json` | figure / table data, recomputed from stored UTRB-v1 rows or copied from frozen result JSONs (sources and sha256 inside) |
| `data/s4_loop_exact.json` | exact S4 gate deltas recomputed from the stored V2g rows |
| `data/number_audit.json` | output of the numerical consistency audit |
| `claim_evidence_matrix.md` | claim-to-evidence matrix, with contradictions flagged |
| `statistical_consistency_audit.md` | statistical consistency audit |
| `submission_readiness.md` | submission-readiness assessment |
| `remaining_experiments_proposal.md` | prioritized proposals (none executed) |
| `scripts/` | `make_figure_data.py`, `make_figures.py`, `make_e1_figure.py`, `audit_numbers.py` (89 checks) |
| `requirements-manuscript.txt` | figure and PDF toolchain versions |

## Rebuild

```
# from the repository root
HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/manuscript/v1.1_2026-12-28/scripts/make_figure_data.py
python3 paper1-post-training/manuscript/v1.1_2026-12-28/scripts/audit_numbers.py        # 0 mismatches expected
cd paper1-post-training/manuscript/v1.1_2026-12-28
pip install -r requirements-manuscript.txt                                             # in a separate environment
python scripts/make_figures.py
python scripts/make_e1_figure.py                                                       # fig11, from results/E1_generalization.json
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
| 10 | `fig10_gepa_selection_vs_heldout` | GEPA candidates: selection set vs held-out vs UTRB-v1 (E2) | 300 / 974 / 2,840 | request-clustered 95 % CI (UTRB-v1) |
| 11 | `fig11_e1_confirmation` | the nine E1 contrasts on UTRB-v1, confirm2 and confirm3 | 2,840 / 3,045 / 2,200 | request-clustered 95 % CI; +3 pp MME line |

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
| 8 | `tab:propensity3` | propensity vs discrimination on confirm3 | independent confirmation |
| 9 | `tab:confirm3` | confirm3 registered contrasts (E1) | independent confirmation |
| A1 | `tab:artifacts` | result files and producing code | — |
