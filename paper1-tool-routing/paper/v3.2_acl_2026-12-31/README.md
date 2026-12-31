# Paper 1, ACL draft v3.2 (2026-12-31)

**Title:** *Beyond Joint Accuracy: Disentangling Tool Discrimination and Call Decisions in LLM Tool Routing*

**Status:** complete anonymous ACL-format draft (decisions D-113 and D-114). Not submitted, and not yet reviewed by the authors.

**Why v3.2:** adds a second training seed for Granite in the list-cue intervention (D-114; §5.4, Appendix B), including its larger cost against standard SFT and the API-Bank result that contradicts seed 42. Everything else is v3.1, which is unchanged.

## Files

| Path | Content |
|---|---|
| `main.tex`, `sections/*.tex` | source |
| `main.pdf` | compiled draft |
| `references.bib` | v2.0 bibliography plus 24 entries added on 2026-12-30 |
| `generated/` | numbers and tables; do not edit by hand |
| `figures/` | five generated figures |
| `scripts/make_numbers.py`, `scripts/make_figures.py` | generators; they read stored analysis outputs only |

## Build

```bash
# from the repository root; CPU only
.venv/bin/python -I paper1-post-training/acl/d112_posthoc.py      # about 20 s
.venv/bin/python -I paper1-post-training/acl/d112_intervals.py    # about 15 s
.venv/bin/python -I paper1-post-training/acl/d112_flips.py
.venv/bin/python -I paper1-tool-routing/paper/v3.2_acl_2026-12-31/scripts/make_numbers.py
<python with matplotlib + numpy> paper1-tool-routing/paper/v3.2_acl_2026-12-31/scripts/make_figures.py
cd paper1-tool-routing/paper/v3.2_acl_2026-12-31 && tectonic -X compile main.tex
```

## Names used in the paper

| Paper | Project | Decision |
|---|---|---|
| I1 | ACL-1 | D-107 |
| I2 | ACL-6 | D-109 |
| I3 | ACL-7 | D-110 |
| I4 | ACL-8 | D-111 |
| I5 | ACL-9 | D-113, D-114 |
| Cue kept / Balanced / No near-misses | S4 / S3 / S5 | D-113 |
| API-Bank | D-110 adaptation | D-110 |
| External | BFCL, MetaTool, When2Call | D-108 |

## Provenance of numbers

- Tables, and values written as `\val{key}`, come from `results/ACL6_analysis.json`, `D110_analysis.json`, `D110_phasec.json`, `D111_analysis.json`, `D112_posthoc.json`, `D112_intervals.json`, `D112_flips.json`, `D113_analysis.json`, `D113_clean_analysis.json`, `D113_shortcut_audit.json` and `D114_analysis.json`.
- Table "Earlier evidence" is copied by hand from `reports/ACL4_unified_results.md` and `reports/ACL5_external_benchmark_results.md`.
- Some ranges in the running text are typed. `reports/D112_claim_evidence_matrix.md` lists each claim with its source.
- The `D113_analysis.json` primary tests are registered. The three `D112_*` outputs are post hoc and exploratory, and the paper labels them so.
