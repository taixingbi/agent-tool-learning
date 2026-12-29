# Paper 1, ACL draft v2.0 (2026-12-29)

**Working title:** *Beyond Joint Accuracy: Disentangling Tool Discrimination and Call Decisions in LLM Tool Routing* (provisional).

**Status:** first complete ACL-format draft.
- **Format:** official ACL style, review mode (anonymous, line numbers).
- **Length:** main text under 8 pages, then Limitations, Ethical Considerations, references and appendix (13 pages in total).
- **Not submitted.** The draft has not been reviewed by the authors.
- **Basis:** decision D-109, "GO for ACL manuscript preparation" with a restricted claim set.

## Files

| Path | Content |
|---|---|
| `main.tex`, `sections/*.tex` | manuscript source |
| `main.pdf` | compiled draft |
| `acl.sty`, `acl_natbib.bst` | official ACL style files, unmodified |
| `references.bib` | v1.2 bibliography plus 20 entries verified on 2026-12-29 (`reports/ACL6_novelty_update.md`) |
| `generated/numbers.tex`, `generated/tab_*.tex` | every Tier 3 number and table, generated; do not edit by hand |
| `figures/*.pdf` | generated figures |
| `scripts/make_numbers.py` | values and tables from `results/ACL6_analysis.json` and related records |
| `scripts/make_figures.py` | figures from `results/ACL6_analysis.json` |

## Build

```bash
# from the repository root
.venv/bin/python -I paper1-tool-routing/paper/v2.0_acl_2026-12-29/scripts/make_numbers.py
<python with matplotlib + numpy> paper1-tool-routing/paper/v2.0_acl_2026-12-29/scripts/make_figures.py
cd paper1-tool-routing/paper/v2.0_acl_2026-12-29 && tectonic -X compile main.tex
```

**How the draft was built.** It was compiled with Tectonic 0.17.0, a standalone binary from its official GitHub release. Nothing was installed system-wide. Any standard TeX Live or Overleaf setup with pdfLaTeX and BibTeX also works.

**Checks.** The build has no undefined references or citations and no overfull boxes. `\val{key}` raises a TeX error if a key is missing.

## Provenance of numbers

**Tier 3 (sealed ACL-6 holdout).** All numbers are generated from `results/ACL6_analysis.json`:
- the registered analysis, run once;
- the semantic-clean primary population (426 requests).

**Tier 1 / Tier 2.** The summary (Appendix B, Table `tab:tiers`, and a few sentences in §6) is copied from:
- `reports/ACL_manuscript_evidence_update_D107.md` and `reports/ACL4_unified_results.md` (Tier 1);
- `reports/ACL_manuscript_evidence_update_D108.md` and `reports/ACL5_external_benchmark_results.md` (Tier 2).

## Claims used (rows of `reports/ACL_final_claim_matrix.md`)

| Claim class | Rows |
|---|---|
| Strongly supported | A1, A2, A9, B7, B8, C1, C2 |
| Supported within a restricted scope (stated with its scope) | A3, A4 (Qwen), A6, A8, A10, B1, B2, B4, B6, C5 |
| Inconclusive (reported as such) | A4 (Granite, Tier 1), A5, B5, C7 |
| Descriptive or exploratory, labelled | B9 (prevalence-adjusted threshold) |

**Not claimed:** A7, A11, A12, B3, C3 as a positive claim, C4, C6.

## Open before submission

1. **Author review** of all text, especially the framing in §1 and §7.
2. **Venue and timing:** not the 4 Jan 2027 ARR cycle; the next announced ARR deadline is 5 Apr 2027 (verify). Main vs Findings is the owner's choice.
3. **Responsible NLP checklist.** Compute figures are in Appendix E, and AI-assistant use must be disclosed.
4. **Release of code and preregistrations,** de-anonymised only after review.
5. **Optional strengthening** (needs approval): a human audit of hard NO_CALL items, a stronger GEPA reflector, a third adapter seed.
