# Paper 1 — E2 evidence supplement (v1.1, 2026-12-27; D-103)

**What this is:** an evidence supplement that adds the established prompt-optimizer baseline (GEPA) to manuscript v1.0.

**Manuscript v1.0** (`../v1.0_2026-12-27/`) **is not modified**. This directory states the required changes for a v1.1 revision of the full manuscript; the revision itself has not been made yet.

**Status:** E2 is **screening** evidence on UTRB-v1, a development-era benchmark. It is not independent confirmation.

| File | Content |
|---|---|
| `supplement.typ` / `supplement.pdf` | the supplement: 3 pages, 3 tables, 1 figure |
| `figures/figS1_gepa_selection_vs_heldout.{svg,pdf}` | GEPA candidates on D_pareto vs held-out V2g-H vs UTRB-v1 (from `scripts/make_e2_figure.py`) |
| `lib.typ`, `references.bib` | copied unchanged from v1.0 (77 verified entries; GEPA = `agrawal2026gepa`) |

**Rebuild:**
- `python scripts/make_e2_figure.py`
- `python -c "import typst; typst.compile('supplement.typ', output='supplement.pdf')"`
- Packages: matplotlib 3.11.2, typst 0.15.2 (`../v1.0_2026-12-27/requirements-manuscript.txt`).

**Number sources:**
- `results/E2_analysis.json`: the registered analysis;
- `results/E2_optimization_log.json`, `results/E2_post_log.json`: optimization and selection;
- `results/E2_gepan_matched_call_rate.json`: descriptive, not registered;
- `reports/E2_GEPA_*.md`.

**Required manuscript changes:** listed in `reports/E2_GEPA_research_decision.md` §4.
