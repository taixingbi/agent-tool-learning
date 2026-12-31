# Paper 1, ACL draft v3.3 (2026-12-31)

**Title:** *The Candidate List Gives Away the Label: Shortcut Learning in Fine-Tuned Tool Routers* (new in v3.3; author approval pending)

**Status:** complete anonymous ACL-format draft (decisions D-113 to D-115). Not submitted, and not yet reviewed by the authors.

**Why v3.3:** the D-115 audit found four statements in v3.2 that were stronger than the evidence. v3.3 centres the paper on the candidate-list shortcut, presents balanced lists as a repair and not as a better method, states how much of the original regression the cue explains (30-80 %), puts the API-Bank contradiction into the abstract, adds results with gold tools as the resampling unit, reports the list cue inside I5 itself, checks two public training sources, and corrects related work. v3.2 and all earlier versions are unchanged.

## Files

| Path | Content |
|---|---|
| `main.tex`, `sections/*.tex` | source |
| `main.pdf` | compiled draft |
| `references.bib` | v3.2 bibliography plus four entries, with corrected venues, pages and author lists |
| `generated/` | numbers and tables; do not edit by hand |
| `figures/` | five generated figures |
| `scripts/make_numbers.py`, `scripts/make_figures.py` | generators; they read stored analysis outputs only |

## Build

```bash
# from the repository root; CPU only
.venv/bin/python -I paper1-post-training/acl/d115_audit.py             # rescoring, seeds, decomposition
.venv/bin/python -I paper1-post-training/acl/d115_tool_clusters.py     # gold tools as the resampling unit
.venv-bfcl/bin/python -I paper1-post-training/acl/d115_public_audit.py # list-only cue in public data
sh scripts/d115_build_paper.sh                                         # numbers, tables, PDF and checks
# the single steps:
.venv/bin/python -I paper1-post-training/acl/d112_posthoc.py      # about 20 s
.venv/bin/python -I paper1-post-training/acl/d112_intervals.py    # about 15 s
.venv/bin/python -I paper1-post-training/acl/d112_flips.py
.venv/bin/python -I paper1-tool-routing/paper/v3.3_acl_2026-12-31/scripts/make_numbers.py
<python with matplotlib + numpy> paper1-tool-routing/paper/v3.3_acl_2026-12-31/scripts/make_figures.py
cd paper1-tool-routing/paper/v3.3_acl_2026-12-31 && tectonic -X compile main.tex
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

- Tables, and values written as `\val{key}`, come from `results/ACL6_analysis.json`, `D110_analysis.json`, `D110_phasec.json`, `D111_analysis.json`, `D112_posthoc.json`, `D112_intervals.json`, `D112_flips.json`, `D113_analysis.json`, `D113_clean_analysis.json`, `D113_shortcut_audit.json` `D114_analysis.json`, `D115_audit.json`, `D115_tool_clusters.json` and `D115_public_audit.json`.
- Table "Earlier evidence" is copied by hand from `reports/ACL4_unified_results.md` and `reports/ACL5_external_benchmark_results.md`.
- Some ranges in the running text are typed. `reports/D112_claim_evidence_matrix.md` lists each claim with its source.
- The `D113_analysis.json` primary tests are registered. The `D112_*` and `D115_*` outputs are post hoc, and the paper labels them so.
