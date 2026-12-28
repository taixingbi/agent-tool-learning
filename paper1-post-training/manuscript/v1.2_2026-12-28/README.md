# Paper 1 manuscript v1.2 (2026-12-28; D-105): final pre-submission draft

**Title (provisional):** *Prompt Optimization versus Model Post-Training for Agent Tool Routing: A Controlled Empirical
Study*

## What v1.2 is

v1.2 revises v1.1 ([../v1.1_2026-12-28/](../v1.1_2026-12-28/README.md)). v1.1, v1.0 and the E2 supplement are
unchanged. The revision integrates:

- **The automated data-quality audit** (F1, `reports/F1_automated_data_quality_audit.md`). It appears as §4.3 and
  Table 2.
- **The post hoc sensitivity analysis** (F2, `reports/F2_statistical_sensitivity_analysis.md`). It appears as the new
  §12, with Tables 11–13 and Fig. 10. The procedures were frozen before the analysis ran (`results/F2_freeze.json`).
- **The claim-robustness decisions** (F3, `reports/F3_claim_robustness_analysis.md`).
  - The SFT − 7B confirm3 result is downgraded to a secondary, label-dependent "at least matched".
  - The input-side null is qualified by label mix.
- **The errata and reconciliations** (F4, `reports/F4_errata.md`, `reports/F4_statistical_consistency_audit.md`).
  For example, candidate sets are not nested across K.
- **Publication restructuring.**
  - The body is reorganized into separate sections for descriptions, agent prompts and GEPA.
  - Internal study identifiers are moved to an appendix mapping, and an arms / notation table and an abbreviation
    table are added.
  - Configurations, the gate-candidate table and the cost / scaling figures move to the appendix.
  - The limitations section now lists every mandatory limitation.

**No human label validation was performed.** The research owner declined human annotation, and the manuscript says
so in §4.3, §12 and §14.

## Status

| | |
|---|---|
| Experiments | complete; confirm3 **spent**; no inference, training or paid API call for v1.2 |
| Manuscript | complete; 43 pages (body 33, appendix 6, references 5) |
| Numerical audit | `scripts/audit_numbers.py`: **120 checks, 0 mismatches** (`data/number_audit.json`) |
| LaTeX version | **not produced** (blocker: no LaTeX toolchain on the build machine; see below) |
| Readiness | see [submission_readiness.md](submission_readiness.md) and `reports/PAPER1_FINAL_RESEARCH_DECISION.md` |

## Contents

| Path | What |
|---|---|
| `main.typ`, `lib.typ`, `sections/*.typ` | manuscript source (Typst), sections 00–16 |
| `main.pdf` | compiled manuscript |
| `references.bib` | bibliography (70 cited keys, all resolved) |
| `citation_audit.md`, `citation_keys_by_topic.md` | citation audit (carried over from v1.1; no new references) |
| `figures/` | figures 1–12 (`.svg` used by the PDF, `.pdf` alongside) |
| `data/figure_data.json`, `data/s4_loop_exact.json` | figure / table data (unchanged from v1.1) |
| `data/number_audit.json` | output of the numerical audit |
| `claim_evidence_matrix.md`, `statistical_consistency_audit.md` | pointers to the F4 matrix and audit, plus v1.2 deltas |
| `submission_readiness.md` | readiness assessment for v1.2 |
| `scripts/` | `make_figure_data.py`, `make_figures.py`, `make_e1_figure.py` (labels revised), `make_sensitivity_figure.py` (new), `audit_numbers.py` (extended) |
| `requirements-manuscript.txt` | figure and PDF toolchain versions |

## Rebuild

```
# from the repository root; stored predictions are needed only for make_figure_data.py
HF_HUB_OFFLINE=1 .venv/bin/python paper1-post-training/manuscript/v1.2_2026-12-28/scripts/make_figure_data.py
python3 paper1-post-training/manuscript/v1.2_2026-12-28/scripts/audit_numbers.py        # 0 mismatches expected
cd paper1-post-training/manuscript/v1.2_2026-12-28
pip install -r requirements-manuscript.txt                                             # separate environment
python scripts/make_figures.py && python scripts/make_e1_figure.py && python scripts/make_sensitivity_figure.py
python -c "import typst; typst.compile('main.typ', output='main.pdf')"
```

## Figure and table inventory (numbering as printed)

**Main-text figures:**

| Fig. | File | Content | Evidence class |
|---|---|---|---|
| 1 | `fig1_lever_overview` | each lever vs its baseline (UTRB-v1) | screening / descriptive |
| 2 | `fig2_sft_vs_grpo_compute` | development accuracy vs GPU-hours, SFT vs GRPO | development |
| 3 | `fig3_input_side_variants` | all input-side variants by checkpoint | screening |
| 4 | `fig10_gepa_selection_vs_heldout` | GEPA selection vs held-out | screening |
| 5 | `fig4_nocall_vs_forced` | NO_CALL accuracy vs forced choice | screening / confirmation |
| 6 | `fig5_propensity_vs_discrimination` | matched-call-rate contrasts and AUROC | screening |
| 7 | `fig6_corrected_vs_introduced` | fixed vs broken items | descriptive |
| 8 | `fig11_e1_confirmation` | nine confirm3 contrasts on three sets | confirmation |
| 9 | `fig9_utrb_vs_confirm2` | method ranking on UTRB-v1 vs confirm2 | descriptive |
| 10 | `fig12_sensitivity` | confirm3 contrasts under the frozen exclusions | post hoc |

**Appendix figures:**

| Fig. | File | Content | Evidence class |
|---|---|---|---|
| 11 | `fig7_accuracy_cost_latency` | accuracy vs estimated cost and latency | descriptive |
| 12 | `fig8_candidate_scaling` | joint accuracy by K | descriptive |

**Main-text tables:**

| Tab. | Label | Content |
|---|---|---|
| 1 | `sets` | evaluation sets |
| 2 | `audit` | automated data-quality audit |
| 3 | `arms` | input-side studies, arms and notation |
| 4 | `status` | evidence classes |
| 5 | `replication` | SFT / GRPO on the Paper-1 confirm split |
| 6 | `utrb` | routers on UTRB-v1 |
| 7 | `registered` | registered input-side screening contrasts |
| 8 | `propensity3` | propensity vs discrimination on confirm3 |
| 9 | `confirm2` | confirm2 registered contrasts |
| 10 | `confirm3` | confirm3 registered contrasts |
| 11 | `sensitivity` | post hoc sensitivity on confirm3 |
| 12 | `shift` | frozen-threshold reversal statistics |
| 13 | `claims` | final claim strength |

**Appendix tables:** 14 `artifacts`, 15 `registration`, 16 `compute`, 17 `s4loop` (gate candidates), 18 `abbrev`.

## LaTeX blocker

The build machine has no LaTeX toolchain (no `pdflatex`, `xelatex`, `lualatex`, `latexmk`, `tectonic` or `pandoc`).
Installing one was outside the approved scope. A hand-converted LaTeX source could not be compiled, so it could not be
verified to match the Typst manuscript. The verified Typst source and PDF are therefore the deliverable. A LaTeX port
should be made, and diffed against this PDF, once a venue is chosen.
